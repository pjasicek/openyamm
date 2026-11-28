"""Check Hesper's decoration event keys, chest assignments, scripted visibility and Ward beam faces."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import subprocess

import yaml


PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]


def check(studio, root, dungeon):
    stem = 'hh_' + dungeon
    world = root / 'worlds/hesper'
    scene = yaml.safe_load((world / 'maps' / (stem + '.scene.yml')).read_text())
    native = json.loads(subprocess.check_output([studio, 'export', world / 'maps' / (stem + '.blv')]))['map']
    keys = defaultdict(list)
    for index, entity in enumerate(native['entities']):
        keys[entity['event_id_primary'] or index].append(entity['name'])
    for key, names in keys.items():
        if len(names) != 1:
            raise ValueError(f'{stem}: native decoration key {key} belongs to {names}')
    source = PROJECT / 'maps' / dungeon
    project = yaml.safe_load((source / 'wiring.yml').read_text())
    script = (world / 'events/maps' / (stem + '.lua')).read_text()
    registered = dict(re.findall(r'^-- (evt:\w+)\n(.*?)(?=^-- evt:|\Z)', script, re.MULTILINE | re.DOTALL))
    switches = 0
    for event in project['events']:
        expected = []
        for effect in event.get('effects', []):
            for action, value in [('hide', 0), ('show', 1)]:
                target = effect.get(action)
                if isinstance(target, str) and target.startswith('deco:'):
                    expected.append((target.removeprefix('deco:'), value))
        actual = []
        for cog, value in re.findall(r'evt\.SetSprite\((\d+), (\d+)\)', registered.get(event['id'], '')):
            actual.append((keys[int(cog)][0], int(value)))
        if actual != expected:
            raise ValueError(f'{stem}: {event["id"]} switches {actual}, expected {expected}')
        switches += len(actual)
    objects = yaml.safe_load((source / 'objects.yml').read_text())
    locks = yaml.safe_load((source / 'ids.lock.yml').read_text())
    model_name = 'hh_breach_cache' if dungeon == 'd03' else 'hh_spoils_cage'
    rows = {v[1]: int(v[0]) - 1 for v in (line.split('\t') for line in
            (world / 'data_tables/decoration_data.txt').read_text().splitlines()) if v[0].isdigit()}
    containers = {c['container_id']: c for c in scene['loot_containers']}
    chest_events = {e['source']: e['id'] for e in project['events'] if e['preset'] == 'chest'}
    assert len(objects['chests']) == len(containers) == (3 if dungeon == 'd03' else 4), stem
    for chest in objects['chests']:
        key = chest['id']
        entity = native['entities'][locks['decorations'][key]]
        container = containers[locks['containers'][key]]
        event = chest_events[key]
        assert entity['name'] == key and entity['decoration_list_id'] == rows[model_name], (stem, key)
        assert entity['position'] == [container['position'][axis] for axis in 'xyz'], (stem, key)
        assert entity['event_id_secondary'] == locks['events'][event], (stem, key)
        assert f"evt.OpenChest({container['container_id']})" in registered[event], (stem, key)
        assert not any(f['cog_triggered'] == entity['event_id_secondary'] for f in native['faces']), (stem, key)
    targets = {v['id'].split(':')[1]: v['of'].split(':')[1] for v in objects.get('destructibles', [])
               if v['of'].startswith('deco:')}
    for item in scene.get('destructibles', []):
        if item.get('decoration_cog'):
            actual = keys[item['decoration_cog']][0]
            if actual != targets[item['name']]:
                raise ValueError(f'{stem}: breaking {item["name"]} hides {actual}')
    if dungeon == 'd05':
        # Both the live cinematic cue and the spent-on-load event hide the beam's faces alone.
        cues = yaml.safe_load((world / 'maps' / (stem + '.cinematics.yml')).read_text())['cinematics']['ward_falls']['cues']
        event = int(re.search(r'RegisterEvent\((\d+)', registered['evt:beam_down'])[1])
        assert any(cue.get('event') == event for cue in cues)
        for id_ in ('evt:beam_down', 'evt:ward_spent'):
            cog = int(re.search(r'evt\.SetFacetBit\((\d+), FaceAttribute.Invisible, 1\)', registered[id_])[1])
            assert {f['texture'] for f in native['faces'] if f['cog_number'] == cog} == {'hh_wardray'}
    print(f'{stem}: {len(keys)} unique native decoration keys, {len(containers)} {model_name} chests, {switches} visibility changes, '
          f'{len(targets)} destructible decoration targets')


def check_field(root):
    world = root / 'worlds/hesper'
    scene = yaml.safe_load((world / 'maps/hh_cinder.scene.yml').read_text())
    locks = yaml.safe_load((PROJECT / 'maps/cinder/ids.lock.yml').read_text())
    script = (world / 'events/maps/hh_cinder.lua').read_text()
    entities = {e['event_id_secondary']: e for e in scene['entities'] if e['decoration_list_id'] == 3014}
    assert len(entities) == len(scene['initial_state']['chests']) == 8
    for source, number in locks['containers'].items():
        event = 'evt:' + source.removeprefix('chest:')
        assert entities[locks['events'][event]]['name'] == 'hh_spoils_cage'
        assert re.search(r'^-- ' + re.escape(event) + r'\nRegisterEvent\(' + str(locks['events'][event])
                         + r', [^\n]+\n\s*evt.OpenChest\(' + str(number) + r'\)', script, re.MULTILINE)
    print('hh_cinder: 8 Spoils Cages on the original decoration and container numbers')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--studio', type=Path, default=REPO / 'openyamm-studio/build-hesper/oymap')
    args = parser.parse_args()
    check_field(args.root)
    for dungeon in ('d01', 'd02', 'd03', 'd05'):
        check(args.studio, args.root, dungeon)
