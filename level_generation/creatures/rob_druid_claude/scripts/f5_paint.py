"""F5. Fit the leather and silver necklace to the original Elf pieces in A.
B's fitted 'identity' ramp gives every pale pixel the leaf hue. Mask off
exposed hands, toes and lower face so those keep the original skin colour.
Input is the installed pre-F5 Druid. Only these material maps change.
"""
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from glb import Glb, png

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared'))
from gutter_fill import coverage, pad


def welded_parts(points, faces):
    _, remap = np.unique((points / 1e-5).round().astype(int), axis=0, return_inverse=True)
    remap = remap.ravel()
    edges = remap[faces[:, [0, 1, 1, 2]]].reshape(-1, 2)
    adjacency = coo_matrix((np.ones(len(edges)), edges.T), shape=(remap.max() + 1,) * 2)
    return connected_components(adjacency, directed=False)[1][remap]


def raster(uv, points, faces, parts, selected, size):
    """For the selected charts only, interpolate the bind position to each texel."""
    positions = np.zeros((size, size, 3), np.float32)
    region = np.full((size, size), -1, np.int16)
    for f in faces[selected]:
        chart = uv[f] * size
        a, b, d = chart
        jac = np.stack((b - a, d - a), axis=1)
        if abs(np.linalg.det(jac)) < 1e-9:
            continue
        x0, y0 = np.floor(chart.min(axis=0)).astype(int)
        x1, y1 = np.ceil(chart.max(axis=0)).astype(int)
        y, x = np.mgrid[y0:y1, x0:x1].reshape(2, -1)
        s, r = np.linalg.inv(jac) @ (np.array([x, y]) + .5 - a[:, None])
        weights = np.array([1 - s - r, s, r]).T
        inside = weights.min(axis=1) >= 0
        pixels = y[inside], x[inside]
        positions[pixels] = weights[inside] @ points[f]
        region[pixels] = parts[f[0]]
    # Fill partially covered boundary texels, then pad gutters after painting.
    boundary = coverage(uv[faces[selected]], size, size) & (region < 0)
    nearest = ndimage.distance_transform_edt(region < 0, return_distances=False, return_indices=True)
    source = tuple(nearest[:, boundary])
    region[boundary] = region[source]
    positions[boundary] = positions[source]
    return region, positions


def necklace(parts, positions, image):
    select = parts >= 0
    kind = parts[select]
    x, y, z = positions[select].T
    # Cord, two short side drops and one long pendant, with a warm central clasp.
    cord = np.isin(kind, [44, 56])
    tab = (kind == 54) | ((np.abs(x + .002) < .009) & cord)
    shine = np.clip((z - .065) / .025, 0, 1)
    braid = .87 + .13 * np.sin((np.abs(x) - y * .44) * 1120)
    leather = np.array([94, 54, 29]) * (braid * (.76 + .31 * shine))[:, None]
    gleam = .67 + .3 * shine + .16 * np.cos((x + y * .27) * 385)
    colour = np.where(cord[:, None], leather, np.array([167, 193, 205]) * gleam[:, None])
    colour[tab] = np.array([238, 178, 78]) * gleam[tab, None]
    image[select] = np.clip(colour, 0, 255).astype(np.uint8)
    print('A necklace pixels', int(select.sum()), 'components', np.unique(kind))


def far(src, maps, dst):
    """Keep the original paint, normals and masks everywhere except the four revised far images."""
    model, transferred = Glb(src), Glb(maps)
    revised = {f'Elf_{tier}_LOD{level}_{kind}' for level in (2, 3)
               for tier, kind in [('A', 'basecolor'), ('B', 'mask')]}
    generated = {im['name']: im for im in transferred.doc['images']}
    for i, original in enumerate(model.doc['images']):
        name = original['name']
        if name in revised:
            model.set_image(i, transferred.view_bytes(generated[name]['bufferView']))
            revised.remove(name)
    assert not revised, revised
    model.save(dst)


def main(src, dst):
    model = Glb(src)
    doc = model.doc
    prim = doc['meshes'][0]['primitives'][0]
    points, uv = [model.accessor(prim['attributes'][name]).astype(float) for name in ['POSITION', 'TEXCOORD_0']]
    faces = model.accessor(prim['indices']).reshape(-1, 3)
    parts = welded_parts(points, faces)
    assert len(faces) == 8616 and parts.max() == 95, 'expected original Elf LOD0'
    assert [m['name'] for m in doc['materials'][:3]] == ['Elf_A', 'Elf_B', 'Elf_C']
    a, b = doc['materials'][:2]
    base = doc['textures'][a['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    mask = doc['textures'][b['extras']['openyamm_region_mask']['index']]['source']
    colour = np.array(model.image(base))
    reg = np.array(model.image(mask))

    ids = parts[faces[:, 0]]
    jewelry = np.isin(ids, [44, 50, 53, 54, 55, 56])
    assert np.all(points[faces[jewelry], 1] > 1.28) and np.all(points[faces[jewelry], 2] > .029)
    region, xyz = raster(uv, points, faces, parts, jewelry, len(colour))
    necklace(region, xyz, colour)
    model.set_image(base, png(pad(colour, coverage(uv[faces], *colour.shape[:2]))))
    # Retain the eye band, crown and leaf tunic. Hands are separate parts.
    skin = np.isin(ids, [0, 95, 51, 52]) | ((ids == 2) & (
        (points[faces, 1].min(axis=1) < .18) | (points[faces, 1].max(axis=1) > 1.432)))
    region, xyz = raster(uv, points, faces, parts, skin, len(reg))
    _, y, _ = xyz.transpose(2, 0, 1)
    hands = np.isin(region, [0, 95])
    feet = (region == 2) & (y < .145)
    # Keep the original dark green eye mask and hair. Yellow speckles also
    # appear where the ramp treats forehead highlights as leaves.
    btex = doc['textures'][b['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
    r, g, _ = np.asarray(model.image(btex).resize(reg.shape[1::-1]), dtype=float).transpose(2, 0, 1)
    face = ((region == 2) & (y > 1.439) & (r > 82) & (r > g + 5)) | np.isin(region, [51, 52])
    print('B mask removed', {k: int(v.sum()) for k, v in [('hands', hands), ('feet', feet), ('face', face)]})
    reg[hands | feet | face, 0] = 0
    model.set_image(mask, png(pad(reg, coverage(uv[faces], *reg.shape[:2]))))
    model.save(dst)


if __name__ == '__main__':
    if sys.argv[1] == '--far':
        far(*sys.argv[2:])
    else:
        main(*sys.argv[1:])
