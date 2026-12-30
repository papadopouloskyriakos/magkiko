#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Play the generated WASM in headless Chromium with an outputless Web Audio context."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
import subprocess
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT / "app/build/emu"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


PROBE = """
window.hardwareCalls = [];
function forbid(obj, name) {
  if (obj) Object.defineProperty(obj, name, {value: () => {
    hardwareCalls.push(name);
    throw Error(name + " disabled during simulation");
  }});
}
forbid(navigator, 'requestMIDIAccess');
forbid(navigator.usb, 'requestDevice');
forbid(navigator.hid, 'requestDevice');
forbid(navigator.mediaDevices, 'getUserMedia');
forbid(navigator.mediaDevices, 'enumerateDevices');
window.AudioContext = class extends AudioContext {
  constructor(options) {
    super({...options, sinkId: {type: 'none'}});
    window.audioProbeContext = this;
    if (this.sinkId?.type !== 'none') throw Error('silent audio sink required');
  }
};
window.AudioWorkletNode = class extends AudioWorkletNode {
  constructor(context, name, options) {
    super(context, name, options);
    if (name !== 'fm1' || this.numberOfInputs !== 0) throw Error('unexpected audio node');
    const analyzer = context.createAnalyser();
    analyzer.fftSize = 2048;
    this.connect(analyzer);
    window.peak = () => {
      const samples = new Float32Array(analyzer.fftSize);
      analyzer.getFloatTimeDomainData(samples);
      return samples.reduce((max, x) => Math.max(max, Math.abs(x)), 0);
    };
  }
};
window.colors = () => {
  const c = document.querySelector('#screen');
  return new Set(new Uint32Array(c.getContext('2d').getImageData(0,0,c.width,c.height).data.buffer)).size;
};
"""


def main(directory):
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    if not (directory / "app.wasm").is_file():
        raise SystemExit("Build first with tools/play_palio.sh --build-only")
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=directory)) as server, sync_playwright() as pw:
        Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(args=["--mute-audio", "--disable-audio-output", "--disable-background-networking"])
        try:
            page = browser.new_page()
            port = server.server_address[1]
            page.route("**/*", lambda r: r.continue_() if urlsplit(r.request.url).netloc == f"127.0.0.1:{port}"
                       else r.abort())
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.add_init_script(PROBE)
            page.goto(f"http://127.0.0.1:{port}/")
            page.locator("#go").click()
            page.wait_for_function("document.querySelector('#start').hidden && colors() > 3")
            # Read the actual title painted on the LCD. The C app puts the
            # factory number and jam name in the top band of the idle screen.
            page.wait_for_timeout(1600)
            lcd = page.locator("#screen").screenshot()
            title = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6"],
                                   input=lcd, capture_output=True, check=True).stdout.decode()
            assert "PALIO ZEIBEKIKO" in title.upper(), title
            idle = page.evaluate("peak()")
            assert idle < 0.0001, idle
            # The panel adds ", lit" or ", blinking" to the button name during playback.
            play = page.locator("#controls").get_by_role("button", name=re.compile(r"^PLAY(?:,|$)", re.I))
            play.click(delay=160)
            # Wait beyond the complete count-in. A click alone must never pass the audio check.
            played_at = page.evaluate("audioProbeContext.currentTime")
            page.wait_for_function("t => audioProbeContext.currentTime > t + 4.3 && (window.bandPeak = peak()) > 0.015",
                                   arg=played_at)
            audible = page.evaluate("bandPeak")
            colors = page.evaluate("colors()")
            assert audible > 0.005 and colors > 3
            play.click(delay=160)
            page.wait_for_timeout(3000)
            stopped = page.evaluate("peak()")
            assert stopped < 0.0005, stopped
            assert page.evaluate("hardwareCalls.length === 0")
            assert not errors, errors
            print(f"Chromium {browser.version}, PALIO ZEIBEKIKO, {colors} LCD colors, "
                  f"peak (FS) idle {idle:.5f}, band {audible:.5f}, stopped {stopped:.5f}, silent sink")
        finally:
            browser.close()
            server.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundled", action="store_true", help="check the public browser build shipped in a clone")
    main(ROOT / "companion/emulator" if parser.parse_args().bundled else EMU)
