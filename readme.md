# Mega Man: PoN & LoN English localization

This repository holds the source code for the English fan localization patches for *Mega Man: Phantom of the Network* and *Mega Man: Legend of the Network* by The Rockman EXE Zone.

**Looking for the download link? Grab the patch from [The Rockman EXE Zone](https://www.therockmanexezone.com/general/2024/05/25/mega-man-phantom-of-the-network-and-mega-man-legend-of-the-network-english-localization-patches-now-available/)!**

## Reporting Bugs

Please report any bugs and suggestions in the project topic on The Rockman EXE Zone Forums:

[forums.therockmanexezone.com/rockman-exe-phantom-of-network-legend-of-network-t-t16777.html](forums.therockmanexezone.com/rockman-exe-phantom-of-network-legend-of-network-t-t16777.html)

## Credits

 *  **[MegaRockEXE](https://x.com/megarock_exe)** - Logo Design
 *  **[MidniteW](https://x.com/MidniteW)** - Editing, Promo Artwork
 *  **[Midori Woodley](https://x.com/megamantad)** - Translation
 *  **[Prof. 9](https://x.com/Prof9)** - Programming, Editing

## Setup

Building is supported on Windows only.

1. Install dependencies:
  * Git
  * Rust
  * Python 3
  * .NET SDK
  * 7-Zip
  * (Optional) DoJa-5.1 i-appli Development Kit
2. Run `setup.bat` to build dependencies.
3. Place the unmodified game files for PoN and LoN in the `PoN_in` and/or `LoN_in` folders respectively.
4. (Optional) Place Locale Emulator in `tools\locale_emulator`.
4. If needed, modify paths in `env.bat`.

## Building

After following the above setup steps, run one of the following commands.
This will build the modified files in `PoN_out` or `LoN_out` folders respectively.

| Command           | Description |
| ----------------- | ---------------------------------------------------------------- |
| `build_pon`       | Build English translation for PoN which uses TREZ servers.       |
| `build_pon local` | Build English translation for PoN which uses a localhost server. |
| `build_pon jp`    | Build Japanese patch for PoN which uses TREZ servers.            |
| `build_pon clean` | Delete PoN all output build and temp files.                      |
| `build_lon`       | Build English translation for PoN which uses TREZ servers.       |
| `build_lon local` | Build English translation for PoN which uses a localhost server. |
| `build_lon jp`    | Build Japanese patch for PoN which uses TREZ servers.            |
| `build_lon clean` | Delete PoN all output build and temp files.                      |

Three build targets are supported:

* The default target builds the English translation which uses TREZ servers for online functionality. Currently only PoN Ranking is supported; save file upload/download is not supported.
* `local` builds the English translations but communicates with a localhost server instead. Which you have to provide yourself.
* `jp` builds a patch for the Japanese version without applying the English translation. This adds new features like Buster MAX Mode and background scrolling, as well as various bug fixes.

Note: If there is already a `.sp` file present in `PoN_out/sp` or `LoN_out/sp`, the save file from the existing `.sp` file will be copied over.
However, note that calling `build_pon clean` or `build_lon clean` will delete the `.sp` file!

## Legal

See `license.txt` for this project's license terms.

This project is not endorsed by or affiliated with Capcom in any way.
Mega Man and Mega Man Battle Network are registered trademarks of Capcom.
All rights belong to their respective owners.
