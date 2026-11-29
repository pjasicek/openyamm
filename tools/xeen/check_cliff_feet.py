#!/usr/bin/env python3
"""Cliff feet (F79, the player's pin D5 p2 "this looks strange", 2026-11-27): a sketch cliff whose foot is a trench.

Map Studio cuts the land's grid at a `heights.cliffs` line and, where the land at the cliff's foot falls by less than
three quarters of its `drop`, sets the nodes at the foot `drop` below the top (openyamm-studio/core/OutdoorLowering.cpp,
step 2). When the generator's land function has no such fall (its grid is smooth across the line), only that one row
of nodes goes down and the land beyond rises again: a straight gouge one node wide along the line (D5's escarpment,
700 deep; D6's Sardaj cliff, down to 0). A cliff drawn with the wrong `down` side does the same on its high side
(D5's crag over Bosco's terrace: drawn north to south, "right" is west).

  `cliffs.trench`  error  at a point of a cliff line (every cell along it), the land a node or two to its low side
                          stands more than TRENCH_DEPTH under the top and more than TRENCH_RISE (or TRENCH_SHARE of
                          the fall) under the land two to three nodes further out.

Fix it in the generator: drop or shorten the cliff where the land function does not fall, give the land function the
fall, or turn `down` the right way ("right" of a line's direction of travel with y running south: a line drawn west
to east falls south, drawn north to south falls west).

Usage: tools/xeen/check_cliff_feet.py [<stem>...] [--odm <built .odm> --sketch <sketch.yml>] [--list]
No stems: every Xeen outdoor map in assets_dev. Exit 1 on a finding.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wall_check as W  # noqa: E402
import xeenlib  # noqa: E402

TRENCH_DEPTH = 200       # the foot this far under the top: a cliff
TRENCH_RISE = 160        # ... and this far under the land beyond it: a trench
TRENCH_SHARE = 0.35      # ... or this share of the fall, whichever is more


def profile(h, x, y, nx, ny):
    """Heights at nodes k = -1 .. 4 along the normal from a cell point (nearest nodes)."""
    out = []
    for k in range(-1, 5):
        i, j = int(round(x + nx * k)), int(round(y + ny * k))
        if not (0 <= i < 128 and 0 <= j < 128):
            return None
        out.append(int(h[j, i]))
    return out


def check(stem, odm=None, sketch=None, listing=False):
    mp = W.Map(stem, odm, sketch)
    h = mp.terrain.h
    findings = []
    for index, cliff in enumerate((mp.sketch.get('heights') or {}).get('cliffs') or []):
        line = cliff.get('line') or []
        sign = 1 if cliff.get('down', 'right') == 'right' else -1
        worst, count = None, 0
        for a, b in zip(line, line[1:]):
            length = math.hypot(b[0] - a[0], b[1] - a[1])
            if length < 1e-6:
                continue
            dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            nx, ny = -dy * sign, dx * sign
            for s in range(int(length) + 1):
                x, y = a[0] + dx * s, a[1] + dy * s
                p = profile(h, x, y, nx, ny)
                if p is None:
                    continue
                top, foot, beyond = max(p[0:2]), min(p[2:4]), max(p[4:6])
                fall = top - foot
                if fall > TRENCH_DEPTH and beyond - foot > max(TRENCH_RISE, TRENCH_SHARE * fall):
                    count += 1
                    if worst is None or beyond - foot > worst[0]:
                        worst = (beyond - foot, x, y, top, foot, beyond)
        if listing:
            print('  %s cliff %d %s: %d trench points' % (stem, index, line[:2], count))
        if worst:
            note = (cliff.get('notes') or '')[:70]
            findings.append('%s: error cliffs.trench: heights.cliffs[%d] (%s) drop %s down %s: %d point(s) along '
                            'it; the worst at cell %.1f, %.1f: top %d, foot %d, land beyond %d (a gouge %d deep)'
                            % (stem, index, note, cliff.get('drop'), cliff.get('down', 'right'), count, worst[1],
                               worst[2], worst[3], worst[4], worst[5], worst[0]))
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stems', nargs='*')
    ap.add_argument('--odm')
    ap.add_argument('--sketch')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    if a.odm:
        stems = [a.stems[0] if a.stems else Path(a.odm).stem]
    else:
        stems = a.stems or sorted(p.stem for p in (xeenlib.WORLD / 'maps').glob('xeen_*.odm'))
    findings = []
    for stem in stems:
        findings += check(stem, a.odm, a.sketch, a.list)
    for line in findings:
        print(line)
    print('check_cliff_feet: %d finding(s) over %d map(s)' % (len(findings), len(stems)))
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
