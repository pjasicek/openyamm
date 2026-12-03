#!/usr/bin/env python3
"""Fit closed collision shells to the kit's opaque resting geometry, in native map units.

The mask keeps the real passages through arches and cages. Height uses all near-mesh bounds,
including chimney smoke, exactly as the renderer does. Small relief and loose chips need no face.
"""
import argparse
import base64
import json
from pathlib import Path
import sys

import numpy as np
from scipy import ndimage
import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools/xeen'))
sys.path.insert(0, str(REPO / 'level_generation/projects/hesper_hive/tests'))
from check_open_interiors import lod_levels
from indoor_prop_fit import vertices

sys.path.append(str(next((REPO / 'level_generation/creatures/claude_shared/meshlab_venv/lib').glob('python*/site-packages'))))
import pymeshlab

# Voxel size in map units, budget of triangles. Narrow ribs and the gate's climbable lip keep finer sampling.
PROFILES = {
    'gate_ring': (12, 510), 'horn_spire': (36, 240), 'bone_kennel': (9, 440),
    'crucible_chimney': (22, 176), 'rib_arch': (14, 415), 'membrane_banner': (9, 60),
    'horn_fire_bowl': (6, 54), 'crashed_pod': (32, 245), 'glass_spire': (21, 42),
    'glass_shards': (14, 42), 'hot_scoria': (12, 65),
    'basalt_talus': (21, 65), 'ward_cage': (10, 624), 'horn_palisade': (13, 74),
    'beast_skull': (18, 62), 'weapon_locker': (8, 92), 'ancient_console': (6, 68),
}
# The smallest walker a cave must let out: outdoors a walker's collision radius (OutdoorWorldRuntime
# actorCollisionRadius) and a low body, as tests/actor_prop_overlap.py checks spawn points.
WALKER_RADIUS, WALKER_HEIGHT = 40, 120


def seal_caves(mask, step):
    """Fill the roofed ground space that no walker can reach from outside the prop.

    The horn spire's trunk stands on a ring of roots: under the trunk is a cave whose ways out, between the roots,
    are narrower than any monster. A monster placed there can never leave, nor the party come in (Kreegfall's Ashgate
    Drudge, 2026-12-02). On the ground band a walker's centre keeps its radius from the solid; the space it cannot
    reach or touch from outside, under a roof, becomes solid up to that roof. Sideways passages a walker fits through
    and enclosures open to the sky stay as they are.
    """
    sole = np.flatnonzero(mask.any(axis=(0, 1)))[0]
    band = mask[:, :, sole:sole + int(np.ceil(WALKER_HEIGHT / step))].any(axis=2)
    room = ndimage.distance_transform_edt(~band) * step > WALKER_RADIUS
    labels, _ = ndimage.label(room)
    outside = np.isin(labels, np.unique(np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])))
    outside &= room
    touched = ndimage.distance_transform_edt(~outside) * step <= WALKER_RADIUS + step * .5
    above = mask[:, :, sole:]
    roofed = above.any(axis=2)
    roof = np.argmax(above, axis=2)
    for x, y in np.argwhere(~band & ~touched & roofed):
        mask[x, y, sole:sole + roof[x, y]] = True
    return mask


def voxel_surface(triangles, step):
    lo = np.floor(triangles.min(axis=(0, 1)) / step).astype(int) - 4
    hi = np.ceil(triangles.max(axis=(0, 1)) / step).astype(int) + 4
    mask = np.zeros(hi - lo + 1, dtype=bool)
    # Sample the face interior as well as its vertices. Large thin floor and roof polygons must close.
    for triangle in triangles:
        longest_edge = np.linalg.norm(triangle - np.roll(triangle, 1, axis=0), axis=1).max()
        divisions = max(1, int(np.ceil(longest_edge / (step * .48))))
        u, v = np.triu_indices(divisions + 1)
        points = (triangle[0]
                  + (triangle[1] - triangle[0]) * (u / divisions)[:, None]
                  + (triangle[2] - triangle[0]) * ((v - u) / divisions)[:, None])
        cells = np.rint(points / step).astype(int) - lo
        mask[tuple(cells.T)] = True
    mask = seal_caves(ndimage.binary_fill_holes(ndimage.binary_closing(mask)), step)
    labels, _ = ndimage.label(mask)
    sizes = np.bincount(labels.ravel())
    mask &= sizes[labels] >= 12

    # Each exposed square is wound outwards. Adjacent squares share their four corner vertices.
    corners = np.array([
        [-1, -1, -1], [-1, -1, 1], [-1, 1, -1], [-1, 1, 1],
        [1, -1, -1], [1, -1, 1], [1, 1, -1], [1, 1, 1],
    ]) * .5
    faces = []
    for axis, sign, ids in [
        (0, -1, [0, 1, 3, 2]), (0, 1, [4, 6, 7, 5]), (1, -1, [0, 4, 5, 1]),
        (1, 1, [2, 3, 7, 6]), (2, -1, [0, 2, 6, 4]), (2, 1, [1, 5, 7, 3]),
    ]:
        cells = np.argwhere(mask & ~np.roll(mask, -sign, axis=axis))
        quads = (cells[:, None, :] + lo + corners[ids]) * step
        faces.extend([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]])
    xyz, indices = np.unique(np.concatenate(faces).reshape(-1, 3), axis=0, return_inverse=True)
    return xyz, indices.reshape(-1, 3).astype(np.int32)


