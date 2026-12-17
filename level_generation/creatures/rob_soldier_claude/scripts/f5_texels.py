"""Texel helpers for the audit F5 paint pass (2026-12-12): per-texel bind-pose position and per-texel bone weights on
the body layout work/uv_rob1.npz (raster work/raster<S>.npz), and the shader's ramp mix baked in UV space from a GLB
material's openyamm_region_ramps (to see what the game draws on a texel).

  texel_fields(S) -> dict(cov, tri, pos (S,S,3), w (S,S,J) joint weights, names)
  group(fields, *substrings) -> (S,S) summed weight of the joints whose name contains any substring
  bake(basecolor srgb float (S,S,3) 0..1, mask float (S,S,4) 0..1, ramps list) -> srgb float"""
import json
import struct
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]


def texel_fields(S=2048):
    r = np.load(HERE / 'work' / f'raster{S}.npz')
    tri_id, bary = r['tri_id'], r['bary']
    cov = tri_id >= 0
    d0 = np.load(HERE / 'work' / 'lod0_before.npz')
    names = [str(x) for x in d0['joint_names']]
    nv = len(d0['pos'])
    vw = np.zeros((nv, len(names)), np.float32)
    for k in range(4):
        np.add.at(vw, (np.arange(nv), d0['joints'][:, k]), d0['weights'][:, k])
    t = tri_id[cov]
    b = bary[cov]
    vt = d0['tri'][t]
    pos = np.zeros((S, S, 3), np.float32)
    pos[cov] = (d0['pos'][vt] * b[:, :, None]).sum(1)
    w = np.zeros((S, S, len(names)), np.float32)
    w[cov] = (vw[vt] * b[:, :, None]).sum(1)
    return dict(cov=cov, tri=tri_id, pos=pos, w=w, names=names, bary=bary)


def group(f, *subs):
    idx = [i for i, n in enumerate(f['names']) if any(s in n for s in subs)]
    return f['w'][..., idx].sum(-1)


def glb_ramps(glb, material):
    raw = Path(glb).read_bytes()
    jl = struct.unpack_from('<I', raw, 12)[0]
    doc = json.loads(raw[20:20 + jl])
    for m in doc['materials']:
        if m['name'] == material:
            return m['extras']['openyamm_region_ramps']
    raise KeyError(material)


def srgb_to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def lum_lin(lin):
    return lin @ np.array([0.2126, 0.7152, 0.0722])


def ramp_color(ramp, lum):
    lo, hi = ramp['range']
    t = np.clip((lum - lo) / max(hi - lo, 1e-6), 0, 1)
    stops = np.asarray(ramp['colors'])
    x = t * (len(stops) - 1)
    i0 = np.clip(np.floor(x).astype(int), 0, len(stops) - 2)
    f = (x - i0)[..., None]
    return stops[i0] * (1 - f) + stops[i0 + 1] * f


def bake(col, mask, ramps):
    lin = srgb_to_lin(col)
    lum = lum_lin(lin)
    out = lin.copy()
    for c, ramp in enumerate(ramps):
        w = mask[..., c:c + 1]
        out = out * (1 - w) + ramp_color(ramp, lum) * w
    return lin_to_srgb(out)


# ---- mesh parts and wrist / torso frames (F5 paint pass)

def _dump():
    return np.load(HERE / 'work' / 'lod0_before.npz')


def _vertex_weights(d0):
    names = [str(x) for x in d0['joint_names']]
    nv = len(d0['pos'])
    vw = np.zeros((nv, len(names)), np.float32)
    for k in range(4):
        np.add.at(vw, (np.arange(nv), d0['joints'][:, k]), d0['weights'][:, k])
    return names, vw


def _welded(d0):
    _, wid = np.unique(np.round(d0['pos'], 5), axis=0, return_inverse=True)
    return wid.ravel()


def components():
    """Per-triangle connected component (welded by position) and the ids of the named parts: torso (most Spine2
    triangles), hand_L/R (dominant joint L/R Hand), sleeve_L/R (dominant L/R Forearm, not the hand)."""
    from collections import Counter
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    d0 = _dump()
    wid = _welded(d0)
    T = wid[d0['tri']]
    n = int(wid.max()) + 1
    rows = np.concatenate([T[:, 0], T[:, 1], T[:, 2]])
    cols = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
    _, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
    tl = lab[T[:, 0]]
    names, vw = _vertex_weights(d0)
    dom_v = np.array([names[j] for j in vw.argmax(1)])
    info = {}
    common = {}
    for c in np.unique(tl):
        common[int(c)] = Counter(dom_v[np.unique(d0['tri'][tl == c])]).most_common(1)[0][0]
    info['torso'] = max(common, key=lambda c: int(((tl == c) & True).sum()) if common[c] in
                        ('Bip01 Spine2', 'Bip01 Spine', 'Bip01 Spine1') else -1)
    for s in 'LR':
        info[f'hand_{s}'] = next(c for c, j in common.items() if j == f'Bip01 {s} Hand')
        info[f'sleeve_{s}'] = next(c for c, j in common.items() if j == f'Bip01 {s} Forearm')
    return tl, info


