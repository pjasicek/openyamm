"""Projection of orthographic master views (elf_head_render.py sets: 01_front .. 04_right + cameras.json, Blender
z-up world: x = glTF x, y = -glTF z, z = glTF y) back onto a GLB's texture charts. Shared by shell_paint.py (the cloth
shells) and body_head_paint.py (the body's head).

- texels(): every texel a primitive's triangles cover in its UV chart, with its bind-pose point and normal (and any
  per-vertex values, barycentric).
- project(): per view set (in order: the first set that sees a texel well wins) and per view, a texel is visible when
  its own primitive is the front-most surface at its pixel (a z-buffer and an id buffer of the same geometry the render
  kept: the render's cut about the head joint, hidden materials never), that id mask eroded so no other surface's
  edge bleeds in, and the master's alpha there is over 0.5; the best-facing view alone (cos^3) gives its colour
  (masters painted per view do not line up: a blend ghosts them). A texel no set sees well takes the best glancing look
  of any set."""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

FRONT_CUT = 1.0
# view -> cos: that view wins outright where it sees a texel at least this squarely (body_head_paint.py --prefer).
# L1's side masters draw the eye and brow a little off the mesh's sockets, so a hard winner by angle put a second eye
# on the cheek in profile; the front view keeps the face to about 70 degrees off its axis
PREFER = {}
PREFER_BAND = 0.2      # from cos PREFER[view] to PREFER[view] + this the preferred view blends in (no seam on the cheek)


def to_blender(p):
    return np.c_[p[:, 0], -p[:, 2], p[:, 1]]


def head_point(g):
    """the head joint in Blender coordinates (elf_head_render.py cuts about it; rest pose = bind pose)"""
    doc = g.doc
    names = [n.get('name') for n in doc['nodes']]
    skin = doc['skins'][0]
    ibm = g.accessor(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
    hk = next(k for k, j in enumerate(skin['joints']) if names[j].lower().endswith('head'))
    p = np.linalg.inv(ibm[hk])[:3, 3]
    return np.array([p[0], -p[2], p[1]])


def loose_parts(T, P=None):
    """component id per triangle: triangles sharing a vertex index (Blender's loose parts after a glTF import, which
    keeps the glTF's split vertices), or with P triangles sharing a vertex position"""
    if P is not None:
        _, weld = np.unique(np.round(P / 1e-6).astype(np.int64), axis=0, return_inverse=True)
        T = weld.reshape(-1)[T]
    parent = np.arange(T.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for a, b, c in T:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra
        parent[find(rc)] = ra
    return np.array([find(t[0]) for t in T])


def render_drops(g, prim, cams, drop_z=1.48):
    """triangles of a body primitive that elf_head_render.py deleted for this set: loose parts wholly at or above
    drop_z (when the set dropped 'helmet' parts) and, for head and bust, the quiver (loose parts under 300 faces whose
    vertices average over 0.5 B_Spine2 weight)"""
    T = g.accessor(prim['indices']).reshape(-1, 3)
    P = g.accessor(prim['attributes']['POSITION']).astype(float)
    kinds = {k for k, _, _ in cams.get('dropped', [])}
    drop = np.zeros(len(T), bool)
    if not kinds & {'helmet', 'quiver'}:
        return drop
    comp = loose_parts(T)
    names = [n.get('name') for n in g.doc['nodes']]
    joints = [names[j] for j in g.doc['skins'][0]['joints']]
    J = g.accessor(prim['attributes']['JOINTS_0']).astype(int)
    W = g.accessor(prim['attributes']['WEIGHTS_0']).astype(float)
    sp = (W * (J == joints.index('B_Spine2'))).sum(1)
    for c in np.unique(comp):
        tris = np.flatnonzero(comp == c)
        vs = np.unique(T[tris])
        if 'helmet' in kinds and P[vs, 1].min() >= drop_z:
            drop[tris] = True
        elif 'quiver' in kinds and cams.get('mode') != 'body' and sp[vs].mean() > 0.5 and len(tris) < 300:
            drop[tris] = True
    return drop


def texels(S, P, T, UV, N, values=None):
    """(have mask S x S, points, normals in Blender coordinates, per-texel values or None) of a chart at size S"""
    tex_p = np.full((S, S, 3), np.nan)
    tex_n = np.zeros((S, S, 3))
    tex_v = None if values is None else np.zeros((S, S) + values.shape[1:])
    uvpx = np.c_[UV[:, 0] * S - 0.5, UV[:, 1] * S - 0.5]       # glTF uv: v down the image
    for t in T:
        a, b, c = uvpx[t]
        x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
        y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
        xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, S - 1) + 1), np.arange(max(y0, 0), min(y1, S - 1) + 1))
        q = np.c_[xs.ravel(), ys.ravel()].astype(float)
        m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
        if abs(np.linalg.det(m)) < 1e-12:
            continue
        l12 = np.linalg.solve(m, (q - a).T).T
        l0 = 1 - l12.sum(1)
        ok = (l0 >= -0.02) & (l12[:, 0] >= -0.02) & (l12[:, 1] >= -0.02)
        bary = np.c_[l0, l12][ok]
        yy, xx = ys.ravel()[ok], xs.ravel()[ok]
        tex_p[yy, xx] = bary @ P[t]
        tex_n[yy, xx] = bary @ N[t]
        if tex_v is not None:
            tex_v[yy, xx] = bary @ values[t]
    have = ~np.isnan(tex_p[..., 0])
    TP = to_blender(tex_p[have])
    TN = to_blender(tex_n[have])
    TN /= np.maximum(np.linalg.norm(TN, axis=1, keepdims=True), 1e-12)
    return have, TP, TN, (None if tex_v is None else tex_v[have])


