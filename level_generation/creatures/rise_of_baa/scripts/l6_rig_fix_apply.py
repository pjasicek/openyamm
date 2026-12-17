#!/usr/bin/env python3
"""Lane L6 grip fixes: apply a finger rig fit (l6_finger_fit.py's JSON) to any build of the same body (same rig,
clips, geometry; textures may differ; far LODs may be rebuilt from LOD0). Idempotent: an input already fixed gives
the same output.
  * joints: each moved joint's rest translation, every translation key of it in every clip, and its inverse bind
    matrix in every skin take the fit's values. Each must equal its pre-fix value or already the new one (1e-4),
    else exit 1 and nothing is written.
  * weights: on every mesh (every LOD and shadow), each vertex carrying weight on the hand group (the hand and its
    finger joints) has that total re-split by the fractions of the nearest fit point (bind space, LOD0 vertices; a
    far LOD's vertex takes its nearest LOD0 vertex's split); its other influences stay. Influences are the top 4,
    renormalised to the vertex's previous weight sum. Shared JOINTS/WEIGHTS accessors are written once.
Prints per mesh the vertices re-split and how many carry finger weight.
Usage: l6_rig_fix_apply.py <in glb> <out glb> <fit json>"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb  # noqa: E402

src, dst, fit_path = sys.argv[1:4]
fit = json.loads(Path(fit_path).read_text())
g = Glb(src)
doc = g.json
names = [n.get('name') for n in doc['nodes']]
ni = {n: i for i, n in enumerate(names)}
bad = []


def put(acc_index, values):
    acc = doc['accessors'][acc_index]
    view = doc['bufferViews'][acc['bufferView']]
    dt = {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[acc['componentType']]
    comps = values.shape[1] if values.ndim > 1 else 1
    if view.get('byteStride', 0) not in (0, np.dtype(dt).itemsize * comps):
        raise SystemExit(f'accessor {acc_index} is interleaved')
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    data = np.ascontiguousarray(values, dt).tobytes()
    g.bin[start:start + len(data)] = data
    if 'min' in acc:
        acc['min'] = np.asarray(values, dt).reshape(len(values), -1).min(0).tolist()   # as stored
        acc['max'] = np.asarray(values, dt).reshape(len(values), -1).max(0).tolist()


def near(v, refs, tol=1e-4):
    v = np.asarray(v, float)
    return any(np.abs(v - np.asarray(r, float)).max() <= tol for r in refs)


# joints: rest translation, translation keys, inverse binds
plan_keys = []
for n, j in fit['joints'].items():
    if n not in ni:
        raise SystemExit(f'joint {n} not in {src}')
    tb, tn = j['translation_before'], j['translation']
    if not near(doc['nodes'][ni[n]].get('translation', [0, 0, 0]), [tb, tn]):
        bad.append(f'{n} rest translation {doc["nodes"][ni[n]].get("translation")}')
    for an in doc.get('animations', []):
        for ch in an['channels']:
            if ch['target']['node'] == ni[n] and ch['target']['path'] == 'translation':
                vals = g.accessor(an['samplers'][ch['sampler']]['output']).astype(float)
                if not all(near(v, [tb, tn]) for v in vals):
                    bad.append(f'{an["name"]} {n} translation keys')
                plan_keys.append((an, ch, len(vals), tn))
for sk in doc.get('skins', []):
    if 'inverseBindMatrices' not in sk:
        continue
    IB = g.accessor(sk['inverseBindMatrices']).astype(float).reshape(-1, 16)
    for n, j in fit['joints'].items():
        if ni[n] in sk['joints']:
            k = sk['joints'].index(ni[n])
            if not near(IB[k], [j['inverse_bind_before'], j['inverse_bind']]):
                bad.append(f'{n} inverse bind')
if bad:
    print('NOT THE EXPECTED BODY, nothing written:\n  ' + '\n  '.join(bad))
    sys.exit(1)
uses = {}
for an in doc.get('animations', []):
    for ch in an['channels']:
        o = an['samplers'][ch['sampler']]['output']
        uses[o] = uses.get(o, 0) + 1
for an, ch, cnt, tn in plan_keys:
    smp = an['samplers'][ch['sampler']]
    vals = np.tile(np.asarray(tn, float), (cnt, 1))
    if uses[smp['output']] == 1:
        put(smp['output'], vals)
    else:
        an['samplers'].append({'input': smp['input'], 'output': g.append_accessor(vals, 'VEC3'),
                               'interpolation': smp.get('interpolation', 'LINEAR')})
        ch['sampler'] = len(an['samplers']) - 1
for n, j in fit['joints'].items():
    doc['nodes'][ni[n]]['translation'] = [float(x) for x in j['translation']]
for sk in doc.get('skins', []):
    if 'inverseBindMatrices' not in sk:
        continue
    IB = g.accessor(sk['inverseBindMatrices']).astype(np.float32).reshape(-1, 16).copy()
    for n, j in fit['joints'].items():
        if ni[n] in sk['joints']:
            IB[sk['joints'].index(ni[n])] = np.asarray(j['inverse_bind'], np.float32)
    put(sk['inverseBindMatrices'], IB)
print('joints: rest translation, translation keys', len(plan_keys), 'channels, inverse binds of', len(fit['joints']))

# weights
W = fit['weights']
pts = np.asarray(W['points'], float)
frac = np.asarray(W['fractions'], float)
tree = cKDTree(pts)
done = set()
for mi, mesh in enumerate(doc['meshes']):
    skin_nodes = [n for n in doc['nodes'] if n.get('mesh') == mi and 'skin' in n]
    sk = doc['skins'][skin_nodes[0]['skin']] if skin_nodes else doc['skins'][0]
    group = [sk['joints'].index(ni[n]) for n in W['joints']]
    for pr in mesh['primitives']:
        at = pr['attributes']
        if 'JOINTS_0' not in at or 'WEIGHTS_0' not in at:
            continue
        key = (at['JOINTS_0'], at['WEIGHTS_0'])
        if key in done:
            print(f'  {mesh["name"]}: shares its weights with a mesh already done')
            continue
        done.add(key)
        P = g.accessor(at['POSITION']).astype(float)
        Jx = g.accessor(at['JOINTS_0']).astype(np.int64)
        Wx = g.accessor(at['WEIGHTS_0']).astype(float)
        ing = np.isin(Jx, group) & (Wx > 0)
        rows = np.flatnonzero(ing.any(1))
        _, nn = tree.query(P[rows])
        nfing = 0
        for r, k in zip(rows, nn):
            tot = Wx[r][ing[r]].sum()
            infl = {}
            for jj, ww in zip(Jx[r], Wx[r]):
                if ww > 0 and jj not in group:
                    infl[int(jj)] = infl.get(int(jj), 0) + ww
            for gj, f in zip(group, frac[k]):
                if f > 0:
                    infl[gj] = infl.get(gj, 0) + tot * f
            top = sorted(infl.items(), key=lambda x: (-x[1], x[0]))[:4]
            s0 = Wx[r].sum()
            ssum = sum(w for _, w in top)
            jrow = [j for j, _ in top] + [0] * (4 - len(top))
            wrow = [w / ssum * s0 for _, w in top] + [0.0] * (4 - len(top))
            nfing += any(j in group[1:] and w > 0 for j, w in top)
            old = {}
            for jj, ww in zip(Jx[r], Wx[r]):
                if ww > 0:
                    old[int(jj)] = old.get(int(jj), 0) + ww
            if set(old) == {j for j, w in top} and all(abs(old[j] - w / ssum * s0) < 2e-5 for j, w in top):
                continue                                   # already this split (a fixed input): leave the bytes
            Jx[r] = jrow
            Wx[r] = wrow
        put(at['JOINTS_0'], Jx)
        put(at['WEIGHTS_0'], Wx)
        print(f'  {mesh["name"]}: {len(rows)} hand-group vertices re-split, {nfing} with finger weight')
g.write(dst)
print('WROTE', dst)
