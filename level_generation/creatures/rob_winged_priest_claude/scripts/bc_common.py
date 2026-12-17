"""Shared geometry of the tiers B and C back part (Harbinger, Ritualist): the layout in Blender axes (x = the priest's
left, y = back, z = up, metres, feet at z 0) from the prop masters' measurements (bc_prop_analyse.py, prop.json) and
the body, the meshes (crescent plate with chamfers, mounting block, rods with collars and rings, banners at any
resolution with their chain weights) and small GLB writing helpers on scripts/glb.py.

Sizes (coordinator, review round 3; Maestro xm1017 standing frames, H = 296 px from hair top to sole):
- rod tips at x = +-0.4435 m, z = 1.95 m (frame row 2); the rods meet at the mounting block on the crescent's plain
  (back) face, leaning back ROD_LEAN m at the tips;
- the crescent 0.75 of the rod-tip span wide, its horn tips 0.155 m above the hair (frame row 43), its front face
  GAP behind the body's back over its height;
- banners hang from the rods (top edge from rod station S_IN to S_OUT), splay out to INNER_HEM / OUTER_HEM at the hem,
  hem at knee height (HEM_Z, frame row 272), tier C's scalloped hem profile for both tiers (shared mesh)."""
import json, io, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import Glb, png, TYPES

ROD_TIP_X, ROD_TIP_Z, ROD_LEAN = 0.4435, 1.95, 0.06
CRESCENT_RATIO, HORN_ABOVE_HEAD, GAP = 0.75, 0.155, 0.02
PLATE, BEVEL = 0.028, 0.004
BLOCK = (0.07, 0.03, 0.07)              # x, y (depth), z
ROD_R, RING_R, RING_r, COLLAR_R = 0.011, 0.026, 0.0075, 0.016
S_IN, S_OUT = 0.33, 0.97
INNER_HEM, OUTER_HEM, HEM_Z = 0.17, 0.54, 0.52
BANNER_BACK = 0.025                     # banner top behind the rod axis
PLEAT_AMP, PLEATS, SHEET = 0.006, 4, 0.002
CHAIN_A = (0.0, 0.5, 1.0)               # chain columns across each banner (inner, middle, outer)
CHAIN_B = tuple(np.linspace(0.0, 1.0, 7))  # chain points down each column (6 bones)


