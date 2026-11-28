#!/usr/bin/env python3
"""Write Kreegfall's two scenarios from gen.py, heights.json and the installed scene (actor indices by group).

    walk.yml       the arrival, down the ramp and along the roads to every dungeon door and the closed Gap fort
    encounter.yml  Beachhead, a pod, a vent's swarm, an egg cluster's hatch, Raze Ashgate, the Creep beacon, Ashjaw

Run after an install: python3 tools/gen_playtests.py
"""
import math
import sys
from pathlib import Path

import yaml

MAP = Path(__file__).resolve().parents[1]
REPO = MAP.parents[4]
sys.path.insert(0, str(MAP))
import gen

STEM = 'hh_kreegfall.odm'
SCENE = REPO / 'output/hesper_hive/root/worlds/hesper/maps/hh_kreegfall.scene.yml'
HEADER = '# Written by maps/kreegfall/tools/gen_playtests.py from gen.py and the installed scene; do not edit.\n'


def at(cell, lift=0):
    x, y = gen.cell_to_map(cell)
    return x, y, gen.ground_z(cell) + lift


def walk_to(cell, radius=320, timeout=180):
    x, y, z = at(cell)
    return {'walk_to': {'x': x, 'y': y, 'z': z, 'z_tolerance': 900, 'radius': radius, 'timeout_seconds': timeout,
                        'clear_hostiles': 3000}}


def follow(line, step=5.0):
    """Waypoints every `step` cells along a polyline (its own points kept)."""
    out = []
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.ceil(gen.dist(a, b) / step)))
        for k in range(1, n + 1):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return out


def at_door(code, radius=1300):
    to, door, facing, title = gen.DUNGEONS[code]
    x, y = gen.cell_to_map(door)
    return {'assert': {'map': STEM, 'party_position': {'x': x, 'y': y, 'radius': radius}}}


def start(title, key):
    x, y = gen.cell_to_map((round(gen.ARRIVAL[0]), round(gen.ARRIVAL[1])))
    return {'id': f'hesper.kreegfall.{key}', 'title': title, 'world': 'mm6', 'mode': 'faithful',
            'steps': [{'new_game_flow': {'start_map': STEM}},
                      {'setup_shortcut': {'kind': 'immortal', 'value': True}},
                      {'advance_runtime': {'seconds': 1.0}},
                      {'assert': {'map': STEM, 'party_position': {'x': x, 'y': y, 'radius': 256}}}]}


def walk():
    s = start('Kreegfall: from Gate Mesa along the roads to every dungeon door and the closed Gap fort', 'walk')
    steps = s['steps']
    R = gen.ROADS

    def leg(note, line, door=None):
        steps.append({'note': note})
        for cell in follow(line):
            steps.append(walk_to(cell))
        if door:
            steps.append(at_door(door))

    leg('Down the mesa ramp, past the crater to Ashgate\'s west gate',
        R['mesa'] + R['ramp'][1:] + R['camp_west'][1:])
    leg('Inside Ashgate to the crucible chimney (D01)', [(63.5, 94), (67, 93.5), (70, 92.6)], 'd01')
    leg('Across the square to the kennel hive (D02)', [(70, 92.6), (76, 95.5), (82.2, 98)], 'd02')
    leg('Out of the north gate to the Hall of Sins (D05)', [(82.2, 98), (77, 89), (76, 82.5)] + R['camp_north'][1:-1]
        + [(80.75, 65.4)], 'd05')
    leg('East to the Derelict on the Rift (D03)', [(80.75, 65.4), (86, 70)] + R['hall_east'][:-1] + [(121.5, 92.5), (122.6, 92)],
        'd03')
    leg('North over the sinew bridge to the Spawning Pits (D04)',
        [(122.6, 92), (120.5, 92.5), (118, 89)] + R['east'][1:5] + [(116, 49.6)], 'd04')
    leg('Up the canyon to the Gap fort: its jaw gate stays shut', [(116, 49.6)] + R['clutch_link'][1:]
        + R['east'][5:-1] + [(127.6, 33)])
    gx, gy = gen.cell_to_map(gen.FORT_GATE)
    steps.append({'note': 'The fort holds: the party is still west of the curtain wall'})
    x, y = gen.cell_to_map((127.6, 33))
    steps.append({'assert': {'map': STEM, 'party_position': {'x': x, 'y': y, 'radius': 400}}})
    leg('Back west along the Mere road to the Leviathan\'s skull (D07)',
        [(127.6, 33), (127, 37), (124, 44), (118.5, 54), (116, 49)] + list(reversed(R['creep_east']))[1:]
        + R['mere'][1:-1] + [(98, 36.5), (98, 34), (98, 32.4)], 'd07')
    leg('West along the Creep Ridge, between the fossil and the Mere, to the Gullet (D06)',
        [(98, 32.4), (98, 36.5), (93, 36), (86, 35.9), (76, 35.9), (66, 36.2), (58, 38.5), (50, 40.5), (46.5, 42.5),
         (44.1, 37.4)], 'd06')
    return s


def actors_by_group():
    scene = yaml.safe_load(SCENE.read_text())
    groups = {}
    for actor in scene['initial_state']['actors']:
        groups.setdefault(actor['group'], []).append(actor['actor_index'])
    return groups


