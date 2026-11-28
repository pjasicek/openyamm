#!/usr/bin/env python3
"""Posed scenes for the visibility count: the Pit Lord body (LOD0 skinned) plus all eight installed add-ons on their
nodes, at a set of clip times; writes work/vis_scene.npz (per pose: all triangles, owner part index or -1 for the
body, face index in the owner's LOD0 = the single-side source's face index)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import preview  # noqa: E402

BODY = HERE / 'work/before/assets_source/hh_pitlord.glb'
PARTS = [('horns', 'B_Head'), ('pauldron_l', 'B_L_Pauldron'), ('pauldron_r', 'B_R_Pauldron'),
         ('bracer_l', 'B_L_Forearm'), ('bracer_r', 'B_R_Forearm'), ('greave_l', 'B_L_Calf'),
         ('greave_r', 'B_R_Calf'), ('scythe', 'Socket_Scythe')]


def poses(m):
    out = [(None, 0.0)]
    for clip in m.clips:
        L = m.clip_times(clip)[-1]
        ts = {'PL_Attack': [0.25 * L, 0.729], 'PL_Strike': [0.38 * L, 1.167], 'PL_Dead': [0.0],
              'PL_Walking': [0.25 * L, 0.75 * L], 'PL_Death': [0.5 * L, L]}.get(clip, [0.5 * L])
        out += [(clip, float(t)) for t in ts]
    return out


def main():
    g = preview.glb_pose.Glb(BODY)
    m = preview.glb_pose.Model(g)
    atts = [f'{HERE}/work/before/export/hh_pitlord_{p}.glb:{n}' for p, n in PARTS]
    data = {}
    plist = poses(m)
    for k, (clip, t) in enumerate(plist):
        groups = preview.scene(str(BODY), clip, t, atts)
        tris = np.concatenate(groups)
        owner = np.concatenate([np.full(len(gr), i - 1) for i, gr in enumerate(groups)])
        face = np.concatenate([np.arange(len(gr)) for gr in groups])
        data[f'tris{k}'] = tris.astype(np.float32)
        data[f'owner{k}'] = owner
        data[f'face{k}'] = face
        print('POSE', k, clip, round(t, 3), len(tris))
    data['poses'] = np.array(json.dumps(plist))
    data['parts'] = np.array(json.dumps([p for p, _ in PARTS]))
    np.savez_compressed(HERE / 'work/vis_scene.npz', **data)


if __name__ == '__main__':
    main()