def camera(cam, res):
    loc = np.array(cam['location'])
    f = np.array(cam['view_dir'])
    f /= np.linalg.norm(f)
    zc = -f
    up = np.array([0.0, 0.0, 1.0])
    yc = up - zc * (up @ zc)
    yc /= np.linalg.norm(yc)
    xc = np.cross(yc, zc)
    sc = res / cam['ortho_scale']

    def proj(p):
        d = p - loc
        return np.c_[d @ xc * sc + res / 2, res / 2 - d @ yc * sc, d @ f]   # px, py, depth along the view
    return proj, f


def zbuffer(occ, proj, res, cut):
    """depth and front-most primitive index per pixel; occ = [(P glTF, T)], faces with a cut vertex dropped"""
    Z = np.full((res, res), np.inf)
    ID = np.full((res, res), -1)
    for oi, (P, T) in enumerate(occ):
        Pb = to_blender(P)
        keep_v = cut(Pb)
        pr = proj(Pb)
        for t in T[keep_v[T].all(1)]:
            a, b, c = pr[t]
            x0, x1 = int(np.floor(min(a[0], b[0], c[0]))), int(np.ceil(max(a[0], b[0], c[0])))
            y0, y1 = int(np.floor(min(a[1], b[1], c[1]))), int(np.ceil(max(a[1], b[1], c[1])))
            if x1 < 0 or y1 < 0 or x0 >= res or y0 >= res:
                continue
            xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1, res - 1) + 1), np.arange(max(y0, 0), min(y1, res - 1) + 1))
            q = np.c_[xs.ravel() + 0.5, ys.ravel() + 0.5]
            m = np.array([[b[0] - a[0], c[0] - a[0]], [b[1] - a[1], c[1] - a[1]]])
            if abs(np.linalg.det(m)) < 1e-14:
                continue
            l12 = np.linalg.solve(m, (q - a[:2]).T).T
            l0 = 1 - l12.sum(1)
            ok = (l0 >= 0) & (l12[:, 0] >= 0) & (l12[:, 1] >= 0)
            if not ok.any():
                continue
            z = np.c_[l0, l12][ok] @ np.array([a[2], b[2], c[2]])
            yy, xx = ys.ravel()[ok], xs.ravel()[ok]
            closer = z < Z[yy, xx]
            Z[yy[closer], xx[closer]] = z[closer]
            ID[yy[closer], xx[closer]] = oi
    return Z, ID


