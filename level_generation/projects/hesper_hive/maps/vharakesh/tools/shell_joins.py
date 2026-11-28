#!/usr/bin/env python3
"""Texture joins on V-O's own parametric shells in the installed hh_vharakesh.odm (MAP2_PLAN "Tiling and seams").

For every BModel built from a V-O structure (not V-L's GLB landmarks, which carry their own tiling reports):
  - FAIL: two faces of one BModel in one plane with one texture whose pictures disagree where they meet (a shared
    corner's texel coordinate differs, modulo the picture's size, by more than 2 texels): a phase step at the join;
  - partial: a face whose picture extent is not a whole number of repeats along an axis (u or v), by more than
    4 texels: a cut tile at its end.

    python3 tools/shell_joins.py [--odm PATH] [--out REPORT]
"""
import argparse
import json
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

MAP = Path(__file__).resolve().parents[1]
REPO = MAP.parents[4]
sys.path.insert(0, str(MAP))
import gen  # noqa: E402

TILE = 256


def tex_size(name):
    sizes = {'hh_alloytr': (256, 64), 'hh_chitgir': (256, 64), 'hh_horn': (128, 256)}
    return sizes.get(name, (TILE, TILE))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--odm', type=Path, default=REPO / 'output/hesper_hive/root/worlds/hesper/maps/hh_vharakesh.odm')
    parser.add_argument('--out', type=Path, default=REPO / 'output/hesper_hive/V-O/shell_joins.txt')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        export = Path(folder) / 'export.json'
        subprocess.run([REPO / 'openyamm-studio/build-hesper/oymap', 'export', args.odm, '--out', export], check=True,
                       capture_output=True)
        data = json.loads(export.read_text())['map']
    vl_ids = {t['id'] for t in gen.final_things() if t.get('kind') == 'model'}
    fails, partial, checked = [], [], 0
    for model in data['bmodels']:
        name = model.get('name') or ''
        if not name.startswith('thing:') or name in vl_ids:
            continue
        checked += 1
        verts = model['vertices']
        corners = defaultdict(list)    # (plane, texture, vertex) -> texel coordinates
        for fi, face in enumerate(model['faces']):
            tex = face.get('texture') or ''
            if not tex or face['attributes'] & 0x2000:     # invisible faces
                continue
            w, h = tex_size(tex)
            us = [u + face['texture_delta_u'] for u in face['texture_us']]
            vs = [v + face['texture_delta_v'] for v in face['texture_vs']]
            span_u, span_v = max(us) - min(us), max(vs) - min(vs)
            for span, size, axis in ((span_u, w, 'u'), (span_v, h, 'v')):
                rest = span % size
                if size * 0.25 < span and min(rest, size - rest) > 4:
                    partial.append(f'{name} face {fi} {tex}: {axis} spans {span:.0f} = {span / size:.2f} repeats')
            plane = (tuple(round(c / 64) for c in face['plane_normal']), round(face['plane_distance'] / 8))
            for vi, u, v in zip(face['vertices'], us, vs):
                key = (plane, tex, tuple(verts[vi]))
                corners[key].append((fi, u % w, v % h, w, h))
        for (plane, tex, vertex), uses in corners.items():
            base = uses[0]
            for other in uses[1:]:
                if other[0] == base[0]:
                    continue
                du = min(abs(other[1] - base[1]), base[3] - abs(other[1] - base[1]))
                dv = min(abs(other[2] - base[2]), base[4] - abs(other[2] - base[2]))
                if du > 2 or dv > 2:
                    fails.append(f'{name} {tex} at {list(vertex)}: faces {base[0]}/{other[0]} step du {du:.0f} dv {dv:.0f}')
    lines = [f'V-O shells checked: {checked} BModels; FAIL (phase steps at joins): {len(fails)}; partial tiles: '
             f'{len(partial)}'] + ['FAIL ' + f for f in fails] + ['partial ' + p for p in partial]
    args.out.write_text('\n'.join(lines) + '\n')
    print(lines[0])
    for line in lines[1:16]:
        print(' ', line)


if __name__ == '__main__':
    main()
