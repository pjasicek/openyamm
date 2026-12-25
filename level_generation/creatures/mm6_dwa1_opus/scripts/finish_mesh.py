"""Finishing round after STOP B: moves points of the frozen game mesh, never its triangles or UVs. finish_mesh.py -> work/rig.npz, new sums in work/uv/FROZEN (the old ones stay in FROZEN_stopB).
Run it after every rig_mesh.py: it knows the mesh of the freeze by its sums, does nothing on a finished one and stops on any other. The paint maps keep reading the old positions (work/uv/raster_*).
1 tunic, skirt and belt: the cloth goes in under the belt, the belt's edges lie on it. 2 soles: flat, under three millimetres wider than the boot, the welt runs into the boot. 3 beard: stored normals that point
against their triangle; the plug under the jaw."""
import json, sys
import numpy as np
import geo
P = geo.P; YC = -.03; g = dict(np.load(P / 'work/rig.npz')); FZ = geo.U / 'FROZEN'; OLD = geo.U / 'FROZEN_stopB'
if not OLD.exists(): OLD.write_text(FZ.read_text())
now = geo.sums(g); old = json.loads(OLD.read_text())
if now != old:
    assert now == json.loads(FZ.read_text()), 'neither the frozen nor the finished mesh'; print('FINISH already done'); sys.exit()
V, F, cn = g['v'].copy(), g['f'], g['cn'].astype(float).copy(); PN = [str(x) for x in g['parts']]; part = g['part']; fp = part[F[:, 0]]; unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12); at = lambda n: np.flatnonzero(part == PN.index(n)); V0 = V.copy()
def facen(f): return np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
def corners(sel, deg):
    """stored normals of the triangles sel anew: mean over the triangles of the same place within deg degrees"""
    f = F[sel]; n = facen(f); u = unit(n); key = {}; q = np.round(V[f], 6)
    for i in range(len(f)):
        for j in range(3): key.setdefault(tuple(q[i, j]), []).append(i)
    for i in range(len(f)):
        for j in range(3): k = [x for x in key[tuple(q[i, j])] if u[x] @ u[i] > np.cos(np.radians(deg))]; cn[sel[i], j] = unit(n[k].sum(0))
# ---- 1 belt: 4 rows of 20 points: the outer face .621 to .722, and one lip row above and below it
b = at('Belt').reshape(4, 20); rad_ = lambda p: np.hypot(p[..., 0], p[..., 1] - YC); ang = lambda p: np.arctan2(p[..., 1] - YC, p[..., 0]); zm = V[b][..., 2].mean(1); order = np.argsort(zm); print('belt rows', zm.round(4), rad_(V[b]).mean(1).round(4))
outer = [r for r in range(4) if rad_(V[b[r]]).mean() >= np.sort(rad_(V[b]).mean(1))[1] - 1e-9]
top = max(range(4), key=lambda r: V[b[r]][:, 2].mean() + rad_(V[b[r]]).mean()); low = min(range(4), key=lambda r: V[b[r]][:, 2].mean() - rad_(V[b[r]]).mean()); lipt = max((r for r in range(4) if r != top), key=lambda r: V[b[r]][:, 2].mean()); lipl = min((r for r in range(4) if r != low), key=lambda r: V[b[r]][:, 2].mean()); print('belt outer top/low rows', top, low, 'lips', lipt, lipl)
def face(p, z):
    """radius of the belt's outer face at the angle of p and height z, on its flat facets"""
    a = ang(p); A = ang(V0[b[top]]); o = np.argsort(A); A2 = np.r_[A[o][-1] - 2 * np.pi, A[o], A[o][0] + 2 * np.pi]; i = np.searchsorted(A2, a) - 1; out = []
    for row in (low, top): q = V0[b[row]][o]; q = np.r_[q[-1:], q, q[:1]]; p0, p1 = q[i][:, :2] - [0, YC], q[i + 1][:, :2] - [0, YC]; d = np.c_[np.cos(a), np.sin(a)]; e = p1 - p0; out.append(((p0[:, 0] * e[:, 1] - p0[:, 1] * e[:, 0]) / (d[:, 0] * e[:, 1] - d[:, 1] * e[:, 0]), p0[:, 2] if p0.shape[1] > 2 else q[i][:, 2]))
    t = np.clip((z - out[0][1]) / (out[1][1] - out[0][1]), 0, 1); return out[0][0] * (1 - t) + out[1][0] * t
