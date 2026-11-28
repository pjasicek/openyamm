#!/usr/bin/env python3
"""Glowing ichor parts, built on the finished Meshy bodies (export/<prop>.glb, glTF metres, +y up, front +z).

  surface <prop>   wells, fount, pool: a flat ichor sheet fitted inside the basin just above the Meshy fill (and the
                   fount's three falling streams, the well's hanging drop) appended to every LOD mesh as its own
                   primitive and material, with one KHR_materials_variants colour per ichor
                   (decorations.yml `variant:` picks one; the default is the prop's own colour) -> export/<prop>.glb
  cask             the cask's overlays in the body's asset space: export/hh_ichor_cask_full_<colour>.glb (a glowing
                   faceted membrane dome per colour) and export/hh_ichor_cask_split.glb (the torn, dark membrane
                   after drinking)

Textures are the neutral sets of ichor_textures.py: the colour lives in the material factors only.
The body export is first copied to work/<prop>/body.glb, so `surface` can be run again.
Usage: build_ichor.py surface <prop> | cask"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
SHARED = REPO / 'level_generation/creatures/claude_shared'
sys.path.append(str(next((SHARED / 'sparrow_venv/py/lib').glob('python*/site-packages'))))
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(REPO / 'tools'))
import shapely
from shapely.geometry import MultiLineString, Point
from texture_quality import accessor
from link_static_model_lods import read_glb, write_glb
from split_attachment import add_accessor, add_view

SOURCE = KIT / 'source'
EXPORT = KIT / 'export'
# Ichor colours (linear). The first eight are the stat colours of the casks; black is the dungeon pool's.
COLOURS = {
    'red': [1.0, 0.09, 0.05], 'crimson': [1.0, 0.03, 0.14], 'orange': [1.0, 0.30, 0.03], 'yellow': [1.0, 0.80, 0.14],
    'green': [0.42, 1.0, 0.10], 'blue': [0.10, 0.42, 1.0], 'violet': [0.60, 0.16, 1.0],
    'white': [1.0, 0.93, 0.88], 'black': [0.45, 0.08, 0.36],
}
VARIANTS = list(COLOURS)
DEFAULT = {'hh_ichor_well': 'crimson', 'hh_hive_fount': 'orange', 'hh_ichor_pool': 'black'}
TILE = 1.4          # metres per repeat of the ichor texture
LIFT = 0.018        # the sheet floats this far above the Meshy fill (1.4 game units)
BRIM = 0.04         # the ichor stands this far below the top of the basin wall (3.2 game units)


def triangles(doc, buf, mesh=0):
    """[N, 3, 8] corners: position, normal, uv of every primitive of a mesh."""
    parts = []
    for prim in doc['meshes'][mesh]['primitives']:
        attrs = prim['attributes']
        index = accessor(doc, buf, prim['indices']).astype(int).reshape(-1, 3)
        uv = accessor(doc, buf, attrs['TEXCOORD_0']) if 'TEXCOORD_0' in attrs else np.zeros((1, 2))
        rows = np.column_stack([accessor(doc, buf, attrs['POSITION']), accessor(doc, buf, attrs['NORMAL']),
                                uv if len(uv) > 1 else np.zeros((len(accessor(doc, buf, attrs['POSITION'])), 2))])
        parts.append(rows[index])
    return np.concatenate(parts)


def section(tris, height):
    """Polygons of the horizontal cut of the mesh at a height (x, z plane)."""
    y = tris[:, :, 1] - height
    segments = []
    for tri, d in zip(tris[(y.min(1) < 0) & (y.max(1) > 0)], y[(y.min(1) < 0) & (y.max(1) > 0)]):
        points = []
        for i in range(3):
            a, b = i, (i + 1) % 3
            if (d[a] < 0) != (d[b] < 0):
                t = d[a] / (d[a] - d[b])
                points.append(tri[a, [0, 2]] + t * (tri[b, [0, 2]] - tri[a, [0, 2]]))
        if len(points) == 2:
            segments.append(points)
    lines = MultiLineString(np.round(segments, 5).tolist())
    try:
        return shapely.build_area(lines)
    except shapely.errors.GEOSException:
        # Self-touching cuts (spouts, folds): node the lines first.
        return shapely.build_area(shapely.unary_union(lines))


def fill_height(tris, inner_radius):
    """Height of the Meshy model's flat fill: the largest area of upward faces inside the basin."""
    p = tris[:, :, :3]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(normal, axis=1) / 2
    up = normal[:, 1] / np.maximum(2 * area, 1e-12)
    centre = p.mean(1)
    radius = np.hypot(centre[:, 0], centre[:, 2])
    pick = (up > 0.97) & (radius < inner_radius)
    hist, edges = np.histogram(centre[pick, 1], bins=200, weights=area[pick])
    k = int(np.argmax(hist))
    level = centre[pick, 1][(centre[pick, 1] >= edges[k]) & (centre[pick, 1] <= edges[k + 1])]
    return float(np.median(level)), float(hist[k])


