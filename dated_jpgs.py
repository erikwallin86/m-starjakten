"""Copy the TV slides (build/info_png/*.png, from `make png`) to build/info_jpg/*.jpg
with EXIF dates one minute apart, so photo apps (Google Photos) sort them in the right order.

Run: uv run --with pillow dated_jpgs.py
"""
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image

SRC = Path("build/info_png")
OUT = Path("build/info_jpg")
START = datetime(2026, 12, 31, 18, 0)


def main():
    pngs = sorted(SRC.glob("*.png"))
    if not pngs:
        raise SystemExit("No images in build/info_png, run `make png` first")
    OUT.mkdir(exist_ok=True)
    for i, png in enumerate(pngs):
        stamp = (START + timedelta(minutes=i)).strftime("%Y:%m:%d %H:%M:%S")
        exif = Image.Exif()
        exif[0x0132] = stamp                      # DateTime
        exif.get_ifd(0x8769)[0x9003] = stamp      # DateTimeOriginal
        exif.get_ifd(0x8769)[0x9004] = stamp      # DateTimeDigitized
        Image.open(png).convert("RGB").save(OUT / f"{png.stem}.jpg", quality=92, exif=exif)
    print(f"{OUT}/ ({len(pngs)} jpg)")


if __name__ == "__main__":
    main()
