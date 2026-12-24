"""Writes scripts/face.json: her own marks from the head masters ('to', working frame of head_refs.py) and, for the 'from' side, the marks of the m464 face carried over
through the common MPFB cage (same topology, so the lid, lip and brow lines are the same rows of points). Reads mm8_m464_opus/{work/body.npz,scripts/face.json}, writes nothing there."""
import json, re, sys
import numpy as np
from pathlib import Path
import geo
from geo import Tree
P = Path(__file__).resolve().parents[1]; O = P.parent / 'mm8_m464_opus'; K, Z0 = .000278, 1.5628
old = json.loads((O / 'scripts/face.json').read_text())
fr = lambda pts: [[round(640 + (x - 637.5) * 1.2, 1), round(556 + (y - 530) * 1.2, 1)] for x, y in pts]          # original master pixels -> working frame
YM = np.array([(280, 270), (300, 290), (340, 326), (372, 360), (392, 383), (410, 400), (425.5, 415), (440, 427), (455, 440), (468, 455), (486, 473), (500, 488), (530, 525), (556, 556), (600, 592), (636, 628), (665.5, 656), (706, 694), (735, 724), (760, 750), (803, 792), (870, 860), (1270, 1260)], float)
XM = np.array([(280, 1), (400, 1.05), (420, 1.1), (500, 1.1), (530, 1.05), (560, 1.05), (640, 1.03), (700, 1.03), (740, 1.), (900, 1), (1300, 1)], float)
yy = lambda p: float(np.interp(p, YM[:, 0], YM[:, 1])); xx = lambda h, p: h * float(np.interp(p, *XM.T))
new = {k: v for k, v in old.items() if k not in ('fringe',)}; new.update(k=K, z0=Z0)
new['push'] = [[640 - xx(640 - p[0], p[1]), yy(p[1]), *p[2:]] for p in old['push']]; new['push2'] = [[640 - xx(640 - p[0], p[1]), yy(p[1]), *p[2:]] for p in old['push2']]
new['crease'] = [dict(c, pts=[[640 - xx(640 - x, y), yy(y)] for x, y in c['pts']]) for c in old['crease']]
for k in ('depth', 'lips', 'socket'): new[k] = [[round(xx(h, y), 1), round(yy(y), 1), m] for h, y, m in old[k]]
new['hold'] = [[h, round(yy(y), 1)] for h, y in old['hold']]
new['profile'] = [[330, 12.2], [360, 11.2], [385, 11.4], [404, 12.4], [430, 14.6], [452, 16.2], [472, 14.6], [496, 10.8], [520, 5.4], [545, .6], [556, 0], [591, 12.0], [606, 12.4], [622, 10.2], [633, 9.6], [641, 10.2], [655, 12.6], [663, 12.0], [674, 11.2], [684, 11.8], [692, 13.6], [704, 15.6], [720, 15.4], [748, 14.4], [770, 15.6], [782, 18]]
new['ear'] = dict(old['ear'], shift=[0, 4, -9], tall=1.18); new['lift'] = [[540, 0], [640, 3], [690, 7], [730, 11], [770, 14.5], [808, 16], [840, 15.5], [900, 8], [1000, 0]]
new['depth'] = [q for q in new['depth'] if not q[0] > 140]
for q in new['depth']:                                       # a narrower bridge than the m464 nose
    if q[0] < 40 and q[1] < 530: q[2] += 1.8
