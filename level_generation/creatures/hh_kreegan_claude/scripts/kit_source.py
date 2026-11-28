"""Collect the Trooper shell and its socket-mounted armour, or its carbine, in bind pose for a shared paint."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

from glb import Glb

project = Path(__file__).resolve().parents[1]
old = project.parent / 'hes_kreegan_claude'
family = sys.argv[1]
if family not in ('armour', 'carbine'):
    raise SystemExit('choose armour or carbine')
trooper = Glb(project / 'work/trooper_body.glb')
rig = trooper.doc['skins'][0]
bind = np.linalg.inv(trooper.accessor(rig['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1))
joint_matrices = {trooper.doc['nodes'][n]['name']: m for n, m in zip(rig['joints'], bind)}
pieces = []
if family == 'armour':
    pieces.append(('hh_kreegan_trooper', trooper, 4, np.eye(4)))
for attachment in json.loads((old / 'scripts/attachments_trooper.json').read_text()):
    name = attachment['name']
    if name.endswith('_carbine') != (family == 'carbine'):
        continue
    source = old / 'export' / (name + '.glb')
    matrix = joint_matrices[attachment['joint']] if family == 'armour' else np.eye(4)
    pieces.append((name.replace('hes_', 'hh_', 1), Glb(source), 0, matrix))

positions, indices, weld_ids, face_parts, part_names = [], [], [], [], []
vertex_offset = weld_offset = 0
for part, (name, model, primitive_index, transform) in enumerate(pieces):
    primitive = model.doc['meshes'][0]['primitives'][primitive_index]
    pos = model.accessor(primitive['attributes']['POSITION']).astype(float)
    pos = pos @ transform[:3, :3].T + transform[:3, 3]
    tri = model.accessor(primitive['indices']).reshape(-1, 3).astype(int)
    unique, weld = np.unique(np.round(pos, 6), axis=0, return_inverse=True)
    positions.append(pos)
    indices.append(tri + vertex_offset)
    weld_ids.append(weld.ravel() + weld_offset)
    face_parts.extend([part] * len(tri))
    part_names.append(name)
    vertex_offset += len(pos)
    weld_offset += len(unique)
pos, tri, weld = (np.concatenate(p) for p in (positions, indices, weld_ids))
np.savez_compressed(project / f'work/lod0_before_{family}.npz', pos=pos, tri=tri, weld=weld,
                    prim=np.array(face_parts), head_face=np.zeros(len(tri), dtype=bool),
                    weights=np.ones((len(pos), 1)), joints=np.zeros((len(pos), 1), dtype=int),
                    parts=part_names)

# The paint master uses the exact front, flanks and back of the assembled shapes.
directory = project / 'references_hd' / family
directory.mkdir(exist_ok=True)
for index, (label, yaw) in enumerate([('quarter', 35), ('front', 0), ('back', 180), ('left', -90), ('right', 90)]):
    yaw = np.radians(yaw)
    camera = np.array([np.sin(yaw), 0.15, np.cos(yaw)])
    camera /= np.linalg.norm(camera)
    right = np.cross([0, 1, 0], camera)
    right /= np.linalg.norm(right)
    up = np.cross(camera, right)
    xy = np.stack([pos @ right, -pos @ up], axis=1)
    depth = pos @ camera
    low, high = xy.min(0), xy.max(0)
    xy = (xy - (high + low) / 2) * (850 / (high - low).max()) + 512
    normal = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    normal /= np.maximum(np.linalg.norm(normal, axis=1)[:, None], 1e-10)
    light = 0.55 * camera + 0.57 * up - 0.48 * right
    shade = np.clip(0.4 + 0.6 * (normal @ light), 0.21, 1)
    image = Image.new('RGB', (1024, 1024), (44, 47, 52))
    draw = ImageDraw.Draw(image)
    for face in np.argsort(depth[tri].mean(axis=1)):
        color = tuple(np.rint(np.array([186, 176, 160]) * shade[face]).astype(int))
        draw.polygon([tuple(p) for p in xy[tri[face]]], fill=color)
    image.save(directory / f'guide_{index}_{label}.png')
print(f'{family}: {len(pieces)} parts, {len(tri)} triangles')
