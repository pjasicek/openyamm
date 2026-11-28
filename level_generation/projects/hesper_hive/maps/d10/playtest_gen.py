#!/usr/bin/env python3
"""Writes D10's walking scenario (playtest.yml) and the H-55 jump test (jump_test.yml) from ids.lock.yml, so event,
door and map-variable numbers follow the built map (lane V-D1). Run after a build that changed the lock."""
import os

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
lock = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml')))
EV, DOOR, VAR = lock['events'], lock['doors'], lock['map_vars']
M = 'hh_d10.blv'


def walk(x, y, z, r=128, t=90, clear=1500):
    step = {'x': x, 'y': y, 'z': z, 'radius': r, 'timeout_seconds': t}
    if clear:
        step['clear_hostiles'] = clear
    return {'walk_to': step}


def lua(src):
    return {'play_lua': {'source': src}}


def click_door(evt, door, what):
    return lua(f'click({EV[evt]}); wait(2)\n'
               f'if door_state({DOOR[door]}) ~= "open" then error("{what} did not open: " .. door_state({DOOR[door]})) end')


def loot(evt, what):
    return lua(f'local g = gold()\nloot_chest({EV[evt]})\nif gold() <= g then error("{what} held no gold") end')


def var(name, value, what):
    return lua(f'if mapvar({VAR[name]}) ~= {value} then error("{what}: " .. tostring(mapvar({VAR[name]}))) end')


def south_ramp(z0):
    return [walk(-1056, -500, z0 + 128), walk(-1056, -1056, z0 + 256), walk(0, -1056, z0 + 256),
            walk(1056, -1056, z0 + 256), walk(1056, -500, z0 + 448)]


def north_ramp(z0):
    return [walk(1056, 500, z0 + 128), walk(1056, 1056, z0 + 256), walk(0, 1056, z0 + 256),
            walk(-1056, 1056, z0 + 256), walk(-1056, 500, z0 + 448)]


