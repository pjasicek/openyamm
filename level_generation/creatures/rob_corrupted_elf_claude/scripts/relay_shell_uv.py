"""Re-lay the UVs of a hood_shell.py part (hood or cloak) for the texture gates (atlas >= 65 %, stretch p90 <= 1.5):
the column-by-arc layout stretched the hood 3:1 (and its squeezed lining 10:1).

Charts: the outer surface and the lining, each cut along the back's centre column (every LOD has a column there: its
column count is even), give four discs (outer left and right, lining left and right). LOD0's are flattened by least
squares conformal maps (LSCM, the apex welded), scaled to one texel density (the lining --lining-k times as dense,
linear: it shows only inside the opening and under the hem) and packed into the square with sparrow
(claude_shared/sparrow_pack.py, continuous rotation, --sep texels apart). The rim keeps the outer edge's UVs.

The far LODs share LOD0's texture: each far-LOD vertex takes the new UV at its place in the old layout's parameter
space (column fraction, arc fraction), interpolated in LOD0's triangle of the same chart there. Vertices on the cut
are split per chart. Positions, normals, weights and triangles are otherwise unchanged.

Usage: relay_shell_uv.py <in npz> <out npz> [--size 1024] [--sep 4] [--lining-k 0.6] [--seconds 20] [--runs 4]"""
import argparse
import os
import subprocess
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr

HERE = Path(__file__).resolve().parent
SH = HERE.parents[1] / 'claude_shared'
ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('dst')
ap.add_argument('--size', type=int, default=1024)
ap.add_argument('--sep', type=float, default=4)
ap.add_argument('--lining-k', type=float, default=0.6)
ap.add_argument('--seconds', type=int, default=20)
ap.add_argument('--runs', type=int, default=4)
args = ap.parse_args()
z = dict(np.load(args.src))
nl = sum(1 for k in z if k.endswith('_outer_positions'))


def old_param(uv, outer):
    """the old layout's (column fraction, arc fraction)"""
    if outer:
        return np.c_[(uv[:, 0] - 0.01) / 0.72, (uv[:, 1] - 0.01) / 0.98]
    return np.c_[(uv[:, 0] - 0.77) / 0.22, (uv[:, 1] - 0.01) / 0.98]


def split_lod(li):
    """per primitive: vertex params and per-triangle chart (0 outer L, 1 outer R, 2 lining L, 3 lining R)"""
    uo = z[f'lod{li}_outer_uv'].astype(float)
    ui = z[f'lod{li}_inner_uv'].astype(float)
    fo = z[f'lod{li}_outer_triangles'].reshape(-1, 3).astype(np.int64)
    fi = z[f'lod{li}_inner_triangles'].reshape(-1, 3).astype(np.int64)
    n = len(uo)
    po = old_param(uo, True)
    pi = old_param(ui, False)
    # rim vertices (index >= n) carry an outer vertex's old UV exactly
    key = {tuple(np.round(u, 7)): k for k, u in enumerate(uo)}
    rim_src = np.array([key[tuple(np.round(u, 7))] for u in ui[n:]], dtype=np.int64)
    pi[n:] = po[rim_src]
    co = np.where(po[fo, 0].mean(1) < 0.5, 0, 1)
    rim_tri = (fi >= n).all(1)
    ci = np.where(pi[fi, 0].mean(1) < 0.5, 2, 3)
    ci[rim_tri] -= 2                     # a rim triangle lies in the outer chart of its side
    return dict(n=n, po=po, pi=pi, fo=fo, fi=fi, co=co, ci=ci, rim_src=rim_src, rim_tri=rim_tri)


