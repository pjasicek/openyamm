"""Writes the in-game class view tours, one per window size (tour coordinates are the centred 1600 x 900 canvas): the
character screen (the Inventory key, then the Stats tab), the right button held on the name for each of the first four
members (Barbarian, Thane, Marksman, Knight), the Skills page's header for the Archsummoner, and a stat row held for
comparison (the old popup still opens there).

python3 -I make_tours.py 1920x1080 1440x1080
"""
import sys
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
HERE = Path('/home/pjasicek/github/OpenYAMM/build/tmp_class_info')
CAPTURES = STUDY / 'captures'

# Points of the 640 x 480 character screen (assets_dev/engine/ui/gameplay/character.yml).
STATS_TAB = (53, 349)
SKILLS_TAB = (143, 349)
NAME = (60, 45)
STAT_ROW = (60, 75)
AWAY = (600, 470)


def book_point(width, height, point):
    """A point of the 640 x 480 screen in tour coordinates, for a window of width x height."""
    canvas_scale = min(width / 1600, height / 900)
    book_scale = min(width / 640, height / 480)
    screen_x = (width - 640 * book_scale) / 2 + point[0] * book_scale
    screen_y = (height - 480 * book_scale) / 2 + point[1] * book_scale
    tour_x = (screen_x - (width - 1600 * canvas_scale) / 2) / canvas_scale
    tour_y = (screen_y - (height - 900 * canvas_scale) / 2) / canvas_scale
    return [round(tour_x, 1), round(tour_y, 1)]


def tour(width, height):
    tag = f'{width}x{height}'

    def at(point):
        return book_point(width, height, point)

    steps = [('wait', 2.5), ('action', 'quest'), ('wait', 0.8), ('click', at(STATS_TAB)), ('wait', 0.5),
             ('pointer_move', at(AWAY)), ('wait', 0.3), ('capture', f'{tag}_ingame_00_stats_page')]
    for index, name in enumerate(['barbarian', 'thane', 'marksman', 'knight']):
        if index > 0:
            steps += [('action', 'char_cycle'), ('wait', 0.5)]
        steps += [('right_down', at(NAME)), ('wait', 0.5), ('capture', f'{tag}_ingame_{index + 1:02d}_{name}'),
                  ('right_up', at(NAME)), ('wait', 0.3)]
    steps += [('action', 'char_cycle'), ('wait', 0.5), ('click', at(SKILLS_TAB)), ('wait', 0.5),
              ('right_down', at(NAME)), ('wait', 0.5), ('capture', f'{tag}_ingame_05_archsummoner_skills_page'),
              ('right_up', at(NAME)), ('wait', 0.3), ('click', at(STATS_TAB)), ('wait', 0.4),
              ('right_down', at(STAT_ROW)), ('wait', 0.5), ('capture', f'{tag}_ingame_06_stat_row_popup'),
              ('right_up', at(STAT_ROW)), ('wait', 0.3)]
    lines = [f'# The in-game class view at {tag} (make_tours.py).', f'output_dir: {CAPTURES}', 'exit: true', 'steps:']
    lines += [f'  - {kind}: {value}' for kind, value in steps]
    path = HERE / f'tour_{tag}.yml'
    path.write_text('\n'.join(lines) + '\n')
    print('wrote', path)


def main():
    HERE.mkdir(parents=True, exist_ok=True)
    CAPTURES.mkdir(parents=True, exist_ok=True)
    for size in sys.argv[1:]:
        width, height = (int(part) for part in size.split('x'))
        tour(width, height)


if __name__ == '__main__':
    main()
