"""UVs (Blender, claude_shared/uv_atlas.py: PartUV charts, seam pass, sparrow packing) on the frozen mesh: uv.py <Body|Head|Sword>. Writes work/frozen/geo_<set>.npz (v, f, uv per corner, n corner normals, part, mat, lin, hid, ri = rig vertex per corner). Linings are cut loose first, so that no chart of the
outside takes a lining's small scale; so are the face and the hidden skin. Whiskers and laces get no charts: they lie on a small patch of their own in a free corner (strip()). Once only: packing differs from run to run."""
import bpy, sys, json, os
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[2]; WD = P / 'work'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
which = sys.argv[sys.argv.index('--') + 1]; out = WD / f'frozen/geo_{which}.npz'; assert not out.exists(), 'frozen'; HEAD = ('Head', 'Eyes', 'UpperTeeth', 'LowerTeeth', 'Tongue', 'Whiskers'); PATCH = ('Whiskers', 'Laces')
if which == 'Sword': d = np.load(WD / 'frozen/sword.npz'); V, F, fm = d['v'], d['f'], d['mat'].astype(str); fp = fm.copy(); lin = hid = np.zeros(len(F), bool)
else: d = np.load(WD / 'frozen/rig.npz'); V, F, fm, fp, lin, hid = d['v'].astype(float), d['f'], d['mat'].astype(str), d['fpart'].astype(str), d['lin'], d['hid']
own = np.ones(len(F), bool) if which == 'Sword' else np.isin(fp, HEAD) if which == 'Head' else ~np.isin(fp, HEAD); mine = own & ~np.isin(fp, PATCH); fc = V[F].mean(1); fnn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
cls = lin.astype(int)
if which == 'Head':                                        # the face (dense) and the large patches nobody sees (sparse) are cut loose too: a chart takes one scale as a whole
    lab = np.arange(len(V)); h_ = F[hid & own]
    for _ in range(200): l2 = lab.copy(); np.minimum.at(l2, h_.ravel(), np.repeat(lab[h_].min(1), 3)); lab = l2
    c_ = np.bincount(lab[F[:, 0]] * (hid & own), minlength=len(V)); hid = hid & own & (c_[lab[F[:, 0]]] >= 25) & (fp == 'Head'); near = (fp == 'Head') & (fc[:, 1] < -.30); cls = cls + 2 * hid + 4 * (near & ~hid)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    key = F[k] * 8 + cls[k][:, None]; u, i = np.unique(key, return_inverse=True); i = i.reshape(-1, 3); me = bpy.data.meshes.new(name); me.from_pydata(V[u // 8].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(i)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4')); return o, i
o, idx = make(which, mine); others = [make('Other', ~mine)[0]] if which != 'Sword' else []; kw = {}
if which != 'Sword':
    d_ = np.load(WD / 'frozen/rig.npz'); key = F[mine] * 8 + cls[mine][:, None]; uq = np.unique(key) // 8; W = d_['w'][uq]
    for j in np.flatnonzero(W.max(0) > .004):
        vg = o.vertex_groups.new(name=str(d_['names'][j]))
        for x in np.flatnonzero(W[:, j] > .004): vg.add([int(x)], float(W[x, j]), 'REPLACE')
def group(n, faces): vg = o.vertex_groups.new(name=n); vg.add([int(x) for x in np.unique(idx[faces])], 1., 'REPLACE')
fk, ck, lk, hk = fp[mine], fc[mine], lin[mine], hid[mine]
if which == 'Head': group('FACE', (np.isin(fk, ('Eyes',)) | ((fk == 'Head') & (ck[:, 1] < -.30))) & ~hk); group('HID', hk); kw = dict(head_groups=('FACE',), head_factor=1.55, group_factors=dict(HID=.30))
if which == 'Body': group('LINE', lk); group('HID', hk & ~lk); group('TRIM', np.isin(fk, ('Pouch', 'Stud', 'StrapEnd', 'HandClaws', 'ToeClaws', 'Toes')) | ((fk == 'Arms') & (ck[:, 1] < -.26))); kw = dict(head_groups=(), group_factors=dict(LINE=.30, HID=.40, TRIM=1.25))
bpy.context.view_layer.objects.active = o; o.select_set(True); SIZE = dict(Body=2048, Head=1024, Sword=1024)[which]
rep = uv_atlas.unwrap(o, size=SIZE, margin_px=4 if which == 'Body' else 3, cut_closed=True, vis_objects=others, weld=0, **kw, **(dict(sparrow_fill=.40) if which == 'Sword' else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (WD / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; uv = np.empty(len(me.loops) * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); x = np.array([a.co[:] for a in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); ri = F[fid]; e = np.linalg.norm(V[ri][:, :, None] - x[f][:, None], axis=3); od = e.argmin(1); assert np.take_along_axis(e, od[:, None], 1).max() < 3e-5; ri = np.take_along_axis(ri, od, 1); uv = uv[lp]
np.savez(WD / f'tmp/uv_raw_{which}.npz', ri=ri, uv=uv, fid=fid)
def strip(name, uv):
    """whiskers, laces: all pieces side by side on one patch; u along the piece, v round it"""
    N = SIZE; m = np.zeros((N, N), bool)
    for t in uv * N:
        a, b = np.floor(t.min(0)).astype(int) - 1, np.ceil(t.max(0)).astype(int) + 1; y, z = np.mgrid[max(a[1], 0):min(b[1], N), max(a[0], 0):min(b[0], N)]; q = np.stack([z + .5, y + .5], -1); s = [np.cross(t[(i + 1) % 3] - t[i], q - t[i]) for i in range(3)]; s = np.stack(s); m[max(a[1], 0):min(b[1], N), max(a[0], 0):min(b[0], N)] |= ((s > -2).all(0) | (s < 2).all(0))
    m[[0, -1]] = m[:, [0, -1]] = True; D = np.zeros((N, N), int); e_ = ~m
    while e_.any(): D += e_; t = e_.copy(); t[1:] &= e_[:-1]; t[:-1] &= e_[1:]; e_ = t.copy(); e_[:, 1:] &= t[:, :-1]; e_[:, :-1] &= t[:, 1:]
    y, z = np.unravel_index(D.argmax(), D.shape); r = min(int(D.max()) - 4, 30 if name == 'Laces' else 12); print('patch', name, 'half', r, 'px at', z, y); assert r >= 5; k = np.flatnonzero(fp == name); u_, inv = np.unique(F[k], return_inverse=True); inv = inv.reshape(-1, 3); lab = np.arange(len(u_))
    for _ in range(99): l2 = lab.copy(); np.minimum.at(l2, inv.ravel(), np.repeat(lab[inv].min(1), 3)); lab = l2
    X = V[u_]; q = np.zeros((len(u_), 2))
    for c in np.unique(lab): i = lab == c; Y = X[i] - X[i].mean(0); a = np.linalg.svd(Y, full_matrices=False)[2]; s = Y @ a.T; q[i] = np.c_[s[:, 0] / np.abs(s[:, 0]).max(), s[:, 1] / max(np.abs(s[:, 1]).max(), 1e-9)]
    return k, (np.array([z + .5, y + .5]) + q[inv] * r * .92) / N, F[k]
for name in PATCH:
    if (own & (fp == name)).any(): k, u2, r2 = strip(name, uv); uv, ri, fid = np.concatenate([uv, u2]), np.concatenate([ri, r2]), np.r_[fid, k]
ar = np.linalg.norm(fnn, axis=1); fu = fnn / np.maximum(ar, 1e-14)[:, None]; grp = np.unique(fp, return_inverse=True)[1] * 2 + lin; grp[np.isin(fp, ('Head', 'Arms'))] = 999      # head and arms are one skin: no seam in the light
at = {}
for i in range(len(F)):
    for a in F[i]: at.setdefault((int(a), int(grp[i])), []).append(i)
n = np.empty((len(ri), 3, 3)); hard = which == 'Sword'
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[(int(ri[r, c]), int(grp[i]))]); q = q[fu[q] @ fu[i] > (.60 if hard else -.30)]; s = fnn[q].sum(0) if len(q) else fnn[i]; l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else (fu[i] if ar[i] > 1e-14 else [0, 0, 1])
np.savez(out, v=V, f=ri, uv=uv, n=n, part=fp[fid], mat=fm[fid], lin=lin[fid], hid=hid[fid], ri=ri, fid=fid); assert len(np.unique(fid)) == own.sum(); print('GEO', which, len(ri), 'tris, uv', uv.min((0, 1)).round(3), uv.max((0, 1)).round(3), 'min |n|', np.linalg.norm(n, axis=2).min().round(3))
