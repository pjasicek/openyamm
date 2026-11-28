#!/usr/bin/env python3
"""Write Vharakesh's route scenario (route.yml) from gen.py and the installed scene, and check the kind arrival.

route.yml: from Kreegfall through the Brimstone Gap (the jaw gate, Break the Gap Fort's bit set) to Vharakesh's Gap
mouth; the kind arrival; along the Shelf's roads to the D08, D09 and D10 doors and the Ruins; the shut west pass; the
three Wards broken (Break the Crown), the passes open; Hornholt mustered and annihilated (the treasury opens); every
Crown door D11-D14 (D14 after Kill the Ship); each door entered and the party set back at its named arrival (the
dungeons' exits name those points), back through the Gap to Kreegfall.

    python3 tools/gen_playtests.py     (after build.py --maps vharakesh; prints the arrival check)
"""
import math
import sys
from pathlib import Path

import yaml

MAP = Path(__file__).resolve().parents[1]
REPO = MAP.parents[4]
sys.path.insert(0, str(MAP))
import gen  # noqa: E402

STEM = 'hh_vharakesh.odm'
SCENE = REPO / 'output/hesper_hive/root/worlds/hesper/maps/hh_vharakesh.scene.yml'
HEADER = '# Written by maps/vharakesh/tools/gen_playtests.py from gen.py and the installed scene; do not edit.\n'


def at(cell, lift=0):
    x, y = gen.cell_to_map(cell)
    return x, y, gen.ground_z(cell) + lift


def walk_to(cell, radius=360, timeout=180):
    x, y, z = at(cell)
    return {'walk_to': {'x': x, 'y': y, 'z': z, 'z_tolerance': 900, 'radius': radius, 'timeout_seconds': timeout,
                        'clear_hostiles': 3000}}


def follow(line, step=5.0):
    out = []
    for a, b in zip(line, line[1:]):
        n = max(1, int(math.ceil(gen.dist(a, b) / step)))
        for k in range(1, n + 1):
            out.append((a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n))
    return out


def near(cell, radius=900, stem=STEM):
    x, y = gen.cell_to_map(cell)
    return {'assert': {'map': stem, 'party_position': {'x': x, 'y': y, 'radius': radius}}}


def arrival(code):
    return gen.arrival_cell(code)


def pose(cell, toward, lift=8):
    x, y, z = at(cell, lift)
    tx, ty = gen.cell_to_map(toward)
    return {'set_pose': {'map': STEM, 'x': x, 'y': y, 'z': z, 'yaw': round(math.atan2(ty - y, tx - x), 4),
                         'pitch': -0.12}}


