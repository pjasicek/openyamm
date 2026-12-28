#!/usr/bin/env python3
"""Check the ready-made parties of data.js against creation rules extracted from the game's tables.

Usage: check_parties.py <rules data.js>, as party_creation_study_20261101/extract_data.py writes it.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Standard's continents swap the caster lines (startingCasterClassId).
JADAME = {'Cleric': 'Priest', 'Sorcerer': 'Necromancer'}


def load(path):
    text = Path(path).read_text().split('=', 1)[1].strip().rstrip(';')
    return json.loads(text)


def main():
    rules = load(sys.argv[1])
    failures = 0
    for party in load(HERE / 'data.js'):
        table = rules[party['ruleset']]
        by_name = {c['canon']: int(k) for k, c in table['classes'].items()}
        heroes = party['heroes'] + [{**h, **h['jadame']} for h in party['heroes'] if 'jadame' in h]
        for hero in heroes:
            race, cls = table['races'][str(hero['race'])], by_name[hero['cls']]
            problems = []
            # NewGameScreen's bonusPoolForState, tryIncreaseStat, tryDecreaseStat: raising costs `cost` per `step`;
            # lowering, at most 2 (MinimumStatOffset), moves by `cost` and gives back `step`.
            spent = 0
            for add, (base, top, step, cost) in zip(hero['add'], race['stats']):
                move, price = (step, cost) if add >= 0 else (cost, step)
                if add % move or base + add > top or add < -2:
                    problems.append(f'attribute {add:+} on {base}/{top} step {step}')
                spent += price * add // move
            if spent != 15:
                problems.append(f'{spent} points')
            combo = table['combos'].get(f"{hero['race']}:{cls}")
            if combo is None:
                problems.append('race and class not offered')
            else:
                start = dict(zip(table['skills'], combo['start']))
                problems += [f'{p} is {start.get(p)!r}, not a pick' for p in hero['picks'] if start.get(p) != 'C']
            image = hero['pc'] + '-01.png'
            portrait = next((p for p in table['portraits'] if p['img'].lower() == image), None)
            if portrait is None or portrait['race'] != hero['race'] or portrait['sex'] != hero['sex']:
                problems.append(f'portrait {image}: {portrait and (portrait["race"], portrait["sex"])}')
            elif party['ruleset'] == 'standard' and not portrait['start']:
                problems.append('portrait not offered at start')
            if party['ruleset'] == 'standard' and hero['cls'] in JADAME \
                    and hero.get('jadame', {}).get('cls') != JADAME[hero['cls']]:
                problems.append('no class for Jadame')
            failures += bool(problems)
            print(f"{party['id']:5} {hero['name']:8} {race['name']} {hero['cls']}: {'; '.join(problems) or 'ok'}")
    sys.exit(1 if failures else 0)


if __name__ == '__main__':
    main()
