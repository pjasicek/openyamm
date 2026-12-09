"""The x4 masters of a few textures side by side with a native-pixel grid every 16 native pixels (labelled), to read
edit boxes off.

python3 -I grid_view.py <world> <out.png> <name> [<name> ...]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]


def main():
    world, out, names = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    images = []
    for name in names:
        image = Image.open(ROOT / "assets_source/worlds" / world / "textures_x4" / f"{name}.png").convert("RGB")
        scale = 512 / max(image.size)
        image = image.resize((round(image.width * scale), round(image.height * scale)))
        draw = ImageDraw.Draw(image)
        step = 16 * 4 * scale
        for i in range(1, int(image.width / step) + 1):
            draw.line([(i * step, 0), (i * step, image.height)], fill=(255, 255, 0), width=1)
            draw.text((i * step + 2, 2), str(i * 16), fill=(255, 255, 0))
        for j in range(1, int(image.height / step) + 1):
            draw.line([(0, j * step), (image.width, j * step)], fill=(0, 255, 255), width=1)
            draw.text((2, j * step + 2), str(j * 16), fill=(0, 255, 255))
        draw.text((4, image.height - 14), name, fill=(255, 0, 255))
        images.append(image)
    sheet = Image.new("RGB", (sum(i.width + 8 for i in images), max(i.height for i in images)), (30, 30, 30))
    x = 0
    for image in images:
        sheet.paste(image, (x, 0))
        x += image.width + 8
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)


if __name__ == "__main__":
    main()
