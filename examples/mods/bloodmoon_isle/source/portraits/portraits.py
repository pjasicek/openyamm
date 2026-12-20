#!/usr/bin/env python3
"""Ysolde the moon hunter's 56 portrait frames for the Bloodmoon Isle example mod.

The route of the repository's PC portraits (devdocs/modding/PCS_AND_PAPERDOLLS.md, "A new PC on an existing doll"),
cut down to what runs on a clean checkout: one Codex identity master, two Codex sheets of 28 slots drawn over a
shipped template family, and an extraction that registers every cell to the template frame with one head scale.

Commands (run from anywhere; paths are found from this file):

  prepare      template sheets A and B and the doll head from the template family (7pc07, whose doll she wears)
  run <job>    one Codex image job: identity, A or B (bash run_codex.sh <job> does the same in the background)
  extract      split raw_A.png and raw_B.png into frames/bloodmoon_isle_hunter01..56.png
  placeholder  frames derived from the template family by a scripted tint (when Codex is not available)
  sheet        review sheets of the frames over grey and dark
  install      copy the frames into the mod's assets/icons_x2/ (lower case, 0644)

Needs Python 3 with Pillow, NumPy and SciPy, and the `codex` CLI for `run`.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
MOD = HERE.parents[1] / "mods" / "bloodmoon_isle"
ICONS = REPO / "assets_dev" / "engine" / "icons_x2"

TEMPLATE = "7pc07-"
PREFIX = "bloodmoon_isle_hunter"
FRAME_W, FRAME_H = 118, 158
SLOT_W, SLOT_H = 156, 182
INSET_X, INSET_Y = 19, 12
COLUMNS, ROWS = 7, 4
SLOTS = 56
# One head size for all 56 frames: the median template fit times this (the playbook's head_fit).
HEAD_FIT = 0.96
# Ducking slots: aligned on the crown, so the head sinks out of the window as the template's does.
CROWN_SLOTS = {35, 36}


def template_frame(slot):
    return Image.open(ICONS / f"{TEMPLATE}{slot:02d}.png").convert("RGBA")


def sheet_slots(sheet):
    return range(1, 29) if sheet == "A" else range(29, 57)


def prepare(_args):
    for sheet in ("A", "B"):
        canvas = Image.new("RGBA", (COLUMNS * SLOT_W, ROWS * SLOT_H), (0, 0, 0, 0))

        for index, slot in enumerate(sheet_slots(sheet)):
            x = (index % COLUMNS) * SLOT_W + INSET_X
            y = (index // COLUMNS) * SLOT_H + INSET_Y
            canvas.alpha_composite(template_frame(slot), (x, y))

        canvas.save(HERE / f"template_{sheet}.png")

    # Framing and style of the identity master: the template's resting face, four times its size.
    template_frame(1).resize((FRAME_W * 4, FRAME_H * 4), Image.LANCZOS).save(HERE / "template_01_x4.png")
    print("wrote template_A.png, template_B.png, template_01_x4.png")


JOBS = {
    "identity": ("brief_identity.md", ["template_01_x4.png", "doll_head.png"], "identity.png"),
    "A": ("brief_A.md", ["template_A.png", "identity.png"], "raw_A.png"),
    "B": ("brief_B.md", ["template_B.png", "identity.png", "raw_A.png"], "raw_B.png"),
}


def run(args):
    brief, inputs, output = JOBS[args.job]
    rel = HERE.relative_to(REPO)

    for name in inputs:
        if not (HERE / name).exists():
            sys.exit(f"missing input {name}: run the earlier step first")

    prompt = (f"Follow the brief in {rel / brief} exactly. The attached images are its inputs in order. Produce the "
              "image with your built-in image generation tool and save it as specified.")
    command = ["codex", "exec", prompt, "-c", "model_reasoning_effort=medium", "-C", str(REPO), "-s",
               "workspace-write", "--add-dir", str(Path.home() / ".codex" / "generated_images"), "-o",
               str(rel / f"codex_last_message_{args.job}.md"), "-i"] + [str(rel / name) for name in inputs]

    with open(HERE / f"codex_run_{args.job}.log", "w") as log:
        result = subprocess.run(command, cwd=REPO, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)

    if not (HERE / output).exists():
        sys.exit(f"codex exited {result.returncode} without {output}; see codex_run_{args.job}.log")

    print(f"wrote {output}")


def doll_head(_args):
    # The doll's head (the body the moon hunter wears), so that her face and hair agree with her paperdoll.
    body = Image.open(ICONS / "7pc07bod.png").convert("RGBA")
    head = body.crop((0, 0, body.width, 150))
    head.resize((head.width * 3, head.height * 3), Image.LANCZOS).save(HERE / "doll_head.png")
    print("wrote doll_head.png")


def alpha_of(image):
    return np.asarray(image.getchannel("A"), dtype=np.uint8)


def bbox(alpha, threshold=32):
    ys, xs = np.nonzero(alpha >= threshold)

    if len(xs) == 0:
        return None

    return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1


def split_sheet(path, count=28):
    """The 28 portraits of a generated sheet in reading order, each cropped to its alpha."""
    image = Image.open(path).convert("RGBA")
    mask = alpha_of(image) >= 32
    labels, found = ndimage.label(ndimage.binary_dilation(mask, iterations=3))
    sizes = ndimage.sum(mask, labels, range(1, found + 1))
    keep = sorted(range(1, found + 1), key=lambda label: -sizes[label - 1])[:count]

    if len(keep) < count or sizes[keep[-1] - 1] < 0.1 * sizes[keep[0] - 1]:
        raise SystemExit(f"{path.name}: found {found} pieces, not {count} separate portraits")

    boxes = []

    for label in keep:
        ys, xs = np.nonzero(labels == label)
        boxes.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1, label))

    # Rows by centre height, then left to right.
    boxes.sort(key=lambda box: (box[1] + box[3]) / 2)
    rows = [boxes[index * COLUMNS:(index + 1) * COLUMNS] for index in range(ROWS)]
    ordered = []

    for row in rows:
        ordered.extend(sorted(row, key=lambda box: box[0]))

    pixels = np.asarray(image).copy()
    crops = []

    for x0, y0, x1, y1, label in ordered:
        piece = pixels[y0:y1, x0:x1].copy()
        piece[labels[y0:y1, x0:x1] != label] = 0
        crops.append(Image.fromarray(piece, "RGBA"))

    return crops


def extract(_args):
    crops = split_sheet(HERE / "raw_A.png") + split_sheet(HERE / "raw_B.png")
    fits = []
    placements = []

    for slot, crop in enumerate(crops, start=1):
        template_box = bbox(alpha_of(template_frame(slot)))
        crop_box = bbox(alpha_of(crop))
        placements.append((template_box, crop_box))

        if slot not in CROWN_SLOTS:
            fits.append((template_box[3] - template_box[1]) / (crop_box[3] - crop_box[1]))

    scale = HEAD_FIT * float(np.median(fits))
    out = HERE / "frames"
    out.mkdir(exist_ok=True)
    report = {"scale": scale, "sampling": 1.0 / scale, "frames": {}}

    for slot, (crop, (template_box, crop_box)) in enumerate(zip(crops, placements), start=1):
        piece = crop.crop(crop_box)
        width = max(1, round(piece.width * scale))
        height = max(1, round(piece.height * scale))
        piece = piece.resize((width, height), Image.LANCZOS)
        centre_x = (template_box[0] + template_box[2]) / 2
        x = round(centre_x - width / 2)
        # Bottom contact from the template frame, the crown for the ducking slots.
        y = template_box[1] if slot in CROWN_SLOTS else template_box[3] - height
        # Shifted inward to stay on the canvas sideways.
        x = min(max(x, 0), max(0, FRAME_W - width))
        frame = Image.new("RGBA", (FRAME_W, FRAME_H), (0, 0, 0, 0))
        paste_clipped(frame, piece, x, y)
        frame.save(out / f"{PREFIX}{slot:02d}.png")
        clipped = int(max(0, -x) + max(0, x + width - FRAME_W))
        report["frames"][f"{slot:02d}"] = {"x": x, "y": y, "width": width, "height": height, "clipped_x": clipped}

    (HERE / "report.json").write_text(json.dumps(report, indent=2, default=int) + "\n")
    print(f"wrote 56 frames, head scale {scale:.3f} ({1 / scale:.2f} generated pixels per frame pixel)")


def paste_clipped(frame, piece, x, y):
    left, top = max(0, -x), max(0, -y)
    right = min(piece.width, FRAME_W - x)
    bottom = min(piece.height, FRAME_H - y)

    if right > left and bottom > top:
        frame.alpha_composite(piece.crop((left, top, right, bottom)), (x + left, y + top))


def placeholder(_args):
    # The template family under a crimson moonlight grade: hair and skin pulled toward red, the shadows deepened.
    out = HERE / "frames"
    out.mkdir(exist_ok=True)

    for slot in range(1, SLOTS + 1):
        frame = np.asarray(template_frame(slot)).astype(np.float32)
        rgb = frame[..., :3]
        luma = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        tint = np.stack([luma * 1.18, luma * 0.78, luma * 0.80], axis=-1)
        rgb = np.clip(rgb * 0.45 + tint * 0.55, 0, 255)
        frame[..., :3] = rgb
        Image.fromarray(frame.astype(np.uint8), "RGBA").save(out / f"{PREFIX}{slot:02d}.png")

    print("wrote 56 placeholder frames")


def sheet(_args):
    frames = HERE / "frames"
    gap = 4
    for name, colour in (("grey", (110, 110, 110, 255)), ("dark", (20, 18, 30, 255))):
        canvas = Image.new("RGBA", (8 * (FRAME_W + gap), 7 * (FRAME_H + gap)), colour)

        for slot in range(1, SLOTS + 1):
            frame = Image.open(frames / f"{PREFIX}{slot:02d}.png").convert("RGBA")
            index = slot - 1
            canvas.alpha_composite(frame, ((index % 8) * (FRAME_W + gap), (index // 8) * (FRAME_H + gap)))

        canvas.save(HERE / f"review_{name}.png")

    print("wrote review_grey.png, review_dark.png")


def install(_args):
    target = MOD / "assets" / "icons_x2"
    target.mkdir(parents=True, exist_ok=True)

    for slot in range(1, SLOTS + 1):
        name = f"{PREFIX}{slot:02d}.png"
        shutil.copyfile(HERE / "frames" / name, target / name)
        os.chmod(target / name, 0o644)

    print(f"installed 56 frames into {target.relative_to(REPO)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("prepare").set_defaults(function=lambda args: (prepare(args), doll_head(args)))
    run_parser = commands.add_parser("run")
    run_parser.add_argument("job", choices=sorted(JOBS))
    run_parser.set_defaults(function=run)
    commands.add_parser("extract").set_defaults(function=extract)
    commands.add_parser("placeholder").set_defaults(function=placeholder)
    commands.add_parser("sheet").set_defaults(function=sheet)
    commands.add_parser("install").set_defaults(function=install)
    args = parser.parse_args()
    args.function(args)


if __name__ == "__main__":
    main()
