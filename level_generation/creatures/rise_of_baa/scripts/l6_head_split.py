#!/usr/bin/env python3
"""Lane L6: split the head faces of a one-primitive R base into a second primitive with its own material (the 1K head
texture set, CLAUDE_CREATURE_TEXTURES.md "Head detail"), as the Soldier's base already had (Guard #1, GuardHead_*).

Head selection (deterministic, from the project's LOD0 dump work/lod0_before.npz and scripts/head_split.json):
- "parts": dump pieces (l6_head_shells.py numbering) taken whole (head shell, hair, beard, eyes, helmet);
- "weight_parts": pieces cut by head-bone weight ("bones", default B_Head; mean corner weight > "threshold", default
  0.5): the largest edge-connected region of the piece above the threshold, with the piece's small enclosed
  non-head islands filled, so the cut follows one closed line (the neck base); optional "fill_max_tris" fills only
  islands up to that many triangles (by default every island but the largest is filled);
- "exclude_parts": pieces never taken (e.g. a piece cut later by cut_pieces.txt).

Split, on any GLB whose LOD0 triangles are the dump's in the dump's order (the staged base, or the body apply.py output:
apply.py only splits vertices and keeps the triangle order):
- LOD0 colour mesh: primitive 0 keeps the body faces (vertices compacted, UVs kept); primitive 1 gets the head faces
  in their LOD0 order, vertices welded over every attribute except TEXCOORD_0 and numbered by first use, so the head
  primitive is identical on the staged base and on the body-applied GLB (the head dump work/head_before.npz matches
  both). Head UVs are placeholders until TEXPASS=texpass_head.json apply.py writes the head layout.
- Colour LODs (openyamm_lods): each face goes with its nearest LOD0 face (same-side normal); a LOD piece that is >= 90 %
  one way goes whole. Same primitive count as LOD0 (apply.py asserts it).
- Shadow copies (openyamm_shadow_lods, one primitive each): faces reordered body first, then head, in the order of
  their colour mesh's two primitives (apply.py rebuilds a one-primitive shadow from the concatenated primitives).
- Materials: <Mesh>Head_<T> per LOD0 variant material (copies with their own textures and images, placeholders at
  most 1024 px, written over by apply.py); a far LOD whose body material is its own <X>_LOD<n> gets
  <Mesh>Head_<T>_LOD<n> with own placeholder images at half the body far size (apply.py transfers the head maps).

Usage: l6_head_split.py <family> <in glb> <out glb>
       l6_head_split.py <family> --plot <out png> [ymin]   (selection sheet: head orange, body blue)
       l6_head_split.py <family> --report                   (selection numbers)"""
import copy
import io
import json
import sys
import types
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]


def project(family):
    return CREATURES / f'rob_{family}_claude'


def dump_pieces(d):
    """Piece id per LOD0 triangle, numbered as l6_head_shells.py (welded vertex graph, connected components)."""
    tri, weld = d['tri'], d['weld']
    wt = weld[tri]
    n = int(weld.max()) + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
    return lab[wt[:, 0]]


