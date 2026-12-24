"""cape_shift.py: the long cape behind the right upper arm goes back a little, or it cuts into the arm in Standing (lead, 24 Dec 2026). One smooth shift as a function of the place in the rest pose, the same for every level and shadow.
    cape_shift.py sources              work/rig.npz, work/final.npz, work/frozen/final.npz, always from the copies in work/before_cape/ (made the first time)
    cape_shift.py undo                 those three back
    cape_shift.py glb <in> <out>       every mesh of a GLB made before the shift (cape points found by their place in the atlas; shadows by their weights)
    cape_shift.py shadows <in> <out>   the kept shadow shapes s0-s3.npz
    cape_shift.py try <back mm> ...    measures only: contact of cape and right arm below the shoulder piece"""
import shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P / 'work/reduce/scripts')]; SRC = ('rig.npz', 'final.npz', 'frozen/final.npz'); OLD = P / 'work/before_cape'
BACK, OUT = .012, .000; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def field(p, back=None): z = p[:, 2]; k = ss(-.135, -.185, p[:, 0]) * np.exp(-((z - 1.225) / .10) ** 2) * ss(1.350, 1.290, z) * ss(1.02, 1.09, z); return k[:, None] * [-OUT, BACK if back is None else back, 0]
def turned(p, n):
    """normals under the shift: inverse transpose of its slope"""
    h = 1e-4; J = np.stack([(p + field(p) - (p - e) - field(p - e)) / h for e in np.eye(3) * h], -1); m = np.linalg.solve(J.transpose(0, 2, 1), n[..., None])[..., 0]; return m / np.linalg.norm(m, axis=1)[:, None]
def sources():
    if not OLD.exists(): (OLD / 'frozen').mkdir(parents=True); [shutil.copy2(P / 'work' / f, OLD / f) for f in SRC]
    for f in SRC:
        z = dict(np.load(OLD / f)); PN = [str(x) for x in z['parts']]; m = z['part'] == PN.index('Cape'); v = z['v'].copy(); v[m] += field(v[m])
        if 'nrm' in z: z['nrm'] = z['nrm'].copy(); z['nrm'][m] = turned(z['v'][m], z['nrm'][m])
        if 'nrmc' in z: k = z['part'][z['f'][:, 0]] == PN.index('Cape'); n = z['nrmc'].copy(); q = z['v'][z['f'][k]]; n[k] = turned(q.reshape(-1, 3), n[k].reshape(-1, 3)).reshape(-1, 3, 3); z['nrmc'] = n
        d = np.linalg.norm(v - z['v'], axis=1); z['v'] = v; np.savez_compressed(P / 'work' / f, **z); print('SHIFT', f, 'points moved', int((d > 1e-6).sum()), 'most mm', round(d.max() * 1e3, 2))
def glb(a, b):
    from glblib import Glb
    g = Glb(a); d = g.d; z = np.load(P / 'work/outfit/final/painted/m294_part.npz'); names = np.array([str(x) for x in z['names']]); cape = names == 'Cape'; N = z['part'].shape[0]; jn = [d['nodes'][j]['name'] for j in d['skins'][0]['joints']]; cj = np.array([n.startswith('B_Cape') for n in jn]); ref = np.load(OLD / 'final.npz'); PN = [str(x) for x in ref['parts']]
    for m in d['meshes']:
        for p in m['primitives']:
            at = p['attributes']; X = g.acc(at['POSITION']).astype(float); r = X @ C; f = np.linalg.norm(field(r), axis=1) > 1e-6; w = sum((g.acc(at['WEIGHTS_' + k]) * cj[g.acc(at['JOINTS_' + k]).astype(int)]).sum(1) for k in '01' if 'WEIGHTS_' + k in at)
            if 'NecromancerHead' in d['materials'][p['material']]['name']: continue
            if 'TEXCOORD_0' in at and '_LOD2' not in m['name'] and '_LOD3' not in m['name']: uv = g.acc(at['TEXCOORD_0']); ij = np.clip((uv * N).astype(int), 0, N - 1); k = cape[z['part'][ij[:, 1], ij[:, 0]]]
            else: k = w > .02      # far levels have their own atlas, shadows none: only the cape hangs on the chains here (the shoulder piece moves with the spine)
            print(f"  {m['name']:26s} cape points {int(k.sum())} (by weight {int((w > .02).sum())}), in the zone {int((k & f).sum())}; others in the zone {int((~k & f).sum())}"); k &= f
            if not k.any(): continue
            Y = X.copy(); Y[k] = (r[k] + field(r[k])) @ C.T; q = d['accessors'][at['POSITION']]; at['POSITION'] = g.add(Y, 'VEC3', q['componentType'], True)
            if 'NORMAL' in at: n = g.acc(at['NORMAL']).astype(float); n[k] = turned(r[k], n[k] @ C) @ C.T; at['NORMAL'] = g.add(n, 'VEC3', 5126)
    g.write(b); print('SHIFT GLB', b)
def shadows(a, b):
    a, b = Path(a), Path(b); b.mkdir(parents=True, exist_ok=True); names = [str(x) for x in np.load(P / 'work/rig.npz')['names']]; cj = np.array([n.startswith('B_Cape') for n in names])
    for i in range(4):
        z = dict(np.load(a / f's{i}.npz')); X = z['X'].copy(); up = X[:, 1].max() - X[:, 1].min() > X[:, 2].max() - X[:, 2].min(); r = X @ C if up else X; k = z['W'][:, cj].sum(1) > .02; r2 = r.copy(); r2[k] += field(r[k]); z['X'] = r2 @ C.T if up else r2; np.savez(b / f's{i}.npz', **z); print(f'SHIFT s{i}', 'glTF axes' if up else 'own axes', 'points moved', int((np.linalg.norm(r2 - r, axis=1) > 1e-6).sum()))
def measure(values):
    from cape_arm import B, inside, sets, skin; from cape_arm import c
    z = np.load((OLD if OLD.exists() else P / 'work') / 'rig.npz'); g0 = {k: z[k] for k in z.files}; PN = [str(x) for x in g0['parts']]; cf, arms = sets(g0); af = arms['R']; ci, ai = np.unique(cf), np.unique(af); mc = np.full(len(g0['v']), -1); ma = mc.copy(); mc[ci] = range(len(ci)); ma[ai] = range(len(ai)); low = np.einsum('kb,fba->kfa', B, g0['v'][cf]).reshape(-1, 3)[:, 2] < 1.27
    for b in values:
        g = dict(g0); g['v'] = g0['v'].copy(); g['v'][ci] += field(g0['v'][ci], b * 1e-3); o = []
        for clip in ('Standing', 'Fidget', 'Cast', 'Hit', 'Death', 'Walking', 'Jog'):
            r = []
            for f in range(0, len(c[clip + '|R']), 3 if clip in ('Standing', 'Fidget') else 1): V, _ = skin(g, clip, f, ci); A, _ = skin(g, clip, f, ai); e, _ = inside(np.einsum('kb,fba->kfa', B, V[mc[cf]]).reshape(-1, 3), A, ma[af]); r.append(e[low].max() * 1e3)
            o.append(f'{clip} {max(r):.1f} mm, over 1 mm in {sum(x > 1 for x in r)}/{len(r)}')
        print(b, 'mm:', '; '.join(o), flush=True)
if __name__ == '__main__':
    k, *a = sys.argv[1:]
    if k == 'undo': [shutil.copy2(OLD / f, P / 'work' / f) for f in SRC]; print('UNDONE')
    else: dict(sources=sources, glb=glb, shadows=shadows, **{'try': lambda *q: measure([float(x) for x in q])})[k](*a)