def shell(triangles, step, budget):
    xyz, faces = voxel_surface(triangles, step)
    ms = pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(xyz, faces))
    ms.apply_coord_taubin_smoothing(stepsmoothnum=7, selected=False)
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=budget, qualitythr=.3, preservenormal=True,
                                                optimalplacement=True, autoclean=True)
    mesh = ms.current_mesh()
    # Native map vertices are integers. Keep the contact surface on, or below, the original sole.
    points = np.rint(mesh.vertex_matrix()).astype(int)
    indices = mesh.face_matrix()
    a, b, c = points[indices].transpose(1, 0, 2)
    indices = indices[np.any(np.cross(b - a, c - a) != 0, axis=1)]
    points, remap = np.unique(points[indices.ravel()], axis=0, return_inverse=True)
    return {'vertices': points.tolist(), 'faces': remap.reshape(-1, 3).tolist()}


def write_proxy(path, shape, scale):
    # Keep the original visual's glTF axes and scale. Studio normalizes by the visible asset's complete bounds.
    points = (np.array(shape['vertices'])[:, [0, 2, 1]] * [-1, 1, 1] / scale).astype('<f4')
    indices = np.array(shape['faces'], dtype='<u2').ravel()
    payload = points.tobytes() + indices.tobytes()
    uri = 'data:application/octet-stream;base64,' + base64.b64encode(payload).decode('ascii')
    doc = {
        'asset': {'version': '2.0', 'generator': 'hh_kit_claude/scripts/collision.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0}],
        'meshes': [{'primitives': [{'attributes': {'POSITION': 0}, 'indices': 1}]}],
        'buffers': [{'byteLength': len(payload), 'uri': uri}],
        'bufferViews': [
            {'buffer': 0, 'byteOffset': 0, 'byteLength': points.nbytes, 'target': 34962},
            {'buffer': 0, 'byteOffset': points.nbytes, 'byteLength': indices.nbytes, 'target': 34963},
        ],
        'accessors': [
            {'bufferView': 0, 'componentType': 5126, 'count': len(points), 'type': 'VEC3',
             'min': points.min(0).tolist(), 'max': points.max(0).tolist()},
            {'bufferView': 1, 'componentType': 5123, 'count': len(indices), 'type': 'SCALAR'},
        ],
    }
    path.write_text(json.dumps(doc, separators=(',', ':')) + '\n')


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('root', type=Path)
    arg.add_argument('--out', type=Path, default=REPO/'level_generation/projects/hesper_hive/world/models/collision')
    args = arg.parse_args()
    bindings = yaml.safe_load((Path(__file__).resolve().parents[1]/'binding.yml').read_text())['decorations']
    args.out.mkdir(parents=True, exist_ok=True)
    for binding in bindings:
        name = binding['name']
        profile = PROFILES.get(name.removeprefix('hh_'))
        if profile is None:
            continue
        model = args.root / binding['model']
        scale = binding['height'] / np.ptp(vertices(model)[0][:, 1])
        triangles = lod_levels(model)[0][1][:, :, [0, 2, 1]] * [-1, 1, 1] * scale
        shape = shell(triangles, *profile)
        write_proxy(args.out / (name + '.gltf'), shape, scale)
        print(name, len(shape['vertices']), len(shape['faces']), flush=True)


if __name__ == '__main__':
    main()
