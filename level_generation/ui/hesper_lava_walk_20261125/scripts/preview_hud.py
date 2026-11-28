"""Previews of the Lava Walk HUD indicator.

python3 -I preview_hud.py
  previews/hud_sheet.png     three rows of eight 128 px frames on the dark HUD-like background: the engine's Water Walk
                             (spell27), MM9's Fleet Foot, the new Lava Walk; and at the right of each row frame 1 at
                             48 px (the HUD size to read at), frame numbers under the last row.
  previews/hud_loop.gif      the new loop at game pace (0.16 s a frame), 1x, beside Water Walk and Fleet Foot.
  previews/hud_loop_48.gif   the three loops at 48 px.
  previews/hud_moving.png    pixels that change anywhere in the loop (white), over the first frame (2x): the boots
                             must stay dark.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

STUDY = Path(__file__).resolve().parents[1]
ROOT = STUDY.parents[2]
ICONS = ROOT / "assets_dev/engine/icons_x2"
MM9_ICONS = ROOT / "assets_dev/worlds/mm9/icons_x2"
OUT = STUDY / "out"
PREVIEWS = STUDY / "previews"
BG = (34, 32, 36, 255)
FRAME_MS = 160


def rows():
    water = [Image.open(ICONS / f"sp27a{k + 1}0.png").convert("RGBA") for k in range(8)]
    fleet = [Image.open(MM9_ICONS / f"fleetfoot{k + 1:02d}.png").convert("RGBA") for k in range(8)]
    lava = [Image.open(OUT / f"lavawalk{k + 1:02d}.png").convert("RGBA") for k in range(8)]
    return [("Water Walk", water), ("Fleet Foot", fleet), ("Lava Walk", lava)]


def on_bg(image):
    canvas = Image.new("RGBA", image.size, BG)
    canvas.alpha_composite(image)
    return canvas


def main():
    PREVIEWS.mkdir(exist_ok=True)
    groups = rows()
    cell = 136
    sheet = Image.new("RGBA", (cell * 8 + 96, cell * 3 + 24), BG)
    draw = ImageDraw.Draw(sheet)
    for r, (name, frames) in enumerate(groups):
        for k, f in enumerate(frames):
            sheet.alpha_composite(f, (k * cell + 4, r * cell + 4))
        sheet.alpha_composite(frames[0].resize((48, 48), Image.LANCZOS), (cell * 8 + 24, r * cell + 44))
        draw.text((cell * 8 + 18, r * cell + 96), name, fill=(200, 200, 200, 255))
    for k in range(8):
        draw.text((k * cell + 62, cell * 3 + 6), f"{k + 1:02d}", fill=(200, 200, 200, 255))
    sheet.convert("RGB").save(PREVIEWS / "hud_sheet.png")

    gif, gif48 = [], []
    for k in range(8):
        strip = Image.new("RGBA", (3 * 136, 136), BG)
        small = Image.new("RGBA", (3 * 56, 56), BG)
        for r, (_, frames) in enumerate(groups):
            strip.alpha_composite(frames[k], (r * 136 + 4, 4))
            small.alpha_composite(frames[k].resize((48, 48), Image.LANCZOS), (r * 56 + 4, 4))
        gif.append(strip.convert("RGB"))
        gif48.append(small.convert("RGB"))
    gif[0].save(PREVIEWS / "hud_loop.gif", save_all=True, append_images=gif[1:], duration=FRAME_MS, loop=0)
    gif48[0].save(PREVIEWS / "hud_loop_48.gif", save_all=True, append_images=gif48[1:], duration=FRAME_MS, loop=0)

    frames = groups[2][1]
    stack = np.stack([np.asarray(f).astype(np.int32) for f in frames])
    moving = np.abs(stack - stack[0]).sum(-1).max(0) > 8
    base = np.asarray(on_bg(frames[0]).convert("RGB")).copy()
    base[moving] = (255, 255, 255)
    Image.fromarray(base).resize((256, 256), Image.NEAREST).save(PREVIEWS / "hud_moving.png")


if __name__ == "__main__":
    main()
