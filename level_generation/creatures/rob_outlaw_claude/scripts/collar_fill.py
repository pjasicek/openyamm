#!/usr/bin/env python3
"""Collar fill on tiers A and B (coordinator 2026-12-11, after "install rob_outlaw": "a small closed band on the vest's
collar under the mantle hem, skinned to the neck/spine like the collar, painted as the vest"). With the cape hidden on
A and B, side and back close-ups see the background between the mantle's jagged hem and the vest's top: the neck skin
of the head set stops above it at the back, and the cape used to cover it.

The band is a closed shell round the back half of the neck (from --from to --to degrees about the neck's vertical axis
through the back; 0 = the face's side), between --low and --high metres about the Bip01 Neck joint in the Standing
pose. Its outer surface follows, per angle and height, just inside the nearest outer surface (the vest below, the
mantle above: the first hit of a ray out from the axis on the body primitive or on the head set past the neck skin,
minus --inset), never closer to the axis than the neck skin (a first head-set hit within --neck-r) plus --clear;
heights where a ray meets neither (the gap itself) take the nearest height's radius in that column; then a running
minimum over neighbouring cells keeps it inside (--slope: optional smoothing). The inner surface is the outer one moved
--thick inward along the outer surface's vertex normals; caps close the top, the bottom and both ends, each part with
its own vertices; outward winding by the volume sign. Shading normals: the outer surface's and the caps' point outward
turned --tilt degrees down (it sits in the mantle hem's shade; the top light otherwise picks it out through the hem's
teeth), the inner surface's toward the neck.

Skin: per grid point (shared by its outer, inner and cap vertices, so the shell keeps its thickness in motion) the
inverse-distance blend of the --k nearest LOD0 body and head-set vertices (the cape excluded), head+neck lifted to at
least --neck-min (the deficit to the neck: the band then belongs with the neck and the hem, and no part of it is a head
obstacle for the shared gate, which would take a thin shell cut at its 0.2 mask as an open surface), top four joints;
positions go into the bind pose through each vertex's own blended matrix. Paint: one interior UV point of the vest on
each LOD's own body layout (the ray hit straight behind the neck, --uv-drop below the band), so the band takes the
vest's colour and region ramp per tier. Material: the body primitive's, with its tier mappings, except tier C (which
keeps its cloak) maps to the LOD's hidden material (hide_cape_ab.py's *_Hidden). Every LOD and shadow mesh gets one band
primitive at its own resolution (--cols / --rows per LOD).

Usage: collar_fill.py <in glb> <out glb>"""
import argparse
import copy
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb import Glb  # noqa: E402
import glb_pose  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--from', dest='a0', type=float, default=60.0)
ap.add_argument('--to', dest='a1', type=float, default=300.0)
ap.add_argument('--low', type=float, default=-0.075)
ap.add_argument('--high', type=float, default=0.028)
ap.add_argument('--inset', type=float, default=0.008)
ap.add_argument('--clear', type=float, default=0.005)
ap.add_argument('--neck-r', type=float, default=0.06, help='a first head-set hit nearer than this is the neck skin')
ap.add_argument('--thick', type=float, default=0.004)
ap.add_argument('--k', type=int, default=6)
ap.add_argument('--uv-drop', type=float, default=0.03)
ap.add_argument('--tilt', type=float, default=10.0, help='outer shading normals turned down (degrees)')
ap.add_argument('--neck-min', type=float, default=0.25,
                help='least head+neck weight per band vertex (the shared gate takes parts under 0.2 as head obstacles)')
ap.add_argument('--slope', type=float, default=0.0, help='steepest radius change along the band surface (0: off)')
ap.add_argument('--cols', default='25,13,7,5')
ap.add_argument('--rows', default='5,3,2,2')
o = ap.parse_args()

g = Glb(o.src)
doc = g.doc
pm = glb_pose.Model(glb_pose.Glb(Path(o.src)))
names = [n.get('name') for n in doc['nodes']]
mats = doc['materials']
mname = [m['name'] for m in mats]
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
VC = variants.index('rob_outlaw_c')
assert not any(p.get('extras', {}).get('name') == 'Collar_Fill' for m in doc['meshes'] for p in m['primitives']), \
    'already filled'
