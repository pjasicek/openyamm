#!/usr/bin/env python3
"""Searchable junk heaps (D-206; F84 of devdocs/xeen/reviews/PLAYER_FEEDBACK_20261127.md, DD-01 p1/p2 "no loot"): a
junk heap the game names on a click (MM7's trash heaps: barrels, crates, bones, a jug) holds one random item, once, as
MM8 Global 281-283 and MM7 396-398's "Trash Heap" (one item of armour, weapon or misc, then "Nothing Here"), without
their disease roll. The level is the map's `treasure` in source/maps.yml. Untitled heaps (straw, middens, meat and
bones) stay dressing: the engine shows their decoration_data hint on hover.

    python3 level_generation/projects/xeen/common/heaps.py apply <key>    add the missing heap events to <key>'s L4
    python3 level_generation/projects/xeen/common/heaps.py --check        every map: exit 1 on an error

`apply` adds one `preset: script` event per listed heap at the end of L4/wiring.yml's events (source the decoration,
its title, once by a map variable `heap_<name>`, HEAP_LUA at the map's treasure level, then "Nothing here." on the status line) when the heap
has no event yet; regen.py runs it after each listed map's generator (as common/campfires.py). `--check`:
- `heap.empty` (error): a junk-heap decoration (HEAP_NAMES) with a title or a click whose event never gives an item
  or gold (no GiveItem, gold, give_item or quest hook) and that is not in HEAPS;
- `heap.no_event` (error): a listed heap whose L4 has no heap event;
- `heap.not_installed` (error): the installed map Lua carries fewer heap finds than the L4 lists (rebuild and
  install the map).
"""
import json
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.realpath(os.path.join(HERE, '..', '..', '..', '..'))

HEAP_NAMES = {'trasheap', '7dec01', '7dec10', 'dec23'}
# The titled heaps a party searches: map key -> {decoration id: title}.
HEAPS = {
    'dd01': {'deco:rubble_1': 'Rubble', 'deco:rubble_2': 'Rubble'},
}
MARK = 'something the rats missed'   # a phrase of HEAP_LUA, counted in the installed Lua
GIVES = re.compile(r'GiveItem|XeenQuests\.hook|\bGold\b|give_item|\bgold\b')


def heap_lua(level):
    """One random armour, weapon or misc item of `level` and its line (D-206)."""
    return ("local kinds = {ItemType.Armor_, ItemType.Weapon_, ItemType.Misc}\n"
            "evt.GiveItem(%d, kinds[math.random(1, 3)])\n"
            "evt.StatusText(\"You dig through the rubble and find %s.\")" % (level, MARK))


def l4(key):
    return os.path.join(REPO, 'devdocs', 'xeen', 'briefs', key, 'L4')


def treasure_level(key):
    maps = yaml.safe_load(open(os.path.join(REPO, 'assets_dev', 'worlds', 'xeen', 'source', 'maps.yml')))
    rows = maps.get('maps', maps) if isinstance(maps, dict) else maps
    want = key.upper().replace('DD', 'DD-').replace('XD', 'XD-').replace('FD', 'FD-')
    for row in rows:
        if isinstance(row, dict) and row.get('key') == want:
            return int(str(row['treasure']).split('-')[0])
    sys.exit('%s: no treasure level in source/maps.yml (key %s)' % (key, want))


def events_by_source(key):
    wiring = yaml.safe_load(open(os.path.join(l4(key), 'wiring.yml'))) or {}
    out = {}
    for e in wiring.get('events') or []:
        if e.get('source'):
            out.setdefault(e['source'], []).append(e)
    return out


def is_heap_event(e):
    return e.get('preset') == 'script' and MARK in (e.get('lua') or '')


def gives(e):
    return bool(GIVES.search(json.dumps({k: e.get(k) for k in ('lua', 'effects', 'else_effects')})))


def declare(lines, names):
    """Add map variables to wiring.yml's `variables` (a flow list, a block list, or none yet), as text."""
    have = yaml.safe_load('\n'.join(lines)).get('variables') or []
    names = [n for n in names if n not in have]
    if not names:
        return
    i = next((k for k, ln in enumerate(lines) if ln.startswith('variables:')), None)
    if i is None:
        lines.insert(lines.index('events:'), 'variables: [%s]' % ', '.join(names))
    elif lines[i].rstrip().endswith(']'):
        body = lines[i][len('variables:'):].strip()[1:-1].strip()
        lines[i] = 'variables: [%s]' % ', '.join(([body] if body else []) + names)
    else:
        j = i + 1
        while j < len(lines) and lines[j].lstrip().startswith('- ') and lines[j][:1] == ' ' or (
                j < len(lines) and lines[j].startswith('- ')):
            j += 1
        item = lines[i + 1] if i + 1 < len(lines) else '  - x'
        pad = item[:len(item) - len(item.lstrip())]
        lines[j:j] = [pad + '- ' + n for n in names]


