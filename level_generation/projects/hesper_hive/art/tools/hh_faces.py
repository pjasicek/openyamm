#!/usr/bin/env python3
"""Publish cooked Hesper faces under the native BLV's ten-byte texture keys."""
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

WORK = Path(__file__).resolve().parents[1] / 'textures/work'
SOURCE = WORK / 'stage/worlds/hesper'
TARGET = WORK / 'runtime/worlds/hesper'
RUNTIME_NAMES = {
    'hh_flesh_wall': 'hh_fleshwl', 'hh_flesh_calm': 'hh_fleshcm', 'hh_flesh_floor': 'hh_fleshfl',
    'hh_chitin_panel': 'hh_chitpan', 'hh_chitin_floor': 'hh_chitfl', 'hh_chitin_girder': 'hh_chitgir',
    'hh_basalt_rough': 'hh_basraw', 'hh_basalt_dressed': 'hh_basblk', 'hh_obsidian_floor': 'hh_obsflr',
    'hh_bone': 'hh_bone', 'hh_horn': 'hh_horn', 'hh_lava_crust': 'hh_lavacrt', 'hh_ember_grate': 'hh_grate',
    'hh_scorched_iron': 'hh_wariron', 'hh_membrane': 'hh_skin', 'hh_door_jaw': 'hh_jawdoor',
    'hh_door_iris': 'hh_iris', 'hh_alloy_wall': 'hh_alloywl', 'hh_alloy_floor': 'hh_alloyfl',
    'hh_alloy_trim': 'hh_alloytr', 'hh_armoury_lamp': 'hh_alloylt', 'hh_wardray': 'hh_wardray',
    'hh_graft': 'hh_graft', 'hh_alloy_hatch': 'hh_hatch',
    # Map 2, Vharakesh (lane V-T).
    'hh_sulphur_crust': 'hh_sulphur', 'hh_glass_cliff': 'hh_glascl', 'hh_hull_buried': 'hh_hullbur',
    'hh_alloy_overgrown': 'hh_alovgwl', 'hh_alloy_floor_overgrown': 'hh_alovgfl', 'hh_alloy_window': 'hh_alwin',
    'hh_bonegilt': 'hh_bonegld', 'hh_obsidian_gilt': 'hh_obsgilt', 'hh_portal': 'hh_portal',
    'hh_resin_floor': 'hh_resinfl', 'hh_spire_vent': 'hh_spirevn', 'hh_molten_flow': 'hh_molten',
    'hh_forge_iron': 'hh_forgeir', 'hh_ivory': 'hh_ivory', 'hh_coil_trim': 'hh_coiltr',
    # Map 2's dark twins (art/tools/hh_dark_twin.py, lane V-O2): map 1 keeps the originals.
    'hh_chitin_girder_dark': 'hh_chitgdk',
    'hh_alloy_vault': 'hh_vault',
    # Lane V-DL (dungeon look pass, art/tools/hh_vdl_tex.py): obsidian with molten seams, darker veined membrane.
    'hh_obsidian_ember': 'hh_obsembr', 'hh_flesh_veined': 'hh_fleshvn',     # the Archive spire's round vault door (specs.yml, lane V-O2)
    # The Demon Gate's turning vortex: frame 0 is hh_portal (the sequence's name), frames 1-15 (hh_tex.py vortex,
    # art/texture_frames_hesper.txt).
    **{f'hh_portal_f{i:02}': f'hh_portl{i:02}' for i in range(1, 16)},
    # Lane BT: MM6 Hive's wall button for every switch (hh_tex.py hive_button; MM6's hvtrim1 face, hvwl3 sides).
    'hh_hive_button': 'hh_hvbtn', 'hh_hive_button_side': 'hh_hvbtns',
}
WALL_VARIANTS = {'hh_armoury_lamp': ('hh_alloy_wall',), 'hh_graft': ('hh_alloy_wall', 'hh_flesh_wall')}


def publish_join_relief():
    """Keep the adjoining plate or flesh's cooked relief wherever its paint continues across a face."""
    import numpy as np
    from PIL import Image
    from scipy.ndimage import gaussian_filter

    repo = WORK.parents[5]
    sys.path.insert(0, str(repo / 'tools'))
    import surface_materials as sm

    source = WORK.parent / 'source'
    settings = sm.world_settings(source, 'hesper')
    classes = sm.load_classes()

    def planes(name):
        colour, _, _, layers = sm.compute_maps(source, 'hesper', name, classes, settings[name])
        return colour[..., :3], layers

    # The ordinary cook measures depth and roughness per painting. Inherited material must keep its old response.
    donors = {name: planes(name) for name in ('hh_alloy_wall', 'hh_flesh_wall')}
    with tempfile.TemporaryDirectory(dir=WORK) as scratch:
        jobs = []
        outputs = []
        for name, bases in WALL_VARIANTS.items():
            colour, layers = planes(name)
            for base in bases:
                paint, bare = donors[base]
                repeats = (1, colour.shape[1] // paint.shape[1], 1)
                same = (colour == np.tile(paint, repeats)).all(axis=2)
                # Blend only through the edge of the authored fixture or overgrowth.
                coverage = gaussian_filter(same.astype(np.float32), 5, mode='wrap')
                weight = np.clip((coverage - 0.75) * 4, 0, 1)[..., None]
                for layer, original in zip(layers, bare, strict=True):
                    layer[:] = np.rint(layer * (1 - weight) + np.tile(original, repeats) * weight)
            for suffix, layer in zip(('_n', '_d'), layers, strict=True):
                png = Path(scratch) / f'{name}{suffix}.png'
                Image.fromarray(layer).save(png)
                target = Path(scratch) / (RUNTIME_NAMES[name] + suffix + '.oytex')
                outputs.append(target)
                size = max(layer.shape[:2]) // sm.MAP_REDUCTION
                digest = hashlib.sha256(layer.tobytes()).hexdigest()[:16]
                jobs.append('\t'.join(map(str, (png, target, 'bc7', 'linear', 0, 1, size, 1, digest, 'model'))))
        batch = Path(scratch) / 'jobs.tsv'
        batch.write_text('\n'.join(jobs) + '\n')
        subprocess.run([repo / 'build/game/openyamm_model_texture_cook', batch], check=True)
        for output in outputs:
            output.replace(TARGET / 'surface_materials_x4' / output.name)


def publish():
    assert len(set(RUNTIME_NAMES.values())) == len(RUNTIME_NAMES)
    assert all(len(key.encode('ascii')) <= 10 for key in RUNTIME_NAMES.values())
    for folder, suffix in [('textures_x4', '.oytex'), ('textures_x2', '.png'),
                           ('surface_materials_x4', '_n.oytex'), ('surface_materials_x4', '_d.oytex')]:
        (TARGET / folder).mkdir(parents=True, exist_ok=True)
        for source, key in RUNTIME_NAMES.items():
            if folder == 'surface_materials_x4' and source in WALL_VARIANTS:
                continue
            shutil.copy2(SOURCE / folder / (source + suffix), TARGET / folder / (key + suffix))
    publish_join_relief()
    glow = Path('surface_materials_x4/glow_hesper.txt')
    lines = (SOURCE / glow).read_text().splitlines()
    # The original lamp supplies the fixture in hh_armoury_lamp. Only its wall-mounted painting is installed.
    published = [line if not line or line.startswith('#') else RUNTIME_NAMES[line]
                 for line in lines if line != 'hh_alloy_light']
    (TARGET / glow).write_text('\n'.join(published) + '\n')


if __name__ == '__main__':
    publish()
