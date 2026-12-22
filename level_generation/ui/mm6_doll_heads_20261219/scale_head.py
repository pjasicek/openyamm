"""Scale a new doll head about its chin, for a head Qwen painted smaller than the old one (long neck).

usage: python scale_head.py <head layer.png> <body.png> <out.png> --chin X,Y --to X,Y --scale F [--below 6]
       [--pad 24]

<head layer.png> is a body layer whose head came from the head pass, with that pass's own alpha (doll.py's or the
hand-made girla's, --pad rows taller). Its pixels above the chin row (plus --below rows) are scaled by F about
the chin and moved so the chin lands on --to, then laid over <body.png> (a conformed body, original size). The
alpha of the result is the body's; run head_fit.py and conform.py afterwards.
"""
import argparse

import numpy as np
from PIL import Image

parser = argparse.ArgumentParser()
parser.add_argument('head')
parser.add_argument('body')
parser.add_argument('out')
parser.add_argument('--chin', required=True)
parser.add_argument('--to', required=True)
parser.add_argument('--scale', type=float, required=True)
parser.add_argument('--below', type=int, default=6)
parser.add_argument('--pad', type=int, default=24)
args = parser.parse_args()

cx, cy = (int(v) for v in args.chin.split(','))
tx, ty = (int(v) for v in args.to.split(','))
head = Image.open(args.head).convert('RGBA')
head = head.crop((0, args.pad, head.width, head.height)) if head.height > Image.open(args.body).height else head
cutout = head.crop((0, 0, head.width, cy + args.below))
fade = np.asarray(cutout).astype(np.float64)
ramp = np.clip((cy + args.below - np.arange(cutout.height)) / args.below, 0, 1)[:, None]
fade[..., 3] *= ramp
cutout = Image.fromarray(fade.astype(np.uint8), 'RGBA')
size = (round(cutout.width * args.scale), round(cutout.height * args.scale))
scaled = cutout.resize(size, Image.LANCZOS)
body = Image.open(args.body).convert('RGBA')
layer = Image.new('RGBA', body.size)
layer.alpha_composite(scaled, (round(tx - cx * args.scale), round(ty - cy * args.scale))) if (
    tx - cx * args.scale >= 0 and ty - cy * args.scale >= 0) else layer.paste(
    scaled, (round(tx - cx * args.scale), round(ty - cy * args.scale)), scaled)
base = np.asarray(body).astype(np.float64)
top = np.asarray(layer).astype(np.float64)
a = top[..., 3:] / 255
out = base.copy()
out[..., :3] = top[..., :3] * a + base[..., :3] * (1 - a)
Image.fromarray(out.round().clip(0, 255).astype(np.uint8), 'RGBA').save(args.out)