body_node = next(i for i, n in enumerate(doc['nodes']) if 'mesh' in n and 'skin' in n)
bm = doc['nodes'][body_node]['mesh']
lods = [bm] + doc['meshes'][bm]['extras']['openyamm_lods']
shadows = doc['meshes'][bm]['extras']['openyamm_shadow_lods']
world = pm.world(pm.sample('Standing', 0.0))
palette = world[pm.joints] @ pm.inverse_binds
neck = world[names.index('Bip01 Neck')][:3, 3]
AXIS = np.array([neck[0], 0.0, neck[2]])
Y0, Y1 = neck[1] + o.low, neck[1] + o.high


def load(pr, idx=True):
    at = pr['attributes']
    P = g.accessor(at['POSITION']).astype(np.float64)
    J = g.accessor(at['JOINTS_0']).astype(np.int64)
    W = g.accessor(at['WEIGHTS_0']).astype(np.float64)
    W /= W.sum(1, keepdims=True)
    UV = g.accessor(at['TEXCOORD_0']).astype(np.float64)
    T = g.accessor(pr['indices']).astype(np.int64).reshape(-1, 3)
    X = np.einsum('vk,vkij->vij', W, palette[J])
    X = np.einsum('vij,vj->vi', X, np.c_[P, np.ones(len(P))])[:, :3]
    return X, T, J, W, UV


def is_hidden(pr):
    return mname[pr['material']].endswith('_Hidden')


def first_hit(o_, d, X, T):
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    e1, e2 = b - a, c - a
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > 1e-12
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s = o_ - a
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < 0.3)
    if not hit.any():
        return None
    k = np.flatnonzero(hit)[np.argmin(t[hit])]
    return float(t[k]), int(k), float(u[k]), float(v[k])


def all_hits(o_, d, X, T):
    """every crossing of the ray (distances, sorted)"""
    a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
    e1, e2 = b - a, c - a
    h = np.cross(d, e2)
    det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > 1e-12
    f = np.where(ok, 1 / np.where(ok, det, 1), 0)
    s_ = o_ - a
    u = f * np.einsum('ij,ij->i', s_, h)
    q = np.cross(s_, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    return np.sort(t[ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < 0.3)])


def direction(deg):
    r = np.radians(deg)
    return np.array([np.sin(r), 0.0, np.cos(r)])


# --- the LOD0 radius field ------------------------------------------------------------------------------------
lod0 = doc['meshes'][bm]['primitives']
body0 = [p for p in lod0 if not is_hidden(p) and 'Head' not in mname[p['material']]][0]
head0 = [p for p in lod0 if 'Head' in mname[p['material']]][0]
BX, BT, BJ, BW, _ = load(body0)
HX, HT, HJ, HW, _ = load(head0)
FA = np.arange(o.a0, o.a1 + 1e-9, 2.5)
FY = np.arange(Y0, Y1 + 1e-9, 0.005)
S = np.full((len(FA), len(FY)), np.nan)
N = np.zeros((len(FA), len(FY)))
for i, deg in enumerate(FA):
    d = direction(deg)
    for j, y in enumerate(FY):
        org = np.array([AXIS[0], y, AXIS[2]])
        tb = all_hits(org, d, BX, BT)
        th = all_hits(org, d, HX, HT)
        if len(th) and th[0] < o.neck_r:              # the neck skin; head-set hits past it are the mantle
            N[i, j] = th[0]
            th = th[1:]
        outer = [t[0] for t in (tb, th) if len(t)]
        if outer:
            S[i, j] = min(outer)
gap = np.isnan(S)
R = S - o.inset
for i in range(len(FA)):                          # the gap cells take the nearest height's radius in their column
    ok = np.flatnonzero(~gap[i])
    if not len(ok):
        raise SystemExit(f'no outer surface at {FA[i]} degrees')
    for j in np.flatnonzero(gap[i]):
        R[i, j] = R[i, ok[np.argmin(np.abs(ok - j))]]
# keep inside: a running minimum over neighbouring cells (2 angle steps, 2 height steps)
Rm = R.copy()
for i in range(len(FA)):
    for j in range(len(FY)):
        Rm[i, j] = R[max(0, i - 2):i + 3, max(0, j - 2):j + 3].min()
