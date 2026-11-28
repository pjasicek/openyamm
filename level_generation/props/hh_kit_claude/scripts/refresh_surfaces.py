#!/usr/bin/env python3
"""Repaint an accepted Hesper export while preserving its approved distance meshes and effect cards."""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

from landmark_detail import add_detail, BONE, detail_tile, KIT, REPO, SURFACES
from cook_models import read_glb, write_glb

sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_overseer_claude/scripts'))
from glb import Glb


def refresh(name, source, output):
    spec = json.loads((KIT / 'props.json').read_text())[name]
    if spec.get('surface_pixels') != 4096:
        raise ValueError(f'{name} has no large-surface cook')
    model = Glb(source)
    maps = KIT / 'work' / name / 'maps'
    mode = spec.get('detail_surface')
    replacements = {key: (maps / (key + '.png')).read_bytes() for key in ('basecolor', 'normal')}
    if mode == 'landmark':
        replacements['emissive'] = (maps / 'emissive.png').read_bytes()
    existing_detail = any('openyamm_surface_detail' in m.get('extras', {}) for m in model.doc['materials'])
    if existing_detail:
        for label, *sample in ([BONE] if mode == 'bone' else SURFACES):
            tile, centre, across, down, _, contrast = sample
            replacements['hh_detail_' + label.lower()] = detail_tile(tile, centre, across, down, contrast)

    changed = False
    for i, image in enumerate(model.doc['images']):
        if image['name'] in replacements:
            data = replacements.pop(image['name'])
            if model.view_bytes(image['bufferView']) != data:
                model.set_image(i, data)
                changed = True
    if replacements:
        raise ValueError(f'{name} has no source images for {list(replacements)}')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as scratch:
        staged = Path(scratch) / output.name
        if changed:
            model.save(staged)
        else:
            shutil.copyfile(source, staged)
        if mode and not existing_detail:
            doc, binary = read_glb(staged.read_bytes())
            staged.write_bytes(write_glb(doc, add_detail(doc, binary, name, mode)))
        staged.replace(output)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('name')
    cli.add_argument('--source', type=Path, help='accepted source export to update')
    cli.add_argument('--output', type=Path, help='destination of the refreshed export')
    args = cli.parse_args()
    export = KIT / 'export' / (args.name + '.glb')
    refresh(args.name, args.source or export, args.output or export)
