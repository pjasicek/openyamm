"""Writes the party creation tours of the class info study (captures.sh menu), one per ruleset and window size: New
Game, (MAW: the ruleset switch,) Enroth, the class box, then Choose Class with the Barbarian, the Jarl, the Marksman and
the Summoner picked in the grid, one class's panel scrolled to its table (Standard: the Barbarian, MAW: the Marksman).
Coordinates are the centred 1600 x 900 canvas (read off 1920 x 1080 probes: canvas = screen / 1.2).

python3 -I make_creation_tours.py standard 1920x1080 1440x1080
python3 -I make_creation_tours.py maw 1920x1080 1440x1080
python3 -I make_creation_tours.py maw-probe 1920x1080
"""
import sys
from pathlib import Path

HERE = Path('/home/pjasicek/github/OpenYAMM/build/tmp_class_info')
CAPTURES = Path(__file__).resolve().parents[1] / 'captures'

NEW_GAME = [1272, 513]
MAW_SWITCH = [654, 273]
ENROTH = [544, 530]
CLASS_BOX = [418, 195]
AWAY = [1200, 860]
DETAIL = [1150, 600]
GRID = [470, 600]

# The class cards in the Choose Class grid, per ruleset (the grid lists the race's classes in id order).
CARDS = {
    'standard': {'barbarian': [283, 688], 'jarl': [642, 688], 'marksman': [283, 783], 'summoner': [642, 587]},
    # MAW lists 20 classes: the layer classes are the last two rows once the grid is scrolled to its end.
    'maw': {'barbarian': [646, 667], 'jarl': [288, 768], 'marksman': [646, 768], 'summoner': [288, 667]},
}
SCROLLED = {'standard': 'barbarian', 'maw': 'marksman'}


def start(ruleset):
    steps = [('wait', 3), ('click', NEW_GAME), ('wait', 2)]
    if ruleset.startswith('maw'):
        steps += [('click', MAW_SWITCH), ('wait', 1.5)]
    steps += [('click', ENROTH), ('wait', 2.5), ('click', CLASS_BOX), ('wait', 1.0), ('pointer_move', AWAY),
              ('wait', 0.4)]
    return steps


def tour(ruleset, tag):
    steps = start(ruleset)
    name = f'{tag}_{ruleset}'
    if ruleset == 'maw-probe':
        steps += [('capture', f'{name}_grid'), ('pointer_move', GRID), ('wheel', -20), ('wait', 0.6),
                  ('pointer_move', AWAY), ('wait', 0.3), ('capture', f'{name}_grid_scrolled')]
        output = HERE / 'probe'
    else:
        output = CAPTURES
        if ruleset == 'maw':
            steps += [('pointer_move', GRID), ('wheel', -20), ('wait', 0.6)]
        for class_name, point in CARDS[ruleset].items():
            steps += [('click', point), ('wait', 0.8), ('pointer_move', AWAY), ('wait', 0.4),
                      ('capture', f'{name}_choose_{class_name}')]
        # One class's detail scrolled down: the end of the traits and the table under them.
        scrolled = SCROLLED[ruleset]
        steps += [('click', CARDS[ruleset][scrolled]), ('wait', 0.8), ('pointer_move', DETAIL), ('wait', 0.3),
                  ('wheel', -3), ('wait', 0.6), ('capture', f'{name}_choose_{scrolled}_scrolled')]
    lines = [f'# Party creation, {ruleset}, at {tag} (make_creation_tours.py).', f'output_dir: {output}', 'exit: true',
             'steps:']
    lines += [f'  - {kind}: {value}' for kind, value in steps]
    path = HERE / f'tour_creation_{ruleset}_{tag}.yml'
    path.write_text('\n'.join(lines) + '\n')
    print(f'wrote {path}')


def main():
    ruleset = sys.argv[1]
    HERE.mkdir(parents=True, exist_ok=True)
    (HERE / 'probe').mkdir(parents=True, exist_ok=True)
    CAPTURES.mkdir(parents=True, exist_ok=True)
    for size in sys.argv[2:]:
        tour(ruleset, size)


if __name__ == '__main__':
    main()
