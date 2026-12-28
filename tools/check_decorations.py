#!/usr/bin/env python3
"""List the placed and script-shown decorations that the game would not draw. For a release: run it by hand, see
packaging/RELEASE.md; no build, CI job or game start runs it.

A decoration draws nothing, without an error indoors, when its row has neither a 3D model in the manifest its map reads
(decorations.yml outdoors, indoor_decorations.yml in a .blv) nor a sprite picture that is still shipped (issue #258).
Reports, for every map of every world (scene overlays and `evt.SetSprite` names included):

- INVISIBLE: no model for that kind of map and no picture; also a script's name that is no decoration;
- MISSING FILE: the bound model is not there;
- WRONG NAME: an object of a studio-made map named like another decoration, which the game then shows instead (the
  placed name goes before the id);
- CLASH: two bindings of one name, or two bound rows with one sprite, on one map: its models do not load at all.

The original MM6-MM8 maps' nameless placeholders, markers (DontDraw), particle emitters and light-only rows are fine.
Exit status 1 when there is a finding. Usage: check_decorations.py [--assets assets_dev]"""
import argparse
import collections
import multiprocessing
from pathlib import Path
import re
import sys

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools' / 'mm_export'))
from map_export import parse_blv_file  # noqa: E402

LOADER = getattr(yaml, 'CSafeLoader', yaml.SafeLoader)
MANIFESTS = {'.odm': 'decorations.yml', '.blv': 'indoor_decorations.yml'}
ORIGINAL_WORLDS = ('mm6', 'mm7', 'mm8')   # their maps' names and ids disagree by nature; the name is right
LIGHT_ONLY = re.compile(r'xeen_reflector_')   # lights standing on a Reflector's column, which is the model
ENTITY = re.compile(r'- entity_index: \d+\s*\n\s+name: (.*)\n\s+decoration_list_id: (\d+)')
AUTHORED = re.compile(r'^\s*(?:- )?name: (.*)\n\s+decoration_list_id: (\d+)', re.M)
SET_SPRITE = re.compile(r'SetSprite\([^,()]*,[^,()]*,\s*"([^"]*)"\s*\)')


def text(path):
    return path.read_text(encoding='latin-1') if path.exists() else ''


def read_rows(path):
    for line in text(path).splitlines():
        cells = line.split('\t')
        if len(cells) >= 13 and cells[0].strip().isdigit():
            aliases = cells[14].split('|') if len(cells) > 14 else []
            yield {'id': int(cells[0]) - 1, 'name': cells[1].strip().lower(), 'flags': cells[11],
                   'sprite': int(cells[12] or 0), 'aliases': [a.strip().lower() for a in aliases if a.strip()]}


def read_pictures(path):
    """{sprite id: its frames' picture names}; the file is too large for a YAML parser to be quick."""
    pictures, current = {}, None
    for match in re.finditer(r'^\s*- sprite_id: (\d+)|texture_name: "?([^"\n]*)', text(path), re.M):
        if match[1]:
            current = pictures.setdefault(int(match[1]), set())
        elif current is not None:
            current.add(match[2].strip().lower())
    return pictures


class World:
    def __init__(self, assets, name):
        self.assets, self.name, self.root = assets, name, assets / 'worlds' / name
        rows = list(read_rows(assets / 'engine/data_tables/decoration_data.txt'))
        for table in sorted(self.root.glob('*/decoration_data.txt')):
            rows += read_rows(table)
        self.by_name = {row['name']: row for row in rows}
        self.by_id = {row['id']: row for row in rows}
        self.by_alias = {alias: row for row in rows for alias in row['aliases']}
        self.pictures = read_pictures(assets / 'engine/rendering/sprite_frame_data_common.yml')
        self.pictures.update(read_pictures(self.root / 'rendering/sprite_frame_data_world_decorations.yml'))
        self.shipped = {path.stem.lower() for folder in (assets / 'engine/sprites', self.root / 'sprites')
                        for path in folder.rglob('*.*')}
        self.bindings = {kind: self.merged(file) for kind, file in MANIFESTS.items()}

    def merged(self, file):
        """The engine's, the scenario layers' and the world's entries; a later file's replace an earlier one's."""
        entries = []
        for path in [self.assets / 'engine/models' / file,
                     *sorted(self.assets.glob('engine/layers/*/models/' + file)), self.root / 'models' / file]:
            added = (yaml.load(text(path), LOADER) or {}).get('decorations') or []
            names = {str(entry['name']).lower() for entry in added}
            entries = [entry for entry in entries if str(entry['name']).lower() not in names]
            entries += [entry for entry in added if entry.get('model')]
        return entries

    def bound(self, map_name):
        """{name: [entries]} of the map."""
        result = collections.defaultdict(list)
        for entry in self.bindings[Path(map_name).suffix]:
            if 'maps' not in entry or map_name.lower() in [name.lower() for name in entry['maps']]:
                result[str(entry['name']).lower()].append(entry)
        return result

    def resolve(self, name, number):
        """The row the game shows (DecorationTable::resolveMapDecoration)."""
        if not name:
            return None
        row = self.by_name.get(name) or self.by_id.get(number)
        if row is None or (row['name'] == 'pending' and name != 'pending'):
            row = self.by_alias.get(name, row)
        return row

    def problem(self, row, bound):
        if row is None:
            return 'INVISIBLE', 'no such decoration'
        if 'DontDraw' in row['flags'] or row['name'] == 'null' or LIGHT_ONLY.match(row['name']):
            return None
        if row['name'] in bound:
            entry = bound[row['name']][0]
            files = [entry.get(key) for key in ('model', 'animated', 'free_model')] + list(entry.get('parts') or [])
            missing = [file for file in files if file and not (self.assets / file).exists()]
            return ('MISSING FILE', ', '.join(missing)) if missing else None
        if row['sprite'] == 0:
            return None if 'Emit' in row['flags'] else ('INVISIBLE', 'no sprite and no model')
        pictures = self.pictures.get(row['sprite'], set()) - {'null', ''}
        if pictures and all(picture.startswith('atlas:') or {picture, picture + '0', picture + '1'} & self.shipped
                            for picture in pictures):
            return None
        return 'INVISIBLE', 'no model for this kind of map and no picture'


