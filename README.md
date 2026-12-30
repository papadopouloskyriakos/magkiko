# μάγκικο · Magkiko

![Magkiko record sleeve featuring the Piraeus Quartet and a pulse diagram for 9/8 grouped 2+2+2+3](docs/img/magkiko-cover.jpg)

Magkiko gives a solo bouzouki player a drummer, a bassist and a plucked chord part. Pick **F161 PALIO ZEIBEKIKO**, start the band and take the lead with both hands. The FM-1 application supplies the sounds, arrangement and clock. You can rehearse with the same arrangement in a browser.

This public edition adds one original Greek accompaniment to the 160 factory jams in Philip Bos’s JAMTRACK v0.2.3. The controls retain their JAMTRACK labels.

**[Magkiko quick guide (PDF)](docs/magkiko-quick-guide.pdf)** · Two printable A4 pages cover the 9/8 count, instrument mutes, tempo and save slots. Download a copy to fill in the practice log.

## Play in your browser

You need Git, Python 3 and a browser with Web Audio. These commands serve the included browser build on your own machine.

```sh
git clone https://github.com/papadopouloskyriakos/magkiko.git
cd magkiko
python3 -m http.server 8765 --bind 127.0.0.1 --directory companion/emulator
```

1. Open <http://127.0.0.1:8765/> and choose **Switch on**. A fresh browser session opens **F161 PALIO ZEIBEKIKO**. To find it again, turn **PRESETS** once to open the list, turn to **FOLK → PALIO ZEIBEKIKO** just after **OLD MAPS**, then press **OCT+**.
2. Press **PLAY**. Count one bar, then come in on D. The last Eb resolves to D and the eight bars loop until you press **PLAY** again.
3. On **HOME**, turn **K1** for tempo or **K2** for key. In the browser, focus a knob and use its arrow keys for small changes. Press **Ctrl+C** in the terminal when you finish.

Keep the same browser, address and port for the emulator to recall your session. If the port is busy, choose another number in both the command and the address. On Windows the Python launcher can also be invoked as `py -3`.

## The first eight bars

| Bar | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Chord | D | D | Gm | D | Cm | Gm | Eb | D |

Count **ONE two · THREE four · FIVE six · SEVEN eight nine**. The last group takes three eighths. At **quarter note = 72 BPM**, each 9/8 bar takes **3.75 seconds**, giving **30 seconds** per round after the count-in. The D Hijaz pitch guide is **D Eb F♯ G A B♭ C D**. Doum and tek carry the group starts, the bass follows the harmony, and short baglamas-style strums leave room for your melody.

| To change the backing | Panel control |
| --- | --- |
| Move from part A to B | Tap **SEQ**. This preset queues the change for the end of the progression. |
| Add a fill | Hold **SEQ** for over half a second. |
| Edit the drum pattern | Press **LFO** until **PALIO DRUMS** appears. **K1** picks a sixteenth from 1–18. Turn **K2** for doum or **K3** for tek, right to add and left to clear. |
| Keep a variation | Stop playback, press **SAVE**, turn **SELECT** to an empty user slot, then press **SAVE** again. An occupied slot shows **SAVE: REPLACE?**. Find saved variations under their genre in **PRESETS**. |

## Build and contribute

Initialize both pinned submodules before building. The native test path uses Bash, a C compiler with AddressSanitizer and UBSan, Node.js and Python 3 with Pillow.

```sh
git submodule update --init --recursive
python3 -m venv .venv
. .venv/bin/activate
python -m pip install Pillow
bash tools/run_tests.sh
```

For a browser build, activate Emscripten (`emcc` on PATH, 4.0.23 used here) and run `./tools/play_palio.sh --build-only`. Then `python3 -m http.server 8765 --bind 127.0.0.1 --directory app/build/emu` serves your rebuilt copy. `./tools/play_palio.sh` also builds and serves in one step when the compiler is available.

When refreshing the bundled emulator, take the browser files from this public checkout’s `app/build/emu/`. Copy `index.html`, `app.wasm`, the JavaScript files and the `parts/` directory into `companion/emulator/`. Verify the exact bundled files with `python3 tools/check_palio_browser.py --bundled`. [Browser test prerequisites](docs/PHASE3.md#build-and-repeat-the-checks)

| If you want to… | Start here |
| --- | --- |
| Add or inspect a factory jam | [Factory presets](app/factory.c) and [groove definitions](app/dsp/styles.h) |
| Change timing or harmony | [Sequencer](app/dsp/seq.h), [theory](app/dsp/theory.h) and [rendered Palio test](app/tests/palio_test.c) |
| Change a control or test panel behaviour | [FM-1 application](app/app.c) and [Palio panel scenario](app/tests/palio.txt) |
| Repeat browser and target checks | [Build inputs, measured results and source references](docs/PHASE3.md) |

Contributions should identify the preset, expected behaviour and the smallest reproducing sequence. For a rhythm change, give the meter, accent positions, quarter-note tempo and expected loop length. Include only music and assets you have permission to distribute.

## Running on an FM-1

The public Palio source has been cross-built for the FM-1. Start with the browser build to hear the exact arrangement distributed here. The bundled companion installer defaults to **upstream JAMTRACK v0.2.3**, which has 160 factory jams. Installing that package will not give you F161. For a target build, check the package’s source, the flash-chip support and the recovery plan for your unit. [Target build notes](docs/PHASE3.md#fm-1-target-cross-build) · [Hardware and recovery](docs/RECOVERY.md)

## Sources and credits

Kyriakos Papadopoulos maintains Magkiko on self-hosted GitLab. Its protected `main` branch is push-mirrored to public GitHub. [Primary repository](https://gitlab.nuclearlighters.net/products/magkiko) · [Public mirror](https://github.com/papadopouloskyriakos/magkiko)

Philip Bos wrote JAMTRACK. Charles Vestal’s fm1-base and Hügelton Instruments’ felucca-bsp supply the simulator and FM-1 platform. The cover adapts the Piraeus Quartet photograph by an unknown author, distributed through Wikimedia Commons under the Free Art License. [JAMTRACK v0.2.3](https://github.com/Philip-Bos/jamtrack-fm1/tree/v0.2.3) · [Component and artwork licences](LICENSING.md)
