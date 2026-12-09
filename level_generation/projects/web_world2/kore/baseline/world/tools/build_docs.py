#!/usr/bin/env python3
"""Kore baseline, lane W: checks dungeons.yml and outdoor.yml and writes the generated parts of the lane's documents.

    python3 tools/build_docs.py            # check, then write dungeons.md and outdoor.md
    python3 tools/build_docs.py --check    # check only

dungeons.md    = tools/heads/dungeons_head.md    + the generated tables and floor plans.
breakables.md  = tools/heads/breakables_head.md  + the generated tables (what breaks, water, ambush spaces).
outdoor.md     = tools/heads/outdoor_head.md     + the generated tables.
environment.md = tools/heads/environment_head.md + the generated tables.
Reads only this folder's files. No game, no Studio.
"""
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
PASSABLE = {'door', 'arch', 'gate', 'lift', 'ramp', 'ladder', 'hole', 'bridge'}
VAULTS = {}      # dungeon id -> boxes of the vaults and cells breakables.yml places (filled by check_breakables)


def num(v):
    return f'{int(round(v)):,}'


def size(room):
    x0, y0, x1, y1 = room['rect']
    return x1 - x0, y1 - y0


def shape_factor(shape):
    """Floor area of the shape as a share of its box."""
    return {'rect': 1.0, 'oct': 0.8284, 'hex': 0.75, 'round': 0.8038}.get(shape, 1.0)


def floor_area(room):
    w, d = size(room)
    return w * d * shape_factor(room.get('shape', 'rect'))


def gap(a, b):
    """(gap between the two boxes, overlap along the shared side); negative gap: the boxes overlap."""
    ax0, ay0, ax1, ay1 = a['rect']
    bx0, by0, bx1, by1 = b['rect']
    dx = max(bx0 - ax1, ax0 - bx1)
    dy = max(by0 - ay1, ay0 - by1)
    ox = min(ax1, bx1) - max(ax0, bx0)
    oy = min(ay1, by1) - max(ay0, by0)
    if dx >= 0 and dy < 0:
        return dx, oy
    if dy >= 0 and dx < 0:
        return dy, ox
    if dx < 0 and dy < 0:
        return max(dx, dy), min(ox, oy)
    return math.hypot(dx, dy), 0


def z_overlap(a, b):
    return min(a['z'] + a['h'], b['z'] + b['h']) - max(a['z'], b['z'])


def check_dungeons(data):
    rules = data['rules']
    errors = []
    for dungeon in data['dungeons']:
        did = dungeon['id']
        rooms = {room['n']: room for room in dungeon['rooms']}
        bigs = 0
        for room in dungeon['rooms']:
            w, d = size(room)
            short, long_ = min(w, d), max(w, d)
            kind = room['kind']
            where = f"{did} {room['name']}"
            if any(abs(v) > 32767 for v in room['rect']):
                errors.append(f'{where}: outside the BLV coordinate range')
            if kind == 'corridor':
                rule = rules['corridor']
                if short < rule['width'] or room['h'] < rule['height'] or long_ > rule['max_run']:
                    errors.append(f'{where}: corridor {short} x {long_} x {room["h"]} breaks {rule}')
            elif kind in ('entry', 'side'):
                rule = rules[kind]
                if short < rule['short'] or room['h'] < rule['height']:
                    errors.append(f'{where}: {kind} {short} x {long_} x {room["h"]} breaks {rule}')
            elif kind == 'fight':
                rule = rules['fight']
                if short < rule['short'] or floor_area(room) < rule['area'] or room['h'] < rule['height']:
                    errors.append(f'{where}: fight room {short} x {long_} x {room["h"]} '
                                  f'area {floor_area(room):.0f} breaks {rule}')
            elif kind == 'big':
                rule = rules['big']
                bigs += 1
                if short < rule['short'] or long_ < rule['long'] or room['h'] < rule['height']:
                    errors.append(f'{where}: big room {short} x {long_} x {room["h"]} breaks {rule}')
            elif kind == 'arena':
                rule = rules['arena'][dungeon['size']]
                bigs += 1
                if short < rule['short'] or room['h'] < rule['height']:
                    errors.append(f'{where}: arena {short} x {long_} x {room["h"]} breaks {rule}')
            elif kind in ('shaft', 'ramp'):
                if short < rules['fight']['short'] and kind == 'shaft':
                    errors.append(f'{where}: shaft only {short} wide')
            elif kind == 'court':
                rule = rules['court']
                bigs += 1
                if short < rule['short'] or room['h'] < rule['height']:
                    errors.append(f'{where}: court {short} x {long_} x {room["h"]} breaks {rule}')
            elif kind == 'street':
                rule = rules['street']
                if short < rule['width'] or room['h'] < rule['height']:
                    errors.append(f'{where}: street {short} wide breaks {rule}')
            elif kind in ('platform', 'vista'):
                pass
            else:
                errors.append(f'{where}: unknown kind {kind}')
        if bigs < rules['big_rooms_per_dungeon']:
            errors.append(f'{did}: only {bigs} big rooms')
        # Overlaps: two rooms may share ground only when one stands inside the other or their heights are apart.
        listed = dungeon['rooms']
        for i, a in enumerate(listed):
            for b in listed[i + 1:]:
                if a.get('inside') == b['n'] or b.get('inside') == a['n']:
                    continue
                if a.get('inside') and a.get('inside') == b.get('inside'):
                    continue
                g, _ = gap(a, b)
                if g < 0 and z_overlap(a, b) > 0:
                    if {a['kind'], b['kind']} & {'ramp'}:
                        continue        # a ramp comes up through the floor of the room above it
                    inside = a.get('inside') or b.get('inside')
                    host = rooms.get(inside)
                    other = b if a.get('inside') else a
                    if host is not None and (other.get('inside') == inside or other['n'] == inside):
                        continue
                    errors.append(f"{did}: {a['name']} and {b['name']} overlap")
        for link in dungeon['links']:
            a, b = rooms[link['a']], rooms[link['b']]
            where = f"{did} {a['name']} - {b['name']}"
            width, height = link['door']
            kind = link['kind']
            need = (dungeon.get('roamer') or {}).get('needs')
            if need and kind in ('door', 'arch', 'gate', 'ramp', 'lift', 'bridge') \
                    and (width < need[0] or height < need[1]):
                errors.append(f"{where}: opening {width} x {height} does not pass {dungeon['roamer']['widest']} "
                              f"({need[0]} x {need[1]})")
            if kind == 'gate':
                rule = rules['gate']
            elif kind in ('pane',):
                rule = {'width': 0, 'height': 0}
            else:
                rule = rules['door']
            if width < rule['width'] or height < rule['height']:
                errors.append(f'{where}: opening {width} x {height} under {rule}')
            contained = a.get('inside') == b['n'] or b.get('inside') == a['n'] \
                or (a.get('inside') and a.get('inside') == b.get('inside'))
            g, overlap = gap(a, b)
            if contained:
                continue
            if g < 0:
                if kind not in ('ramp', 'hole', 'lift', 'ladder', 'bridge', 'pane', 'gate', 'arch'):
                    errors.append(f'{where}: rooms overlap but the link is a {kind}')
                continue
            if g > 512:
                errors.append(f'{where}: rooms are {g:.0f} apart')
            elif overlap < width and kind != 'pane':
                errors.append(f'{where}: only {overlap} of shared wall for an opening {width} wide')
        reached = {dungeon['rooms'][0]['n']}
        grew = True
        while grew:
            grew = False
            for link in dungeon['links']:
                if link['kind'] in PASSABLE and ((link['a'] in reached) != (link['b'] in reached)):
                    reached |= {link['a'], link['b']}
                    grew = True
        for room in dungeon['rooms']:
            if room['kind'] != 'vista' and room['n'] not in reached:
                errors.append(f"{did}: {room['name']} cannot be reached")
    return errors


