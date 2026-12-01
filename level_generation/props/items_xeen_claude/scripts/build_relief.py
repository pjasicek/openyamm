"""Body armour of the contributed armour ladder (route relief, classify.py) as the engine's accepted icon relief
(level_generation/props/items_claude/scripts/build_icon_relief.py, template `armour`: a plate with a concave back
resting on its rim, dome 0.22, rolled 3 degrees), textured with the contributor's HD original instead of the x2 icon.

The original is trimmed to its opaque box. The relief's outline comes from it resampled so its longest side is the
installed x2 icon's (206 px: the engine template's thickness profile is in x2 pixels), placed in the top left of a
power-of-two canvas; the base colour is the same original at 4x that size (1024 canvas), its colours pushed outward
into the transparent pixels (make_icon_textures.py's dilation: the outline samples just outside the painting, mips
never reach the background). The painted light stays, as on every engine relief. The binding's length (classify.py:
the icon rule x 1.3, the engine armour family's scale) sets the world size.
Writes work/relief/<design>_alpha.png, <design>_texture.png, <design>.json and <design>_export.glb (the install
source, install_xeen.py).
Usage: python3 -I scripts/build_relief.py [<design> ...]     (no designs: every relief design of designs.json; runs
       Blender on itself for the meshes: blender --background --python scripts/build_relief.py -- build <design>...)"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(HERE, 'work', 'relief')
DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
TEXTURE_SCALE = 4


def prepare(design):
    import numpy as np
    from PIL import Image
    from scipy import ndimage
    entry = DESIGNS[design]
    original = Image.open(entry['painting']).convert('RGBA')
    original = original.crop(original.getchannel('A').point(lambda alpha: 255 if alpha > 8 else 0).getbbox())
    with Image.open(entry['icon_path']) as icon:
        side = max(icon.getchannel('A').point(lambda alpha: 255 if alpha > 16 else 0).getbbox()[2:])
    scale = side / max(original.size)
    width, height = round(original.width * scale), round(original.height * scale)
    canvas = 1 << (max(width, height) - 1).bit_length()
    alpha = Image.new('RGBA', (canvas, canvas))   # the relief reads the alpha channel (alpha_of)
    alpha.paste(original.resize((width, height), Image.LANCZOS), (0, 0))
    alpha.save(os.path.join(OUT, f'{design}_alpha.png'))
    big = canvas * TEXTURE_SCALE
    texture = np.zeros((big, big, 4), np.uint8)
    texture[:height * TEXTURE_SCALE, :width * TEXTURE_SCALE] = np.array(
        original.resize((width * TEXTURE_SCALE, height * TEXTURE_SCALE), Image.LANCZOS))
    known = texture[:, :, 3] >= 128
    rgb = texture[:, :, :3].astype(np.float32)
    for _ in range(8 * TEXTURE_SCALE):
        total = np.zeros_like(rgb)
        count = np.zeros(known.shape, np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            shifted = np.roll(np.roll(known, dy, 0), dx, 1)
            total += np.roll(np.roll(rgb * known[:, :, None], dy, 0), dx, 1) * shifted[:, :, None]
            count += shifted
        grow = ~known & (count > 0)
        rgb[grow] = total[grow] / count[grow][:, None]
        known |= grow
    if not known.all():
        _, (rows, columns) = ndimage.distance_transform_edt(~known, return_indices=True)
        rgb = rgb[rows, columns]
    Image.fromarray(np.clip(rgb + 0.5, 0, 255).astype(np.uint8), 'RGB').save(
        os.path.join(OUT, f'{design}_texture.png'))
    manifest = {'canvas': [canvas, canvas], 'opaque_box': [0, 0, width, height], 'length': entry['length'],
                'original': os.path.relpath(entry['painting'], REPO), 'texture': [big, big]}
    with open(os.path.join(OUT, f'{design}.json'), 'w') as handle:
        json.dump(manifest, handle, indent=1)
    print('PREPARED', design, width, height, canvas)


def build(designs):
    import bpy
    sys.path.insert(0, os.path.join(HERE, '..', 'items_claude', 'scripts'))
    import build_icon_relief as relief_builder
    pl = relief_builder.pl
    pl.WORK = OUT
    template = relief_builder.TEMPLATES['armour']
    for design in designs:
        pl.reset()
        entry = json.load(open(os.path.join(OUT, f'{design}.json')))
        alpha = relief_builder.alpha_of(os.path.join(OUT, f'{design}_alpha.png'))
        bm = relief_builder.relief(alpha, entry, template)
        material = bpy.data.materials.new(design)
        material.use_nodes = True
        bsdf = next(n for n in material.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        texture = material.node_tree.nodes.new('ShaderNodeTexImage')
        texture.image = bpy.data.images.load(os.path.join(OUT, f'{design}_texture.png'), check_existing=True)
        material.node_tree.links.new(texture.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = template['roughness']
        obj = pl.to_object(design, bm, [material], 55)
        obj.data.calc_loop_triangles()
        print('BUILT', design, len(obj.data.loop_triangles), 'triangles')
        pl.export(obj, design)


def main():
    if '--' in sys.argv:
        arguments = sys.argv[sys.argv.index('--') + 1:]
        build(arguments[1:])
        return
    designs = sys.argv[1:] or [d for d, e in DESIGNS.items() if e['route'] == 'relief']
    os.makedirs(OUT, exist_ok=True)
    for design in designs:
        prepare(design)
    subprocess.run(['blender', '--background', '--python', os.path.abspath(__file__), '--', 'build'] + designs,
                   check=True)


main()
