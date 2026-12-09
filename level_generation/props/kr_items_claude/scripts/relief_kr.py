"""Icon relief from lane T's master (designs.json `route: relief`): nearly flat items painted face-on (the playbook's
relief row: amulets, shields, body armour, a herb sprig) -> work/relief/<icon>_export.glb.

items_claude's build_icon_relief.relief() (imported, not copied: outline traced from alpha, constrained Delaunay,
rounded bevel, mirrored back) on the master's alpha scaled to SCALE x the x2 icon's opaque size, its distances (round,
spacing) scaled alike so the piece is as thick as an icon relief; the master itself, scaled to at most 1024, is the
base colour (its painted light stays, as on every icon relief). Template per design (`template`), from
build_icon_relief's TEMPLATES or EXTRA below. A design may set `relief_scale` (default SCALE): a thin sprig (wave 2's
Dewbell, its stem a few pixels wide at SCALE) is traced finer so its stems get inner vertices and thickness.
Usage: blender --background --factory-startup --python relief_kr.py -- [icon ...]   (no icons: every relief design)"""
import json
import os
import sys

import bpy
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, '..', 'items_claude', 'scripts'))
import build_icon_relief as bir  # noqa: E402
import projlib as pl  # noqa: E402

DESIGNS = json.load(open(os.path.join(HERE, 'designs.json')))
OUT = os.path.join(HERE, 'work', 'relief')
SCALE = 2.0
EXTRA = {
    'herb': {'round': 2.5, 'slope': 0.1, 'simplify': 1.0, 'spacing': 8.0, 'roughness': 0.6, 'dome': 0.05},
    'amulet_flat': {'round': 2.5, 'slope': 0.06, 'simplify': 0.8, 'spacing': 8.0, 'roughness': 0.4, 'dome': 0.1},
    # A sprig of thin stems, traced at relief_scale 5: distances scale with it (spacing 7 px; round 12.5 px, the
    # herb template's rounding in world units, so the bells are as thick as the Sunhip's hip).
    'herb_thin': {'round': 2.5, 'slope': 0.1, 'simplify': 1.0, 'spacing': 1.4, 'roughness': 0.6, 'dome': 0.05},
}


def master_images(icon, entry, scale=SCALE):
    """(alpha at scale x the x2 icon's opaque size, its canvas, the base-colour picture path)."""
    from_icon = bpy.data.images.load(entry['icon_path'], check_existing=True)
    w, h = from_icon.size
    icon_px = np.array(from_icon.pixels[:], np.float32).reshape(h, w, 4)[::-1][:, :, 3]
    ys, xs = np.nonzero(icon_px > 0.06)
    icon_side = max(xs.max() - xs.min() + 1, ys.max() - ys.min() + 1)
    master = bpy.data.images.load(entry['painting'], check_existing=True)
    mw, mh = master.size
    pixels = np.array(master.pixels[:], np.float32).reshape(mh, mw, 4)[::-1]
    a = pixels[:, :, 3]
    ys, xs = np.nonzero(a > 0.06)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    pad = int(0.04 * max(x1 - x0, y1 - y0))
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad)
    x1, y1 = min(mw, x1 + pad), min(mh, y1 + pad)
    crop = pixels[y0:y1, x0:x1]
    target = scale * icon_side
    factor = target / max(crop.shape[0], crop.shape[1])
    small_w, small_h = max(8, int(round(crop.shape[1] * factor))), max(8, int(round(crop.shape[0] * factor)))
    os.makedirs(OUT, exist_ok=True)
    # Base colour: the crop at most 1024 (Blender scales; rows back to Blender's bottom-up order).
    tex_factor = min(1.0, 1024 / max(crop.shape[0], crop.shape[1]))
    base = bpy.data.images.new(f'{icon}_base', crop.shape[1], crop.shape[0], alpha=True)
    base.pixels = crop[::-1].ravel()
    base.scale(max(8, int(crop.shape[1] * tex_factor)), max(8, int(crop.shape[0] * tex_factor)))
    base.filepath_raw = os.path.join(OUT, f'{icon}_base.png')
    base.file_format = 'PNG'
    base.save()
    small = bpy.data.images.new(f'{icon}_alpha', crop.shape[1], crop.shape[0], alpha=True)
    small.pixels = crop[::-1].ravel()
    small.scale(small_w, small_h)
    alpha = np.array(small.pixels[:], np.float32).reshape(small_h, small_w, 4)[::-1][:, :, 3]
    return alpha, base.filepath_raw, factor * 1.0


def main():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    icons = args or [d for d, e in DESIGNS.items() if e['route'] == 'relief']
    pl.WORK = OUT
    for icon in icons:
        entry = DESIGNS[icon]
        pl.reset()
        scale = entry.get('relief_scale', SCALE)
        alpha, base_path, _ = master_images(icon, entry, scale)
        name = entry.get('template', 'misc')
        template = dict(EXTRA.get(name) or bir.TEMPLATES[name])
        for key in ('round', 'spacing'):
            template[key] = template[key] * scale
        ys, xs = np.nonzero(alpha >= 0.5)
        box_entry = {'opaque_box': [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                     'canvas': [alpha.shape[1], alpha.shape[0]]}
        bm = bir.relief(alpha, box_entry, template)
        m = bpy.data.materials.new(icon)
        m.use_nodes = True
        bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        tex = m.node_tree.nodes.new('ShaderNodeTexImage')
        tex.image = bpy.data.images.load(base_path, check_existing=False)
        m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Roughness'].default_value = template['roughness']
        obj = pl.to_object(icon, bm, [m], 55)
        tris = len(obj.data.polygons)
        pl.export(obj, icon)
        print(f'RELIEF {icon}: template {name}, triangles {tris}, alpha {alpha.shape[1]} x {alpha.shape[0]}')


main()
