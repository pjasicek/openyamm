"""Lane KC: bake Hesper actors into static, posed, recoloured GLBs for a Blender line-up.

Each actors.yml row is posed at its standing clip's first frame (body plus socket attachments), its skin's variant
materials are resolved, and every region-ramped material gets its base colour recoloured exactly like
fs_model.sc does (luminance of the decoded colour into the region's range, 16-stop ramp, mixed by the mask channel).
Ramps can be overridden per skin material from a proposal JSON, so before and after use the same path.

    kc_pose.py <actors.yml> <out dir> [--proposal proposal.json] [--only descriptor ...] [--size 1024]
"""
import argparse
import io
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

# Same GLBs as output/hesper_hive/root, but with embedded PNG images (the root's are cooked .oytex).
ROOT = REPO / 'output/hesper_hive/assets_source'
LUMA = np.array([0.2126, 0.7152, 0.0722])


def to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def to_srgb(v):
    v = np.clip(v, 0, 1)
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def image_of(g, texture_index, size, mode='RGB'):
    texture = g.json['textures'][texture_index]
    image = g.json['images'][texture['source']]
    view = g.json['bufferViews'][image['bufferView']]
    start = view.get('byteOffset', 0)
    data = bytes(g.bin[start:start + view['byteLength']])
    picture = Image.open(io.BytesIO(data)).convert(mode)
    if picture.size != (size, size):
        # Per channel: PIL premultiplies RGBA by alpha when resizing, which zeroes a mask whose A channel is empty.
        picture = Image.merge(mode, [band.resize((size, size), Image.BILINEAR) for band in picture.split()])
    return picture


def apply_ramps(base_srgb, factor, mask, ramps):
    """fs_model.sc's region step on a whole texture; base_srgb (h, w, 3) 0..1, mask (h, w, 4) linear 0..1."""
    colour = to_linear(base_srgb) * np.asarray(factor[:3])
    lum = colour @ LUMA
    out = colour.copy()
    for channel, ramp in enumerate(ramps):
        lo, hi = ramp['range']
        stops = np.asarray(ramp['colors'], dtype=np.float64)
        t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) * 15
        k = np.minimum(np.floor(t).astype(int), 14)
        f = (t - k)[..., None]
        sampled = stops[k] * (1 - f) + stops[k + 1] * f
        w = mask[..., channel:channel + 1]
        out = out * (1 - w) + sampled * w
    return out


