"""Writes the Time Stop capture tours (input tours, so the world runs; screenshot tours hold it) into ../tours/.

Each tour records the creation and the shatter of one cast as a 60 fps video with the HUD off (`video start`: the game
steps 1/60 s per frame however slowly it renders), then casts again with the HUD on and captures the dial. The second
script, extract_frames.py, cuts the frame sequences and previews from the videos.

Runs (see run_captures.sh): outdoors New Sorpigal's gate road at noon, indoors 6d01's hall.

python3 -I write_tours.py
"""
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
TOURS = HERE / 'tours'
CAPTURES = HERE / 'captures'
# Skill 10 Grandmaster: a 5 s stop, two casts a day.
CAST = 'projectile cast 143 nearest 10 4'


def tour(name, noon):
    steps = [{'wait': 4.0}]
    if noon:
        steps.append({'console': 'time set 12:00'})
    steps += [
        {'console': 'render hud off'},
        {'wait': 2.5},
        {'console': f'video start {CAPTURES / name / (name + ".mp4")} 60'},
        {'console': CAST},
        # Wall-clock seconds: the recorded game runs at 1/60 s a frame, so this covers the 5 s stop and the shatter
        # with room.
        {'wait': 24.0},
        {'console': 'video stop'},
        {'wait': 3.0},
        {'console': 'render hud on'},
        {'console': CAST},
        {'wait': 3.0},
        {'capture': 'dial_hud'},
        {'wait': 5.0},
    ]
    return {'output_dir': str(CAPTURES / name), 'exit': True, 'steps': steps}


TOURS.mkdir(exist_ok=True)
for name, noon in [('outdoor', True), ('indoor', False)]:
    (CAPTURES / name).mkdir(parents=True, exist_ok=True)
    path = TOURS / f'{name}.yml'
    path.write_text(yaml.safe_dump(tour(name, noon), sort_keys=False))
    print('wrote', path)
