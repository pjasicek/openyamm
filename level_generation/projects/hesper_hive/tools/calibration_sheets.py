#!/usr/bin/env python3
"""Make the Round 0/1 outdoor sheets from unedited, fixed-camera native captures."""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import yaml

import look_metrics


PROJECT = Path(__file__).resolve().parents[1]
OUT = PROJECT.parents[2] / 'output/hesper_hive/review/calibration'
ART = PROJECT / 'concept/site/art'
MATCHES = [('Gate Mesa arrival', 'painting_arrival', 'o00_arrival', 'arrival'),
           ('Cinder road to the Kennels', 'painting_road', 'o01_cinder_reach', 'road'),
           ('Derelict ridge foot, Cinder Reach landscape reference', 'painting_ridge', 'o01_cinder_reach', 'ridge')]


def frame(folder, name):
    path, = folder.glob(f'[0-9]*-{name}.png')
    return path


def contact(path, entries, columns, width=520):
    header, height, gap = 32, width * 9 // 16, 5
    rows = (len(entries) + columns - 1) // columns
    page = Image.new('RGB', (columns * width + gap * (columns - 1), rows * (header + height + gap)), '#19161b')
    draw = ImageDraw.Draw(page)
    font = ImageFont.truetype('DejaVuSans.ttf', 16)
    for i, (label, source) in enumerate(entries):
        x, y = (i % columns) * (width + gap), (i // columns) * (header + height + gap)
        draw.text((x + 8, y + 6), label, fill='#f5dfc7', font=font)
        with Image.open(source) as image:
            image.thumbnail((width, height), Image.Resampling.LANCZOS)
            page.paste(image, (x + (width - image.width) // 2, y + header))
    page.save(path, quality=90)


def run(round_number):
    prefix = f'r{round_number}'
    folder = OUT / (prefix + '-views')
    original = OUT / 'work/before-outdoor'
    camera_names = [shot['name'] for shot in yaml.safe_load((PROJECT/'maps/cinder/tour.yml').read_text())['shots']]
    # The living and rupturing pod use the same camera with the live simulation running.
    cameras = [*camera_names[:11], 'spawn_pod_living', 'spawn_pod_burst', *camera_names[11:]]
    assert len(cameras) == len(set(cameras)) == 16
    table = ['Cinder Reach at 10:00, using the original HUD crop.',
             'Targets     mean 36–54    below 40 ≥ 40%    saturation ≥ 0.42    sky red ratio ≥ 1.70', '']
    failures = []
    tiles = []
    for name in cameras:
        shot = frame(folder, name)
        measured = look_metrics.measure(shot)
        misses = look_metrics.verdict(measured, 'outdoor')
        if misses:
            failures.append(name)
        result = 'FAIL ' + ', '.join(misses) if misses else 'PASS'
        table.append(f'{name:23s}  {look_metrics.line(measured)}  {result}')
        tiles.append((name.replace('_', ' ').capitalize() + f"   ·   {measured['mean']:.1f} mean", shot))
    table += ['', f'{len(cameras) - len(failures)} of {len(cameras)} views pass.']
    (OUT / (prefix + '-metrics.txt')).write_text('\n'.join(table) + '\n')
    pairs = [(title, ART / (painting + '.webp'), frame(folder, name)) for title, name, painting, _ in MATCHES]
    look_metrics.sheet(pairs, 'outdoor', OUT / (prefix + '-outdoor.jpg'))
    changes = []
    for title, name, _, _ in MATCHES:
        changes += [(title + ' · before', frame(original, name)), (title + f' · Round {round_number}', frame(folder, name))]
    contact(OUT / (prefix + '-before-after.jpg'), changes, 2, 720)
    if round_number == 0:
        controls = OUT.parents[1] / 'D/calibration/round0'
        cells = [(f'{label} · {phase}', controls/version/'sky-indoor'/(state+'.png'))
                 for version, label in [('before', 'Original'), ('after', 'Round 0')]
                 for state, phase in [('infested', 'Infested'), ('cleansed', 'Cleansed'), ('restored', 'Infested again')]]
        contact(OUT/'r0-open-sky.jpg', cells, 3)
    if round_number == 1:
        for pair, (_, _, _, filename) in zip(pairs, MATCHES):
            look_metrics.sheet([pair], 'outdoor', OUT / ('r1-' + filename + '.jpg'))
        contact(OUT / 'r1-tour.jpg', tiles, 4)
        comparison = []
        for name in cameras:
            title = name.replace('_', ' ').capitalize()
            comparison.extend([(title + ' · before', frame(OUT/'r0-views', name)),
                               (title + ' · now', frame(folder, name))])
        contact(OUT / 'r1-tour-before-after.jpg', comparison, 4)
        names = [('Cinder Reach · 10:00', 'cinder-day'), ('Cinder Reach · 22:00', 'cinder-night'),
                 ('The Creepmire · 10:00', 'creep'), ('Brimstone Shelf · 10:00', 'brim'),
                 ('The Crown eclipse · 10:00', 'crown-eclipse'), ('Cinder Reach cleansed · 10:00', 'cleansed')]
        contact(OUT / 'r1-skies.jpg', [(title, frame(OUT/'r1-sky', name)) for title, name in names], 2, 700)
    print(table[-1])
    return bool(failures) and round_number == 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('round', type=int, choices=[0, 1])
    raise SystemExit(run(parser.parse_args().round))
