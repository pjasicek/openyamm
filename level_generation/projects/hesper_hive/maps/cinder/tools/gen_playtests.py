#!/usr/bin/env python3
"""Write maps/cinder/playtest.yml (the walk) and playtest_combat.yml (the encounters) from gen.py's layout.

    python3 tools/gen_playtests.py            (after tools/heights.py has read the last build)

The walk covers arrival on the Gate Mesa, the ramp and rock arch, all four dungeon doors in both directions,
the two closed-pass messages and the rib bridge.
The combat walk: Beachhead (the mesa picket killed completes its Directive), a pod's kill sets its QBit, a vent spits
its swarm, a meteor drop summons a squad, Ashjaw comes out at night.
"""
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import gen  # noqa: E402

YAW = {'e': 0.0, 'n': math.pi / 2, 'w': math.pi, 's': 3 * math.pi / 2, 'nw_hull': 2.094}
EXIT_POSES = {'hh_d01.blv': (0, -265, 4.7124), 'hh_d02.blv': (-144, -910, 4.7124),
              'hh_d03.blv': (-58, -838, 4.639601), 'hh_d05.blv': (0, -2079, 4.712389)}


def z_at(cell):
    return gen.ground_z(cell)


def walk(cell, timeout=180, radius=192, clear=3000, z=None):
    x, y = gen.cell_to_map(cell)
    return {'walk_to': {'x': x, 'y': y, 'z': z if z is not None else z_at(cell), 'z_tolerance': 700,
                        'radius': radius, 'timeout_seconds': timeout, 'clear_hostiles': clear}}


def pose(cell, facing, z=None, pitch=0.0):
    x, y = gen.cell_to_map(cell)
    return {'set_pose': {'map': 'hh_cinder.odm', 'x': x, 'y': y, 'z': z if z is not None else z_at(cell),
                         'yaw': round(YAW[facing], 4), 'pitch': pitch}}


