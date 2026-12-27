"""A man's left hand in pose C (lhd) becomes the one of poses A and B (lhu), so cuff, sleeve, bracer and hand are the
same in every pose.

usage: python men_mm6/lhd_from_lhu.py <character row> <layer dir> [--hand-from-c --fade 8]
In place. MMerge drew the men's lhd and lhu as the same forearm (pixel for pixel down to about canvas row 356-372)
and nearly the same open hand; lhd is placed 12 px further left and is 16 px taller, with the same right and top edge.
By default lhd is lhu's painting at lhu's place (lhd is not in the masks, its extra pixels go). With --hand-from-c
only the shared forearm rows are lhu's and lhd fades over --fade rows into its own hand painted from pose C: Qwen's
pose-C hands came out with a thin pale thumb where MMerge's outline cut them, and once with another bracer.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import poses  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('row', type=int)
ap.add_argument('layer_dir')
ap.add_argument('--hand-from-c', action='store_true')
ap.add_argument('--fade', type=int, default=8)
a = ap.parse_args()
names, points = poses.assets(a.row), poses.geometry(a.row)
letter = names['bod'][2]
original = f'work/men_mm6/male{letter}/mmerge'
size = (350, 756)


def canvas(name, folder):
    return np.asarray(poses.placed(poses.layer(names, name, folder), points[name], size)).astype(float)


lu, ld = canvas('lhu', a.layer_dir), canvas('lhd', a.layer_dir)
if a.hand_from_c:
    mu, md = canvas('lhu', original), canvas('lhd', original)
    both = (mu[..., 3] > 200) & (md[..., 3] > 200)
    same = both & (np.abs(mu[..., :3] - md[..., :3]).max(2) <= 6)
    last = max(y for y in np.flatnonzero(both.any(1)) if same[y].sum() > 0.9 * both[y].sum())
    y = np.arange(size[1])[:, None]
    weight = np.clip((last - y) / a.fade + 0.5, 0, 1) * ((lu[..., 3] > 0) & (ld[..., 3] > 0))
    print('lhd takes lhu down to canvas row', last)
else:
    weight = np.ones(size[::-1])
    print('lhd is lhu')
out = ld * (1 - weight[..., None]) + lu * weight[..., None]
x0, y0 = points['lhd'][0] * 2, points['lhd'][1] * 2
layer = Image.open(Path(a.layer_dir) / f"{names['lhd']}.png")
h, w = layer.height, layer.width
Image.fromarray(out[y0:y0 + h, x0:x0 + w].round().clip(0, 255).astype(np.uint8), 'RGBA').save(
    Path(a.layer_dir) / f"{names['lhd']}.png")
