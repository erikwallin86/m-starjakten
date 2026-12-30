"""Export the TV slides (build/info_png/*.png, from `make png`) for showing from a phone.

  build/mastarjakten.pptx     one full-bleed image per 16:9 slide; upload to Google Drive,
                              open in Google Slides and present/cast from the phone
  build/info_jpg/*.jpg        same images with EXIF dates one minute apart, so photo apps
                              (Google Photos) sort them in the right order

Run: uv run --with python-pptx --with pillow slides_export.py
"""
from datetime import datetime, timedelta
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.util import Emu

SRC = Path("build/info_png")
START = datetime(2026, 12, 31, 18, 0)


def main():
    pngs = sorted(SRC.glob("*.png"))
    if not pngs:
        raise SystemExit("No images in build/info_png, run `make png` first")

    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
    blank = prs.slide_layouts[6]
    for png in pngs:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(png), 0, 0, prs.slide_width, prs.slide_height)
    prs.save("build/mastarjakten.pptx")
    print("build/mastarjakten.pptx")

    out = Path("build/info_jpg")
    out.mkdir(exist_ok=True)
    for i, png in enumerate(pngs):
        stamp = (START + timedelta(minutes=i)).strftime("%Y:%m:%d %H:%M:%S")
        img = Image.open(png).convert("RGB")
        exif = Image.Exif()
        exif[0x0132] = stamp                      # DateTime
        exif.get_ifd(0x8769)[0x9003] = stamp      # DateTimeOriginal
        exif.get_ifd(0x8769)[0x9004] = stamp      # DateTimeDigitized
        img.save(out / f"{png.stem}.jpg", quality=92, exif=exif)
    print(f"{out}/ ({len(pngs)} jpg)")


if __name__ == "__main__":
    main()