def settle(tris, shape, share=0.8):
    """The sheet's height: 80 % (by area) of the upward faces inside the basin lie below it, so the fill's bumps and the
    fount's sloping skirt sink under the ichor."""
    p = tris[:, :, :3]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    area = np.linalg.norm(normal, axis=1) / 2
    centre = p.mean(1)
    inside = shapely.contains_xy(shape.buffer(-0.05), centre[:, 0], centre[:, 2])
    inside &= normal[:, 1] > 0.8 * 2 * area
    order = np.argsort(centre[inside, 1])
    cumulative = np.cumsum(area[inside][order]) / area[inside].sum()
    return float(centre[inside, 1][order][np.searchsorted(cumulative, share)])


def brim(tris):
    """Top of the basin wall: the highest cut whose ring round the centre is nearly the widest any cut has (an
    inner ridge, such as the fount's skirt, closes smaller rings higher up)."""
    top = tris[:, :, 1].max()
    found = []
    for height in np.arange(0.9 * top, 0.0, -0.01):
        parts = [p for p in shapely.get_parts(section(tris, height)) if p.area > 1e-4]
        holes = [shapely.Polygon(r) for p in parts for r in p.interiors if shapely.Polygon(r).contains(Point(0, 0))]
        if holes:
            found.append((float(height), max(holes, key=lambda h: h.area)))
    if not found:
        raise ValueError('no closed basin wall')
    widest = max(h.area for _, h in found)
    return next((height, hole) for height, hole in found if hole.area >= 0.85 * widest)


def basin(tris, height):
    """The ichor's outline: the hole of the rim's cut that holds the centre, minus whatever stands in it."""
    area = section(tris, height)
    parts = list(shapely.get_parts(area))
    holes = [shapely.Polygon(ring) for part in parts for ring in part.interiors]
    holder = max((h for h in holes if h.contains(Point(0, 0))), key=lambda h: h.area)
    shape = holder
    for part in parts:
        if holder.contains(part.representative_point()) and part.area < holder.area * 0.6:
            shape = shape.difference(shapely.Polygon(part.exterior))
    return shape


def sheet(shape, height, step=0.12):
    """Triangulated flat sheet: boundary densified plus an inner grid, kept inside the outline."""
    shape = shape.buffer(0.03, join_style='mitre')   # tuck the edge under the wall
    boundary = shapely.segmentize(shape.boundary, step / 2)
    points = [np.asarray(g.coords) for g in shapely.get_parts(boundary)]
    lo, hi = np.asarray(shape.bounds[:2]), np.asarray(shape.bounds[2:])
    gx, gz = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step))
    grid = np.column_stack([gx.ravel(), gz.ravel()])
    inner = shapely.contains_xy(shape.buffer(-step * 0.4), grid[:, 0], grid[:, 1])
    cloud = np.concatenate(points + [grid[inner]])
    tri = shapely.delaunay_triangles(shapely.MultiPoint(cloud))
    corners = []
    for poly in shapely.get_parts(tri):
        xy = np.asarray(poly.exterior.coords)[:3]
        if shape.contains(shapely.Polygon(xy).representative_point()):
            corners.append(xy)
    xy = np.asarray(corners)
    out = np.zeros((len(xy), 3, 8))
    out[:, :, 0], out[:, :, 2], out[:, :, 1] = xy[:, :, 0], xy[:, :, 1], height
    out[:, :, 4] = 1
    out[:, :, 6], out[:, :, 7] = xy[:, :, 0] / TILE, xy[:, :, 1] / TILE
    cross = np.cross(out[:, 1, :3] - out[:, 0, :3], out[:, 2, :3] - out[:, 0, :3])
    out[cross[:, 1] < 0] = out[cross[:, 1] < 0][:, ::-1]
    return out