def door(steps, name, stand, facing, blv, via=()):
    steps.append({'note': f'{name}: walk to its door and use it'})
    for cell in via:
        steps.append(walk(cell))
    steps.append(walk(stand, radius=128))
    steps.append(pose(stand, facing))
    steps.append({'advance_runtime': {'seconds': 0.5}})
    steps.append({'press_interact': {'expect': {'kind': 'event_target'}}})
    def arrive(destination):
        return [{'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
                {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
                {'select_topic': {'match_label': 'OK'}},
                {'advance_runtime': {'seconds': 1.5, 'follow_map_move': True}},
                {'assert': {'map': destination}}]

    x, y, yaw = EXIT_POSES[blv]
    steps += arrive(blv)
    steps += [{'set_pose': {'map': blv, 'x': x, 'y': y, 'z': 0, 'yaw': yaw, 'pitch': 0}},
              {'advance_runtime': {'seconds': 0.3}}, {'press_interact': {'expect': {'kind': 'event_target'}}}]
    steps += arrive('hh_cinder.odm')
    x, y = gen.cell_to_map(stand)
    steps.append({'assert': {'party_position': {'x': x, 'y': y, 'radius': 240}}})
    steps.append({'advance_runtime': {'seconds': 0.3}})


def text_click(steps, name, stand, facing, message, pitch=0.0):
    steps.append({'note': f'{name}: its text'})
    steps.append(walk(stand, radius=160))
    steps.append(pose(stand, facing, pitch=pitch))
    steps.append({'advance_runtime': {'seconds': 0.5}})
    steps.append({'press_interact': {'expect': {'kind': 'event_target'}}})
    steps.append({'play_lua': {'source': f'local line = status(); assert(line:find("{message}", 1, true), line)'}})
    steps.append({'advance_runtime': {'seconds': 0.3}})


def start(title, ident):
    ax, ay = gen.cell_to_map(gen.ARRIVAL)
    return {
        'id': ident, 'title': title, 'world': 'mm6', 'mode': 'faithful',
        'steps': [
            {'new_game_flow': {'start_map': 'hh_cinder.odm'}},
            {'setup_shortcut': {'kind': 'immortal', 'value': True}},
            {'advance_runtime': {'seconds': 1.0}},
            {'assert': {'map': 'hh_cinder.odm'}},
            {'assert': {'party_position': {'x': ax, 'y': ay, 'radius': 256}}},
        ]}


def walk_test():
    t = start('Cinder Reach: the arrival, the routes, every dungeon door, the closed passes', 'hesper.cinder.walk')
    s = t['steps']
    s.append({'note': 'Down the ramp off the Gate Mesa, over the rock arch, past the crater'})
    for cell in [(82, 66), (78, 66), (75, 66.5), (75, 68), (69, 68), (63, 71), (56, 72), (50, 69.5)]:
        s.append(walk(cell))
    door(s, 'D02 The Kennels', (36.375, 57.40625), 'n', 'hh_d02.blv', via=[(46, 66.5), (45, 63)])
    door(s, 'D01 Imp Crucible', (43, 54.072265625), 'n', 'hh_d01.blv', via=[(40, 56)])
    door(s, 'D03 The Derelict', gen.DERELICT_DOOR, 'nw_hull', 'hh_d03.blv', via=[(34, 51), (32, 44), (33, 38)])
    door(s, 'D05 Hall of Sins', (67.875, 33.90625), 'n', 'hh_d05.blv', via=[(44, 32), (52, 33), (58, 35), (59.5, 39), (64, 39.5), (67.5, 38.5)])
    text_click(s, 'The creep wall over the Creepmire pass', (58, 22.875), 'n',
               'Living creep seals the pass to the Creepmire.')
    s.append({'note': 'Back south over the rib bridge to the east road and the Brimstone Gap'})
    for cell in [(58, 27), (57, 31), (58, 35), (59.5, 39), (64, 39.5), (68, 39), (72, 39.5), (77, 38), (80, 41), (80, 45), (80, 49), (79, 52),
                 (86, 50.5), (93, 49)]:
        s.append(walk(cell))
    text_click(s, 'The Brimstone Gap', (gen.GAP_BOWL[0] - 0.5, gen.GAP_BOWL[1]), 'e',
               'The lava has taken the road east to the Brimstone Shelf.', pitch=-0.35)
    return t


def combat_test():
    t = start('Cinder Reach: Beachhead, a pod, a vent, a meteor drop, Ashjaw at night', 'hesper.cinder.combat')
    s = t['steps']
    s += [{'console': {'line': 'actor remaining', 'expect_contains': 'hh_cinder.odm'}},
          {'assert': {'actor_count': {'min': 100}}}]
    s += [{'note': 'Beachhead: the picket on the mesa is hostile; killing it completes the Directive (QBit 120001)'},
          {'play_lua': {'source': "if qbit(120001) then error('Beachhead set before the fight') end"}},
          *[{'damage_actor': {'actor_index': index, 'amount': 100000}} for index in range(8)],
          {'advance_runtime': {'seconds': 1.0}},
          {'play_lua': {'source': "if not qbit(120001) then error('Beachhead not complete after the mesa') end"}}]
    def group_empty(group, empty):
        condition = f'evt.CheckMonstersKilled(1, {group}, 0, true)'
        if not empty:
            condition = 'not ' + condition
        return {'lua_event': {'source': f'assert({condition}, "unexpected living actors in group {group}")'}}

    s += [{'note': 'The crater pod hatches a pair. Killing the pod permanently stops this brood.'},
          pose((gen.PODS[0][0] - 1, gen.PODS[0][1]), 'e'), {'advance_runtime': {'seconds': 42}},
          group_empty(61, False), {'damage_actor': {'actor_index': 8, 'amount': 100000}},
          {'advance_runtime': {'seconds': 1}}, {'assert': {'qbit_set': [120101]}},
          {'clear_hostiles': {'radius': 3000, 'min': 2}}, {'advance_runtime': {'seconds': 42}}, group_empty(61, True)]
    v = gen.VENTS[2]
    s.append({'note': 'Imp vent 3 on the south crack: a swarm when the party comes close'})
    s += [pose((v[0] - 1, v[1]), 'e'), {'advance_runtime': {'seconds': 5}}, group_empty(53, False),
          {'clear_hostiles': {'radius': 3000, 'min': 6}}, group_empty(53, True),
          {'advance_runtime': {'seconds': 5}}, group_empty(53, False)]
    s.append({'note': 'A meteor drop within 150 s: a squad at a site 1400-5000 from the party'})
    s.append(pose((64, 74), 's'))
    s += [{'clear_hostiles': {'radius': 8000}},
          {'advance_runtime': {'seconds': 155.0}}, group_empty(71, False),
          {'clear_hostiles': {'radius': 6000, 'min': 3}},
          {'note': 'A night arrival exposes Ashjaw. Its named kill completes the Marked directive.'},
          {'assert': {'actor_visible': {'actor_index': 32, 'name': 'Ashjaw', 'hidden': True}}},
          {'console': {'line': 'time set 21:05'}}, {'load_map': {'map': 'hh_cinder.odm'}},
          {'advance_runtime': {'seconds': 0.5}},
          {'assert': {'actor_visible': {'actor_index': 32, 'name': 'Ashjaw', 'hidden': False}}},
          {'damage_actor': {'actor_index': 32, 'amount': 100000}}, {'advance_runtime': {'seconds': 1}},
          {'assert': {'qbit_set': [120023]}}]
    return t


def main():
    for name, test in [('playtest.yml', walk_test()), ('playtest_combat.yml', combat_test())]:
        text = '# Written by maps/cinder/tools/gen_playtests.py from gen.py and heights.json; do not edit.\n'
        text += yaml.safe_dump(test, sort_keys=False, width=120)
        (HERE / name).write_text(text)
        print(f'wrote {name} ({len(test["steps"])} steps)')


if __name__ == '__main__':
    main()
