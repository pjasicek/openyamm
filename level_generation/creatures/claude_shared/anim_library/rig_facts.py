#!/usr/bin/env python3
"""Measured facts of the donor rigs, for the donor notes (rigs/notes/) and for choosing a donor.

    rig_facts.py build            rigs/facts.json for every rig (under a minute)
    rig_facts.py show lomm/BANDIT

Per rig: joints, skeleton family (rigs with the same family share joint names and hierarchy, so clips move between them),
fingers, sockets, bone lengths. Per clip: `from_stand` / `to_stand` (largest joint angle in degrees between the clip's first
or last pose and the standing pose: under 10 it splices without a blend), `loop` (last against first pose), `stride_m`
(ground covered per cycle, from the speed of the planted foot, for walks and runs), `hips_drop_m`, `trunk_turn` (yaw range of the chest
against the hips), and `mm9_same` (largest angle against the clip of the
same name and rig in MM9: 0 means a copy; clips that MM9 renamed, trimmed or retimed are not recognised, see the donor note).
"""
import hashlib, json, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]; RIGS = REPO / 'anim_library/rigs'
VENV = REPO / 'level_generation/creatures/claude_shared/gltf_venv/bin/python3'
try:
    import numpy as np
except ImportError:
    os.execv(VENV, [str(VENV), *sys.argv])


class Glb:
    def __init__(self, path):
        b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]
        self.j = json.loads(b[20:20 + n]); self.bin = b[28 + n:]; j = self.j
        self.nodes = j['nodes']; self.parent = [-1] * len(self.nodes)
        for i, nd in enumerate(self.nodes):
            for c in nd.get('children', []): self.parent[c] = i
        self.joints = j['skins'][0]['joints'] if j.get('skins') else []
        self.order = []; roots = [i for i, p in enumerate(self.parent) if p < 0]
        while roots:
            i = roots.pop(); self.order.append(i); roots += self.nodes[i].get('children', [])
        self.name = [nd.get('name', str(i)) for i, nd in enumerate(self.nodes)]
        self.clips = {a['name']: a for a in j.get('animations', [])}

    def acc(self, i):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]
        n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(self.bin, '<f4', a['count'] * n, o).reshape(a['count'], n).astype(float)

    def sample(self, clip, fps=30):
        a = self.clips[clip]; ch = {}; end = 0
        for c in a['channels']:
            s = a['samplers'][c['sampler']]; t = self.acc(s['input'])[:, 0]; end = max(end, t[-1])
            ch[c['target']['node'], c['target']['path']] = t, self.acc(s['output'])
        t = np.linspace(0, end, max(2, int(round(end * fps)) + 1)); q, p = {}, {}
        for i, nd in enumerate(self.nodes):
            k = ch.get((i, 'rotation'))
            if k:
                kt, kv = k; kv = kv.copy()
                for x in range(1, len(kv)):
                    if kv[x] @ kv[x - 1] < 0: kv[x] *= -1
                r = np.stack([np.interp(t, kt, kv[:, c]) for c in range(4)], 1)
            else: r = np.tile(np.array(nd.get('rotation', (0, 0, 0, 1)), float), (len(t), 1))
            q[i] = r / np.linalg.norm(r, axis=1, keepdims=True)
            k = ch.get((i, 'translation'))
            p[i] = np.stack([np.interp(t, k[0], k[1][:, c]) for c in range(3)], 1) if k else np.tile(np.array(nd.get('translation', (0, 0, 0)), float), (len(t), 1))
        R, T = {}, {}
        for i in self.order:
            m = mat(q[i]); u = self.parent[i]
            R[i], T[i] = (m, p[i]) if u < 0 else (R[u] @ m, T[u] + np.einsum('fab,fb->fa', R[u], p[i]))
        return t, q, R, T


def mat(q):
    x, y, z, w = q.T
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z),
                     2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)


def angle(a, b, joints): return max((float(np.degrees(2 * np.arccos(min(1, abs(a[j] @ b[j]))))) for j in joints), default=0.0)


MAIN = ('pelvis', 'spine', 'neck', 'head', 'clavicle', 'upperarm', 'forearm', 'hand', 'thigh', 'calf', 'foot')