# optional smoothing (--slope): the lower envelope with that slope (radius change per metre along the surface, the
# angle taken as arc length at 8 cm); off by default (it pulled the band away from the hem's edge)
ARC = np.radians(FA) * 0.08
dd = np.hypot(ARC[:, None, None, None] - ARC[None, None, :, None], FY[None, :, None, None] - FY[None, None, None, :])
floor_ = np.where(N > 0, N + o.clear, 0.0)
if o.slope:
    Rm = (Rm[None, None] + o.slope * dd).min(axis=(2, 3))
    floor_ = (floor_[None, None] - o.slope * dd).max(axis=(2, 3))  # the neck clearance, an upper envelope alike
low_clear = Rm < floor_
Rm = np.maximum(Rm, floor_)
excess = np.where(gap, 0.0, Rm - S)
outside = int(np.sum(excess > 0))
print(f'band {o.a0:.0f}-{o.a1:.0f} deg, y {Y0:.3f}-{Y1:.3f} (neck {neck[1]:.3f}); '
      f'gap cells {int(gap.sum())} of {gap.size}; '
      f'radius {100 * Rm.min():.1f}-{100 * Rm.max():.1f} cm; cells held at the neck clearance {int(low_clear.sum())}, '
      f'outside the outer surface {outside} (worst {1000 * excess.max():.1f} mm)')

# weights: nearest LOD0 body and head-set vertices (no cape)
KX = np.concatenate([BX, HX])
KJ = np.concatenate([BJ, HJ])
KW = np.concatenate([BW, HW])
tree = cKDTree(KX)
JN = [names[j] for j in pm.joints]
NECK = JN.index('Bip01 Neck')
HEADNECK = [NECK, JN.index('Bip01 Head')]


def blend_weights(Q):
    d, nn = tree.query(Q, k=o.k)
    w = 1.0 / np.maximum(d, 1e-4)
    w /= w.sum(1, keepdims=True)
    J = np.zeros((len(Q), 4), np.int64)
    Wt = np.zeros((len(Q), 4))
    njoints = len(pm.joints)
    for q in range(len(Q)):
        acc = np.zeros(njoints)
        for kk in range(o.k):
            np.add.at(acc, KJ[nn[q, kk]], w[q, kk] * KW[nn[q, kk]])
        acc /= acc.sum()
        hn = acc[HEADNECK].sum()
        if hn < o.neck_min:                        # lift to the floor: scale the rest down, the deficit to the neck
            acc[[j for j in range(njoints) if j not in HEADNECK]] *= (1 - o.neck_min) / (1 - hn)
            acc[NECK] += o.neck_min - hn
        top = np.argsort(-acc)[:4]
        if NECK not in top and acc[NECK] > 0:
            top[3] = NECK
        J[q] = top
        Wt[q] = acc[top] / acc[top].sum()
    return J, Wt


def field(deg, y):
    i = np.interp(deg, FA, np.arange(len(FA)))
    j = np.interp(y, FY, np.arange(len(FY)))
    i0, j0 = int(np.floor(i)), int(np.floor(j))
    i1, j1 = min(i0 + 1, len(FA) - 1), min(j0 + 1, len(FY) - 1)
    fi, fj = i - i0, j - j0
    return ((1 - fi) * (1 - fj) * Rm[i0, j0] + fi * (1 - fj) * Rm[i1, j0] + (1 - fi) * fj * Rm[i0, j1]
            + fi * fj * Rm[i1, j1])


