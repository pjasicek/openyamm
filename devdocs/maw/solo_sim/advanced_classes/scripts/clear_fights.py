"""Headless clear-time fights under Standard (CLASSES.md "How to measure", item 3; RESULTS.md "Standard: clear time"):
one character of each build at levels 10, 30 and 60 (std_table.py's builds, masteries cut to the class's caps, and a
Fire Sorcerer) against three monsters of about its level on New Sorpigal's map. Writes one scenario per build, level
and round into <out dir> and prints their paths; each logs a `CLEAR <build> <level> round=<n> seconds=...` line, which
clear_summary.py reads.

    [IMMORTAL=1] [IMMOBILE=1] [ROUNDS=n] python3 -I clear_fights.py <out dir>

IMMORTAL=1 and IMMOBILE=1 give the clear time (the Immortal cheat; the monsters held within reach); without them the
monsters walk in and the character can die (the survival view).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import std_table as st  # noqa: E402

OUT = sys.argv[1]
# IMMORTAL=1: the Immortal cheat, so the time is the damage measure alone (the mortal run tells who survives).
IMMORTAL = os.environ.get('IMMORTAL') == '1'
IMMOBILE = os.environ.get('IMMOBILE') == '1'
# Three monsters of about the character's level: Goblin Lords (L10, 40 HP), Elven Lancers (L30, 180; the Ogre Warleader
# breaks weapons),
# Minotaur Warriors (L59, 525).
MONSTER = {10: 273, 30: 252, 60: 65}
ROUNDS = int(os.environ.get('ROUNDS', '3'))
SLOT = {'main_hand': 'main_hand', 'off_hand': 'off_hand', 'armor': 'armor', 'bow': 'bow'}
# The Sorcerer line's class, its spell (id, name) and its Fire mastery by level.
SORCERER = {10: ('Sorcerer', 2, 'Fire Bolt', 2), 30: ('Wizard', 6, 'Fireball', 3),
            60: ('ArchMage', 11, 'Incinerate', 4)}


def read_caps():
    """Skill -> class -> highest mastery (1-4) under Standard: the engine table, the advanced classes' columns and the
    layer's Standard-only patch (rulesets/mmerge/class_skills.txt: key, column, value rows)."""
    letters = {'B': 1, 'E': 2, 'M': 3, 'G': 4}
    caps = {}
    root = '/home/pjasicek/github/OpenYAMM/assets_dev/engine/'
    layer = root + 'layers/advanced_classes/'
    for path in (root + 'data_tables/class_skills.txt', layer + 'class_skills.columns.txt'):
        rows = [line.rstrip('\n').split('\t') for line in open(path)]
        head = rows[0]
        for row in rows[1:]:
            for name, value in zip(head[1:], row[1:]):
                caps.setdefault(row[0], {})[name] = letters.get(value.strip(), 0)
    for line in list(open(layer + 'rulesets/mmerge/class_skills.txt'))[1:]:
        skill, name, value = line.rstrip('\n').split('\t')
        caps.setdefault(skill, {})[name] = letters.get(value.strip(), 0)
    return caps


CAPS = read_caps()
SKILL_ROW = {'PlateArmor': 'Plate', 'ChainArmor': 'Chain', 'LeatherArmor': 'Leather'}


def member(kind, level):
    if kind == 'sorcerer':
        p = st.LEVELS[level]
        cls, spell, name, mastery = SORCERER[level]
        lines = [f'          - name: Test', f'            class: {cls}', f'            level: {level}',
                 f'            intellect: {p["stat"]}', f'            endurance: {p["end"]}', '            skills:',
                 f'              - {{name: Fire, level: {p["weapon"]}, mastery: {mastery}}}',
                 f'            spells: [{spell}]', '            equipment: {}',
                 f'            battle_orders: {{fallback: weapon, orders: [{{spell: {name}}}]}}']
        return lines
    c = st.case(kind, level)
    s = c['stats']
    lines = ['          - name: Test', f'            class: {c["cls"]}', f'            level: {level}']
    for key in ('might', 'intellect', 'personality', 'endurance', 'accuracy', 'speed', 'luck'):
        lines.append(f'            {key}: {s[key]}')
    lines.append('            skills:')
    for name, (value, mastery) in c['skills'].items():
        mastery = min(mastery, CAPS[SKILL_ROW.get(name, name)][c['cls']])
        lines.append(f'              - {{name: {name}, level: {value}, mastery: {mastery}}}')
    items = ', '.join(f'{SLOT[k]}: {v}' for k, v in c['items'].items())
    lines.append(f'            equipment: {{{items}}}')
    return lines


def scenario(kind, level, r):
    monster = MONSTER[level]
    # IMMOBILE=1: the monsters held in place (`actor immobile`) within the party's reach, about 330 ahead: nobody flees
    # or wanders off, so the time is the damage measure alone. Otherwise they walk in from 300-400 ahead (by round).
    x = -4128 + (280 + 10*r if IMMOBILE else 300 + 50*r)
    spread = 120 if IMMOBILE else 200
    hold = '  - console: {line: "actor immobile last on"}' + chr(10) if IMMOBILE else ''
    immortal = '  - setup_shortcut: {kind: immortal, value: true}' + chr(10) if IMMORTAL else ''
    lua = f"""
        local t = 0
        while hostiles(2500) > 0 and t < 240 do
          if tonumber(string.match(party(), 'hp (%-?%d+)/')) <= 0 then
            break
          end
          action('attack', 0.25)
          t = t + 0.25
        end
        log(string.format('CLEAR {kind} {level} round={r + 1} seconds=%.2f left=%d %s', t, hostiles(2500), party()))
"""
    return f"""id: clear.{kind}_{level}_{r + 1}
title: "Clear time: {kind} at level {level}, round {r + 1}"
world: mm6
mode: faithful
tags: [measure]
steps:
  - new_game_flow:
      start_map: oute3.odm
      ruleset: {{id: standard}}
      party:
        gold: 0
        food: 10
        members:
""" + '\n'.join(member(kind, level)) + f"""
{immortal}  - set_pose: {{map: oute3.odm, x: -4128, y: -9919, z: 1500, yaw_degrees: 0, pitch: 0}}
  - advance_runtime: {{seconds: 3}}
  - clear_hostiles: {{radius: 9000}}
  - spawn_actor: {{monster_id: {monster}, x: {x}, y: -9919, z: 300}}
{hold}  - spawn_actor: {{monster_id: {monster}, x: {x - 50}, y: {-9919 - spread}, z: 300}}
{hold}  - spawn_actor: {{monster_id: {monster}, x: {x - 50}, y: {-9919 + spread}, z: 300}}
{hold}  - play_lua:
      max_seconds: 300
      source: |{lua}"""


KINDS = ['knight_sns', 'knight_spear', 'knight_mace', 'knight_dualsw', 'knight_2h', 'archer', 'sorcerer', 'barbarian',
         'barbarian_axe', 'jarl', 'marksman']
names = []
for level in (10, 30, 60):
    for kind in KINDS:
        if kind in st.GEAR and st.GEAR[kind][st.TIER[level]] is None:
            continue
        for r in range(ROUNDS):
            suffix = ('_immortal' if IMMORTAL else '') + ('_held' if IMMOBILE else '')
            path = os.path.join(OUT, f'{kind}_{level}_{r + 1}{suffix}.yml')
            with open(path, 'w') as f:
                f.write(scenario(kind, level, r))
            names.append(path)
print('\n'.join(names))
