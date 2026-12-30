# Magkiko · Palio build and verification notes

**F161 PALIO ZEIBEKIKO** is an original Folk preset for the JAMTRACK FM-1 emulator. The simulated instrument supplies its clock, sequencer and all three backing parts. It leaves the lead free. These measurements cover the public 161-preset source, the native simulator and the browser emulator. The target figures come from the linker.

## Play the eight-bar reference

1. From a fresh clone, run `python3 -m http.server 8765 --bind 127.0.0.1 --directory companion/emulator` and open <http://127.0.0.1:8765/>. Choose **Switch on**. Fresh browser storage opens F161. If the emulator recalled another jam, turn **PRESETS** to the Folk section. Palio follows **OLD MAPS**, just before **+ NEW JAM**. Press **OCT+** to select it.
2. Tap **PLAY**. Count one bar of `2+2+2+3`, then play over `D | D | Gm | D | Cm | Gm | Eb | D`. The equal-tempered D Hijaz guide is `D Eb F# G A Bb C D`. At quarter note = 72 each bar lasts 3.75 seconds. The downbeat returns to the first D after exactly 30 seconds, excluding count-in.
3. Tap **SEQ** to queue the other part at the end of the progression. B keeps the harmony and increases the energy. Hold **SEQ** for over half a second for a manual fill. Tap **PLAY** to stop. On **GLO → SONG**, K1 changes tempo and K2 transposes the jam.
4. Tap **LFO** to **STYLES** and once more for **PALIO DRUMS**. The groove button recalls its last page when returning from another group. K1 selects sixteenth 1–18. On the selected step, turn K2 right or left to enable or disable doum, and K3 for tek. Focused browser knobs also respond to the arrow keys. A quick check is to add tek on step 18 and listen just before the downbeat. To keep a variation, press **SAVE**, select an unused user slot and press **SAVE** again.
5. Press **Ctrl+C** in the launcher terminal to shut down the local server.

The preset uses 18 sixteenths at 24 PPQN. Its accented eighths are **1, 3, 5, 7** at ticks **0, 24, 48, 72** in a 108-tick bar. The original arrangement uses low and rim hits from JAMTRACK's synthesized CAJON kit for doum and tek, FINGER bass and short JANGLE strums as a baglamas placeholder. The synth line is off. Drum edits are shared between A and B. Timing and pitch have been measured. A player's assessment of the articulation, feel and balance alongside live bouzouki remains open.

## Build and repeat the checks

For source builds, initialize the pins with `git submodule update --init --recursive`. The prebuilt emulator in `companion/emulator/` only needs a local HTTP server. Host tests use Bash, a C compiler, Python 3 with Pillow and Node. A fresh browser build also needs Emscripten. The launcher detects `emcc` on PATH or the project-local 4.0.23 toolchain in `build/web-toolchain`. It can serve the existing generated build on a host without the compiler. Use the same port to recall a saved browser session.

```sh
bash tools/run_tests.sh
python3 tools/check_host.py
./tools/play_palio.sh --build-only
python3 tools/check_palio_browser.py
```

The first command rebuilds the host simulator and runs the DSP, theory and panel tests. The second runs the three panel scenarios directly on that binary. Full per-scenario output is in `build/test/{basic,clock,palio}/scenario.log`. For the last command, install Playwright in the development venv with `python -m pip install playwright`, fetch its headless browser with `python -m playwright install chromium` and make Tesseract with English text recognition available on PATH. Use `python3 tools/check_palio_browser.py --bundled` to run the same check directly against the files shipped in `companion/emulator/`. The checker serves WebAssembly on loopback in a fresh browser context, blocks off-host requests, reads the LCD pixels and measures Web Audio samples through an outputless sink.

## Verification on this development host

| Check | Pristine JAMTRACK v0.2.3 | Phase 3 |
| --- | --- | --- |
| Native panel `basic` | SIGSEGV after 56/96 assertions on repeated runs. No terminal host summary. | Exit 0, 96/96 and terminal summary. |
| Native panel `clock` | Exit 0, 14/14 and terminal summary. | Exit 0, 14/14 and terminal summary. Clock messages are simulated inside the host. |
| Native panel `palio` | Scenario introduced here. | Exit 0, 51/51 and terminal summary. Selected F161 through the panel, started and stopped, switched A/B, transposed to E and added a tek on step 18. The saved user slot, tonic and edited stroke returned after a simulated reboot with a different jam left in RAM. All three panel scenarios passed two additional runs. |
| DSP and theory | Sanitized and optimized DSP passed. 26,460 chord comparisons and 160 factory jam round trips passed. | ASan/UBSan and optimized DSP passed, including rendering the previous meters. 30,240 C/JS chord comparisons and 161 factory round trips passed. The first 160 factory records are byte-identical to v0.2.3. Nonzero drum masks round-trip at the same offsets in the 192-byte jam format. |
| Reference rendering at 44.1 kHz | New arrangement and reference test introduced here. | 1,323,000 frames per eight bars. In each of D and E, all 128 group starts over 32 bars landed on the expected sample. Every bar had the expected triad. Peak 0.930 full scale, zero synth lead notes. The renderer also verified edited strokes and a one-bar fill. |
| Browser | Clean release built to 577,504 bytes of WASM. | WASM 579,631 bytes. Headless Chromium 145.0.7632.6 displayed the Palio title, rendered 195 LCD colours and measured an idle / playing / stopped peak of 0.00000 / 0.25074 / 0.00000 full scale in one run. The playing value varies with the observation time. |