def plan(dungeon, level=None):
    """A floor plan in text: one character is 256 units east-west, one line 512 north-south."""
    rooms = [r for r in dungeon['rooms'] if r['kind'] != 'vista' and (level is None or r.get('level') == level)]
    rooms = rooms + [v for v in VAULTS.get(dungeon['id'], []) if level is None or v.get('level') == level]
    if not rooms:
        return ''
    sx, sy = 256, 512
    x0 = min(r['rect'][0] for r in rooms)
    x1 = max(r['rect'][2] for r in rooms)
    y0 = min(r['rect'][1] for r in rooms)
    y1 = max(r['rect'][3] for r in rooms)
    cols = int(math.ceil((x1 - x0) / sx)) + 1
    rows = int(math.ceil((y1 - y0) / sy)) + 1
    grid = [[' '] * cols for _ in range(rows)]

    def put(cx, cy, text):
        for k, ch in enumerate(text):
            if 0 <= cy < rows and 0 <= cx + k < cols:
                grid[cy][cx + k] = ch

    ordered = sorted(rooms, key=lambda r: (1 if r.get('inside') else 0, -(size(r)[0] * size(r)[1])))
    labelled = []
    for room in ordered:
        rx0, ry0, rx1, ry1 = room['rect']
        c0 = int(round((rx0 - x0) / sx))
        c1 = max(c0 + 2, int(round((rx1 - x0) / sx)))
        r0 = int(round((y1 - ry1) / sy))
        r1 = max(r0 + 2, int(round((y1 - ry0) / sy)))
        inner = (bool(room.get('inside')) and room['kind'] != 'arena' and dungeon['id'] != 'D13') \
            or room['kind'] == 'vault'
        edge_h, edge_v, corner = ('.', ':', '.') if inner else ('-', '|', '+')
        for c in range(c0, c1 + 1):
            for r in (r0, r1):
                if 0 <= r < rows and 0 <= c < cols:
                    grid[r][c] = edge_h
        for r in range(r0, r1 + 1):
            for c in (c0, c1):
                if 0 <= r < rows and 0 <= c < cols:
                    grid[r][c] = edge_v
        for r in (r0, r1):
            for c in (c0, c1):
                if 0 <= r < rows and 0 <= c < cols:
                    grid[r][c] = corner
        label = str(room['n']) + ('*' if room['kind'] == 'arena' else '')
        if room['kind'] == 'vault':
            label = room['label']
        row, col = (r0 + r1) // 2, (c0 + c1) // 2 - len(label) // 2
        hidden = any(o is not room and o.get('inside') in (room['n'], room.get('inside')) and o['n'] != room.get('inside')
                     and o['rect'][0] <= (room['rect'][0] + room['rect'][2]) / 2 <= o['rect'][2]
                     and o['rect'][1] <= (room['rect'][1] + room['rect'][3]) / 2 <= o['rect'][3]
                     and size(o)[0] * size(o)[1] < size(room)[0] * size(room)[1] for o in rooms)
        if hidden:      # a smaller deck covers this room's middle: label it in a corner
            row, col = r1 - 1, c0 + 2 + 3 * sum(1 for o in labelled if o == (r1 - 1, c0))
            labelled.append((r1 - 1, c0))
        put(col, row, label)
    return '\n'.join(''.join(line).rstrip() for line in grid)