def b2g(p):
    p = np.asarray(p, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


def layout(prop, body_positions_gltf):
    """prop: prop.json dict; body positions (glTF, rest) of the B/C body. Returns the layout dict (Blender axes)."""
    B = np.asarray(body_positions_gltf, float)
    B = np.stack([B[:, 0], -B[:, 2], B[:, 1]], 1)
    head_top = float(B[:, 2].max())
    cres = prop['crescent']
    x0b, y0b, x1b, y1b = cres['bbox_px']
    bx, by = prop['block_centre_px']
    width = CRESCENT_RATIO * 2 * ROD_TIP_X
    k = width / (x1b - x0b)
    z_top = head_top + HORN_ABOVE_HEAD
    z_bot = z_top - (y1b - y0b) * k
    xc = 0.0
    band = B[(B[:, 2] > z_bot - 0.02) & (B[:, 2] < z_top) & (np.abs(B[:, 0] - xc) < width / 2)]
    y_front = float(band[:, 1].max()) + GAP
    y_back = y_front + PLATE
    z_block = z_top - (by - y0b) * k
    block_c = np.array([xc, y_back + BLOCK[1] / 2, z_block])
    rod_base = np.array([xc, y_back + BLOCK[1] / 2, z_block])
    rods = {}
    for side, sx in (('L', 1.0), ('R', -1.0)):
        tip = np.array([xc + sx * ROD_TIP_X, rod_base[1] + ROD_LEAN, ROD_TIP_Z])
        rods[side] = {'base': rod_base.tolist(), 'tip': tip.tolist()}
    return {'head_top': head_top, 'k_crescent': k, 'crescent_width': width, 'z_top': z_top, 'z_bottom': z_bot,
            'y_front': y_front, 'y_back': y_back, 'x_centre': xc, 'px_centre': float(bx), 'px_top': float(y0b),
            'block_centre': block_c.tolist(), 'rods': rods}


def crescent_px_to_blender(L, px, py, y):
    return np.stack([L['x_centre'] - (np.asarray(px) - L['px_centre']) * L['k_crescent'],
                     np.full(np.shape(px), y), L['z_top'] - (np.asarray(py) - L['px_top']) * L['k_crescent']], -1)


def resample_loop(pts, n):
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.linspace(0, s[-1], n, endpoint=False)
    closed = np.vstack([pts, pts[:1]])
    return np.stack([np.interp(t, s, closed[:, 0]), np.interp(t, s, closed[:, 1])], 1)


def ear_clip(poly):
    """Triangles (index triples) of a simple polygon given counter-clockwise or clockwise."""
    pts = np.asarray(poly, float)
    area = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
    idx = list(range(len(pts))) if area > 0 else list(range(len(pts)))[::-1]
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        n = len(idx)
        best = None
        for i in range(n):
            a, b, c = idx[i - 1], idx[i], idx[(i + 1) % n]
            if cross(pts[a], pts[b], pts[c]) <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (a, b, c):
                    continue
                p = pts[j]
                if cross(pts[a], pts[b], p) >= 0 and cross(pts[b], pts[c], p) >= 0 and cross(pts[c], pts[a], p) >= 0:
                    ok = False
                    break
            if ok:
                # prefer the fattest ear (better triangles)
                ab, bc, ca = (np.linalg.norm(pts[b] - pts[a]), np.linalg.norm(pts[c] - pts[b]),
                              np.linalg.norm(pts[a] - pts[c]))
                q = cross(pts[a], pts[b], pts[c]) / max(ab * ab + bc * bc + ca * ca, 1e-12)
                if best is None or q > best[0]:
                    best = (q, i, (a, b, c))
        if best is None:
            break
        _, i, tri = best
        tris.append(tri)
        idx.pop(i)
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris, area > 0


class MeshBuilder:
    def __init__(self):
        self.p, self.n, self.uv, self.tris = [], [], [], []

    def vert(self, p, n, uv):
        self.p.append(np.asarray(p, float)); self.n.append(np.asarray(n, float)); self.uv.append(np.asarray(uv, float))
        return len(self.p) - 1

    def tri(self, a, b, c):
        self.tris.append((a, b, c))

    def arrays(self):
        n = np.array(self.n)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        return np.array(self.p), n, np.array(self.uv), np.array(self.tris, np.int64)


def orient(mb, a, b, c, outward):
    """Adds triangle a b c, flipped if its normal points against `outward`."""
    pa, pb, pc = mb.p[a], mb.p[b], mb.p[c]
    if np.dot(np.cross(pb - pa, pc - pa), outward) < 0:
        mb.tri(a, c, b)
    else:
        mb.tri(a, b, c)


def strip_uv(tex, s, t):
    st = tex['strip']
    return ((st['x0'] + s * (st['x1'] - st['x0'])) / 2048.0, (st['y0'] + t * (st['y1'] - st['y0'])) / 2048.0)


def attachment_mesh(L, prop, n_outline=120):
    """The crescent plate (front face embossed, back face plain), block, rods, collars and rings (Blender axes)."""
    tex = prop['crescent_tex']
    CB, CS = tex['crop'], tex['scale']
    mb = MeshBuilder()
    loop = resample_loop(prop['crescent']['outline_px'], n_outline)
    area = 0.5 * np.sum(loop[:, 0] * np.roll(loop[:, 1], -1) - np.roll(loop[:, 0], -1) * loop[:, 1])
    # inset by BEVEL (pixels) toward the inside
    bpx = BEVEL / L['k_crescent']
    n = len(loop)
    inset = np.zeros_like(loop)
    for i in range(n):
        t = loop[(i + 1) % n] - loop[i - 1]
        nrm = np.array([t[1], -t[0]]) / max(np.linalg.norm(t), 1e-9)
        nrm = nrm if area > 0 else -nrm          # inward for a positively oriented (image y down) loop
        inset[i] = loop[i] + nrm * bpx
    # check inward: the inset loop has the smaller area
    a2 = 0.5 * np.sum(inset[:, 0] * np.roll(inset[:, 1], -1) - np.roll(inset[:, 0], -1) * inset[:, 1])
    if abs(a2) > abs(area):
        inset = 2 * loop - inset
    yf, yb = L['y_front'], L['y_back']
    rings = [(inset, yf), (loop, yf + BEVEL), (loop, yb - BEVEL), (inset, yb)]
    P = [crescent_px_to_blender(L, r[:, 0], r[:, 1], y) for r, y in rings]
    tris, ccw = ear_clip(inset)
    # front face (normal -y), UV from the embossed master placed at front_origin
    fo, bo = tex['front_origin'], tex['back_origin']
    fi = [mb.vert(P[0][i], (0, -1, 0), ((fo[0] + (inset[i, 0] - CB[0]) * CS) / 2048.0,
                                         (fo[1] + (inset[i, 1] - CB[1]) * CS) / 2048.0)) for i in range(n)]
    bi = [mb.vert(P[3][i], (0, 1, 0), ((bo[0] + (inset[i, 0] - CB[0]) * CS) / 2048.0,
                                        (bo[1] + (inset[i, 1] - CB[1]) * CS) / 2048.0)) for i in range(n)]
    for a, b, c in tris:
        orient(mb, fi[a], fi[b], fi[c], np.array([0, -1, 0]))
        orient(mb, bi[a], bi[b], bi[c], np.array([0, 1, 0]))
    # chamfers and side: plain metal strip, u along the outline
    seg = np.linalg.norm(np.roll(loop, -1, 0) - loop, axis=1)
    arc = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    across = (0.0, 0.25, 0.75, 1.0)
    # outward direction per outline vertex: away from the inset (master px -> Blender: (dx, dy) -> (-dx, 0, -dy))
    out2 = loop - inset
    out2 /= np.maximum(np.linalg.norm(out2, axis=1, keepdims=True), 1e-9)
    OUT = np.stack([-out2[:, 0], np.zeros(n), -out2[:, 1]], 1)
    for r in range(3):
        yn = (-1.0, 0.0, 1.0)[r]                      # front chamfer, side, back chamfer
        for i in range(n):
            j = (i + 1) % n
            quad = []
            for (rr, ii, s) in ((r, i, arc[i]), (r, j, arc[i + 1]), (r + 1, j, arc[i + 1]), (r + 1, i, arc[i])):
                nn = OUT[ii] + np.array([0, yn, 0])
                quad.append(mb.vert(P[rr][ii], nn, strip_uv(tex, s, across[rr])))
            outward = OUT[i] + OUT[j] + np.array([0, yn, 0])
            orient(mb, quad[0], quad[1], quad[2], outward)
            orient(mb, quad[0], quad[2], quad[3], outward)
    # block: a box on the back face; its back face carries the block texture
    bc = np.array(L['block_centre'])
    hx, hy, hz = BLOCK[0] / 2, BLOCK[1] / 2, BLOCK[2] / 2
    bt = tex['block']
    for axis, sign in ((1, 1), (0, 1), (0, -1), (2, 1), (2, -1)):
        nrm = np.zeros(3); nrm[axis] = sign
        others = [a for a in range(3) if a != axis]
        corners = []
        for (u, v) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = bc.copy(); p[axis] += sign * (hx, hy, hz)[axis]
            p[others[0]] += u * (hx, hy, hz)[others[0]]; p[others[1]] += v * (hx, hy, hz)[others[1]]
            if axis == 1:
                # seen from behind: image right = -x, image down = -z
                uv = ((bt['x0'] + (0.5 - 0.5 * u) * bt['size']) / 2048.0, (bt['y0'] + (0.5 - 0.5 * v) * bt['size']) / 2048.0)
            else:
                uv = strip_uv(tex, 0.02 + 0.03 * (u + 1), 0.5 * (v + 1))
            corners.append(mb.vert(p, nrm, uv))
        orient(mb, corners[0], corners[1], corners[2], nrm)
        orient(mb, corners[0], corners[2], corners[3], nrm)

    def tube(a, b, radius, sides=8, s0=0.1, s1=0.9, caps=True):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a; ln = np.linalg.norm(d); d /= ln
        ref = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
        e1 = np.cross(d, ref); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
        ring = []
        for end, p0, s in ((0, a, s0), (1, b, s1)):
            r = []
            for k in range(sides + 1):
                ang = 2 * np.pi * k / sides
                nn = np.cos(ang) * e1 + np.sin(ang) * e2
                r.append(mb.vert(p0 + radius * nn, nn, strip_uv(tex, s, k / sides)))
            ring.append(r)
        for k in range(sides):
            out = np.cos(2 * np.pi * (k + 0.5) / sides) * e1 + np.sin(2 * np.pi * (k + 0.5) / sides) * e2
            orient(mb, ring[0][k], ring[0][k + 1], ring[1][k + 1], out)
            orient(mb, ring[0][k], ring[1][k + 1], ring[1][k], out)
        if caps:
            for p0, sgn in ((a, -1), (b, 1)):
                cidx = [mb.vert(p0 + radius * (np.cos(2 * np.pi * k / sides) * e1 + np.sin(2 * np.pi * k / sides) * e2),
                                sgn * d, strip_uv(tex, 0.5, 0.5)) for k in range(sides)]
                for k in range(1, sides - 1):
                    orient(mb, cidx[0], cidx[k], cidx[k + 1], sgn * d)

    def torus(c, axis, R, r, seg=16, sides=6):
        axis = np.asarray(axis, float); axis /= np.linalg.norm(axis)
        ref = np.array([0, 1.0, 0]) if abs(axis[1]) < 0.9 else np.array([1.0, 0, 0])
        e1 = np.cross(axis, ref); e1 /= np.linalg.norm(e1); e2 = np.cross(axis, e1)
        grid = []
        for i in range(seg + 1):
            a = 2 * np.pi * i / seg
            radial = np.cos(a) * e1 + np.sin(a) * e2
            row = []
            for j in range(sides + 1):
                b = 2 * np.pi * j / sides
                nn = np.cos(b) * radial + np.sin(b) * axis
                row.append(mb.vert(np.asarray(c) + R * radial + r * nn, nn, strip_uv(tex, i / seg, j / sides)))
            grid.append(row)
        for i in range(seg):
            for j in range(sides):
                a = 2 * np.pi * (i + 0.5) / seg; b = 2 * np.pi * (j + 0.5) / sides
                out = np.cos(b) * (np.cos(a) * e1 + np.sin(a) * e2) + np.sin(b) * axis
                orient(mb, grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], out)
                orient(mb, grid[i][j], grid[i + 1][j + 1], grid[i][j + 1], out)

    for side in ('L', 'R'):
        base, tip = np.array(L['rods'][side]['base']), np.array(L['rods'][side]['tip'])
        d = (tip - base) / np.linalg.norm(tip - base)
        tube(base, tip, ROD_R)
        # ring beyond the tip, in the plane of the rod and the vertical (its axis: the plate normal)
        tube(tip - d * 0.005, tip + d * 0.012, ROD_R * 1.25, caps=True)
        torus(tip + d * (0.012 + RING_R + RING_r * 0.6), np.array([0, 1.0, 0]), RING_R, RING_r)
        for s in (S_IN, S_OUT):
            p = base + s * (tip - base)
            tube(p - d * 0.012, p + d * 0.012, COLLAR_R, caps=True)
    return mb.arrays()


