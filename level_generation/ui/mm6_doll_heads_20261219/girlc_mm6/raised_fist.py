"""Put another doll's raised fist (rhu and rhb) on girlc's raised forearm, the wrist a smooth ramp between them.

usage: python girlc_mm6/raised_fist.py <arm rhu> <hand rhu> <hand rhb> <out rhu> <out rhb>
       [--cut 22] [--to 36] [--gain r,g,b] [--arm-gain r,g,b] [--fade x0,x1] [--smooth 4] [--wrist 38,20]
       [--limit <original rhu>] [--rhb-end 22,27]
rhu: left of column --cut the hand doll's fist (colours times --gain, its alpha), right of --to the arm doll's forearm;
in between each row's colour runs linearly from the fist's to the forearm's, inside the arm's alpha (girlc's old
navy glove under the thumb goes with it). Then the wrist's outline is eased from column --wrist[0] (forearm) to
--wrist[1] (hand) by wrist_blend.py, never outside --limit's alpha there. rhb (the fingers and thumb drawn over a
weapon's grip) is the hand doll's; between the columns --rhb-end its colours turn into the finished rhu's under it and
its alpha fades out, so it ends without an edge of its own (the hand doll's bracer was there). Both share an origin.
--arm-gain lightens the forearm (girlc's was about half as bright as the fist and the same arm in pose A); it fades
out between columns --fade (the elbow keeps the tone of the upper arm in the body above it). Before that the forearm
is blurred along its length (--smooth px, the arm lies across), which keeps its shading from top to bottom but takes
out blocky highlights.
"""
import argparse

import numpy as np
from PIL import Image
from scipy import ndimage

from wrist_blend import blend


def load(path):
    return np.asarray(Image.open(path).convert('RGBA')).astype(float)


def filled(rgba):
    """Colours everywhere: transparent pixels take their nearest opaque one's."""
    idx = ndimage.distance_transform_edt(rgba[..., 3] < 200, return_indices=True)[1]
    return rgba[idx[0], idx[1], :3]


def main():
    parser = argparse.ArgumentParser()
    for name in ('arm_rhu', 'hand_rhu', 'hand_rhb', 'out_rhu', 'out_rhb'):
        parser.add_argument(name)
    parser.add_argument('--cut', type=int, default=22)
    parser.add_argument('--to', type=int, default=36)
    parser.add_argument('--gain', default='1.09,1.11,1.07')
    parser.add_argument('--arm-gain', default='1,1,1')
    parser.add_argument('--fade', default='40,54')
    parser.add_argument('--smooth', type=float, default=4)
    parser.add_argument('--wrist', default='38,20')
    parser.add_argument('--limit')
    parser.add_argument('--rhb-end', default='22,27')
    args = parser.parse_args()
    gain = np.array([float(v) for v in args.gain.split(',')])
    arm, hand = load(args.arm_rhu), load(args.hand_rhu)
    hand_colour = np.clip(filled(hand) * gain, 0, 255)
    f0, f1 = (int(v) for v in args.fade.split(','))
    share = np.clip((f1 - np.arange(arm.shape[1])) / (f1 - f0), 0, 1)[None, :, None]
    arm_gain = 1 + (np.array([float(v) for v in args.arm_gain.split(',')]) - 1) * share
    arm_colour = filled(arm)
    if args.smooth:
        weight = (arm[..., 3] > 200).astype(float)
        blurred = np.stack([ndimage.gaussian_filter(arm_colour[..., c] * weight, (0.6, args.smooth))
                            for c in range(3)], -1)
        blurred /= np.maximum(ndimage.gaussian_filter(weight, (0.6, args.smooth)), 1e-6)[..., None]
        keep = weight[..., None] > 0
        arm_colour = np.where(keep, blurred, arm_colour)
    arm_colour = np.clip(arm_colour * arm_gain, 0, 255)
    arm[..., :3] = arm_colour
    out = arm.copy()
    out[:, :args.cut + 1, :3] = hand_colour[:, :args.cut + 1]
    out[:, :args.cut + 1, 3] = hand[:, :args.cut + 1, 3]
    for x in range(args.cut + 1, args.to):
        t = (x - args.cut) / (args.to - args.cut)
        out[:, x, :3] = hand_colour[:, args.cut] * (1 - t) + arm_colour[:, args.to] * t
        out[:, x, 3] = arm[:, x, 3]
    w0, w1 = (int(v) for v in args.wrist.split(','))
    out = blend(out, w0, w1, 'left', load(args.limit)[..., 3] if args.limit else None)
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out_rhu)

    hand_b = load(args.hand_rhb)
    width = hand_b.shape[1]
    rhb = hand_b.copy()
    rhb[..., :3] = np.clip(filled(hand_b) * gain, 0, 255)
    under = filled(out)[:, :width]
    e0, e1 = (int(v) for v in args.rhb_end.split(','))
    for x in range(e0, width):
        t = np.clip((x - e0) / (e1 - e0), 0, 1)
        rhb[:, x, :3] = rhb[:, x, :3] * (1 - t) + under[:, x] * t
        rhb[:, x, 3] *= 1 - t
    Image.fromarray(rhb.clip(0, 255).astype(np.uint8), 'RGBA').save(args.out_rhb)


if __name__ == '__main__':
    main()
