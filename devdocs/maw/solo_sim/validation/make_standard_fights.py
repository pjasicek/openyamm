"""Writes the Standard headless pet fights (standard_fight_*.yml beside this file; SUMMONER_RESULTS.md, "Standard"):
a one-member Standard party (summoner layer on) of standard_table.py's Summoner build at that level calls its pets,
then a group of monsters of about the level is spawned 900 units ahead and the pets fight it (the summoner immortal:
the pets' fight is what is measured). Every second the log has the pets (PETS lines) and the group's HP (`actor
remaining`); scripts/standard_fights.py compares the pets' damage a second and the clear time with standard_table.py's
pet columns. The summoner casts nothing: a headless run has no picked target for a quick cast (no view), and
cast_spell refuses a dead target, so the hero's own spells are the harness's (spellDamagePreview), not measured here.

    python3 devdocs/maw/solo_sim/validation/make_standard_fights.py
    (cwd with a settings.ini whose [debug] unlimited_mana and immortal are false)
    openyamm --headless-run-scenario devdocs/maw/solo_sim/validation/standard_fight_<case>.yml"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import standard_table as st

SPELL_ID = {'Fire Bolt': 2, 'Fireball': 6, 'Lightning Bolt': 18}
# The group: three of a monster of about the level, 900 units ahead.
GROUPS = {10: (37, 3), 30: (59, 3)}
GROUPS[60] = (65, 3)
CASES = {
    'summoner_10_beast': ('summoner', 10, 'Fire Bolt', [144]),
    'summoner_10_fiend': ('summoner', 10, 'Fire Bolt', [147]),
    'summoner_30_beast': ('summoner', 30, 'Fire Bolt', [144]),
    'summoner_30_fiend': ('summoner', 30, 'Fire Bolt', [147]),
    'summoner_60_pair': ('summoner', 60, 'Fire Bolt', [144, 147]),
}
SECONDS = 60


def scenario(name, kind, level, spell, pets):
    c = st.case(kind, level)
    s = c['stats']
    lines = [f'# Standard fight {name} (make_standard_fights.py).', f'id: standard_fight_{name}',
             f'title: "Standard fight {name}"', 'world: mm6', 'mode: faithful', 'tags: [measurement]', 'steps:',
             '  - new_game_flow:', '      start_map: oute3.odm', '      ruleset: {id: standard}',
             '      party:', '        gold: 0', '        food: 50', '        members:', '          - name: Vela',
             f"            class: {c['cls']}", f'            level: {level}']
    for stat in ('might', 'intellect', 'personality', 'endurance', 'accuracy', 'speed', 'luck'):
        lines.append(f'            {stat}: {s[stat]}')
    lines.append(f'            quick_spell: "{spell}"')
    lines.append('            skills:')
    for skill, (lv, mastery) in c['skills'].items():
        lines.append(f'              - {{name: {skill}, level: {lv}, mastery: {min(mastery, 4)}}}')
    lines.append(f'            spells: [{SPELL_ID[spell]}]')
    lines.append('            equipment: {}')
    lines += ['  - set_pose: {map: oute3.odm, x: -9728, y: -11319, z: 200, yaw_degrees: 0, pitch: 0}',
              '  - clear_hostiles: {radius: 8000}', '  - setup_shortcut: {kind: immortal, value: true}',
              '  - setup_shortcut: {kind: set_member_points, member_index: 0, spell_points: 500}']
    for spell_id in pets:
        lines += [f'  - cast_spell: {{member_index: 0, spell_id: {spell_id}, expect: applied}}',
                  '  - advance_runtime: {seconds: 1.0}']
    lines += ['  - advance_runtime: {seconds: 2.0}',
              '  - assert:', '      summoned_pets: {report: true}']
    monster, count = GROUPS[level]
    for n in range(count):
        lines.append(f'  - spawn_actor: {{monster_id: {monster}, x: {-8828 + 60*n}, y: {-11319 + 90*(n - 1)}, z: 200}}')
    for second in range(SECONDS):
        lines += ['  - advance_runtime: {seconds: 1.0}', '  - assert:', '      summoned_pets: {report: true}',
                  '  - console: {line: "actor remaining"}']
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    for name, (kind, level, spell, pets) in CASES.items():
        open(os.path.join(HERE, f'standard_fight_{name}.yml'), 'w').write(scenario(name, kind, level, spell, pets))
    print(len(CASES), 'scenarios')