def drape(sheet_tris, tris, ceiling, film=0.025):
    """Lift the sheet where the body's floor rises above it (the fount's sloping skirt): a film `film` over the
    highest upward surface below `ceiling` at each sheet vertex."""
    p = tris[:, :, :3]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    floor = p[normal[:, 1] > 0.25 * np.linalg.norm(normal, axis=1)]
    a, b, c = floor[:, 0], floor[:, 1], floor[:, 2]
    flat = sheet_tris.reshape(-1, 8)
    keys, inverse = np.unique(np.round(flat[:, [0, 2]], 6), axis=0, return_inverse=True)
    lifted = np.full(len(keys), -np.inf)
    for start in range(0, len(keys), 400):
        q = keys[start:start + 400]
        v0 = (b - a)[None, :, [0, 2]]
        v1 = (c - a)[None, :, [0, 2]]
        v2 = q[:, None, :] - a[None, :, [0, 2]]
        d00 = (v0 * v0).sum(-1); d01 = (v0 * v1).sum(-1); d11 = (v1 * v1).sum(-1)
        d20 = (v2 * v0).sum(-1); d21 = (v2 * v1).sum(-1)
        den = d00 * d11 - d01 * d01
        den = np.where(np.abs(den) < 1e-12, 1e-12, den)
        v = (d11 * d20 - d01 * d21) / den
        w = (d00 * d21 - d01 * d20) / den
        u = 1 - v - w
        inside = (u >= -1e-4) & (v >= -1e-4) & (w >= -1e-4)
        y = u * a[None, :, 1] + v * b[None, :, 1] + w * c[None, :, 1]
        y = np.where(inside & (y < ceiling), y, -np.inf)
        lifted[start:start + 400] = y.max(1)
    flat[:, 1] = np.maximum(flat[:, 1], lifted[inverse] + film)
    out = flat.reshape(sheet_tris.shape)
    # Normals of the draped film follow its faces.
    pos = out[:, :, :3]
    n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    out[:, :, 3:6] = n[:, None, :]
    return smooth_normals(out)


def tube(path, radius, sides=8, tile=0.6):
    """A tube along a polyline (points [K,3]), radius per point; v runs along the path (metres / tile)."""
    path = np.asarray(path, float)
    radius = np.broadcast_to(np.asarray(radius, float), len(path))
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    side = np.cross(tangent, [0, 1, 0])
    side[np.linalg.norm(side, axis=1) < 1e-6] = [1, 0, 0]
    side /= np.linalg.norm(side, axis=1, keepdims=True)
    up = np.cross(side, tangent)
    length = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    angles = np.linspace(0, 2 * np.pi, sides + 1)
    ring = []
    for k in range(len(path)):
        normals = np.cos(angles)[:, None] * side[k] + np.sin(angles)[:, None] * up[k]
        uv = np.column_stack([angles / (2 * np.pi), np.full(sides + 1, length[k] / tile)])
        ring.append(np.column_stack([path[k] + radius[k] * normals, normals, uv]))
    ring = np.asarray(ring)
    faces = []
    for k in range(len(path) - 1):
        for i in range(sides):
            a, b, c, d = ring[k, i], ring[k, i + 1], ring[k + 1, i + 1], ring[k + 1, i]
            faces += [[a, c, b], [a, d, c]]
    return np.asarray(faces)


def drop(tip, radius):
    """A hanging teardrop under a point."""
    t = np.linspace(0, 1, 9)
    profile = np.sin(np.pi * t) ** 0.8 * radius * (0.35 + 0.65 * t)
    path = np.column_stack([np.full_like(t, tip[0]), tip[1] - t * radius * 3.2, np.full_like(t, tip[2])])
    return tube(path, np.maximum(profile, 1e-4), sides=8, tile=0.2)


def image_texture(doc, buf, path, sampler=0):
    view = add_view(doc, buf, path.read_bytes())
    doc['images'].append({'name': path.stem, 'mimeType': 'image/png', 'bufferView': view})
    doc['textures'].append({'source': len(doc['images']) - 1, 'sampler': sampler})
    return len(doc['textures']) - 1


