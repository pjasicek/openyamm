"""In-game check of the Hesper ground items (lane GI): every Hesper item row (11000-11999), on Kreegfall
ground (Ashgate square, flat at 1152) and on a dungeon floor (D11's gate yard, floor 0).

Writes into output/hesper_hive/GI/ingame/:
  check_<place>.yml  headless scenario: every item dropped in front of the party one at a time; the crosshair swept
                     down until hover() names it; the hover must name the item and must not carry the placeholder's
                     "missing 3D model" text; interact() picks it up (held() or the packs), then it is put away.
  drop_<place>.yml   headless scenario: every item dropped in a grid and left to settle, saved as gi_<place>.oysav
                     (the capture save).
  tour_<place>.yml   screenshot tour over the grid (HUD off), for run_game.sh --isolated --save.
Usage: python3 -I scripts/ingame_check.py"""
import json
import math
import os
import re

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
HIVE = os.path.join(REPO, 'level_generation', 'projects', 'hesper_hive')
OUT = os.path.join(REPO, 'output', 'hesper_hive', 'GI', 'ingame')
# The party's eye over its feet in a tour (measured on D11: feet 40 and 100 over the floor gave the same view).
EYE = 160
THROW = 185
# place: (map, start map for new_game_flow, party pose for the one-by-one check, grid centre, ground z)
PLACES = {
    'kreegfall': ('hh_kreegfall.odm', (-2048, -7168, 1152), 1152),
    'd11': ('hh_d11.blv', (0, 2560, 0), 0),
}


def items():
    """(id, name, icon, length) of every Hesper item row (11000-11999), relics on engine icons included."""
    rows = yaml.safe_load(open(os.path.join(HIVE, 'world', 'source', 'items.yml')))['items']
    bindings = open(os.path.join(HIVE, 'world', 'world_items', 'items.yml')).read()
    lengths = {m.group(1): float(m.group(2)) for m in re.finditer(r'icon: ([^,]+), model: [^,]+, length: ([0-9.]+)',
                                                                   bindings)}
    engine = open(os.path.join(REPO, 'assets_dev', 'engine', 'world_items', 'items.yml')).read()
    lengths.update({m.group(1): float(m.group(2)) for m in re.finditer(
        r'icon: ([^,]+), model: [^,]+, length: ([0-9.]+)', engine)})
    # Designs not bound yet take their planned length (designs.json).
    for icon, design in json.load(open(os.path.join(HERE, 'designs.json'))).items():
        lengths.setdefault(icon, design['length'])
    installed = {}
    for line in open(os.path.join(REPO, 'assets_dev', 'worlds', 'hesper', 'data_tables', 'items.txt')).readlines()[2:]:
        cells = line.split('\t')
        installed[int(cells[0])] = cells[1]
    result = []
    for row in rows.values():
        # A relic without its own icon shows its like-item's engine icon (and engine model).
        icon = row.get('icon') or installed[row['id']]
        result.append((row['id'], row['name'], icon, lengths.get(icon, 0.0)))
    return sorted(result, key=lambda r: (r[3] > 100, r[0]))


