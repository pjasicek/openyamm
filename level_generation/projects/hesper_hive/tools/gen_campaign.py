#!/usr/bin/env python3
"""Lane V-Q: the full Hesper campaign as one headless scenario, composed from the routes and playtests that exist.

    python3 tools/gen_campaign.py                  write the scenarios below, then check them
    python3 tools/gen_campaign.py --check FILE...  check scenario files against the loader's key tables only

Writes (run after any of the pieces is regenerated):
  tests/campaign_route.yml            the finished MM6 save -> Town Portal's Web of Worlds -> Kreegfall and D01-D07 ->
                                      the Gap fort -> Vharakesh and D08-D14 -> the Queen -> back through the Gap -> home
  tests/campaign_route.map2.yml       the same from the checkpoint save at the jaw gate (hh_campaign_map1.oysav)
  tests/vq_kreegfall_refill.yml       H-79's refill on Kreegfall (lanes/V-Q/staged/*.patch, applied 2026-11-26)

Pieces, never edited here (each keeps its own generator):
  tests/slice_route.yml               the prologue from the MM6 save, the D01/D02/D03/D05 doors and exits, the way home
  maps/kreegfall/walk.yml             the road legs between Kreegfall's doors (maps/kreegfall/tools/gen_playtests.py)
  maps/kreegfall/encounter.yml        Raze Ashgate, a cask, the Creep beacon, Ashjaw (same generator)
  tests/vw_gap_link.yml               Break the Gap Fort (its clear, here without its `min`: the walk may clear the fort)
  maps/dNN/playtest.yml               each dungeon from its arrival (its new_game_flow header dropped)
  maps/vharakesh/route.yml            the Gap, the Shelf, the Crown, every door (maps/vharakesh/tools/gen_playtests.py)

How the pieces join: every door is entered as its piece enters it (a click or the door's event, the travel dialog,
follow_map_move); the dungeon playtest runs from its arrival; its own exit (or the slice route's) brings the party
out; on Vharakesh the party is then put back on the door pose the route stood on after its save/load peek, so the
route's next leg starts where it was tested. Changes the composition makes, all listed in tests/campaign_route.md:
the route's QBit shortcuts are replaced by asserts of the bits the real dungeons set; the Crown Shield is already
down when the route reaches the south pass (Ward III fell in D10 with Wards I and II); D13 and D14 are played from
the route's "Kill the Ship" slot (the route only peeks into D13 earlier), so D11 and D12 come before the Queen.

The check reads game/scenario/ScenarioYamlLoader.cpp's key tables (step names, each step's keys, the assert blocks)
and reports any key the loader would reject; it does not run the game.
"""
import argparse
import copy
import math
import re
import sys
from pathlib import Path

import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ROOT = REPO / 'output/hesper_hive/root/worlds/hesper'
LOADER = REPO / 'game/scenario/ScenarioYamlLoader.cpp'
KREEGFALL = 'hh_kreegfall.odm'
VHARAKESH = 'hh_vharakesh.odm'

OUT_ROUTE = PROJECT / 'tests/campaign_route.yml'
OUT_MAP2 = PROJECT / 'tests/campaign_route.map2.yml'
OUT_REFILL = PROJECT / 'tests/vq_kreegfall_refill.yml'
MAP1_SAVE = 'saves/hh_campaign_map1.oysav'

# Directive bits the composed run must leave set (directives.yml `done`, d01-d14 cleared, beacons, Wards, the
# cleansing). Vreth (120025) is the only Directive no piece plays.
MAP1_BITS = [120001, 120002, 120003, 120004, 120005, 120006, 120007, 120008, 120009, 120010, 120011, 120019, 120023,
             120031, 120032, 120033, 120034, 120035, 120036, 120037, 120050, 120051, 120052, 120055, 120070]
MAP2_BITS = [120012, 120013, 120014, 120015, 120016, 120017, 120018, 120020, 120024, 120026, 120027, 120028,
             120038, 120039, 120040, 120041, 120042, 120043, 120044, 120053, 120054, 120056, 120057, 120060, 120071]


# --- Pieces -------------------------------------------------------------------------------------------------------

def load(relative):
    return yaml.safe_load((PROJECT / relative).read_text())


def kind(step):
    for key in step:
        if key not in ('source_line', 'game') and not (key == 'todo' and not isinstance(step[key], dict)):
            return key
    return None


def segment(steps, prefix):
    """The steps of the note-delimited segment whose note starts with prefix (the note itself first)."""
    starts = [i for i, s in enumerate(steps) if kind(s) == 'note' and str(s['note']).startswith(prefix)]
    if len(starts) != 1:
        raise SystemExit(f'segment {prefix!r}: {len(starts)} matches')
    start = starts[0]
    end = next((i for i in range(start + 1, len(steps)) if kind(steps[i]) == 'note'), len(steps))
    return copy.deepcopy(steps[start:end])


