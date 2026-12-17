"""Tier C (Dwarf Warleader, Maestro xm1033) is bareheaded: the base helmet's top spike must not show on the white-hair
dome (audit 2026-12-12, dwarf REVIEW row 1, lane F4). The spike is part of the helmet's own surface (one connected
piece with the dome), so hiding it opens a hole; this step hides it on tier C and closes the dome with a cap that only
tier C draws.

- LOD0: the spike is every welded vertex within RINGS edge rings of the helmet apex (rings 0-3: the cone, its gold
  collar and the bead where it meets the dome; ring 4 is the dome). Far LODs: a vertex is the spike's when its nearest
  LOD0 vertex is. A triangle with any spike vertex is hidden.
- Every primitive holding spike triangles (all LODs and their shadow meshes) is split like hide_horns_c.py: the rest,
  and the spike, which keeps tiers A and B's materials and maps tier C to Dwarf_Hidden.
- The hole's rim (one loop) is closed by a cap primitive with its own vertices: the rim's vertices, interior rings
  on a sphere fitted to the dome round the spike (rim radius blended into the sphere's), and a centre. Rim vertices
  copy their skin weights and normals from the dome; interior ones copy the weights of their rim column and blend the
  normal into the sphere's. The cap is wound opposite to the dome along every rim edge (one consistent surface).
  It draws tier C's material on tier C and Dwarf_Hidden on A, B and without a variant.
- Paint: the cap gets its own UV chart in free atlas space of its LOD (texel density of the dome round it, margin
  kept), and every map of tier C at that LOD (base colour, metal-rough, normal, region mask)
  is painted there by mirroring the dome across the rim. A cap point at radius
  rho on the axis plane reads the dome at R(theta) + MIRROR (R(theta) - rho), so the paint meets the dome's at the
  rim and the hair runs on to a crown. Only the dome's outer surface outside the rim is read (the scalp shows through
  the hole and lies under the dome), and only its hair: samples more saturated than the rim band's hair, or darker
  than its 5th percentile (the horn socket plates and their outlines), are skipped. The normal map is mirrored at
  half strength. The chart's margin is filled from its nearest chart texel (gutter_fill.pad). Where no free disk
  holds the cap at the dome's texel density, the chart takes the largest free disk (density ratio in the report).

Run after hide_horns_c.py (it needs Dwarf_Hidden), on the final body; then the viewer and the gates.
Usage: hide_spike_c.py <in glb> <out glb> [--shots <dir>]"""
import argparse
import copy
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
from glb import Glb, png  # noqa: E402
from gutter_fill import coverage, pad  # noqa: E402

RINGS = 3
VARIANT = 'rob_dwarf_c'
HIDDEN = 'Dwarf_Hidden'
MIRROR = 0.35       # cap point at rho reads the dome at R + MIRROR (R - rho)
OUTER_TOL = 0.006   # m below the outermost surface still counted as the dome
SHELL = 0.02        # m inside the dome sphere still counted as the dome (the scalp lies ~5 cm inside)
SAT_MARGIN = 0.08   # saturation above the rim band hair's 75th percentile that is no longer hair

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--report')
ap.add_argument('--debug', help='npz of the LOD0 dome samples (planar xy, colour, outer/kept flags)')
args = ap.parse_args()

g = Glb(args.src)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
VC = variants.index(VARIANT)
mats = doc['materials']
HID = next(i for i, m in enumerate(mats) if m['name'] == HIDDEN)


def weld(P):
    key = np.round(P / 1e-5).astype(np.int64)
    _, w = np.unique(key, axis=0, return_inverse=True)
    return w.reshape(-1)


def c_material(pr):
    for m in pr['extensions']['KHR_materials_variants']['mappings']:
        if VC in m['variants']:
            return m['material']
    return pr.get('material')