def face_adjacency(wt):
    """Sparse face-face adjacency across shared (welded) edges."""
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e.sort(1)
    f = np.tile(np.arange(len(wt)), 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[order], f[order]
    same = (e[1:] == e[:-1]).all(1)
    a, b = f[:-1][same], f[1:][same]
    n = len(wt)
    return sparse.coo_matrix((np.ones(len(a)), (a, b)), shape=(n, n))


def components_within(adj, mask):
    idx = np.nonzero(mask)[0]
    sub = adj.tocsr()[idx][:, idx]
    _, lab = connected_components(sub, directed=False)
    return idx, lab


def head_selection(family, d=None):
    """Bool per LOD0 dump triangle: the head set. Also returns the per-part report."""
    P = project(family)
    cfg = json.loads((P / 'scripts' / 'head_split.json').read_text())
    if d is None:
        d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
    tl = dump_pieces(d)
    names = [str(x) for x in d['joint_names']]
    bones = [names.index(b) for b in cfg.get('bones', ['B_Head'])]
    hw = np.where(np.isin(d['joints'], bones), d['weights'], 0).sum(1)
    tw = hw[d['tri']].mean(1)
    thr = float(cfg.get('threshold', 0.5))
    head = np.isin(tl, cfg.get('parts', []))
    report = {'parts': {int(p): int((tl == p).sum()) for p in cfg.get('parts', [])}, 'weight_parts': {}}
    adj = face_adjacency(d['weld'][d['tri']])
    for p in cfg.get('weight_parts', []):
        piece = tl == p
        idx, lab = components_within(adj, piece & (tw > thr))
        keep = np.zeros(len(tl), bool)
        if len(idx):
            big = np.argmax(np.bincount(lab))
            keep[idx[lab == big]] = True
        # enclosed non-head islands of the piece (an ear lobe or a lip under the threshold) go with the head; the
        # largest remaining region is the body side of the cut
        idx2, lab2 = components_within(adj, piece & ~keep)
        filled = 0
        if len(idx2):
            sizes = np.bincount(lab2)
            big2 = np.argmax(sizes)
            small = idx2[lab2 != big2]
            # optional "fill_max_tris": only islands up to this size are filled (a limb joined to the body by
            # vertices only, not edges, is an island too: the corrupted angel's -x shin, 2026-12-12)
            if 'fill_max_tris' in cfg:
                small = idx2[(lab2 != big2) & (sizes[lab2] <= int(cfg['fill_max_tris']))]
            keep[small] = True
            filled = len(small)
        head |= keep
        report['weight_parts'][int(p)] = {'tris': int(piece.sum()), 'head': int(keep.sum()), 'filled': filled,
                                          'threshold': thr}
    head &= ~np.isin(tl, cfg.get('exclude_parts', []))
    report['head_tris'] = int(head.sum())
    report['lod0_tris'] = int(len(head))
    return head, report, cfg


def seam_report(d, head):
    """Edges shared by a head and a body face (welded), with their height range: the cut line."""
    wt = d['weld'][d['tri']]
    e = np.concatenate([wt[:, [0, 1]], wt[:, [1, 2]], wt[:, [2, 0]]])
    e.sort(1)
    f = np.tile(np.arange(len(wt)), 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, f = e[order], f[order]
    same = (e[1:] == e[:-1]).all(1)
    a, b = f[:-1][same], f[1:][same]
    cut = head[a] != head[b]
    if not cut.any():
        return {'shared_edges': 0, 'note': 'head is its own shells (no edge shared with the body)'}
    wpos = np.zeros((int(d['weld'].max()) + 1, 3))
    wpos[d['weld']] = d['pos']
    mid = wpos[e[:-1][same][cut]].mean(1)
    return {'shared_edges': int(cut.sum()), 'y_p5_p50_p95': np.percentile(mid[:, 1], [5, 50, 95]).round(3).tolist()}


# ---------------------------------------------------------------------------------------------------------- split

def load_tools(P):
    sys.path.insert(0, str(P / 'scripts'))
    sys.modules.setdefault('pymeshlab', types.ModuleType('pymeshlab'))
    sys.path.insert(0, str(CREATURES / 'lod_repair_claude' / 'scripts'))
    from glb import Glb  # noqa: E402
    import transfer_textures as TT  # noqa: E402
    return Glb, TT


def new_accessor(g, like, data):
    a = {k: v for k, v in g.doc['accessors'][like].items()
         if k in ('bufferView', 'componentType', 'type', 'normalized', 'min', 'max')}
    g.doc['accessors'].append(a)
    i = len(g.doc['accessors']) - 1
    g.set_accessor(i, data)
    return i


def corners(g, pr):
    return g.accessor(pr['attributes']['POSITION']).astype(np.float64)[g.accessor(pr['indices']).reshape(-1, 3)]


def compact(g, pr, faces):
    """Primitive pr keeps only `faces` (rows of its index triples), unused vertices dropped, order kept."""
    idx = g.accessor(pr['indices']).reshape(-1, 3)[faces]
    used = np.unique(idx)
    remap = np.full(int(idx.max()) + 1 if len(idx) else 1, -1, np.int64)
    remap[used] = np.arange(len(used))
    for name, ai in pr['attributes'].items():
        g.set_accessor(ai, g.accessor(ai)[used])
    g.set_accessor(pr['indices'], remap[idx].reshape(-1))


def head_primitive(g, pr, faces, weld):
    """A new primitive dict (attributes and indices new accessors) holding `faces` of pr. weld: vertices welded over
    every attribute except TEXCOORD_0, numbered by first use."""
    idx = g.accessor(pr['indices']).reshape(-1, 3)[faces]
    flat = idx.reshape(-1)
    attrs = {name: g.accessor(ai) for name, ai in pr['attributes'].items()}
    if weld:
        cols = [np.ascontiguousarray(attrs[k]).reshape(len(attrs[k]), -1).view(np.uint8).reshape(len(attrs[k]), -1)
                for k in sorted(attrs) if k != 'TEXCOORD_0']
        key = np.concatenate(cols, 1)
        _, cls = np.unique(key, axis=0, return_inverse=True)
        cls = cls.reshape(-1)
        corner_cls = cls[flat]
    else:
        corner_cls = flat
    _, first, inv = np.unique(corner_cls, return_index=True, return_inverse=True)
    inv = inv.reshape(-1)
    order = np.argsort(first)                # classes numbered by first use in the corner list
    rank = np.empty_like(order)
    rank[order] = np.arange(len(order))
    src = flat[first[order]]                 # representative source vertex per new vertex
    new = {'attributes': {}, 'indices': None}
    for name, ai in pr['attributes'].items():
        new['attributes'][name] = new_accessor(g, ai, attrs[name][src])
    new['indices'] = new_accessor(g, pr['indices'], rank[inv])
    if 'mode' in pr:
        new['mode'] = pr['mode']
    return new, len(src)


def head_name(name, mesh):
    return mesh + 'Head' + name[len(mesh):] if name.startswith(mesh + '_') else name + '_Head'


class Materials:
    """Head copies of materials, their textures and images (placeholders, resized)."""

    def __init__(self, g, mesh):
        self.g, self.mesh = g, mesh
        self.mat = {}
        self.tex = {}

    def image_copy(self, image, scale, cap):
        from PIL import Image
        g = self.g
        img = g.image(image)
        w, h = img.size
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
        if max(nw, nh) > cap:
            k = cap / max(nw, nh)
            nw, nh = max(1, int(round(nw * k))), max(1, int(round(nh * k)))
        if (nw, nh) != (w, h):
            img = img.resize((nw, nh), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, 'PNG')
        old = g.doc['images'][image]
        g.doc['images'].append({'name': old.get('name', f'image{image}') + '_head', 'mimeType': 'image/png',
                                'bufferView': old['bufferView']})
        ii = len(g.doc['images']) - 1
        g.set_image(ii, buf.getvalue())
        return ii

    def texture(self, ti, scale, cap):
        key = (ti, scale, cap)
        if key not in self.tex:
            t = copy.deepcopy(self.g.doc['textures'][ti])
            t['source'] = self.image_copy(t['source'], scale, cap)
            self.g.doc['textures'].append(t)
            self.tex[key] = len(self.g.doc['textures']) - 1
        return self.tex[key]

    def head(self, mi, scale=1.0, cap=1024):
        key = (mi, scale, cap)
        if key in self.mat:
            return self.mat[key]
        m = copy.deepcopy(self.g.doc['materials'][mi])
        m['name'] = head_name(m.get('name', f'material{mi}'), self.mesh)
        pbr = m.get('pbrMetallicRoughness', {})
        for slot in ('baseColorTexture', 'metallicRoughnessTexture'):
            if slot in pbr:
                pbr[slot]['index'] = self.texture(pbr[slot]['index'], scale, cap)
        for slot in ('normalTexture', 'emissiveTexture', 'occlusionTexture'):
            if slot in m:
                m[slot]['index'] = self.texture(m[slot]['index'], scale, cap)
        ex = m.get('extras', {})
        for slot in ('openyamm_region_mask', 'openyamm_burn_map', 'openyamm_specular_mask_map'):
            if isinstance(ex.get(slot), dict) and 'index' in ex[slot]:
                ex[slot]['index'] = self.texture(ex[slot]['index'], scale, cap)
        self.g.doc['materials'].append(m)
        self.mat[key] = len(self.g.doc['materials']) - 1
        return self.mat[key]


def variant_mappings(pr):
    return pr.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])


