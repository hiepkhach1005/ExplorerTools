# ExplorerTools

Handy entries for the Windows Explorer right-click menu:

| Menu entry | What it does |
|---|---|
| **Copy file name** | Copies the file name (with extension) to the clipboard. With several files selected, one name per line. |
| **Convert image to** ▸ | Converts images to PNG, JPG, WebP, AVIF, BMP, TIFF, GIF or ICO, with a choice of quality. |

On Windows 11 the entries live in the full menu: click **Show more options** or hold **Shift** while right-clicking.

## Requirements

- Windows 10/11
- Python 3.10+ on `PATH` (`pythonw.exe` must be available)

## Install

```powershell
git clone https://github.com/hiepkhach1005/ExplorerTools.git
cd ExplorerTools
pip install -r requirements.txt
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

The script writes to `HKCU` only, so **no admin rights are needed** and it affects the current user only.

The menu runs the scripts in `tools\` directly, so **do not delete or move the project folder** after installing. If you move it or reinstall Python, run `install.ps1` again.

## Uninstall

```powershell
powershell -ExecutionPolicy Bypass -File .\uninstall.ps1
```

## Convert image to

**Input formats:** jpg, jpeg, jfif, png, webp, avif, bmp, gif, tif, tiff, ico, heic, heif and camera RAW (cr2, cr3, nef, arw, dng, orf, rw2, raf, pef, srw).

**Output formats:**

| Format | Options | Notes |
|---|---|---|
| PNG | – | Lossless |
| JPG | 100% / 90% / 80% / 60% | Transparency is flattened onto white |
| WebP | 100% / 90% / 80% / 60% | 100% = lossless |
| AVIF | 100% / 80% / 60% | |
| BMP, TIFF (LZW), GIF | – | |
| ICO | – | Contains sizes 16 to 256 px |

- The new file is saved **next to the original**, which is left untouched. If the name is taken, `name (1).jpg`, `name (2).jpg`, … is used.
- Multiple images can be converted in one go.
- Images are rotated according to EXIF. EXIF data is kept for JPG/WebP/AVIF/PNG/TIFF.
- RAW files are decoded with `rawpy` (LibRaw) using the camera white balance.
- On failure, a message box shows the file name and the error.

Command line:

```powershell
python tools\image_convert.py <png|jpg|webp|avif|bmp|tiff|gif|ico> <1-100> <file> [file ...]
python tools\image_convert.py jpg 90 "D:\Photos\IMG_4536.CR2"
```

## Project layout

```
ExplorerTools/
├─ tools/
│  ├─ copy_file_name.py   # Copy file name
│  └─ image_convert.py    # Convert image to
├─ install.ps1            # Registers the menu entries (HKCU)
├─ uninstall.ps1          # Removes them
└─ requirements.txt
```

## Registry keys

- `HKCU\Software\Classes\*\shell\CopyFileName`
- `HKCU\Software\Classes\*\shell\ImageConvert`: parent menu, filtered by extension via `AppliesTo`
- `HKCU\Software\Classes\ExplorerTools.ImageConvert\shell\*`: submenu items

## Adding a format or quality level

1. Add a row to the `$items` array in `install.ps1`.
2. For a new format, handle it in `convert()` in `tools/image_convert.py`.
3. Run `install.ps1` again.

## Notes

- `requirements.txt` pins `pillow-heif<1.9` because 1.9+ requires Pillow 13.
- Showing the entries directly in the compact Windows 11 menu would need a shell extension (IExplorerCommand) packaged as MSIX, which this project does not do.

## License

MIT, see [LICENSE](LICENSE).
