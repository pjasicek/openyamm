#!/usr/bin/env python3
"""Codex-painted silhouette cards for Kore's species (lane P, route T: Kore has no sprites, so a painted card stands
where MM8's pipeline read a sprite; prepare.py takes its alpha as the crown envelope, review.py shows it beside the
model, and the sculpt species trace their limbs and pads from it).

  paint_silhouettes.py gen <id> [<id> ...]   one Codex session a species (codex_slot.sh), in parallel: a single tree,
                                             side view at eye level, on a flat pure blue screen (pink and white
                                             blossom would key badly against magenta), saved as
                                             silhouettes/raw/<id>_blue.png; the brief beside it (<id>_prompt.txt)
  paint_silhouettes.py cut <id> [<id> ...]   silhouettes/<id>.png (RGBA, the tree cropped, 4 px margin): alpha from the
                                             blue screen (blueness = B - max(R, G)), edge texels take the nearest
                                             solid colour (no blue fringe), specks under 40 px dropped

The intended views are the references (kore/views/raw/first_v5_apiary.png for the blossom, first_v8_white_hart.png
for the willow), with kore/art/STYLE.md's look."""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
RAW = HERE / 'silhouettes' / 'raw'
SLOT = REPO / 'level_generation/creatures/claude_shared/codex_slot.sh'
VIEWS = REPO / 'level_generation/projects/web_world2/kore/views/raw'

STYLE = ('Matte gouache and oil, like a hand-painted animation background plate: broad confident shapes, soft edges, '
         'visible brushwork, natural restrained colour (real leaf greens, grey-greens, ochres). NOT anime, NOT a glossy '
         '3D render, NOT a candy or pastel poster; no glitter, sparkles or neon.')

TREES = {
    'blossom': (VIEWS / 'first_v5_apiary.png',
                'ONE old orchard blossom tree like the ones in the attached painting (an apple or cherry orchard kept '
                'for a thousand years): a short thick gnarled trunk with ridged grey-brown bark and patches of green '
                'moss, leaning a little, forking low (at about a third of the tree\'s height) into three or four thick '
                'crooked limbs that spread wide and up; a broad rounded umbrella crown a little wider than the tree is '
                'tall, densely covered in clusters of five-petal blossom, mostly soft pink with some white clusters, '
                'with fresh green leaves showing between them; the crown\'s underside open enough to see the limbs. '
                'The tree is about 8.5 m tall and 9 m across.'),
    'willow': (VIEWS / 'first_v8_white_hart.png',
               'ONE weeping willow like the ones on the river bank in the attached painting: a short thick trunk with '
               'furrowed bark forking at about a quarter of its height into a few limbs that arch up and out; a tall '
               'domed crown made entirely of long hanging curtains of fine narrow yellow-green leaves on thin '
               'drooping twigs, falling from the very top of the crown in layered cascades down to near the ground '
               '(the curtains end about a sixth of the height above the ground), the trunk visible between the '
               'curtains at the bottom. No rounded leafy clumps anywhere: every part of the crown is hanging strands. '
               'The tree is about 11.5 m tall and 11 m across.'),
}

BRIEF = """# Silhouette card for a game tree (Codex image generation brief)

The attached image is the target painting of the place where this tree grows. Match its painting style and the look
of its trees of this kind. {style}

Produce ONE new image with your built-in image generation tool: a single tree, described below, as a clean cut-out
card for a game's tree pipeline (its outline becomes the 3D tree's crown envelope).

TREE: {what}

Hard rules for the image:
- Square image (1024 x 1024). The background is a perfectly uniform, opaque, flat RGB(0, 0, 255) pure blue
  everywhere, including every hole between branches and leaves. No gradient, texture, sky, ground, grass, soil,
  fallen petals, shadow, other trees, border, text or labels.
- Exactly one tree, seen from the side at eye level (no perspective from above or below), centred, upright, the whole
  tree in the frame: the foot of the trunk (with its root flare) near the bottom edge, the crown's top near the top
  edge, filling about 90 % of the image height, nothing touching the image edges.
- Soft even daylight from the upper left. No blue reflections, rims or haze on the tree. Clean, lightly antialiased
  contours.

Save the result as a PNG to {out} (copy it there from where the image tool writes it). Generate once; regenerate at
most once if a hard rule is broken. Do not read or change any other file. Then stop.
"""


def gen(ids):
    RAW.mkdir(parents=True, exist_ok=True)
    jobs = []
    for sid in ids:
        ref, what = TREES[sid]
        out = RAW / f'{sid}_blue.png'
        prompt = BRIEF.format(style=STYLE, what=what, out=out)
        (RAW / f'{sid}_prompt.txt').write_text(prompt)
        cmd = [str(SLOT), 'codex', 'exec', '-c', 'model_reasoning_effort=medium', '-C', str(HERE), '-s',
               'workspace-write', '--skip-git-repo-check', '--add-dir', str(Path.home() / '.codex/generated_images'),
               '-o', str(RAW / f'{sid}_last_message.md'), '-i', str(ref)]
        log = open(RAW / f'{sid}.log', 'w')
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT, text=True, cwd=HERE)
        p.stdin.write(prompt)
        p.stdin.close()
        print('CODEX', sid, 'pid', p.pid, flush=True)
        jobs.append((sid, out, p))
    for sid, out, p in jobs:
        p.wait()
        print('CODEX', sid, 'rc', p.returncode, 'ok' if out.exists() else 'NO IMAGE', out, flush=True)


def cut(ids, limit=40.0):
    for sid in ids:
        rgb = np.asarray(Image.open(RAW / f'{sid}_blue.png').convert('RGB'), dtype=np.float32)
        blue = rgb[..., 2] - np.maximum(rgb[..., 0], rgb[..., 1])
        background = np.median(rgb[blue > 200], axis=0) if (blue > 200).any() else np.array([0, 0, 255.0])
        core = blue < limit
        nearest = ndimage.distance_transform_edt(~core, return_distances=False, return_indices=True)
        fg = rgb[nearest[0], nearest[1]]
        direction = fg - background
        alpha = np.clip(np.sum((rgb - background) * direction, axis=2) /
                        np.maximum(np.sum(direction * direction, axis=2), 1), 0, 1)
        alpha[core] = 1
        alpha[blue > 200] = 0
        alpha[alpha < 0.06] = 0
        labels, _ = ndimage.label(alpha > 0)
        sizes = np.bincount(labels.ravel())
        small = sizes < 40
        small[0] = False
        alpha[small[labels]] = 0
        colour = np.where(core[..., None], rgb, fg)
        rgba = np.dstack((np.rint(colour), np.rint(alpha * 255))).astype(np.uint8)
        rgba[alpha == 0, :3] = 0
        im = Image.fromarray(rgba, 'RGBA')
        im = im.crop(im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox())
        pad = Image.new('RGBA', (im.width + 8, im.height + 8), (0, 0, 0, 0))
        pad.alpha_composite(im, (4, 4))
        path = HERE / 'silhouettes' / f'{sid}.png'
        pad.save(path)
        a = np.asarray(pad.getchannel('A')) > 128
        print('CUT', sid, path, 'size', pad.size, 'width/height', round(a.any(0).sum() / a.any(1).sum(), 3))


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('gen', 'cut'):
        raise SystemExit(__doc__)
    (gen if sys.argv[1] == 'gen' else cut)(sys.argv[2:])
