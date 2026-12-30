# Licensing

| What | Licence | Where |
| --- | --- | --- |
| JAMTRACK by Philip Bos and the original Magkiko arrangement, application changes, tools, tests and guide text | MIT | `app/`, `tools/` and documentation text |
| The factory drum samples (synthesized by `tools/make_kits.py`; nothing recorded) | CC0-1.0 | `app/dsp/kits_data.h` |
| The companion app's own code | MIT | `companion/*.js`, `companion/lib/`, `companion/*.html`, `*.css` |
| From ECHOFIELD (MIT, the same author): the sample codec, the stylesheet, the flasher, the screen page, the kit's bank design | MIT | `companion/lib/efcodec.js`, `companion/app.css`, `companion/flasher/`, `companion/screen.js`, `app/kit.c`, `app/dsp/adpcm.h` |
| fm1-base (platform, simulator, build) and felucca-bsp (chip, board, update loader) | MPL-2.0 | `base/` (git submodule, pinned) |
| fm1-base's installer, package, port and mirror code, unchanged | MPL-2.0 | `companion/vendor/fm1-base/` (`UPSTREAM_COMMIT`, `LICENSE-MPL-2.0`) |
| JieLi AC79 SDK files the package build takes | Apache-2.0 | fetched by the build, never committed |
| Fonts in the firmware (fm1-base's: Barlow) | SIL OFL 1.1 | `base/assets/fonts/` |

MPL-2.0 applies file by file: changes to those files are published under MPL-2.0; JAMTRACK's own files stay MIT. A
firmware package (`.fwsc`) contains all of the above compiled together; its licence texts are these files.

No recorded drum sample, no other firmware's code and no other product's patterns are in JAMTRACK’s original factory content. Kit names that
recall classic drum machines (LM-80, RHYTHM BOX, 808) describe a character; the sounds are made from scratch.

## README cover

The [Magkiko cover](docs/img/magkiko-cover.jpg) adapts *Piraeus Quartet* by an unknown photographer. Wikimedia Commons credits the scan to *Fünf Griechen in der Hölle*, Trikont LC 4270 (1982). The adaptation keeps the full photograph, scales and tones it, and adds original typography and a diagram of the nine-eighth pulse. The cover is distributed under the Free Art License. [Original photograph and source record](https://commons.wikimedia.org/wiki/File:Piraeus_Quartet.jpg) · [Free Art License](https://artlibre.org/licence/lal/en/)

The [F161 screen](docs/img/palio-home.png) was captured from the public native simulator.
