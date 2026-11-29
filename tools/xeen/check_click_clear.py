#!/usr/bin/env python3
"""Clicked decorations crowded by the scatter (F82, the player's pin D6 p2 "make it clickable", 2026-11-27).

Map Studio keeps a scattered decoration (a rock, a stone, a dead tree) clear of a placed one only by
(their radii) x 0.6 (openyamm-studio/core/OutdoorPlaces.cpp ClearShare): a drawn overlap, not a click. A rock
scattered 83 from the archers' campfire on D6 stood between the camp and the fire: the crosshair found the rock
("rock") and the fire's food and ring (D-104) could not be had from that side.

  `click.crowded`  error  a decoration with an event of its own (a campfire, a lamp, a skull, a nest) has a
                          decoration without one (the scatter's) nearer than their radii (decoration_data.txt) plus
                          CLICK_GAP, at heights that overlap.

Fix in the generator: keep the scatter off the clicked thing's place (carve it out of the scatter's polygon, or move
the thing); in Map Studio (REQUEST): the scatter keeps clicked decorations clear by their whole radii plus CLICK_GAP.

Usage: tools/xeen/check_click_clear.py [<stem>...] [--scene <scene.yml>]   no stems: every Xeen outdoor map in
assets_dev. Exit 1 on a finding.
"""
import argparse
import math
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import xeenlib  # noqa: E402

CLICK_GAP = 48


def radii():
    out = {}
    for path in (xeenlib.ENGINE_TABLES / 'decoration_data.txt', xeenlib.WORLD / 'data_tables' / 'decoration_data.txt'):
        if not path.exists():
            continue
        for line in path.read_text(encoding='latin-1').splitlines()[2:]:
            cols = line.split('\t')
            if len(cols) > 5 and cols[0].strip().isdigit():
                try:
                    out[int(cols[0])] = (cols[1], float(cols[4] or 0), float(cols[5] or 0))
                except ValueError:
                    pass
    return out


def check(stem, scene_path=None):
    scene = yaml.safe_load(open(scene_path or xeenlib.WORLD / 'maps' / f'{stem}.scene.yml'))
    table = radii()
    ents = []
    for e in scene.get('entities') or []:
        row = table.get(int(e.get('decoration_list_id') or 0))
        if row is None or e.get('name') == 'party start':
            continue
        p = e['position']
        clicked = bool(e.get('event_id_primary') or e.get('event_id_secondary'))
        ents.append((e.get('name'), p['x'], p['y'], p['z'], row[1], row[2], clicked))
    findings = []
    for name, x, y, z, r, h, clicked in ents:
        if not clicked or r <= 0:
            continue
        worst = None
        for other, ox, oy, oz, orad, oh, oclicked in ents:
            if oclicked or orad <= 0 or (ox, oy) == (x, y):
                continue
            d = math.hypot(ox - x, oy - y)
            if d < r + orad + CLICK_GAP and oz < z + h and z < oz + max(oh, 32):
                if worst is None or d < worst[0]:
                    worst = (d, other, ox, oy)
        if worst:
            findings.append('%s: error click.crowded: %s (clicked) at (%d, %d), cell %.1f, %.1f: %s stands %d from it '
                            '(their radii %d + %d, + %d to click it)' % (
                                stem, name, x, y, x / 512 + 64, 64 - y / 512, worst[1], worst[0], r,
                                table_radius(table, worst[1]), CLICK_GAP))
    return findings


def table_radius(table, name):
    return int(next((row[1] for row in table.values() if row[0] == name), 0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stems', nargs='*')
    ap.add_argument('--scene')
    a = ap.parse_args()
    stems = a.stems or sorted(p.stem for p in (xeenlib.WORLD / 'maps').glob('xeen_*.odm'))
    findings = []
    for stem in stems:
        findings += check(stem, a.scene if len(stems) == 1 else None)
    for line in findings:
        print(line)
    print('check_click_clear: %d finding(s) over %d map(s)' % (len(findings), len(stems)))
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
