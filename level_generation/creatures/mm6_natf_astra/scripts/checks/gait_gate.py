#!/usr/bin/env python3
"""gait_gate.py <glb> [<glb> ...] [--allow up,side,lean,...]: head bobbing and body sway of every walk and run of a two-legged creature. Read only, seconds per file, needs numpy only.

Exit 0 = every clip inside the limits, 1 = something over (named in the last column), 2 = could not measure (joints or clips not found): that is NOT a pass.
Distances are % of the head joint's mean height, so sizes compare; angles in degrees. The model faces +Z, Y is up (all our creature GLBs).
  up / side   vertical and sideways travel of the head     pelvis  sideways travel of the pelvis
  nod / tilt  rotation range of the head                   lean    range of the trunk's sideways lean (pelvis to head)
  quick       bounce faster than two rises per cycle (a jerky head)      stance  mean sideways distance of the feet (report only: compare with Standing and the native sprite)
Limits: user feedback of 2026-12-23 (goblin soldier's walk swayed, lizardman villager's head bobbed). Aim well inside, not at zero: a head on rails looks wrong too.
The head is read at its joint: where that joint sits far from the visible head (mm6_pmn2: 0.4 m above it), up/side/nod are off and only the strip tells.
A limp, a drunk or a shambling undead may exceed them on purpose: say so in the project's README and pass --allow with the names."""
import argparse, json, re, struct, sys
from pathlib import Path
import numpy as np
LIMIT = dict(walk=dict(up=4.0, side=4.5, pelvis=4.0, nod=6, tilt=6, lean=8, quick=.8), run=dict(up=5.5, side=5.0, pelvis=4.5, nod=7, tilt=7, lean=9, quick=.8))
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
def load(path):
    b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = d['accessors'][i]; v = d['bufferViews'][a['bufferView']]; k = NC[a['type']]; t = np.dtype(CT[a['componentType']]); x = np.ndarray((a['count'], k), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', t.itemsize * k), t.itemsize)).astype(float)
        return np.maximum(x / {'i1': 127, 'u1': 255, 'i2': 32767, 'u2': 65535}[t.str[1:]], -1) if a.get('normalized') else x
    return d, acc
def mat(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def pose(d, acc, clip, want, steps=48):
    N = d['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; ch = {}
    for c in clip['channels']:
        s = clip['samplers'][c['sampler']]; o = acc(s['output'])
        if c['target']['path'] not in ('translation', 'rotation', 'scale'): continue
        if s.get('interpolation') == 'CUBICSPLINE': o = o[1::3]
        ch[c['target']['node'], c['target']['path']] = (acc(s['input'])[:, 0], o, s.get('interpolation') == 'STEP')
    T = max(v[0][-1] for v in ch.values()); P = np.zeros((steps + 1, len(want), 3)); Q = np.zeros((steps + 1, len(want), 3, 3))
    for f, t in enumerate(np.linspace(0, T, steps + 1)):
        M = {}
        def val(i, k, rest):
            if (i, k) not in ch: return np.array(N[i].get(k, rest), float)
            x, y, step = ch[i, k]; j = int(np.clip(np.searchsorted(x, t, 'right') - 1, 0, max(len(x) - 2, 0)))
            if len(x) == 1: return y[0]
            u = np.clip((t - x[j]) / (x[j + 1] - x[j]), 0, 1); u = float(u >= 1) if step else u; z = -y[j + 1] if k == 'rotation' and y[j] @ y[j + 1] < 0 else y[j + 1]; return y[j] * (1 - u) + z * u
        def g(i):
            if i not in M:
                m = np.eye(4)
                if 'matrix' in N[i]: m = np.array(N[i]['matrix'], float).reshape(4, 4).T
                else: q = val(i, 'rotation', [0, 0, 0, 1]); m[:3, :3] = mat(q / np.linalg.norm(q)) * val(i, 'scale', [1, 1, 1]); m[:3, 3] = val(i, 'translation', [0, 0, 0])
                M[i] = g(par[i]) @ m if i in par else m
            return M[i]
        for k, i in enumerate(want): m = g(i); P[f, k] = m[:3, 3]; Q[f, k] = m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0)
    return P, Q, T
def joints(d):
    J = sorted({j for s in d.get('skins', []) for j in s['joints']}); nm = {i: d['nodes'][i].get('name', '') for i in J}
    def one(*pats):
        for p in pats:
            r = [i for i in J if re.search(p, nm[i], re.I)]
            if r: return min(r, key=lambda i: len(nm[i]))
    side = lambda s, w: (rf'(^|[_:. ]){s[0]}[_. ]?{w}$', rf'{s}[_. ]?{w}$', rf'{w}[_. ]?({s[0]}|{s})$')
    return one(r'(^|[_:. ])head$', r'head$'), one(r'pelvis$', r'hips?$'), one(*side('left', 'foot'), *side('left', 'ankle')), one(*side('right', 'foot'), *side('right', 'ankle')), one(*side('left', 'thigh'), *side('left', 'upleg')), one(*side('right', 'thigh'), *side('right', 'upleg'))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('glb', nargs='+'); ap.add_argument('--allow', default=''); a = ap.parse_args(); allow = set(filter(None, a.allow.split(','))); code = 0
    for path in a.glb:
        d, acc = load(path); jt = joints(d); name = Path(path).stem; clips = [c for c in d.get('animations', []) if re.search(r'walk|run|jog|sprint|stride|gait', c.get('name', ''), re.I) and not re.search(r'attack|death|cast|hit|turn', c['name'], re.I)]
        if jt[0] is None or (jt[1] is None and None in jt[4:]) or not clips: print(f'{name:24} NOT MEASURED: {"no walk or run clip" if clips == [] else "no head or pelvis joint"}'); code = max(code, 2); continue
        hips = jt[1] is None; want = [jt[0], *(jt[4:] if hips else (jt[1], jt[1]))] + ([] if None in jt[2:4] else [*jt[2:4]])      # no pelvis bone: the middle between the hip joints
        for c in clips:
            P, Q, T = pose(d, acc, c, want); h, p = P[:, 0], (P[:, 1] + P[:, 2]) / 2; H = h[:, 1].mean() / 100; A = np.einsum('nij,kj->nik', Q[:, 0], Q[0, 0]); ang = lambda y, x: np.ptp(np.degrees(np.unwrap(np.arctan2(y, x)))); u = h - p
            y = h[:-1, 1] / H; amp = np.abs(np.fft.rfft(y - y.mean())) * 2 / len(y); kind = 'walk' if re.search('walk', c['name'], re.I) else 'run'
            v = dict(up=np.ptp(h[:, 1]) / H, side=np.ptp(h[:, 0]) / H, pelvis=np.ptp(p[:, 0]) / H, nod=ang(A[:, 2, 1], A[:, 2, 2]), tilt=ang(A[:, 1, 0], A[:, 1, 1]), lean=np.ptp(np.degrees(np.arctan2(u[:, 0], u[:, 1]))), quick=np.sqrt((amp[3:9] ** 2).sum()))
            bad = [k for k in v if v[k] > LIMIT[kind][k] + .05]; stance = f'{np.abs((P[:, 3] - P[:, 4])[:, 0]).mean() / H:3.0f}' if len(want) == 5 else '  -'
            if set(bad) - allow: code = 1 if code != 2 else 2
            print(f'{name[:23]:24}{c["name"][:13]:14}{kind:5}{T:4.2f}s ' + ' '.join(f'{k} {x:4.1f}' for k, x in v.items()) + f' stance {stance}  ' + ('ok' if not bad else 'OVER ' + ','.join(k + ('(allowed)' if k in allow else '') for k in bad)))
    sys.exit(code)
