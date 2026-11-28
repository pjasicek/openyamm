"""Fit a chest's two Meshy masters (closed shell, open liner) into a hollow body and its separately hinged lid.

After the Breach Cache of the slice-1 kit (../hh_kit_claude/scripts/build_breach_cache.py): the finished shell export
is cut at the seam plane, the liner's inside is fitted into both openings (the lid's lining is the same liner turned
over), a flat rim closes the cut between them, and the lid gets open/close clips about its rear seam edge.
Usage: build_chest.py <chest>   (hh_hoard_gizzard | hh_war_coffer; settings in CHESTS)"""
import json
import sys
from copy import deepcopy
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

KIT = Path(__file__).resolve().parents[1]
REPO = KIT.parents[2]
SHARED = REPO / 'level_generation/creatures/claude_shared'
sys.path.append(str(next((SHARED / 'sparrow_venv/py/lib').glob('python*/site-packages'))))
sys.path.insert(0, str(SHARED))
sys.path.insert(0, str(REPO / 'tools'))
import shapely
from shapely.geometry import MultiLineString
from texture_quality import accessor
from link_static_model_lods import read_glb, write_glb
from split_attachment import add_accessor, add_view
from cook_models import image_bytes
from chest_hinge import add_hinge

EXPORT = KIT / 'export'
# mouth: seam height (glTF y, metres, at the export's scale); depth: how deep each lining reaches below/above the seam;
# rim: colour of the flat ring where the cut shell meets the lining; angle, seconds: the lid's swing.
CHESTS = {
    'hh_hoard_gizzard': {'mouth': .515, 'body_depth': .34, 'lid_depth': .22, 'rim': [.20, .045, .04],
                         'angle': -80, 'seconds': .9},
    # The coffer's own Meshy liner came back as a nearly solid box with a 5 cm recess: it borrows the Gizzard's deep
    # flesh bowl, warped onto its rectangular opening.
    'hh_war_coffer': {'mouth': .755, 'body_depth': .40, 'lid_depth': .14, 'rim': [.16, .05, .06],
                      'angle': -75, 'seconds': .9, 'liner': 'hh_hoard_gizzard_liner'},
}
NAME = None


def mesh_triangles(model, level):
    doc, buf = model
    prim, = doc['meshes'][level]['primitives']
    points = np.column_stack([accessor(doc, buf, prim['attributes'][attr]) for attr in ('POSITION', 'NORMAL', 'TEXCOORD_0')])
    return points[accessor(doc, buf, prim['indices']).astype(int).reshape(-1, 3)]


def clip_mesh(triangles, height, upper):
    """Clip triangle corners, interpolating the painted UV and normal at the plane."""
    offsets = (triangles[:, :, 1] - height) * (1 if upper else -1)
    keeps = offsets >= 0
    pieces = [triangles[keeps.all(axis=1)]]
    cut, sections = [], []
    for tri, signs in zip(triangles[keeps.any(1) & ~keeps.all(1)], offsets[keeps.any(1) & ~keeps.all(1)]):
        poly, edge = [], []
        for i, end in enumerate(tri):
            start = tri[i - 1]
            a, b = signs[i - 1], signs[i]
            if (a >= 0) != (b >= 0):
                point = start + (end - start) * a / (a - b)
                point[1] = height
                poly.append(point)
                edge.append(point[[0, 2]])
            if b >= 0:
                poly.append(end)
        if len(edge) == 2:
            sections.append(edge)
        cut.extend([[poly[0], poly[k - 1], poly[k]] for k in range(2, len(poly))])
    if cut:
        pieces.append(np.asarray(cut))
    return np.concatenate(pieces), np.asarray(sections)


def section(segments):
    # Each UV seam has its own corner indices in glTF. Snap both copies to the same physical contour.
    lines = MultiLineString(np.round(segments, 5).tolist())
    try:
        area = shapely.build_area(lines)
    except shapely.errors.GEOSException:
        area = shapely.build_area(shapely.unary_union(lines))
    return area


def solid(area):
    # A Meshy shell may be hollow (an inner wall): its cut is closed over the whole outline.
    return shapely.union_all([shapely.Polygon(p.exterior) for p in shapely.get_parts(area) if p.area > 1e-5])


def primary(section_area):
    return max(shapely.get_parts(section_area), key=lambda p: p.area)


def level_bays(lods):
    # Meshy's source sits at the angle of the reference. Level its broad pressed floor before seating the rims.
    points = lods[0][:, :, :3]
    normals = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    lengths = np.linalg.norm(normals, axis=1)
    normal = np.array([0, 1., 0])
    for angle in (25, 12, 6):
        upward = normals * np.sign(normals[:, 1:2])
        flat = upward @ normal > np.cos(np.radians(angle)) * lengths
        normal = upward[flat].sum(axis=0)
        normal /= np.linalg.norm(normal)
    transform = Rotation.align_vectors([[0, 1, 0]], [normal])[0]
    horizontal = transform.apply(points.reshape(-1, 3))[:, [0, 2]]
    _, vectors = np.linalg.eigh(np.cov(horizontal.T))
    long = vectors[:, -1] * np.sign(vectors[0, -1])
    transform = Rotation.from_euler('y', np.arctan2(long[1], long[0])) * transform
    for mesh in lods:
        for offset in (0, 3):
            mesh[:, :, offset:offset+3] = transform.apply(mesh[:, :, offset:offset+3].reshape(-1, 3)).reshape(len(mesh), 3, 3)


