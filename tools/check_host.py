#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Verify the native panel scenarios, including process termination and every expectation."""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def assertion_pattern(field, value):
    if field.startswith("peak_db_"):
        return rf"peak -?[0-9.]+ dBFS \({field[8:]} {re.escape(value)}\)"
    if value.startswith(("<", ">")):
        return rf"{field} == -?\d+ \({re.escape(value)}\)"
    return rf"{field} == {int(value, 0)}"


def run(root, scenario):
    script = root / f"app/tests/{scenario}.txt"
    expected = [assertion_pattern(*line.split()[1:]) for line in script.read_text().splitlines()
                if line.strip().startswith("expect ")]
    dest = root / "build/test" / scenario
    dest.mkdir(parents=True, exist_ok=True)
    # Each process boots empty simulated storage, even if the shell configured a flash image.
    env = {k: v for k, v in os.environ.items() if not k.startswith("FM1B_")}
    log = dest / "scenario.log"
    command = [root / "app/build/host/jamtrack_host", script, dest]
    # Linux stdbuf execs the host in place. Preserve its last assertion even on a signal.
    if shutil.which("stdbuf"):
        command = ["stdbuf", "-oL", *command]
    try:
        result = subprocess.run(command, env=env, cwd=dest, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, timeout=90)
    except subprocess.TimeoutExpired as error:
        log.write_bytes(error.stdout or b"")
        print(f"{scenario}: timed out after 90 seconds: FAIL ({log})")
        return False
    log.write_text(result.stdout)
    lines = result.stdout.splitlines()
    actual = [line[5:] for line in lines if line.startswith("  ok ")]
    complete = bool(lines and re.fullmatch(r"host: [1-9]\d* ms simulated, [1-9]\d* blits, .*\(host CPU\)", lines[-1]))
    passed = (result.returncode == 0 and complete and "FAIL" not in result.stdout and expected
              and len(expected) == len(actual)
              and all(re.fullmatch(pattern, line) for pattern, line in zip(expected, actual)))
    print(f"{scenario}: exit {result.returncode}, {len(actual)}/{len(expected)} assertions, "
          f"completion {'yes' if complete else 'missing'}: {'PASS' if passed else 'FAIL'} ({log})")
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, metavar="CHECKOUT",
                        help="run the original basic and clock scenarios on the prebuilt pristine host")
    args = parser.parse_args()
    root = args.baseline.resolve() if args.baseline else ROOT
    scenarios = ("basic", "clock") if args.baseline else ("basic", "clock", "palio")
    results = [run(root, name) for name in scenarios]
    sys.exit(0 if all(results) else 1)
