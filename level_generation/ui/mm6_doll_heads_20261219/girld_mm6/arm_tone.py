"""Give an arm layer's upper arm the skin tone of the same arm in another pose (one gain per channel).

usage: python girld_mm6/arm_tone.py <layer.png> <reference layer.png> <out.png> [--rows 0,40] [--ref-rows 0,40]
       [--until 50] [--ease 8]

girld's hanging arm in poses B and C (lhu, lhd) starts under the sleeve, so there is no body skin above its joint to
match (girlc_mm6/arm_match.py): Qwen painted it paler and more peach than the same arm in pose A (lho). The skin
median of the layer's --rows is scaled per channel to the reference's in --ref-rows; the gain applies to skin pixels
(soft weight) above --until and fades out over --ease rows, so the fist below the cuff keeps its own tone.
"""
import argparse

import numpy as np
from PIL import Image


def skin_weight(q):
    r, g, b = q[..., 0], q[..., 1], q[..., 2]
    warm = np.clip((r - b - 20) / 20, 0, 1) * np.clip((r - 80) / 30, 0, 1) * np.clip((g - 0.4 * r) / (0.1 * r + 1), 0, 1)
    return warm * (q[..., 3] / 255)


parser = argparse.ArgumentParser()
parser.add_argument('layer')
parser.add_argument('reference')
parser.add_argument('out')
parser.add_argument('--rows', default='0,40')
parser.add_argument('--ref-rows', default='0,40')
parser.add_argument('--until', type=int, default=50)
parser.add_argument('--ease', type=int, default=8)
args = parser.parse_args()
lay = np.asarray(Image.open(args.layer).convert('RGBA')).astype(float)
ref = np.asarray(Image.open(args.reference).convert('RGBA')).astype(float)
r0, r1 = (int(v) for v in args.rows.split(','))
f0, f1 = (int(v) for v in args.ref_rows.split(','))
own = lay[r0:r1][skin_weight(lay[r0:r1]) > 0.9][:, :3]
other = ref[f0:f1][skin_weight(ref[f0:f1]) > 0.9][:, :3]
gain = np.median(other, axis=0) / np.median(own, axis=0)
print('gain', gain.round(3))
rows = np.arange(lay.shape[0])[:, None]
fade = np.clip((args.until - rows) / args.ease, 0, 1)
weight = (skin_weight(lay) * fade)[..., None]
out = lay.copy()
out[..., :3] = lay[..., :3] * (1 - weight) + np.clip(lay[..., :3] * gain, 0, 255) * weight
Image.fromarray(out.round().astype(np.uint8), 'RGBA').save(args.out)
