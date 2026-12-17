"""Tier C of the wraith wears Maestro's spiked crown (xm1225): a 4 mm iron band over the painted circlet with ten
short broad spikes (the front one a little taller), flaring out a little, and a round silver stud on the band between
each two spikes (coordinator 2026-12-12: between the first needles and the squat v2, two to three times the needles' base, set stones). Built on every LOD (not the shadow meshes) with
claude_shared/tier_prop.py: rigid on B_Head, painted from the circlet's own texels in each LOD's atlas (the band from
the band under it, the spikes from the band's upper half), shown for rob_wraith_c only.
Audit fix F4 (2026-12-12), wraith REVIEW row 3.
Usage: crown_c.py <in glb> <out glb> [report json]"""
import json
import sys
from pathlib import Path

import numpy as np

CS = Path(__file__).resolve().parents[2] / 'claude_shared'
sys.path.insert(0, str(CS))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import tier_prop  # noqa: E402
from reduction_uv_audit import Charts

BAND_Y = 1.628          # the painted circlet's middle (bind pose)
BAND_H = 0.025          # band height
UV_ROW = 0.007         # texel rows sampled inside the painted circlet (about 2.3 cm tall)
GAP, THICK = 0.002, 0.004
# spikes: angle from the front (+z, degrees), height (m)
SPIKES = [(0, 0.065), (36, 0.056), (-36, 0.056), (72, 0.053), (-72, 0.053), (108, 0.051), (-108, 0.051),
          (144, 0.050), (-144, 0.050), (180, 0.050)]
