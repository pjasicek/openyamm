#!/usr/bin/env python3
"""Bind Xeen Demon A/B to xeen_demonhead.glb (run inside output/xeen_locks/bindings.lock). Targeted edits only."""
import re, sys, yaml
ROOT = '/home/pjasicek/github/OpenYAMM'
A = f'{ROOT}/assets_dev/worlds/xeen/models/actors.yml'
M = f'{ROOT}/assets_dev/worlds/xeen/source/monsters.yml'
INT = f'{ROOT}/level_generation/creatures/xeen_demonhead_claude/integration/actors.yml'

# --- actors.yml: replace the two descriptor blocks (each runs to the next top-level "- descriptor:")
text = open(A).read()
blocks = yaml.safe_load(open(INT))['actors']
for b in blocks:
    name = b['descriptor']
    start = text.index(f'- descriptor: {name}\n')
    end = text.index('\n- descriptor: ', start + 1) + 1
    old = text[start:end]
    assert '&id' not in old, f'{name} block defines an anchor others may use'
    new = yaml.safe_dump([b], sort_keys=False, default_flow_style=False, width=120)
    text = text[:start] + new + text[end:]
note = ('# 2026-12-01 xn-demonhead (MODEL_REMAKE_PLAN N4): Demon A (Demon, X64) and Demon B (Devil, X70) on the new '
        'floating demon head xeen_demonhead.glb, skins xdh_demon / xdh_devil (no burn death: the head falls and lies).\n')
first = text.index('\n- descriptor: ')
# keep the header notes together: append the note after the last header comment line
head, rest = text[:first + 1], text[first + 1:]
lines = head.splitlines(keepends=True)
last_comment = max(i for i, l in enumerate(lines) if l.startswith('#'))
lines.insert(last_comment + 1, note)
text = ''.join(lines) + rest
open(A, 'w').write(text)

# --- monsters.yml: tiers A and B of the demons family
m = open(M).read()
oldA = "      A: {name: Demon, level: 42, skin: demon_a, spell: [Fireball, M, 8, 25]}\n"
oldB = "      B: {name: Devil, level: 50, skin: demon_c, spell: [IceBlast, M, 10, 25]}\n"
newA = ("      A: {name: Demon, level: 42, model: worlds/xeen/models/xeen_demonhead.glb, skin: xdh_demon, fly: Y,\n"
        "          spell: [Fireball, M, 8, 25]}\n")
newB = ("      B: {name: Devil, level: 50, model: worlds/xeen/models/xeen_demonhead.glb, skin: xdh_devil, fly: Y,\n"
        "          spell: [IceBlast, M, 10, 25]}\n")
assert m.count(oldA) == 1 and m.count(oldB) == 1, 'demon tier lines changed: re-read and edit by hand'
m = m.replace(oldA, newA).replace(oldB, newB)
oldc = "    model: worlds/mm6/models/mm6_demon.glb  # S session 12: Devil red demon_c, Screamer green demon_b; Lord Xeen xeen_demon\n"
newc = ("    model: worlds/mm6/models/mm6_demon.glb  # Screamer green demon_b, Barkman demon_c; Lord Xeen xeen_demon; A/B: the\n"
        "    # floating demon head (N4, xn-demonhead 2026-12-01), flying like the Guardian and the Carnage Hand\n")
if m.count(oldc) == 1:
    m = m.replace(oldc, newc)
open(M, 'w').write(m)
print('BOUND Demon A/B')
