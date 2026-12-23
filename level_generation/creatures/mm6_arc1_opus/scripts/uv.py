"""Step 3b: UVs of one texture set with claude_shared/uv_atlas.py (PartUV charts, seam pass, sparrow). uv.py <Head|Body>
Writes work/uv_<set>.blend, .json and work/geo_<set>.npz (v, f, n and uv per corner, fam, part, inner per triangle). FROZEN once painted."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; g = np.load(P / 'work/rig_split.npz'); PT = np.array([str(x) for x in g['parts']]); N = [str(x) for x in g['names']]; FM = g['fam'].astype(str); hd = np.isin(FM, ('Face', 'Hair', 'Eye', 'Strand')); CD = np.load(P / 'work/cards.npz'); again = np.zeros(len(FM), bool); again[CD['first']:] = ~np.isin(CD['tile'], (-1, 0, 1)); inn = g['inner'].astype(bool)
def make(name, k):
    f = g['f'][k]; u, i = np.unique(f, return_inverse=True); me = bpy.data.meshes.new(name); me.from_pydata(g['v'][u].tolist(), [], i.reshape(-1, 3).tolist()); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); assert len(me.polygons) == len(f); return o, u, f
k = hd & ~again if which == 'Head' else ~hd; o, u, f = make(which, k); other = make('Other', ~k)[0]; W = g['w'][u]; v = g['v'][u]; fm, fi = FM[k], inn[k]; ix = np.full(len(g['v']), -1); ix[u] = np.arange(len(u))
def vert(m): r = np.zeros(len(u), bool); r[ix[f[m]].ravel()] = True; return r
for j in np.nonzero((W > 0).any(0))[0]:
    q = o.vertex_groups.new(name=N[j]); [q.add([int(i)], float(W[i, j]), 'REPLACE') for i in np.nonzero(W[:, j])[0]]
def group(n, m): q = o.vertex_groups.new(name=n); [q.add([int(i)], 1., 'REPLACE') for i in np.nonzero(m)[0]]; print('group', n, int(m.sum()))
hid = vert(fi) & ~vert(~fi); group('U_IN', hid)
if which == 'Head': group('U_FACE', vert(fm == 'Face') & (v[:, 1] < -.055) & (v[:, 2] > 1.515) & ~hid); group('U_EYE', vert(fm == 'Eye')); (fm == 'Strand').any() and group('U_CARD', vert(fm == 'Strand')); fac = {'U_FACE': 1.55, 'U_EYE': 2.0, 'U_IN': .35, 'U_CARD': 1.5}
else:
    hand = W[:, [i for i, n in enumerate(N) if 'Hand' in n or 'Finger' in n]].sum(1) > .5; group('U_HAND', vert(fm == 'Skin') & hand); group('U_CHEST', vert(fm == 'Skin') & ~hand & (v[:, 2] > 1.3) & ~hid); group('U_BODICE', vert(np.isin(fm, ('Bodice', 'Buckle', 'Choker'))) & ~hid); group('U_STRING', vert(fm == 'String')); fac = {'U_HAND': 1.4, 'U_CHEST': 1.25, 'U_BODICE': 1.15, 'U_IN': .45, 'U_STRING': .3}
bpy.context.view_layer.objects.active = o; o.select_set(True); rep = uv_atlas.unwrap(o, size=2048 if which == 'Body' else 1024, margin_px=4 if which == 'Body' else 2, cut_closed=True, vis_objects=[other], group_factors=fac)
(P / f'work/uv_{which}.json').write_text(json.dumps(rep, default=str)); me = o.data; assert len(me.polygons) == len(f); c = np.array([me.vertices[i].co[:] for p in me.polygons for i in p.vertices]).reshape(-1, 3, 3); assert np.abs(c - g['v'][f]).max() < 2e-5, 'corner order changed'
uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); tri = np.nonzero(k)[0]
if which == 'Head':      # the repeated strips: place by their own (along, down)
    T_, st, F_ = CD['tile'], CD['st'], g['f']; t0 = np.r_[np.full(CD['first'], -1), T_]
    for src, dst in ((1, range(2, 20)),) if (t0 == 1).any() else ():
        m = t0[tri] == src; key = st[F_[tri[m]]].reshape(-1, 2); val = uv[m].reshape(-1, 2); so, ti = np.unique(key[:, 0].round(6)), np.unique(key[:, 1].round(6)); G_ = np.array([[val[np.abs(key - [a_, b_]).max(1) < 2e-6].mean(0) for b_ in ti] for a_ in so]); 
        for d in dst:
            j = np.nonzero(t0 == d)[0]
            if len(j): q = st[F_[j]]; lo = np.stack([np.stack([np.interp(q[..., 0], so, G_[:, b_, c_]) for c_ in (0, 1)], -1) for b_ in range(len(ti))], -2); w_ = (np.abs(q[..., 1][..., None] - ti) < 2e-6).astype(float); uv = np.r_[uv, (lo * w_[..., None]).sum(-2)]; tri = np.r_[tri, j]
f, fm, fi, k = g['f'][tri], FM[tri], inn[tri], None
np.savez(P / f'work/geo_{which}.npz', v=g['v'], f=f, n=g['n'][f], uv=uv, part=g['part'][f[:, 0]], fam=fm, inner=fi, tri=tri)
e = g['v'][f]; a3 = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); t = uv; a2 = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])); S = 2048 if which == 'Body' else 1024
for x in np.unique(fm): m = fm == x; print(f'  {x:9s} {S * (a2[m].sum() / a3[m].sum()) ** .5:6.0f} px per metre')
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts')}, default=str)[:700]); bpy.data.objects.remove(other); bpy.ops.wm.save_as_mainfile(filepath=str(P / f'work/uv_{which}.blend'))
