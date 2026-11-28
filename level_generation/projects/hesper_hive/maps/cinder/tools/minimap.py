#!/usr/bin/env python3
"""Render Cinder Reach's native minimap with the registered camera, lighting and finish of the other worlds."""
import fcntl
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image
import yaml

PROJECT = Path(__file__).resolve().parents[3]
REPO = PROJECT.parents[2]
OUT = REPO / 'output/hesper_hive'
WORLD = OUT / 'root/worlds/hesper'
MINIMAPS = REPO / 'level_generation/minimaps'
sys.path.insert(0, str(MINIMAPS))
sys.path.insert(0, str(REPO / 'tools'))
import terrain_materials as terrain
from prepare import parse_odm_file, save, sha


def render():
    map_path = WORLD / 'maps/hh_cinder.odm'
    directory = WORLD / 'terrain_materials'
    slot = PROJECT / 'tools/slot.sh'
    terrain.ASSETS = OUT / 'root'
    names = np.array(terrain.map_tiles('hesper', map_path.name))
    ground = yaml.safe_load((directory / 'hh_cinder.yml').read_text())
    data = parse_odm_file(map_path)['payload']
    sources = {}

    def source(path):
        sources[str(path.relative_to(REPO))] = sha(path)
        return path

    for path in [Path(__file__).resolve(), map_path, map_path.with_suffix('.scene.yml'), directory / 'hh_cinder.yml',
                 MINIMAPS / 'approved_recipe.json', MINIMAPS / 'approved_noise.json', MINIMAPS / 'render.py',
                 MINIMAPS / 'finish.py']:
        source(path)
    materials = {}
    for model in data['bmodels']:
        for face in model['faces']:
            name = face['texture_name'].lower()
            if face['attributes'] & 0x2000 or len(face['vertex_indices']) < 3 or name in materials:
                continue
            path = source(WORLD / 'textures_x2' / (name + '.png'))
            with Image.open(path) as image:
                materials[name] = dict(path=str(path), logical_size=[n // 2 for n in image.size])

    weights = np.concatenate([np.asarray(Image.open(source(directory / name)).convert('RGBA'))
                              for name in ground['weights']], axis=2).astype(np.float32) / 255
    size = len(weights)
    color = np.zeros((size, size, 3), np.float32)
    for channel, entry in enumerate(ground['layers'][:ground['weighted_layers']]):
        library = entry['library']
        base = (PROJECT / 'art/terrain/work/src' if library == 'hh_ember_crust'
                else REPO / 'assets_source/engine/terrain_materials')
        repeat = max(2, round(entry['repeat'] * size / 65536))
        tile = Image.open(source(base / library / 'albedo_height.png')).convert('RGB')
        patch = np.asarray(tile.resize((repeat, repeat), Image.Resampling.BOX))
        pixels = np.arange(size) % repeat
        color += patch[pixels[:, None], pixels] * np.asarray(entry['tint'], np.float32) * weights[..., channel, None]
    texels = ground['texels_per_cell']
    lava = np.asarray(Image.open(source(REPO / 'assets_source/worlds/mm8/terrain_x2/hdlav000.png'))
                      .convert('RGB').resize((texels, texels), Image.Resampling.BOX))
    cells = color.reshape(128, texels, 128, texels, 3).transpose(0, 2, 1, 3, 4)
    cells[names == 'lavtyl'] = lava
    for name in np.unique(names):
        edge = directory / 'liquid_edges' / (name + '.png')
        if edge.is_file():
            mask = np.asarray(Image.open(source(edge)).convert('L').resize((texels, texels),
                                                                          Image.Resampling.BOX))[..., None] / 255
            cells[names == name] = cells[names == name] * (1 - mask) + lava * mask

    revision = hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest()[:16]
    work = OUT / 'O/minimap' / revision
    out = work / 'map'
    out.mkdir(parents=True, exist_ok=True)
    entry = dict(world='hesper', map=map_path.name, name='Cinder Reach', directory='map', x2_size=[1024, 1024])
    if not (out / 'export.json').exists():
        for name in ('approved_recipe.json', 'approved_noise.json'):
            shutil.copy2(MINIMAPS / name, work / name)
        save(work / 'scope.json', {'records': [entry]})
        Image.fromarray(np.clip(color, 0, 255).astype(np.uint8)).save(out / 'terrain.png')
        save(out / 'scene.json', dict(height_map=data['height_map'], bmodels=data['bmodels'], materials=materials))
        save(out / 'sources.json', {'sources': sources})
        subprocess.run([slot, '16', 'blender', '-b', '--factory-startup', '--threads', '8', '--python-exit-code', '1',
                        '--python', MINIMAPS/'render.py', '--', '--workspace', work], check=True)
        subprocess.run([slot, '4', sys.executable, MINIMAPS/'finish.py', '--workspace', work], check=True)
    result = out / 'x2.png'
    assert Image.open(result).size == (1024, 1024)
    for target in (PROJECT / 'art/ui/install/icons_x2', WORLD / 'icons_x2'):
        shutil.copy2(result, target / 'hh_cinder.png')
    print(result)


if __name__ == '__main__':
    with (OUT / 'locks/hh_cinder.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        render()
