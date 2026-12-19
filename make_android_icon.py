"""Generate matching Android PNG and Windows ICO launcher assets."""
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    size = 512
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((8, 8, 504, 504), radius=110, fill=(24, 93, 111, 255))

    # Ruler: distinct even at small desktop-icon sizes.
    draw.rounded_rectangle((86, 92, 426, 192), radius=22, fill=(255, 255, 255, 255))
    for x, length in ((132, 39), (177, 25), (222, 39), (267, 25), (312, 39), (357, 25)):
        draw.line((x, 95, x, 95 + length), fill=(24, 93, 111, 255), width=10)

    # Two-way conversion arrows.
    white = (255, 255, 255, 255)
    draw.rounded_rectangle((105, 279, 376, 315), radius=15, fill=white)
    draw.polygon(((367, 249), (425, 297), (367, 345)), fill=white)
    draw.rounded_rectangle((136, 383, 407, 419), radius=15, fill=white)
    draw.polygon(((145, 353), (87, 401), (145, 449)), fill=white)

    root = Path(__file__).resolve().parent
    image.resize((256, 256), Image.Resampling.LANCZOS).save(root / "android_icon.png")
    image.save(root / "unit-convert.ico", format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])


if __name__ == "__main__":
    main()
