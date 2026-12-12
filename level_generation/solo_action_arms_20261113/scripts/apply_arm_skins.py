#!/usr/bin/env python3
"""Carry the approved arm materials onto a fresh animation bake before installing it."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from cook_models import image_bytes, read_glb, write_glb  # noqa: E402
from cook_model_geometry import accessor_array  # noqa: E402
from split_attachment import add_view  # noqa: E402


def main(bake, output):
    source = ROOT / 'assets_source/engine/view_model/arms.glb'
    if output.resolve() in (source.resolve(), bake.resolve()):
        raise ValueError('Write the skinned arms to a separate export')
    skins, data = read_glb(source.read_bytes())
    arms, binary = read_glb(bake.read_bytes())
    variants = 'KHR_materials_variants'
    if variants in arms.get('extensionsUsed', []):
        raise ValueError('Expected the plain human arm bake')
    for mesh, original in zip(arms['meshes'], skins['meshes'], strict=True):
        for part, old in zip(mesh['primitives'], original['primitives'], strict=True):
            uv = accessor_array(arms, binary, part['attributes']['TEXCOORD_0'])
            old_uv = accessor_array(skins, data, old['attributes']['TEXCOORD_0'])
            if mesh['name'] != original['name'] or uv.shape != old_uv.shape or not (uv == old_uv).all():
                raise ValueError('The race skins need the original hand and forearm UVs')
            part.setdefault('extensions', {})[variants] = old['extensions'][variants]
    arms.setdefault('extensionsUsed', []).append(variants)
    arms.setdefault('extensions', {})[variants] = skins['extensions'][variants]
    blob = bytearray(binary)
    for key in ('images', 'textures', 'materials'):
        if arms[key] != skins[key][:len(arms[key])]:
            raise ValueError(f'The human bake and race skins have different base {key}')
    for index in range(len(arms['images']), len(skins['images'])):
        view = add_view(arms, blob, image_bytes(skins, data, index))
        arms['images'].append(dict(skins['images'][index], bufferView=view))
    arms['textures'] = skins['textures']
    arms['materials'] = skins['materials']
    arms['buffers'][0]['byteLength'] = len(blob)
    output.write_bytes(write_glb(arms, bytes(blob)))


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
