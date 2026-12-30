# FM-1 hardware and recovery

For the public browser edition, reopen the same local address and browser profile to return to your saved session. Everything below concerns a physical FM-1.

## Identify the package and the unit

The public Palio target retains JAMTRACK’s USB and package identifiers. A product name, version string or file size alone cannot identify the arrangement inside. Record the source commit and digest of the exact package you intend to use. The local companion flasher starts with the **upstream 160-preset JAMTRACK v0.2.3 package**. The public Magkiko target is a separate build. [Public target build](PHASE3.md#fm-1-target-cross-build)

M-VAVE documents multiple FM-1 flash parts, including `856014` and `B36014`. Establish the actual chip and the compatibility of the exact build. Keep a verified full backup of that unit with its metadata in private storage. Export any user jams you want to carry between compatible JAMTRACK versions through the companion’s Library. [M-VAVE compatibility notice](https://forum.m-vave.com/topic/89) · [M-Flasher usage](https://github.com/tidelands/m-flasher/blob/main/docs/usage.md)

## If an update was interrupted

| What you see | Where to start |
| --- | --- |
| Upstream JAMTRACK companion reports **the update loader** | Its **Resume** action is intended for an interrupted companion install. Check the package identity and which update path was in use before proceeding. |
| The screen shows **SAFE MODE** | The pinned platform keeps USB available in safe mode. Use the recovery instructions for the running loader and the exact package. |
| The instrument appears only in ROM download mode | Identify the FM-1 by product and USB port. Have the unit-specific full backup ready. Consult the maintained M-Flasher guide for supported recovery before selecting any operation. |
| The goal is to return to stock | Obtain a compatible stock package and its instructions from M-VAVE. Preserve user data first. Stock firmware and JAMTRACK use different application data formats. |

Upstream documents its loader, safe mode and last-resort board recovery separately. [JAMTRACK v0.2.3 recovery guide](https://github.com/Philip-Bos/jamtrack-fm1/blob/v0.2.3/docs/RECOVERY.md) · [M-VAVE downloads](https://www.m-vave.com/download)
