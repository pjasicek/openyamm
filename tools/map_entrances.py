#!/usr/bin/env python3
"""Writes a world's map entrances table: where its outdoor maps lead into dungeons, for the entrance markers of the
minimap and the journal map (game/tables/MapEntranceTable.h).

    python3 -I tools/map_entrances.py --world hesper [--out PATH] [--check]

A world opts in with a `map_entrances` table contribution in its world.yml ({table: map_entrances, idDomain: maps,
mode: append, path: data_tables/map_entrances.txt}); a world without one shows no markers. The tool reads the world's
installed outdoor maps (assets_dev/worlds/<world>/maps/*.odm with their .scene.yml) and their scripts
(events/maps/<stem>.lua):
  - an entrance is a map script event that moves the party into an indoor map (evt.MoveToMap to a .blv, or an
    exported enter_dungeon action);
  - its position is the centre of the BModel faces and entities of the map that carry the event (the scene yml's
    interactive faces when the map has one); events into the same dungeon within MergeDistance of each other are one
    entrance (a gate drawn in several states);
  - events no face or entity carries are printed and left out.
The marker's name is the target map's map_stats name; the Label column, empty here, may name it otherwise.
Positions are world coordinates. --out writes elsewhere; --check exits non-zero when that file differs from what the
tool would write. A world built by its own generator calls map_entrances() and table_text() instead (Hesper:
level_generation/projects/hesper_hive/world/tools/build_world.py).
"""

import argparse
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from tools.mm_export.map_export import parse_odm_file  # noqa: E402

import yaml  # noqa: E402

WORLDS = REPO / 'assets_dev' / 'worlds'
# Events into one dungeon closer than this (world units, one terrain tile) mark one entrance.
MERGE_DISTANCE = 512.0

EVENT_START = re.compile(r'^(RegisterEvent|ReplaceMapEvent)\((\d+),', re.M)
ACTION_LINE = re.compile(r'^\s*\[(\d+)\] = \{ kind = "([a-z_]+)"(.*)\},?$', re.M)
MOVE_TO_MAP = re.compile(r'evt\.MoveToMap\([^)]*"([^"]+\.blv)"', re.I)


def script_targets(script):
    """Event id -> set of indoor maps (lowercase) the event moves the party into."""
    targets = defaultdict(set)
    source = script.read_text(errors='replace')
    for match in ACTION_LINE.finditer(source):
        target = re.search(r'targetMap = "([^"]+\.blv)"', match.group(3), re.I)
        if target and match.group(2) == 'enter_dungeon':
            targets[int(match.group(1))].add(target.group(1).lower())
    starts = [(m.start(), int(m.group(2))) for m in EVENT_START.finditer(source)]
    for index, (start, event) in enumerate(starts):
        end = starts[index + 1][0] if index + 1 < len(starts) else len(source)
        for target in MOVE_TO_MAP.findall(source[start:end]):
            targets[event].add(target.lower())
    return targets


def event_points(odm):
    """Event id -> [(x, y)]: the centres of the faces and the entities that carry the event."""
    payload = parse_odm_file(odm)['payload']
    face_events = {}
    for model in payload['bmodels']:
        for face in model['faces']:
            face_events[(model['index'], face['index'])] = face.get('cog_triggered_number') or 0
    entities = payload.get('entities') or []
    scene_path = odm.with_suffix('.scene.yml')
    if scene_path.exists():
        scene = yaml.load(scene_path.read_text(), Loader=yaml.CSafeLoader)
        interactive = ((scene.get('bmodel_faces') or {}).get('interactive_faces')) or []
        face_events = {(f['bmodel_index'], f['face_index']): f.get('cog_triggered_number') or 0 for f in interactive}
        entities = scene.get('entities') or []
    result = defaultdict(list)
    for model in payload['bmodels']:
        vertices = model['vertices']
        for face in model['faces']:
            event = face_events.get((model['index'], face['index']), 0)
            if event:
                points = [vertices[i] for i in face['vertex_indices'][:face['vertex_count']]]
                result[event].append((sum(p['x'] for p in points) / len(points),
                                      sum(p['y'] for p in points) / len(points)))
    for entity in entities:
        position = entity.get('position') or {}
        for key in ('event_id_primary', 'event_id_secondary'):
            event = entity.get(key) or 0
            if event and 'x' in position:
                result[event].append((position['x'], position['y']))
    return result


def map_entrances(world):
    """Rows [map, event, x, y, target, label] of every outdoor map of the world, and the events left out."""
    rows = []
    left_out = []
    for odm in sorted((WORLDS / world / 'maps').glob('*.odm')):
        script = WORLDS / world / 'events' / 'maps' / (odm.stem + '.lua')
        if not script.exists():
            continue
        targets = script_targets(script)
        if not targets:
            continue
        points = event_points(odm)
        found = []  # (target, [events], [points])
        for event in sorted(targets):
            hits = points.get(event)
            if not hits:
                left_out.append(f'{odm.name} event {event} into {sorted(targets[event])}: on no face or entity')
                continue
            centre = (sum(p[0] for p in hits) / len(hits), sum(p[1] for p in hits) / len(hits))
            for target in sorted(targets[event]):
                merged = next((f for f in found if f[0] == target
                               and math.dist(f[2][0], centre) <= MERGE_DISTANCE), None)
                if merged is None:
                    found.append((target, [event], [centre]))
                else:
                    merged[1].append(event)
                    merged[2].append(centre)
        for target, events, centres in found:
            x = round(sum(c[0] for c in centres) / len(centres))
            y = round(sum(c[1] for c in centres) / len(centres))
            rows.append([odm.name.lower(), min(events), x, y, target, ''])
    rows.sort(key=lambda row: (row[0], row[4], row[1]))
    return rows, left_out


def table_text(rows):
    """The table's header line and rows (a world's own generator adds its note above)."""
    lines = ['\t'.join(['Map', 'Event', 'X', 'Y', 'Target map', 'Label'])]
    lines += ['\t'.join(str(cell) for cell in row) for row in rows]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--world', required=True, help='the world package id (assets_dev/worlds/<id>)')
    parser.add_argument('--out', type=Path, help='where to write (default the package data_tables/map_entrances.txt)')
    parser.add_argument('--check', action='store_true', help='fail when the file on disk is out of date')
    args = parser.parse_args()

    output = args.out or WORLDS / args.world / 'data_tables' / 'map_entrances.txt'
    rows, left_out = map_entrances(args.world)
    text = (f'# Generated by tools/map_entrances.py --world {args.world} from the world\'s outdoor maps and their '
            'scripts: do not edit, rerun the tool after a map change.\n' + table_text(rows))

    for reason in left_out:
        print(f'  left out {reason}')

    if args.check:
        current = output.read_text() if output.exists() else ''
        if current != text:
            print(f'{output} is out of date: run python3 -I tools/map_entrances.py --world {args.world}')
            return 1
        print(f'{output} is up to date')
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_name(output.name + '.tmp')
    temporary.write_text(text)
    temporary.chmod(0o644)
    temporary.replace(output)
    print(f'wrote {output}: {len(rows)} entrances')
    return 0


if __name__ == '__main__':
    sys.exit(main())
