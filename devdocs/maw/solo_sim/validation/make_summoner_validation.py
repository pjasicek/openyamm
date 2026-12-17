"""Writes the Summoner validation scenarios (validate_summoner_*.yml beside this file): a MAW Summoner with its pets
against spawned goblins, the party immortal, the pets' and the monsters' HP logged every second (PETS lines of the
`summoned_pets` report, `actor remaining`). summonerfight.py's model is checked against them by
scripts/summoner_validate.py (SUMMONER_RESULTS.md, "Validation").

    python3 devdocs/maw/solo_sim/validation/make_summoner_validation.py
    ./build/game/openyamm --headless-run-scenario devdocs/maw/solo_sim/validation/validate_summoner_beast200.yml

Each case: the class, level, Summoning, Intellect and Personality of the simulated build at that stage (Nightmare,
seed 1; stats as the sheet shows them with gear, set as base stats here), the banks that put oute3's goblins at the
stage's monster level, the pets summoned, the monsters spawned 700 units ahead."""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CASES = {
    # Level 200 Grandmaster: two Beasts (earth elementals at the pair's share) against four Goblins of level 88.
    'beast200': dict(cls='Archsummoner', level=200, skill=41, mastery=4, intellect=442, personality=517,
                     banks='30 30 30 30 0', pets=[144, 144], monsters=[550, 550, 550, 550], seconds=40),
    # The same summoner with two Fiends (Devil Captains): the monsters come for the party.
    'fiend200': dict(cls='Archsummoner', level=200, skill=41, mastery=4, intellect=447, personality=511,
                     banks='30 30 30 30 0', pets=[147, 147], monsters=[550, 550, 550, 550], seconds=40),
    # The level-200 Beasts against Goblin Kings well above the stage (level about 300): the pets take hits.
    'beast200_hard': dict(cls='Archsummoner', level=200, skill=41, mastery=4, intellect=442, personality=517,
                          banks='100 100 100 100 0', pets=[144, 144], monsters=[552, 552, 552, 552], seconds=60),
    # Level 50 Master: one Beast (a griffin) against three Goblins of the stage's level.
    'beast50': dict(cls='Conjurer', level=50, skill=14, mastery=3, intellect=85, personality=111,
                    banks='5 5 5 5 0', pets=[144], monsters=[550, 550, 550], seconds=40),
}


def scenario(name, c):
    lines = [f'# Summoner validation {name} (make_summoner_validation.py; SUMMONER_RESULTS.md "Validation").',
             f'id: validate_summoner_{name}', f'title: "Summoner validation {name}"', 'world: mm6', 'mode: faithful',
             'tags: [measurement]', 'steps:', '  - new_game_flow:', '      start_map: oute3.odm',
             '      ruleset: "maw:nightmare"', '      party:', '        gold: 0', '        food: 50',
             '        members:', '          - name: Vela', f'            class: {c["cls"]}',
             f'            level: {c["level"]}', '            might: 10', f'            intellect: {c["intellect"]}',
             f'            personality: {c["personality"]}', '            endurance: 20', '            accuracy: 15',
             '            speed: 20', '            luck: 15', '            skills:',
             f'              - {{name: Summoning, level: {c["skill"]}, mastery: {c["mastery"]}}}',
             '            equipment: {}',
             f'  - console: {{line: "ruleset banks {c["banks"]}"}}',
             f'  - console: {{line: "ruleset mapmonsters /tmp/validate_summoner_{name}.tsv"}}',
             '  - set_pose: {map: oute3.odm, x: -9728, y: -11319, z: 200, yaw_degrees: 0, pitch: 0}',
             '  - clear_hostiles: {radius: 8000}', '  - setup_shortcut: {kind: immortal, value: true}']
    for spell in c['pets']:
        lines += [f'  - cast_spell: {{member_index: 0, spell_id: {spell}, expect: applied}}',
                  '  - advance_runtime: {seconds: 1.0}']
    lines += ['  - advance_runtime: {seconds: 3.0}', '  - assert:', '      summoned_pets: {report: true}']
    for n, mid in enumerate(c['monsters']):
        lines.append(f'  - spawn_actor: {{monster_id: {mid}, x: {-9028 + 60*n}, y: {-11319 + 80*(n - 1)}, z: 200}}')
    for second in range(c['seconds']):
        lines += ['  - advance_runtime: {seconds: 1.0}', '  - assert:', '      summoned_pets: {report: true}',
                  '  - console: {line: "actor remaining"}']
    return '\n'.join(lines) + '\n'


for name, c in CASES.items():
    open(os.path.join(HERE, f'validate_summoner_{name}.yml'), 'w').write(scenario(name, c))
print(len(CASES), 'scenarios')