CHIN = {}
new['push2'] += [[624, 545, [9, 9, 9], 1.6, [0, -1, 0]], [640, 573, [7, 8, 7], 1.8, [0, -1, 0]], [612, 541, [6, 8, 6], .7, [0, -1, 0]]]
new['soften'] = old['soften'] + [[140, 230, 500, 690, 30, 100, 300]]
new['globe'] = dict(hw=105, py=438, front=27.0, r=[16, 14.2, 14.2], iris=[105.6, 438, 20.7, 7.2]); new['jaw'] = json.loads((P / 'scripts/face_jaw.json').read_text()) if (P / 'scripts/face_jaw.json').exists() else [[600, 0], [900, 0]]; new['skull'] = [.005, .075, 1.10, .0]; new['nail'] = 1.0
M = json.loads((P / 'scripts/face_to.json').read_text()); TO = {k: fr(v) for k, v in M.items()}
def pre(root, S):
    """head.py up to the wrap, on the whole head of either project"""
    src = (P / 'scripts/head.py').read_text(); a = src.index('def globe('); b = src.index('def push('); c = src.index('TIP = sv[(np.abs'); d = src.index('for p in S[\'push\']'); s = src[:src.index('GLOBE = ')] + src[d:src.index('\n', d)]
    s = re.sub(r'keep = .*?; sv, sF', "keep = W[:, [i for i, n in enumerate(bn) if n == 'head' or n.startswith(('neck', 'jaw', 'oris', 'levator', 'ocul', 'orbic', 'special', 'temporal', 'risor', 'eye'))]].sum(1)[f].mean(1) > .5; sv, sF", s, count=1)
    g = {}; s = s.replace('from geo import *', 'from geo import *\nP = __import__("pathlib").Path(ROOT)').replace("json.loads((P / 'scripts/face.json').read_text())", 'FACE'); g.update(ROOT=str(root), FACE=S); exec(compile(s, 'pre', 'exec'), g); return g['sv'], g['sT']
va, ta = pre(O, old); vb, tb = pre(P, new); assert (ta == tb).all(), 'topology differs'
T = Tree(va, ta); out = []
for c in old['wrap']:
    c = dict(c); f = np.array(c['from'], float)
    if len(f) == 1 and c['from'] == c['to']: x, y = f[0]; q = [[round(640 - xx(640 - x, y), 1), round(yy(y), 1)]]; out.append({'from': q, 'to': q} if y not in CHIN else {'from': [[q[0][0], CHIN[y][0]]], 'to': [[q[0][0], CHIN[y][1]]]}); continue
    f = np.array(geo.spline(f, 14)) if len(f) > 1 else f; o = np.c_[(f[:, 0] - 640) * old['k'], np.full(len(f), -.6), old['z0'] - (f[:, 1] - 556) * old['k']]; d, t = T.ray(o, [0, 1, 0])[:2]
    if 'lid' in c or c.get('name') in ('stomion',):                 # a mark that falls into the open eye goes back onto the lid
        for _ in range(12):
            e = T.ray(o + [0, 0, 1.2e-3 * np.sign(-c.get('lid', [-1])[0])], [0, 1, 0])[0]; g = d > e + .0015
            if not g.any(): break
            o[g, 2] += .4 * old['k'] * np.sign(-c.get('lid', [-1])[0]); d, t = T.ray(o, [0, 1, 0])[:2]
        print(c.get('name'), 'depth mm', ((d - .6 - va[:, 1][np.abs(va[:, 0]) < .001].min()) * 1e3).round(1))
    t = np.asarray(t).astype(int); q = o + np.outer(d, [0, 1, 0]); tri = va[ta[t]]
    e1, e2, r = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0], q - tri[:, 0]; a, b, cc_ = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); d1, d2 = (r * e1).sum(1), (r * e2).sum(1); D = a * cc_ - b * b; u, v = (cc_ * d1 - b * d2) / D, (a * d2 - b * d1) / D
    m = vb[tb[t]]; q = m[:, 0] + u[:, None] * (m[:, 1] - m[:, 0]) + v[:, None] * (m[:, 2] - m[:, 0]); g = np.c_[640 + q[:, 0] / K, 556 + (Z0 - q[:, 2]) / K].round(1).tolist()
    nm = c.get('name') or f"p{int(c['from'][0][0])}"; c['from'] = g
    if nm in TO: c['to'] = TO[nm]
    else: print('no mark for', nm); continue
    c['name'] = nm; out.append(c); print(nm, 'from', g[0], g[len(g) // 2], g[-1], 'to', c['to'][0], c['to'][-1])
new['wrap'] = out; F = np.array(TO['crease'], float); new['lidfold'] = [(F[1:] + [0, 1.5]).round(1).tolist(), 27.2]; json.dump(new, open(P / 'scripts/face.json', 'w'), indent=0)