def segments(steps):
    out, current = [], [None, []]
    for step in steps:
        if kind(step) == 'note':
            out.append(current)
            current = [str(step['note']), [step]]
        else:
            current[1].append(step)
    out.append(current)
    return [(note, copy.deepcopy(body)) for note, body in out if body]


def is_map_assert(step, stem):
    return kind(step) == 'assert' and isinstance(step['assert'], dict) and step['assert'].get('map') == stem


def playtest_body(code):
    """maps/<code>/playtest.yml without its header (new_game_flow, the map assert, the immortal shortcut)."""
    steps = load(f'maps/{code}/playtest.yml')['steps']
    stem = f'hh_{code}.blv'
    index = 0
    while index < len(steps) and (kind(steps[index]) in ('new_game_flow', 'setup_shortcut')
                                  or (is_map_assert(steps[index], stem) and len(steps[index]['assert']) == 1)):
        index += 1
    if index == 0 or index > 4:
        raise SystemExit(f'{code}: unexpected playtest header ({index} steps)')
    return [{'note': f'{code.upper()}: maps/{code}/playtest.yml from its arrival'}] + copy.deepcopy(steps[index:])


def slice_door(slice_steps, code):
    """The slice route's way in to a dungeon (pose, click, travel dialog, arrival) and its way out."""
    stem = f'hh_{code}.blv'
    arrival = next(i for i, s in enumerate(slice_steps) if is_map_assert(s, stem))
    pose = max(i for i in range(arrival) if kind(slice_steps[i]) == 'set_pose'
               and slice_steps[i]['set_pose'].get('map') == KREEGFALL)
    back = next(i for i in range(arrival + 1, len(slice_steps)) if is_map_assert(slice_steps[i], KREEGFALL))
    out = max(i for i in range(arrival, back) if kind(slice_steps[i]) == 'set_pose'
              and slice_steps[i]['set_pose'].get('map') == stem)
    return copy.deepcopy(slice_steps[pose:arrival + 1]), copy.deepcopy(slice_steps[out:back + 1])


def lua_event_ids(stem, title):
    lua = (ROOT / f'events/maps/{Path(stem).stem}.lua').read_text()
    found = re.findall(r'RegisterEvent\((\d+), "' + re.escape(title) + r'", function', lua)
    if not found:
        raise SystemExit(f'{stem}: no event titled {title!r} in the installed map Lua')
    return [int(x) for x in found]


def travel_dialog(stem, seconds=1):
    return [{'advance_runtime': {'seconds': 0.3, 'present_dialogs': True}},
            {'assert': {'dialog': {'active': True, 'action_label_present': 'OK'}}},
            {'select_topic': {'match_label': 'OK'}},
            {'advance_runtime': {'seconds': seconds, 'follow_map_move': True}},
            {'assert': {'map': stem}}]


def kreegfall_gen():
    sys.path.insert(0, str(PROJECT / 'maps/kreegfall'))
    import gen  # noqa: E402  (maps/kreegfall/gen.py, as its tools/gen_playtests.py imports it)
    return gen


def kreegfall_door_by_event(gen, code):
    """A door the slice route does not enter (D04, D06, D07): the Vharakesh route's way, pose and the door's event."""
    stem, door, facing, title = gen.DUNGEONS[code]
    dx, dy = gen.FACE_OUT[facing]
    cell = (door[0] + dx * 0.5, door[1] + dy * 0.5)
    x, y = gen.cell_to_map(cell)
    tx, ty = gen.cell_to_map(door)
    event = lua_event_ids(KREEGFALL, title)[0]
    return [{'note': f'{code.upper()}: {title} (the door event {event}, as maps/vharakesh/route.yml enters doors)'},
            {'set_pose': {'map': KREEGFALL, 'x': x, 'y': y, 'z': gen.ground_z(cell) + 8,
                          'yaw': round(math.atan2(ty - y, tx - x), 4), 'pitch': -0.12}},
            {'advance_runtime': {'seconds': 0.4}},
            {'console': {'line': f'event {event}'}}] + travel_dialog(stem)


def scene_actors(stem):
    scene = yaml.safe_load((ROOT / f'maps/{Path(stem).stem}.scene.yml').read_text())
    return scene['initial_state']['actors']