class Writer:
    """A static glTF assembled from posed primitives with their own materials and PNG textures."""

    def __init__(self):
        self.json = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [],
                     'materials': [], 'textures': [], 'images': [], 'samplers': [{}], 'accessors': [],
                     'bufferViews': [], 'buffers': [{'byteLength': 0}]}
        self.bin = bytearray()
        self.materials = {}

    def view(self, data):
        self.bin += b'\0' * (-len(self.bin) % 4)
        self.json['bufferViews'].append({'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)})
        self.bin += data
        return len(self.json['bufferViews']) - 1

    def accessor(self, values, kind, component=5126):
        values = np.ascontiguousarray(values)
        entry = {'bufferView': self.view(values.tobytes()), 'componentType': component, 'count': len(values),
                 'type': kind}
        if kind == 'VEC3' and component == 5126:
            entry['min'] = values.min(0).tolist()
            entry['max'] = values.max(0).tolist()
        self.json['accessors'].append(entry)
        return len(self.json['accessors']) - 1

    def texture(self, picture):
        buffer = io.BytesIO()
        picture.save(buffer, 'PNG')
        self.json['images'].append({'bufferView': self.view(buffer.getvalue()), 'mimeType': 'image/png'})
        self.json['textures'].append({'sampler': 0, 'source': len(self.json['images']) - 1})
        return {'index': len(self.json['textures']) - 1}

    def material(self, g, index, key, ramps_override, emission_override, size, mask_normalise=None, hue=None):
        if key in self.materials:
            return self.materials[key]
        source = g.json['materials'][index]
        pbr = source.get('pbrMetallicRoughness', {})
        extras = source.get('extras', {})
        out = {'name': source.get('name', 'm'), 'pbrMetallicRoughness': {}}
        factor = pbr.get('baseColorFactor', [1, 1, 1, 1])
        ramps = ramps_override if ramps_override is not None else extras.get('openyamm_region_ramps')
        if 'baseColorTexture' in pbr:
            base = image_of(g, pbr['baseColorTexture']['index'], size)
            if ramps and 'openyamm_region_mask' in extras:
                mask = np.asarray(image_of(g, extras['openyamm_region_mask']['index'], size, 'RGBA'),
                                  np.float64) / 255
                if mask_normalise:
                    # Mask rebuild preview: the ramped channels share each texel by their weights but sum to one
                    # wherever the texel was already mostly in a region (bone, claws and teeth stay out).
                    lo, hi = mask_normalise
                    used = mask[..., :len(ramps)]
                    total = used.sum(-1, keepdims=True)
                    t = np.clip((total - lo) / (hi - lo), 0, 1)
                    mask[..., :len(ramps)] = used / np.maximum(total, 1e-6) * (t * t * (3 - 2 * t))
                linear = apply_ramps(np.asarray(base, np.float64) / 255, factor, mask, ramps)
                base = Image.fromarray((to_srgb(linear) * 255 + 0.5).astype(np.uint8))
                factor = [1, 1, 1, factor[3]]
            elif hue:
                # Preview of a whole-material ramp (a mask of ones) on a part that has no region mask yet, e.g.
                # bound armour: the keys' chroma at each texel's luminance rank, its luminance times the gain.
                linear = to_linear(np.asarray(base, np.float64) / 255) * np.asarray(factor[:3])
                lum = linear @ LUMA
                lo, hi = np.percentile(lum, [2, 98])
                t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) * (len(hue['keys']) - 1)
                keys = np.array([to_linear(np.array([int(k[i:i + 2], 16) / 255 for i in (1, 3, 5)]))
                                 for k in hue['keys']])
                k = np.minimum(np.floor(t).astype(int), len(keys) - 2)
                f = (t - k)[..., None]
                colour = keys[k] * (1 - f) + keys[k + 1] * f
                colour *= (lum * hue['gain'] / np.maximum(colour @ LUMA, 1e-6))[..., None]
                base = Image.fromarray((to_srgb(colour) * 255 + 0.5).astype(np.uint8))
                factor = [1, 1, 1, factor[3]]
            out['pbrMetallicRoughness']['baseColorTexture'] = self.texture(base)
        out['pbrMetallicRoughness']['baseColorFactor'] = factor
        out['pbrMetallicRoughness']['metallicFactor'] = pbr.get('metallicFactor', 1)
        out['pbrMetallicRoughness']['roughnessFactor'] = pbr.get('roughnessFactor', 1)
        if 'metallicRoughnessTexture' in pbr:
            out['pbrMetallicRoughness']['metallicRoughnessTexture'] = self.texture(
                image_of(g, pbr['metallicRoughnessTexture']['index'], size // 2))
        if 'normalTexture' in source:
            out['normalTexture'] = self.texture(image_of(g, source['normalTexture']['index'], size // 2))
        emissive = emission_override if emission_override is not None else source.get('emissiveFactor')
        if emissive and any(emissive):
            strength = source.get('extensions', {}).get('KHR_materials_emissive_strength', {}).get(
                'emissiveStrength', 1)
            out['emissiveFactor'] = [min(1, c * strength) for c in emissive]
            if 'emissiveTexture' in source:
                out['emissiveTexture'] = self.texture(image_of(g, source['emissiveTexture']['index'], size // 2))
        if 'openyamm_specular' in extras:
            # The engine scales specular by this extra (creature skins carry 0: matte); Blender reads the same
            # through KHR_materials_specular. Without it, skins mirror the red sky and every tier looks red.
            out['pbrMetallicRoughness']['metallicFactor'] = 0
            out['extensions'] = {'KHR_materials_specular': {'specularFactor': float(extras['openyamm_specular'])}}
            used = self.json.setdefault('extensionsUsed', [])
            if 'KHR_materials_specular' not in used:
                used.append('KHR_materials_specular')
        for name in ('alphaMode', 'alphaCutoff', 'doubleSided'):
            if name in source:
                out[name] = source[name]
        self.json['materials'].append(out)
        self.materials[key] = len(self.json['materials']) - 1
        return self.materials[key]

    def primitive(self, points, normals, uv, triangles, material):
        self.json['meshes'].append({'primitives': [{
            'attributes': {'POSITION': self.accessor(points.astype(np.float32), 'VEC3'),
                           'NORMAL': self.accessor(normals.astype(np.float32), 'VEC3'),
                           'TEXCOORD_0': self.accessor(uv.astype(np.float32), 'VEC2')},
            'indices': self.accessor(triangles.astype(np.uint32).reshape(-1), 'SCALAR', 5125),
            'material': material}]})
        self.json['nodes'].append({'mesh': len(self.json['meshes']) - 1})
        self.json['scenes'][0]['nodes'].append(len(self.json['nodes']) - 1)

    def write(self, path):
        self.json['buffers'][0]['byteLength'] = len(self.bin)
        g = glb_pose.Glb.__new__(glb_pose.Glb)
        g.json, g.bin = self.json, self.bin
        g.write(path)


def vertex_normals(points, triangles):
    face = np.cross(points[triangles[:, 1]] - points[triangles[:, 0]], points[triangles[:, 2]] - points[triangles[:, 0]])
    normals = np.zeros_like(points)
    for corner in range(3):
        np.add.at(normals, triangles[:, corner], face)
    return normals / np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)


def lod0_primitives(g, model):
    """(primitive json, node) in the order glb_pose.Model.primitives uses."""
    out = []
    document = g.json
    import re
    for index in model.order:
        node = document['nodes'][index]
        if 'mesh' not in node:
            continue
        mesh = document['meshes'][node['mesh']]
        found = re.search(r'LOD(\d)', mesh.get('name') or node.get('name') or '', re.I)
        if found and found.group(1) != '0':
            continue
        for primitive in mesh['primitives']:
            if primitive.get('mode', 4) == 4:
                out.append(primitive)
    return out


OVERRIDE = None  # --models: a directory whose GLBs replace the installed ones of the same name (kc_apply.py output)


def add_model(writer, path, skin, clip, transform, proposal, size, tag):
    if OVERRIDE is not None and (OVERRIDE / Path(path).name).exists():
        path = OVERRIDE / Path(path).name
    g = glb_pose.Glb(path)
    model = glb_pose.Model(g)
    local = model.sample(clip, 0.0) if clip and clip in model.clips else {}
    world = model.world(local)
    variants = [v['name'] for v in g.json.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    variant = variants.index(skin) if skin in variants else None
    posed = model.skinned_positions(world)
    for (points, triangles), primitive in zip(posed, lod0_primitives(g, model)):
        material = primitive.get('material')
        for mapping in primitive.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
            if variant is not None and variant in mapping['variants']:
                material = mapping['material']
        if material is None or 'TEXCOORD_0' not in primitive['attributes']:
            continue
        name = g.json['materials'][material].get('name', '')
        override = proposal.get(name, {}) if proposal else {}
        index = writer.material(g, material, (tag, material, json.dumps(override, sort_keys=True)),
                                override.get('ramps'), override.get('emissive'), size, override.get('mask_normalise'),
                                override.get('hue'))
        points = np.c_[points, np.ones(len(points))] @ transform.T
        points = points[:, :3]
        uv = g.accessor(primitive['attributes']['TEXCOORD_0'])
        writer.primitive(points, vertex_normals(points, triangles), uv, triangles, index)
    return world, {n.get('name'): i for i, n in enumerate(g.json['nodes'])}


def bake(row, out, proposal, size):
    writer = Writer()
    yaw = row.get('yaw_offset', 0.0)
    rotation = np.eye(4)
    c, s = np.cos(yaw), np.sin(yaw)
    rotation[:3, :3] = [[c, 0, s], [0, 1, 0], [-s, 0, c]]
    skin = row.get('skin')
    body = ROOT / row['model']
    clip = (row.get('clips') or {}).get('standing')
    prop = (proposal or {}).get(row['descriptor'], {})
    world, names = add_model(writer, body, skin, clip, rotation, prop, size, 'body')
    for number, attachment in enumerate(row.get('attachments') or []):
        node = attachment.get('node')
        anchor = world[names[node]] if node in names else np.eye(4)
        add_model(writer, ROOT / attachment['model'], skin, None, rotation @ anchor, prop, size, f'att{number}')
    writer.write(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('actors', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--proposal', type=Path)
    parser.add_argument('--only', nargs='*')
    parser.add_argument('--size', type=int, default=1024)
    parser.add_argument('--models', type=Path)
    args = parser.parse_args()
    global OVERRIDE
    OVERRIDE = args.models
    rows = yaml.safe_load(args.actors.read_text())['actors']
    proposal = json.loads(args.proposal.read_text()) if args.proposal else None
    args.out.mkdir(parents=True, exist_ok=True)
    for row in rows:
        name = row['descriptor']
        if args.only and name not in args.only:
            continue
        if proposal is not None and name not in proposal:
            continue
        target = args.out / (name.replace(' ', '_') + '.glb')
        bake(row, target, proposal, args.size)
        print('BAKED', name, target.stat().st_size // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main()
