"""Drop or hide leftover base parts (loose islands: hair-strand cards, lace loops, studs) in a finished runtime GLB, on
every LOD and shadow mesh, without rebuilding the LOD chain. A part with "hide": [variant names] stays for the other
tiers: its faces move to their own primitive whose mapping gives the listed variants a copy of their material that
draws nothing (alphaMode MASK, alpha 0; shadow meshes keep it). Audit fix lane F4 (Rise of Baa, 2026-12-12).

Parts are chosen on LOD0 (mesh 0) as connected islands (vertices welded by position) and listed in a JSON spec:
  {"parts": [{"name": "fringe strands", "primitive": 1, "joint": "B_Head", "min": [x,y,z], "max": [x,y,z],
              "tris": [10, 80], "count": 2}, ...]}
A dropped part with "repaint": <reach m> also has every tier's maps clone-filled (clone_fill.py) where the kept
surface lies within reach of it (paint baked onto the surface under the part); "repaint_dark": f limits that to
texels darker than f x the median base colour within reach; "repaint_skip": [min, max] leaves out the part's
surface inside that box (a feature painted dark on purpose next to it, a nose), for the materials named in
"repaint_skip_materials" (all when absent). An island is taken when its bounding
box lies inside min..max, its triangle count is within tris, and its dominant
joint (by vertex count) is `joint` (optional). `count` must match the number found (a guard against a changed mesh).
On every other mesh, a triangle goes when its three vertices each lie within `reach` (default 4 mm) of a dropped LOD0
vertex and its centroid lies within reach of a dropped LOD0 triangle's surface sample. Vertices stay (unused); the
GLB is written with the same accessors otherwise (indices replaced).

Usage: drop_parts.py <in glb> <out glb> <spec json> [--report out.json] [--repaint <reach m>] [--keep-shadows] [--hide-whole]
"""
import argparse
import json
import sys
from collections import Counter

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

import clone_fill  # noqa: E402

sys.path.insert(0, __file__.rsplit('/', 2)[0] + '/rob_dwarf_claude/scripts')
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb  # noqa: E402


def islands(P, T):
    _, w = np.unique(np.round(P / 1e-5).astype(np.int64), axis=0, return_inverse=True)
    w = w.reshape(-1)
    n = w.max() + 1
    a = np.r_[w[T[:, 0]], w[T[:, 1]], w[T[:, 2]]]
    b = np.r_[w[T[:, 1]], w[T[:, 2]], w[T[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n)), directed=False)
    return lab[w[T[:, 0]]]


def samples(P, T, k=6):
    """Barycentric samples on each triangle (corners, centroid, edge midpoints)."""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
    pts = [a, b, c, (a + b + c) / 3, (a + b) / 2, (b + c) / 2, (c + a) / 2]
    return np.vstack(pts[:k + 1])


