
from pathlib import Path
from PIL import Image

ROOT = Path("static/images")
EXTENSIONS = {".png", ".jpg", ".jpeg"}

for path in ROOT.rglob("*"):
    if path.suffix.lower() not in EXTENSIONS:
        continue

    try:
        with Image.open(path) as img:
            if img.mode not in ("RGB", "RGBA"):
                img = img.convert("RGBA" if "A" in img.getbands() else "RGB")

            output = path.with_suffix(".webp")
            img.save(
                output,
                "WEBP",
                quality=82,
                method=6
            )

            print(f"Converted: {path} -> {output}")

    except Exception as error:
        print(f"Skipped {path}: {error}")