def interact(cell, toward, z_lift=0):
    x, y, z = at(cell, 8 + z_lift)
    tx, ty = gen.cell_to_map(toward)
    yaw = round(math.atan2(ty - y, tx - x), 4)
    return [{'set_pose': {'map': STEM, 'x': x, 'y': y, 'z': z, 'yaw': yaw, 'pitch': -0.12}},
            {'advance_runtime': {'seconds': 0.4}},
            {'press_interact': {'expect': {'kind': 'event_target'}}},
            {'advance_runtime': {'seconds': 0.5}}]


def encounter():
    s = start('Kreegfall: Beachhead, a pod, a vent, an egg cluster, Raze Ashgate, the Creep beacon, Ashjaw', 'encounter')
    steps = s['steps']
    groups = actors_by_group()
    total = sum(len(v) for v in groups.values())
    steps.append({'assert': {'actor_count': {'min': total - 5}}})
    # The user (2026-11-25): the arrival is two Kreegan Troopers, no ambush.
    assert len(groups[gen.G_MESA]) == 2, f'Beachhead has {len(groups[gen.G_MESA])} actors, not 2'
    steps.append({'note': 'Beachhead: two Kreegan Troopers on Gate Mesa (group 1)'})
    for index in groups[gen.G_MESA]:
        steps.append({'assert': {'actor_visible': {'actor_index': index, 'dead': False, 'hidden': False}}})
    for index in groups[gen.G_MESA]:
        steps.append({'damage_actor': {'actor_index': index, 'amount': 100000, 'skip_dead': True}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps.append({'assert': {'qbit_set': [120001, 120050]}})
    steps.append({'note': 'Pod 1 burns (QBit 120101); the Lantern counts 1 of 12'})
    steps.append({'damage_actor': {'actor_index': groups[gen.G_PODS][0], 'amount': 100000}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps.append({'assert': {'qbit_set': [120101], 'qbit_clear': [120006]}})
    steps.append({'note': 'Imp vent 1 spits six Cinderlings when the party comes near'})
    x, y, z = at((gen.VENTS[0][0] + 1.5, gen.VENTS[0][1]), 8)
    steps.append({'set_pose': {'map': STEM, 'x': x, 'y': y, 'z': z, 'yaw': 3.1416, 'pitch': 0}})
    steps.append({'advance_runtime': {'seconds': 6}})
    steps.append({'assert': {'actor_count': {'min': total + 4}}})
    steps.append({'clear_hostiles': {'radius': 3000}})
    steps.append({'note': 'Egg cluster 1 hatches four Brood as the party passes'})
    x, y, z = at((gen.EGG_CLUSTERS[0][0], gen.EGG_CLUSTERS[0][1] + 1.2), 8)
    steps.append({'set_pose': {'map': STEM, 'x': x, 'y': y, 'z': z, 'yaw': 1.5708, 'pitch': 0}})
    steps.append({'advance_runtime': {'seconds': 5}})
    steps.append({'assert': {'actor_count': {'min': total + 8}}})
    steps.append({'clear_hostiles': {'radius': 3000}})
    steps.append({'note': 'Raze Ashgate: every defender (group 43) and the four brood tents'})
    for index in groups[gen.G_ASHGATE]:
        steps.append({'damage_actor': {'actor_index': index, 'amount': 100000, 'skip_dead': True}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps.append({'assert': {'qbit_clear': [120007]}})
    for tent in gen.TENTS:
        steps += interact((tent[0], tent[1] + 0.6), tent)
        steps.append({'clear_hostiles': {'radius': 2500}})
    steps.append({'advance_runtime': {'seconds': 6}})
    steps.append({'assert': {'qbit_set': [120007]}})
    steps.append({'note': "Ashgate's first cask opens after the raze (+4 Might to the active member)"})
    steps += interact((gen.CASKS[0][0][0], gen.CASKS[0][0][1] - 0.6), gen.CASKS[0][0])
    steps.append({'note': 'The Creep beacon stays dark until its creep (group 44) is gone'})
    steps += interact((gen.CREEP_BEACON[0], gen.CREEP_BEACON[1] + 0.8), gen.CREEP_BEACON)
    steps.append({'assert': {'qbit_clear': [120052]}})
    for index in groups[gen.G_CREEP]:
        steps.append({'damage_actor': {'actor_index': index, 'amount': 100000, 'skip_dead': True}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps += interact((gen.CREEP_BEACON[0], gen.CREEP_BEACON[1] + 0.8), gen.CREEP_BEACON)
    steps.append({'assert': {'qbit_set': [120052]}})
    steps.append({'note': 'Ashjaw comes out at night in Glassfall'})
    ashjaw = groups[gen.G_ASHJAW][0]
    steps.append({'assert': {'actor_visible': {'actor_index': ashjaw, 'hidden': True}}})
    steps.append({'console': {'line': 'time set 21:05'}})
    steps.append({'advance_runtime': {'seconds': 2}})
    steps.append({'assert': {'actor_visible': {'actor_index': ashjaw, 'hidden': False, 'dead': False}}})
    steps.append({'damage_actor': {'actor_index': ashjaw, 'amount': 100000}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps.append({'assert': {'qbit_set': [120023]}})
    return s


def dump(path, data):
    path.write_text(HEADER + yaml.safe_dump(data, sort_keys=False, width=120))


if __name__ == '__main__':
    dump(MAP / 'walk.yml', walk())
    dump(MAP / 'encounter.yml', encounter())
    print('wrote walk.yml encounter.yml')
