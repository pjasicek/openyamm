"""Builds the reference sheet attached to the Codex run (refs/).

python3 -I make_refs.py
  refs/refs_hud.png  top row: the engine's HD Water Walk frames 1, 3, 5, 7 (2x nearest); bottom row: the HD Fly frames
                     1 and 5 and MM9's Fleet Foot frames 1 and 6 (2x nearest), on the dark HUD-like background: the
                     framing and painting style of the neighbouring movement indicators.
"""
from pathlib import Path

from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
MM9_ICONS = ROOT / "assets_dev/worlds/mm9/icons_x2"
REFS = STUDY / "refs"
DARK = (34, 32, 36, 255)


def main():
    REFS.mkdir(exist_ok=True)
    rows = [
        [ICONS / f"sp27a{k}0.png" for k in (1, 3, 5, 7)],
        [ICONS / "sp21a10.png", ICONS / "sp21a50.png", MM9_ICONS / "fleetfoot01.png", MM9_ICONS / "fleetfoot06.png"],
    ]
    cell = 272
    sheet = Image.new("RGBA", (cell * 4, cell * 2), DARK)
    for row, paths in enumerate(rows):
        for col, path in enumerate(paths):
            image = Image.open(path).convert("RGBA").resize((256, 256), Image.NEAREST)
            sheet.alpha_composite(image, (col * cell + 8, row * cell + 8))
    sheet.convert("RGB").save(REFS / "refs_hud.png")


if __name__ == "__main__":
    main()
