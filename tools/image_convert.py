"""Convert image files to another format. Used from the Explorer context menu.

Usage: pythonw imageconvert.py <format> <quality> <file> [file ...]
  format : png | jpg | webp | avif | bmp | tiff | ico | gif
  quality: 1-100 (100 = keep original quality / lossless when supported)
"""
import sys
import ctypes
from pathlib import Path

from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass

RAW_EXT = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2", ".raf", ".pef", ".srw"}


def load(path: Path) -> Image.Image:
    if path.suffix.lower() in RAW_EXT:
        import rawpy
        with rawpy.imread(str(path)) as raw:
            rgb = raw.postprocess(use_camera_wb=True, output_bps=8)
        return Image.fromarray(rgb)
    img = Image.open(path)
    img = ImageOps.exif_transpose(img)
    return img


def unique_target(src: Path, ext: str) -> Path:
    target = src.with_suffix("." + ext)
    n = 1
    while target.exists():
        target = src.with_name(f"{src.stem} ({n}).{ext}")
        n += 1
    return target


def convert(src: Path, fmt: str, q: int) -> Path:
    img = load(src)
    ext = {"jpg": "jpg", "tiff": "tif"}.get(fmt, fmt)
    target = unique_target(src, ext)
    exif = img.info.get("exif")
    kw = {}

    if fmt == "jpg":
        if img.mode not in ("RGB", "L"):
            bg = Image.new("RGB", img.size, "white")
            rgba = img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[-1])
            img = bg
        kw = dict(quality=q, subsampling=0 if q >= 90 else 2, optimize=True)
        save_fmt = "JPEG"
    elif fmt == "webp":
        kw = dict(lossless=True) if q >= 100 else dict(quality=q, method=6)
        save_fmt = "WEBP"
    elif fmt == "avif":
        kw = dict(quality=q)
        save_fmt = "AVIF"
    elif fmt == "png":
        kw = dict(optimize=True)
        save_fmt = "PNG"
    elif fmt == "bmp":
        if img.mode not in ("RGB", "RGBA", "L", "P", "1"):
            img = img.convert("RGB")
        save_fmt = "BMP"
    elif fmt == "tiff":
        kw = dict(compression="tiff_lzw")
        save_fmt = "TIFF"
    elif fmt == "ico":
        img = img.convert("RGBA")
        kw = dict(sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
        save_fmt = "ICO"
    elif fmt == "gif":
        img = img.convert("RGB").convert("P", palette=Image.Palette.ADAPTIVE)
        save_fmt = "GIF"
    else:
        raise ValueError(f"Unsupported format: {fmt}")

    if exif and save_fmt in ("JPEG", "WEBP", "AVIF", "PNG", "TIFF"):
        kw["exif"] = exif
    img.save(target, save_fmt, **kw)
    return target


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 1
    fmt, q = sys.argv[1].lower(), int(sys.argv[2])
    errors = []
    for f in sys.argv[3:]:
        try:
            convert(Path(f), fmt, q)
        except Exception as e:  # noqa: BLE001
            errors.append(f"{Path(f).name}: {e}")
    if errors:
        ctypes.windll.user32.MessageBoxW(0, "\n".join(errors), "Convert image - error", 0x10)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
