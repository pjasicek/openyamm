"""On the prepared F3b bear, taper the overhanging wrist cuffs and lift shadowed fur.

Run once on a fresh LOD0 export. Keep the paw soles, weights, UVs and animations intact.
"""
import io
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

from shrink_shadow_lods import read_glb, view, write_glb

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from gutter_fill import coverage, pad


def fade(start, end, value):
    u = np.clip((value - start) / (end - start), 0, 1)
    return u * u * (3 - 2 * u)


def normals(points, faces):
    # Angle-weighted normals across UV splits.
    a, b, c = points[faces].transpose(1, 0, 2)
    raw = np.cross(b - a, c - a)
    area = np.linalg.norm(raw, axis=1)
    unit = raw / area[:, None]
    out = np.zeros_like(points)
    for i in range(3):
        lengths = np.einsum('ij,ij->i', b - a, c - a)
        angle = np.arctan2(area, lengths)
        np.add.at(out, faces[:, i], unit * angle[:, None])
        a, b, c = b, c, a
    return unit, area, out / np.linalg.norm(out, axis=1)[:, None]


def taper(pos, norm, triangles):
    # Join the UV splits for distance and normal calculations only. There are two
    # overlapping layers at each wrist. Measure along the outer layer from its
    # downward-facing lip to keep the near-coincident inner paw in place.
    points, inverse = np.unique((pos * 1e5).round().astype(int), axis=0, return_inverse=True)
    inverse = inverse.ravel()
    points = points / 1e5
    faces = inverse[triangles]
    a, b = faces.ravel(), np.roll(faces, 1, 1).ravel()
    edges = np.unique(np.sort(np.stack((a, b), axis=1), axis=1), axis=0)
    a, b = edges.T
    distance = np.linalg.norm(points[a] - points[b], axis=1)
    graph = coo_matrix((distance, (a, b)), shape=(len(points),) * 2).tocsr()
    original, areas, _ = normals(points, faces)
    centres = points[faces].mean(axis=1)
    moved = points.copy()
    # Standing front paw joints, centres of the two cuffs, number of faces on each lip.
    for joint, centre, expected in [((.18, .07, .10), (.185, .093), 13),
                                    ((-.157, .07, .165), (-.157, .170), 14)]:
        x, y, z = (centres - joint).T
        lip = (original[:, 1] < -.60) & (np.abs(y - .33 * z) < .017) & (np.hypot(x, z) < .078)
        if lip.sum() != expected:
            raise ValueError(f'Unexpected wrist at {joint}, found {lip.sum()} lip faces')
        dist = dijkstra(graph, directed=False, indices=np.unique(faces[lip]), min_only=True)
        x, y, z = (points - joint).T
        blend = fade(.095, .002, dist) * fade(.11, .072, np.hypot(x, z)) * fade(.026, .05, points[:, 1])
        moved[:, 0] -= (points[:, 0] - centre[0]) * blend * .44
        moved[:, 2] -= (points[:, 2] - centre[1] + .30 * y) * blend * .44
    updated, new_areas, smooth = normals(moved, faces)
    if np.any((original * updated).sum(1) <= 0) or (new_areas / areas).min() < .25:
        raise ValueError('Wrist tuck inverted or collapsed a face')
    mask = np.any(points != moved, axis=1)
    touched = np.zeros(len(points), bool)
    touched[faces[mask[faces].any(axis=1)]] = True
    pos[mask[inverse]] = moved[inverse[mask[inverse]]]
    norm[touched[inverse]] = smooth[inverse[touched[inverse]]]
    print('WRISTS', mask.sum(), 'positions before UV splits')


def lift_fur(source, attrs, joints, triangles):
    def weight(bone):
        return (attrs['WEIGHTS_0'] * (attrs['JOINTS_0'] == joints.index(bone))).sum(1)

    height, width = source.shape[:2]
    x, y, z = attrs['POSITION'].T
    uv = attrs['TEXCOORD_0']
    arms = sum(weight(f'{key}_{side}') for key in ['ForeArm', 'FrontPaw', 'UpperArm', 'Scapula']
               for side in ['L', 'R'])
    fore = (fade(.036, .064, y) * fade(.420, .320, y) * fade(.2, .8, arms)
            * fade(.26, .17, np.abs(x - .04 * np.sign(x))))
    heel = (fade(.006, .036, y) * fade(.162, .11, y) * fade(.2, .8, weight('HindPaw_L') + weight('Shin_L'))
            * fade(-.38, -.426, z))
    strength = np.maximum(fore, heel)
    target = np.where(heel > 0, 50, 60 + np.clip((y - .12) * 21, 0, 4))
    # Rasterize the soft joint masks onto the existing charts. Raise only the
    # low-frequency shadows. The high-frequency fur, hue and claws are preserved.
    mask = np.zeros((height, width))
    goals = np.zeros_like(mask)
    for ids in triangles[strength[triangles].max(1) > 0]:
        corners = uv[ids] * [width, height]
        matrix = np.vstack([corners.T, np.ones(3)])
        if abs(np.linalg.det(matrix)) < 1e-8:
            continue
        x0, y0 = np.floor(corners.min(0)).astype(int)
        x1, y1 = np.ceil(corners.max(0)).astype(int)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        bary = np.linalg.inv(matrix) @ np.stack([xx.ravel() + .5, yy.ravel() + .5, np.ones(xx.size)])
        inside = bary.min(0) >= -1e-6
        row, col = yy.ravel()[inside], xx.ravel()[inside]
        mask[row, col] = strength[ids] @ bary[:, inside]
        goals[row, col] = target[ids] @ bary[:, inside]
    low = gaussian_filter(source.mean(2), 5)
    gain = 1 + mask * np.clip(goals / np.maximum(low, 1) - 1, 0, 1.55)
    pixels = np.clip(source * gain[:, :, None], 0, 255).astype(np.uint8)
    return pad(pixels, coverage(uv[triangles], height, width))