def band(ncols, nrows):
    """closed shell: outer surface, inner surface, top, bottom and end caps, each with its own vertices (so the
    outer surface's shading does not bend round the caps); returns posed positions, normals, triangles"""
    A = np.linspace(o.a0, o.a1, ncols)
    Y = np.linspace(Y0, Y1, nrows)
    D = np.array([direction(a) for a in A])
    R = np.array([[field(a, y) for y in Y] for a in A])
    C = np.array([[AXIS[0], y, AXIS[2]] for y in Y])
    OUT = C[None] + D[:, None] * R[..., None]                   # (ncols, nrows, 3)
    # the inner surface: the outer one moved --thick along its own (geometric) vertex normals, so on a steep step the
    # two stay parallel; moved radially they slid along each other there, and from the side the step's outer face was
    # culled with no inner face behind it (thin background wedges on the band)
    tA = np.gradient(OUT, axis=0)
    tY = np.gradient(OUT, axis=1)
    VN = np.cross(tA, tY)
    VN *= np.sign(np.einsum('cri,ci->cr', VN, D))[..., None]   # outward: a positive radial component
    VN /= np.linalg.norm(VN, axis=2, keepdims=True)
    INN = OUT - o.thick * VN
    MID = OUT - o.thick / 2 * VN                                # the skin's sample point of each grid point
    KEY = np.arange(ncols * nrows).reshape(ncols, nrows)
    P, Nn, SH, T, K, parts = [], [], [], [], [], []
    down = np.radians(o.tilt)

    def quad_grid(G0, G1, nrm, K0, K1, shade=None):
        """a strip of quads between point rows G0[i] and G1[i] (i along the strip); K0, K1 their grid points; nrm
        the faces' outward side, shade the shading normals (nrm when not given)"""
        base = len(P)
        parts.append((len(T), len(T) + 2 * (len(G0) - 1)))
        shade = nrm if shade is None else shade
        for i in range(len(G0)):
            P.extend([G0[i], G1[i]])
            Nn.extend([nrm[i], nrm[i]])
            SH.extend([shade[i], shade[i]])
            K.extend([K0[i], K1[i]])
        for i in range(len(G0) - 1):
            a, b, c, d = base + 2 * i, base + 2 * i + 2, base + 2 * i + 3, base + 2 * i + 1
            T.extend([(a, b, c), (a, c, d)])

    out_n = np.cos(down) * D + np.sin(down) * np.array([0.0, -1.0, 0.0])   # outward, turned down: the hem's shade
    for r in range(nrows - 1):
        quad_grid(OUT[:, r], OUT[:, r + 1], out_n, KEY[:, r], KEY[:, r + 1])
        quad_grid(INN[:, r + 1], INN[:, r], -D, KEY[:, r + 1], KEY[:, r])
    # the caps shade as the outer surface: seen edge-on through the hem's teeth, an upward top cap lit by the key
    # light showed as a thin light line on the band
    quad_grid(OUT[:, -1], INN[:, -1], np.repeat([[0.0, 1.0, 0.0]], ncols, 0), KEY[:, -1], KEY[:, -1], out_n)
    quad_grid(INN[:, 0], OUT[:, 0], np.repeat([[0.0, -1.0, 0.0]], ncols, 0), KEY[:, 0], KEY[:, 0], out_n)
    tan0 = np.cross(D[0], [0.0, 1.0, 0.0])
    quad_grid(INN[0], OUT[0], np.repeat([tan0], nrows, 0), KEY[0], KEY[0], np.repeat([out_n[0]], nrows, 0))
    tan1 = np.cross(D[-1], [0.0, 1.0, 0.0])
    quad_grid(OUT[-1], INN[-1], np.repeat([-tan1], nrows, 0), KEY[-1], KEY[-1], np.repeat([out_n[-1]], nrows, 0))
    P = np.array(P)
    Nn = np.array(Nn)
    T = np.array(T, np.int64)
    # orient each part (outer row strips, inner, caps) by its shading normals' majority, then the closed shell's
    # volume must come out positive (outward winding)
    for a0, a1 in parts:
        fn = np.cross(P[T[a0:a1, 1]] - P[T[a0:a1, 0]], P[T[a0:a1, 2]] - P[T[a0:a1, 0]])
        if np.einsum('ij,ij->i', fn, Nn[T[a0:a1, 0]]).sum() < 0:
            T[a0:a1] = T[a0:a1][:, [0, 2, 1]]
    a, b, cc = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    vol = np.einsum('ij,ij->i', a - AXIS, np.cross(b - AXIS, cc - AXIS)).sum() / 6
    assert vol > 0, f'inward shell, volume {vol}'
    return P, np.array(SH), T, vol, MID.reshape(-1, 3), np.array(K)