def ichor_materials(doc, buf, kind, strength, scroll, pulse=None, double=False):
    """One material per colour on the shared neutral textures of `kind` (ichor, stream or membrane)."""
    doc.setdefault('samplers', []).append({'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497})
    sampler = len(doc['samplers']) - 1
    textures = {key: image_texture(doc, buf, SOURCE / f'{kind}_{key}.png', sampler)
                for key in ('base', 'emissive', 'normal')}
    first = len(doc['materials'])
    for name, colour in COLOURS.items():
        colour = np.asarray(colour)
        dark = name == 'black'
        # The liquid is dark where it does not glow: the glow, not a lit pale surface, gives its colour.
        base = (np.array([0.05, 0.03, 0.04]) if dark else colour * (0.6 if kind == 'membrane' else 0.22)).tolist()
        material = {
            'name': f'Ichor {kind} {name}',
            'pbrMetallicRoughness': {'baseColorTexture': {'index': textures['base']}, 'baseColorFactor': base + [1],
                                     'metallicFactor': 0.0, 'roughnessFactor': 0.18 if dark else 0.45},
            'normalTexture': {'index': textures['normal'], 'scale': 0.6},
            'emissiveTexture': {'index': textures['emissive']},
            'emissiveFactor': colour.tolist(),
            'extensions': {'KHR_materials_emissive_strength': {
                'emissiveStrength': round(strength * (0.6 if dark else 1.0), 3)}},
            'extras': {'openyamm_uv_scroll': scroll},
            'doubleSided': double,
        }
        if pulse:
            material['extras']['openyamm_pulse'] = pulse
        doc['materials'].append(material)
    used = set(doc.get('extensionsUsed', []))
    used.add('KHR_materials_emissive_strength')
    doc['extensionsUsed'] = sorted(used)
    return first


def primitive(doc, buf, tris, material):
    rows = tris.reshape(-1, 8).astype(np.float32)
    rows[:, 3:6] /= np.maximum(1e-8, np.linalg.norm(rows[:, 3:6], axis=1, keepdims=True))
    unique, index = np.unique(rows, axis=0, return_inverse=True)
    return {'attributes': {'POSITION': add_accessor(doc, buf, unique[:, :3], 5126, 'VEC3', 34962),
                           'NORMAL': add_accessor(doc, buf, unique[:, 3:6], 5126, 'VEC3', 34962),
                           'TEXCOORD_0': add_accessor(doc, buf, unique[:, 6:], 5126, 'VEC2', 34962)},
            'indices': add_accessor(doc, buf, index.reshape(-1).astype(np.uint32), 5125, 'SCALAR', 34963),
            'material': material}


def with_variants(prim, first, default):
    prim = dict(prim)
    prim['material'] = first + VARIANTS.index(default)
    prim['extensions'] = {'KHR_materials_variants': {'mappings': [
        {'material': first + i, 'variants': [i]} for i in range(len(VARIANTS))]}}
    return prim


def spouts(tris, fill, count=3):
    """Mouths of the fount's horn spouts: the points that stand furthest out of the cone's own profile, by angle."""
    p = tris[:, :, :3].reshape(-1, 3)
    r = np.hypot(p[:, 0], p[:, 2])
    top = p[:, 1].max()
    cone = (r < 0.45 * r.max()) & (p[:, 1] > fill + 0.15 * (top - fill)) & (p[:, 1] < fill + 0.8 * (top - fill))
    q, rq = p[cone], r[cone]
    edges = np.linspace(q[:, 1].min(), q[:, 1].max(), 25)
    level = np.clip(np.digitize(q[:, 1], edges) - 1, 0, 23)
    profile = np.array([np.percentile(rq[level == k], 50) if np.any(level == k) else 0 for k in range(24)])
    excess = rq - profile[level]
    theta = np.arctan2(q[:, 0], q[:, 2])
    which = np.clip(np.digitize(theta, np.linspace(-np.pi, np.pi, 73)) - 1, 0, 71)
    best = np.full(72, -1.0)
    point = np.zeros((72, 3))
    for b, e, x in zip(which, excess, q):
        if e > best[b]:
            best[b], point[b] = e, x
    found = []
    front = np.abs(np.linspace(-180, 180, 73)[:72] + 2.5) <= 95     # the spouts face the front and the sides
    for b in np.argsort(-np.where(front, best, -1)):
        if all(min(abs(b - c), 72 - abs(b - c)) > 8 for c in found):
            found.append(b)
        if len(found) == count:
            break
    return [point[b] for b in found], [best[b] for b in found], float(np.median(best))


def stream_path(mouth, fill, samples=14):
    """Ichor leaving a spout: a short arc outward that falls to the sheet."""
    out = np.array([mouth[0], 0, mouth[2]])
    out /= np.linalg.norm(out)
    drop_height = mouth[1] - fill
    t = np.linspace(0, 1, samples)
    reach = 0.18 + 0.12 * drop_height
    x = mouth[0] + out[0] * reach * np.sqrt(t)
    z = mouth[2] + out[2] * reach * np.sqrt(t)
    y = mouth[1] - drop_height * t ** 1.6 - 0.01
    return np.column_stack([x, y, z])


def surface(name):
    body_copy = KIT / 'work' / name / 'body.glb'
    if not body_copy.exists():
        shutil.copy2(EXPORT / f'{name}.glb', body_copy)
    doc, buf = read_glb(body_copy)
    tris = triangles(doc, buf, 0)
    extent = np.hypot(tris[:, :, 0], tris[:, :, 2]).max()
    level = json.loads((KIT / 'props.json').read_text())[name].get('ichor_level_m')
    if level:
        # Set by hand where the basin's rings do not give the wall top (the well's bowl tapers inside its rim).
        fill, wall = level, level
        holes = [shapely.Polygon(r) for p in shapely.get_parts(section(tris, level)) for r in p.interiors]
        outline = max((h for h in holes if h.contains(Point(0, 0))), key=lambda h: h.area)
    else:
        wall, outline = brim(tris)
        fill = wall - BRIM
    # Whatever stands in the pool (the fount's cone) is cut out where it rises 35 cm above the ichor; below that the
    # ichor runs over it as a draped film.
    shape = outline
    for part in shapely.get_parts(section(tris, fill + 0.35)):
        if outline.contains(part.representative_point()) and part.area < 0.6 * outline.area:
            shape = shape.difference(shapely.Polygon(part.exterior))
    print(name, 'wall top', round(wall, 3), 'ichor level', round(fill, 3), 'sheet area', round(shape.area, 3),
          'extent', round(extent, 3))
    # One set of ichor parts per LOD: the sheet's grid and the streams' sides coarsen with distance.
    # A flat sheet needs no inner grid to speak of; the fount's film needs one to follow the skirt.
    steps = [0.16, 0.25, 0.36, 0.5] if name == 'hh_hive_fount' else [0.3, 0.45, 0.6, 0.8]
    sides = [8, 6, 5, 4]
    lods = [0] + doc['meshes'][0].get('extras', {}).get('openyamm_lods', [])
    report = {'wall_top_m': round(wall, 4), 'ichor_level_m': round(fill, 4), 'sheet_m2': round(shape.area, 3)}
    levels = []
    for level in range(len(lods)):
        parts = {'sheet': drape(sheet(shape, fill, steps[level]), tris, fill + 0.4)}
        if name == 'hh_hive_fount':
            mouths, reach, median = spouts(tris, fill)
            inward = [m - np.array([m[0], 0, m[2]]) / np.hypot(m[0], m[2]) * 0.05 - [0, 0.09, 0] for m in mouths]
            parts['streams'] = np.concatenate([tube(stream_path(m, fill, 14 - 3 * level), np.linspace(0.12, 0.16, 14 - 3 * level),
                                                    sides=sides[level], tile=0.5) for m in inward])
            report['spouts'] = [np.round(m, 3).tolist() for m in mouths]
        if name == 'hh_ichor_well' and level < 2:
            p = tris[:, :, :3].reshape(-1, 3)
            near = (np.hypot(p[:, 0], p[:, 2]) < 0.15 * extent) & (p[:, 1] > fill + 0.5)
            tip = p[near][np.argmin(p[near, 1])]
            parts['drop'] = drop(tip + [0, 0.005, 0], 0.035)
            report['fang_tip'] = np.round(tip, 3).tolist()
        levels.append(parts)
    sheet_first = ichor_materials(doc, buf, 'ichor', 2.4, [0.012, 0.007], pulse=[0.12, 3.2])
    stream_first = (ichor_materials(doc, buf, 'stream', 2.8, [0.0, -0.9])
                    if 'streams' in levels[0] or 'drop' in levels[0] else None)
    default = DEFAULT[name]
    for mesh, parts in zip(lods, levels):
        doc['meshes'][mesh]['primitives'].append(with_variants(primitive(doc, buf, parts['sheet'], 0), sheet_first, default))
        for key in ('streams', 'drop'):
            if key in parts:
                doc['meshes'][mesh]['primitives'].append(
                    with_variants(primitive(doc, buf, parts[key], 0), stream_first, default))
    doc['extensions'] = doc.get('extensions', {})
    doc['extensions']['KHR_materials_variants'] = {'variants': [{'name': v} for v in VARIANTS]}
    doc['extensionsUsed'] = sorted(set(doc.get('extensionsUsed', [])) | {'KHR_materials_variants'})
    write_glb(EXPORT / f'{name}.glb', doc, buf)
    report.update(triangles=[{k: len(v) for k, v in parts.items()} for parts in levels], default=default,
                  variants=VARIANTS)
    (KIT / 'work' / name / 'ichor.json').write_text(json.dumps(report, indent=1))
    print('ICHOR', name, report)


# --- cask membranes -------------------------------------------------------------------------------------------------

def dome_rings(radius, base, height, ridges=8, rings=5):
    """Faceted membrane dome: ridges at even angles, panels bulging between them, a point at the top."""
    out = []
    for j in range(rings + 1):
        s = j / rings
        row = []
        for i in range(2 * ridges + 1):
            theta = np.pi * i / ridges
            ridge = i % 2 == 0
            r = radius * (1 - s ** 1.15) * (1.0 if ridge else 0.93 + 0.1 * np.sin(np.pi * s))
            y = base + height * (s ** 0.85) + (0 if ridge else 0.03 * height * np.sin(np.pi * s))
            row.append([r * np.sin(theta), y, r * np.cos(theta)])
        out.append(row)
    return np.asarray(out)


def grid_faces(grid, uv_scale=1.0):
    """Triangles over a [rows, cols, 3] grid, normals from the faces, uv from the arc position."""
    rows, cols, _ = grid.shape
    faces = []
    for j in range(rows - 1):
        for i in range(cols - 1):
            a, b, c, d = grid[j, i], grid[j, i + 1], grid[j + 1, i + 1], grid[j + 1, i]
            for tri, uv in (([a, b, c], [(i, j), (i + 1, j), (i + 1, j + 1)]),
                            ([a, c, d], [(i, j), (i + 1, j + 1), (i, j + 1)])):
                tri = np.asarray(tri)
                n = np.cross(tri[1] - tri[0], tri[2] - tri[0])
                if np.linalg.norm(n) < 1e-10:
                    continue
                n /= np.linalg.norm(n)
                uvs = np.asarray(uv, float) / [cols - 1, rows - 1] * [1.5 * uv_scale, 0.7 * uv_scale]
                faces.append(np.column_stack([tri, np.repeat(n[None], 3, 0), uvs]))
    return np.asarray(faces)


def smooth_normals(faces):
    """Average the normals of corners that share a position (within a part)."""
    flat = faces.reshape(-1, 8)
    keys = np.round(flat[:, :3], 5)
    _, inverse = np.unique(keys, axis=0, return_inverse=True)
    summed = np.zeros((inverse.max() + 1, 3))
    np.add.at(summed, inverse, flat[:, 3:6])
    flat[:, 3:6] = summed[inverse] / np.maximum(np.linalg.norm(summed[inverse], axis=1, keepdims=True), 1e-9)
    return flat.reshape(faces.shape)


def cask_mouth():
    doc, buf = read_glb(EXPORT / 'hh_ichor_cask.glb')
    tris = triangles(doc, buf, 0)
    top = tris[:, :, 1].max()
    # Highest cut below the spike tips whose section still has a hole: the inner lip of the rim.
    for depth in np.arange(0.02, 0.35, 0.005):
        area = section(tris, top - depth)
        parts = [p for p in shapely.get_parts(area) if p.area > 0.01]
        holes = [shapely.Polygon(r) for p in parts for r in p.interiors if shapely.Polygon(r).contains(Point(0, 0))]
        if holes:
            hole = max(holes, key=lambda h: h.area)
            outer = max(parts, key=lambda p: p.area)
            return top - depth, float(np.sqrt(hole.area / np.pi)), float(np.sqrt(Polygon_area(outer) / np.pi)), top
    raise ValueError('no cask mouth found')


def Polygon_area(poly):
    return shapely.Polygon(poly.exterior).area


def cask():
    lip, inner, outer, top = cask_mouth()
    radius = outer * 1.03
    height = 0.85 * radius
    print('cask lip', round(lip, 3), 'inner r', round(inner, 3), 'outer r', round(outer, 3), 'top', round(top, 3))
    grid = dome_rings(radius, lip - 0.012, height)
    dome = smooth_normals(grid_faces(grid))
    for name, colour in COLOURS.items():
        if name in ('black', 'crimson'):     # the seven stat colours only
            continue
        doc = {'asset': {'version': '2.0', 'generator': 'OpenYAMM Hesper ichor cask'}, 'buffers': [{'byteLength': 0}],
               'bufferViews': [], 'accessors': [], 'images': [], 'textures': [], 'materials': [], 'samplers': [],
               'meshes': [], 'nodes': [{'name': f'hh_ichor_cask_full_{name}', 'mesh': 0}], 'scenes': [{'nodes': [0]}],
               'scene': 0}
        buf = bytearray()
        first = ichor_materials(doc, buf, 'membrane', 1.5, [0.0, 0.0], pulse=[0.18, 2.6])
        keep = first + VARIANTS.index(name)
        material = doc['materials'][keep]
        doc['materials'] = [material]
        doc['meshes'].append({'name': f'hh_ichor_cask_full_{name}', 'primitives': [primitive(doc, buf, dome, 0)]})
        material['extras'].pop('openyamm_uv_scroll')
        write_glb(EXPORT / f'hh_ichor_cask_full_{name}.glb', doc, buf)
    # Drunk: the dome torn along its ridges into petals, peeled outward and dried dark.
    rng = np.random.default_rng(7)
    petals = []
    ridges = (grid.shape[1] - 1) // 2
    for k in range(ridges):
        piece = grid[:, 2 * k:2 * k + 3].copy()
        keep_rows = int(rng.integers(3, 5))
        piece = piece[:keep_rows + 1]
        piece[-1] += rng.normal(0, 0.012, piece[-1].shape)
        hinge_a, hinge_b = piece[0, 0], piece[0, 2]
        axis = (hinge_b - hinge_a) / np.linalg.norm(hinge_b - hinge_a)
        angle = np.radians(rng.uniform(95, 130))
        for j in range(piece.shape[0]):
            for i in range(piece.shape[1]):
                v = piece[j, i] - hinge_a
                v = (v * np.cos(angle) + np.cross(axis, v) * np.sin(angle)
                     + axis * np.dot(axis, v) * (1 - np.cos(angle)))
                piece[j, i] = hinge_a + v * (1 - 0.08 * j)
        petals.append(grid_faces(piece))
    split = smooth_normals(np.concatenate(petals))
    # The dregs left in the cask: a dark sheet a little under the lip, catching a last glint.
    doc = {'asset': {'version': '2.0', 'generator': 'OpenYAMM Hesper ichor cask'}, 'buffers': [{'byteLength': 0}],
           'bufferViews': [], 'accessors': [], 'images': [], 'textures': [], 'materials': [], 'samplers': [],
           'meshes': [], 'nodes': [{'name': 'hh_ichor_cask_split', 'mesh': 0}], 'scenes': [{'nodes': [0]}], 'scene': 0}
    buf = bytearray()
    first = ichor_materials(doc, buf, 'membrane', 0.25, [0.0, 0.0], double=True)
    material = doc['materials'][first + VARIANTS.index('black')]
    material['name'] = 'Torn dry membrane'
    material['pbrMetallicRoughness']['baseColorFactor'] = [0.16, 0.035, 0.04, 1]
    material['pbrMetallicRoughness']['roughnessFactor'] = 0.55
    material['emissiveFactor'] = [0.25, 0.03, 0.02]
    material['extras'].pop('openyamm_uv_scroll')
    doc['materials'] = [material]
    doc['meshes'].append({'name': 'hh_ichor_cask_split', 'primitives': [primitive(doc, buf, split, 0)]})
    write_glb(EXPORT / 'hh_ichor_cask_split.glb', doc, buf)
    report = {'lip_m': round(lip, 4), 'inner_radius_m': round(inner, 4), 'outer_radius_m': round(outer, 4),
              'dome_radius_m': round(radius, 4), 'dome_top_m': round(lip - 0.012 + height, 4),
              'dome_triangles': len(dome), 'split_triangles': len(split)}
    (KIT / 'work' / 'hh_ichor_cask' / 'membrane.json').write_text(json.dumps(report, indent=1))
    print('CASK', report)


if __name__ == '__main__':
    if sys.argv[1] == 'surface':
        surface(sys.argv[2])
    elif sys.argv[1] == 'cask':
        cask()
    else:
        sys.exit(__doc__)