def grid(cx, cy):
    """Small items in rows of ten (100 x 110) north of the centre, long ones in rows of five (250 x 220) south."""
    small = [i for i in items() if i[3] <= 100]
    long = [i for i in items() if i[3] > 100]
    spots = []
    for index, item in enumerate(small):
        spots.append((item, cx - 450 + (index % 10) * 100, cy + 100 + (index // 10) * 110))
    for index, item in enumerate(long):
        spots.append((item, cx - 500 + (index % 5) * 250, cy - 80 - (index // 5) * 220))
    return spots


def start(place):
    stem, (x, y, z), ground = PLACES[place]
    # Four members: one character's packs fill before 51 items are picked up (then the hand stays full).
    party = {'members': [{'name': n, 'class': 'Master Wizard', 'level': 30, 'skills': [], 'equipment': {}}
                         for n in ('Ana', 'Bors', 'Cael', 'Dara')]}
    return [{'new_game_flow': {'start_map': stem, 'party': party}},
            {'setup_shortcut': {'kind': 'immortal', 'value': True}},
            {'advance_runtime': {'seconds': 2.0, 'present_dialogs': True}},
            {'play_lua': {'source': 'for _ = 1, 3 do if not close() then break end end; clear_hostiles(100000)'}},
            {'set_pose': {'map': stem, 'x': x, 'y': y, 'z': z, 'yaw': 1.5708, 'pitch': 0.0}},
            {'advance_runtime': {'seconds': 2.0}},
            {'play_lua': {'source': 'clear_hostiles(100000)'}}]


def check(place):
    stem, (x, y, z), ground = PLACES[place]
    steps = start(place)
    unidentified = {}
    for line in open(os.path.join(REPO, 'assets_dev', 'worlds', 'hesper', 'data_tables', 'items.txt')).readlines()[2:]:
        cells = line.split('\t')
        unidentified[int(cells[0])] = cells[10]
    for item_id, name, icon, length in items():
        # Facing east from the centre, the item lands 160 ahead; the crosshair is swept from level down to 75 degrees.
        steps.append({'set_pose': {'map': stem, 'x': x - 120, 'y': y, 'z': z, 'yaw': 0.0, 'pitch': 0.0}})
        steps.append({'console': {'line': f'item drop {item_id}'}})
        steps.append({'advance_runtime': {'seconds': 1.5}})
        lua = f"""
-- An artifact lies unidentified: its hover names it by the unidentified name.
local name, other, found = {json.dumps(name)}, {json.dumps(unidentified[item_id])}, nil
if ground_items({item_id}) < 1 then error(name .. ": not on the ground after the drop") end
for step = 0, 75 do
  pose({x - 120}, {y}, {z}, 0.0, -math.rad(step))
  wait(0.05)
  local text = hover()
  if string.find(text, "missing 3D model", 1, true) then error(name .. ": placeholder: " .. text) end
  local lower = string.lower(text)
  if string.find(lower, string.lower(name), 1, true) or string.find(lower, string.lower(other), 1, true) then
    found = step; log("GI hover [" .. text .. "]"); break
  end
end
if not found then error(name .. ": the crosshair never named it") end
interact()
wait(0.3)
local got = held() == {item_id} or has_item({item_id})
if not got or ground_items({item_id}) ~= 0 then error(name .. ": not picked up") end
if held() ~= 0 and not stow() then error(name .. ": picked up but the packs are full") end
log("GI {place} {item_id} " .. name .. ": hover at " .. found .. " degrees, picked up")
"""
        steps.append({'play_lua': {'source': lua}})
    return {'id': f'hesper_gi.ground_items_{place}', 'title': f'Every Hesper item on the ground ({place}): model, '
            'hover and pick-up', 'world': 'mm6', 'mode': 'faithful', 'tags': ['hesper', 'items'], 'steps': steps}


def drop(place):
    stem, (x, y, z), ground = PLACES[place]
    steps = start(place)
    for (item_id, name, icon, length), dx, dy in grid(x, y):
        # A drop is thrown along the party's facing (200 units/s, 32 degrees up: GameplayHeldItemDropRequest), so it
        # starts THROW short of its spot (the party faces north; measured with the crosshair sweep: about 185).
        steps.append({'console': {'line': f'item drop {item_id} {dx:.0f} {dy - THROW:.0f} {ground + 40:.0f}'}})
    steps += [{'advance_runtime': {'seconds': 4.0}},
              {'set_pose': {'map': stem, 'x': x, 'y': y - 900, 'z': z, 'yaw': 1.5708, 'pitch': -0.5}},
              {'advance_runtime': {'seconds': 1.0}},
              {'save_game': f'gi_{place}'}]
    return {'id': f'hesper_gi.ground_items_drop_{place}', 'title': f'Every Hesper item dropped in a grid ({place})',
            'world': 'mm6', 'mode': 'faithful', 'tags': ['hesper', 'items'], 'steps': steps}


def tour(place):
    stem, (x, y, z), ground = PLACES[place]
    eye = ground + 150
    shots = [('overview', [x, y - 950, ground + 700], 1.5708, -0.62)]
    # One close shot per item (named by its id, for the review page), from the south, looking north and down. A tour
    # position is the party's feet (the eye stands about EYE higher; the party cannot go lower than the floor), so
    # long items lift the party to see all of them; the sight line meets the floor at the item.
    for (item_id, name, icon, length), dx, dy in grid(x, y):
        lift, pitch = (0.0, 1.0) if length <= 100 else (length * 0.6, 0.9)
        # Small items: 50 more back, measured on D11 (they sat 15 degrees under the centre of the view).
        reach = (EYE + lift) / math.tan(pitch) + (50.0 if length <= 100 else 0.0)
        shots.append((f'item_{item_id}', [dx, round(dy - reach, 1), ground + lift], 1.5708, -pitch))
    return {'output_dir': os.path.join(OUT, place), 'settle_seconds': 2.5, 'exit': True,
            'shots': [{'name': name, 'position': position, 'yaw': yaw, 'pitch': pitch, 'time': '12:00',
                       'commands': ['render hud off']} for name, position, yaw, pitch in shots]}


def main():
    os.makedirs(OUT, exist_ok=True)
    for place in PLACES:
        for kind, maker in (('check', check), ('drop', drop), ('tour', tour)):
            with open(os.path.join(OUT, f'{kind}_{place}.yml'), 'w') as handle:
                yaml.safe_dump(maker(place), handle, sort_keys=False, width=200)
    print(len(items()), 'items;', OUT)


if __name__ == '__main__':
    main()