def check_encounter_indices(encounter_steps):
    """encounter.yml names actors by index; a Kreegfall rebuild can renumber them (then rerun its generator)."""
    groups = {}
    for actor in scene_actors(KREEGFALL):
        groups.setdefault(actor['group'], set()).add(actor['actor_index'])
    for prefix, group in (('Raze Ashgate', 43), ('The Creep beacon', 44), ('Ashjaw comes out', 41)):
        used = {s['damage_actor']['actor_index'] for s in segment(encounter_steps, prefix)
                if kind(s) == 'damage_actor' and 'actor_index' in s['damage_actor']}
        if used != groups.get(group, set()):
            raise SystemExit(f'encounter.yml {prefix!r}: actors {sorted(used)} but group {group} is '
                             f'{sorted(groups.get(group, set()))}: rerun maps/kreegfall/tools/gen_playtests.py')


# --- The campaign -------------------------------------------------------------------------------------------------

def note(text):
    return {'note': text}


def weather(ash):
    key = 'expect_contains' if ash else 'expect_not_contains'
    return {'console': {'line': 'weather status', key: 'precipitation=ash'}}


def map1(gen):
    slice_steps = load('tests/slice_route.yml')['steps']
    walk = load('maps/kreegfall/walk.yml')['steps']
    encounter = load('maps/kreegfall/encounter.yml')['steps']
    check_encounter_indices(encounter)

    night = next(i for i, s in enumerate(slice_steps) if kind(s) == 'console' and s['console'].get('line', '')
                 .startswith('time set'))
    steps = [note('Prologue (tests/slice_route.yml): the MM6 ending save, Town Portal to Hesper, the Lantern, '
                  'Beachhead, the twelve pods')]
    steps += copy.deepcopy(slice_steps[:night])
    steps += [note('Kreegfall burns ash until the cleansing (weather.yml until_qbit 120060, H-84)'), weather(True)]

    steps += segment(encounter, 'Raze Ashgate')
    steps += segment(encounter, "Ashgate's first cask")
    steps += segment(encounter, 'The Creep beacon')
    ashjaw = segment(encounter, 'Ashjaw comes out')
    # Its first assert (hidden by day) depends on the save's hour; the rest sets the night itself.
    if kind(ashjaw[1]) == 'assert' and ashjaw[1]['assert'].get('actor_visible', {}).get('hidden') is True:
        del ashjaw[1]
    steps += ashjaw

    steps += [note('Back to the arrival on Gate Mesa for the road legs (maps/kreegfall/walk.yml)'),
              {'set_pose': {'map': KREEGFALL, 'x': -23552, 'y': -20480, 'z': 3592, 'yaw': 0, 'pitch': 0}},
              {'advance_runtime': {'seconds': 0.5}}]

    def by_slice(code, exit_in_playtest=False):
        way_in, way_out = slice_door(slice_steps, code)
        out = [note(f'{code.upper()}: in by the slice route\'s door')] + way_in + playtest_body(code)
        if not exit_in_playtest:
            out += [note(f'{code.upper()}: out by the slice route\'s exit')] + way_out
        return out

    steps += segment(walk, 'Down the mesa ramp')
    steps += segment(walk, 'Inside Ashgate to the crucible chimney')
    steps += by_slice('d01')
    steps += segment(walk, 'Across the square to the kennel hive')
    steps += by_slice('d02')
    steps += segment(walk, 'Out of the north gate to the Hall of Sins')
    steps += by_slice('d05')
    steps += segment(walk, 'East to the Derelict')
    steps += by_slice('d03', exit_in_playtest=True)
    steps += segment(walk, 'North over the sinew bridge')
    steps += kreegfall_door_by_event(gen, 'd04') + playtest_body('d04')
    steps += segment(walk, 'Up the canyon to the Gap fort')
    steps += segment(walk, 'The fort holds')

    gap = load('tests/vw_gap_link.yml')['steps']
    pose = next(s for s in gap if kind(s) == 'set_pose')
    steps += [note('Break the Gap Fort (tests/vw_gap_link.yml): no Hesper monster left alive in the fort\'s box'),
              copy.deepcopy(pose), {'clear_hostiles': {'radius': 9000}}, {'advance_runtime': {'seconds': 2}},
              {'assert': {'qbit_set': [120019, 120055]}}]

    steps += segment(walk, 'Back west along the Mere road')
    steps += kreegfall_door_by_event(gen, 'd07') + playtest_body('d07')
    steps += segment(walk, 'West along the Creep Ridge')
    steps += kreegfall_door_by_event(gen, 'd06') + playtest_body('d06')

    steps += [note('Kreegfall done: every map-1 Directive, the Wards I and II, the Gap open; a checkpoint save for '
                   'tests/campaign_route.map2.yml'),
              {'assert': {'map': KREEGFALL, 'qbit_set': MAP1_BITS}},
              {'save_game': {'name': 'hh_campaign_map1', 'path': MAP1_SAVE}}]
    return steps


def door_pose(seg):
    return copy.deepcopy(next(s for s in seg if kind(s) == 'set_pose'))


