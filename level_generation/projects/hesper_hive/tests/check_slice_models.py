#!/usr/bin/env python3
"""Check the mounted Hesper cast, decorations and drops against the actual cooked GLBs."""
from functools import cache
from pathlib import Path
import sys

import yaml

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools'))
from cook_models import COOKED_EXTRAS, read_glb

ROOT = REPO / 'output/hesper_hive/root'
WORLD = ROOT / 'worlds/hesper'


def table_keys(name):
    lines = (WORLD / 'data_tables' / (name + '.txt')).read_text().splitlines()
    return {line.split('\t')[1] for line in lines if line.split('\t', 1)[0].isdigit()}


def check():
    errors = []
    textures = set()

    def require(condition, message):
        if not condition:
            errors.append(message)

    @cache
    def model(relative):
        path = ROOT / relative
        require(path.is_relative_to(WORLD), f'borrowed model {relative}')
        if not path.is_file():
            errors.append(f'missing model {relative}')
            return {}
        doc, _ = read_glb(path.read_bytes())
        require(COOKED_EXTRAS in doc['asset'].get('extras', {}), f'uncooked model {relative}')
        for image in doc.get('images', []):
            texture = path.parent / image.get('uri', '')
            require(texture.suffix == '.oytex' and texture.is_file(), f'{relative} missing texture {texture.name}')
            textures.add(texture)
        return doc

    def bindings(file, group, key, expected):
        rows = yaml.safe_load((WORLD / file).read_text())[group]
        names = [row[key] for row in rows]
        require(len(set(names)) == len(names), f'{file} has duplicate {key} entries')
        for name in sorted(expected.symmetric_difference(names)):
            errors.append(f'{file} and its world table disagree on {name}')
        return rows

    actors = bindings('models/actors.yml', 'actors', 'descriptor', table_keys('monster_descriptors'))
    for actor in actors:
        doc = model(actor['model'])
        if not doc:
            continue
        label = actor['descriptor']
        nodes = {n.get('name') for n in doc['nodes']}
        animations = {a['name'] for a in doc.get('animations', [])}
        variants = {v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])}
        if actor.get('skin'):
            require(actor['skin'] in variants, f"{label} missing skin {actor['skin']}")
        clips = [*actor['clips'].values(), *actor.get('script_clips', {}).values()]
        clips += [actor['animation'][role] for role in ('run', 'cast') if role in actor.get('animation', {})]
        for clip in set(clips):
            require(clip in animations, f'{label} missing animation {clip}')
        for attachment in actor.get('attachments', []):
            model(attachment['model'])
            require(attachment['node'] in nodes, f"{label} missing attachment node {attachment['node']}")

    decorations = table_keys('decoration_data')
    for file in ('decorations.yml', 'indoor_decorations.yml'):
        for row in bindings('models/' + file, 'decorations', 'name', decorations):
            model(row['model'])
            for part in row.get('parts', []):
                asset = model(part)
                if row['name'] in ('hh_spoils_cage', 'hh_breach_cache'):
                    clips = {clip['name'] for clip in asset.get('animations', [])}
                    require({'open', 'close'} <= clips, f'{part} needs the chest open and close clips')
    items = bindings('world_items/items.yml', 'items', 'icon', table_keys('items'))
    for item in items:
        model(item['model'])
        require((WORLD / 'icons_x2' / (item['icon'] + '.png')).is_file(), f"missing inventory art {item['icon']}")
    print(f'{len(actors)} actor bindings, {len(decorations)} decorations, {len(items)} drops, '
          f'{model.cache_info().currsize} models, {len(textures)} cooked textures')
    for error in errors:
        print(error, file=sys.stderr)
    return not errors


if __name__ == '__main__':
    sys.exit(0 if check() else 1)