def lscm(P, T):
    """least squares conformal map of a disc: P (n x 3), T (m x 3); two far boundary vertices pinned"""
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    x = e1 / np.linalg.norm(e1, axis=1, keepdims=True)
    nrm = np.cross(e1, e2)
    area2 = np.linalg.norm(nrm, axis=1)
    ok = area2 > 1e-14
    T, e1, e2, x, nrm, area2 = T[ok], e1[ok], e2[ok], x[ok], nrm[ok], area2[ok]
    y = np.cross(nrm / area2[:, None], x)
    z0 = np.zeros(len(T), complex)
    z1 = np.linalg.norm(e1, axis=1) + 0j
    z2 = (e2 * x).sum(1) + 1j * (e2 * y).sum(1)
    W = np.stack([z2 - z1, z0 - z2, z1 - z0], 1) / np.sqrt(area2)[:, None]
    m, n = len(T), len(P)
    rows = np.repeat(np.arange(m), 3)
    cols = T.reshape(-1)
    Mr = coo_matrix((W.real.reshape(-1), (rows, cols)), shape=(m, n)).tocsc()
    Mi = coo_matrix((W.imag.reshape(-1), (rows, cols)), shape=(m, n)).tocsc()
    # pins: the two boundary vertices farthest apart
    edges = np.sort(np.r_[T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]], 1)
    ue, cnt = np.unique(edges, axis=0, return_counts=True)
    bv = np.unique(ue[cnt == 1])
    B = P[bv]
    d = np.linalg.norm(B[:, None] - B[None], axis=2)
    i, j = np.unravel_index(np.argmax(d), d.shape)
    pins = {int(bv[i]): (0.0, 0.0), int(bv[j]): (float(d[i, j]), 0.0)}
    free = np.array([k for k in range(n) if k not in pins])
    from scipy.sparse import bmat
    A = bmat([[Mr, -Mi], [Mi, Mr]]).tocsc()
    pin_idx = list(pins)
    pa = np.array([pins[k][0] for k in pin_idx])
    pb = np.array([pins[k][1] for k in pin_idx])
    cols_free = np.r_[free, free + n]
    cols_pin = np.r_[pin_idx, np.array(pin_idx) + n]
    rhs = -(A[:, cols_pin] @ np.r_[pa, pb])
    sol = lsqr(A[:, cols_free], rhs, atol=1e-12, btol=1e-12, iter_lim=20000)[0]
    U = np.zeros((n, 2))
    U[free, 0] = sol[:len(free)]
    U[free, 1] = sol[len(free):]
    for k in pin_idx:
        U[k] = pins[k]
    return U


def tri_stretch(P, T, U):
    e1, e2 = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    a3 = 0.5 * np.linalg.norm(np.cross(e1, e2), axis=1)
    x = e1 / np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-12)
    nn = np.cross(e1, e2); yy = np.cross(nn, x); yy /= np.maximum(np.linalg.norm(yy, axis=1, keepdims=True), 1e-12)
    P2 = np.stack([np.stack([(e1 * x).sum(1), (e1 * yy).sum(1)], 1), np.stack([(e2 * x).sum(1), (e2 * yy).sum(1)], 1)], 2)
    T2 = np.stack([U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]], 2)
    ok = a3 > 1e-12
    sv = np.linalg.svd(T2[ok] @ np.linalg.pinv(P2[ok]), compute_uv=False)
    st = sv[:, 0] / np.maximum(sv[:, 1], 1e-12)
    o = np.argsort(st); c = np.cumsum(a3[ok][o])
    return float(st[o][np.searchsorted(c, 0.9 * c[-1])])


# ---- LOD0: four charts, flattened
L0 = split_lod(0)
P0o = z['lod0_outer_positions'].astype(float)
P0i = z['lod0_inner_positions'].astype(float)
charts = []          # per chart: (P, T, original vertex ids, param of those vertices)
for c in range(4):
    if c < 2:
        P, F, par = P0o, L0['fo'][L0['co'] == c], L0['po']
    else:
        P, F, par = P0i, L0['fi'][(L0['ci'] == c) & ~L0['rim_tri']], L0['pi']
    ids = np.unique(F)
    # weld coincident positions (the apex copies)
    q = np.round(P[ids] / 1e-6).astype(np.int64)
    _, first, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    local = {int(v): int(inv[k]) for k, v in enumerate(ids)}
    T = np.vectorize(local.get)(F)
    Pw = P[ids][first]
    U = lscm(Pw, T)
    a3 = 0.5 * np.linalg.norm(np.cross(Pw[T[:, 1]] - Pw[T[:, 0]], Pw[T[:, 2]] - Pw[T[:, 0]]), axis=1).sum()
    d1, d2 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]
    a2 = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]).sum()
    U *= np.sqrt(a3 / a2) * (args.lining_k if c >= 2 else 1.0)
    print(f'chart {c}: {len(T)} triangles, {len(Pw)} vertices, LSCM stretch p90 {tri_stretch(Pw, T, U):.2f}')
    charts.append(dict(T=T, U=U, ids=ids, inv=inv, F=F, par=par[ids]))

# ---- pack with sparrow
tri_uv = np.concatenate([ch['U'][ch['T']] for ch in charts])
island = np.concatenate([np.full(len(ch['T']), c) for c, ch in enumerate(charts)])
tmp = Path(args.dst).resolve().with_suffix('.sparrow')
tmp.mkdir(exist_ok=True)
np.savez(tmp / 'in.npz', uv=tri_uv, island=island)
env = dict(os.environ, TMPDIR=str(tmp))
out = subprocess.run([str(SH / 'sparrow_venv' / 'py' / 'bin' / 'python'), '-I', str(SH / 'sparrow_pack.py'),
                      str(tmp / 'in.npz'), str(tmp / 'out.npz'), '--size', str(args.size), '--sep', str(args.sep),
                      '--seconds', str(args.seconds), '--runs', str(args.runs), '--sparrow',
                      str(SH / 'sparrow_venv' / 'bin' / 'sparrow')], capture_output=True, text=True, env=env, cwd=tmp)