def through_dungeon(seg, code, bodies):
    """A route door peek (save, in, load back) turned into the real visit: in, the playtest(s), out, back on the door
    pose the route continues from."""
    stem = f'hh_{code}.blv'
    arrival = next(i for i, s in enumerate(seg) if is_map_assert(s, stem))
    back = next(i for i, s in enumerate(seg) if kind(s) == 'load_game')
    head = [s for s in seg[1:arrival + 1] if kind(s) != 'save_game']
    tail = [s for s in seg[back + 1:] if kind(s) != 'advance_runtime']
    title = str(seg[0]['note']).split(';')[0]
    return ([note(f'{title}: the whole dungeon, then back on the door pose the route stands on after its peek')]
            + head + bodies + [door_pose(seg), {'advance_runtime': {'seconds': 1}}] + tail)


def map2():
    route = load('maps/vharakesh/route.yml')['steps']
    out = []
    d13_peek = None
    for title, seg in segments(route):
        if title is None:
            continue  # new_game_flow on Kreegfall, the immortal shortcut: the campaign has its party there already
        if title.startswith('Kreegfall: Break the Gap Fort done'):
            seg = [s for s in seg if not (kind(s) == 'console' and 'qbit set' in s['console'].get('line', ''))]
            seg[0] = note('Through the Brimstone Gap (maps/vharakesh/route.yml from here): the jaw gate opens on '
                          'Vharakesh')
            out += seg
        elif title.startswith("The map's cinematics file loads"):
            out += seg
            out += [note('Burn the Pods: the Shelf (rows 10360-10367, as the slice route burns Kreegfall\'s)'),
                    {'damage_actor': {'all': True, 'monster_ids': list(range(10360, 10368)), 'amount': 1000000}},
                    {'advance_runtime': {'seconds': 1}},
                    {'assert': {'qbit_set': [120013, 120053] + list(range(120131, 120139))}}]
        elif title.startswith('Out along the coast'):
            out += [note('Purge the Ruins: the Ruin Warden (row 10349)'),
                    {'damage_actor': {'all': True, 'monster_ids': [10349], 'amount': 1000000}},
                    {'advance_runtime': {'seconds': 1}},
                    {'assert': {'qbit_set': [120014]}}]
            out += seg
        elif re.match(r'D(08|09|10|11|12): ', title):
            code = 'd' + title[1:3]
            out += through_dungeon(seg, code, playtest_body(code))
        elif title.startswith('D13: '):
            d13_peek = seg
            out += seg  # the route's peek stays; the Hive-Ship is played from the "Kill the Ship" slot
        elif title.startswith('The Crown Shield stands'):
            # Ward III fell in D10 with Wards I and II already down: the shield is gone before the south pass.
            for step in seg:
                if kind(step) == 'assert' and 'sprite_shown' in step['assert']:
                    step['assert'] = {'sprite_hidden': step['assert']['sprite_shown']}
            seg[0] = note('The Crown Shield fell in D10 (Ward III with Wards I and II): dome and both pass curtains '
                          'gone')
            out += seg
        elif title.startswith('Wards I and II'):
            seg = [s for s in seg if not (kind(s) == 'console' and 'qbit set' in s['console'].get('line', ''))]
            seg[0] = note('The Wards are down by play (D05, D07, D10): Break the Crown done; a save and load runs the '
                          'crown hook')
            seg.insert(1, {'assert': {'qbit_set': [120005, 120070, 120071, 120016, 120017, 120054]}})
            out += seg
        elif title.startswith('Kill the Ship'):
            if d13_peek is None:
                raise SystemExit('route.yml: no D13 segment before "Kill the Ship"')
            stem = 'hh_d13.blv'
            arrival = next(i for i, s in enumerate(d13_peek) if is_map_assert(s, stem))
            head = [s for s in d13_peek[1:arrival + 1] if kind(s) != 'save_game']
            out += [note('Kill the Ship and End the Brood: the Hive-Ship (D13) down its Descent into the Brood Throne '
                         '(D14), the Queen, the Ascent Root up to the crater')]
            out += head + playtest_body('d13') + playtest_body('d14')
            out += [note("H-79: the crater shot plays on the first landing (about 8.4 s; no save meanwhile)"),
                    {'advance_runtime': {'seconds': 10}},
                    {'lua_event': {'source': 'if evt.GetGlobalVar("hh_crater_shot", 0) ~= 1 then '
                                             'error("the crater shot did not play") end'}},
                    {'assert': {'qbit_set': [120027, 120043, 120028, 120044, 120060]}},
                    note('Cleansed: no ash on Vharakesh (weather.yml until_qbit chain, H-84)'), weather(False)]
        else:
            out += seg
    return out


