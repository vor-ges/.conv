# .conv

[日本語](README.ja.md)

A Windows tool that converts image, audio, and video file extensions on the spot from Explorer's right-click menu.

```
.conv
 ├─ .png         ← conversion targets (the same format as the source is not shown)
 ├─ .webp
 ├─ .tiff
 └─ setting      ← quality mode switch
     ├─ best ●
     └─ standard
```

- Does not stay resident; it detects the source extension automatically and shows the conversion targets
- Quality mode (best / standard) can be switched from the menu
- No administrator privileges required (registry use is `HKCU` only)

## Supported formats

### Images

| Right-clickable extensions | Targets shown in `.conv` |
|---|---|
| jpg, jpeg, png, webp, tiff, tif, jfif, svg | jpg, png, webp, tiff (excluding itself) |

- `jfif` and `svg` are **source only**
- `jpeg` is treated as the same format as `jpg`, and `tif` as `tiff`
- `svg` is rasterized on output (2x size by default). Raster images cannot be converted to SVG

### Audio

| Right-clickable extensions | Targets shown in `.conv` |
|---|---|
| ogg, wav, mp3, m4a, aac | ogg, wav, mp3, m4a, aac (excluding itself) |

### Video

| Right-clickable extensions | Targets shown in `.conv` |
|---|---|
| mp4, mkv, mov | mp4, mkv, mov (excluding itself) |

## Requirements