def dungeon_docs(data):
    rules = data['rules']
    out = []
    out.append('## The arrival map and the fourteen dungeons at a glance\n')
    out.append('Generated from `dungeons.yml`. Floor is the walkable floor of the listed rooms (views left out), in '
               'millions of square units. Hesper\'s dungeons of the same class are in the table above. R00 is the '
               'arrival map, open to the sky (size A).\n')
    out.append('| Dungeon | Size | Rooms | Big rooms (floor, ceiling) | Boss room (floor, ceiling) | Floor | '
               'Smallest fight room | Narrowest door |')
    out.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
    for dungeon in data['dungeons']:
        rooms = [r for r in dungeon['rooms'] if r['kind'] != 'vista']
        bigs = [r for r in rooms if r['kind'] in ('big', 'court')]
        arena = next(r for r in rooms if r['kind'] == 'arena')
        fights = [r for r in rooms if r['kind'] in ('fight', 'big', 'arena', 'court')]
        smallest = min(fights, key=floor_area)
        total = sum(floor_area(r) for r in rooms if r['kind'] != 'platform' or r['kind'] == 'arena')
        doors = [link['door'] for link in dungeon['links'] if link['kind'] in PASSABLE]
        narrow = min(doors, key=lambda d: d[0])
        big_text = '; '.join(f"{r['name']} {num(size(r)[0])} x {num(size(r)[1])}, {num(r['h'])}" for r in bigs)
        out.append(f"| {dungeon['id']} {dungeon['name']}{' (optional)' if dungeon.get('optional') else ''} | "
                   f"{dungeon['size']} | {len(rooms)} | {big_text} | "
                   f"{arena['name']} {num(size(arena)[0])} x {num(size(arena)[1])}, {num(arena['h'])} | "
                   f"{total / 1e6:.1f} M | {smallest['name']} {num(size(smallest)[0])} x {num(size(smallest)[1])} | "
                   f"{narrow[0]} x {narrow[1]} |")
    out.append('')
    kinds = {}
    for dungeon in data['dungeons']:
        if not dungeon['id'].startswith('D'):
            continue
        for room in dungeon['rooms']:
            kinds.setdefault(room['kind'], []).append(room)
    fights = kinds.get('fight', []) + kinds.get('big', [])
    shorts = sorted(min(size(r)) for r in fights)
    areas = sorted(floor_area(r) for r in fights)
    heights = sorted(r['h'] for r in fights)
    arenas = kinds.get('arena', [])

    def med(values):
        return values[len(values) // 2]
    out.append(f"Across the fourteen: {len(fights)} fight and big rooms, short side {num(shorts[0])} to "
               f"{num(shorts[-1])} (median {num(med(shorts))}), floor {areas[0] / 1e6:.1f} M to {areas[-1] / 1e6:.1f} M "
               f"(median {med(areas) / 1e6:.1f} M), ceiling {num(heights[0])} to {num(heights[-1])} "
               f"(median {num(med(heights))}). Boss rooms: short side "
               f"{num(min(min(size(r)) for r in arenas))} to {num(max(min(size(r)) for r in arenas))}. "
               f"Corridors: {len(kinds.get('corridor', []))}.\n")

    out.append('## Dungeon by dungeon\n')
    out.append('In the plans one character is 256 units east to west and one line is 512 north to south; north is up. '
               'A number is a room of the table under the plan, a star marks the boss room, dotted outlines are decks '
               'inside a taller room, and a dotted box with a letter is a vault or cell of `breakables.md` (a for the '
               'map\'s first, b for its second). Views (the rooms behind glass) are left out of the plans.\n')
    status_words = {'exists': 'exists', 'studio': 'Studio work', 'engine': 'engine work', 'lua': 'map Lua',
                    'proof': 'to prove in slice 1'}
    for dungeon in data['dungeons']:
        out.append(f"### {dungeon['id']} {dungeon['name']} ({dungeon['size']}, {dungeon['tiles']}"
                   f"{', optional, built last' if dungeon.get('optional') else ''})\n")
        door = dungeon['door']
        out.append(f"`{dungeon['stem']}`. Door: {door['from']}" + (f"; leads on to {door['to']}" if door.get('to') else '')
                   + f". Sized for the {dungeon['sized_for']} body class. Boss: {dungeon['boss']}.\n")
        roamer = dungeon.get('roamer')
        if roamer:
            passable = [link['door'] for link in dungeon['links'] if link['kind'] in ('door', 'arch', 'gate', 'ramp',
                                                                                      'lift', 'bridge')]
            narrow = min(passable, key=lambda d: d[0])
            low = min(passable, key=lambda d: d[1])
            out.append(f"Largest roaming body (lane C, `combat/BODIES.md`): {roamer['widest']}. With the tallest body "
                       f"of the dungeon it needs an opening {roamer['needs'][0]} x {roamer['needs'][1]}; the narrowest "
                       f"opening a monster can use here is {narrow[0]} wide and the lowest {low[1]} high. The boss stays "
                       f"in its room.\n")
        levels = []
        for room in dungeon['rooms']:
            level = room.get('level')
            if level not in levels:
                levels.append(level)
        if levels == [None]:
            out.append('```text\n' + plan(dungeon) + '\n```\n')
        else:
            for level in levels:
                text = plan(dungeon, level)
                if text:
                    out.append(f'Level "{level}":\n\n```text\n' + text + '\n```\n')
        out.append('| # | Room | Kind | Floor (east-west x north-south) | Floor height | Ceiling | What is in it |')
        out.append('| --- | --- | --- | --- | --- | --- | --- |')
        for room in dungeon['rooms']:
            w, d = size(room)
            shape = {'rect': '', 'oct': ', eight-sided', 'hex': ', six-sided', 'round': ', round'}[room.get('shape', 'rect')]
            rise = f" (climbs {num(room['rise'])})" if room.get('rise') else ''
            kind = {'vista': 'view', 'arena': 'boss room', 'court': 'open court',
                    'street': 'open way'}.get(room['kind'], room['kind'])
            out.append(f"| {room['n']} | {room['name']} | {kind} | {num(w)} x {num(d)}{shape} | {num(room['z'])}{rise} | "
                       f"{num(room['h'])} | {room['note']} |")
        out.append('')
        rooms = {room['n']: room for room in dungeon['rooms']}
        words = {'door': 'door', 'arch': 'open arch', 'gate': 'boss door', 'lift': 'lift', 'ramp': 'ramp',
                 'ladder': 'ladder', 'hole': 'floor opening', 'pane': 'glass', 'bridge': 'bridge'}
        links = '; '.join(f"{link['a']} to {link['b']} {words[link['kind']]} {link['door'][0]} x {link['door'][1]}"
                          for link in dungeon['links'])
        out.append(f"Openings (width x height): {links}.\n")
        out.append(f"Set piece: {dungeon['set_piece']}\n")
        out.append('| The set piece needs | State | Where it comes from |')
        out.append('| --- | --- | --- |')
        for need in dungeon['needs']:
            out.append(f"| {need['what']} | {status_words[need['status']]} | {need['source']} |")
        out.append('')
        arena = dungeon['arena']
        out.append(f"Boss room: {rooms[arena['room']]['name']}, clear floor {num(arena['clear'][0])} x "
                   f"{num(arena['clear'][1])}, ceiling {num(arena['ceiling'])}. {arena['features'][0].upper()}"
                   f"{arena['features'][1:]}.\n")
    return '\n'.join(out)


# ---------------------------------------------------------------------------------------------------------------
# Outdoor
def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def check_outdoor(data):
    errors = []
    fmt = data['format']
    lo, hi = fmt['wall_line']
    for key, m in data['maps'].items():
        names = set()
        for site in m['sites']:
            x, y = site['cell']
            if site['id'] in names:
                errors.append(f"{key}: site id {site['id']} twice")
            names.add(site['id'])
            slack = 2.5 if site.get('in_wall') else 0
            if not (lo - slack <= x <= hi + slack and lo - slack <= y <= hi + slack):
                errors.append(f"{key}: {site['name']} at {site['cell']} is outside the closed ground {lo}..{hi}")
        for zone in m['zones']:
            for x, y in zone['polygon']:
                if not (lo <= x <= hi and lo <= y <= hi):
                    errors.append(f"{key}: zone {zone['name']} corner ({x}, {y}) is outside {lo}..{hi}")
        if len(m['edges']) != 4:
            errors.append(f'{key}: needs four edges')
        halts = [s for s in m['sites'] if s['kind'] == 'halt']
        if halts:
            limit = data['travel']['max_cells_to_halt']
            for site in m['sites']:
                if site['kind'] in ('halt', 'bank', 'post', 'leak', 'canister', 'cradle', 'typebed', 'beacon'):
                    continue
                nearest = min(dist(site['cell'], h['cell']) for h in halts)
                if nearest > limit and not site.get('far_ok'):
                    errors.append(f"{key}: {site['name']} is {nearest:.1f} cells from a halt (limit {limit})")
            near = data['travel']['cradle_max_cells']
            cradles = [s for s in m['sites'] if s['kind'] == 'cradle']
            if len(cradles) != len(halts):
                errors.append(f"{key}: {len(cradles)} Cradles for {len(halts)} halts")
            for halt in halts:
                beside = [c for c in cradles if dist(c['cell'], halt['cell']) <= near]
                if len(beside) != 1:
                    errors.append(f"{key}: {halt['name']} has {len(beside)} Cradles within {near} cells")
            by_id = {s['id']: s for s in m['sites']}
            for site in m['sites']:
                if site['kind'] == 'typebed':
                    d = dist(site['cell'], by_id[site['halt']]['cell'])
                    if d > near:
                        errors.append(f"{key}: {site['name']} is {d:.1f} cells from its halt")
                    for other in m['sites']:
                        if other is not site and other['cell'] == site['cell']:
                            errors.append(f"{key}: {site['name']} shares a cell with {other['name']}")
    return errors


def seconds(cells, data, speed):
    return cells * data['format']['cell'] / speed


def outdoor_docs(data):
    out = []
    fmt = data['format']
    sp = data['speeds']
    cell = fmt['cell']
    detour = data['travel']['detour']
    out.append('## Generated tables\n')
    out.append('From `outdoor.yml` by `tools/build_docs.py`. Distances are straight lines in cells times '
               f'{detour} for the way round things. Times are real seconds at a run ({sp["run"]} units per second) and '
               f'with Fleet Foot at Master while no enemy is near ({sp["fleet_foot_master_calm"]} units per second).\n')
    for key, m in data['maps'].items():
        out.append(f"### {m['name']}: zones\n")
        out.append('| Zone | Cells (east-west x north-south) | Units | Ground height | Ground | What is there |')
        out.append('| --- | --- | --- | --- | --- | --- |')
        for zone in m['zones']:
            xs = [p[0] for p in zone['polygon']]
            ys = [p[1] for p in zone['polygon']]
            w, d = max(xs) - min(xs), max(ys) - min(ys)
            out.append(f"| {zone['name']} | {w:g} x {d:g} | {num(w * cell)} x {num(d * cell)} | {zone['z']} | "
                       f"{zone['ground']} | {zone['note']} |")
        out.append('')
        out.append(f"### {m['name']}: the four edges\n")
        out.append('| Edge | What stops the party | Where | Height | What stands beyond | Seen on foot |')
        out.append('| --- | --- | --- | --- | --- | --- |')
        for edge in m['edges']:
            out.append(f"| {edge['side']} | {edge['closure']} | {edge['line']} | {edge['height']} | {edge['beyond']} | "
                       f"{edge['seen']} |")
        out.append('')
        legs = m.get('legs', [])
        sites = {s['id']: s for s in m['sites']}
        if legs:
            out.append(f"### {m['name']}: walking times\n")
            out.append('| From | To | Cells | At a run | With Fleet Foot | Note |')
            out.append('| --- | --- | --- | --- | --- | --- |')
            for leg in legs:
                a, b = sites[leg['from']], sites[leg['to']]
                cells = dist(a['cell'], b['cell']) * leg.get('detour', detour)
                out.append(f"| {a['name']} | {b['name']} | {cells:.0f} | {seconds(cells, data, sp['run']):.0f} s | "
                           f"{seconds(cells, data, sp['fleet_foot_master_calm']):.0f} s | {leg.get('note', '')} |")
            out.append('')
        halts = [s for s in m['sites'] if s['kind'] == 'halt']
        if halts:
            out.append(f"### {m['name']}: halts, and how far everything is from one\n")
            out.append('| Site | Kind | Cell | Nearest halt | Cells | At a run |')
            out.append('| --- | --- | --- | --- | --- | --- |')
            worst = 0
            for site in m['sites']:
                if site['kind'] in ('halt', 'bank', 'post', 'cradle', 'typebed', 'beacon', 'canister'):
                    continue
                nearest = min(halts, key=lambda h: dist(site['cell'], h['cell']))
                cells = dist(site['cell'], nearest['cell']) * detour
                worst = max(worst, cells)
                out.append(f"| {site['name']} | {site['kind']} | ({site['cell'][0]:g}, {site['cell'][1]:g}) | "
                           f"{nearest['name']} | {cells:.0f} | {seconds(cells, data, sp['run']):.0f} s |")
            out.append('')
            loop = sum(dist(halts[i]['cell'], halts[(i + 1) % len(halts)]['cell']) for i in range(len(halts)))
            out.append(f"The loop of {len(halts)} halts is {loop:.0f} cells long. The longest walk from any site to a "
                       f"halt is {worst:.0f} cells ({seconds(worst, data, sp['run']):.0f} s at a run).\n")
            cradles = [s for s in m['sites'] if s['kind'] == 'cradle']
            beds = {s['halt']: s for s in m['sites'] if s['kind'] == 'typebed'}
            out.append(f"### {m['name']}: Cradles and type beds\n")
            out.append('One Cradle beside every halt; the bed number is lane S\'s (`systems/cradles.md` section 9).\n')
            out.append('| Bed | Halt | Cradle\'s cell | Cells from the halt | Type bed at this halt |')
            out.append('| --- | --- | --- | --- | --- |')
            for site in sorted(cradles, key=lambda s: s['bed']):
                halt = min(halts, key=lambda h: dist(site['cell'], h['cell']))
                bed = beds.get(halt['id'])
                bed_text = f"{bed['name']} at ({bed['cell'][0]:g}, {bed['cell'][1]:g})" if bed else ''
                out.append(f"| {site['bed']} | {halt['name']} | ({site['cell'][0]:g}, {site['cell'][1]:g}) | "
                           f"{dist(site['cell'], halt['cell']):.1f} | {bed_text} |")
            out.append('')
        others = [s for s in m['sites'] if s['kind'] in ('beacon', 'canister')]
        if others or m.get('arrivals'):
            out.append(f"### {m['name']}: beacons, arrival points and death points\n")
            out.append('| What | Cell | Position (x, y, height) | Faces | Note |')
            out.append('| --- | --- | --- | --- | --- |')
            for row in m.get('arrivals', []):
                pos = ', '.join(num(v) for v in row['position'])
                out.append(f"| {row['name']} | ({row['cell'][0]:g}, {row['cell'][1]:g}) | {pos} | {row['facing']} | "
                           f"{row['note']} |")
            for site in others:
                out.append(f"| {site['name']} | ({site['cell'][0]:g}, {site['cell'][1]:g}) | | | a thing to click |")
            out.append('')
        pools = [w for w in m.get('water', []) if w.get('radius')]
        if pools:
            out.append(f"### {m['name']}: pools with a radius (for lane C's leashes)\n")
            out.append('| Pool | Middle | Radius | Note |')
            out.append('| --- | --- | --- | --- |')
            for pool in pools:
                at = pool.get('at')
                if at and isinstance(at[0], list):
                    at_text = '; '.join(f"({a[0]:g}, {a[1]:g})" for a in at)
                elif at:
                    at_text = f"({at[0]:g}, {at[1]:g})"
                else:
                    at_text = 'one per paddy step'
                out.append(f"| {pool['name']} | {at_text} | {num(pool['radius'])} | {pool.get('note', '')} |")
            out.append('')
        veg = m.get('vegetation')
        if veg and veg.get('trees'):
            out.append(f"### {m['name']}: trees and hedges\n")
            out.append('| Where | Kind | Count | Model | Note |')
            out.append('| --- | --- | --- | --- | --- |')
            total = 0
            for row in veg['trees']:
                total += row['count']
                out.append(f"| {row['where']} | {row['kind']} | {row['count']} | {row['model']} | {row.get('note', '')} |")
            out.append(f"| **Total** | | **{total}** | | budget {data['budget']['trees_per_map']} |")
            out.append('')
    return '\n'.join(out)


# ---------------------------------------------------------------------------------------------------------------
# Environment
STATE_WORDS = {'exists': 'exists', 'lua': 'map Lua', 'prop': 'prop (lane C row)', 'studio': 'Studio work',
               'engine': 'engine work', 'lane-c': 'lane C', 'lane-s': 'lane S'}


def state_text(state):
    text = state
    for key, word in sorted(STATE_WORDS.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(key, word)
    return text


def environment_docs(data):
    out = ['## Rules for every factor\n']
    for key, text in data['rules'].items():
        out.append(f"- **{key.replace('_', ' ').capitalize()}.** {text}")
    out.append('')
    for group, title, with_rule in (('hazards', 'Hazards', True), ('wells', 'Taps, basins and windfall', True),
                                    ('interactables', 'Other things to click, break and shoot down', False)):
        rows = data[group]
        out.append(f"## {title}\n")
        total = sum(row['count'] for row in rows)
        out.append(f"{len(rows)} kinds, {total} placed.\n")
        head = '| What | Where | Count | What it does | How it is built | State |'
        out.append(head + (' Derived from |' if with_rule else ''))
        out.append('| --- | --- | --- | --- | --- | --- |' + (' --- |' if with_rule else ''))
        for row in rows:
            line = (f"| {row['name']} | {row['where']} | {row['count']} | {row['does']} | {row['built']} | "
                    f"{state_text(row['state'])} |")
            if with_rule:
                line += f" {row['rule']} |"
            out.append(line)
        out.append('')
    out.append('## Things that look like hazards and are not\n')
    out.append('| What | Where | What it does |')
    out.append('| --- | --- | --- |')
    for row in data['harmless']:
        out.append(f"| {row['name']} | {row['where']} | {row['does']} |")
    out.append('')
    out.append('## The numbers side by side\n')
    out.append('| Hazard | Damage a hit | Warning | Area | Kind |')
    out.append('| --- | --- | --- | --- | --- |')
    for row in data['hazards']:
        n = row.get('numbers') or {}
        dmg = n.get('damage', n.get('damage_per_s', n.get('drum_damage_per_s')))
        if dmg is None:
            continue
        dmg_text = f"{dmg[0]} to {dmg[1]}" if isinstance(dmg, list) else str(dmg)
        if 'damage_per_s' in n or 'drum_damage_per_s' in n:
            dmg_text += ' a second'
        if 'tick_s' in n:
            dmg_text += f" every {n['tick_s']} s"
        warn = f"{n['warning_s']} s" if 'warning_s' in n else 'the hazard is in plain view'
        area = f"radius {n['radius']}" if 'radius' in n else 'the place itself'
        out.append(f"| {row['name']} | {dmg_text} | {warn} | {area} | {n.get('kind', '')} |")
    out.append('')
    return '\n'.join(out)


# ---------------------------------------------------------------------------------------------------------------
# Breakables, water and ambush spaces (revision 2)
def room_numbers(value):
    if isinstance(value, int):
        return [value]
    return [int(part) for part in str(value).split(',')]


def vault_box(host, entry):
    """The box of a vault or cell row outside its host room's wall, with a 128 gap."""
    x0, y0, x1, y1 = host['rect']
    along, deep = entry['size']
    count = entry.get('count', 1)
    along = along * count + 128 * (count - 1)
    off, gap = entry['offset'], 128
    side = entry['side']
    if side == 'N':
        return [x0 + off, y1 + gap, x0 + off + along, y1 + gap + deep]
    if side == 'S':
        return [x0 + off, y0 - gap - deep, x0 + off + along, y0 - gap]
    if side == 'E':
        return [x1 + gap, y0 + off, x1 + gap + deep, y0 + off + along]
    return [x0 - gap - deep, y0 + off, x0 - gap, y0 + off + along]


TAGS = ('wall', 'pane', 'slab', 'stake', 'hedge', 'tied', 'hung')


def check_tag(key, what, item, built_allowed):
    """Ruling K-25: everything that breaks has hit points and a fault tag; K-15: how it is built."""
    errors = []
    if item.get('hp', 0) <= 0:
        errors.append(f"{key}: '{what}' has no hit points: nothing breaks by script alone")
    if item.get('tag') not in TAGS:
        errors.append(f"{key}: '{what}' carries no fault tag (K-25)")
    if item.get('built') not in built_allowed:
        errors.append(f"{key}: '{what}' is built as {item.get('built')}, expected one of {built_allowed}")
    return errors


def check_breakables(data, dungeons, outdoor):
    errors = []
    sizes = data['rules']['sizes']
    by_id = {d['id']: d for d in dungeons['dungeons']}
    for key, block in data['maps'].items():
        if key in by_id:
            dungeon = by_id[key]
            rooms = {r['n']: r for r in dungeon['rooms']}
            first = dungeon['rooms'][0]['n']
            boxes = []
            for item in block['breakables']:
                for n in room_numbers(item['room']):
                    if n not in rooms:
                        errors.append(f"{key}: breakable '{item['what']}' names room {n}")
            if not block['breakables']:
                errors.append(f'{key}: nothing the party can break')
            for item in block['breakables']:
                errors += check_tag(key, item['what'], item, ('indoor',))
            if not block['ambushes']:
                errors.append(f'{key}: no ambush')
            for amb in block['ambushes']:
                where = f"{key} {amb['id']}"
                host = rooms.get(amb['room'])
                if host is None:
                    errors.append(f"{where}: room {amb['room']} does not exist")
                    continue
                if amb['room'] == first and not amb.get('secret'):
                    errors.append(f'{where}: an ambush in the first room of the map')
                kind = amb['kind']
                if kind in ('drop', 'dome') or (kind == 'hatch' and 'plates' in amb) or (kind == 'burst' and amb.get('side')):
                    if amb.get('hp', 0) <= 0 or amb.get('tag') not in TAGS:
                        errors.append(f'{where}: it breaks, so it needs hit points and a fault tag (K-25)')
                if kind == 'drop' and not amb.get('last_resort'):
                    errors.append(f'{where}: a drop needs its last resort (K-19)')
                if kind == 'drop':
                    if amb['slab'][0] < sizes['slab']['min'][0] or amb['slab'][1] < sizes['slab']['min'][1]:
                        errors.append(f"{where}: slab {amb['slab']} under {sizes['slab']['min']}")
                    if amb['recess'] < sizes['recess']['min']:
                        errors.append(f"{where}: recess {amb['recess']} too low")
                    if amb['slabs'] * amb['slab'][0] * amb['slab'][1] > 0.4 * floor_area(host):
                        errors.append(f'{where}: slabs cover more than two fifths of the room')
                elif kind == 'hatch':
                    if min(amb['plate']) < sizes['plate']['min'][0]:
                        errors.append(f"{where}: plate {amb['plate']} too small")
                elif kind in ('burst', 'cells') and not amb.get('inside'):
                    rule = sizes['vault'] if kind == 'burst' else sizes['cell']
                    if amb['size'][0] < rule['min'][0] or amb['size'][1] < rule['min'][1] \
                            or amb['height'] < rule['height']:
                        errors.append(f"{where}: {amb['size']} x {amb['height']} under {rule}")
                    if amb['opening'][0] < sizes['breach']['min'][0] or amb['opening'][1] < sizes['breach']['min'][1]:
                        errors.append(f"{where}: opening {amb['opening']} under {sizes['breach']['min']}")
                    box = {'rect': vault_box(host, amb), 'z': amb.get('z', host['z']), 'h': amb['height'],
                           'name': amb['id'], 'kind': 'vault', 'n': amb['id'], 'level': host.get('level'),
                           'label': 'abcdefgh'[len(boxes)]}
                    amb['_box'] = box
                    if any(abs(v) > 32767 for v in box['rect']):
                        errors.append(f'{where}: outside the BLV range')
                    for other in list(rooms.values()) + boxes:
                        if other is host:
                            continue
                        g, _ = gap(box, other)
                        if g < 0 and z_overlap(box, other) > 0:
                            errors.append(f"{where}: its box {box['rect']} overlaps {other['name']}")
                    boxes.append(box)
            VAULTS[key] = boxes
            for pool in block['water']:
                if pool['room'] not in rooms:
                    errors.append(f"{key}: water in room {pool['room']}")
        elif outdoor and key in outdoor['maps']:
            m = outdoor['maps'][key]
            lo, hi = outdoor['format']['wall_line']
            quiet = [s for s in m['sites'] if s['kind'] in ('halt', 'cradle', 'typebed', 'beacon', 'gate')]
            for item in block['breakables']:
                x, y = item['at']
                if not (lo <= x <= hi and lo <= y <= hi):
                    errors.append(f"{key}: breakable '{item['what']}' at {item['at']} is outside the walls")
                errors += check_tag(key, item['what'], item, ('structure', 'row'))
            if not block['ambushes']:
                errors.append(f'{key}: no ambush')
            for amb in block['ambushes']:
                nearest = min(quiet, key=lambda s: dist(s['cell'], amb['at']))
                d = dist(nearest['cell'], amb['at'])
                if d < 6:
                    errors.append(f"{key} {amb['id']}: {d:.1f} cells from {nearest['name']}")
            if block['water']:
                errors.append(f'{key}: an outdoor map cannot hold water to dive in')
        else:
            errors.append(f'breakables.yml: unknown map {key}')
    for dungeon in dungeons['dungeons']:
        if dungeon['id'] not in data['maps']:
            errors.append(f"breakables.yml: {dungeon['id']} is missing")
    return errors


def tell_text(data, value):
    return data['rules']['tells'].get(value, value)


def breakables_docs(data, dungeons, outdoor):
    built_words = {'indoor': 'a Studio destructible', 'structure': 'an outdoor destructible (W-9, before slice 2)',
                   'row': 'a monster row of lane C\'s that stays a row'}
    tag_words = {'wall': 'on the panel, 160 up', 'pane': 'on the glass, 160 up', 'slab': 'hanging under the slab',
                 'stake': 'on a stake at its corner', 'hedge': 'on a stake before it', 'tied': 'tied to it',
                 'hung': 'hanging under it'}
    names = {d['id']: f"{d['id']} {d['name']}" for d in dungeons['dungeons']}
    names.update({k: m['name'] for k, m in (outdoor or {'maps': {}})['maps'].items()})
    rooms_of = {d['id']: {r['n']: r['name'] for r in d['rooms']} for d in dungeons['dungeons']}
    out = ['## Totals\n']
    out.append('Every breakable placed carries the fault tag. Slabs, plates and vault walls of the ambushes are counted '
               'under "Ambush spaces", not under "Breakables placed", and are tagged too.\n')
    out.append('| Map | Kinds of breakable | Breakables placed | Of them monster rows that stay rows | Ambush spaces | Pools to swim or dive |')
    out.append('| --- | --- | --- | --- | --- | --- |')
    grand = [0, 0, 0, 0]
    for key, block in data['maps'].items():
        placed = sum(i['count'] for i in block['breakables'])
        open_ = sum(i['count'] for i in block['breakables'] if i['built'] == 'row')
        amb = sum(1 for a in block['ambushes'] if not a.get('secret'))
        grand = [grand[0] + placed, grand[1] + open_, grand[2] + amb, grand[3] + len(block['water'])]
        out.append(f"| {names[key]} | {len(block['breakables'])} | {placed} | {open_} | {amb} | {len(block['water'])} |")
    out.append(f"| **All** | | **{grand[0]}** | **{grand[1]}** | **{grand[2]}** | **{grand[3]}** |")
    out.append('')
    out.append('## Map by map\n')
    kind_words = {'drop': 'ceiling drop', 'burst': 'wall burst', 'cells': 'cells', 'hatch': 'floor hatch',
                  'thaw': 'thaw', 'flood': 'rising water', 'reveal': 'reveal', 'dome': 'ice dome'}
    for key, block in data['maps'].items():
        indoor = key in rooms_of
        out.append(f"### {names[key]}\n")
        out.append('| Breaks | Where | Count | Hit points | Fault tag | What breaking it does | Built as |')
        out.append('| --- | --- | --- | --- | --- | --- | --- |')
        for item in block['breakables']:
            if indoor:
                where = ', '.join(rooms_of[key][n] for n in room_numbers(item['room']))
            else:
                where = f"{item['where']}, round ({item['at'][0]}, {item['at'][1]})"
            out.append(f"| {item['what']} | {where} | {item['count']} | {num(item['hp'])} | {tag_words[item['tag']]} | "
                       f"{item['does']} | {built_words[item['built']]} |")
        out.append('')
        out.append('| Ambush | Kind | Where | The space | Trigger | Tell | It holds | The way back |')
        out.append('| --- | --- | --- | --- | --- | --- | --- | --- |')
        for amb in block['ambushes']:
            kind = kind_words[amb['kind']] + (' (a secret, no ambush planned)' if amb.get('secret') else '')
            if indoor:
                where = rooms_of[key][amb['room']]
                if amb.get('space'):
                    space = amb['space']
                elif amb['kind'] == 'drop':
                    space = (f"{amb['slabs']} slabs {num(amb['slab'][0])} x {num(amb['slab'][1])} in the ceiling, each "
                             f"under a recess {num(amb['recess'])} high, tagged, {amb['hp']} hit points. Last resort: "
                             f"{amb['last_resort']}")
                elif amb['kind'] == 'hatch':
                    space = (f"{amb['plates']} plates {num(amb['plate'][0])} x {num(amb['plate'][1])} over pits "
                             f"{num(amb['pit'])} deep, tagged, {amb['hp']} hit points")
                elif amb.get('_box'):
                    box = amb['_box']
                    count = amb.get('count', 1)
                    what = 'vault' if amb['kind'] == 'burst' else ('cell' if count == 1 else f'{count} cells, each')
                    space = (f"{what} {num(amb['size'][0])} x {num(amb['size'][1])}, {num(amb['height'])} high, outside "
                             f"the {dict(N='north', S='south', E='east', W='west')[amb['side']]} wall (box "
                             f"{box['rect'][0]}, {box['rect'][1]} to {box['rect'][2]}, {box['rect'][3]}; plan letter "
                             f"{box['label']}); opening {amb['opening'][0]} x {amb['opening'][1]}"
                             + (f", tagged, {amb['hp']} hit points" if amb.get('hp') else ', opened by the event only, no tag'))
                elif amb.get('inside'):
                    space = (f"{amb['count']} stalls {num(amb['size'][0])} x {num(amb['size'][1])} inside the room, gates "
                             f"{amb['opening'][0]} x {amb['opening'][1]}, tagged, {amb['hp']} hit points")
                elif amb['kind'] == 'flood':
                    space = f"the room itself: water rises {amb['rise']} in {amb['seconds']} s"
                elif amb['kind'] == 'thaw':
                    space = f"{amb['count']} tubes or canisters"
                else:
                    space = 'the room itself'
            else:
                where = f"{amb['where']}, ({amb['at'][0]}, {amb['at'][1]})"
                space = amb['space']
            out.append(f"| {amb['id']} | {kind} | {where} | {space} | {amb['trigger']} | {tell_text(data, amb['tell'])} | "
                       f"{amb['holds']} | {amb['back']} |")
        out.append('')
        if block['water']:
            out.append('| Water | Room | Across | Depth | The way out | What is down there |')
            out.append('| --- | --- | --- | --- | --- | --- |')
            for pool in block['water']:
                out.append(f"| {pool['name']} | {rooms_of[key][pool['room']]} | {num(pool['across'])} | "
                           f"{num(pool['depth'])} | {pool['out']} | {pool['down_there']} |")
            out.append('')
    return '\n'.join(out)


def main():
    check_only = '--check' in sys.argv
    dungeons = yaml.safe_load((LANE / 'dungeons.yml').read_text())
    errors = check_dungeons(dungeons)
    outdoor_path = LANE / 'outdoor.yml'
    outdoor = yaml.safe_load(outdoor_path.read_text()) if outdoor_path.exists() else None
    if outdoor:
        errors += check_outdoor(outdoor)
    breakables = yaml.safe_load((LANE / 'breakables.yml').read_text())
    errors += check_breakables(breakables, dungeons, outdoor)
    for error in errors:
        print('ERROR', error)
    if errors:
        return 1
    print('checks pass')
    if check_only:
        return 0
    head = HERE / 'heads' / 'dungeons_head.md'
    if head.exists():
        (LANE / 'dungeons.md').write_text(head.read_text().rstrip() + '\n\n' + dungeon_docs(dungeons) + '\n')
        print('wrote dungeons.md')
    head = HERE / 'heads' / 'outdoor_head.md'
    if outdoor and head.exists():
        (LANE / 'outdoor.md').write_text(head.read_text().rstrip() + '\n\n' + outdoor_docs(outdoor) + '\n')
        print('wrote outdoor.md')
    head = HERE / 'heads' / 'breakables_head.md'
    if head.exists():
        (LANE / 'breakables.md').write_text(head.read_text().rstrip() + '\n\n'
                                             + breakables_docs(breakables, dungeons, outdoor) + '\n')
        print('wrote breakables.md')
    head = HERE / 'heads' / 'environment_head.md'
    env_path = LANE / 'environment.yml'
    if env_path.exists() and head.exists():
        env = yaml.safe_load(env_path.read_text())
        (LANE / 'environment.md').write_text(head.read_text().rstrip() + '\n\n' + environment_docs(env) + '\n')
        print('wrote environment.md')
    return 0


if __name__ == '__main__':
    sys.exit(main())