def setrad(i, r): d = unit(np.c_[V[i, 0], V[i, 1] - YC]); V[i, 0] = d[:, 0] * r; V[i, 1] = YC + d[:, 1] * r
i = at('Tunic'); z = V[i, 2]
for lo, hi, gap in ((.690, .735, .0045), (.655, .690, .0075)): k = i[(z > lo) & (z < hi)]; r = face(V[k], V[k, 2]) - gap; print('tunic row', len(k), 'out by mm', ((r - rad_(V[k])) * 1000).min().round(1), ((r - rad_(V[k])) * 1000).max().round(1)); setrad(k, np.maximum(rad_(V[k]), r))
i = at('Skirt'); k = i[(V[i, 2] > .655)]; r = face(V[k], V[k, 2]) - .0060; print('skirt top row', len(k), 'out by mm', ((r - rad_(V[k])) * 1000).min().round(1), ((r - rad_(V[k])) * 1000).max().round(1)); setrad(k, np.maximum(rad_(V[k]), r))
for row, dz in ((lipt, -.012), (lipl, .012)): k = b[row]; ref = V0[b[top if row == lipt else low]]; V[k, 2] = ref[:, 2] + dz * .35; setrad(k, rad_(ref) - .0125)      # the lips run into the cloth
corners(np.flatnonzero(fp == PN.index('Belt')), 40); s = np.flatnonzero(np.isin(fp, [PN.index('Tunic')]) & (V[F][:, :, 2].min(1) < .735) & (V[F][:, :, 2].min(1) > .60)); keep = cn.copy(); corners(s, 60)
# ---- 2 soles: 4 rows of 18 points: bottom, its edge, upper edge, inner row under the boot
for sd in 'LR':
    k = at('BootSole.' + sd).reshape(4, 18); T = V0[F[fp == PN.index('Boot.' + sd)]]; m = V0[k[1]].mean(0); seg = []
    for h in np.arange(.022, .062, .002):                  # outline of the boot at several heights
        s_ = T[..., 2] - h; c = (s_.min(1) < 0) & (s_.max(1) > 0)
        for t, q in zip(T[c], s_[c]):
            e = [t[x] + (t[y] - t[x]) * (q[x] / (q[x] - q[y])) for x, y in ((0, 1), (1, 2), (2, 0)) if q[x] * q[y] < 0]
            if len(e) == 2: seg.append((h, e[0][:2] - m[:2], e[1][:2] - m[:2]))
    H = np.array([x[0] for x in seg]); p0, p1 = np.array([x[1] for x in seg]), np.array([x[2] for x in seg])
    def reach(d, hs):
        e = p1 - p0; den = d[0] * e[:, 1] - d[1] * e[:, 0]; den = np.where(np.abs(den) < 1e-12, 1e-12, den); r = (p0[:, 0] * e[:, 1] - p0[:, 1] * e[:, 0]) / den; u = (p0[:, 0] * d[1] - p0[:, 1] * d[0]) / den; ok = (u >= -1e-6) & (u <= 1 + 1e-6) & (r > 0) & (np.abs(H[:, None] - np.array(hs)).min(1) < 1e-6); return r[ok].max() if ok.any() else np.nan
    D = unit(V0[k[1]][:, :2] - m[:2]); hs = np.unique(H); R1 = np.array([reach(d, hs) for d in D]); R2 = np.array([reach(d, [hs[np.argmin(np.abs(hs - .026))]]) for d in D]); R2 = np.where(np.isfinite(R2), R2, R1 - .010); r1 = R1 + .0026
    for row, r, zz in ((0, r1 - .0030, 0.), (1, r1, .0035), (2, r1, .0185), (3, np.minimum(R2 - .008, r1 - .012), .0245)): V[k[row], :2] = m[:2] + D * r[:, None]; V[k[row], 2] = zz
    print('sole', sd, 'was wider than the boot by mm', ((np.linalg.norm(V0[k[1]][:, :2] - m[:2], axis=1) - R1) * 1000).round(1).tolist(), 'boot under its widest line at .026 mm', ((R1 - R2) * 1000).round(1).tolist()); corners(np.flatnonzero(fp == PN.index('BootSole.' + sd)), 45)