print('\n'.join(l for l in out.stdout.splitlines() if l.startswith('SPARROW')))
if out.returncode:
    raise SystemExit('sparrow failed: ' + out.stderr[-1500:])
packed = np.load(tmp / 'out.npz')['uv']
o = 0
for ch in charts:
    m = len(ch['T'])
    Unew = np.zeros_like(ch['U'])
    Unew[ch['T'].reshape(-1)] = packed[o:o + m].reshape(-1, 2)
    ch['Unew'] = Unew[ch['inv']]                 # per original vertex id (ids order)
    o += m


def interp(c, par):
    """new UV at old-layout params par (k x 2) in chart c (LOD0's triangles there, nearest when outside)"""
    ch = charts[c]
    pos = {int(v): k for k, v in enumerate(ch['ids'])}
    F = np.vectorize(pos.get)(ch['F'])
    A, B, C = ch['par'][F[:, 0]], ch['par'][F[:, 1]], ch['par'][F[:, 2]]
    v0, v1 = B - A, C - A
    den = v0[:, 0] * v1[:, 1] - v0[:, 1] * v1[:, 0]
    good = np.abs(den) > 1e-14
    res = np.zeros((len(par), 2))
    for k, p in enumerate(par):
        w = p - A
        b1 = np.where(good, (w[:, 0] * v1[:, 1] - w[:, 1] * v1[:, 0]) / np.where(good, den, 1), -9)
        b2 = np.where(good, (v0[:, 0] * w[:, 1] - v0[:, 1] * w[:, 0]) / np.where(good, den, 1), -9)
        b0 = 1 - b1 - b2
        worst = np.minimum(np.minimum(b0, b1), b2)
        t = int(np.argmax(worst))
        bb = np.clip(np.array([b0[t], b1[t], b2[t]]), 0, None)
        bb /= bb.sum()
        res[k] = bb @ ch['Unew'][F[t]]
    return res


# ---- every LOD: split vertices per chart, new UVs
res = dict(z)
for li in range(nl):
    L = L0 if li == 0 else split_lod(li)
    for tag, F, C, par, nverts in (('outer', L['fo'], L['co'], L['po'], L['n']),
                                   ('inner', L['fi'], L['ci'], L['pi'], len(L['pi']))):
        pairs = np.unique(np.c_[F.reshape(-1), np.repeat(C, 3)], axis=0)
        new_index = {(int(v), int(c)): k for k, (v, c) in enumerate(pairs)}
        newF = np.array([[new_index[(int(v), int(c))] for v in tri] for tri, c in zip(F, C)], dtype=np.uint32)
        uv = np.zeros((len(pairs), 2))
        for c in range(4):
            sel = pairs[:, 1] == c
            if not sel.any():
                continue
            verts = pairs[sel, 0]
            if li == 0:
                src = c if (tag == 'outer' or c >= 2) else c
                ch = charts[src]
                pos = {int(v): k for k, v in enumerate(ch['ids'])}
                if tag == 'inner' and c < 2:         # rim vertices: their outer vertex's new UV
                    verts_o = np.where(verts >= L['n'], L['rim_src'][np.clip(verts - L['n'], 0, None)], verts)
                    uv[sel] = ch['Unew'][[pos[int(v)] for v in verts_o]]
                else:
                    uv[sel] = ch['Unew'][[pos[int(v)] for v in verts]]
            else:
                uv[sel] = interp(c, par[verts])
        for key in ('positions', 'normals', 'joints', 'weights'):
            res[f'lod{li}_{tag}_{key}'] = z[f'lod{li}_{tag}_{key}'][pairs[:, 0]]
        res[f'lod{li}_{tag}_uv'] = uv.astype(np.float32)
        res[f'lod{li}_{tag}_triangles'] = newF.reshape(z[f'lod{li}_{tag}_triangles'].shape[:1] + (-1,)).reshape(
            z[f'lod{li}_{tag}_triangles'].shape) if z[f'lod{li}_{tag}_triangles'].ndim == 2 else newF.reshape(-1)
        print(f'LOD{li} {tag}: vertices {nverts} -> {len(pairs)}, triangles {len(F)}')
np.savez(args.dst, **res)
print('WROTE', args.dst)
