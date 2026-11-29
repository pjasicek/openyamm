#!/usr/bin/env python3
"""Finish xeen_statue_mermaid (D-201): work/mermaid_export.glb -> opaque single-sided materials -> the LOD chain
linked (tools/link_static_model_lods.py) -> checks (one mesh node, 4 levels within the budget, COLOR_0 everywhere,
base on the ground, check_winding.py 0 inverted) -> export/xeen_deco_statue_mermaid.glb; --install runs
tools/install_model.py <it> --world xeen. Same checks as the MM7 statues' finish.py (dec94's recipe).
Usage: finish.py [--install]"""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / 'tools'))
import link_static_model_lods as link  # noqa: E402

NAME = 'xeen_deco_statue_mermaid.glb'
BUDGET = [6000, 2600, 800, 420]          # a one-off statue: dec94's set, LOD3 a little over for 16 kept pieces


def main():
    document, binary = link.read_glb(HERE / 'work' / 'mermaid_export.glb')
    for material in document['materials']:
        material.pop('alphaMode', None); material.pop('alphaCutoff', None)
        material['doubleSided'] = False
        material.setdefault('extras', {})['openyamm_specular'] = 0.3
    link.link(document)
    out = HERE / 'export' / NAME
    out.parent.mkdir(exist_ok=True)
    link.write_glb(out, document, binary)
    document, _ = link.read_glb(out)
    problems = []
    base = [node for node in document['nodes'] if 'mesh' in node]
    if len(base) != 1:
        problems.append(f'{len(base)} mesh nodes')
    chain = [base[0]['mesh']] + document['meshes'][base[0]['mesh']].get('extras', {}).get('openyamm_lods', [])
    tris = [sum(document['accessors'][p['indices']]['count'] // 3 for p in document['meshes'][i]['primitives'])
            for i in chain]
    if len(chain) != 4:
        problems.append(f'LOD chain of {len(chain)}')
    problems += [f'{n} triangles over {b}' for n, b in zip(tris, BUDGET) if n > b]
    lowest, top = 1e9, -1e9
    for index in chain:
        for primitive in document['meshes'][index]['primitives']:
            if 'COLOR_0' not in primitive['attributes']:
                problems.append('missing COLOR_0')
            accessor = document['accessors'][primitive['attributes']['POSITION']]
            lowest = min(lowest, accessor['min'][1]); top = max(top, accessor['max'][1])
    if abs(lowest) > 0.03:
        problems.append(f'base at y {lowest:.3f}')
    winding = subprocess.run([sys.executable, str(REPO / 'level_generation/decorations/mm8_3d/animated/scripts/'
                                                  'check_winding.py'), str(out)], capture_output=True, text=True)
    line = [x for x in winding.stdout.splitlines() if x.startswith('WINDING')]
    print('\n'.join(line))
    if not line or not line[-1].rstrip().endswith(': 0'):
        problems.append('inverted closed parts')
    print('VALID' if not problems else 'INVALID', NAME, 'triangles', tris, 'top', round(top, 4), 'bytes',
          os.path.getsize(out), problems)
    if problems:
        sys.exit(1)
    if '--install' in sys.argv:
        subprocess.run([sys.executable, str(REPO / 'tools' / 'install_model.py'), str(out), '--world', 'xeen',
                        '--name', NAME], check=True, cwd=REPO)


if __name__ == '__main__':
    main()
