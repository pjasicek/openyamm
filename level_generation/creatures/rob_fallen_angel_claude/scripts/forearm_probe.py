"""Forearm fix (rob_fix_fa, 2026-12-12): radius and colour profile of both forearms in the rest pose, from the elbow
joint to the wrist joint, for a skinned GLB (LOD0 = the first mesh with a skin; every primitive of it).
Vertices taken: those whose largest weight is on the upper arm, forearm (twist) or hand joint of that side, within
9 cm of the elbow-wrist axis and between 10 % above the elbow and 5 % past the wrist. Per 5 % station: vertex count,
median / p90 radial distance and the mean base colour sampled at the vertices' UVs (default material).
A cuff shows as a step of the p90 radius between neighbouring stations.
Usage: forearm_probe.py <glb> [--list]"""
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402


def side_of(name):
    n = name.lower()
    if re.search(r'(^|[ _.])l([ _.]|$)|left', n):
        return 'L'
    if re.search(r'(^|[ _.])r([ _.]|$)|right', n):
        return 'R'
    return None


def kind_of(name):
    n = name.lower()
    if 'socket' in n or 'finger' in n or 'thumb' in n or 'sleeve' in n:
        return None
    if 'forearm' in n:
        return 'forearm'
    if 'upperarm' in n or re.search(r'(^|[ _])(left|right)?arm$', n):
        return 'upper'
    if re.search(r'hand$|hand[ _.]?(l|r|left|right)$', n):
        return 'hand'
    return None


def main():
    path = sys.argv[1]
    G = Glb(path)
    doc = G.doc
    names = [n.get('name', '') for n in doc['nodes']]
    skin = doc['skins'][0]
    jn = [names[j] for j in skin['joints']]
    ibm = G.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    bindpos = {jn[k]: np.linalg.inv(ibm[k])[:3, 3] for k in range(len(jn))}
    if '--list' in sys.argv:
        for k, n in enumerate(jn):
            print(k, n, np.round(bindpos[n], 3), side_of(n), kind_of(n))
        return
    node = next(n for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
    prims = doc['meshes'][node['mesh']]['primitives']
    P, J, W, C = [], [], [], []
    for prim in prims:
        p = G.accessor(prim['attributes']['POSITION'])
        P.append(p)
        J.append(G.accessor(prim['attributes']['JOINTS_0']))
        W.append(G.accessor(prim['attributes']['WEIGHTS_0']))
        col = np.full((len(p), 3), np.nan)
        mat = doc['materials'][prim['material']] if 'material' in prim else None
        if mat and 'baseColorTexture' in mat.get('pbrMetallicRoughness', {}) and 'TEXCOORD_0' in prim['attributes']:
            img = np.asarray(G.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
                                     ['source']).convert('RGB'), float)
            uv = G.accessor(prim['attributes']['TEXCOORD_0'])
            h, w = img.shape[:2]
            x = np.clip((uv[:, 0] % 1) * w, 0, w - 1).astype(int)
            y = np.clip((uv[:, 1] % 1) * h, 0, h - 1).astype(int)
            col = img[y, x]
        C.append(col)
    P, J, W, C = (np.concatenate(a) for a in (P, J, W, C))
    top = J[np.arange(len(J)), W.argmax(1)]
    for side in ('R', 'L'):
        sj = {k: [n for n in jn if side_of(n) == side and kind_of(n) == k] for k in ('upper', 'forearm', 'hand')}
        fa = sorted(sj['forearm'], key=len)
        if not fa or not sj['hand']:
            print(side, 'no forearm/hand joints', sj)
            continue
        e = bindpos[fa[0]]
        w = bindpos[sorted(sj['hand'], key=len)[0]]
        ax = w - e
        L = np.linalg.norm(ax)
        ax /= L
        ids = [jn.index(n) for n in sj['upper'] + sj['forearm'] + sj['hand']]
        d = P - e
        t = d @ ax
        radial = np.linalg.norm(d - np.outer(t, ax), axis=1)
        sel = np.isin(top, ids) & (radial < 0.09) & (t > -0.10 * L) & (t < 1.05 * L)
        print(f'{side} {fa[0]} -> {sj["hand"][0]}  elbow {np.round(e, 3)} length {L:.3f}')
        prev = None
        for s in np.arange(-0.10, 1.05, 0.05):
            m = sel & (t >= s * L) & (t < (s + 0.05) * L)
            if m.sum() == 0:
                continue
            r = radial[m]
            p90 = np.percentile(r, 90) * 100
            step = '' if prev is None else f'{p90 - prev:+5.2f}'
            prev = p90
            c = np.nanmean(C[m], 0)
            print(f'  t {s:+.2f} n {m.sum():4d} r med {np.median(r) * 100:5.2f} p90 {p90:5.2f} step {step:>6}'
                  f'  rgb {np.round(c).astype(int) if np.all(np.isfinite(c)) else "-"}')


if __name__ == "__main__":
    main()