def way_home():
    """Kore's lane W, task 0.4 (K-22): home without a spell from the lit Creep beacon (its box, New Sorpigal's button);
    the ending's camp pose then brings the party back to the Gate Mesa. tests/kw_home.yml tests the gate ring, the
    refusals and the once-lines."""
    return [note('The way home without a spell (K-22): the lit Creep beacon\'s box sends the party to New Sorpigal; '
                 'the camp pose below brings it back to the Gate Mesa'),
            {'set_pose': {'map': KREEGFALL, 'x': 13312, 'y': 6758, 'z': 936, 'yaw': 1.5708, 'pitch': -0.12}},
            {'play_lua': {'source': 'clear_hostiles(2500)'}},
            {'advance_runtime': {'seconds': 1}},
            {'set_pose': {'map': KREEGFALL, 'x': 13312, 'y': 6758, 'z': 936, 'yaw': 1.5708, 'pitch': -0.12}},
            {'advance_runtime': {'seconds': 0.4}},
            {'press_interact': {'expect': {'kind': 'event_target'}}},
            {'advance_runtime': {'seconds': 0.5}},
            {'assert': {'dialog': {'active': True, 'text_contains': 'Leave Hesper?'}}},
            {'select_topic': {'match_label': 'New Sorpigal'}},
            {'advance_runtime': {'seconds': 2, 'follow_map_move': True}},
            {'assert': {'map': 'oute3.odm', 'follower_left': [{'npc_id': 6001}]}}]


def home():
    slice_steps = load('tests/slice_route.yml')['steps']
    camp = next(i for i, s in enumerate(slice_steps) if kind(s) == 'set_pose'
                and s['set_pose'].get('map') == KREEGFALL and s['set_pose'].get('z') == 3592)
    ending = copy.deepcopy(slice_steps[camp - 1:])  # the select_member before the camp pose
    for step in ending:
        if kind(step) == 'save_game':
            step['save_game'] = {'name': 'hh_campaign_done', 'path': 'saves/hh_campaign_done.oysav'}
        elif kind(step) == 'load_game':
            step['load_game'] = {'path': 'saves/hh_campaign_done.oysav'}
    steps = [note('Kreegfall after the cleansing: no ash (H-84); the Lantern calls Hesper cleansed and names the '
                  'frozen moon (H-79 c, e)'),
             weather(False),
             {'press_action': {'action': 'follower_1'}},
             {'assert': {'dialog': {'active': True, 'title': 'The Lantern'}}},
             {'select_topic': {'match_label': 'Planet status'}},
             {'assert': {'dialog': {'text_contains': 'Hesper: cleansed.'}}},
             {'select_topic': {'match_label': 'Signal'}},
             {'assert': {'dialog': {'text_contains': 'a frozen moon'}}},
             {'press_action': {'action': 'cancel_dialog'}},
             *way_home(),
             note('Home (tests/slice_route.yml\'s ending): camp on Gate Mesa, Town Portal\'s Web tab to Enroth, '
                  'save and load'),
             # A reward the packs had no room for waits on the cursor (MM's rule), and a held item keeps the member
             # selection from changing. After fourteen dungeons the packs are full: as a player would, drop spare
             # ordinary loot (ids under 10000, never Hesper's) until the held item fits (the campaign runs, V-Q).
             {'play_lua': {'source': '\n'.join([
                 'for _ = 1, 40 do',
                 '  if held() == 0 or stow() then break end',
                 '  local spare',
                 '  for id in pack_items():gmatch("(%d+)x%d+") do',
                 '    if tonumber(id) < 10000 then spare = tonumber(id) end',
                 '  end',
                 '  if spare == nil then error("no spare loot to make room for the held item " .. held()) end',
                 '  discard(spare)',
                 'end',
                 'if held() ~= 0 then error("the held item " .. held() .. " still fits no pack") end'])}}]
    # The Hive Queen's blows carry Insane (monsters.yml, bonus: Insane), and immortal mode stops damage, not
    # conditions: most runs leave three or four members insane, and a rest leaves an insane member no spell points
    # (Party::restAndHealAll), which the camp's spell-point assert checks on member 0. A player cures the madness
    # before camping: the High Priest (Elana) casts Cure Insanity (spell 64) on each member (lane RT, 2026-11-27).
    steps += [note('The Queen\'s madness: Cure Insanity on every member before the camp')]
    steps += [{'cast_spell': {'member_index': 2, 'spell_id': 64, 'skill': 10, 'mastery': 4, 'target_member': target}}
              for target in range(4)]
    steps += [{'play_lua': {'source': '\n'.join([
        'for member = 0, 3 do',
        '  if conditions(member):find("Insane") then error("member " .. member .. " is still insane") end',
        'end'])}}]
    steps += ending
    steps += [note('Every Directive the pieces play, after the save and load'),
              {'assert': {'qbit_set': MAP1_BITS + MAP2_BITS}}]
    return steps


