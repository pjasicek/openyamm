"""Step 6: the game mesh (LOD0): the finished skin reduced by quadrics with weights, horns, claws, teeth and arrow in their light versions -> work/low.npz. low.py [triangles of the skin]"""
import subprocess, sys, json, re
from limb import *
import parts as PT
if __name__ == '__main__':
    K = json.loads((P / 'scripts/low.json').read_text()); TARGET = int(sys.argv[1]) if len(sys.argv) > 1 else K['skin']; H = Mesh.load(P / 'work/high.npz'); v, f, SKIN = H.p['Skin']; f = tri(f); d = np.load(P / 'work/skin.npz'); J = dict(zip([str(x) for x in d['bn']], d['J'])); T0 = Tree(d['v'], d['f']); _, ti, _, bc, _ = T0.near(v, 1.); bn = [str(x) for x in d['bn']]
    W = (d['W'][T0.f[ti]] * bc[..., None]).sum(1); ts = (d['ts'][T0.f[ti]] * bc).sum(1); part = d['part'][T0.f[ti][:, 0]]; grp = lambda *k: W[:, [i for i, n in enumerate(bn) if any(q in n for q in k)]].sum(1)
    E = edges(f); area = np.zeros(len(v)); ar = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1); [np.add.at(area, f[:, k], ar) for k in range(3)]
    eyes = [H.p['Eye.' + o][0] for o in 'LR']; ec = [np.r_[(e[:, 0].min() + e[:, 0].max()) / 2, e[-1, 1] + (np.ptp(e[:, 0]) / 2), e[-1, 2]] for e in eyes]; er = np.ptp(eyes[0][:, 0]) / 2
    # what nobody sees: the bags behind the eyes and the deep mouth
    vn = vnorm(v, f); hid = np.zeros(len(v), bool)
    for c in ec: q = v - c; l = np.linalg.norm(q, axis=1); hid |= (l < er * 1.9) & ((q * vn).sum(1) < 0) & (q[:, 1] > -.35 * er)
    q = np.ones(len(v)); hz = J['head'][2]; m_ = lambda c, r: ss(1.25, .85, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - np.array(c) / 100) / (np.array(r) / 100), axis=1))
    for c, r, w in K['boxes']: q = np.maximum(q, 1 + (w - 1) * m_(c, r))
    hn = grp('wrist', 'finger', 'metacarpal'); q = np.maximum(q, 1 + (K['hand'] - 1) * ss(.4, .7, hn)); q = np.maximum(q, 1 + (K['fingers'] - 1) * ss(.4, .7, grp(*[f'finger{i}-{j}' for i in range(1, 6) for j in (2, 3)]))); q = np.where(part > 0, np.maximum(q, K['foot']), q); q = np.where(ts > .08, K['tail'], q); q = np.where(hid, .02, q); q = smooth(q[:, None], E, 3, .5)[:, 0]
    keep = ~hid[f].all(1); vv, ff, qq = compact(v, f[keep], q[:, None]); ff = np.array(ff, 'i4'); np.savez(P / 'work/tmp/red.npz', **{'Skin|v': vv, 'Skin|f': ff, 'Skin|q': qq[:, 0], 'Skin|n': np.array([TARGET, 40.])}); subprocess.run([str(P.parent / 'claude_shared/meshlab_venv/bin/python'), str(P / 'scripts/reduce.py'), str(P / 'work/tmp/red.npz')], check=True)
    r = np.load(P / 'work/tmp/red.npz'); rv, rf = r['Skin|rv'], r['Skin|rf'].astype('i4'); L = Mesh(); L.add('Skin', rv, rf, SKIN); O, _ = PT.build(False); print('open borders', [(len(l), rv[l].mean(0).round(3).tolist()) for l in border(rf)])
    for n, (a, b, c, k) in O.items():
        b = tri(b); L.add(n, a, b, c)
    L.save(P / 'work/low.npz'); from collections import Counter; cn = Counter()
    for n, x in L.p.items(): cn[re.sub(r'\d|\.[LR]', '', n)] += len(tri(x[1]))
    print('LOW', sum(cn.values()), dict(cn))