def apply(key):
    """Add the missing heap events at the end of the L4's wiring.yml `events` list (as text: the rest of the file
    stays as it is)."""
    path = os.path.join(l4(key), 'wiring.yml')
    lines = open(path).read().rstrip('\n').split('\n')
    start = lines.index('events:')
    end = next((i for i in range(start + 1, len(lines)) if lines[i][:1] not in ('', ' ', '-')), len(lines))
    item = next((ln for ln in lines[start + 1:end] if ln.lstrip().startswith('- ')), '  - ')
    pad = ' ' * (len(item) - len(item.lstrip()))
    have = events_by_source(key)
    objects = yaml.safe_load(open(os.path.join(l4(key), 'objects.yml')))
    decos = {d['id'] for d in objects.get('decorations') or []}
    level = treasure_level(key)
    added = []
    for deco, title in sorted(HEAPS.get(key, {}).items()):
        if deco not in decos:
            sys.exit('%s: %s is not a decoration of the L4' % (key, deco))
        if have.get(deco):
            if not any(is_heap_event(e) for e in have[deco]):
                sys.exit('%s: %s has an event of its own; drop it from the generator or merge by hand' % (key, deco))
            continue
        var = 'heap_%s' % deco.split(':', 1)[1]   # once: a map variable (the studio's `once` skips else_effects)
        added.append('\n'.join(pad + ln for ln in [
            '- id: evt:heap_%s' % deco.split(':', 1)[1],
            '  preset: script',
            '  source: %s' % deco,
            '  title: %s' % title,
            '  condition: {not: {map_var: %s}}' % var,
            '  effects:',
            '    - set: {var: {map_var: %s}, value: 1}' % var,
            '  lua: %s' % json.dumps(heap_lua(level)),
            '  else_effects:',
            '    - text: Nothing here.',
            '  notes: "D-206: a junk heap holds one random armour, weapon or misc item at the map\'s treasure level, '
            'once, then the source\'s line (level_generation/projects/xeen/common/heaps.py)."']))
    if added:
        lines[end:end] = added
        declare(lines, ['heap_%s' % d.split(':', 1)[1] for d in sorted(HEAPS.get(key, {}))
                        if not any(is_heap_event(e) for e in have.get(d, []))])
        with open(path, 'w') as f:
            f.write('\n'.join(lines) + '\n')
    print('%s: %d heap events added' % (key, len(added)))


def check():
    errors = []
    listed = 0
    for key in sorted(os.listdir(os.path.join(REPO, 'devdocs', 'xeen', 'briefs'))):
        objects_path = os.path.join(l4(key), 'objects.yml')
        if not os.path.exists(objects_path) or not os.path.exists(os.path.join(l4(key), 'wiring.yml')):
            continue
        objects = yaml.safe_load(open(objects_path)) or {}
        have = events_by_source(key)
        heaps = HEAPS.get(key, {})
        for d in objects.get('decorations') or []:
            if d.get('decoration') not in HEAP_NAMES or d['id'] in heaps:
                continue
            events = have.get(d['id'], [])
            if (d.get('title') or events) and not any(gives(e) for e in events):
                errors.append('%s heap.empty: %s (%s) is titled or clicked and gives nothing (list it in HEAPS)'
                              % (key, d['id'], d['decoration']))
        if not heaps:
            continue
        for deco in sorted(heaps):
            listed += 1
            if not any(is_heap_event(e) for e in have.get(deco, [])):
                errors.append('%s heap.no_event: %s has no heap event (run heaps.py apply %s)' % (key, deco, key))
        lua = os.path.join(REPO, 'assets_dev', 'worlds', 'xeen', 'events', 'maps', 'xeen_%s.lua' % key)
        n = open(lua).read().count(MARK) if os.path.exists(lua) else 0
        if n < len(heaps):
            errors.append('%s heap.not_installed: the installed Lua has %d heap finds, the L4 lists %d'
                          % (key, n, len(heaps)))
    for e in errors:
        print(e)
    print('%d heaps listed on %d maps; %d errors' % (listed, len(HEAPS), len(errors)))
    return 1 if errors else 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        sys.exit(check())
    if len(sys.argv) == 3 and sys.argv[1] == 'apply':
        apply(sys.argv[2])
        sys.exit(0)
    sys.exit(__doc__)
