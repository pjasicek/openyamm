#!/usr/bin/env python3
"""Shared helpers for the cloth-cape reduction (xeen_dwa1_reduce_claude, xeen_ske_reduce_claude; 2026-12-01).

The cape of `xeen_dwa1_cloaked` and `xeen_ske_a` is the last primitive of the body's LOD0 mesh, written by
remake_c's cloth_cape.py from make_cape.grid_mesh(cape, 41, 34): a closed 6 mm shell made of
  outer sheet  41 x 34 grid vertices            (index 0 .. 1393),   40 x 33 x 2 triangles,
  inner sheet  the same grid 6 mm inside         (1394 .. 2787),      the same triangles reversed,
  four edge strips (u = -1, u = 1, v = 1, v = 0) joining the outer and inner boundary, 2 vertices per boundary point.
Every vertex is skinned by its (u, v) only (two cloth columns of its row segment), so an inner vertex and the strip
vertices of a boundary point carry exactly the weights of their outer twin. `structure()` checks all of this on the
GLB's own arrays before anything is cut.

remake_c's scene_lib (GLB reading, node worlds at clip times) is imported read-only from that project."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
REMAKE_C = REPO / 'level_generation/creatures/xeen_tiers_claude/remake_c'
sys.path.insert(0, str(REMAKE_C))
import scene_lib as sl  # noqa: E402

NU, NV = 41, 34


def load(path):
    return sl.Model(path)


def body_mesh(model):
    bi = model.body_node()
    return bi, model.nodes[bi]['mesh']


def cape_index(model, mesh_index):
    prims = model.doc['meshes'][mesh_index]['primitives']
    names = [model.doc['materials'][p['material']]['name'] for p in prims]
    idx = [i for i, n in enumerate(names) if n.startswith('Cape_')]
    assert len(idx) == 1, names
    return idx[0]


def prim_arrays(model, prim):
    a = prim['attributes']
    P = model.acc(a['POSITION']).astype(np.float64)
    N = model.acc(a['NORMAL']).astype(np.float64)
    UV = model.acc(a['TEXCOORD_0']).astype(np.float64)
    J, W = model.influences(a)
    I = model.acc(prim['indices']).reshape(-1, 3).astype(np.int64)
    return P, N, UV, J, W, I


def structure(P, UV, J, W, I, nu=NU, nv=NV):
    """Index layout of the cape shell; asserts every assumption the reduction relies on."""
    ng = nu * nv
    nf = (nu - 1) * (nv - 1) * 2
    strips = []
    base = 2 * ng
    fbase = 2 * nf
    for k in (nv, nv, nu, nu):                       # left, right, bottom, top
        strips.append({'vbase': base, 'n': k, 'fbase': fbase, 'nf': (k - 1) * 2})
        base += 2 * k
        fbase += (k - 1) * 2
    assert len(P) == base, (len(P), base)
    assert len(I) == fbase, (len(I), fbase)
    r, c = np.divmod(np.arange(ng), nu)
    # outer and inner grids: UV = ((u + 1) / 2, v) on the grid
    assert np.allclose(UV[:ng, 0], c / (nu - 1), atol=1e-6) and np.allclose(UV[:ng, 1], r / (nv - 1), atol=1e-6)
    assert np.allclose(UV[ng:2 * ng], UV[:ng], atol=1e-7)
    # inner twin: same weights, 6 mm inside
    assert (J[ng:2 * ng] == J[:ng]).all() and np.allclose(W[ng:2 * ng], W[:ng])
    d = np.linalg.norm(P[ng:2 * ng] - P[:ng], axis=1)
    assert np.allclose(d, 0.006, atol=2e-4), (d.min(), d.max())
    # inner faces: the outer faces + ng with reversed winding
    outer, inner = I[:nf], I[nf:2 * nf]
    assert (outer < ng).all() and ((inner >= ng) & (inner < 2 * ng)).all()
    so = {tuple(np.roll(t, -int(np.argmin(t)))) for t in outer[:, ::-1] + ng}
    si = {tuple(np.roll(t, -int(np.argmin(t)))) for t in inner}
    assert so == si, len(so ^ si)
    # strips: vertex 2k = outer boundary point k, 2k + 1 = its inner twin
    bnd = [c[:ng] == 0, c[:ng] == nu - 1, r[:ng] == nv - 1, r[:ng] == 0]
    for s, sel in zip(strips, bnd):
        ov = np.flatnonzero(sel)                     # in grid order along the strip
        assert len(ov) == s['n']
        sv = s['vbase'] + 2 * np.arange(s['n'])
        assert np.allclose(P[sv], P[ov], atol=1e-7) and np.allclose(P[sv + 1], P[ov + ng], atol=1e-7)
        assert (J[sv] == J[ov]).all() and (J[sv + 1] == J[ov]).all()
        s['outer'] = ov
    return {'ng': ng, 'nf': nf, 'strips': strips, 'nu': nu, 'nv': nv}


def strip_faces(I, st, kept_outer):
    """Rebuild one edge strip between consecutive kept boundary points (the source's own two triangles of the first
    segment, with the far end moved to the next kept point)."""
    s = st
    pos = {int(v): k for k, v in enumerate(s['outer'])}
    ks = sorted(pos[v] for v in kept_outer if v in pos)
    out = []
    for k0, k1 in zip(ks[:-1], ks[1:]):
        f = I[s['fbase'] + 2 * k0: s['fbase'] + 2 * k0 + 2].copy()
        lo = s['vbase'] + 2 * k0
        hi = s['vbase'] + 2 * k1
        f = np.where(f >= lo + 2, f - (lo + 2) + hi, f)
        out.append(f)
    return np.concatenate(out) if out else np.zeros((0, 3), np.int64)


def assemble(I, st, outer_faces):
    """Full cape index list from a reduced outer sheet: outer faces, their reversed inner twins, rebuilt strips."""
    ng = st['ng']
    inner = outer_faces[:, ::-1] + ng
    kept = set(np.unique(outer_faces).tolist())
    strips = [strip_faces(I, s, kept) for s in st['strips']]
    return np.concatenate([outer_faces, inner] + strips)


def joint_mats(model, clip, t):
    bi = model.body_node()
    skin = model.doc['skins'][model.nodes[bi]['skin']]
    if not hasattr(model, '_ibm'):
        model._ibm = model.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    worlds = model.worlds(clip, t)
    return np.stack([worlds[j] @ model._ibm[k] for k, j in enumerate(skin['joints'])]), worlds


def skin(P, J, W, mats):
    m = np.einsum('vk,vkij->vij', W, mats[J])
    return np.einsum('vij,vj->vi', m[:, :3, :3], P) + m[:, :3, 3]


def pose_times(model, hz, death_hz=None):
    out = []
    for clip in model.clip_names():
        L = model.clip_length(clip)
        h = death_hz if (death_hz and clip == 'Death') else hz
        ts = np.append(np.arange(0, L, 1 / h), L)
        out += [(clip, float(t)) for t in ts]
    return out
