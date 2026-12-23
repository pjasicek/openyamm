"""head1.py prepare <source.glb> <head.glb> <weights.npz> | put <base.glb> <tris.npz>:<target> <out.glb>: LOD1's head by the texture-aware collapse (qem.py) instead of Blender's Decimate. prepare: a copy whose LOD0 mesh is the head
alone, and its weights (env HEADW="hair=2 top=2 face=4 mid=4 ear=4": top = crown, mid = nose, lips and chin; nose = the tip with its wings, lock=1 keeps it exact). put: LOD1's head becomes that list of LOD0 triangles, every corner a vertex of LOD0 with its own UV, normal and weights; the body of LOD1 and all else stay as they are."""
import copy, os, sys, numpy as np; from pathlib import Path; from glblib import Glb; H = 'M424Head'
g = Glb(sys.argv[2]); M = {m['name']: m for m in g.d['meshes']}; head = lambda m: next(p for p in M[m]['primitives'] if g.d['materials'][p['material']]['name'] == H)
if sys.argv[1] == 'prepare':
    from scipy.spatial import cKDTree
    p = head('M424'); r = np.load(Path(__file__).resolve().parents[2] / 'work/frozen/rig.npz'); n = np.array([str(x) for x in r['parts']])[r['part'][r['f'][:, 0]]]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); X = g.acc(p['attributes']['POSITION']).astype(float)[g.acc(p['indices']).reshape(-1, 3)]; c = X.mean(1); lab = n[cKDTree((r['v'] @ C.T)[r['f']].mean(1)).query(c)[1]]
    V = dict(hair=2, face=4, mid=4, ear=4, top=2); V.update({k: float(v) for k, v in (x.split('=') for x in os.environ.get('HEADW', '').split() )}); w = np.ones(len(X)); hr = np.char.startswith(lab, 'Hair'); w[hr] = V['hair']; w[hr & (c[:, 1] > np.quantile(c[hr, 1], .6))] = V['top']; w[np.char.startswith(lab, 'Eye')] = 6; s = lab == 'Skin'; w[s & (np.abs(c[:, 0]) < .055) & (c[:, 2] > .05) & (c[:, 1] > 1.55)] = V['face']; w[s & (np.abs(c[:, 0]) < .022) & (c[:, 2] > .05) & (c[:, 1] > 1.55)] = V['mid']; w[s & (np.abs(c[:, 0]) > .075) & (c[:, 1] > 1.55)] = V['ear']; print('head', len(w), dict(zip(*[z.tolist() for z in np.unique(lab, return_counts=True)])))
    nose = s & (np.abs(c[:, 0]) < .026) & (c[:, 1] > 1.594) & (c[:, 1] < 1.636) & (c[:, 2] > .138); w[nose] = V.get('nose', V['mid']); print('nose tip', int(nose.sum())); z = np.zeros(len(w), bool); np.savez(sys.argv[4], w=w, lock=nose & bool(V.get('lock')), drop=z, free=z); M['M424']['primitives'] = [p]; g.write(sys.argv[3])
else:
    sys.path[:0] = [str(Path(__file__).resolve().parents[3] / 'lod_repair_claude/scripts'), str(Path(__file__).resolve().parents[5] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
    f, t = sys.argv[3].rsplit(':', 1); F = np.load(f)[f'tris_{t}'][:, 1:4]; p, q = head('M424'), head('M424_LOD1'); u, i = np.unique(F, return_inverse=True); at = {}
    for k, a in p['attributes'].items():
        o = g.d['accessors'][a]; at[k] = g.add(g.acc(a)[u], o['type'], o['componentType'], k == 'POSITION')
        if 'normalized' in o: g.d['accessors'][at[k]]['normalized'] = o['normalized']
    q['attributes'] = at; q['indices'] = g.add(i.reshape(-1, 1), 'SCALAR', 5125); B = compact(g.d, g.B); write_glb(Path(sys.argv[4]), g.d, bytes(B)); print('head of LOD1', len(F), 'triangles', len(u), 'vertices')
