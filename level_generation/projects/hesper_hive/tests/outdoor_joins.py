#!/usr/bin/env python3
"""Texture joins and whole tiles on an installed outdoor Hesper map's BModels (MAP2_PLAN "Tiling and seams").

The Kreegfall counterpart of maps/vharakesh/tools/shell_joins.py, over every BModel (Studio shells, K8's GLB
landmarks, props): per BModel,
  - FAIL: two faces in one plane with one texture whose pictures disagree where they meet (a shared corner's texel
    coordinate differs, modulo the picture's size, by more than 2 texels): a phase step at the join;
  - partial: a flat face whose picture extent is not a whole number of repeats along u or v by more than 4 texels
    (a cut tile at an end). Reported, not failed: organic GLB pieces (scatter, ribs, bowls) wrap their pictures
    freely, so they are listed per BModel for the close-up judgement.
Texture sizes are the root's textures_x2 PNGs at half size.

    python3 tests/outdoor_joins.py [--map hh_kreegfall.odm] [--root ROOT] [--out REPORT] [--skip PREFIX ...]
Exit 1 when a FAIL is found outside the map's allow list, maps/<key>/seams_allow_outdoor.yml ({BModel name: reason},
each entry judged by eye in a close-up; its FAILs are reported as allowed).
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
INVISIBLE = 0x2000


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--map', default='hh_kreegfall.odm')
    parser.add_argument('--root', type=Path, default=REPO / 'output/hesper_hive/root')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--skip', nargs='*', default=[], help='BModel name prefixes left out')
    args = parser.parse_args()
    world = args.root / 'worlds/hesper'
    allow_path = PROJECT / 'maps' / args.map.split('.')[0].removeprefix('hh_') / 'seams_allow_outdoor.yml'
    allowed = (yaml.safe_load(allow_path.read_text()) or {}) if allow_path.is_file() else {}
    with tempfile.TemporaryDirectory() as folder:
        export = Path(folder) / 'export.json'
        subprocess.run([REPO / 'openyamm-studio/build-hesper/oymap', 'export', world / 'maps' / args.map,
                        '--out', export], check=True, capture_output=True)
        data = json.loads(export.read_text())['map']

    sizes = {}

    def tex_size(name):
        if name not in sizes:
            path = world / 'textures_x2' / (name.lower() + '.png')
            if path.is_file():
                with Image.open(path) as image:
                    sizes[name] = (image.width // 2, image.height // 2)
            else:
                sizes[name] = (256, 256)
        return sizes[name]

    fails, partial_models, checked = [], Counter(), 0
    for model in data['bmodels']:
        name = model.get('name') or ''
        if any(name.startswith(prefix) for prefix in args.skip):
            continue
        checked += 1
        verts = model['vertices']
        corners = defaultdict(list)
        for fi, face in enumerate(model['faces']):
            tex = face.get('texture') or ''
            if not tex or face['attributes'] & INVISIBLE:
                continue
            w, h = tex_size(tex)
            us = [u + face['texture_delta_u'] for u in face['texture_us']]
            vs = [v + face['texture_delta_v'] for v in face['texture_vs']]
            for span, size in ((max(us) - min(us), w), (max(vs) - min(vs), h)):
                rest = span % size
                if size * 0.25 < span and min(rest, size - rest) > 4:
                    partial_models[name] += 1
                    break
            plane = (tuple(round(c / 64) for c in face['plane_normal']), round(face['plane_distance'] / 8))
            for vi, u, v in zip(face['vertices'], us, vs):
                corners[(plane, tex, tuple(verts[vi]))].append((fi, u % w, v % h, w, h))
        for (plane, tex, vertex), uses in corners.items():
            base = uses[0]
            for other in uses[1:]:
                if other[0] == base[0]:
                    continue
                du = min(abs(other[1] - base[1]), base[3] - abs(other[1] - base[1]))
                dv = min(abs(other[2] - base[2]), base[4] - abs(other[2] - base[2]))
                if du > 2 or dv > 2:
                    fails.append(f'{name} {tex} at {list(vertex)}: faces {base[0]}/{other[0]} step du {du:.0f} '
                                 f'dv {dv:.0f}')
    allowed_fails = [f for f in fails if f.split(' ', 1)[0] in allowed]
    fails = [f for f in fails if f.split(' ', 1)[0] not in allowed]
    lines = [f'{args.map}: {checked} BModels; FAIL (phase steps at joins): {len(fails)}; allowed: {len(allowed_fails)}; '
             f'BModels with partial tiles: {len(partial_models)}'] + ['FAIL ' + f for f in fails] \
        + [f'allowed {f} ({allowed[f.split(" ", 1)[0]]})' for f in allowed_fails] \
        + [f'partial {name}: {count} faces' for name, count in sorted(partial_models.items())]
    if args.out:
        args.out.write_text('\n'.join(lines) + '\n')
    print(lines[0])
    for line in lines[1:31]:
        print(' ', line)
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
