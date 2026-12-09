#!/usr/bin/env python3
"""Compare two binaries' captures of the same states (K1's method, lanes/E.md section 6 "Anything drawn").

Each state is captured twice per binary (<state>_a.png, <state>_b.png, a moment apart). Animated pixels (a pulsing
halo, running dashes, wind) differ between a binary's own two shots; only the pixels on which each binary agrees with
itself are compared between the binaries. A state passes when no compared pixel differs by more than the threshold.

    compare_pairs.py <before dir> <after dir> <state> [state ...] [--threshold 8]

Prints, per state: the compared share of the picture and the pixels that differ.
"""
import argparse
import sys

import numpy as np
from PIL import Image


def load(path):
    return np.asarray(Image.open(path).convert('RGB'), dtype=np.int16)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('before')
    parser.add_argument('after')
    parser.add_argument('states', nargs='+')
    parser.add_argument('--threshold', type=int, default=8)
    args = parser.parse_args()
    failed = False

    for state in args.states:
        before_a = load(f'{args.before}/{state}_a.png')
        before_b = load(f'{args.before}/{state}_b.png')
        after_a = load(f'{args.after}/{state}_a.png')
        after_b = load(f'{args.after}/{state}_b.png')
        steady = ((np.abs(before_a - before_b).max(axis=2) <= args.threshold)
                  & (np.abs(after_a - after_b).max(axis=2) <= args.threshold))
        differ = (np.abs(before_a - after_a).max(axis=2) > args.threshold) & steady
        count = int(differ.sum())
        share = 100.0 * float(steady.mean())
        verdict = 'same' if count == 0 else 'DIFFERENT'
        print(f'{state}: {verdict}: {count} pixels differ over {args.threshold} of {int(steady.sum())} compared '
              f'({share:.1f} % of the picture steady in both)')
        if count:
            ys, xs = np.nonzero(differ)
            print(f'  where: x {xs.min()}-{xs.max()}, y {ys.min()}-{ys.max()}')
            failed = True

    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
