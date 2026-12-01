#!/usr/bin/env python3
"""Before/after sheet: per pose row, each view drawn for the installed model and the candidate side by side (same
camera, same skin, attachments included), with remake_c scene_lib's textured orthographic raster.

    pair_sheet.py <before.glb> <after.glb> <out.png> --skin S [--attach glb@node ...] [--poses Standing:0,Walk2:%50]
                  [--views front,three,back] [--size 300] [--focus node:radius] [--lod N]

--lod N draws colour LOD N (mesh extras openyamm_lods) instead of LOD0."""
import argparse

import numpy as np
from PIL import Image, ImageDraw

import cape_lib as cl
sl = cl.sl
from tier_textures import linear_to_srgb  # noqa: E402 (path set by scene_lib)


def static_lod(path, matrix, variant, lod):
    """sl.static_mesh for colour LOD `lod` of an attachment (mesh extras openyamm_lods)"""
    if not lod:
        return sl.static_mesh(path, matrix, variant)
    from xeen_tiers import read
    doc, binary = read(path)
    node = next(n for n in doc['nodes'] if n.get('mesh') == 0)
    lods = doc['meshes'][0].get('extras', {}).get('openyamm_lods', [])
    if not lods:
        return sl.static_mesh(path, matrix, variant)
    mi = lods[min(lod, len(lods)) - 1]
    m = matrix @ sl.node_local(node)
    pt = sl.pt
    names = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    vindex = names.index(variant) if variant in names else -1
    cache = {}
    tris, nors, uvs, textures = [], [], [], []
    for prim in doc['meshes'][mi]['primitives']:
        a = prim['attributes']
        pos = pt.accessor(doc, binary, a['POSITION']).astype(float)
        nor = pt.accessor(doc, binary, a['NORMAL']).astype(float)
        uv = pt.accessor(doc, binary, a['TEXCOORD_0']).astype(float)
        idx = pt.accessor(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
        tris.append((pos @ m[:3, :3].T + m[:3, 3])[idx]); nors.append((nor @ m[:3, :3].T)[idx]); uvs.append(uv[idx])
        textures.append(pt.material_texels(doc, binary, doc['materials'][pt.variant_material(doc, prim, vindex)], cache, False))
    return tris, nors, uvs, textures


def parts_at(model, worlds, skin, attach, lod, cache, att_lod=0, body=True):
    mesh = 0
    if lod:
        bi = model.body_node()
        mesh = model.doc['meshes'][model.nodes[bi]['mesh']]['extras']['openyamm_lods'][lod - 1]
    parts = []
    if body:
        p = model.skinned_mesh(worlds, mesh_index=mesh, variant=skin, cache=cache)
        parts.append((p[0], p[1], p[2], p[4]))
    for spec in attach:
        glb, rest = spec.split('@')
        node, _, sk = rest.partition('#')
        parts.append(static_lod(glb, worlds[model.by_name[node]], sk or skin, att_lod))
    return parts


def view_rot(view, yaw=0.0):
    """the rotation render_parts + preview_tiers.render apply for a view"""
    a = yaw
    r = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    v = view
    if view == 'top':
        r = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float) @ r; v = 'front'
    elif view == 'three':
        b = np.radians(35)
        r = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]) @ r; v = 'front'
    rot = {'front': 0, 'left': 90, 'back': 180, 'right': 270}[v]
    g = np.radians(rot)
    r2 = np.array([[np.cos(g), 0, np.sin(g)], [0, 1, 0], [-np.sin(g), 0, np.cos(g)]])
    return r2 @ r


def crop_box(parts, view, size, centre, rad, yaw=0.0):
    """pixel box of a sphere (centre, rad) in render_parts' framing (fits the drawn triangles' bounds)"""
    r = view_rot(view, yaw)
    pts = np.concatenate([t.reshape(-1, 3) for tris, _, _, _ in parts for t in tris]) @ r.T
    lo, hi = pts.min(0), pts.max(0)
    scale = (size - 8) / max(hi[0] - lo[0], hi[1] - lo[1])
    c = r @ centre
    x = (c[0] - (lo[0] + hi[0]) / 2) * scale + size / 2
    y = size / 2 - (c[1] - (lo[1] + hi[1]) / 2) * scale
    h = rad * scale
    return int(x - h), int(y - h), int(x + h), int(y + h)