def set_materials(new, pr, convert):
    new['material'] = convert(pr['material'])
    maps = variant_mappings(pr)
    if maps:
        new['extensions'] = {'KHR_materials_variants': {'mappings': [
            {**{k: v for k, v in mp.items() if k != 'material'}, 'material': convert(mp['material'])} for mp in maps]}}


def classify_lod(TT, p0, f0, head0, p1, f1, weld_pos):
    """Head flag per LOD face: its nearest LOD0 face (same side), then LOD pieces >= 90 % one way go whole."""
    n0 = np.cross(p0[f0[:, 1]] - p0[f0[:, 0]], p0[f0[:, 2]] - p0[f0[:, 0]])
    n0 /= np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-12)
    cen = p1[f1].mean(1)
    n1 = np.cross(p1[f1[:, 1]] - p1[f1[:, 0]], p1[f1[:, 2]] - p1[f1[:, 0]])
    area = np.linalg.norm(n1, axis=1) / 2
    n1 /= np.maximum(np.linalg.norm(n1, axis=1, keepdims=True), 1e-12)
    K = min(24, len(f0))
    _, cand = cKDTree(p0[f0].mean(1)).query(cen, k=K)
    dist, _ = TT.closest_on_triangles(cen, p0[f0[cand, 0]], p0[f0[cand, 1]], p0[f0[cand, 2]])
    cost = dist + np.where((n0[cand] * n1[:, None]).sum(-1) < 0.0, 1e3, 0.0)
    host = cand[np.arange(len(f1)), np.argmin(cost, 1)]
    flag = head0[host].copy()
    # LOD pieces (positions welded at 0.01 mm)
    _, weld = np.unique(np.round(p1, 5), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    wt = weld[f1]
    nv = int(weld.max()) + 1
    rows = np.concatenate([wt[:, 0], wt[:, 1], wt[:, 2]])
    cols = np.concatenate([wt[:, 1], wt[:, 2], wt[:, 0]])
    _, lab = connected_components(sparse.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
    tl = lab[wt[:, 0]]
    whole = 0
    for p in np.unique(tl):
        m = tl == p
        share = area[m & flag].sum() / max(area[m].sum(), 1e-18)
        if share >= 0.9 and not flag[m].all():
            flag[m] = True
            whole += 1
        elif share <= 0.1 and flag[m].any():
            flag[m] = False
            whole += 1
    return flag, whole


def split(family, src, dst):
    P = project(family)
    Glb, TT = load_tools(P)
    d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
    head0, report, cfg = head_selection(family, d)
    tex = json.loads((P / 'texpass.json').read_text())
    mesh_name = tex['layout_meshes'][0]
    g = Glb(src)
    doc = g.doc
    hits = [i for i, m in enumerate(doc['meshes']) if m.get('name') == mesh_name]
    assert len(hits) == 1, (mesh_name, hits)
    mi0 = hits[0]
    mesh0 = doc['meshes'][mi0]
    assert len(mesh0['primitives']) == 1, f'{mesh_name} has {len(mesh0["primitives"])} primitives: already split?'
    pr0 = mesh0['primitives'][0]
    c0 = corners(g, pr0)
    assert c0.shape == d['pos'][d['tri']].shape and np.allclose(c0, d['pos'][d['tri']], atol=1e-6), \
        'LOD0 triangles differ from work/lod0_before.npz (the dump the head selection is made on)'
    used = {}
    for m in doc['meshes']:
        for pr in m['primitives']:
            for ai in list(pr['attributes'].values()) + [pr['indices']]:
                assert ai not in used, ('shared accessor', m['name'], used.get(ai))
                used[ai] = m['name']

    mats = Materials(g, mesh_name)
    lod0_mats = {pr0['material']} | {mp['material'] for mp in variant_mappings(pr0)}
    extras = mesh0.get('extras', {})
    lods, shadows = extras.get('openyamm_lods', []), extras.get('openyamm_shadow_lods', [])
    p0 = d['pos']
    f0 = d['tri']
    out = {'family': family, 'selection': report, 'seam': seam_report(d, head0), 'meshes': {}}

    flags = {mi0: head0}
    for level, lm in enumerate(lods, start=1):
        pr = doc['meshes'][lm]['primitives']
        assert len(pr) == 1, (doc['meshes'][lm]['name'], 'already split?')
        p1 = g.accessor(pr[0]['attributes']['POSITION']).astype(np.float64)
        f1 = g.accessor(pr[0]['indices']).reshape(-1, 3).astype(np.int64)
        flags[lm], whole = classify_lod(TT, p0, f0, head0, p1, f1, None)
        out['meshes'][doc['meshes'][lm]['name'] + ' pieces made whole'] = whole

    for level, mi in enumerate([mi0] + list(lods)):
        mesh = doc['meshes'][mi]
        pr = mesh['primitives'][0]
        flag = flags[mi]
        body_mat = pr['material']
        if body_mat in lod0_mats:
            convert = mats.head
        else:
            # own far-LOD maps: head copies at half the body far size
            def convert(m):
                return mats.head(m, 0.5, 4096)
        newp, nv = head_primitive(g, pr, np.nonzero(flag)[0], weld=(level == 0))
        set_materials(newp, pr, convert)
        compact(g, pr, np.nonzero(~flag)[0])
        mesh['primitives'].append(newp)
        out['meshes'][mesh['name']] = {'body_tris': int((~flag).sum()), 'head_tris': int(flag.sum()),
                                       'head_vertices': int(nv), 'head_material': doc['materials'][newp['material']]['name']}
        if level < len(shadows):
            sm = doc['meshes'][shadows[level]]
            assert len(sm['primitives']) == 1, (sm['name'], 'already split?')
            spr = sm['primitives'][0]
            sidx = g.accessor(spr['indices']).reshape(-1, 3)
            assert len(sidx) == len(flag), (sm['name'], 'shadow and colour face counts differ')
            g.set_accessor(spr['indices'], np.concatenate([sidx[~flag], sidx[flag]]).reshape(-1))
            out['meshes'][sm['name']] = 'faces reordered: body, then head'
    g.save(dst)
    print(json.dumps(out))
    print('WROTE', dst)


def plot(family, out, ymin=None):
    from PIL import Image, ImageDraw
    P = project(family)
    d = np.load(P / 'work' / 'lod0_before.npz', allow_pickle=True)
    head, report, _ = head_selection(family, d)
    tri, pos = d['tri'], d['pos']
    cen = pos[tri].mean(1)
    if ymin is None:
        ymin = float(cen[head, 1].min()) - 0.12
    T0 = np.nonzero(cen[:, 1] > ymin)[0]
    views = (('front', 0, 2, 1, 1), ('left (+x)', 2, 0, -1, 1), ('back', 0, 2, -1, -1), ('right (-x)', 2, 0, 1, -1))
    SZ = 560
    sheet = Image.new('RGB', (SZ * 4, SZ + 24), (40, 40, 40))
    dr = ImageDraw.Draw(sheet)
    lo, hi = pos[tri[T0]].reshape(-1, 3).min(0), pos[tri[T0]].reshape(-1, 3).max(0)
    span = float((hi - lo).max()) * 1.08
    mid = (lo + hi) / 2
    for k, (label, h, dep, hs, ds) in enumerate(views):
        for t in T0[np.argsort(ds * cen[T0, dep])]:
            q = pos[tri[t]]
            pts = [(k * SZ + SZ / 2 + x / span * SZ, 24 + SZ / 2 - y / span * SZ)
                   for x, y in zip((q[:, h] - mid[h]) * hs, q[:, 1] - mid[1])]
            dr.polygon(pts, fill=(240, 150, 40) if head[t] else (60, 110, 200), outline=(0, 0, 0))
        dr.text((k * SZ + 8, 28), label, fill=(255, 255, 255))
    dr.text((8, 4), f'{family} head split: head {report["head_tris"]} of {report["lod0_tris"]} LOD0 tris, '
                    f'parts {list(report["parts"])}, weight parts {report["weight_parts"]}; y > {ymin:.2f}',
            fill=(255, 255, 255))
    sheet.save(out)
    print('WROTE', out)


def main():
    family = sys.argv[1]
    if sys.argv[2] == '--plot':
        plot(family, sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else None)
    elif sys.argv[2] == '--report':
        d = np.load(project(family) / 'work' / 'lod0_before.npz', allow_pickle=True)
        head, report, _ = head_selection(family, d)
        report['seam'] = seam_report(d, head)
        print(json.dumps(report))
    else:
        split(family, sys.argv[2], sys.argv[3])


if __name__ == '__main__':
    main()
