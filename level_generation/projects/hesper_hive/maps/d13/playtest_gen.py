#!/usr/bin/env python3
"""Writes playtest.yml (lane V-D2, fork vd2-d13): the Hive-Ship walked from the Breach down through the three decks,
the four conduits, the six secrets, the Hierarch, the reactor and the Descent into D14. Run after a build (it reads
ids.lock.yml for event, door and chest numbers)."""
import os
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..'))
import plan as P  # noqa: E402

LOCK = yaml.safe_load(open(os.path.join(HERE, 'ids.lock.yml')))
EV, DOOR, VAR = LOCK['events'], LOCK['doors'], LOCK['map_vars']
ROOMS = {r.id.split(':')[1]: r for r in P.rooms}
LINKS = {}
for lk in P.links:
    LINKS[(lk.a.split(':')[1], lk.b.split(':')[1])] = lk
    LINKS[(lk.b.split(':')[1], lk.a.split(':')[1])] = lk


def centre(key):
    xs = [p[0] for p in ROOMS[key].outline]
    ys = [p[1] for p in ROOMS[key].outline]
    return (min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2


def floor(key, end=False):
    r = ROOMS[key]
    return r.to if end and r.slope else r.floor


DOOR_AT = {}
for line in open(os.path.join(HERE, 'PLAN.md')):
    # The links table: | From | To | Kind | Width | Where (x, y) | Note |
    cells = [c.strip() for c in line.split('|')]
    if len(cells) > 6 and cells[5] and cells[5][0] in '-0123456789' and ',' in cells[5]:
        try:
            x, y = (int(v) for v in cells[5].split(','))
        except ValueError:
            continue
        a = int(cells[1].split()[0])
        b = int(cells[2].split()[0])
        DOOR_AT[(a, b)] = DOOR_AT[(b, a)] = (x, y)
NUM = {r.id.split(':')[1]: r.num for r in P.rooms}

steps = [
    {'new_game_flow': {'start_map': 'hh_d13.blv'}},
    {'assert': {'map': 'hh_d13.blv'}},
    {'setup_shortcut': {'kind': 'immortal', 'value': True}},
]


def lua(src):
    steps.append({'play_lua': {'source': src}})


def walk(x, y, z, radius=96, timeout=120, clear=1400):
    s = {'x': x, 'y': y, 'z': z, 'radius': radius, 'timeout_seconds': timeout, 'close_dialogs': True}
    if clear:
        s['clear_hostiles'] = clear
    steps.append({'walk_to': s})


def through(a, b, zb=None):
    """Walk from room a into room b by their shared opening (clicking an iris on the way)."""
    lk = LINKS[(a, b)]
    x, y = DOOR_AT[(NUM[a], NUM[b])]
    za = floor(a, end=ROOMS[a].slope is not None)
    zb = floor(b) if zb is None else zb
    cb = centre(b)
    # A step back on a's side of the opening, then the opening, then into b.
    dx, dy = cb[0] - x, cb[1] - y
    n = max(1.0, (dx * dx + dy * dy) ** 0.5)
    ux, uy = dx / n, dy / n
    walk(int(x - ux * 160), int(y - uy * 160), max(za, zb) if lk.kind != 'open' else za, radius=96)
    kind = lk.kind
    if kind == 'iris':
        e = EV.get(f'evt:door_{lk.a.split(":")[1]}_{lk.b.split(":")[1]}')
        d = DOOR.get(f'door:{lk.a.split(":")[1]}_{lk.b.split(":")[1]}')
        lua(f'if door_state({d}) ~= "open" then click({e}); wait(2) end\n'
            f'if door_state({d}) ~= "open" then error("iris {a}-{b} did not open: " .. door_state({d})) end')
    walk(int(x + ux * 200), int(y + uy * 200), zb, radius=96, clear=900)


def route(keys):
    for a, b in zip(keys, keys[1:]):
        through(a, b)


def secret(a, b, chest_key):
    e, d = EV[f'evt:door_{b}'], DOOR[f'door:{b}']
    x, y = DOOR_AT[(NUM[a], NUM[b])]
    cx, cy = centre(a)
    dx, dy = x - cx, y - cy
    n = max(1.0, (dx * dx + dy * dy) ** 0.5)
    walk(int(x - dx / n * 150), int(y - dy / n * 150), floor(a))
    lua(f'if door_state({d}) ~= "open" then click({e}); wait(2) end\n'
        f'if door_state({d}) ~= "open" then error("the secret door of {b} did not open") end')
    walk(*centre(b), floor(b), radius=128, clear=0)
    lua(f'local g, n = gold(), 0\nloot_chest({EV["evt:chest_" + chest_key]})\n'
        f'if gold() <= g and items_in_inventory == nil then log("{b}: no gold in its chest") end')
    walk(int(x - dx / n * 150), int(y - dy / n * 150), floor(a), clear=0)


def var(name):
    return VAR[name]


# ---- deck 1 ----
route(['breach', 'bow'])
walk(-3536, 0, 0, radius=24, clear=0)                         # the bow plate by the east door
steps.append({'advance_runtime': {'seconds': 1}})
lua(f'log("bow plate once-var: " .. tostring(mapvar({var("once.bow_text")})) .. " " .. status())')
route(['bow', 'spine_w', 'gal_w1'])
walk(-1430, 0, 0, radius=24, clear=0)
steps.append({'advance_runtime': {'seconds': 1}})
lua(f'if mapvar({var("seen_hierarch")}) ~= 1 then error("the West Gallery plate did not show the Hierarch") end')
route(['gal_w1', 'spine_w', 'bow', 'warrens_n'])
secret('warrens_n', 'cells', 'cells')
route(['warrens_n', 'walk_nw', 'gal_n1', 'crack', 'nav'])
lua(f'loot_chest({EV["evt:chest_nav"]})')
route(['nav', 'crack', 'conduit_n'])
steps.append({'clear_hostiles': {'radius': 1800}})
steps.append({'advance_runtime': {'seconds': 4}})
lua(f'if mapvar({var("conduits")}) ~= 1 then error("conduit I did not count: " .. mapvar({var("conduits")})) end\n'
    'log("conduit I: " .. status())')
lua(f'click({EV["evt:iris_w"]}); wait(1)\nif door_state({DOOR["door:throne_w"]}) ~= "closed" then '
    'error("the West Throne Iris opened with three conduits alive") end')
route(['conduit_n', 'walk_ne', 'vent_n', 'stern', 'vent_s', 'walk_se', 'gal_s1', 'trophy'])
lua(f'loot_chest({EV["evt:chest_trophy_cage"]}); loot_chest({EV["evt:chest_trophy_coffer"]})')
secret('trophy', 'trophy_vault', 'trophy_vault')
route(['trophy', 'gal_s1', 'walk_se', 'sinew_stair'])
# ---- deck 2 ----
route(['sinew_stair', 'pumps_e', 'forge', 'artery_ne', 'gal_n2', 'font'])
secret('font', 'marrow_sac', 'marrow_g')
route(['font', 'gal_n2', 'artery_ne', 'gland_ne', 'arming', 'press'])
secret('press', 'ballast_cache', 'ballast_cache')
route(['press', 'artery_se', 'conduit_s'])
steps.append({'clear_hostiles': {'radius': 1800}})
steps.append({'advance_runtime': {'seconds': 4}})
lua(f'if mapvar({var("conduits")}) ~= 2 then error("conduit II did not count") end')
route(['conduit_s', 'artery_sw', 'spawning'])
steps.append({'clear_hostiles': {'radius': 1500}})
# The sphincter: stepping on its rim drops the party into the Brood Pit (deck 3).
steps.append({'clear_hostiles': {'radius': 2500}})
walk(-4080, -1250, -768, radius=64, clear=900)
steps.append({'set_pose': {'map': 'hh_d13.blv', 'x': -4080, 'y': -1450, 'z': -768, 'yaw': 4.7124, 'pitch': 0}})
steps.append({'advance_runtime': {'seconds': 5}})
lua(f'if mapvar({VAR["once.vats_rim"]}) ~= 1 then error("the sphincter rim did not fire") end')
steps.append({'set_pose': {'map': 'hh_d13.blv', 'x': -4080, 'y': -1680, 'z': -768, 'yaw': 4.7124, 'pitch': 0}})
steps.append({'advance_runtime': {'seconds': 4}})
steps.append({'assert': {'party_position': {'x': -4080, 'y': -1600, 'radius': 500, 'z_min': -1560, 'z_max': -1400}}})
# ---- deck 3 ----
steps.append({'clear_hostiles': {'radius': 1600}})
# The Sinew Lift: the lever raises it and opens the barracks iris; ride it up and step into the Lancer Barracks.
walk(-4560, -1760, -1536, radius=64, clear=0)
walk(-5000, -1760, -1536, radius=96, clear=0)
lua(f'click({EV["evt:lift_lever"]}); wait(9)\nif door_state({DOOR["door:lift_top"]}) ~= "open" then '
    'error("the lever did not open the barracks iris") end')
steps.append({'assert': {'party_position': {'x': -5000, 'y': -1760, 'radius': 300, 'z_min': -40, 'z_max': 80}}})
walk(-4400, -1760, 0, radius=96, clear=900)
steps.append({'set_pose': {'map': 'hh_d13.blv', 'x': -4300, 'y': -1300, 'z': -1536, 'yaw': 1.5708, 'pitch': 0}})
steps.append({'advance_runtime': {'seconds': 1}})
route(['brood_pit', 'ballast', 'spore_hold'])
steps.append({'clear_hostiles': {'radius': 1800}})
steps.append({'advance_runtime': {'seconds': 4}})
lua(f'if mapvar({var("conduits")}) ~= 3 then error("conduit III did not count") end')
secret('spore_hold', 'shed_store', 'shed_store')
route(['spore_hold', 'ballast', 'brood_pit', 'keel_w', 'approach_s', 'keel_e', 'incubator'])
steps.append({'clear_hostiles': {'radius': 1800}})
steps.append({'advance_runtime': {'seconds': 6}})
lua(f'if mapvar({var("conduits")}) ~= 4 then error("conduit IV did not count") end\n'
    f'if door_state({DOOR["door:throne_s"]}) ~= "open" then error("the South Throne Iris did not open") end\n'
    f'if door_state({DOOR["door:throne_w"]}) ~= "open" then error("the West Throne Iris did not open") end')
# The reactor refuses damage while the Hierarch lives (its cage shuts it in).
steps.append({'console': {'line': 'destructible 1 damage 5000', 'expect_refusal': 'Nothing changed'}})
steps.append({'advance_runtime': {'seconds': 1}})
steps.append({'console': {'line': 'destructible 1 state', 'expect_contains': 'standing'}})
route(['incubator', 'keel_e', 'approach_s'])
# The duel: onto the south causeway; the Hierarch's line; his Nobles drop in every 15 s (at most four alive).
walk(0, -1300, -1536, radius=96, clear=0)
walk(0, -1150, -1536, radius=48, clear=0)
steps.append({'advance_runtime': {'seconds': 2}})
lua(f'if mapvar({var("in_heart")}) ~= 1 then error("the causeway plate did not start the duel") end')
steps.append({'advance_runtime': {'seconds': 45}})
# His behaviour (hierarch.lua) calls a Duellist (10181) every 20 s while fewer than four stand near.
steps.append({'console': {'line': 'actor count 10181'}})
# The falter hook: the map event the behaviour's Hesper.callMapHook('hierarch_falter') runs.
lua(f'click({EV["evt:hierarch_falter"]}); wait(1)\nif mapvar({VAR["falter"]}) ~= 1 then '
    'error("the falter hook did not run") end')
steps.append({'clear_hostiles': {'radius': 3000}})
steps.append({'advance_runtime': {'seconds': 5}})
steps.append({'advance_runtime': {'seconds': 6}})
lua(f'if door_state({DOOR["door:regalia"]}) ~= "open" then error("the Regalia Vault did not open") end\n'
    f'if door_state({DOOR["mover:cage"]}) ~= "open" then error("the reactor cage did not sink: " .. '
    f'door_state({DOOR["mover:cage"]})) end')
# The Regalia Vault and the Hierarch's Cache.
walk(0, 1100, -1536, radius=96, clear=0)
through('atrium', 'regalia')
lua(f'loot_chest({EV["evt:chest_regalia_coffer"]}); loot_chest({EV["evt:chest_regalia_cage"]})')
secret('regalia', 'hierarch_cache', 'hierarch_cache')
through('regalia', 'atrium')
# Break the reactor: the cinematic, the Reactor Root opens.
steps.append({'console': {'line': 'destructible 1 state', 'expect_contains': 'standing'}})
steps.append({'console': {'line': 'destructible 1 destroy'}})
steps.append({'advance_runtime': {'seconds': 12}})
lua(f'if mapvar({var("reactor_dead")}) ~= 1 then error("the reactor did not die") end\n'
    f'if door_state({DOOR["door:reactor_root"]}) ~= "open" then error("the Reactor Root did not open") end')
walk(1050, 0, -1536, radius=96, clear=0)
route(['atrium', 'reactor_root', 'descent', 'descent_mouth'])
# Down to D14 through the Descent Mouth's shaft.
steps.append({'set_pose': {'map': 'hh_d13.blv', 'x': 4300, 'y': 0, 'z': -2304, 'yaw': 0.0, 'pitch': 0}})
steps.append({'advance_runtime': {'seconds': 0.3}})
steps.append({'press_interact': {'expect': {'kind': 'event_target'}}})
steps.append({'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}})
steps.append({'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}})
steps.append({'select_topic': {'match_label': 'OK'}})
steps.append({'advance_runtime': {'seconds': 1.5, 'follow_map_move': True}})
steps.append({'assert': {'map': 'hh_d14.blv'}})

exit_steps = [{'new_game_flow': {'start_map': 'hh_d13.blv'}}, {'assert': {'map': 'hh_d13.blv'}},
              {'set_pose': {'map': 'hh_d13.blv', 'x': -5560, 'y': 0, 'z': 0, 'yaw': 3.1416, 'pitch': 0}},
              {'advance_runtime': {'seconds': 0.3}}, {'press_interact': {'expect': {'kind': 'event_target'}}},
              {'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
              {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
              {'select_topic': {'match_label': 'OK'}},
              {'advance_runtime': {'seconds': 1.5, 'follow_map_move': True}},
              {'assert': {'map': 'hh_vharakesh.odm', 'party_position': {'x': 12288, 'y': 11776, 'radius': 600}}}]
with open(os.path.join(HERE, 'playtest_exit.yml'), 'w') as f:
    yaml.safe_dump({'id': 'hesper_hive.d13.exit', 'title': 'The Hive-Ship: out through the bow tear to Vharakesh '
                    "(V-O's entrance:d13)", 'world': 'mm6', 'mode': 'faithful', 'steps': exit_steps}, f,
                   sort_keys=False, width=120)

doc = {'id': 'hesper_hive.d13.walk',
       'title': 'The Hive-Ship: three decks, four conduits, six secrets, the Hierarch, the reactor, down to D14',
       'world': 'mm6', 'mode': 'faithful', 'steps': steps}
with open(os.path.join(HERE, 'playtest.yml'), 'w') as f:
    yaml.safe_dump(doc, f, sort_keys=False, width=120)
print(f'wrote playtest.yml: {len(steps)} steps')