def facts(rig):
    g = Glb(REPO / rig['glb']); js = g.joints; low = {j: n.lower() for j, n in enumerate(g.name)}
    def find(*words): return next((j for j in low if all(w in low[j] for w in words)), None)
    tree = sorted(f'{g.name[j]}<{g.name[g.parent[j]] if g.parent[j] >= 0 else ""}'.lower() for j in js)
    body = [j for j in js if any(w in low[j] for w in MAIN) and 'hand1' not in low[j]] or js     # hair, cloth and fingers do not count
    out = {'rig': f"{rig['source']}/{rig['rig']}", 'joints': len(js), 'family': hashlib.md5('|'.join(tree).encode()).hexdigest()[:6],
           'fingers': sum('finger' in n for n in low.values()), 'joint_names': [g.name[j] for j in js], 'clips': {}}
    stand = next((c['clip'] for c in rig['clips'] if c['role'] == 'standing'), None)
    ref = {j: v[0] for j, v in g.sample(stand)[1].items()} if stand else None
    twin = None; tp = RIGS / 'mm9' / Path(rig['glb']).name
    if rig['source'] == 'lomm' and tp.exists(): twin = Glb(tp); tn = {twin.name[j]: j for j in twin.joints}
    hips = next((x for x in (find('pelvis'), find('hips'), g.parent[find('spine')] if find('spine') else None, js[0] if js else None) if x is not None and x >= 0), None); chest = find('spine2') or find('spine1') or find('spine')
    feet = [j for j in (find('l foot'), find('r foot')) if j is not None]
    for c in rig['clips']:
        t, q, R, T = g.sample(c['clip']); d = {}
        d['loop'] = round(angle({j: q[j][0] for j in js}, {j: q[j][-1] for j in js}, body), 1)
        if ref: d['from_stand'] = round(angle({j: q[j][0] for j in js}, ref, body), 1); d['to_stand'] = round(angle({j: q[j][-1] for j in js}, ref, body), 1)
        if hips is not None: y = T[find('l thigh') or hips][:, 1]; d['hips_drop_m'] = round(float(y[0] - y.min()), 3)
        if hips is not None and chest is not None and chest != hips:
            rel = np.einsum('fba,fbc->fac', R[hips], R[chest]); rel = np.einsum('ba,fbc->fac', rel[0], rel)
            tr = np.clip((np.einsum('faa->f', rel) - 1) / 2, -1, 1); d['trunk_turn'] = round(float(np.degrees(np.arccos(tr)).max()), 1)
        if feet and c['role'] in ('walking', 'run') and len(t) > 4:
            s = []
            for f in feet:
                y = (T[f][1:, 1] + T[f][:-1, 1]) / 2; v = np.diff(T[f][:, 2]) * 30; low_foot = (y < y.min() + .25 * (y.max() - y.min())) & (v < 0)
                if low_foot.any(): s.append(-float(np.median(v[low_foot])) * t[-1])      # stance speed times the cycle
            if s: d['stride_m'] = round(float(np.mean(s)), 2)
        if twin and c['clip'] in twin.clips:
            q2 = twin.sample(c['clip'])[1]; both = [j for j in body if g.name[j] in tn]
            d['mm9_same'] = round(max(angle({j: q[j][int(u * (len(t) - 1))] for j in both}, {j: q2[tn[g.name[j]]][int(u * (len(q2[0]) - 1))] for j in both}, both) for u in (0, .25, .5, .75, 1)), 1) if both else None
        out['clips'][c['clip']] = d
    return out


def main():
    if sys.argv[1:2] == ['show']:
        d = json.loads((RIGS / 'facts.json').read_text())[sys.argv[2]]; idx = json.loads((RIGS / 'index.json').read_text())['rigs']
        r = next(x for x in idx if f"{x['source']}/{x['rig']}" == sys.argv[2])
        print({k: v for k, v in d.items() if k != 'clips'}); print({k: v for k, v in r.items() if k != 'clips'})
        for c in r['clips']: print({**c, **d['clips'][c['clip']]})
        return
    rigs = json.loads((RIGS / 'index.json').read_text())['rigs']
    with ProcessPoolExecutor(10) as ex: res = list(ex.map(facts, rigs))
    fam = {}
    for r in res: fam.setdefault(r['family'], []).append(r['rig'])
    for r in res: r['same_skeleton_as'] = [x for x in fam[r['family']] if x != r['rig']]
    (RIGS / 'facts.json').write_text(json.dumps({r['rig']: r for r in res}, indent=0)); print(len(res), 'rigs,', len(fam), 'skeleton families')


if __name__ == '__main__': main()