def project(sets, TP, TN, occ, own_ids, hp, erode=2, well=0.15, glance=0.01, occ_for=None):
    """colour (N x 3), painted mask, report: see the module docstring. sets: '<views dir>[:<masters dir>]'.
    occ_for(cams): the occluders for a set (render_drops), else occ for every set"""
    n = len(TP)
    colour = np.zeros((n, 3))
    done = np.zeros(n, bool)
    fb_w = np.zeros(n)
    fb_c = np.zeros((n, 3))
    report = {}
    for spec in sets:
        vdir, _, mdir = spec.partition(':')
        vdir = Path(vdir)
        mdir = Path(mdir) if mdir else vdir
        cams = json.load(open(vdir / 'cameras.json'))
        res = cams['resolution']
        cz, crad = cams['cut_z'], cams['cut_radius']
        # elf_head_render.py --front-cut (the nose tip kept); sets rendered before it cut the nose tip, but L1 painted a
        # whole nose over the hole, so FRONT_CUT (1.3) lets those masters paint the tip too
        cfront = cams.get('cut_front', crad * FRONT_CUT)
        fax = np.array(cams.get('front_axis_vec', [0.0, -1.0, 0.0]))

        def cut(Pb, cz=cz, crad=crad, cfront=cfront, fax=fax):
            r = np.hypot(Pb[:, 0] - hp[0], Pb[:, 1] - hp[1])
            ahead = (Pb - hp) @ fax > 0
            return (Pb[:, 2] >= cz) & (r <= np.where(ahead, cfront, crad))
        best_w = np.zeros(n)
        best_c = np.zeros((n, 3))
        pref_a = pref_c = None
        occ_set = occ_for(cams) if occ_for else occ
        for view, cam in cams['cameras'].items():
            img = np.asarray(Image.open(mdir / f'{view}.png').convert('RGBA').resize((res, res)), dtype=float) / 255
            proj, f = camera(cam, res)
            Z, ID = zbuffer(occ_set, proj, res, cut)
            own = ndimage.binary_erosion(np.isin(ID, own_ids), iterations=erode)
            pr = proj(TP)
            xi, yi = np.clip(pr[:, 0].astype(int), 0, res - 1), np.clip(pr[:, 1].astype(int), 0, res - 1)
            inside = (pr[:, 0] >= 0) & (pr[:, 0] < res) & (pr[:, 1] >= 0) & (pr[:, 1] < res) & cut(TP)
            vis = inside & (pr[:, 2] <= Z[yi, xi] + 0.004) & own[yi, xi]
            a = img[yi, xi, 3]
            cosv = np.clip(-(TN @ f), 0, 1)
            w = np.where(vis & (a > 0.5) & ~done, cosv ** 3, 0.0)
            if view in PREFER:
                pref_a = np.clip((cosv - PREFER[view]) / PREFER_BAND, 0, 1) * (vis & (a > 0.5) & ~done)
                pref_c = img[yi, xi, :3]
                w = np.where(pref_a >= 1, 2.0, w)
            better = w > best_w
            best_w[better] = w[better]
            best_c[better] = img[yi[better], xi[better], :3]
            print(f'{vdir.name}/{view}: visible texels {int(vis.sum())}, painted {int((w > 0).sum())}')
        if pref_a is not None:          # the preferred view blended over the best other one in its band
            band = (pref_a > 0) & (pref_a < 1)
            k = pref_a[band, None]
            best_c[band] = np.where(best_w[band, None] > 0, k * pref_c[band] + (1 - k) * best_c[band], pref_c[band])
            best_w[band] = np.maximum(best_w[band], 2.0 * pref_a[band])
        take = (best_w > fb_w) & ~done
        fb_w[take], fb_c[take] = best_w[take], best_c[take]
        newly = (best_w > well) & ~done
        colour[newly] = best_c[newly]
        report[str(vdir)] = int(newly.sum())
        done |= newly
    late = ~done & (fb_w > glance)
    colour[late] = fb_c[late]
    report['glancing'] = int(late.sum())
    return colour, done | late, report