def patch_heel(source, pos, uv, triangles):
    # Three UV splits of a single heel vertex share an excessively downward
    # normal. Copy clean fur from 36 mm above the spot onto both heel layers.
    # Work in local XY so the strands continue over the chart boundaries.
    a, b, c = pos[triangles].transpose(1, 0, 2)
    raw = np.cross(b - a, c - a)
    centre = (a + b + c) / 3
    nearby = np.linalg.norm(centre - [.17, .064, -.477], axis=1) < .10
    selected = triangles[nearby & (raw[:, 2] < -.3 * np.linalg.norm(raw, axis=1))]
    height, width = source.shape[:2]
    pixels = source.copy()
    for ids in selected:
        corners = uv[ids] * [width, height]
        x0, y0 = np.floor(corners.min(0)).astype(int)
        x1, y1 = np.ceil(corners.max(0)).astype(int)
        y, x = np.mgrid[y0:y1, x0:x1]
        bary = np.linalg.inv(np.vstack([corners.T, np.ones(3)])) @ np.stack(
            [x.ravel() + .5, y.ravel() + .5, np.ones(x.size)])
        inside = bary.min(0) >= -1e-6
        xx, yy = x.ravel()[inside], y.ravel()[inside]
        xyz = (pos[ids].T @ bary[:, inside]).T
        strength = fade(.022, .012, np.linalg.norm(xyz - [.17, .062, -.477], axis=1))
        if not (strength > 0).any():
            continue
        donor = xyz[:, :2] + [-.011, .036]
        depth = np.full(len(donor), np.inf)
        for face in selected:
            xy = pos[face, :2]
            if np.any(donor.max(0) < xy.min(0)) or np.any(donor.min(0) > xy.max(0)):
                continue
            weights = np.linalg.inv(np.vstack([xy.T, np.ones(3)])) @ np.vstack([donor.T, np.ones(len(donor))])
            z = pos[face, 2] @ weights
            valid = (weights.min(0) >= 0) & (z < depth) & (strength > 0)
            if not valid.any():
                continue
            depth[valid] = z[valid]
            sample = (uv[face].T @ weights[:, valid])[::-1] * [[height], [width]] - .5
            patch = np.stack([map_coordinates(source[:, :, i], sample, order=1) for i in range(3)], axis=1)
            blend = strength[valid, None]
            index = yy[valid], xx[valid]
            pixels[index] = np.clip(source[index] * (1 - blend) + patch * blend, 0, 255)
    return pixels


def main(src, dst):
    doc, binary = read_glb(src)
    if len(doc['meshes']) != 1 or doc['meshes'][0]['name'] != 'Bear':
        raise ValueError('Expected the prepared LOD0 bear')
    prim = doc['meshes'][0]['primitives'][0]
    attrs = {key: view(doc, binary, acc)[0] for key, acc in prim['attributes'].items()}
    triangles = view(doc, binary, prim['indices'])[0].reshape(-1, 3)
    joints = [doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']]
    image = next(im for im in doc['images'] if im['name'] == 'bear_basecolor')
    buf = doc['bufferViews'][image['bufferView']]
    start = buf['byteOffset']
    end = start + buf['byteLength']
    source = np.asarray(Image.open(io.BytesIO(binary[start:end])), float)
    pixels = lift_fur(source, attrs, joints, triangles)
    pixels = patch_heel(pixels, attrs['POSITION'], attrs['TEXCOORD_0'], triangles)
    pixels = pad(pixels, coverage(attrs['TEXCOORD_0'][triangles], *pixels.shape[:2]))
    taper(attrs['POSITION'], attrs['NORMAL'], triangles)
    heel = np.linalg.norm(attrs['POSITION'] - [.164, .056, -.482], axis=1) < .001
    if heel.sum() != 3:
        raise ValueError('Expected the left heel vertex and its two UV splits')
    attrs['NORMAL'][heel] = [.32, -.04, -.9466]
    data = io.BytesIO()
    Image.fromarray(pixels).save(data, format='PNG')
    raw = data.getvalue()
    # Replace the PNG with its aligned byte range and move later buffer views.
    payload = raw + b'\0' * (-len(raw) % 4)
    end += -end % 4
    for other in doc['bufferViews']:
        if other.get('byteOffset', 0) >= end:
            other['byteOffset'] += len(payload) - (end - start)
    buf['byteLength'] = len(raw)
    write_glb(dst, doc, binary[:start] + payload + binary[end:])


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