def liner_inside(liner):
    """Remove the hidden outside wall and keep the two raised steel ribs in the bowl."""
    upper = liner[:, :, 1].max()
    height = np.ptp(liner[:, :, 1])
    for fraction in (.93, .90, .86, .82, .78):
        plane = upper - height * (1 - fraction)
        clipped, segments = clip_mesh(liner, plane, False)
        rings = section(segments)
        if not rings.is_empty and len(primary(rings).interiors):
            break
    else:
        raise ValueError('The cargo liner has no opening')
    # Above a given floor point only the highest painted surface faces into the well.
    tris = clipped[:, :, :3]
    normal = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    centres = tris.mean(axis=1)
    inward = np.sum(normal[:, [0, 2]] * centres[:, [0, 2]], axis=1) <= 0
    upward = normal[:, 1] >= 0.15 * np.linalg.norm(normal, axis=1)
    aperture_ring = max(primary(rings).interiors, key=lambda r: shapely.Polygon(r).area)
    hole = shapely.Polygon(aperture_ring)
    return clipped[upward | inward], hole, plane


def fit_liner(liner, mouth, cap, shell_section, depth):
    geom, aperture, rim_height = liner_inside(liner)
    bounds = np.array(aperture.bounds)
    basecentre = (bounds[:2] + bounds[2:]) / 2
    opening = primary(shell_section.buffer(-.055))
    target_bounds = np.asarray(opening.bounds)
    centre = (target_bounds[:2] + target_bounds[2:]) / 2
    target_size = target_bounds[2:] - target_bounds[:2]
    sx, sz = target_size / (bounds[2:] - bounds[:2])
    sy = depth / (rim_height - geom[:, :, 1].min())
    # Both liners use outward-wound triangles. Rotate the lid lining onto its back about its long axis.
    scale = np.array([sx, -sy if cap else sy, -sz if cap else sz])
    geom = geom.copy()
    geom[:, :, :3] -= [basecentre[0], rim_height, basecentre[1]]
    geom[:, :, :3] *= scale
    geom[:, :, :3] += [centre[0], mouth, centre[1]]
    geom[:, :, 3:6] /= scale
    geom[:, :, 3:6] /= np.maximum(1e-12, np.linalg.norm(geom[:, :, 3:6], axis=2, keepdims=True))
    points = (np.asarray(aperture.exterior.coords) - basecentre) * scale[[0, 2]] + centre
    # Seat the circular ends against the cut alloy, leaving the same narrow pressure gasket around the well.
    angles = np.linspace(-np.pi, np.pi, 721)
    tips = centre + 4 * np.stack([np.cos(angles), np.sin(angles)], axis=-1)
    rays = shapely.linestrings(np.stack([np.broadcast_to(centre, tips.shape), tips], axis=1))
    fitted = shapely.length(shapely.intersection(rays, opening))
    source = shapely.length(shapely.intersection(rays, shapely.Polygon(points)))
    def warp(xz):
        local = xz - centre
        theta = np.arctan2(local[..., 1], local[..., 0])
        return local * np.interp(theta, angles, fitted / source)[..., None]
    taper = 1 - (.10 if cap else .07) * np.abs(geom[:, :, 1] - mouth) / depth
    geom[:, :, [0, 2]] = centre + warp(geom[:, :, [0, 2]]) * taper[..., None]
    points = centre + warp(points)
    return geom, shapely.Polygon(points)


def rim_triangles(surface, aperture, height, cap):
    if not surface.covers(aperture):
        raise ValueError(f'Liner outside capsule by {aperture.difference(surface).area:.5f} m²')
    ring = surface.difference(aperture)
    corners = [np.asarray(poly.exterior.coords)[:3] for poly in
               shapely.get_parts(shapely.constrained_delaunay_triangles(ring))]
    flat = np.array(corners)
    tri = np.zeros((len(flat), 3, 8))
    tri[:, :, 0] = flat[:, :, 0]
    tri[:, :, 2] = flat[:, :, 1]
    tri[:, :, 1] = height
    tri[:, :, 4] = -1 if cap else 1
    cross = np.cross(tri[:, 1, :3] - tri[:, 0, :3], tri[:, 2, :3] - tri[:, 0, :3])
    swap = cross[:, 1] * tri[:, 0, 4] < 0
    tri[swap] = tri[swap, ::-1]
    return tri