def placements(map_path, overlays):
    """(name, id) of every decoration placed on a map; an outdoor map's stand in its scene, an indoor one's in it."""
    placed = []
    if map_path.suffix == '.blv':
        placed += [(entity['name'], entity['decoration_list_id'])
                   for entity in parse_blv_file(map_path)['payload']['entities']]
    else:
        scene = text(map_path.with_suffix('.scene.yml'))
        placed += ENTITY.findall(scene)
        if len(placed) != len(re.findall(r'- entity_index: \d+\s*\n\s+name:', scene)):
            raise ValueError(f'{map_path}: an entity of its scene is not in the known form')
    for overlay in overlays:
        placed += AUTHORED.findall(text(overlay))
    return [(str(name).strip().strip('"\'').lower(), int(number)) for name, number in placed]


def check_map(world, map_path, stems):
    """[(kind, world, map, decoration, reason)] of one map."""
    stem, bound = map_path.stem, world.bound(map_path.name)
    findings, shown = [], []

    def own(path):   # `d1_mist` is an overlay of d1 unless a longer map name (d1_mist, say) claims it
        base = path.name.split('.')[0]
        return max((s for s in stems if base == s or base.startswith(s + '_')), key=len, default='') == stem

    maps = map_path.parent
    overlays = [path for path in maps.glob(stem + '_*.scene.yml') if own(path)]
    for name, number in placements(map_path, overlays):
        row = world.resolve(name, number)
        other = world.by_id.get(number)
        if (world.name not in ORIGINAL_WORLDS and row and other and row is not other
                and other['name'] != 'pending'):
            findings.append(('WRONG NAME', name, f'the map means {other["name"]}'))
        if name:
            shown.append((name, row))
    scripts = [path for folder in [world.root / 'events/maps', *world.assets.glob('engine/layers/*/events/maps')]
               for path in folder.glob(stem + '*.lua') if own(path)]
    for script in scripts:
        shown += [(name, world.by_name.get(name.lower())) for name in SET_SPRITE.findall(text(script))
                  if name not in ('', '0')]
    sprites = collections.defaultdict(set)
    for name, row in shown:
        problem = world.problem(row, bound)
        if problem:
            findings.append((problem[0], name if row is None or row['name'] == name.lower()
                             else f'{name} ({row["name"]})', problem[1]))
        elif row['name'] in bound:
            sprites[row['sprite']].add(row['name'])
            if len(bound[row['name']]) > 1:
                findings.append(('CLASH', row['name'], 'bound twice'))
    findings += [('CLASH', ' + '.join(sorted(names)), 'share one sprite')
                 for names in sprites.values() if len(names) > 1]
    return [(kind, world.name, map_path.name, name, reason) for kind, name, reason in findings], len(shown)


def check_common(world):
    """Names a world's shared scripts show: drawn on at least one kind of map."""
    findings = []
    for script in sorted((world.root / 'events/common').glob('*.lua')):
        for name in set(SET_SPRITE.findall(text(script))) - {'', '0'}:
            row = world.by_name.get(name.lower())
            problems = [world.problem(row, {str(entry['name']).lower(): [entry] for entry in entries})
                        for entries in world.bindings.values()]
            if all(problems):
                findings.append((problems[0][0], world.name, script.name, name, problems[0][1]))
    return findings


WORLDS = {}


def job(arguments):
    world, path, stems = arguments
    return check_map(WORLDS[world], path, stems)


def check(assets, workers=8):
    """([finding], maps, decorations)"""
    WORLDS.clear()
    findings, jobs = [], []
    for root in sorted(path for path in (assets / 'worlds').iterdir() if (path / 'maps').is_dir()):
        world = WORLDS[root.name] = World(assets, root.name)
        findings += check_common(world)
        maps = sorted(path for path in (root / 'maps').iterdir()
                      if path.suffix == '.blv' or (path.suffix == '.odm' and path.with_suffix('.scene.yml').exists()))
        jobs += [(root.name, path, frozenset(p.stem for p in maps)) for path in maps]
    # Forked, so the workers share the tables read above.
    with multiprocessing.get_context('fork').Pool(workers) as pool:
        results = pool.map(job, jobs, 4)
    for found, _ in results:
        findings += found
    return findings, len(jobs), sum(count for _, count in results)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    findings, maps, decorations = check(parser.parse_args().assets)
    for (kind, world, map_name, name, reason), count in sorted(collections.Counter(findings).items()):
        print(f'{kind} {world}/{map_name}: {name} x{count}: {reason}')
    print(f'{maps} maps, {decorations} decorations: {len(findings)} finding(s)')
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main())
