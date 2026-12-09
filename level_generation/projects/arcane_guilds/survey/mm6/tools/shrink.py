"""Copy the raw tour captures into pictures/ as 1600-wide JPEGs.

    python3 -I tools/shrink.py
"""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]


def main():
    for path in sorted((HERE / 'pictures' / 'raw').rglob('*.png')):
        image = Image.open(path).convert('RGB')
        if image.width > 1600:
            image = image.resize((1600, round(image.height * 1600 / image.width)), Image.LANCZOS)
        out = HERE / 'pictures' / f"{path.parent.name.split('_')[0]}_{path.stem[3:]}.jpg"
        image.save(out, quality=88)
        print(out.name, image.size)


if __name__ == '__main__':
    main()
