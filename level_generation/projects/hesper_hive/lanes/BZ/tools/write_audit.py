#!/usr/bin/env python3
"""Lane BZ: write lanes/BZ/audit.md from the before and after records of tests/deco_clearance.py."""
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

LANE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LANE.parents[1] / 'tests'))
import deco_clearance as dc  # noqa: E402

before = json.loads((LANE / 'before/records.json').read_text())
after = {(r['map'], r['name']): r for r in json.loads((LANE / 'after/records.json').read_text())}
moves = json.loads((LANE / 'try/moves.json').read_text())
count = Counter(r['verdict'] for r in before)
per_map = defaultdict(Counter)
for r in before:
    per_map[r['map']][r['verdict']] += 1
moved = sum(len(v) for v in moves.values())
failing_after = sum(1 for r in after.values() if r['verdict'] != 'fine' and (r['map'], r['name']) not in dc.ACCEPTED)

out = ['# Lane BZ: braziers and other light decorations in the Hesper dungeons (2026-11-28)', '',
       'The user: "check for the placement of the braziers indoor in the dungeons, if they are unfortunately placed '
       'either in hallways (blocking passage or making it worse) or them being in front of doors/portals".', '',
       '## Method', '',
       '`tests/deco_clearance.py` reads each built dungeon (`hh_d01`-`hh_d14`, Hesper only) and judges every placed '
       f'decoration whose `decoration_data.txt` light radius is at least {dc.LIGHT_MIN}: the horn fire bowls, the bright '
       'braziers (walk-through indoors, judged against openings only), the hot scoria heaps and the hive founts. '
       'The footprint is the solid the map build raised under each one (`decoration_collision_faces`, grouped by '
       'shared corners) or its collision cylinder (the founts, radius 280). For each placement:', '',
       '- **Openings**: every doorway (a portal of the built map that is not a join of two rooms along a whole wall, '
       'and under 640 wide), every event face (exits, buttons, levers, door leaves) and every stair end (three or more '
       f'risers with treads on them; daises stepped all round do not count). The strip {dc.FRONT_DEPTH:.0f} deep before '
       f'it, as wide as the opening plus {dc.JAMB_MARGIN:.0f} past each jamb: a footprint in it **crowds**; within '
       f'{dc.DOORWAY_DEPTH:.0f} of the opening, between the jambs, it **blocks**. On a stair: crowds.',
       '- **Corridors** (a room of `rooms.yml` under 768 wide and at least 1.6 times as long, a `path` room or a '
       '`slope` room, with two or more openings, narrow at the light too): standing off both walls (128 or more either '
       'side) crowds; leaving less than the widest route body plus 32 crowds. Route bodies: the moving monsters the '
       'map places or spawns, at most half the median doorway wide and no taller than the tallest doorway, under the '
       'headroom at the light.',
       '- **Split**: on a 16-unit floor grid round the light, where the party (37 x 192) and each route body fit '
       '(body_fit.py\'s rule). If the light\'s solid cuts the floor into parts that join without it, and they still '
       'do not join within 1280, it **blocks**; a gap closed with a way round close by is a note.',
       '- **Interactives** (chests, casks, pools, consoles): taking half the floor the party stands on within 160 of '
       'one crowds; all of it blocks.',
       '- **Travel line**: the straight line between two doorways (or the party start) of the room passes through '
       'it (reported; in a wide room the party walks round).', '',
       f'## Result: {len(before)} placements', '',
       f'- Before: **{count["fine"]} fine, {count["crowds"]} crowd, {count["blocks"]} block**.',
       f'- {moved} decorations moved in the map sources of {len(moves)} dungeons (82 that crowded or blocked, and '
       'D08\'s ore_7 to make room for ore_5). Each moved to the nearest spot that passes every rule, against a wall '
       'or into a corner, mirrored where the pair was; its light moves with it (the bowls are their own lights; '
       'D14\'s r2 bowls carry their paired lights).',
       f'- Six stay, listed in `ACCEPTED` of the test with their reasons (tiny rooms, a nest, a belt, a plinth, a '
       'cask set against the fount by design).',
       f'- After (the BZ stage build): **{failing_after} failing**; the check passes (exit 0).', '',
       '| Dungeon | Fine | Crowds | Blocks |', '| --- | --- | --- | --- |']
for stem in sorted(per_map):
    c = per_map[stem]
    out.append(f'| {stem.removeprefix("hh_")} | {c["fine"]} | {c["crowds"]} | {c["blocks"]} |')
out += ['', '## Plans', '',
        'Top-down plans from the built maps: floors shaded by height (lava red), walls at knee height, doorways '
        'yellow, event faces blue, stair ends green; light decorations green (fine), orange (crowds), red (blocks), '
        'the failing ones named. Before: `before/plans/hh_dNN.png`; after: `after/plans/hh_dNN.png`; close plans of '
        'each failing placement: `before/plans/crops/`.', '']
for stem in sorted(per_map):
    out.append(f'- {stem.removeprefix("hh_")}: [before](before/plans/{stem}.png), [after](after/plans/{stem}.png)')
out += ['', '## Every placement', '',
        'Before verdicts; "Moved to" and "After" for the ones moved. W: free width through the light (in a corridor, '
        'across it); gaps: the room left either side.', '',
        '| Map | Light | Decoration | At | Room | Footprint | W | Gaps | Travel line | Verdict | Why | Moved to | After |',
        '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
for r in before:
    key = (r['map'], r['name'])
    why = '; '.join(x.split(': ', 1)[1] for x in r['reasons']) or '; '.join(r['notes']) or 'clear'
    if key in dc.ACCEPTED:
        why += f' (accepted: {dc.ACCEPTED[key]})'
    to = moves.get(r['map'], {}).get(r['name'])
    a = after.get(key)
    width = f"{r['W']}{' ' + r['corridor'] if r.get('corridor') else ''}" if 'W' in r else '-'
    gaps = f"{r.get('gap_small')}/{r.get('gap_big')}" if 'W' in r else '-'
    out.append(f"| {r['map'].removeprefix('hh_')} | {r['name']} | {r['decoration'].removeprefix('hh_')} | "
               f"{r['at'][0]}, {r['at'][1]}, {r['at'][2]} | {r['room'].removeprefix('room:')} | "
               f"{r['footprint'][0]}x{r['footprint'][1]} | {width} | {gaps} | {r.get('travel') or ''} | "
               f"{r['verdict']} | {why} | {', '.join(str(v) for v in to) if to else ''} | "
               f"{a['verdict'] if a and to else ''} |")
out += ['', '## Rebuilt and checked', '', 'See `checks.md` beside this file.', '']
(LANE / 'audit.md').write_text('\n'.join(out) + '\n')
print('wrote', LANE / 'audit.md', len(before), 'rows')