- Windows 10 / 11
- [Python 3](https://www.python.org/)

Required Python packages are installed automatically by the installer.

| Package | Purpose |
|---|---|
| Pillow | Image conversion |
| PyMuPDF | Loading SVG |
| imageio-ffmpeg | Audio conversion (if `ffmpeg` is on PATH, that is preferred) |

## Installation

1. Place this folder wherever you like, and do not move it once decided.
2. Double-click `install.py`, or run "py install.py" in PowerShell opened in this folder.
3. When "インストール完了。" is displayed, it is done.

### On Windows 11

On Windows 11, `.conv` appears under **"Show more options"** in the right-click menu (or `Shift + F10`).

## How to use

### Converting

1. Right-click the file you want to convert
2. Select `.conv`
3. Select the target extension

The converted file is created in the same folder as the original.

- The original file is not deleted
- If a file with the same name exists, it is not overwritten; a sequence number is added like `name_1.ext`, `name_2.ext`
- If it fails, the reason is shown in a message box

### Switching quality

Select **best** or **standard** from **setting** at the bottom of `.conv`.
The ● in the menu moves to the selected one (reopen the menu to see it reflected).

The setting is saved in the registry (`Mode` under `HKEY_CURRENT_USER\Software\dotconv`) and **applies immediately from the next conversion**. No reinstall needed.
Re-running `install.py` keeps the current mode. If unset, it is best.

## Uninstall

Double-click `uninstall.py` (if it does not run, `py uninstall.py`).
The right-click menu and quality setting (registry) are removed.
Installed Python packages remain; delete them with `pip uninstall pillow pymupdf imageio-ffmpeg` if not needed.

## Conversion specifications

| Target | best (default) | standard |
|---|---|---|
| jpg | Quality 100, 4:4:4 | Quality 95 |
| webp | **Lossless** | Quality 90 |
| png | Lossless | Lossless |
| tiff | Lossless (LZW compression) | Lossless (LZW compression) |
| wav | **24bit PCM (lossless)** | 16bit PCM |
| m4a | **ALAC (lossless)** | AAC 192 kbps |
| mp3 | 320 kbps (max) | VBR high quality (`-q:a 2`) |
| aac | AAC 320 kbps | AAC 192 kbps |
| ogg | Vorbis highest quality (`-q:a 10`) | Vorbis `-q:a 5` |

- jpg fills transparent parts with a white background. jpg and webp carry over Exif
- Even at quality 100, there is slight degradation due to re-encoding
- Audio carries over metadata (tags); album art is removed
- best produces considerably larger files than standard
- Settings not in the menu, such as the SVG scale (`SVG_SCALE`), can be changed at the top of `conv.py`

## Video conversion

Video is processed in the following order.

Combinations that allow lossless container swapping are as follows (when **all** video and audio match).

| Target | Swappable video | Swappable audio |
|---|---|---|
| mp4 | h264, hevc, mpeg4, av1 | aac, mp3, ac3, eac3 |
| mov | h264, hevc, mpeg4 | aac, mp3, alac, ac3, pcm |
| mkv | h264, hevc, mpeg4, vp8, vp9, av1 | aac, mp3, opus, vorbis, ac3, eac3, flac, alac, dts, pcm |

Re-encoding settings when lossless swapping is not possible.

| Target | best | standard |
|---|---|---|
| mp4 / mkv / mov | H.264 CRF 12 (preset slow) + AAC 320 kbps | H.264 CRF 23 (preset medium) + AAC 192 kbps |

- During conversion, ffmpeg progress is shown in a black window. **Closing the window cancels** it
- When re-encoding, video becomes 8bit 4:2:0 (10bit, HDR, and 4:4:4 video will change). Video with odd width or height is trimmed by 1px to make it even
- Only the first video track is kept; all audio tracks are carried over. Subtitles, data, and thumbnail images are not included

## Known limitations

- Running with multiple files selected launches processing separately for each file
- For animated webp and multi-page tiff, only the first frame/page is converted
- SVG may not reproduce complex filters or embedded fonts
- Long audio files show nothing until conversion finishes
- Converting to lossy formats such as mp3 and aac loses some quality even with best
- The menu registers the path of `conv.py`, so if you move the folder, re-run `install.py`
- Selecting multiple videos starts multiple conversions at once and makes the PC heavy. One at a time is recommended
- Video re-encoding is done on the CPU

## Troubleshooting

| Symptom | Fix |
|---|---|
| Double-clicking `install.py` does nothing | Open Command Prompt or PowerShell in this folder and run `py install.py` |
| `pythonw.exe が見つかりません` | Run `install.py` with the regular Python from python.org |
| `.conv` does not appear in the menu | On Windows 11, check inside "Show more options". If still missing, re-run `install.py` |
| ● does not move | Close the menu and reopen it. If still unchanged, re-run `install.py` |
| `Failed` or pip errors appear | Check the network connection and re-run `install.py` |
| Video conversion does not finish | Re-encoding takes time. Check the progress in the black window (`time=` / `speed=`). If in a hurry, use standard or a format that allows container swapping |
| Errors converting mp3 / ogg | Check the displayed content. If another `ffmpeg` is on PATH, that one is preferred |

## File structure

```
.conv/
├─ conv.py        Conversion core / right-click menu registration and quality setting
├─ install.py     Installer
├─ uninstall.py   Uninstaller
└─ README.md
```

## How it works

`install.py` registers `HKCU\Software\Classes\SystemFileAssociations\.ext\shell\conv` for each target extension.
Each target's command is `pythonw.exe conv.py "%1" target-extension`, and quality switching is `pythonw.exe conv.py --set best|standard`.
When `--set` runs, it saves the current mode and rewrites the menu display name (position of ●).

## Author

- vor_ges
- nur_ieren

## License

This project is distributed under the [PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0) (SPDX: `PolyForm-Noncommercial-1.0.0`).

- Noncommercial use, modification, and redistribution are permitted for personal use, hobbies, research, educational institutions, nonprofit organizations, and public institutions.
- Commercial use, including use for business purposes by companies, is not permitted.
- When redistributing this software, you must include a copy of the license terms (or the URL above) and the following `Required Notice` line.
- This is a source-available license, not an open-source license as defined by the Open Source Initiative (OSI).

`Required Notice: Copyright (C) 2026 vor_ges and nur_ieren`

### Libraries used

The licenses of the main libraries used are as follows.

- [Pillow](https://github.com/python-pillow/Pillow): HPND
- [PyMuPDF](https://github.com/pymupdf/PyMuPDF): AGPL-3.0 (commercial license also offered)
- [imageio-ffmpeg](https://github.com/imageio/imageio-ffmpeg): BSD-2-Clause (bundled FFmpeg is subject to FFmpeg's license separately)