def banner_frame(L, side):
    """Top and hem points of one banner as functions of a (0 inner .. 1 outer)."""
    sx = 1.0 if side == 'L' else -1.0
    base, tip = np.array(L['rods'][side]['base']), np.array(L['rods'][side]['tip'])

    def top(a):
        s = S_IN + (S_OUT - S_IN) * np.asarray(a, float)
        p = base[None] + s[..., None] * (tip - base)[None]
        return p + np.array([0.0, BANNER_BACK, -0.012])[None]

    t_in, t_out = top(np.array([0.0]))[0], top(np.array([1.0]))[0]

    def hem(a):
        a = np.asarray(a, float)
        x = L['x_centre'] + sx * (INNER_HEM + a * (OUTER_HEM - INNER_HEM))
        y = t_in[1] + a * (t_out[1] - t_in[1]) + 0.01
        return np.stack([x, y, np.full_like(a, HEM_Z)], -1)

    return top, hem


def banner_mesh(L, side, hem_profile, na, nb, nh, uv_cols):
    """One banner (two sheets sharing their border) at a resolution: na columns, nb rows, nh hem segments.
    uv_cols: (back sheet atlas column, front sheet atlas column). Returns dict with positions (Blender), normals, uvs,
    triangles, chain weights (column, bone) as (n, 4) indices into the banner's chain bones (column * bones per chain
    + bone) and (n, 4) weights."""
    top, hem = banner_frame(L, side)
    prof_a = np.linspace(0, 1, len(hem_profile))
    prof = np.asarray(hem_profile, float)

    def point(a, b):
        a = np.asarray(a, float); b = np.asarray(b, float)
        t, h = top(a), hem(a)
        pr = np.interp(a, prof_a, prof)
        bb = b * (1.0 + pr)                          # the scallop: longer columns where the master's hem dips
        p = t + bb[..., None] * (h - t)
        pleat = PLEAT_AMP * (0.3 + 0.7 * np.clip(b, 0, 1)) * np.sin(2 * np.pi * PLEATS * a + 0.6)
        p[..., 1] += pleat
        return p, bb

    rows = []
    for j in range(nb):
        b = j / nb
        rows.append([(i / na, b) for i in range(na + 1)])
    rows.append([(i / nh, 1.0) for i in range(nh + 1)])
    verts, rowidx = [], []
    for r in rows:
        rowidx.append(list(range(len(verts), len(verts) + len(r))))
        verts.extend(r)
    ab = np.array(verts)
    P, BB = point(ab[:, 0], ab[:, 1])
    tris = []
    for j in range(len(rows) - 1):
        A, Bn = rowidx[j], rowidx[j + 1]
        if len(A) == len(Bn):
            for i in range(len(A) - 1):
                tris += [(A[i], Bn[i], Bn[i + 1]), (A[i], Bn[i + 1], A[i + 1])]
        else:
            # zip a coarse row onto a fine one by a
            ia = ab[A, 0]; ib = ab[Bn, 0]
            i = k = 0
            while i < len(A) - 1 or k < len(Bn) - 1:
                if k < len(Bn) - 1 and (i == len(A) - 1 or ib[k + 1] <= ia[i + 1]):
                    tris.append((A[i], Bn[k], Bn[k + 1])); k += 1
                else:
                    tris.append((A[i], Bn[k], A[i + 1])); i += 1
    # border vertices shared by both sheets; interior ones offset by +-SHEET along the sheet normal
    nv = len(ab)
    border = np.zeros(nv, bool)
    for j, r in enumerate(rowidx):
        border[r[0]] = border[r[-1]] = True
        if j == 0 or j == len(rowidx) - 1:
            border[r] = True
    # per-vertex normal of the sheet (back side, +y-ish)
    tri = np.array(tris)
    fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
    vn = np.zeros_like(P)
    for c in range(3):
        np.add.at(vn, tri[:, c], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12)
    if vn[:, 1].mean() < 0:
        vn = -vn
        tri = tri[:, ::-1]
    # weights: chain columns x chain bones
    a, bb = ab[:, 0], np.clip(BB, 0, None)
    ca = np.interp(a, CHAIN_A, np.arange(len(CHAIN_A)))
    c0 = np.minimum(np.floor(ca).astype(int), len(CHAIN_A) - 2); fc = ca - c0
    t = np.clip(bb * (len(CHAIN_B) - 1), 0.5, len(CHAIN_B) - 1.5)
    k0 = np.floor(t - 0.5).astype(int); fk = (t - 0.5) - k0
    k0 = np.clip(k0, 0, len(CHAIN_B) - 3)
    fk = np.where(t <= 0.5, 0.0, np.where(t >= len(CHAIN_B) - 1.5, 1.0, fk))
    nbones = len(CHAIN_B) - 1
    J = np.stack([c0 * nbones + k0, c0 * nbones + k0 + 1, (c0 + 1) * nbones + k0, (c0 + 1) * nbones + k0 + 1], 1)
    Wt = np.stack([(1 - fc) * (1 - fk), (1 - fc) * fk, fc * (1 - fk), fc * fk], 1)
    # two sheets
    out_p, out_n, out_uv, out_j, out_w, out_t = [], [], [], [], [], []
    back_col, front_col = uv_cols
    for sheet, (sgn, col) in enumerate(((1.0, back_col), (-1.0, front_col))):
        off = np.where(border[:, None], 0.0, sgn * SHEET * vn)
        uv = np.stack([(col + np.clip(a, 0.002, 0.998)) / 4.0, np.clip(ab[:, 1], 0.001, 0.999)], 1)
        base_i = sheet * nv
        out_p.append(P + off); out_n.append(sgn * vn); out_uv.append(uv); out_j.append(J); out_w.append(Wt)
        out_t.append(tri + base_i if sheet == 0 else tri[:, ::-1] + base_i)
    return {'positions': np.concatenate(out_p), 'normals': np.concatenate(out_n), 'uvs': np.concatenate(out_uv),
            'triangles': np.concatenate(out_t), 'joints': np.concatenate(out_j), 'weights': np.concatenate(out_w)}


