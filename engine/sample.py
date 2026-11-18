"""Clearly labelled synthetic fixtures for engineering validation only."""

from pathlib import Path

from PIL import Image, ImageDraw


def create_sample_reference(path: str | Path) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1600, 1000), "white")
    draw = ImageDraw.Draw(image)
    draw.rectangle((120, 120, 1480, 880), outline=(30, 30, 30), width=8)
    draw.text((300, 420), "SYNTHETIC SAMPLE ASSET", fill=(20, 20, 20))
    draw.text((350, 500), "NOT AN ORIGINAL GARMENT REFERENCE", fill=(180, 0, 0))
    image.save(destination, format="PNG")
    return destination