# ---------------------------------------------------------------- LOD0: the spike and the dome sphere
body = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
pr0 = next(p for p in doc['meshes'][body]['primitives'] if c_material(p) != HID)
P0 = g.accessor(pr0['attributes']['POSITION'])
T0 = g.accessor(pr0['indices']).reshape(-1, 3)
w0 = weld(P0)
W = w0.max() + 1
wpos = np.zeros((W, 3))
wpos[w0] = P0
a = np.r_[w0[T0[:, 0]], w0[T0[:, 1]], w0[T0[:, 2]]]
b = np.r_[w0[T0[:, 1]], w0[T0[:, 2]], w0[T0[:, 0]]]
adj = coo_matrix((np.ones(len(a)), (a, b)), shape=(W, W)).tocsr()
_, comp = connected_components(adj, directed=False)
apex = int(np.argmax(np.where(np.abs(wpos[:, 0]) < 0.03, wpos[:, 1], -1e9)))
dist = np.full(W, -1)
dist[apex] = 0
front = [apex]
for d in range(1, 8):
    nxt = []
    for v in front:
        for u in adj.indices[adj.indptr[v]:adj.indptr[v + 1]]:
            if dist[u] < 0:
                dist[u] = d
                nxt.append(u)
    front = nxt
spike_w = (dist >= 0) & (dist <= RINGS)
fit = wpos[(dist >= RINGS + 1) & (dist <= RINGS + 3)]
# least-squares sphere |p|^2 = 2 c.p + k
A = np.c_[2 * fit, np.ones(len(fit))]
sol = np.linalg.lstsq(A, (fit ** 2).sum(1), rcond=None)[0]
C = sol[:3]
R = float(np.sqrt(sol[3] + C @ C))
res = np.linalg.norm(fit - C, axis=1) - R
print('apex', wpos[apex].round(4), 'spike vertices', int(spike_w.sum()), 'sphere c', C.round(4), 'R', round(R, 4),
      'fit residual rms', float(np.sqrt((res ** 2).mean())).__round__(5))
spike_v0 = spike_w[w0]
tree0 = cKDTree(P0)


def new_accessor(like, values):
    acc = copy.deepcopy(doc['accessors'][like])
    acc.pop('sparse', None)
    doc['accessors'].append(acc)
    i = len(doc['accessors']) - 1
    view = copy.deepcopy(doc['bufferViews'][acc['bufferView']])
    view.pop('byteStride', None)
    doc['bufferViews'].append(view)
    acc['bufferView'] = len(doc['bufferViews']) - 1
    acc.pop('byteOffset', None)
    g.set_accessor(i, values)
    return i


def rim_loop(Tw_hidden, Tw_visible):
    """The rim: the edges hidden and visible triangles share (welded ids), ordered into one loop."""
    def edges(Tw):
        e = np.r_[Tw[:, [0, 1]], Tw[:, [1, 2]], Tw[:, [2, 0]]]
        return e
    eh = edges(Tw_hidden)
    ev = edges(Tw_visible)
    sv = {tuple(sorted(x)) for x in ev.tolist()}
    rim = [tuple(x) for x in eh.tolist() if tuple(sorted(x)) in sv]
    # directed as the visible triangle has it
    vis_dir = {tuple(x) for x in ev.tolist()}
    nxt = {}
    for u, v in rim:
        if (v, u) in vis_dir:          # hidden has u->v, visible v->u: walk the visible direction
            nxt[v] = u
        else:
            nxt[u] = v
    start = next(iter(nxt))
    loop = [start]
    while True:
        n = nxt[loop[-1]]
        if n == start:
            break
        loop.append(n)
        if len(loop) > len(nxt):
            raise SystemExit('rim does not close')
    if len(loop) != len(nxt):
        raise SystemExit(f'rim has {len(nxt)} edges but the loop {len(loop)}: more than one hole')
    return loop          # visible triangles traverse loop[i] -> loop[i+1]


def bilinear(img, uv):
    H, Wd = img.shape[:2]
    x = np.clip(uv[:, 0] * Wd - 0.5, 0, Wd - 1.001)
    y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    i = img.astype(np.float32)
    return (i[y0, x0] * (1 - fx) * (1 - fy) + i[y0, x0 + 1] * fx * (1 - fy) + i[y0 + 1, x0] * (1 - fx) * fy
            + i[y0 + 1, x0 + 1] * fx * fy)