def chain_points(L, side, hem_profile):
    """Rest chain points (Blender) per chain column: array (columns, points, 3), unpleated, unscalloped."""
    top, hem = banner_frame(L, side)
    out = []
    for a in CHAIN_A:
        t, h = top(np.array([a]))[0], hem(np.array([a]))[0]
        out.append([t + b * (h - t) for b in CHAIN_B])
    return np.array(out)


# ------------------------------------------------------------------ GLB helpers (scripts/glb.py documents)
def new_glb():
    G = Glb.__new__(Glb)
    G.doc = {'asset': {'version': '2.0', 'generator': 'rob_winged_priest bc_common'}, 'scenes': [{'nodes': []}],
             'scene': 0, 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'buffers': [],
             'materials': [], 'textures': [], 'images': [], 'samplers': [{'magFilter': 9729, 'minFilter': 9987}]}
    G.bin = b''
    G.views = {}
    return G


def add_accessor(G, array, kind, ctype=5126, target=None):
    array = np.ascontiguousarray(np.asarray(array).astype(TYPES[ctype]))
    view = {'buffer': 0, 'byteLength': array.nbytes}
    if target:
        view['target'] = target
    G.doc['bufferViews'].append(view)
    vi = len(G.doc['bufferViews']) - 1
    G.views[vi] = array.tobytes()
    count = array.shape[0]
    acc = {'bufferView': vi, 'componentType': ctype, 'count': int(count), 'type': kind}
    if kind == 'VEC3' and ctype == 5126:
        acc['min'] = array.reshape(count, -1).min(0).tolist(); acc['max'] = array.reshape(count, -1).max(0).tolist()
    if kind == 'SCALAR' and ctype == 5126:
        acc['min'] = [float(array.min())]; acc['max'] = [float(array.max())]
    G.doc['accessors'].append(acc)
    return len(G.doc['accessors']) - 1