def focus(parts, centre, rad):
    out = []
    for tris, nors, uvs, tex in parts:
        keep = [np.linalg.norm(t.mean(1) - centre, axis=1) < rad for t in tris]
        out.append(([x[k] for x, k in zip(tris, keep)], [x[k] for x, k in zip(nors, keep)],
                    [x[k] for x, k in zip(uvs, keep)], tex))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('before'); ap.add_argument('after'); ap.add_argument('out')
    ap.add_argument('--skin'); ap.add_argument('--attach', action='append', default=[])
    ap.add_argument('--attach-after', action='append', default=None, help='the candidate\'s attachments (default: --attach)')
    ap.add_argument('--att-lod', type=int, default=0, help='draw the attachments at this colour LOD')
    ap.add_argument('--no-body', action='store_true', help='attachments only (close-ups of a helm or shield)')
    ap.add_argument('--poses', default='Standing:0'); ap.add_argument('--views', default='front,three,back')
    ap.add_argument('--size', type=int, default=300); ap.add_argument('--focus'); ap.add_argument('--lod', type=int, default=0)
    ap.add_argument('--yaw', type=float, default=0.0)
    ap.add_argument('--crop', help='node:radius - render the whole model at 3x and crop a square round the node '
                    '(a close-up without --focus\'s cut, which drops whole triangles and draws a jagged edge where '
                    'the candidate\'s triangles are larger)')
    a = ap.parse_args()
    models = [sl.Model(a.before), sl.Model(a.after)]
    poses = a.poses.split(','); views = a.views.split(','); s = a.size
    W = s * 2 * len(views) + 6 * (len(views) - 1)
    sheet = Image.new('RGB', (W, (s + 16) * len(poses) + 14), (92, 92, 98))
    d = ImageDraw.Draw(sheet)
    d.text((4, 1), 'left of each pair: installed  |  right: candidate  (%s)' % a.after.split('/')[-1], fill=(255, 255, 180))
    caches = [{}, {}]
    for pi, pose in enumerate(poses):
        clip, time = None, 0.0
        if pose != 'bind':
            clip, t = pose.split(':')
            time = models[0].clip_length(clip) * float(t[1:]) / 100.0 if t.startswith('%') else float(t)
        y0 = 14 + pi * (s + 16)
        d.text((4, y0 + 1), '%s %.2fs  skin %s  %s%s%s' % (clip or 'bind', time, a.skin, ' '.join(views),
                                                           '  body LOD%d' % a.lod if a.lod else '',
                                                           '  attachments LOD%d' % a.att_lod if a.att_lod else ''),
               fill=(255, 255, 255))
        for mi, model in enumerate(models):
            worlds = model.worlds(clip, time)
            att = a.attach if mi == 0 or a.attach_after is None else a.attach_after
            parts = parts_at(model, worlds, a.skin, att, a.lod, caches[mi], a.att_lod, not a.no_body)
            bounds = None
            if a.focus:
                fnode, _, frad = a.focus.rpartition(':')
                parts = focus(parts, worlds[model.by_name[fnode]][:3, 3], float(frad))
            for vi, view in enumerate(views):
                if a.crop:
                    cnode, _, crad = a.crop.rpartition(':')
                    big = 3 * s
                    rgb, cov = sl.render_parts(parts, view, big, yaw_offset=a.yaw)
                    box = crop_box(parts, view, big, worlds[model.by_name[cnode]][:3, 3], float(crad), a.yaw)
                    img = Image.fromarray((np.clip(linear_to_srgb(rgb), 0, 1) * 255).astype(np.uint8))
                    cm = Image.fromarray((cov * 255).astype(np.uint8))
                    img = img.crop(box).resize((s, s), Image.LANCZOS)
                    cov = np.asarray(cm.crop(box).resize((s, s), Image.LANCZOS), float) / 255
                    sheet.paste(img, (vi * (2 * s + 6) + mi * s, y0 + 14), Image.fromarray((cov * 255).astype(np.uint8)))
                    continue
                rgb, cov = sl.render_parts(parts, view, s, yaw_offset=a.yaw)
                img = Image.fromarray((np.clip(linear_to_srgb(rgb), 0, 1) * 255).astype(np.uint8))
                x = vi * (2 * s + 6) + mi * s
                sheet.paste(img, (x, y0 + 14), Image.fromarray((cov * 255).astype(np.uint8)))
    sheet.save(a.out)
    print('WROTE', a.out)


if __name__ == '__main__':
    main()