def campaign():
    gen = kreegfall_gen()
    first = map1(gen)
    second = map2() + home()
    header = {'world': 'mm6', 'mode': 'faithful', 'tags': ['hesper', 'campaign']}
    full = {'id': 'hesper.campaign_route',
            'title': 'Hesper end to end: the MM6 ending save, Kreegfall and D01-D07, the Gap, Vharakesh and D08-D14, '
                     'the Hive Queen and home', **header, 'steps': first + second}
    resume = {'id': 'hesper.campaign_route.map2',
              'title': 'Hesper from the jaw gate (the full route\'s map-1 checkpoint) to the Queen and home', **header,
              'steps': [{'load_game': {'path': MAP1_SAVE}},
                        {'assert': {'map': KREEGFALL, 'qbit_set': MAP1_BITS}},
                        {'setup_shortcut': {'kind': 'immortal'}}] + copy.deepcopy(second)}
    return full, resume


# --- The refill scenario (H-79, staged with lanes/V-Q/staged/*.patch) --------------------------------------------

def refill():
    gen = kreegfall_gen()
    actors = scene_actors(KREEGFALL)
    groups = {}
    for actor in actors:
        groups.setdefault(actor['group'], []).append(actor)
    fort = [19456, 20480, 27648, 27648]

    def in_fort(actor):
        p = actor['position']
        return fort[0] <= p['x'] <= fort[2] and fort[1] <= p['y'] <= fort[3]

    pods = list(range(10070, 10080)) + [10150, 10151]
    finished_groups = {1, 41, 43, 44} | set(range(21, 33))
    garrison = [a['actor_index'] for a in actors if in_fort(a) and 10000 <= a['monster_id'] <= 10999]
    if not garrison:
        raise SystemExit('refill: no Hesper actor placed in the Gap fort box')
    # Controls: ordinary placements far from every place the scenario clears.
    cleared_points = [(-23552, -20480), (-5120, -7168), (13312, 6758), (-21504, 8192), (23552, 24064)]

    def clearance(actor):
        p = actor['position']
        return min(math.hypot(p['x'] - x, p['y'] - y) for x, y in cleared_points)

    controls = sorted((a for a in actors if a['group'] not in finished_groups and not in_fort(a)
                       and a['monster_id'] not in pods), key=clearance, reverse=True)[:3]
    if len(controls) < 3 or clearance(controls[-1]) < 9500:
        raise SystemExit('refill: no three control actors 9,500 clear of the cleared places')
    tents = lua_event_ids(KREEGFALL, 'Brood tent')
    beacon = lua_event_ids(KREEGFALL, 'Ancient beacon')[0]
    crucible = lua_event_ids(KREEGFALL, 'Enter the Imp Crucible')[0]
    slice_steps = load('tests/slice_route.yml')['steps']
    _, d01_out = slice_door(slice_steps, 'd01')
    _, door, facing, _ = gen.DUNGEONS['d01']
    dx, dy = gen.FACE_OUT[facing]
    cell = (door[0] + dx * 0.5, door[1] + dy * 0.5)
    x, y = gen.cell_to_map(cell)

    def through_d01(days):
        steps = [{'set_pose': {'map': KREEGFALL, 'x': x, 'y': y, 'z': gen.ground_z(cell) + 8, 'yaw': 1.5708,
                               'pitch': -0.12}},
                 {'advance_runtime': {'seconds': 0.4}},
                 {'console': {'line': f'event {crucible}'}}] + travel_dialog('hh_d01.blv')
        if days:
            steps.append({'advance_game_time': {'days': days}})
        return steps + copy.deepcopy(d01_out) + [{'advance_runtime': {'seconds': 2}}]

    def kill(indices):
        return [{'damage_actor': {'actor_index': i, 'amount': 100000, 'skip_dead': True}} for i in indices]

    def hidden(indices):
        return [{'assert': {'actor_visible': {'actor_index': i, 'hidden': True}}} for i in indices]

    g = {k: [a['actor_index'] for a in v] for k, v in groups.items()}
    pod_indices = [a['actor_index'] for a in actors if a['monster_id'] in pods]
    control_indices = [a['actor_index'] for a in controls]
    bits = [120001, 120006, 120007, 120019, 120023, 120052, 120055]
    steps = [
        {'new_game_flow': {'start_map': KREEGFALL, 'party': {'members': [
            {'name': 'Refiller', 'class': 'Knight', 'level': 80, 'skills': [], 'equipment': {}}]}}},
        {'setup_shortcut': {'kind': 'immortal'}},
        {'advance_runtime': {'seconds': 1}},
        note('Finish what H-79 keeps gone: Beachhead (group 1), Raze Ashgate (group 43 and the four tents), the '
             'Creep beacon (group 44), Ashjaw (group 41), the twelve pods, the Gap fort (its box)'),
    ] + kill(g[1]) + [{'advance_runtime': {'seconds': 1}}, {'assert': {'qbit_set': [120001]}}]
    steps += kill(g[43]) + [{'console': {'line': f'event {t}'}} for t in tents]
    steps += [{'advance_runtime': {'seconds': 6}}, {'assert': {'qbit_set': [120007]}}]
    steps += kill(g[44]) + [{'advance_runtime': {'seconds': 1}}, {'console': {'line': f'event {beacon}'}},
                            {'advance_runtime': {'seconds': 0.5}}, {'assert': {'qbit_set': [120052]}}]
    steps += [{'console': {'line': 'time set 21:05'}}, {'advance_runtime': {'seconds': 2}}] + kill(g[41])
    steps += [{'damage_actor': {'all': True, 'monster_ids': pods, 'amount': 100000}},
              {'advance_runtime': {'seconds': 1}},
              {'set_pose': {'map': KREEGFALL, 'x': 23552, 'y': 24064, 'z': 1216, 'yaw': 3.1416, 'pitch': 0}},
              {'clear_hostiles': {'radius': 9000, 'min': 1}},
              {'advance_runtime': {'seconds': 2}},
              {'assert': {'qbit_set': bits}},
              note('Controls: three ordinary placements far from all of that')]
    steps += kill(control_indices) + [{'advance_runtime': {'seconds': 1}}]
    steps += [{'assert': {'actor_visible': {'actor_index': i, 'dead': True}}} for i in control_indices]
    steps += [note('Leave for the Imp Crucible, wait a refill period (maps.yml default 672 days) there, come back')]
    steps += through_d01(673)
    steps += [note('Refilled: the controls stand again; everything finished is hidden, its QBits set'),
              {'assert': {'map': KREEGFALL, 'qbit_set': bits}}]
    steps += [{'assert': {'actor_visible': {'actor_index': i, 'dead': False, 'hidden': False}}}
              for i in control_indices]
    steps += hidden(g[1] + g[43] + g[44] + g[41] + pod_indices + garrison)
    steps += [note('H-93: the burnt brood tents stay burnt (their state follows 120007 on every load)'),
              {'play_lua': {'source': ' '.join(f'if mapvar("tent{i}_razed") ~= 1 then error("tent {i} stands again") end'
                                               for i in range(1, len(tents) + 1))}}]
    steps += [note("At night, without a refill: Kreegfall's night event shows group 41 again; Ashjaw stays gone"),
              {'console': {'line': 'time set 21:05'}}]
    steps += through_d01(0)
    steps += hidden(g[41] + g[43])
    steps += [{'assert': {'actor_visible': {'actor_index': control_indices[0], 'dead': False, 'hidden': False}}},
              note('A save and load keeps it'),
              {'save_game': {'name': 'vq_refill', 'path': 'saves/vq_refill.oysav'}},
              {'load_game': {'path': 'saves/vq_refill.oysav'}},
              {'advance_runtime': {'seconds': 1}}]
    steps += hidden(g[41] + g[43] + garrison[:3])
    return {'id': 'hesper.vq_kreegfall_refill',
            'title': "Kreegfall refills on MM's timer (H-79); Beachhead, Ashgate, the Creep, Ashjaw, the pods and the "
                     'Gap fort stay gone',
            'world': 'mm6', 'mode': 'faithful', 'tags': ['hesper', 'vq'], 'steps': steps}