def materials(models):
    doc = {'asset': {'version': '2.0', 'generator': 'OpenYAMM Hesper chest'}, 'buffers': [{'byteLength': 0}],
           'bufferViews': [], 'accessors': [], 'images': [], 'textures': [], 'materials': [], 'meshes': [],
           'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}],
           'extensionsUsed': ['KHR_materials_emissive_strength'], 'scenes': [{'nodes': [0]}], 'scene': 0}
    buf = bytearray()
    for source, binary in models:
        material = deepcopy(source['materials'][0])
        material.pop('emissiveTexture', None)
        material.pop('emissiveFactor', None)
        material.pop('extensions', None)
        texture_ids = {}
        pbr = material['pbrMetallicRoughness']
        for slot in (pbr.get('baseColorTexture'), pbr.get('metallicRoughnessTexture'), material.get('normalTexture')):
            if not slot:
                continue
            old = slot['index']
            if old not in texture_ids:
                image = source['textures'][old]['source']
                texture_ids[old] = len(doc['textures'])
                view = add_view(doc, buf, image_bytes(source, binary, image))
                doc['textures'].append({'source': len(doc['images']), 'sampler': 0})
                doc['images'].append({'bufferView': view, 'mimeType': 'image/png', 'name': source['images'][image].get('name', 'Paint')})
            slot['index'] = texture_ids[old]
        doc['materials'].append(material)
    doc['materials'].append({'name': 'Chest rim', 'pbrMetallicRoughness': {
        'baseColorFactor': CHESTS[NAME]['rim'] + [1], 'metallicFactor': 0, 'roughnessFactor': .62}})
    return doc, buf


def primitive(doc, buf, triangles, material):
    tri = triangles.reshape(-1, 8).astype(np.float32)
    tri[:, 3:6] /= np.maximum(1e-8, np.linalg.norm(tri[:, 3:6], axis=1, keepdims=True))
    rows, index = np.unique(tri, axis=0, return_inverse=True)
    attributes = {'POSITION': add_accessor(doc, buf, rows[:, :3], 5126, 'VEC3', 34962),
                  'NORMAL': add_accessor(doc, buf, rows[:, 3:6], 5126, 'VEC3', 34962)}
    if material <= 1:
        attributes['TEXCOORD_0'] = add_accessor(doc, buf, rows[:, 6:], 5126, 'VEC2', 34962)
    return {'material': material, 'attributes': attributes,
            'indices': add_accessor(doc, buf, index.reshape(-1).astype(np.uint16), 5123, 'SCALAR', 34963)}


def main():
    global NAME
    NAME = sys.argv[1]
    config = CHESTS[NAME]
    donors = {'shell': NAME + '_shell', 'liner': config.get('liner', NAME + '_liner')}
    (KIT / 'work' / NAME).mkdir(parents=True, exist_ok=True)
    (KIT / 'work' / NAME / 'donors.json').write_text(json.dumps(donors))
    shell, liner = [read_glb(EXPORT / f'{donors[key]}.glb') for key in ('shell', 'liner')]
    outer = [mesh_triangles(shell, i) for i in range(4)]
    inner = [mesh_triangles(liner, i) for i in range(4)]
    level_bays(inner)
    mouth = config['mouth'] if len(sys.argv) < 3 else float(sys.argv[2])
    cuts = [solid(section(clip_mesh(lod, mouth, False)[1])) for lod in outer]
    limits = np.asarray(primary(cuts[0]).bounds)
    for cap, name, depth in [(False, NAME, config['body_depth']), (True, NAME + '_lid', config['lid_depth'])]:
        doc, buf = materials([shell, liner])
        doc['nodes'] = [{'name': name, 'mesh': 0}]
        for lod, (skin, basin, surface) in enumerate(zip(outer, inner, cuts)):
            shell_part, _ = clip_mesh(skin, mouth, cap)
            liner_part, aperture = fit_liner(basin, mouth, cap, surface, depth)
            faces = [shell_part, liner_part, rim_triangles(surface, aperture, mouth, cap)]
            doc['meshes'].append({'name': name if lod == 0 else f'{name}_LOD{lod}',
                                  'primitives': [primitive(doc, buf, f, i) for i, f in enumerate(faces)]})
            print(name, lod, [len(f) for f in faces], 'aperture', round(aperture.area, 3))
        doc['meshes'][0]['extras'] = {'openyamm_lods': [1, 2, 3]}
        directory = KIT / 'work' / NAME / name
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / 'assembled.glb'
        write_glb(path, doc, buf)
        if cap:
            middle = shapely.LineString([(0, limits[1] - 1), (0, limits[3] + 1)])
            hinge_z = primary(cuts[0]).intersection(middle).bounds[1]
            add_hinge(path, [0, mouth, hinge_z], config['angle'], config['seconds'])
            print('glTF hinge', [0, mouth, hinge_z], 'body height units', mouth * 80)


if __name__ == '__main__':
    main()