steps = [
    {'new_game_flow': {'start_map': M}},
    {'assert': {'map': M}},
    {'setup_shortcut': {'kind': 'immortal', 'value': True}},
    {'assert_mechanism': {'id': DOOR['door:bulkhead'], 'state': 'closed'}},
    {'note': 'The hatch, the base landing, the machine gallery to the Grounding Room and its secret crawl.'},
    walk(-1600, 0, 0), walk(-1056, 0, 0), walk(-1056, 600, 0), walk(-600, 1056, 0), walk(600, 1056, 0),
    walk(1056, 600, 0), walk(1056, 0, 0),
    click_door('evt:crawl_door', 'door:crawl', "the crawl's machine panel"),
    walk(1600, 0, 0, r=96), loot('evt:chest_crawl', 'the Maintenance Crawl'),
    {'note': 'The Capacitor Bank behind its Ancient hatch.'},
    walk(1056, 0, 0), walk(1056, 600, 0), walk(0, 1056, 0),
    click_door('evt:bank_door', 'door:bank', 'the bank hatch'),
    walk(0, 1600, 0), {'clear_hostiles': {'radius': 2000}}, walk(600, 2000, 0, r=160),
    loot('evt:chest_bank', 'the Capacitor Bank'),
    {'note': 'Turn 1: up the Alloy Ramp South to the Relay Landing; the Graft Bulkhead stays shut until the console.'},
    walk(0, 1056, 0), walk(-600, 1056, 0), walk(-1056, 600, 0), walk(-1056, 0, 0),
    *south_ramp(0), walk(1056, 0, 512),
    walk(1600, 0, 512), {'clear_hostiles': {'radius': 2000}}, walk(2300, 0, 512, r=160),
    lua(f'click({EV["evt:console"]}); wait(4)\n'
        f'if mapvar({VAR["bulkhead_open"]}) ~= 1 then error("the console did not set bulkhead_open") end\n'
        f'if door_state({DOOR["door:bulkhead"]}) ~= "open" then error("the bulkhead did not open: " .. '
        f'door_state({DOOR["door:bulkhead"]})) end'),
    walk(1600, 0, 512), walk(1056, 0, 512),
    *north_ramp(512), walk(-1056, 0, 1024),
    {'note': 'The Flesh Breach: the Hoard Gizzard.'},
    walk(-1700, 0, 1024), {'clear_hostiles': {'radius': 2000}}, walk(-2300, -450, 1024, r=160),
    loot('evt:chest_breach', 'the Flesh Breach'),
    walk(-1700, 0, 1024), walk(-1056, 0, 1024),
    {'note': 'Turn 2 through the open bulkhead; the Coolant Tank and its catwalk to the Spoils Cage.'},
    *south_ramp(1024), walk(1056, 0, 1536),
    walk(1500, 0, 1536), {'clear_hostiles': {'radius': 2000}}, walk(2300, 0, 1536, r=96),
    loot('evt:chest_coolant', 'the Coolant Tank'),
    walk(1500, 0, 1536), walk(1056, 0, 1536),
    *north_ramp(1536), walk(-1056, 0, 2048),
    {'note': 'The Lancer Barracks.'},
    walk(-1700, 64, 2048), {'clear_hostiles': {'radius': 2000}}, walk(-2400, 64, 2048, r=160),
    loot('evt:chest_loft', 'the Lancer Barracks'),
    walk(-1700, 64, 2048), walk(-1056, 0, 2048),
    {'note': 'Turn 3; the Storm Balcony.'},
    *south_ramp(2048), walk(1056, 0, 2560),
    walk(1600, 0, 2560), {'clear_hostiles': {'radius': 2000}},
    walk(1056, 0, 2560),
    *north_ramp(2560), walk(-1056, 0, 3072),
    {'note': "The Conductor's Vestry behind its iris and the secret Lightning Cache."},
    click_door('evt:vestry_door', 'door:vestry', 'the vestry iris'),
    walk(-1700, 0, 3072), {'clear_hostiles': {'radius': 2000}}, walk(-1500, 300, 3072, r=128),
    loot('evt:chest_vestry', "the Conductor's Vestry"),
    walk(-2250, 0, 3072, r=96),
    click_door('evt:cache_door', 'door:cache', "the cache's chitin plate"),
    walk(-2700, 100, 3072, r=128), loot('evt:chest_cache', 'the Lightning Cache'),
    walk(-1700, 0, 3072), walk(-1056, 0, 3072),
    {'note': 'The Crown Ramp to the Crown Landing: the fight starts.'},
    *south_ramp(3072), walk(1056, 0, 3584), walk(950, 0, 3584, r=48, clear=0),
    {'advance_runtime': {'seconds': 1}},
    var('in_crown', 1, 'the Crown Landing plate did not set in_crown'),
    {'assert': {'actor_count': {'near': [0, 1200, 2400], 'hostile': True, 'min': 6}}},
    {'note': 'Break Ward Heart III: the turrets die, the coil goes dark.'},
    {'console': {'line': 'destructible 1 state', 'expect_contains': 'standing'}},
    {'console': {'line': 'destructible 1 destroy'}},
    {'advance_runtime': {'seconds': 8}},
    {'console': {'line': 'destructible 1 state', 'expect_contains': 'broken'}},
    var('ward_down', 1, "the Heart's breaking did not set ward_down"),
    lua('local ids = {' + ', '.join(f'ActorIndex and 0 or 0' for _ in range(0)) + '}\n'
        'log("ward3 bit: " .. tostring(IsQBitSet and IsQBitSet(120071)))'),
    {'note': 'Kill the Conductor and his Lancers.'},
    {'clear_hostiles': {'radius': 6000}},
    {'advance_runtime': {'seconds': 5}},
    var('in_crown', 0, 'the Conductor\'s death did not clear in_crown'),
    {'note': 'The Grounding Rod carries the party down to the Base Landing.'},
    walk(300, -600, 3584, r=96, clear=0),
    # Run the rod plate's event, as D06's spit vent does (a walk onto the plate fires it too: scenario
    # output/hesper_hive/VD1/d10/scen/tail.yml, run tail1, 'map move' at (122, -589)).
    {'execute_event': {'id': EV['evt:grounding_rod']}},
    {'advance_runtime': {'seconds': 2}},
    {'assert': {'map': M, 'party_position': {'x': -1056, 'y': 0, 'radius': 600, 'z_min': -16, 'z_max': 64}}},
    {'note': "Out of the hatch to Vharakesh, landing at the Storm Spire's island (entrance:d10)."},
    walk(-1900, 0, 0), {'set_pose': {'map': M, 'x': -2040, 'y': 110, 'z': 0, 'yaw_degrees': 135, 'pitch': 0}},
    {'advance_runtime': {'seconds': 0.3}},
    {'press_interact': {'expect': {'kind': 'event_target'}}},
    {'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
    {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
    {'select_topic': {'match_label': 'OK'}},
    {'advance_runtime': {'seconds': 1.5, 'follow_map_move': True}},
    {'assert': {'map': 'hh_vharakesh.odm', 'party_position': {'x': 23552, 'y': -11776, 'radius': 400}}},
]
# Drop the placeholder Lua line (no qbit helper in the runner).
steps = [s for s in steps if not (isinstance(s, dict) and 'play_lua' in s and 'ward3 bit' in s['play_lua']['source'])]
scenario = {'id': 'hesper_hive.d10.walk',
            'title': 'Storm Spire, the hatch to the Storm Crown (secrets, bank, console and Graft Bulkhead, side rooms, '
                     'Ward III and the turrets, the Conductor, the Grounding Rod, the exit)',
            'world': 'mm6', 'mode': 'faithful', 'steps': steps}
with open(os.path.join(HERE, 'playtest.yml'), 'w') as f:
    f.write('# Generated by playtest_gen.py from ids.lock.yml (lane V-D1); run with output/hesper_hive/VD1/d10/'
            'playtest.sh.\n')
    yaml.safe_dump(scenario, f, sort_keys=False, width=120)

# H-55: a running jump from each turn's balcony window toward the coil must stay on the ramp.
jumps = []
for k, (y, yaw, z) in enumerate(((-830, 90, 256), (830, 270, 768), (-830, 90, 1280), (830, 270, 1792),
                                  (-830, 90, 2304), (830, 270, 2816))):
    jumps += [{'note': f'balcony window {k + 1}'},
              {'movement_segment': {'input': 'forward', 'jump': True, 'seconds': 1.2, 'actor_collision': False,
                                    'actor_ai': False,
                                    'start': {'map': M, 'x': 0, 'y': y - (60 if y < 0 else -60), 'z': z,
                                              'yaw_degrees': yaw, 'pitch': 0},
                                    'expect_stop': {'map': M, 'x': 0, 'y': y, 'z': z, 'yaw_degrees': yaw, 'pitch': 0},
                                    'loose_tolerance': True, 'tolerance_xy': 1400, 'tolerance_z': 4000}},
              {'advance_runtime': {'seconds': 2}},
              {'assert': {'party_position': {'x': 0, 'y': y, 'radius': 600, 'z_min': z - 16, 'z_max': z + 300}}}]
for k, (x, yaw, z) in enumerate(((830, 180, 512), (830, 180, 1536), (-830, 0, 2048), (830, 180, 2560))):
    jumps += [{'note': f'turret window {k + 1}'},
              {'movement_segment': {'input': 'forward', 'jump': True, 'seconds': 1.2, 'actor_collision': False,
                                    'actor_ai': False,
                                    'start': {'map': M, 'x': x + (60 if x > 0 else -60), 'y': 0, 'z': z,
                                              'yaw_degrees': yaw, 'pitch': 0},
                                    'expect_stop': {'map': M, 'x': x, 'y': 0, 'z': z, 'yaw_degrees': yaw, 'pitch': 0},
                                    'loose_tolerance': True, 'tolerance_xy': 1400, 'tolerance_z': 4000}},
              {'advance_runtime': {'seconds': 2}},
              {'assert': {'party_position': {'x': x, 'y': 0, 'radius': 600, 'z_min': z - 16, 'z_max': z + 300}}}]
jump = {'id': 'hesper_hive.d10.jump_test',
        'title': 'H-55: no running jump from a balcony or turret window clears its parapet into the Coil Well',
        'world': 'mm6', 'mode': 'faithful',
        'steps': [{'new_game_flow': {'start_map': M}}, {'setup_shortcut': {'kind': 'immortal'}},
                  {'advance_runtime': {'seconds': 1}}, *jumps]}
with open(os.path.join(HERE, 'jump_test.yml'), 'w') as f:
    f.write('# Generated by playtest_gen.py (lane V-D1); DECISIONS H-55.\n')
    yaml.safe_dump(jump, f, sort_keys=False, width=120)
print('wrote playtest.yml jump_test.yml')