def repaint(g, doc, work, removed, reach, dark=None):
    """Clone-fill every map of each hidden tier's material where its kept surface lay under a hidden part. With dark,
    only the texels whose base colour is darker than dark x the median of the texels within reach (a shadow or a band
    the paint baked under the part), in every map of the material."""
    from PIL import Image
    import io
    out = {}
    done = set()
    for mat, prims in work.items():
        m = doc['materials'][mat]
        pb = m.get('pbrMetallicRoughness', {})
        refs = [pb.get('baseColorTexture'), pb.get('metallicRoughnessTexture'), m.get('normalTexture'),
                (m.get('extras') or {}).get('openyamm_region_mask')]
        imgs = sorted({doc['textures'][r['index']]['source'] for r in refs if r})
        if tuple(imgs) in done:
            continue
        done.add(tuple(imgs))
        arrays, masks, charts = {}, {}, {}
        for im in imgs:
            pil = g.image(im)
            mode = pil.mode
            arr = np.array(pil)
            H, W = arr.shape[:2]
            mk = np.zeros((H, W), bool)
            chart = np.full((H, W), -1, np.int64)
            for k, (P, UV, T, _) in enumerate(prims):
                mm, cc = clone_fill.target_mask(P, UV, T, removed, H, W, reach)
                mk |= mm
                chart = np.where(chart < 0, np.where(cc >= 0, cc + k * 10 ** 7, -1), chart)
            arrays[im], masks[im], charts[im] = arr, mk, chart
            arrays[im] = (arr, mode)
        if dark and refs[0]:
            bc = doc['textures'][refs[0]['index']]['source']
            luma = arrays[bc][0][..., :3].astype(np.float32).mean(-1)
            keep = masks[bc] & (luma < dark * np.median(luma[masks[bc]])) if masks[bc].any() else masks[bc]
            Hb, Wb = keep.shape
            for im in imgs:
                H, W = masks[im].shape
                yy = np.clip(((np.arange(H) + 0.5) * Hb / H).astype(int), 0, Hb - 1)
                xx = np.clip(((np.arange(W) + 0.5) * Wb / W).astype(int), 0, Wb - 1)
                masks[im] &= keep[yy][:, xx]
        flat = {k: v[0] for k, v in arrays.items()}
        lab = doc['textures'][refs[3]['index']]['source'] if refs[3] else None
        rep = clone_fill.fill(flat, masks, charts, label=lab)
        for im in imgs:
            buf = io.BytesIO()
            Image.fromarray(flat[im], arrays[im][1]).save(buf, 'PNG')
            g.set_image(im, buf.getvalue())
        out[doc['materials'][mat]['name']] = rep
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('spec')
    ap.add_argument('--report')
    ap.add_argument('--reach', type=float, default=0.004)
    ap.add_argument('--keep-shadows', action='store_true', help='leave dropped parts in the shadow meshes')
    ap.add_argument('--repaint', type=float, default=0.0,
                    help='clone-fill (clone_fill.py) the hidden tiers\' texels within this distance (m) of a hidden part')
    ap.add_argument('--hide-whole', action='store_true', help='extend hidden faces to their entire disconnected part')
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    g = Glb(a.src)
    doc = g.doc
    names = [n.get('name', '') for n in doc['nodes']]
    jn = [names[j] for j in doc['skins'][0]['joints']]
    m0 = doc['meshes'][0]
    vnames = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    groups = {'drop': {'v': [], 's': [], 'lod0': {}}, 'hide': {'v': [], 's': [], 'lod0': {}}}
    hide_vars = None
    paint_s, paint_reach, paint_dark, paint_skip, skip_mats = [], [], [], [], set()
    report = {'parts': [], 'meshes': {}}
    for part in spec['parts']:
        kind = 'hide' if part.get('hide') else 'drop'
        if kind == 'hide':
            hv = sorted(vnames.index(v) for v in part['hide'])
            assert hide_vars in (None, hv), 'one set of hidden variants per spec'
            hide_vars = hv
        grp = groups[kind]
        pi = part.get('primitive', 0)
        pr = m0['primitives'][pi]
        P = g.accessor(pr['attributes']['POSITION'])
        T = g.accessor(pr['indices']).reshape(-1, 3)
        J = g.accessor(pr['attributes']['JOINTS_0'])
        W = g.accessor(pr['attributes']['WEIGHTS_0'])
        dom = J[np.arange(len(J)), W.argmax(1)]
        lab = islands(P, T)
        lo, hi = np.array(part['min']), np.array(part['max'])
        found = []
        for c in np.unique(lab):
            f = lab == c
            vs = np.unique(T[f])
            q = P[vs]
            if not (part['tris'][0] <= f.sum() <= part['tris'][1]):
                continue
            if (q.min(0) < lo).any() or (q.max(0) > hi).any():
                continue
            if part.get('joint') and Counter(jn[j] for j in dom[vs]).most_common(1)[0][0] != part['joint']:
                continue
            found.append(c)
            grp['lod0'].setdefault(pi, np.zeros(len(T), bool))[f] = True
            grp['v'].append(q)
            grp['s'].append(samples(P, T[f]))
            if kind == 'drop' and part.get('repaint'):
                ps = samples(P, T[f])
                paint_s.append(ps)
                if part.get('repaint_skip'):
                    sk_lo, sk_hi = np.array(part['repaint_skip'][0]), np.array(part['repaint_skip'][1])
                    ps = ps[~((ps >= sk_lo) & (ps <= sk_hi)).all(1)]
                    skip_mats.update(part.get('repaint_skip_materials', []))
                paint_skip.append(ps)
                paint_reach.append(float(part['repaint']))
                if part.get('repaint_dark'):
                    paint_dark.append(float(part['repaint_dark']))
        report['parts'].append({'name': part['name'], 'kind': kind, 'found': len(found),
                                'tris': [int((lab == c).sum()) for c in found]})
        if 'count' in part and len(found) != part['count']:
            raise SystemExit(f"{part['name']}: found {len(found)} islands, spec says {part['count']}")
    for grp in groups.values():
        grp['tv'] = cKDTree(np.vstack(grp['v'])) if grp['v'] else None
        grp['ts'] = cKDTree(np.vstack(grp['s'])) if grp['s'] else None
    hidden_mat = {}

    def hidden(mi_):
        """A copy of material mi_ that draws nothing (alphaMode MASK, base colour alpha 0)."""
        if mi_ not in hidden_mat:
            m = json.loads(json.dumps(doc['materials'][mi_]))
            m['name'] = m['name'] + '_Hidden'
            m['alphaMode'] = 'MASK'
            m['alphaCutoff'] = 0.5
            m['doubleSided'] = True
            m.setdefault('pbrMetallicRoughness', {})['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
            doc['materials'].append(m)
            hidden_mat[mi_] = len(doc['materials']) - 1
        return hidden_mat[mi_]

    def faces(grp, mi, pi, P, T):
        if mi == 0:
            return grp['lod0'].get(pi, np.zeros(len(T), bool))
        if grp['tv'] is None:
            return np.zeros(len(T), bool)
        dv, _ = grp['tv'].query(P)
        dc, _ = grp['ts'].query(P[T].mean(1))
        return (dv <= a.reach)[T].all(1) & (dc <= max(a.reach, 0.01))

    def put_indices(pr, idx):
        acc = dict(doc['accessors'][pr['indices']])
        acc.pop('sparse', None)
        acc['componentType'] = 5123 if idx.max() < 65535 else 5125
        doc['accessors'].append(acc)
        pr['indices'] = len(doc['accessors']) - 1
        g.set_accessor(pr['indices'], idx)

    cache = {}
    work = {}
    for mi, mesh in enumerate(doc['meshes']):
        out = []
        for pi, pr in enumerate(mesh['primitives']):
            shadow = 'Shadow' in (mesh.get('name') or '')
            key = (pr['attributes']['POSITION'], pr['indices'], shadow)
            if key not in cache:
                P = g.accessor(pr['attributes']['POSITION'])
                T = g.accessor(pr['indices']).reshape(-1, 3)
                drop = faces(groups['drop'], mi, pi, P, T)
                if shadow and a.keep_shadows:
                    drop[:] = False      # --keep-shadows: shadow meshes keep dropped parts (their LOD ratios stay)
                hide = faces(groups['hide'], mi, pi, P, T) & ~drop
                if shadow or 'KHR_materials_variants' not in pr.get('extensions', {}):
                    hide[:] = False      # shadow meshes draw every tier alike: the part stays
                if a.hide_whole and mi and hide.any():
                    components = islands(P, T)
                    hide = np.isin(components, components[hide]) & ~drop
                    assert not hide.all()
                cache[key] = (T, drop, hide, {})
            T, drop, hide, made = cache[key]
            report['meshes'][f"{mesh.get('name')}/{pi}"] = {'dropped': int(drop.sum()), 'hidden': int(hide.sum())}
            if 'keep' not in made and (drop | hide).any():
                put_indices(pr, T[~drop & ~hide].reshape(-1).astype(np.uint32))
                made['keep'] = pr['indices']
            elif 'keep' in made:
                pr['indices'] = made['keep']
            out.append(pr)
            if hide.any():
                hp = json.loads(json.dumps(pr))
                if 'hide' not in made:
                    put_indices(hp, T[hide].reshape(-1).astype(np.uint32))
                    made['hide'] = hp['indices']
                hp['indices'] = made['hide']
                maps = []
                for mp in pr['extensions']['KHR_materials_variants']['mappings']:
                    for v in mp['variants']:
                        maps.append({'material': hidden(mp['material']) if v in hide_vars else mp['material'],
                                     'variants': [v]})
                hp['extensions']['KHR_materials_variants']['mappings'] = maps
                default = next(m['material'] for m in maps if m['variants'] == [0])
                hp['material'] = default
                out.append(hp)
        mesh['primitives'] = out
        if a.repaint and groups['hide']['s'] and 'Shadow' not in (mesh.get('name') or ''):
            for pr in out:
                exts = pr.get('extensions', {}).get('KHR_materials_variants')
                if not exts or any(mp['material'] in hidden_mat.values() for mp in exts['mappings']):
                    continue
                T = g.accessor(pr['indices']).reshape(-1, 3)
                for mp in exts['mappings']:
                    if not set(mp['variants']) & set(hide_vars):
                        continue
                    work.setdefault(mp['material'], []).append(
                        (g.accessor(pr['attributes']['POSITION']), g.accessor(pr['attributes']['TEXCOORD_0']), T,
                         f"{mesh.get('name')}"))
    if work:
        report['repaint'] = repaint(g, doc, work, np.vstack(groups['hide']['s']), a.repaint)
    if paint_s:
        # dropped parts with "repaint": every tier's maps under them, on every drawn mesh
        work2 = {}
        for mesh in doc['meshes']:
            if 'Shadow' in (mesh.get('name') or ''):
                continue
            for pr in mesh['primitives']:
                mats = {pr.get('material')} | {mp['material'] for mp in
                                               pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])}
                for mt in mats - {None} - set(hidden_mat.values()):
                    work2.setdefault(mt, []).append(
                        (g.accessor(pr['attributes']['POSITION']), g.accessor(pr['attributes']['TEXCOORD_0']),
                         g.accessor(pr['indices']).reshape(-1, 3), f"{mesh.get('name')}"))
        dark = max(paint_dark) if paint_dark else None
        skip = {k: v for k, v in work2.items() if not skip_mats or doc['materials'][k]['name'] in skip_mats}
        rest = {k: v for k, v in work2.items() if k not in skip}
        report['repaint_dropped'] = repaint(g, doc, skip, np.vstack(paint_skip), max(paint_reach), dark=dark)
        if rest:
            report['repaint_dropped'].update(repaint(g, doc, rest, np.vstack(paint_s), max(paint_reach), dark=dark))
    g.save(a.out)
    print('DROPPED', json.dumps(report))
    if a.report:
        json.dump(report, open(a.report, 'w'), indent=1)


if __name__ == '__main__':
    main()
