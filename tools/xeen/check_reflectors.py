#!/usr/bin/env python3
"""D-214 (2026-11-30, X1 p32 / X7 p9): the four Reflectors of M37 are the Ancients' column of the shared kit
(tools/xeen/kit_pieces.py reflector), cold until their element's bit and lit after it, on every map that has one.

  tools/xeen/check_reflectors.py [--maps xeen_x1,xeen_x7] [--root assets_dev]

For each of X1 (water), X5 (earth), X6 (air) and X7 (fire), from its L4 project and the installed map:
- reflector.pieces: the plinth, the column and the cap are the kit's models (reflector_*.gltf beside the project, as
  kit_pieces writes them), the column `thing:<el>_reflector` with the cold panel xcd<el> on its sides, the plinth and
  the cap on the column's event; the cold panel's picture is in the world (x2 and the cooked x4);
- reflector.glow: the light `thing:<el>_reflector_glow` (decoration xeen_reflector_<el>) hidden at the start, and in
  the installed scene invisible at load;
- reflector.state: a load event on the element's bit (m37.<el>) that sets the lit core xcore<el> on the column, shows
  the glow and switches the hum on, and else switches the hum off; the installed Lua has the same calls;
- reflector.click: the column's click runs A3's hook m37.reflector_<el> first and then, with the bit set, the same three
  effects;
- reflector.hum: `sound:reflector_hum` (humming) at the column, silent at load, its number in ids.lock.yml the one the
  events switch, and the installed scene's sound of that number the hum;
- reflector.clear: no decoration of the installed scene within 320 of the plinth (D-214: no props, no scatter).
Exit 1 on any finding.
"""
import argparse
import math
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/xeen'))
import kit_pieces as KP  # noqa: E402

MAPS = {'xeen_x1': 'water', 'xeen_x5': 'earth', 'xeen_x6': 'air', 'xeen_x7': 'fire'}


def cell_to_world(at):
    return ((at[0] - 64.0) * 512.0, (64.0 - at[1]) * 512.0)