# --- The loader's key tables --------------------------------------------------------------------------------------

def loader_tables():
    text = LOADER.read_text()
    text = re.sub(r'//[^\n]*', '', text)
    lists = {}
    for name, body in re.findall(r'const KeyList (\w+) = \{(.*?)\};', text, re.S):
        lists[name] = re.findall(r'"(\w+)"', body)

    def expand(body):
        keys = re.findall(r'"(\w+)"', body)
        for name in re.findall(r'\b([A-Z]\w*Keys)\b', body):
            keys += lists.get(name, [])
        return keys

    names = dict(re.findall(r'if \(value == "(\w+)"\)\s*\{\s*kind = ScenarioStepKind::(\w+);', text))
    table_text = text[text.index('static const std::vector<StepKeys> table'):]
    table_text = table_text[:table_text.index('return table;')]
    starts = [m.start() for m in re.finditer(r'\{ScenarioStepKind::', table_text)] + [len(table_text)]
    step_keys, any_keys = {}, set()
    for a, b in zip(starts, starts[1:]):
        entry = table_text[a:b]
        step_kind = re.match(r'\{ScenarioStepKind::(\w+)', entry).group(1)
        if re.search(r'\{\},\s*true\}', entry):
            any_keys.add(step_kind)
        step_keys[step_kind] = expand(entry[entry.index(',') + 1:])
    block_text = text[text.index('AssertBlockKeys = {'):]
    block_text = block_text[:block_text.index('};')]
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'\{"(\w+)",\s*(?=\{|[A-Z]\w*Keys)', block_text)]
    blocks = {}
    for (a, name), (b, _) in zip(marks, marks[1:] + [(len(block_text), None)]):
        blocks[name] = [k for k in expand(block_text[a:b]) if k != name]
    return {'names': names, 'steps': step_keys, 'any': any_keys, 'blocks': blocks,
            'common': lists['CommonStepKeys'], 'mechanism': lists['MechanismKeys']}