painted = {}          # image index -> numpy array (edited)


def image_array(idx):
    if idx not in painted:
        painted[idx] = np.array(g.image(idx))
    return painted[idx]


report = {}
cap_cache = {}
for mi, mesh in enumerate(doc['meshes']):
    shadow = mesh['name'].endswith('_Shadow')
    new = []
    for pr in mesh['primitives']:
        if c_material(pr) == HID:
            new.append(pr)
            continue
        P = g.accessor(pr['attributes']['POSITION'])
        T = g.accessor(pr['indices']).reshape(-1, 3)
        _, near = tree0.query(P)
        is_sp = spike_v0[near][T].any(1)
        if not is_sp.any():
            new.append(pr)
            continue
        key = (pr['attributes']['POSITION'], pr['indices'])
        rest = copy.deepcopy(pr)
        rest['indices'] = new_accessor(pr['indices'], T[~is_sp].reshape(-1))
        spike = copy.deepcopy(pr)
        spike['indices'] = new_accessor(pr['indices'], T[is_sp].reshape(-1))
        maps = spike['extensions']['KHR_materials_variants']['mappings']
        for m in maps:
            m['variants'] = [v for v in m['variants'] if v != VC]
        maps[:] = [m for m in maps if m['variants']]
        maps.append({'material': HID, 'variants': [VC]})

        if key in cap_cache:
            cap = copy.deepcopy(cap_cache[key])
        else:
            w = weld(P)
            Tw = w[T]
            loop = rim_loop(Tw[is_sp], Tw[~is_sp])
            # one vertex copy per rim vertex, taken from the visible triangles
            vis_verts = np.unique(T[~is_sp])
            rep = {}
            for v in vis_verts:
                rep.setdefault(w[v], v)
            rim_v = np.array([rep[x] for x in loop])
            L = P[rim_v]
            n = len(L)
            ax = L.mean(0) - C
            ax /= np.linalg.norm(ax)
            top = C + R * ax
            e1 = np.array([1.0, 0, 0]) - ax[0] * ax
            e1 /= np.linalg.norm(e1)
            e2 = np.cross(ax, e1)
            rL = np.linalg.norm(L - C, axis=1)
            K = 3 if mi == body else (2 if len(loop) > 8 else 1)
            rings = [L]
            for k in range(1, K + 1):
                t = k / (K + 1)
                p = L * (1 - t) + top * t
                rad = rL * (1 - t) + R * t
                q = C + (p - C) / np.linalg.norm(p - C, axis=1)[:, None] * rad[:, None]
                rings.append(q)
            pos = np.vstack(rings + [top[None]])
            src_norm = g.accessor(pr['attributes']['NORMAL'])[rim_v]
            sph = (pos - C) / np.linalg.norm(pos - C, axis=1)[:, None]
            tcol = np.r_[np.repeat(np.arange(K + 1) / (K + 1), n), 1.0]
            nl = np.vstack([src_norm] * (K + 1) + [sph[-1:]])
            nrm = nl * (1 - tcol[:, None]) + sph * tcol[:, None]
            nrm /= np.linalg.norm(nrm, axis=1)[:, None]
            # triangles; visible side runs rim i -> i+1, so the cap runs i+1 -> i
            tris = []
            for k in range(K):
                for i in range(n):
                    j = (i + 1) % n
                    a_, b_ = k * n + i, k * n + j
                    c_, d_ = (k + 1) * n + i, (k + 1) * n + j
                    tris += [(b_, a_, c_), (b_, c_, d_)]
            ctr = (K + 1) * n
            for i in range(n):
                j = (i + 1) % n
                tris.append((K * n + j, K * n + i, ctr))
            tris = np.array(tris, np.uint32)
            col = np.r_[np.tile(np.arange(n), K + 1), 0]
            src_ids = rim_v[col]
            # planar coordinates on the axis plane
            rel = pos - top
            xy = np.c_[rel @ e1, rel @ e2]
            cap = {'attributes': {}, 'indices': None}
            for name, acc in pr['attributes'].items():
                if name == 'POSITION':
                    vals = pos.astype(np.float32)
                elif name == 'NORMAL':
                    vals = nrm.astype(np.float32)
                elif name == 'TEXCOORD_0':
                    vals = np.zeros((len(pos), 2), np.float32)
                else:
                    vals = g.accessor(acc)[src_ids]
                cap['attributes'][name] = new_accessor(acc, vals)
            cap['indices'] = new_accessor(pr['indices'], tris.reshape(-1))
            cap['material'] = HID
            cap['mode'] = pr.get('mode', 4)
            cap['extensions'] = {'KHR_materials_variants': {'mappings': [
                {'material': HID, 'variants': [i for i in range(len(variants)) if i != VC]},
                {'material': c_material(pr), 'variants': [VC]}]}}
            jn = g.accessor(pr['attributes']['JOINTS_0'])[rim_v]
            wt = g.accessor(pr['attributes']['WEIGHTS_0'])[rim_v]
            dom = {tuple(int(x) for x in j[np.argsort(-wv)][:1]) for j, wv in zip(jn, wt)}
            info = {'mesh': mesh['name'], 'rim vertices': n, 'cap vertices': len(pos), 'cap triangles': len(tris),
                    'hidden triangles': int(is_sp.sum()), 'rim dominant joints': sorted(dom),
                    'rim radius on axis plane m': [round(float(np.linalg.norm(xy[:n], axis=1).min()), 4),
                                                   round(float(np.linalg.norm(xy[:n], axis=1).max()), 4)]}

            if not shadow:
                UV = g.accessor(pr['attributes']['TEXCOORD_0'])
                mat = mats[c_material(pr)]
                imgs = {'base': doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source'],
                        'mr': doc['textures'][mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']]['source'],
                        'normal': doc['textures'][mat['normalTexture']['index']]['source']}
                if 'openyamm_region_mask' in mat.get('extras', {}):
                    imgs['mask'] = doc['textures'][mat['extras']['openyamm_region_mask']['index']]['source']
                base = image_array(imgs['base'])
                Hh, Ww = base.shape[:2]
                # texel density of the visible dome round the rim
                vt = T[~is_sp]
                cen = P[vt].mean(1)
                ring_r = np.linalg.norm(xy[:n], axis=1).max()
                rel_c = cen - top
                pl = np.c_[rel_c @ e1, rel_c @ e2]
                up = (cen - C) @ ax / np.linalg.norm(cen - C, axis=1)
                near_dome = (np.linalg.norm(pl, axis=1) < 3 * ring_r) & (up > 0.5)
                tri3 = P[vt[near_dome]]
                triuv = UV[vt[near_dome]]
                a3 = 0.5 * np.linalg.norm(np.cross(tri3[:, 1] - tri3[:, 0], tri3[:, 2] - tri3[:, 0]), axis=1)
                d1, d2 = triuv[:, 1] - triuv[:, 0], triuv[:, 2] - triuv[:, 0]
                auv = 0.5 * np.abs(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0])
                ok = a3 > 1e-9
                dens = float(np.median(np.sqrt(auv[ok] / a3[ok])))        # uv units per metre
                # free space: every triangle of every primitive of this mesh (and the new ones)
                all_uv = []
                for q in mesh['primitives']:
                    all_uv.append(g.accessor(q['attributes']['TEXCOORD_0'])[g.accessor(q['indices']).reshape(-1, 3)])
                cov = coverage(np.concatenate(all_uv), Hh, Ww)
                margin = max(2, Ww // 256)
                free = ndimage.distance_transform_edt(np.pad(~cov, 1, constant_values=False))[1:-1, 1:-1]
                # the dome's density when a disk that large is free, else the largest free disk's
                scale = min(1.0, (free.max() - margin) / (ring_r * dens * Ww * 1.1))
                dens_dome = dens
                dens *= scale
                half = ring_r * dens * Ww
                need = half * 1.1 + margin
                cand = np.argwhere(free >= need)
                if len(cand) == 0:
                    raise SystemExit(f'{mesh["name"]}: no free space for a cap chart of half size {half:.1f} texels')
                best = cand[np.argmin(free[cand[:, 0], cand[:, 1]])]
                cy, cx = best
                uv_c = np.array([(cx + 0.5) / Ww, (cy + 0.5) / Hh])
                cap_uv = (uv_c + xy * dens).astype(np.float32)
                g.set_accessor(cap['attributes']['TEXCOORD_0'], cap_uv)
                # rasterise the cap chart: texel -> cap point (planar xy)
                r0 = int(np.floor((uv_c[1] - ring_r * dens) * Hh)) - margin - 2
                r1 = int(np.ceil((uv_c[1] + ring_r * dens) * Hh)) + margin + 2
                c0 = int(np.floor((uv_c[0] - ring_r * dens) * Ww)) - margin - 2
                c1 = int(np.ceil((uv_c[0] + ring_r * dens) * Ww)) + margin + 2
                yy, xx = np.mgrid[r0:r1, c0:c1]
                tuv = np.c_[(xx.reshape(-1) + 0.5) / Ww, (yy.reshape(-1) + 0.5) / Hh]
                inside = np.zeros(len(tuv), bool)
                pxy = np.zeros((len(tuv), 2))
                for tri in tris:
                    A_, B_, C_ = cap_uv[tri]
                    m = np.c_[B_ - A_, C_ - A_]
                    if abs(np.linalg.det(m)) < 1e-14:
                        continue
                    bc = np.linalg.solve(m, (tuv - A_).T).T
                    l1, l2 = bc[:, 0], bc[:, 1]
                    sel = (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6) & ~inside
                    pxy[sel] = (xy[tri[0]] * (1 - l1 - l2)[:, None] + xy[tri[1]] * l1[:, None]
                                + xy[tri[2]] * l2[:, None])[sel]
                    inside |= sel
                # mirror across the rim: R(theta) from the rim's planar polygon
                th_r = np.arctan2(xy[:n, 1], xy[:n, 0])
                rr = np.linalg.norm(xy[:n], axis=1)
                o = np.argsort(th_r)
                th_s = np.r_[th_r[o][-1] - 2 * np.pi, th_r[o], th_r[o][0] + 2 * np.pi]
                rr_s = np.r_[rr[o][-1], rr[o], rr[o][0]]
                rho = np.linalg.norm(pxy, axis=1)
                th = np.arctan2(pxy[:, 1], pxy[:, 0])
                Rb = np.interp(th, th_s, rr_s)
                tgt = (Rb + MIRROR * (Rb - np.minimum(rho, Rb)))[:, None] * np.c_[np.cos(th), np.sin(th)]
                # dense samples of the visible dome (planar xy -> uv)
                rng = np.random.default_rng(7)
                sxy, suv, sh, sr = [], [], [], []
                dome = (np.linalg.norm(pl, axis=1) < 3 * ring_r) & (up > 0.3)
                for t3, tuv3 in zip(P[vt[dome]], UV[vt[dome]]):
                    ar = 0.5 * np.linalg.norm(np.cross(t3[1] - t3[0], t3[2] - t3[0]))
                    k = max(3, int(ar * (dens_dome * Ww) ** 2 * 2))
                    u = rng.random((k, 2))
                    flip = u.sum(1) > 1
                    u[flip] = 1 - u[flip]
                    bw = np.c_[1 - u.sum(1), u]
                    p3 = bw @ t3
                    r3 = p3 - top
                    sxy.append(np.c_[r3 @ e1, r3 @ e2])
                    suv.append(bw @ tuv3)
                    sh.append(r3 @ ax)
                    sr.append(np.linalg.norm(p3 - C, axis=1))
                sxy = np.vstack(sxy)
                suv = np.vstack(suv)
                sh = np.concatenate(sh)
                sr = np.concatenate(sr)
                srho = np.linalg.norm(sxy, axis=1)
                sth = np.arctan2(sxy[:, 1], sxy[:, 0])
                # outer surface only, outside the rim: the scalp shows through the hole and lies under the dome at
                # the same planar spot (some 5 cm inside the dome sphere), as may the helmet's inside
                outer = (sr >= R - SHELL) & (srho >= np.interp(sth, th_s, rr_s))
                cell = 0.003
                gk = np.floor(sxy / cell).astype(np.int64)
                gk -= gk.min(0)
                grid = np.full(gk.max(0) + 1, -np.inf)
                np.maximum.at(grid, (gk[outer, 0], gk[outer, 1]), sh[outer])
                grid = ndimage.maximum_filter(grid, size=3)
                outer &= sh >= grid[gk[:, 0], gk[:, 1]] - OUTER_TOL
                # the dome's own paint: the hair is near grey; drop samples more saturated than the rim band's hair
                # (the horn socket plates and gold trim next to the dome)
                col = bilinear(base, suv).astype(np.float32)
                band = outer & (srho >= np.interp(sth, th_s, rr_s)) & (srho <= 1.2 * np.interp(sth, th_s, rr_s))
                sat = (col.max(1) - col.min(1)) / np.maximum(col.max(1), 1)
                lim = float(np.percentile(sat[band], 75)) + SAT_MARGIN
                lum = col.mean(1)
                dark = float(np.percentile(lum[band], 5))          # the plates' dark outlines
                keep = outer & (sat <= lim) & (lum >= dark)
                print('  samples', len(sxy), 'outer', int(outer.sum()), 'kept', int(keep.sum()), 'band median colour',
                      np.median(col[band], 0).round(0).tolist(), 'saturation limit', round(lim, 3))
                if args.debug and mi == body:
                    np.savez(args.debug, sxy=sxy, col=col, outer=outer, keep=keep, sh=sh, rim=xy[:n], tgt=tgt,
                             inside=inside)
                sxy, suv = sxy[keep], suv[keep]
                _, nn = cKDTree(sxy).query(tgt)
                src_uv = suv[nn]
                for kind, idx in imgs.items():
                    arr = image_array(idx)
                    hh, ww = arr.shape[:2]
                    s = bilinear(arr, src_uv)
                    if kind == 'normal':
                        s = s * 0.5 + np.array([128, 128, 255], np.float32)[:s.shape[1]] * 0.5
                    # write at this map's own resolution (maps of one material share a size here)
                    assert (hh, ww) == (Hh, Ww), (kind, arr.shape, base.shape)
                    win = arr[r0:r1, c0:c1].copy()
                    flat = win.reshape(-1, win.shape[2])
                    flat[inside] = np.clip(np.rint(s[inside]), 0, 255).astype(arr.dtype)
                    win = flat.reshape(win.shape)
                    filled = pad(win, inside.reshape(win.shape[:2]))
                    # only the chart and its margin change: texels already covered keep theirs
                    keep = cov[r0:r1, c0:c1]
                    out = np.where(keep[..., None], arr[r0:r1, c0:c1], filled)
                    arr[r0:r1, c0:c1] = out
                info.update({'dome texel density uv/m': round(dens_dome, 3), 'cap density / dome': round(scale, 3), 'chart centre px': [int(cx), int(cy)],
                             'chart half size px': round(half, 1), 'free distance px': float(free[cy, cx]),
                             'images': imgs, 'chart texels': int(inside.sum())})
            cap_cache[key] = copy.deepcopy(cap)
            report[f'{mi}:{mesh["name"]}'] = info
            print(json.dumps(info))
        new += [rest, spike, cap]
    mesh['primitives'] = new

for idx, arr in painted.items():
    g.set_image(idx, png(Image.fromarray(arr)), doc['images'][idx].get('name'))
g.save(args.out)
if args.report:
    Path(args.report).write_text(json.dumps(report, indent=1))
print('SPIKE hidden and capped on tier C ->', args.out)