# ---- the plug under the jaw (a box of 8 points) showed as a skin flap beside the beard in profile: narrower and right into the beard, touch.py paints it as beard
k = np.flatnonzero((part == PN.index('Skin')) & (np.abs(np.abs(V[:, 0]) - .038) < 1e-4) & ((np.abs(V[:, 1] + .092) < 1e-4) | (np.abs(V[:, 1] + .048) < 1e-4)) & ((np.abs(V[:, 2] - 1.076) < 1e-4) | (np.abs(V[:, 2] - 1.116) < 1e-4))); assert len(k) == 8, len(k); V[k, 0] *= np.where(V[k, 1] < -.07, .030, .012) / .038; V[k, 1] = np.where(V[k, 1] < -.07, -.106, -.048)
# ---- 3 beard
# its back sheet lay up to three millimetres in front of the front sheet along the edges and at the tip (black facets, both sheets on one place): the back's points go behind it
bf = np.flatnonzero(fp == PN.index('Beard')); FB = F[bf]; _, weld = np.unique(np.round(V0, 6), axis=0, return_inverse=True); weld = weld.ravel(); back = np.zeros(weld.max() + 1, bool); un_ = unit(facen(FB)); vn = np.zeros((weld.max() + 1, 3)); np.add.at(vn, weld[FB].ravel(), np.repeat(facen(FB), 3, 0)); vn = unit(vn)
def swapped(d, right, up, step=.0016):
    """rays along d over the beard: where a face turned away comes first and a front face just behind it: (face, how much)"""
    Q = V[FB]; a, b, z = Q @ right, Q @ up, Q @ d; H = {}
    for i in range(len(FB)):
        ax, by = a[i], b[i]; det = (ax[1] - ax[0]) * (by[2] - by[0]) - (ax[2] - ax[0]) * (by[1] - by[0])
        if abs(det) < 1e-10: continue
        x, y = np.meshgrid(np.arange(np.ceil(ax.min() / step), np.floor(ax.max() / step) + 1), np.arange(np.ceil(by.min() / step), np.floor(by.max() / step) + 1)); u = ((x * step - ax[0]) * (by[2] - by[0]) - (ax[2] - ax[0]) * (y * step - by[0])) / det; w = ((ax[1] - ax[0]) * (y * step - by[0]) - (x * step - ax[0]) * (by[1] - by[0])) / det; m = (u >= 0) & (w >= 0) & (u + w <= 1); zz = z[i, 0] + u[m] * (z[i, 1] - z[i, 0]) + w[m] * (z[i, 2] - z[i, 0])
        for q, t in zip(zip(x[m].astype(int), y[m].astype(int)), zz): H.setdefault(q, []).append((t, i, det < 0))
    out = {}
    for h in H.values():
        h.sort()
        if len(h) > 1 and (un_[h[0][1]] @ d) > 0 and (un_[h[1][1]] @ d) < 0 and h[1][0] - h[0][0] < .02: out[h[0][1]] = max(out.get(h[0][1], 0), h[1][0] - h[0][0])
    return out, len(H)
VB = V.copy()
for it in range(12):
    n_ = 0; mv = np.zeros((weld.max() + 1, 3)); un_ = unit(facen(FB))
    for az in (0, 35, -35, 70, -70, 90, -90):
        z_ = np.radians(az); d = np.array([-np.sin(z_), np.cos(z_), 0.]); out, al = swapped(d, np.array([np.cos(z_), np.sin(z_), 0]), np.array([0, 0, 1.])); n_ += len(out)
        for i, a_ in out.items():
            for j in weld[FB[i]]:
                if vn[j] @ d > -.15: k_ = min(a_ + .0012, .003); mv[j] = mv[j] if np.linalg.norm(mv[j]) >= k_ else d * k_
    if it in (0, 1, 3, 11) or not n_: print('beard sheets, round', it, 'faces swapped', n_)
    if not n_: break
    k_ = np.unique(FB); e_ = V[k_] + mv[weld[k_]] - VB[k_]; V[k_] = VB[k_] + e_ * np.minimum(1, .010 / np.maximum(np.linalg.norm(e_, axis=1), 1e-9))[:, None]
print('beard points moved', int((np.linalg.norm(V - VB, axis=1) > 1e-6).sum()), 'by up to mm', (np.linalg.norm(V - VB, axis=1).max() * 1000).round(1))
s = np.flatnonzero(np.isin(fp, [PN.index(n) for n in ('Beard', 'Moustache.L', 'Moustache.R')])); n0 = unit(facen(F[s])); dot = (cn[s] * n0[:, None]).sum(2); save = cn[s].copy(); corners(s, 75); new = cn[s].copy(); w = np.clip((.45 - dot) / .35, 0, 1)[..., None]; cn[s] = unit(save * (1 - w) + new * w); d2 = (cn[s] * n0[:, None]).sum(2); print('beard corners against their triangle', int((dot < 0).sum()), '->', int((d2 < 0).sum()), 'corrected', int((w > 0).sum()), 'of', dot.size)
# the same for the walls inside the mouth and single corners of skin and tunic
s = np.flatnonzero(np.isin(fp, [PN.index(n) for n in ('Skin', 'Tunic')])); n0 = unit(facen(F[s])); dot = (cn[s] * n0[:, None]).sum(2); save = cn[s].copy(); corners(s, 75); new = cn[s].copy(); w = (dot < .02)[..., None]; cn[s] = np.where(w, new, save); print('skin and tunic corners against their triangle', int((dot < 0).sum()), '->', int(((cn[s] * n0[:, None]).sum(2) < 0).sum()))
d = np.linalg.norm(V - V0, axis=1) * 1000; print('moved', {PN[p]: (int((d[part == p] > .01).sum()), round(float(d[part == p].max()), 1)) for p in np.unique(part[d > .01])}); assert np.isfinite(V).all() and np.isfinite(cn).all()
g['v'] = V; g['cn'] = cn.astype('f4'); np.savez(P / 'work/rig.npz', **g); FZ.write_text(json.dumps(geo.sums(g), indent=1)); print('FINISHED')