def forearm_axis(side):
    """(centre, unit direction towards the hand, wrist offset): PCA of the forearm-weighted vertices; t = 0 where the
    hand weight crosses 0.5. Returns a dict with c, a, e1, e2, tw."""
    d0 = _dump()
    names, vw = _vertex_weights(d0)
    pos = d0['pos']

    def g(*subs):
        idx = [i for i, n in enumerate(names) if any(s in n for s in subs)]
        return vw[:, idx].sum(1)
    fw = g(f'{side} Forearm')
    hw = g(f'{side} Hand', f'{side} Finger', f'{side} Index', f'{side} Middle', f'{side} Ring', f'{side} Pinky',
           f'{side} Thumb')
    sel = fw > 0.5
    c = pos[sel].mean(0)
    a = np.linalg.svd(pos[sel] - c)[2][0]
    if (pos[hw > 0.9].mean(0) - c) @ a < 0:
        a = -a
    t = (pos - c) @ a
    tw = float(np.median(t[(hw > 0.3) & (hw < 0.7)]))
    e1 = np.cross(a, [0.0, 1.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1)
    return dict(c=c, a=a, e1=e1, e2=e2, tw=tw)


def axial(points, ax):
    """t along the forearm (0 at the wrist, + towards the hand) and the angle round the axis in degrees 0..360."""
    rel = points - ax['c']
    t = rel @ ax['a'] - ax['tw']
    phi = np.degrees(np.arctan2(rel @ ax['e2'], rel @ ax['e1'])) % 360
    return t, phi


def lift(points, ax, axial_scale=0.3):
    """Coordinates for nearest-neighbour searches on a sleeve: the radial offset, axial distance down-weighted (the
    nearest texel then lies round the same angle, further along the arm if need be)."""
    rel = points - ax['c']
    t = rel @ ax['a']
    return np.concatenate([rel - t[:, None] * ax['a'], axial_scale * t[:, None]], 1)


def rim(side, sleeve_comp, ax):
    """The sleeve's open end at the wrist: (angle, t) of the vertices on the sleeve component's open boundary edges
    within 6 cm of the wrist."""
    from collections import Counter
    d0 = _dump()
    wid = _welded(d0)
    tl, _ = components()
    T = wid[d0['tri'][tl == sleeve_comp]]
    edges = Counter()
    for a, b, c in T:
        for u, v in ((a, b), (b, c), (c, a)):
            edges[(min(u, v), max(u, v))] += 1
    rep = {}
    for i, w in enumerate(wid):
        rep.setdefault(int(w), i)
    vs = sorted({rep[int(u)] for (u, v), n in edges.items() if n == 1} | {rep[int(v)] for (u, v), n in edges.items()
                                                                          if n == 1})
    p = d0['pos'][vs]
    t, phi = axial(p, ax)
    keep = (t > -0.06) & (t < 0.03)
    return phi[keep], t[keep]


def torso_theta(pos, torso):
    """Angle round the body's vertical axis (0 = front +z, +90 = the figure's left, +x) and height, per texel; the
    axis centre per 1 cm of height from the torso texels."""
    ys = np.arange(0.9, 1.41, 0.01)
    py = pos[..., 1][torso]
    px, pz = pos[..., 0][torso], pos[..., 2][torso]
    cx = np.array([px[np.abs(py - y) < 0.01].mean() if (np.abs(py - y) < 0.01).sum() > 20 else np.nan for y in ys])
    cz = np.array([pz[np.abs(py - y) < 0.01].mean() if (np.abs(py - y) < 0.01).sum() > 20 else np.nan for y in ys])
    ok = ~np.isnan(cx)
    CX = np.interp(pos[..., 1], ys[ok], cx[ok])
    CZ = np.interp(pos[..., 1], ys[ok], cz[ok])
    th = np.degrees(np.arctan2(pos[..., 0] - CX, pos[..., 2] - CZ))
    return th.astype(np.float32), pos[..., 1]
