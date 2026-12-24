#!/usr/bin/env python3
"""Builds viewer.html's manifest and captures from the proposals, and stages publish/ (only what the viewer loads).

    python3 -I level_generation/ui/quest_journal_20261222/viewer_build.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent
PUBLISH = ROOT / 'publish'
STATES = [('overview', 'Opens'), ('ready', 'Ready'), ('active', 'Active'), ('done', 'Done'), ('closed', 'Closed'),
          ('unknown', 'Not met'), ('chain', 'Chain'), ('search', 'Search'), ('map', 'Map'), ('empty', 'New game')]
LANDS = [('Jadame', 'Jadame'), ('Antagarich', 'Antagarich'), ('Enroth', 'Enroth'), ('Chedian', 'Chedian')]
SPOILERS = [('rows', '??? rows'), ('count', 'Count only'), ('hint', '??? with a hint')]


# The staged copy stays under the 256 files one publish may hold: these captures, the art the pages name and the portraits
# of the quests the review save knows (nobody is shown for the others).
KEEP = {'d': 'overview log ready active chain closed map map_many filter_ready unknown_hint words long_titles_log chedian_log tabs7',
        'a': 'overview ready done chain unknown_hint enroth chedian_open map', 'today': 'current_quests current_trainers_list current_trainers_map',
        'b': 'overview ready cluster elsewhere hint enroth chedian_sample map', 'c': 'overview log active chain closed unknown_hint chedian_log map'}


def captures(source, target):
    target.mkdir(parents=True, exist_ok=True)
    shots = []
    for file in sorted((f for f in source if f.stem in KEEP[target.name].split()),
                       key=lambda f: KEEP[target.name].split().index(f.stem)):
        Image.open(file).convert('RGB').save(target / f'{file.stem}.jpg', quality=88)
        shots.append([f'{target.relative_to(ROOT)}/{file.stem}.jpg', file.stem.replace('_', ' ').replace('-', ' ')])
    return shots


def main():
    if (ROOT / 'captures').exists():
        shutil.rmtree(ROOT / 'captures')
    manifest = []
    for letter in 'dabc':
        folder = ROOT / f'proposal_{letter}'
        entry = json.loads((folder / 'viewer_entry.json').read_text())
        controls = [{'param': 'state', 'label': 'State', 'values': STATES},
                    {'param': 'land', 'label': 'Land', 'values': LANDS},
                    {'param': 'spoilers', 'label': 'Quests not met yet', 'values': SPOILERS}]
        manifest.append({'id': letter, 'group': 'Best cross' if letter == 'd' else 'Proposals', 'tag': letter.upper(), 'name': entry['name'],
                         'summary': entry['summary'], 'about': entry['about'], 'page': f'proposal_{letter}/index.html',
                         'controls': controls + entry.get('extraControls', []),
                         'shots': captures((folder / 'previews').glob('*.png'), ROOT / 'captures' / letter)})
    manifest.append({'id': 'today', 'group': 'Reference', 'tag': '', 'name': 'Today',
                     'summary': 'The Quests page and the trainer finder as they are in the game.',
                     'about': 'Today the page stacks the sentences of the active quests per land: no status, giver, '
                              'place or history. The trainer finder (list and map) is the approved sibling page.',
                     'page': None, 'controls': [],
                     'shots': captures((ROOT / 'shared/refs').glob('*.png'), ROOT / 'captures/today')})
    (ROOT / 'viewer_manifest.js').write_text('window.MOCKUPS = ' + json.dumps(manifest, indent=1) + ';\n')

    if PUBLISH.exists():
        shutil.rmtree(PUBLISH)
    PUBLISH.mkdir()
    skip = shutil.ignore_patterns('previews', 'README.md', 'viewer_entry.json', '*.py', '__pycache__')
    for name in ('proposal_a', 'proposal_b', 'proposal_c', 'proposal_d', 'captures'):
        shutil.copytree(ROOT / name, PUBLISH / name, ignore=skip)
    text = (ROOT / 'shared/data/quests.js').read_text()
    quests = json.loads(text[text.index('= ') + 2:].rstrip().rstrip(';'))['quests']
    known = {who['portrait'] for q in quests if q['state'] != 'unknown' for who in (q.get('giver'), q.get('handIn'))
             if who and who.get('portrait')}
    pages = ''.join(p.read_text() for x in 'abcd' for p in (ROOT / f'proposal_{x}').iterdir() if p.suffix in ('.html', '.css', '.js'))
    shutil.copytree(ROOT / 'shared/maps', PUBLISH / 'shared/maps')
    for file in list((ROOT / 'shared/art').rglob('*')) + [ROOT / 'shared/portraits' / name for name in known]:
        relative = file.relative_to(ROOT / 'shared')
        if file.is_file() and (file.parent.name == 'portraits' or str(relative) in pages or file.suffix == '.txt'):
            (PUBLISH / 'shared' / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file, PUBLISH / 'shared' / relative)
    (PUBLISH / 'shared/data').mkdir()
    shutil.copy2(ROOT / 'shared/data/quests.js', PUBLISH / 'shared/data/quests.js')
    shutil.copy2(ROOT / 'viewer_manifest.js', PUBLISH / 'viewer_manifest.js')
    shutil.copy2(ROOT / 'viewer.html', PUBLISH / 'index.html')
    files = [p for p in PUBLISH.rglob('*') if p.is_file()]
    print(len(files), 'files', round(sum(p.stat().st_size for p in files) / 1e6, 1), 'MB',
          sorted({p.suffix for p in files}))


if __name__ == '__main__':
    main()
