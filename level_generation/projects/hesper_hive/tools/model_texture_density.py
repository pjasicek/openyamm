#!/usr/bin/env python3
"""Measure the actual colour atlas and texels per native unit at each Hesper model's installed size."""
import argparse
from functools import cache
import json
from pathlib import Path
import struct
import sys

import numpy as np
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared'))
from texture_quality import accessor, raster_union, read_glb, weighted_percentile
sys.path.insert(0, str(REPO / 'tools/xeen'))
from check_open_interiors import node_matrix


def image_size(path):
    with path.open('rb') as source:
        head = source.read(64)
    assert head[:8] == b'OYTEX001', path
    return struct.unpack_from('<QQQ', head, 40)  # base width, height and number of mips


@cache
def geometry(model):
    doc, binary = read_glb(model)
    nodes = doc['nodes']
    parent = {child: i for i, node in enumerate(nodes) for child in node.get('children', [])}
    roots = [i for i, node in enumerate(nodes) if 'mesh' in node]
    bounds = []
    levels = []
    for level in range(4):
        groups = {}
        for i in roots:
            node = nodes[i]
            matrix = node_matrix(node)
            ancestor = i
            while ancestor in parent:
                ancestor = parent[ancestor]
                matrix = node_matrix(nodes[ancestor]) @ matrix
            mesh = doc['meshes'][node['mesh']]
            chain = [node['mesh'], *mesh.get('extras', {}).get('openyamm_lods', [])]
            mesh = doc['meshes'][chain[min(level, len(chain) - 1)]]
            for primitive in mesh['primitives']:
                mat = doc['materials'][primitive['material']]
                texture = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
                positions = accessor(doc, binary, primitive['attributes']['POSITION'])
                positions = positions @ matrix[:3, :3].T + matrix[:3, 3]
                if not level:
                    bounds.append([positions[:, 1].min(), positions[:, 1].max()])
                if not texture or mat.get('alphaMode') == 'BLEND':
                    continue
                picture = doc['images'][doc['textures'][texture['index']]['source']]['uri']
                indices = accessor(doc, binary, primitive['indices']).astype(int).reshape(-1, 3)
                pts = positions[indices]
                uv = accessor(doc, binary, primitive['attributes']['TEXCOORD_0'])[indices]
                widths = image_size(model.parent / picture)
                edges = (uv[:, 1:] - uv[:, :1]) * widths[:2]
                u, v = edges[:, 0], edges[:, 1]
                area2 = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) / 2
                area3 = np.linalg.norm(np.cross(pts[:, 1] - pts[:, 0], pts[:, 2] - pts[:, 0]), axis=1) / 2
                usable = (area3 > 1e-8) & (area2 > 0)
                if not usable.any():
                    continue
                g = groups.setdefault(picture, {'width': widths[0], 'mips': widths[2], 'pieces': [], 'uv': []})
                g['pieces'].append(np.c_[np.sqrt(area2[usable] / area3[usable]), area3[usable]])
                g['uv'].append(uv[usable])
        if not groups:
            levels.append(None)
            continue
        all_areas = np.concatenate([arr for g in groups.values() for arr in g['pieces']])
        density, weights = all_areas.T
        quantiles = [weighted_percentile(density, weights, q) for q in (10, 50, 90)]
        principal = max(groups.values(), key=lambda g: sum(piece[:, 1].sum() for piece in g['pieces']))
        uv = np.concatenate(principal['uv'])
        fill = None
        if level == 0 and uv.min() >= -0.001 and uv.max() <= 1.001:
            fill = round(float(raster_union(uv, 1024).mean()) * 100, 1)
        levels.append({'density': quantiles, 'width': principal['width'], 'mips': principal['mips'], 'atlas_pct': fill})
    return levels, max(pair[1] for pair in bounds) - min(pair[0] for pair in bounds)


def measure(assets, placements):
    package = assets / 'worlds/hesper'
    models = package / 'models'
    entities = yaml.safe_load((package / 'maps/hh_cinder.scene.yml').read_text())['entities']
    names = {entry['entity_index']: entry['name'] for entry in entities}
    scales = {}
    for model in json.loads(placements.read_text())['models']:
        for placement in model['placements']:
            scale = np.linalg.norm(np.array(placement['matrix']).reshape(4, 4)[1, :3])
            scales[names[placement['entity']]] = float(scale)
    result = []
    for table, key in [('decorations', 'name'), ('actors', 'descriptor')]:
        for binding in yaml.safe_load((models / (table + '.yml')).read_text())[table]:
            name = binding[key]
            path = assets / binding['model']
            levels, height = geometry(path)
            scale = binding.get('scale') if table == 'actors' else scales.get(name, binding['height'] / height)
            values = []
            for level in levels:
                if level is None:
                    values.append(None)
                else:
                    values.append({**level, 'density': [round(v / scale, 3) for v in level['density']]})
            result.append({'name': name, 'model': path.stem, 'group': table, 'native_scale': round(scale, 3), 'lods': values})
    return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--assets', type=Path, required=True)
    cli.add_argument('--placements', type=Path, required=True)
    cli.add_argument('--out', type=Path, required=True)
    args = cli.parse_args()
    args.out.write_text(json.dumps(measure(args.assets.resolve(), args.placements), indent=2) + '\n')
