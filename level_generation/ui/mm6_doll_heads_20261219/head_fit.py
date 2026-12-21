"""Repaint a conformed doll's hair into the original head outline (after conform.py fit).

usage: python head_fit.py <character row> <conformed dir> <identity.png> <work dir> [--top 300] [--cut 130]
       [--seed 2] [--denoise 0.7]

conform.py keeps each layer's original alpha, so a new hairstyle that is fuller than the old head is cut at the
old outline and a smaller one leaves the rest of the outline smeared. Here Qwen repaints the head of the conformed
body (top --top rows, 4x on grey; prompts/head_fit.txt, the identity image as reference) at --denoise, which keeps
the outline it is given. Its colours replace the body's above --cut (blended over 10 rows), inside the original
alpha; pixels Qwen left as background are filled from the nearest painted one. Writes <work dir>/fitted/.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import poses

HERE = Path(__file__).resolve().parent
GREY = 128


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('row', type=int)
    parser.add_argument('conformed')
    parser.add_argument('identity')
    parser.add_argument('work')
    parser.add_argument('--top', type=int, default=300)
    parser.add_argument('--cut', type=int, default=130)
    parser.add_argument('--seed', default='2')
    parser.add_argument('--denoise', default='0.7')
    args = parser.parse_args()

    body_name = poses.assets(args.row)['bod']
    work = Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    body = Image.open(Path(args.conformed) / f'{body_name}.png').convert('RGBA')
    grey = Image.new('RGBA', body.size, (GREY, GREY, GREY, 255))
    grey.alpha_composite(body)
    head_in = work / 'in_headfit.png'
    top = grey.crop((0, 0, body.width, args.top)).convert('RGB')
    top.resize((body.width * 4, args.top * 4), Image.LANCZOS).save(head_in)
    qwen = work / f'qwen_headfit_s{args.seed}.png'
    if not qwen.exists():
        subprocess.run([sys.executable, 'qwen_edit.py', str(qwen), 'prompts/head_fit.txt', str(head_in),
                        args.identity, '--seed', args.seed, '--denoise', args.denoise], check=True, cwd=HERE)

    big = np.asarray(Image.open(qwen).convert('RGB')).astype(np.float64)
    painted = ~(np.abs(big - GREY).max(axis=2) < 14)
    coverage = painted.reshape(args.top, 4, body.width, 4).mean(axis=(1, 3))
    small = np.asarray(Image.fromarray(big.astype(np.uint8)).resize((body.width, args.top), Image.LANCZOS))
    _, (iy, ix) = ndimage.distance_transform_edt(coverage < 0.99, return_indices=True)
    colour = small.astype(np.float64)[iy, ix]

    result = np.asarray(body).astype(np.float64).copy()
    t = np.clip((np.arange(args.top) - args.cut) / 10, 0, 1)[:, None, None]
    result[:args.top, :, :3] = colour * (1 - t) + result[:args.top, :, :3] * t
    result[result[..., 3] == 0] = 0
    out = work / 'fitted'
    out.mkdir(exist_ok=True)
    for file in Path(args.conformed).glob('*.png'):
        shutil.copy2(file, out)
    Image.fromarray(result.round().clip(0, 255).astype(np.uint8), 'RGBA').save(out / f'{body_name}.png')
    print('fitted', out / f'{body_name}.png')


if __name__ == '__main__':
    main()
