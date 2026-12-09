"""Shows tile-mode textures repeated 2 x 2 side by side, to check their seams.

python3 -I tile_preview.py <out.png> <x4 png> [...]
"""
import sys

from PIL import Image


def main():
    out, files = sys.argv[1], sys.argv[2:]
    cell = 512
    sheet = Image.new("RGB", (len(files) * (cell + 8), cell), (30, 30, 30))
    for index, path in enumerate(files):
        tile = Image.open(path).convert("RGB").resize((cell // 2, cell // 2), Image.LANCZOS)
        for x in (0, cell // 2):
            for y in (0, cell // 2):
                sheet.paste(tile, (index * (cell + 8) + x, y))
    sheet.save(out)


if __name__ == "__main__":
    main()
