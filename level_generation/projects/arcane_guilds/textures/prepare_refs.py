"""Writes refs/<name>_src.png: each art.json source texture's x4 master, enlarged so its long side is 1024 (the
small signs and emblems are 256 at x4), as the image Codex edits.

python3 -I prepare_refs.py
"""
import json
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]


def main():
    (HERE / "refs").mkdir(exist_ok=True)
    (HERE / "raw").mkdir(exist_ok=True)
    for item in json.loads((HERE / "art.json").read_text()):
        source = ROOT / "assets_source/worlds" / item["world"] / "textures_x4" / f"{item['source']}.png"
        image = Image.open(source).convert("RGB")
        scale = 1024 / max(image.size)
        if scale > 1:
            image = image.resize((round(image.width * scale), round(image.height * scale)), Image.LANCZOS)
        image.save(HERE / "refs" / f"{item['name']}_src.png")
        print(item["name"], image.size)


if __name__ == "__main__":
    main()