SPIKE_W = 0.036         # base width along the band (front spike 1.1x): broad, as Maestro's
SPIKE_OUT, SPIKE_IN = 0.008, 0.005   # the base diamond's reach out of and into the band
STUD_R, STUD_H = 0.0075, 0.0045      # set stones: radius on the band, height out of it
STUD_SEG = {0: 10, 1: 8, 2: 6, 3: 0}
FLARE = np.radians(6)   # spikes lean out
SEGMENTS = {0: 48, 1: 40, 2: 24, 3: 16}


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def build(g, mi, head_joint, centre, tex):
    doc = g.doc
    pr = doc['meshes'][mi]['primitives'][0]
    P = g.accessor(pr['attributes']['POSITION']).astype(float)
    T = g.accessor(pr['indices']).reshape(-1, 3)
    UV = g.accessor(pr['attributes']['TEXCOORD_0']).astype(float)
    J = g.accessor(pr['attributes']['JOINTS_0'])
    W = g.accessor(pr['attributes']['WEIGHTS_0'])
    head = J[np.arange(len(J)), W.argmax(1)] == head_joint
    HT = T[head[T].all(1)]

    def surf(theta, y):
        """Head surface at angle theta (from +z, about the vertical through the centre) and height y."""
        d = np.c_[np.sin(theta), np.zeros_like(theta), np.cos(theta)]
        o = np.c_[np.full(len(theta), centre[0]), y, np.full(len(theta), centre[2])]
        t, k, w = tier_prop.ray_surface(P, HT, o, d)
        far = 0.3
        t2, k2, w2 = tier_prop.ray_surface(P, HT, o + d * far, -d)   # the outermost hit (hair over scalp)
        r = np.where(np.isnan(t2), t, far - t2)
        kk = np.where(np.isnan(t2), k, k2)
        ww = np.where(np.isnan(t2)[:, None], w, w2)
        uv = (ww[:, :, None] * UV[HT[kk]]).sum(1)
        src = HT[kk][np.arange(len(kk)), ww.argmax(1)]
        return r, uv, src

    n = SEGMENTS[mi]
    th = np.linspace(-np.pi, np.pi, n, endpoint=False)
    y0, y1 = BAND_Y - BAND_H / 2, BAND_Y + BAND_H / 2
    r0, _, s0 = surf(th, np.full(n, y0))
    r1, _, s1 = surf(th, np.full(n, y1))
    # the band's texels from inside the painted circlet (its rows at +-UV_ROW), the geometry a little taller
    _, uv0, _ = surf(th, np.full(n, BAND_Y - UV_ROW))
    _, uv1, _ = surf(th, np.full(n, BAND_Y + UV_ROW))
    H, Wd = tex.shape[:2]

    def colour(uv):
        px = np.clip((uv * [Wd, H]).astype(int), 0, [Wd - 1, H - 1])
        return tex[px[:, 1], px[:, 0]].astype(float)

    def mend(uv):
        # a ring sample whose texel is far from the band's colour (another chart's paint under it) takes the
        # nearest good sample's texel
        col = colour(uv)
        sat = col.max(1) - col.min(1)                  # the circlet is grey; a stray chart is skin or brown
        bad = sat > np.median(sat) + 25
        good = np.flatnonzero(~bad)
        if len(good) and bad.any():
            for i in np.flatnonzero(bad):
                d = np.abs(((good - i) + n // 2) % n - n // 2)
                uv[i] = uv[good[np.argmin(d)]]
        return uv, int(bad.sum())
    uv0, bad0 = mend(uv0)
    uv1, bad1 = mend(uv1)
    rad = np.c_[np.sin(th), np.zeros(n), np.cos(th)]
    c0 = np.array([centre[0], 0, centre[2]])
    verts, norms, uvs, srcs, tris = [], [], [], [], []

    def add(p, nrm, uv, src):
        verts.append(p)
        norms.append(nrm)
        uvs.append(uv)
        srcs.append(src)
        return len(verts) - 1

    def quad(a, b, c, d, want):
        for t3 in ((a, b, c), (a, c, d)):
            pa, pb, pc = (np.array(verts[i]) for i in t3)
            if np.cross(pb - pa, pc - pa) @ want < 0:
                t3 = (t3[0], t3[2], t3[1])
            tris.append(t3)

    # band: outer, inner, top, bottom rings (own vertices per face set, so normals stay sharp)
    up = np.array([0, 1.0, 0])
    # Each panel samples a continuous piece of the painted band. Across UV seams, reuse
    # a nearby intact panel instead of interpolating through another part of the face.
    source = doc['meshes'][0]['primitives'][0] if mi == 1 else pr
    source_uv = g.accessor(source['attributes']['TEXCOORD_0'])
    source_faces = g.accessor(source['indices']).reshape(-1, 3)
    charts = Charts([(source_uv, source_faces)], (Wd, H), 2)
    panels = np.stack((uv0, np.roll(uv0, -1, 0), uv1, np.roll(uv1, -1, 0)), axis=1)
    faces = (4 * np.arange(n)[:, None, None] + np.array([[0, 1, 3], [0, 3, 2]])).reshape(-1, 3)
    bad = charts.test(panels.reshape(-1, 2), faces, .02)[0].reshape(n, 2).any(1)
    good = np.flatnonzero(~bad)
    assert good.size, (mi, 'no band samples')
    for i in np.flatnonzero(bad):
        panels[i] = panels[good[np.abs((good - i + n // 2) % n - n // 2).argmin()]]
    for rr0, rr1, nsign in ((r0 + GAP + THICK, r1 + GAP + THICK, 1), (r0 + GAP, r1 + GAP, -1)):
        for i in range(n):
            j = (i + 1) % n
            uvq = dict(lo=panels[i, :2], hi=panels[i, 2:])
            li = add(c0 + rad[i] * rr0[i] + up * y0, rad[i] * nsign, uvq['lo'][0], s0[i])
            lj = add(c0 + rad[j] * rr0[j] + up * y0, rad[j] * nsign, uvq['lo'][1], s0[j])
            hi_ = add(c0 + rad[i] * rr1[i] + up * y1, rad[i] * nsign, uvq['hi'][0], s1[i])
            hj_ = add(c0 + rad[j] * rr1[j] + up * y1, rad[j] * nsign, uvq['hi'][1], s1[j])
            quad(li, lj, hj_, hi_, rad[i] * nsign)
    for yy, rr, uvv, ss, sgn in ((y1, r1, uv1, s1, 1), (y0, r0, uv0, s0, -1)):
        for i in range(n):
            j = (i + 1) % n
            uv = panels[i, 2 if sgn > 0 else 0]
            a, b, d, e = [add(c0 + rad[k] * (rr[k] + GAP + depth) + up * yy, up * sgn, uv, ss[k])
                          for k, depth in ((i, 0), (j, 0), (j, THICK), (i, THICK))]
            quad(a, b, d, e, up * sgn)
    # spikes: a diamond base on the band's top, tip leaning out; flat faces
    spikes = SPIKES if mi < 3 else [s for s in SPIKES if abs(s[0]) <= 80]
    for ang, h in spikes:
        t0 = np.radians(ang)
        w = SPIKE_W * (1.1 if ang == 0 else 1.0)
        rb, uvb, sb = surf(np.array([t0]), np.array([y1 - 0.004]))
        # flat faces, one band texel each (no stretched pattern): four samples across the band at this angle,
        # darkest to lightest, so the faces read as faceted iron
        ys = np.linspace(y0 + 0.003, y1 - 0.003, 9)
        _, uvs_s, ss_s = surf(np.full(9, t0), ys)
        lum = colour(uvs_s).mean(1)
        order = np.argsort(lum)
        face_uv = [uvs_s[order[k]] for k in (1, 3, 5, 7)]
        face_src = [ss_s[order[k]] for k in (1, 3, 5, 7)]
        rdir = np.array([np.sin(t0), 0, np.cos(t0)])
        tang = np.array([np.cos(t0), 0, -np.sin(t0)])
        base_c = c0 + rdir * (rb[0] + GAP + THICK / 2) + up * (y1 - 0.003)
        half_ang = w / 2 / max(rb[0], 0.05)
        corners = [base_c + tang * w / 2 - rdir * (1 - np.cos(half_ang)) * rb[0],
                   base_c + rdir * SPIKE_OUT,
                   base_c - tang * w / 2 - rdir * (1 - np.cos(half_ang)) * rb[0],
                   base_c - rdir * SPIKE_IN]
        tip = base_c + up * h * np.cos(FLARE) + rdir * h * np.sin(FLARE)
        for k in range(4):
            a_, b_ = corners[k], corners[(k + 1) % 4]
            fn = unit(np.cross(b_ - a_, tip - a_))
            out = unit((a_ + b_) / 2 - base_c + 1e-9)
            if fn @ out < 0:
                fn = -fn
            ia = add(a_, fn, face_uv[k], face_src[k])
            ib = add(b_, fn, face_uv[k], face_src[k])
            it = add(tip, fn, face_uv[k], face_src[k])
            t3 = (ia, ib, it)
            if np.cross(b_ - a_, tip - a_) @ fn < 0:
                t3 = (ia, it, ib)
            tris.append(t3)
    # set stones: a low dome on the band's outer face between each two spikes, the band's lightest texel
    studs = 0
    if STUD_SEG[mi]:
        angs = sorted(a for a, _ in SPIKES)
        mids = [(angs[k] + angs[k + 1]) / 2 for k in range(len(angs) - 1)] + [(angs[-1] + angs[0] + 360) / 2]
        for ang in mids:
            t0 = np.radians(ang)
            rr, _, _ = surf(np.array([t0]), np.array([BAND_Y]))
            ys = np.linspace(y0 + 0.003, y1 - 0.003, 9)
            _, uvs_s, ss_s = surf(np.full(9, t0), ys)
            k = int(np.argmax(colour(uvs_s).mean(1)))
            suv, ssrc = uvs_s[k], ss_s[k]
            rdir = np.array([np.sin(t0), 0, np.cos(t0)])
            tang = np.array([np.cos(t0), 0, -np.sin(t0)])
            base = c0 + rdir * (rr[0] + GAP + THICK) + up * BAND_Y
            m = STUD_SEG[mi]
            ring = []
            for q in range(m):
                a = 2 * np.pi * q / m
                off = tang * np.cos(a) + up * np.sin(a)
                ring.append((base + off * STUD_R * 0.7 + rdir * STUD_H * 0.6, unit(off * 0.7 + rdir * 0.7)))
            rim = [base + (tang * np.cos(2 * np.pi * q / m) + up * np.sin(2 * np.pi * q / m)) * STUD_R
                   - rdir * 0.001 for q in range(m)]
            top = add(base + rdir * STUD_H, rdir, suv, ssrc)
            ri = [add(p_, n_, suv, ssrc) for p_, n_ in ring]
            rm = [add(p_, unit(p_ - base), suv, ssrc) for p_ in rim]
            for q in range(m):
                q1 = (q + 1) % m
                t3 = (ri[q], ri[q1], top)
                pa, pb, pc = (np.array(verts[i]) for i in t3)
                tris.append(t3 if np.cross(pb - pa, pc - pa) @ rdir >= 0 else (t3[0], t3[2], t3[1]))
                quad(rm[q], rm[q1], ri[q1], ri[q], unit(ring[q][0] - base))
            studs += 1
    return (np.array(verts), unit(np.array(norms)), np.array(uvs), np.array(tris), np.array(srcs),
            {'segments': n, 'spikes': len(spikes), 'studs': studs, 'triangles': len(tris),
             'band_radius_m': [round(float(r0.min()), 3), round(float(r0.max()), 3)],
             'ring_samples_mended': bad0 + bad1, 'chart_jumps': int(bad.sum())})


def main():
    g = Glb(sys.argv[1])
    doc = g.doc
    skin = doc['skins'][0]
    names = [doc['nodes'][j].get('name', '') for j in skin['joints']]
    hj = names.index('B_Head')
    vnames = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    vc = vnames.index('rob_wraith_c')
    pr0 = doc['meshes'][0]['primitives'][0]
    P0 = g.accessor(pr0['attributes']['POSITION'])
    J0 = g.accessor(pr0['attributes']['JOINTS_0'])
    W0 = g.accessor(pr0['attributes']['WEIGHTS_0'])
    hv = J0[np.arange(len(J0)), W0.argmax(1)] == hj
    band = hv & (np.abs(P0[:, 1] - BAND_Y) < 0.02)
    centre = np.array([(P0[band][:, 0].min() + P0[band][:, 0].max()) / 2, BAND_Y,
                       (P0[band][:, 2].min() + P0[band][:, 2].max()) / 2])
    rep = {'centre': np.round(centre, 4).tolist(), 'meshes': {}}
    cache = {}
    for mi, mesh in enumerate(doc['meshes']):
        if 'Shadow' in mesh.get('name', ''):
            continue
        mapping = doc['meshes'][mi]['primitives'][0]['extensions']['KHR_materials_variants']['mappings']
        shown = {vc: next(m['material'] for m in mapping if vc in m['variants'])}
        mat = doc['materials'][shown[vc]]
        tex = np.asarray(g.image(doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'])
                         .convert('RGB'))
        V, N, UV, T, S, info = build(g, mi, hj, centre, tex)     # meshes 0-3: LOD0-LOD3
        tier_prop.append_part(g, mi, 0, V, N, UV, T, S, hj, shown, cache)
        rep['meshes'][mesh['name']] = info
    g.save(sys.argv[2])
    print('CROWN', json.dumps(rep))
    if len(sys.argv) > 3:
        json.dump(rep, open(sys.argv[3], 'w'), indent=1)


if __name__ == '__main__':
    main()
