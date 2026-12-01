#!/usr/bin/env python3
"""Bind Xeen Night Bat C to xeen_beholderbat.glb (run inside output/xeen_locks/bindings.lock via scripts/locked.sh).
Targeted edits only: the Night Bat C block of actors.yml and tier C of the night_bats family in monsters.yml."""
import yaml
ROOT = '/home/pjasicek/github/OpenYAMM'
A = f'{ROOT}/assets_dev/worlds/xeen/models/actors.yml'
M = f'{ROOT}/assets_dev/worlds/xeen/source/monsters.yml'
INT = f'{ROOT}/level_generation/creatures/xeen_beholderbat_claude/integration/actors.yml'

text = open(A).read()
for b in yaml.safe_load(open(INT))['actors']:
    name = b['descriptor']
    start = text.index(f'- descriptor: {name}\n')
    end = text.index('\n- descriptor: ', start + 1) + 1
    old = text[start:end]
    assert '&id' not in old, f'{name} block defines an anchor others may use'
    text = text[:start] + yaml.safe_dump([b], sort_keys=False, default_flow_style=False, width=120) + text[end:]
note = ('# 2026-12-01 xn-beholderbat (MODEL_REMAKE_PLAN N8, D-243): Xeen Night Bat C (Beholder Bat, Darkside 18) on '
        'the new hand-built xeen_beholderbat.glb (big eye in a red cap, red-boned black bat wings), skin xbb_a, scale '
        '100; the fire leaves Socket_Pupil; the eye is the look node.\n')
if note not in text:
    first = text.index('\n- descriptor: ')
    head, rest = text[:first + 1], text[first + 1:]
    lines = head.splitlines(keepends=True)
    last_comment = max(i for i, l in enumerate(lines) if l.startswith('#'))
    lines.insert(last_comment + 1, note)
    text = ''.join(lines) + rest
open(A, 'w').write(text)

m = open(M).read()
old = "      C: {name: Beholder Bat, level: 20, skin: xbat_f, type: Fire, missile: Fire, resist: {fire: imm},\n"
new = ("      C: {name: Beholder Bat, level: 20, model: worlds/xeen/models/xeen_beholderbat.glb, skin: xbb_a, type: Fire,\n"
       "          missile: Fire, resist: {fire: imm},\n")
assert m.count(old) == 1, 'Beholder Bat tier line changed: re-read and edit by hand'
m = m.replace(old, new)
oldc = "    model: worlds/xeen/models/xeen_bat.glb  # mm6_bat; the Beholder Bat a red tier (no eye model); the Bat Queen on xeen_hrp (R11)\n"
newc = ("    model: worlds/xeen/models/xeen_bat.glb  # mm6_bat; the Beholder Bat on its own xeen_beholderbat (N8,\n"
        "    # xn-beholderbat 2026-12-01); the Bat Queen on xeen_hrp (R11)\n")
if m.count(oldc) == 1:
    m = m.replace(oldc, newc)
open(M, 'w').write(m)
print('BOUND Night Bat C')
