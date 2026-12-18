#!/usr/bin/env python3
"""The small sea monster in the magic shop's tank (Guberland City's SeaMonster0; MM9 moves it between markers with its
swimming animation) drawn alive: decoration mm9_seamonster's `animated` copy is MM9's own sea monster creature
(assets_source/worlds/mm9/models/mm9_seamon.glb) with its swimming clip as the `idle` loop, fitted onto the stiff model
(height, base, facing), which stays the binding's model for picking (devdocs/ANIMATED_DECORATIONS.md).

Usage: sea_tank.py [--install]   (writes work/seamonster/mm9_deco_seamonster_anim.glb)"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).parent))
import ice_statues  # noqa: E402
import prop_parts as pp  # noqa: E402

SWIM = 'Walking'


def fit(creature: np.ndarray, still: np.ndarray) -> tuple[float, float, np.ndarray]:
    """(scale, yaw, translation) of the creature in its rest pose, which the stiff model was built in: the size from the
    boxes' heights, the facing whose body lies nearest the stiff one."""
    scale = np.ptp(still[:, 1]) / np.ptp(creature[:, 1])
    tree, best = cKDTree(still), None
    for degrees in range(360):
        turned = creature * scale @ pp.axis_rotation(1, np.radians(degrees)).T
        move = (still.min(0) + still.max(0) - turned.min(0) - turned.max(0)) / 2
        error = np.median(tree.query(turned + move)[0]) + np.median(cKDTree(turned + move).query(still)[0])
        if best is None or error < best[0]:
            best = (error, degrees, move)
    print(f'fit: scale {scale:.4f}, yaw {best[1]} deg, distance {best[0]:.4f} of height {np.ptp(still[:, 1]):.3f}')
    return scale, np.radians(best[1]), best[2]


def build() -> tuple:
    doc, binary = pp.read_glb(pp.SOURCE / 'mm9_seamon.glb')
    still, still_bin = pp.read_glb(pp.SOURCE / 'mm9_deco_seamonster.glb')
    raw = pp.Raw.__new__(pp.Raw)
    raw.doc, raw.bin, raw.pose = doc, binary, (None, 0.0)
    raw.parent = {c: i for i, n in enumerate(doc['nodes']) for c in n.get('children', [])}
    raw.tracks = {a['name']: {(c['target']['node'], c['target']['path']):
                              (pp.array(doc, binary, a['samplers'][c['sampler']]['input']).ravel(),
                               pp.array(doc, binary, a['samplers'][c['sampler']]['output'])) for c in a['channels']}
                  for a in doc['animations']}
    creature = ice_statues.posed_points(raw, doc, binary, None, 0.0)
    statue = np.concatenate([pp.array(still, still_bin, p['attributes']['POSITION'])
                             for p in still['meshes'][0]['primitives']]).astype(float)
    scale, yaw, translation = fit(creature, statue)
    scene = doc['scenes'][doc.get('scene', 0)]
    doc['nodes'].append({'name': 'Tank', 'children': list(scene['nodes']), 'scale': [float(scale)] * 3,
                         'rotation': [0.0, float(np.sin(yaw / 2)), 0.0, float(np.cos(yaw / 2))],
                         'translation': [float(v) for v in translation]})
    scene['nodes'] = [len(doc['nodes']) - 1]
    doc['animations'] = [dict(next(a for a in doc['animations'] if a['name'] == SWIM), name='swim')]
    return doc, binary


def main() -> None:
    doc, binary = build()
    out = pp.HERE / 'work/seamonster/mm9_deco_seamonster_anim.glb'
    out.parent.mkdir(parents=True, exist_ok=True)
    pp.write_glb(out, doc, binary)
    print(out, out.stat().st_size)
    if '--install' in sys.argv:
        subprocess.run([sys.executable, str(pp.REPO / 'tools/install_model.py'), str(out), '--world', 'mm9'], check=True)


if __name__ == '__main__':
    main()