def check(path, tables):
    errors = []
    document = yaml.safe_load(Path(path).read_text())
    for field in ('id', 'world'):
        if not isinstance(document.get(field), (str, int)):
            errors.append(f'missing scalar field {field!r}')
    if document.get('mode', 'faithful') not in ('faithful', 'hybrid', 'unitized'):
        errors.append(f'unknown mode {document.get("mode")!r}')
    steps = document.get('steps')
    if not isinstance(steps, list):
        return [f'{path}: missing sequence field steps']

    def keys_of(node, allowed, where):
        if isinstance(node, dict):
            for key in node:
                if key not in allowed:
                    errors.append(f'{where}: unknown key {key!r}')

    for number, step in enumerate(steps, 1):
        where = f'step {number}'
        if not isinstance(step, dict):
            errors.append(f'{where}: not a mapping')
            continue
        commands = [k for k in step if k not in ('source_line', 'game') and not (k == 'todo' and
                                                                                not isinstance(step[k], dict))]
        if len(commands) != 1:
            errors.append(f'{where}: {len(commands)} command keys {commands}')
            continue
        name = commands[0]
        step_kind = tables['names'].get(name)
        if step_kind is None:
            errors.append(f'{where}: unknown step {name!r}')
            continue
        payload = step[name]
        where = f'{where} ({name})'
        if step_kind not in tables['any']:
            keys_of(payload, tables['steps'].get(step_kind, []) + tables['common'], where)
        if not isinstance(payload, dict):
            continue
        if name == 'assert':
            for block, allowed in tables['blocks'].items():
                keys_of(payload.get(block), allowed, f'{where} {block}')
        if name == 'wait_until':
            keys_of(payload.get('assert'), ['mechanism'], f'{where} assert')
            keys_of((payload.get('assert') or {}).get('mechanism'), tables['mechanism'], f'{where} mechanism')
        if name == 'press_action':
            keys_of(payload.get('expect'), ['dialogue_canceled'], f'{where} expect')
            keys_of(payload.get('expect_before'), ['dialog'], f'{where} expect_before')
    return [f'{path}: {e}' for e in errors]


class NoAliases(yaml.SafeDumper):
    def ignore_aliases(self, data):
        return True


def dump(path, data, source):
    path.parent.mkdir(parents=True, exist_ok=True)
    header = (f'# Written by tools/gen_campaign.py (lane V-Q) from {source}; do not edit, rerun the generator.\n')
    path.write_text(header + yaml.dump(data, Dumper=NoAliases, sort_keys=False, allow_unicode=True, width=120))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', nargs='+', metavar='FILE', help='only check these scenario files')
    args = parser.parse_args()
    tables = loader_tables()
    files = [Path(f) for f in args.check] if args.check else []
    if not args.check:
        full, resume = campaign()
        pieces = ('tests/slice_route.yml, maps/kreegfall/walk.yml and encounter.yml, tests/vw_gap_link.yml, '
                  'maps/d01-d14/playtest.yml and maps/vharakesh/route.yml')
        dump(OUT_ROUTE, full, pieces)
        dump(OUT_MAP2, resume, pieces + ' (from the map-1 checkpoint)')
        dump(OUT_REFILL, refill(), 'the installed Kreegfall scene and Lua (actor indices, event ids)')
        files = [OUT_ROUTE, OUT_MAP2, OUT_REFILL]
        for path in files:
            steps = yaml.safe_load(path.read_text())['steps']
            print(f'wrote {path.relative_to(PROJECT)}: {len(steps)} steps')
    errors = []
    for path in files:
        errors += check(path, tables)
    print('\n'.join(errors) if errors else f'loader keys: {len(files)} file(s) clean '
          f'({len(tables["names"])} step kinds, {len(tables["blocks"])} assert blocks read from the loader)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