The pristine shell runner discarded the host exit status. At line 26 it printed a segmentation fault and still reported a pass. A bounds-checked build located the first invalid write at v0.2.3 `app/app.c:1169` in `browse_build`, index 160 in a 160-entry array. The corrected list accounts for user slots, all factory presets and both navigation rows per genre. The new checker rejects a signal, nonzero exit, failed or missing expectation, wrong assertion order or missing terminal summary. It rejected pristine `basic` twice and accepted pristine `clock` twice. The new clock accumulates integer sample-time units, including through count-in and loop wraps.

With both native simulators built, `python3 tools/check_host.py --baseline build/upstream-v0.2.3` returned **1**, reproducing the pristine crash and passing `clock`. The same checker on the prototype returned **0** after verifying all 161 assertions and all three completion summaries. GNU `size` measured host executable text at 646,620 → 648,880 bytes, initialized data at 31,588 → 32,172 and BSS at 2,338,280 → 2,338,120.

The local launcher was tested through `./tools/play_palio.sh 35975`. The page, both worklets and the patched 579,631-byte WASM returned HTTP 200 on loopback and matched the generated files. After server shutdown, a fresh TCP connection to that port was refused.

## FM-1 target cross-build

Both builds linked locally and passed fm1-base's required image checks, each with exit 0. The pristine package's SHA-256 matched the published v0.2.3 asset exactly, `4111f8e9b2019ba4bbc1d3137c490ffcd4261574ad7265992dc15ef0806e1902`. The final prototype adds **1,468 bytes of flash** and uses **164 fewer bytes of static RAM**. [JAMTRACK v0.2.3 release](https://github.com/Philip-Bos/jamtrack-fm1/releases/tag/v0.2.3)

| FM-1 allocation, bytes | Pristine v0.2.3 | Palio | Change | Region limit | Palio headroom |
| --- | ---: | ---: | ---: | ---: | ---: |
| Application flash (`jamtrack.bin`) | 547,308 | 548,776 | +1,468 | 581,564 | 32,788 |
| RAM-resident code (`.ram_text`) | 13,756 | 13,756 | 0 | 32,768 | 19,012 |
| Static globals (`.data` through end of `.bss`) | 61,548 | 61,384 | −164 | 98,304 | 36,920 |
| Static buffer pool (`.pool`) | 193,156 | 193,156 | 0 | 344,064 | 150,908 |
| Reset-retained data (`.noinit`) | 484 | 484 | 0 | 15,696 | 15,212 |

The fixed RAM regions cannot lend space to one another. Their linked occupancy totals **268,944 → 268,780 bytes**, including RAM code and four alignment bytes before BSS. The pool must retain 8,192 bytes of spare capacity, leaving 142,716 bytes above that margin. Separate reservations cover the main and interrupt stacks and their guards. Stack high-water, physical audio timing and persistence on the B36014 remain unmeasured. The pinned platform source lists UC25HQ80 `0xB36014`. [Linker map](https://github.com/charlesvestal/fm1-base/blob/35a034849a5551be08e5c7de45295295fb6abb74/device/app.ld) · [Platform allowlist](https://github.com/charlesvestal/fm1-base/blob/35a034849a5551be08e5c7de45295295fb6abb74/device/fm1_flash_ok.h) · [Source fixture](https://github.com/charlesvestal/fm1-base/blob/35a034849a5551be08e5c7de45295295fb6abb74/tests/flash_ok_test.c)

The first prototype link flagged a wide multiply near a load in `jt_render`. Following the BSP guidance, `tick_position` now isolates the signed multiply in a non-inlined function. The render loop advances each due tick by integer addition. On the final target, the helper loads a constant into a register, multiplies and returns. The disassembly contains zero wide multiplies in `jt_render`. The unmodified pinned checker reported **“no 64-bit multiply inlined beside a load”** on the pristine and final binaries. [BSP CPU notes](https://github.com/hugelton/felucca-bsp/blob/41a6e86d921f842243bd01a48111832f7e55b4e2/docs/CPU.md)

### Build inputs and reproduction

The compiler was JieLi clang 4.0.1 for `pi32v2`, CPU `r3`, from vendor archive `jieli-linux-toolchains-20260730.1.tar.xz`. Its SHA-256 matched both public lockfiles, `a1545cddbc451a06bac43eb5cd96d831470c42a97c5c0b1f98879a20fc7647bd`, before extraction or execution. The three package inputs from JieLi's AC79 SDK at `d179b4484759423312073f5fbb232501aa491047` came from the Gitee repository used by release CI. Each matched its individual SHA-256 in the pinned builder. The SDK licence, inputs and compiler are under ignored `build/target-toolchain/`. [Vendor archive](https://jl-update.oss-cn-shenzhen.aliyuncs.com/jieli-linux-toolchains-20260730.1.tar.xz) · [Upstream lock](https://github.com/tidelands/fm1-base/blob/63b397fde6842bf2c8015635bc198c5fb3b1fdd2/tools/toolchain.lock) · [OpenIFW lock](https://github.com/rcell233/OpenIFW-fm1/blob/9f5f2683df534abbb29ba807c064365ec8ea3b46/sources.lock.json) · [Release workflow](https://github.com/zvenson/fm1-build/blob/85a003ab455b1c074b0bd6d7c282c096a464b973/.github/workflows/build.yml)

For a new checkout, prepare the verified compiler and SDK inputs following the pinned [platform build guide](https://github.com/charlesvestal/fm1-base/tree/35a034849a5551be08e5c7de45295295fb6abb74). Set `JIELI_TOOLCHAIN` to the extracted compiler root and `AC79_SDK` to the SDK root. Run `JIELI_DOCKER=0 python3 base/tools/build.py app --release 0.2.3` on Linux for a local build. The filename includes the inherited JAMTRACK version. Record the source commit and image digest to identify the build.

For the historical comparison below, `build/upstream-v0.2.3` is a separate checkout of the named upstream commit with both submodules initialized. The example assumes the compiler, SDK, writable temporary and cache directories already exist in the indicated locations. From the project root, these commands repeat the two offline builds with those staged inputs. Both use the release's version string and identical settings. Each writes to its own ignored `app/build/` directory.

```sh
set -e
target_tools="$PWD/build/target-toolchain"
export JIELI_TOOLCHAIN="$target_tools/jieli-linux-toolchains-20260730.1"
export AC79_SDK="$target_tools/sdk" JIELI_DOCKER=0
export TMPDIR="$target_tools/tmp" XDG_CACHE_HOME="$target_tools/caches"
export PYTHONDONTWRITEBYTECODE=1
(cd build/upstream-v0.2.3 && python3 base/tools/build.py app --release 0.2.3) > "$target_tools/pristine.log" 2>&1
python3 base/tools/build.py app --release 0.2.3 > "$target_tools/prototype.log" 2>&1
for log in "$target_tools/pristine.log" "$target_tools/prototype.log"; do
    grep -F 'no 64-bit multiply inlined beside a load' "$log"
done
```

The saved outputs are `build/target-toolchain/pristine.log` and `build/target-toolchain/prototype.log`. For each checkout, `readelf -SW app/build/jamtrack.elf` independently gave the section sizes. The application image length from `wc -c app/build/jamtrack.bin` equalled the sum of `.text`, `.ram_text` and `.data`. The flash limit is the packager's `0x8DFBC` app slot. User samples and saves occupy separate addresses.

## Sources and licences

| Source | Use in this prototype |
| --- | --- |
| JAMTRACK v0.2.3, `53e98ae12cbabd9b8d9a2ed804f72167ad5f4911` | Foundation for the arranger, DSP, controls, saved format and emulators. JAMTRACK code is MIT and the synthesized factory drums are CC0-1.0. [Pinned source](https://github.com/Philip-Bos/jamtrack-fm1/tree/53e98ae12cbabd9b8d9a2ed804f72167ad5f4911) · [Component licences](../LICENSING.md) |
| fm1-base `35a034849a5551be08e5c7de45295295fb6abb74` and felucca-bsp `41a6e86d921f842243bd01a48111832f7e55b4e2` | Pinned platform and board submodules, MPL-2.0. Bundled Barlow fonts use OFL-1.1. The upstream device packaging path also lists Apache-2.0 SDK material. [fm1-base](https://github.com/charlesvestal/fm1-base/tree/35a034849a5551be08e5c7de45295295fb6abb74) · [felucca-bsp](https://github.com/hugelton/felucca-bsp/tree/41a6e86d921f842243bd01a48111832f7e55b4e2) |
| Camel Groove v0.2.70-beta, `cc2962eb0817f4a912a3d6271434f7969b019b34` | Read-only musical reference. Its guide describes 18-step zeibekiko and dromoi including Hijaz, Ousak, Rast, Sabah and Hijkar. Its source models a double-course bouzouki, shorter baglamas accompaniment and low/high tom colours for toumbeleki. Camel Groove is GPL-3.0-only with component notices. All Palio pattern, bass and chord entries here were written for JAMTRACK. No code, assets or music were imported from Camel Groove or commercial projects. [User guide](https://github.com/JiannisCamel/camel-groove/blob/cc2962eb0817f4a912a3d6271434f7969b019b34/docs/CAMEL-XOX_USER_GUIDE.md) · [Synthesis sources](https://github.com/JiannisCamel/camel-groove/tree/cc2962eb0817f4a912a3d6271434f7969b019b34/firmware/src/dsp) · [Licensing](https://github.com/JiannisCamel/camel-groove/blob/cc2962eb0817f4a912a3d6271434f7969b019b34/LICENSING.md) |