def enter_and_back(code):
    """Face the door from its arrival, click it (the dungeon loads), then stand at the named arrival again."""
    to, door, facing, title = gen.DUNGEONS[code]
    cell = arrival(code)
    x, y, z = at(cell, 8)
    dx, dy = gen.FACE_OUT[facing]
    n = math.hypot(dx, dy)
    front = (door[0] + dx / n * 0.8, door[1] + dy / n * 0.8)
    save = f'saves/vo_before_{code}.oysav'
    out = [{'note': f'{code.upper()}: {title}; in, then back to the door by a save (the console cannot move maps here)'},
           pose(front, door), {'save_game': {'name': f'vo_before_{code}', 'path': save}},
           {'advance_runtime': {'seconds': 0.4}},
           {'console': {'line': f'event {door_event(title)}'}},
           {'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
           {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
           {'select_topic': {'match_label': 'OK'}},
           {'advance_runtime': {'seconds': 1, 'follow_map_move': True}},
           {'assert': {'map': to}},
           {'load_game': {'path': save}},
           {'advance_runtime': {'seconds': 1}},
           near(front, 400)]
    return out


def door_event(title):
    """The map event of a door by its title in the installed map Lua (Studio numbers events per build). The route runs
    it by id: V-L's door models take the click on their `door` part, which a pose at the door cell does not always hit
    (the Hellforge's frame answered with its hint, round r1)."""
    import re
    lua = (REPO / 'output/hesper_hive/root/worlds/hesper/events/maps/hh_vharakesh.lua').read_text()
    found = re.findall(r'RegisterEvent\((\d+), "' + re.escape(title) + r'", function', lua)
    if not found:
        raise SystemExit(f'no event titled {title!r} in the installed map Lua')
    return int(found[0])


def actors_by_group():
    scene = yaml.safe_load(SCENE.read_text())
    groups, positions = {}, []
    for actor in scene['initial_state']['actors']:
        groups.setdefault(actor['group'], []).append(actor['actor_index'])
        positions.append(actor)
    return groups, positions


def arrival_check(positions):
    """The kind arrival (MAP2_PLAN): at most two monsters within reach of the Gap mouth for the first minute. Reach:
    what a hostile could close in a minute at a fast walk is far beyond the map's spacing; we count actors within
    7,500 units (about 15 cells: the pods and the first patrols lie farther) that are not hidden."""
    ax, ay = gen.cell_to_map(gen.ARRIVAL)
    close = []
    for actor in positions:
        pos = actor['position']
        p = (pos['x'], pos['y'])
        if actor['attributes'] & 0x10000:     # placed hidden (Hornholt's garrison)
            continue
        d = math.hypot(p[0] - ax, p[1] - ay)
        if d < 7500:
            close.append((round(d), actor.get('monster_id') or actor.get('monster'), actor['group']))
    return sorted(close)


def route():
    groups, positions = actors_by_group()
    fort = (128.2, 33)
    fx, fy = gen.cell_to_map(fort)
    steps = [
        {'new_game_flow': {'start_map': 'hh_kreegfall.odm'}},
        {'setup_shortcut': {'kind': 'immortal', 'value': True}},
        {'advance_runtime': {'seconds': 1.0}},
        {'note': 'Kreegfall: Break the Gap Fort done; the jaw gate opens on Vharakesh'},
        {'console': {'line': 'qbit set 120055'}},
        {'set_pose': {'map': 'hh_kreegfall.odm', 'x': fx, 'y': fy, 'z': 1224, 'yaw': 0.0, 'pitch': 0.0}},
        {'advance_runtime': {'seconds': 0.5}},
        {'press_interact': {'expect': {'kind': 'event_target'}}},
        {'advance_runtime': {'seconds': 2, 'follow_map_move': True}},
        near(gen.ARRIVAL, 600),
        {'note': 'The first landing lights Web beacon 3'},
        {'assert': {'qbit_set': [120056]}},
        {'note': 'Vharakesh plays its one track, the old Hesper\'s "The Crown" (H-101; KE\'s music_track assert)'},
        {'assert': {'music_track': 93012}},
        {'note': 'The map\'s cinematics file loads (H-79\'s crater shot; its play is tests/vo_crater_shot.yml)'},
        {'console': {'line': 'cinematic list', 'expect_contains': 'crater_shot'}},
    ]
    for index in groups.get(gen.G_GAP, []):
        steps.append({'assert': {'actor_visible': {'actor_index': index, 'dead': False, 'hidden': False}}})
    R = gen.ROADS

    def leg(note, line, end=None):
        steps.append({'note': note})
        for cell in follow(line):
            steps.append(walk_to(cell))
        if end:
            steps.append(near(end))

    leg('Out of the Gap mouth past the relay post to the Shelf fork', R['gap'][1:])
    leg('North on the forge road and up the ramp to the Hellforge (D08)', R['forge'][1:] + [arrival('d08')],
        arrival('d08'))
    steps += enter_and_back('d08')
    leg('North down the Wyrm road to the Roost (D09)', R['wyrm'][1:] + [arrival('d09')], arrival('d09'))
    steps += enter_and_back('d09')
    leg('Back south past the forge and over the Geyser span to the terraces',
        list(reversed(R['wyrm']))[1:] + R['forge_path'][::-1][1:], R['forge_path'][0])
    leg('Down the terraces road to the Shelf fork', [(63, 69), (66, 74), (58, 90), (48, 104), (48, 112)])
    leg('East over the ruins bridge into the Ruins of the Eaten, to the Archive spire', R['shelf'][1:4] + R['ruins'][1:3]
        + R['spire'][1:], (85.8, 120))
    leg('Out along the coast and over the rib causeway to the Storm Spire (D10)',
        list(reversed(R['spire']))[1:] + R['ruins'][3:] + R['causeway'][1:-1] + [arrival('d10')], arrival('d10'))
    steps += enter_and_back('d10')
    leg('Back to the shore, north on the Shelf road to the south pass, shut by the Crown Shield',
        [(108, 103), (104, 106.5), (92, 114), (76, 112), (70, 102.5), (76, 100.5), (96, 92), (102, 85), (102, 82)])
    shield = [gen.cog(t) for t in ('thing:crown_shield_dome', 'thing:crown_curtain_s', 'thing:crown_curtain_w')]
    steps.append({'note': 'The Crown Shield stands: the dome and both pass curtains drawn'})
    steps.append({'assert': {'sprite_shown': shield}})
    steps.append({'note': 'The shield holds: from the curtain, a step north stays south of it'})
    steps.append(walk_to((102, 80.4), radius=300))
    sx, sy = gen.cell_to_map((102, 80.4))
    steps.append({'assert': {'map': STEM, 'party_position': {'x': sx, 'y': sy, 'radius': 500}}})
    steps.append({'note': 'Silence the Guns: the six turrets (group 60)'})
    for index in groups.get(gen.G_TURRETS, []):
        steps.append({'damage_actor': {'actor_index': index, 'amount': 1000000, 'skip_dead': True}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps.append({'assert': {'qbit_set': [120012]}})
    steps.append({'note': 'Wards I and II (map 1) and III (D10): Break the Crown, the shield falls, Hornholt musters'})
    for bit in (120005, 120070, 120071, 120016, 120017, 120054):
        steps.append({'console': {'line': f'qbit set {bit}'}})
    x, y, z = at((102, 81), 8)
    steps.append(pose((102, 81), (102, 70)))
    steps.append({'save_game': {'name': 'vo_crown', 'path': 'saves/vo_crown.oysav'}})
    steps.append({'load_game': {'path': 'saves/vo_crown.oysav'}})      # the map loads again: the hooks run
    steps.append({'advance_runtime': {'seconds': 2}})
    steps.append({'assert': {'qbit_set': [120071, 120054]}})
    steps.append({'note': 'The crown hook ran (V-W Hesper.callMapHook -> the map event "hook:crown")'})
    steps.append({'console': {'line': 'lua if evt.GetMapVar([[hh_hook_crown_ran]], 0) < 1 then error([[hook crown did not run]]) end', 'expect_contains': 'Lua ran'}})
    steps.append({'note': 'Break the Crown: the dome and both pass curtains are gone'})
    steps.append({'assert': {'sprite_hidden': shield}})
    leg('Through the south pass over the lava ring into the Crown', [(102, 80.4), (102, 78), (102, 75), (102, 72),
                                                                    (102, 70.5)],
        (102, 70.5))
    garrison = [i for g in range(gen.G_GARRISON, gen.G_GARRISON + len(gen.GARRISON)) for i in groups.get(g, [])]
    if garrison:
        steps.append({'assert': {'actor_visible': {'actor_index': garrison[0], 'hidden': False}}})   # mustered (walk_to's clear_hostiles may already have killed it)
    steps.append({'note': 'Hornholt plays the map\'s one track (H-101: no battle area)'})
    steps.append({'assert': {'music_track': 93012}})
    steps.append({'note': 'Annihilate Hornholt: the garrison (groups 150-171) and the six brood hearts'})
    for index in garrison:
        steps.append({'damage_actor': {'actor_index': index, 'amount': 1000000, 'skip_dead': True}})
    for g in range(gen.G_HEARTS, gen.G_HEARTS + 6):
        for index in groups.get(g, []):
            steps.append({'damage_actor': {'actor_index': index, 'amount': 1000000, 'skip_dead': True}})
    steps.append({'advance_runtime': {'seconds': 2}})
    steps.append({'assert': {'qbit_set': [120026, 120121, 120126, 120057]}})
    steps.append({'note': 'Hornholt razed (120057): still the map\'s one track (H-101)'})
    steps.append({'assert': {'music_track': 93012}})
    steps.append({'note': 'Each heart snapped its spire (hook:spire x6) and the raze ran (hook:raze)'})
    steps.append({'console': {'line': 'lua if evt.GetMapVar([[hh_hook_spire_ran]], 0) < 6 then error([[hook spire did not run]]) end', 'expect_contains': 'Lua ran'}})
    steps.append({'console': {'line': 'lua if evt.GetMapVar([[hh_hook_raze_ran]], 0) < 1 then error([[hook raze did not run]]) end', 'expect_contains': 'Lua ran'}})
    leg('Up the avenue through the square to the crater lip and round to the hive-ship (D13)',
        R['avenue'][1:] + [(99.5, 56), (104, 56.5), arrival('d13')], arrival('d13'))
    steps += enter_and_back('d13')
    leg('West round the crater to the Demon Gate (D11)', [(104, 56.5), (96.5, 54), (93.5, 48), (90, 45.5), (88, 44.5),
                                                         arrival('d11')], arrival('d11'))
    steps += enter_and_back('d11')
    leg('Up the palace ramp to the Forsaken Palace (D12)', [(88, 44.5)] + R['palace'][2:] + R['palace_ramp'][1:-1]
        + [arrival('d12')], arrival('d12'))
    steps += enter_and_back('d12')
    leg('Down and round the crater\'s east lip to the Brood Throne shaft (D14)',
        list(reversed(R['palace_ramp']))[1:] + [(100, 36), (104, 35.5), (110, 36), (113.5, 40), (113.5, 42.5)] + [arrival('d14')], arrival('d14'))
    steps.append({'note': 'Kill the Ship (D13): the Descent opens'})
    steps.append({'console': {'line': 'qbit set 120027'}})
    steps.append({'advance_runtime': {'seconds': 1}})
    steps += enter_and_back('d14')
    steps.append({'note': 'Back to Kreegfall through the Gap: the return gate in the canyon'})
    steps.append(pose((27.2, 122), (25, 122)))
    steps.append({'advance_runtime': {'seconds': 0.5}})
    steps.append({'press_interact': {'expect': {'kind': 'event_target'}}})
    steps.append({'advance_runtime': {'seconds': 2, 'follow_map_move': True}})
    steps.append({'assert': {'map': 'hh_kreegfall.odm', 'party_position': {'x': 23552, 'y': 24064, 'radius': 700}}})
    return {'id': 'hesper.vharakesh.route', 'title': 'Vharakesh: from Kreegfall through the Gap, the Shelf, the '
            'Crown and every door, and back', 'world': 'mm6', 'mode': 'faithful', 'steps': steps}, positions


def dump(path, data):
    path.write_text(HEADER + yaml.safe_dump(data, sort_keys=False, width=120))


if __name__ == '__main__':
    data, positions = route()
    dump(MAP / 'route.yml', data)
    close = arrival_check(positions)
    print(f'wrote route.yml ({len(data["steps"])} steps); visible actors within 7,500 of the arrival: {close}')
