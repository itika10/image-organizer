"""Create messy sample images in ``incoming/`` for trying out organize.py.

Includes valid files with messy names plus files that should be skipped:
unknown type, no device name, two image types, a duplicate output,
a corrupted image, and a non-image file.
"""

from pathlib import Path
from PIL import Image

incoming_dir = Path("incoming")
incoming_dir.mkdir(exist_ok=True)

fake_images = [
    ("iPhone10 Hero .JPG",      1600, 900, "red"),
    ("iphone10_thumb.png",       500, 500, "blue"),
    ("Galaxy S9 hero.jpeg",     1400, 800, "green"),
    ("galaxys9-Thumbnail.PNG",   400, 400, "orange"),
    ("airpods HERO.png",        1800, 1000, "purple"),
    ("iphone10_banner.jpg",     1000, 300, "gray"),
    ("iphone10 hero thumb.png",  1200, 900, "yellow"),
    ("iphone10 thumb thumbnail.png", 400, 400, "gray"),
    ("hero.png",                  1400, 500, "orange"),
]

for name, w, h, color in fake_images:
    img = Image.new("RGB", (w, h), color=color)
    fmt = "JPEG" if name.lower().endswith(".jpg") or name.lower().endswith(".jpeg") else "PNG"
    img.save(incoming_dir / name, format=fmt)
(incoming_dir / "broken hero.png").write_text("I am not really an image")

(incoming_dir / "notes.txt").write_text("not an image")
print("Created test files in", incoming_dir.resolve())
