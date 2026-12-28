"""spikes.py <shape|paint>: the studs of the bracers become short pale horn spikes as on the native sprite, in the same six triangles and on the same UVs. shape: apex drawn out in work/claude/rig.npz and in the frozen copies.
paint: the painted swatch references_repaint/spike.png round every cone (tip = middle of its chart) in paint_Body.npz and bake_Body.npz. Both can run again and again; paint runs after every merge.py Body and bake.py Body."""
from tx import *
from PIL import Image
H, R = .0165, .0108                                     # height over the leather and radius of the foot, metres
def cones(f): t = f.reshape(-1, 6, 3); a = np.array([np.bincount(x.ravel()).argmax() for x in t]); return t, a
if sys.argv[1] == 'shape':
    r = dict(np.load(P / 'work/claude/rig.npz')); v = r['v'] = r['v'].copy(); tag = np.array([str(x) for x in r['mats']])[r['mat']]; k = np.char.startswith(tag, 'Stud'); t, ap = cones(r['f'][k]); before = v.copy()
    for x, a in zip(t, ap):
        rim = np.setdiff1d(x.ravel(), a); m = v[rim].mean(0); c = np.cross(v[x[:, 1]] - v[x[:, 0]], v[x[:, 2]] - v[x[:, 0]]).sum(0); n = un(c); d = v[rim] - m; s = R / np.linalg.norm(d, axis=1).mean(); v[rim] = m + d * min(s, 1.15); v[a] = m + n * H
    print('spikes', len(t), 'moved vertices', int((np.abs(v - before).max(1) > 1e-9).sum()), 'of', len(v), 'largest move mm', round(float(np.linalg.norm(v - before, axis=1).max() * 1e3), 1)); np.savez(P / 'work/claude/rig.npz', **r); np.savez(Z / 'rig.npz', **r)
    g = dict(np.load(Z / 'geo_Body.npz')); nv = r['v']; q = np.char.startswith(g['tag'].astype(str), 'Stud'); g['v'] = nv.copy(); f = g['f']; assert np.array_equal(np.sort(r['f'][g['fid']], 1), np.sort(f, 1)); n = g['n'] = g['n'].copy(); t, ap = cones(f[q])
    fn = un(np.cross(nv[t[:, :, 1]] - nv[t[:, :, 0]], nv[t[:, :, 2]] - nv[t[:, :, 0]])); idx = np.flatnonzero(q).reshape(-1, 6)
    for i, a, x, w in zip(idx, ap, t, fn):              # round cone: a foot corner takes both its faces, the tip the face itself
        for j, tr, e in zip(i, x, w):
            for c in range(3): n[j, c] = e if tr[c] == a else un(w[(x == tr[c]).any(1)].sum(0))
    np.savez(Z / 'geo_Body.npz', **g); [np.savez(Z / f'geo_{w}.npz', **{**dict(np.load(Z / f'geo_{w}.npz')), 'v': nv}) for w in ('Head',)]
else:
    g, t = texels('Body'); fc = t['face']; own = fc >= 0; F = np.maximum(fc, 0); m = own & np.char.startswith(g['tag'].astype(str), 'Stud')[F]; f = g['f']; q = np.char.startswith(g['tag'].astype(str), 'Stud'); tt, ap = cones(f[q]); at = np.zeros(len(f), int); at[q] = np.repeat(np.arange(len(tt)), 6)
    A = g['v'][ap]; M = np.array([g['v'][np.setdiff1d(x.ravel(), a)].mean(0) for x, a in zip(tt, ap)]); ax = un(A - M); X = t['pos'][m].astype(float); s = at[F[m]]; h = (((X - M[s]) * ax[s]).sum(1) / np.linalg.norm(A - M, axis=1)[s]).clip(0, 1); e1 = un(np.cross(ax, [0.3, .9, .2])); e2 = np.cross(ax, e1); d = X - M[s]; u = (np.arctan2((d * e2[s]).sum(1), (d * e1[s]).sum(1)) / (2 * np.pi) + s * .37) % 1
    im = np.asarray(Image.open(IN / 'spike.png').convert('RGB').resize((256, 256), Image.LANCZOS), 'f4') / 255; c = im[((1 - h) * 251 + 2).astype(int), (u * 255).astype(int)]
    z = dict(np.load(W / 'paint_Body.npz')); z['col'] = z['col'].copy(); z['col'][m] = c; z['best'][m] = 1; np.savez(W / 'paint_Body.npz', **z); b = dict(np.load(W / 'bake_Body.npz')); b['n'] = b['n'].copy(); b['n'][m] = [0, 0, 1]; b['ao'] = b['ao'].copy(); b['ao'][m] = .45 + .55 * ss(0, .45, h); np.savez(W / 'bake_Body.npz', **b); print('spikes painted, texels', int(m.sum()), 'median', (np.median(c, 0) * 255).round())