def check(stem, element, assets):
    key = stem.split('_', 1)[1]
    project = ROOT / 'devdocs/xeen/briefs' / key / 'L4'
    errors = []

    def err(rule, text):
        errors.append(f'error {rule}: {stem}: {text}')

    sketch = yaml.safe_load(open(project / 'sketch.yml'))
    lock = yaml.safe_load(open(project / 'ids.lock.yml'))
    things = {s.get('id'): s for s in sketch.get('structures') or [] if isinstance(s, dict)}
    base = f'thing:{element}_reflector'
    glow = base + '_glow'
    bit = KP.REFLECTOR_QBITS[element]
    hook = f'XeenQuests.hook("m37.reflector_{element}")'

    # the pieces
    column = things.get(base)
    pieces = {'plinth': things.get(base + '_plinth'), 'column': column, 'cap': things.get(base + '_cap')}
    for piece, thing in pieces.items():
        name = KP.REFLECTOR_FILES[piece]
        if thing is None or thing.get('kind') != 'model' or (thing.get('from') or {}).get('glb') != name:
            err('reflector.pieces', f'no {piece} {base}{"" if piece == "column" else "_" + piece} from {name} '
                                    '(the kit: kit_pieces.reflector)')
            continue
        if not (project / name).exists():
            err('reflector.pieces', f'{name} is not beside the project ({project.relative_to(ROOT)})')
        if piece != 'column' and thing.get('same_event_as') != base:
            err('reflector.pieces', f'the {piece} does not carry the column\'s event (same_event_as {base})')
    if column is None:
        return errors
    if (column.get('textures') or {}).get('panel') != 'xcd' + element:
        err('reflector.pieces', f'the column\'s panels are {(column.get("textures") or {}).get("panel")}, not the cold '
                                f'xcd{element}')
    for path in (assets / f'worlds/xeen/textures_x2/xcd{element}.png',
                 assets / f'worlds/xeen/textures_x4/xcd{element}.oytex'):
        if not path.exists():
            err('reflector.pieces', f'{path.relative_to(assets)} is missing (common/reflector_panels.py, the cook)')

    # the glow
    light = things.get(glow)
    if light is None or light.get('decoration') != KP.REFLECTOR_GLOW[element] or not light.get('hidden'):
        err('reflector.glow', f'{glow} is not the hidden decoration {KP.REFLECTOR_GLOW[element]}')

    # the hum
    sounds = {s.get('id'): s for s in sketch.get('sounds') or []}
    hum = sounds.get(KP.REFLECTOR_HUM['id'])
    number = (lock.get('sounds') or {}).get(KP.REFLECTOR_HUM['id'])
    # YAML 1.1 reads the key `on` as true
    if hum is None or hum.get('sound') != 'humming' or hum.get('on', hum.get(True)) is not False:
        err('reflector.hum', f'{KP.REFLECTOR_HUM["id"]} is not a silent `humming` bed sound (beds/{key}.yml)')
    elif math.dist(hum['at'], column['at']) > 0.25:
        err('reflector.hum', f'the hum at {hum["at"]} is not at the column {column["at"]}')
    if number is None:
        err('reflector.hum', 'ids.lock.yml has no number for the hum (build the map)')

    # the state event and the click
    on = [{'set_texture': {'of': base, 'from': 'xcd' + element, 'to': 'xcore' + element}}, {'show': glow},
          {'lua': f'evt.SetMapVar("AmbientSound{number}", 1)'}]
    events = {e.get('id'): e for e in sketch.get('events') or [] if isinstance(e, dict)}
    state = events.get('evt:reflector_state')
    if state is None or state.get('trigger') != 'load' \
            or (state.get('condition') or {}).get('lua') != f'IsQBitSet(QBit({bit}))' or state.get('effects') != on \
            or state.get('else_effects') != [{'lua': f'evt.SetMapVar("AmbientSound{number}", 2)'}]:
        err('reflector.state', f'evt:reflector_state is not the load event on m37.{element} ({bit}) that lights the '
                               'panels, shows the glow and switches the hum (on, else off)')
    condition = (column.get('condition') or {}).get('lua', '')
    if not condition.startswith(hook) or f'IsQBitSet(QBit({bit}))' not in condition or column.get('effects') != on:
        err('reflector.click', f'the column\'s click does not run {hook} and then, with the bit, the three effects')

    # the installed map: its Lua, its scene
    lua_path = assets / f'worlds/xeen/events/maps/{stem}.lua'
    scene_path = assets / f'worlds/xeen/maps/{stem}.scene.yml'
    lua = lua_path.read_text() if lua_path.exists() else ''
    events_lock = lock.get('events') or {}
    cogs = lock.get('cogs') or {}
    texture_cog = cogs.get(f'cog:{base}:xcd{element}')
    glow_cog = cogs.get(f'cog:{glow}')
    for name in ('evt:reflector_state', f'evt:{base}'):
        number_e = events_lock.get(name)
        body = re.search(r'RegisterEvent\(%s,.*?\nend' % number_e, lua, re.S) if number_e else None
        text = body.group(0) if body else ''
        for call in (f'evt.SetTexture({texture_cog}, "xcore{element}")', f'evt.SetSprite({glow_cog}, 1)',
                     f'evt.SetMapVar("AmbientSound{number}", 1)'):
            if call not in text:
                err('reflector.state' if name == 'evt:reflector_state' else 'reflector.click',
                    f'the installed Lua\'s {name} ({number_e}) has no {call}: install the map built from its L4')
    scene = yaml.safe_load(open(scene_path)) if scene_path.exists() else {}
    snd = [s for s in scene.get('ambient_sounds') or [] if s.get('key') == number]
    if not snd or snd[0].get('sound') != 'humming' or snd[0].get('start_on') is not False:
        err('reflector.hum', f'the installed scene\'s sound {number} is not the silent hum')
    cx, cy = cell_to_world(column['at'])
    reach = KP.REFLECTOR_PLINTH[0] / 2.0 + KP.REFLECTOR_CLEAR
    shown = 0
    for entity in scene.get('entities') or []:
        pos = entity.get('position') or {}
        if entity.get('name') == KP.REFLECTOR_GLOW[element]:
            shown += 1
            if not (int(entity.get('initial_decoration_flag') or 0) & 32):
                err('reflector.glow', 'the installed glow is not invisible at load')
            continue
        d = max(abs(pos.get('x', 1e9) - cx), abs(pos.get('y', 1e9) - cy))
        if d < reach:
            err('reflector.clear', f'{entity.get("name")} stands {d:.0f} from the column ({reach:.0f} kept clear: '
                                   'the plinth and 320 round it)')
    if shown != 1:
        err('reflector.glow', f'the installed scene has {shown} {KP.REFLECTOR_GLOW[element]} (one)')
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--maps', default=','.join(MAPS))
    ap.add_argument('--root', default=str(ROOT / 'assets_dev'))
    args = ap.parse_args()
    assets = Path(args.root)
    total = []
    for stem in args.maps.split(','):
        found = check(stem, MAPS[stem], assets)
        for line in found:
            print(line)
        print(f'{stem}: {len(found)} error(s)')
        total += found
    print(f'check_reflectors: {len(total)} error(s) on {len(args.maps.split(","))} maps')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