def add_image(G, img, name):
    data = png(img)
    G.doc['bufferViews'].append({'buffer': 0, 'byteLength': len(data)})
    vi = len(G.doc['bufferViews']) - 1
    G.views[vi] = data
    G.doc.setdefault('images', []).append({'name': name, 'mimeType': 'image/png', 'bufferView': vi})
    return len(G.doc['images']) - 1


def add_texture(G, img, name, sampler=0):
    ii = add_image(G, img, name)
    G.doc.setdefault('textures', []).append({'source': ii, 'sampler': sampler})
    return len(G.doc['textures']) - 1


def add_primitive_arrays(G, positions_g, normals_g, uvs, tris, joints=None, weights=None):
    attrs = {'POSITION': add_accessor(G, positions_g, 'VEC3', target=34962),
             'NORMAL': add_accessor(G, normals_g, 'VEC3', target=34962),
             'TEXCOORD_0': add_accessor(G, uvs, 'VEC2', target=34962)}
    if joints is not None:
        attrs['JOINTS_0'] = add_accessor(G, joints, 'VEC4', ctype=5123, target=34962)
        attrs['WEIGHTS_0'] = add_accessor(G, weights, 'VEC4', target=34962)
    idx = np.asarray(tris).reshape(-1)
    ind = add_accessor(G, idx, 'SCALAR', ctype=5123 if idx.max() < 65535 else 5125, target=34963)
    return {'attributes': attrs, 'indices': ind, 'mode': 4}