def vertex_normals(P, T):
    n = np.zeros_like(P)
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    for k in range(3):
        np.add.at(n, T[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def new_view(data, target=None):
    view = {'buffer': 0, 'byteLength': len(data)}
    if target:
        view['target'] = target
    doc['bufferViews'].append(view)
    vi_ = len(doc['bufferViews']) - 1
    g.views[vi_] = data
    return vi_


def new_accessor(arr, ctype, kind, target=34962, minmax=False):
    arr = np.ascontiguousarray(arr.astype({5126: np.float32, 5125: np.uint32, 5123: np.uint16}[ctype]))
    acc = {'bufferView': new_view(arr.tobytes(), target), 'componentType': ctype, 'count': int(len(arr)),
           'type': kind}
    if minmax:
        flat = arr.reshape(len(arr), -1)
        acc['min'] = flat.min(0).tolist()
        acc['max'] = flat.max(0).tolist()
    doc['accessors'].append(acc)
    return len(doc['accessors']) - 1


cols = [int(c) for c in o.cols.split(',')]
rows = [int(r) for r in o.rows.split(',')]
report = []
for li, mi in enumerate(lods + shadows):
    lod = li if li < len(lods) else li - len(lods)
    mesh = doc['meshes'][mi]
    body = [p for p in mesh['primitives'] if not is_hidden(p) and 'Head' not in mname[p['material']]][0]
    hidden = [p for p in mesh['primitives'] if is_hidden(p)][0]
    X, T, _, _, UVs = load(body)
    # the vest's colour: the ray hit straight behind the neck, --uv-drop below the band, on this LOD's own layout
    hit = first_hit(np.array([AXIS[0], Y0 - o.uv_drop, AXIS[2]]), direction(180.0), X, T)
    assert hit, f'{mesh["name"]}: no vest behind the neck'
    _, k, u, v = hit
    uv = (1 - u - v) * UVs[T[k, 0]] + u * UVs[T[k, 1]] + v * UVs[T[k, 2]]
    Pw, Nw, TR, vol, MID, KEY = band(cols[lod], rows[lod])
    J, Wt = blend_weights(MID)
    J, Wt = J[KEY], Wt[KEY]
    M = np.einsum('vk,vkij->vij', Wt, palette[J])
    Pb = np.einsum('vij,vj->vi', np.linalg.inv(M), np.c_[Pw, np.ones(len(Pw))])[:, :3]
    Nb = np.einsum('vij,vj->vi', np.transpose(M[:, :3, :3], (0, 2, 1)), Nw)  # inverse-transpose of M^-1 = M^T
    Nb /= np.linalg.norm(Nb, axis=1, keepdims=True)
    idx_type = doc['accessors'][body['indices']]['componentType']
    attrs = {'POSITION': new_accessor(Pb, 5126, 'VEC3', minmax=True),
             'NORMAL': new_accessor(Nb, 5126, 'VEC3'),
             'TEXCOORD_0': new_accessor(np.repeat(uv[None], len(Pb), 0), 5126, 'VEC2'),
             'JOINTS_0': new_accessor(J, 5123, 'VEC4'),
             'WEIGHTS_0': new_accessor(Wt, 5126, 'VEC4')}
    assert set(attrs) == set(body['attributes']), sorted(body['attributes'])
    maps = copy.deepcopy(body['extensions']['KHR_materials_variants']['mappings'])
    for mp in maps:
        mp['variants'] = [x for x in mp['variants'] if x != VC]
    maps = [mp for mp in maps if mp['variants']]
    maps.append({'material': hidden['material'], 'variants': [VC]})
    prim = {'attributes': attrs, 'indices': new_accessor(TR.reshape(-1), idx_type, 'SCALAR', target=34963),
            'material': body['material'], 'mode': 4, 'extras': {'name': 'Collar_Fill'},
            'extensions': {'KHR_materials_variants': {'mappings': maps}}}
    mesh['primitives'].append(prim)
    report.append(f"{mesh['name']:20s} band {cols[lod]}x{rows[lod]}: {len(TR)} triangles, volume {1e6 * vol:.0f} cm3, "
                  f"uv {uv.round(4).tolist()} ({mname[body['material']]}; C -> {mname[hidden['material']]})")
g.save(o.out)
print('\n'.join(report))
print('COLLAR fill ->', o.out)
