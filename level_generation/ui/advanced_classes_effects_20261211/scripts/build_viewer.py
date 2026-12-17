"""Builds the review page of the advanced classes effects and sounds (phase 6b): viewer/index.html with viewer/img
(the native captures as JPEG, grouped by moment) and viewer/audio (the nine installed sounds as MP3, with every take
for comparison). Published as a private Artifact from those files.

python3 -I build_viewer.py   (needs ffmpeg for the MP3s)
"""
import json
import re
import subprocess
from pathlib import Path

import yaml
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
REPO = STUDY.parents[2]
CAPTURES = STUDY / 'captures'
VIEWER = STUDY / 'viewer'
SOUNDS = REPO / 'level_generation/sounds/advanced_classes_20261211'
AUDIO = REPO / 'assets_dev/engine/audio/advanced_classes'
FIRST_SOUND_ID = 47201

GROUPS = {
    'fire_rune_cast': ('Fire Rune: cast', 'Jarl',
                       'In front of the party: a hammer-strike flare, a fiery cross, an orange ground ring, flames and '
                       'embers rising.'),
    'thunder_rune_cast': ('Thunder Rune: cast', 'Jarl',
                          'A white flash, arcs crackling ahead, a blue ground ring and glints rising.'),
    'rune_blow': ('Mace blow with both runes', 'Jarl',
                  'The mace blow with Fire Rune\'s flame and Thunder Rune\'s lightning as its accents, the dust '
                  'under the pushed soldier, and the lightning leaping to the soldier beside it.'),
    'rune_blow_again': ('The next blow', 'Jarl', 'The same on the second blow (the off-hand mace).'),
    'thunderclap': ('Thunderclap from the caster', 'Jarl',
                    'A white flash at the Jarl\'s feet and a storm-blue wall of force rushing 400 forward over a '
                    '105 degree arc (between the 90 and 120 degree cones), a ground shock arc, arcs and dust blown '
                    'ahead. The soldiers it strikes are stunned.'),
    'thunderclap_behind': ('Thunderclap from behind', 'Jarl',
                           'The same look seen from 420 behind the caster\'s spot.'),
    'cleave_cast': ('Cleave: cast', 'Barbarian',
                    'Two wide red-steel slashes sweeping across the view, a red flare and sparks.'),
    'cleave_blow': ('Cleave\'s blow', 'Barbarian',
                    'The axe blow on the middle soldier, and the same blow and contact look on each soldier beside '
                    'it that the blow sweeps into.'),
    'second_wind': ('Second Wind', 'Barbarian',
                    'A warm red-gold heal burst, a ground ring, a heartbeat pulse, motes and wisps rising.'),
    'frenzy_cast': ('Frenzy: cast', 'Barbarian',
                    'A blood-red flare beating three times, rays, a red shock ring, red streaks and dark smoke.'),
    'frenzy_hud': ('Frenzy on the HUD', 'Barbarian',
                   'While Frenzy rages, both gauges around the portrait glow blood red.'),
    'solo_fire_rune': ('Solo: Fire Rune on the maces', 'Jarl, solo',
                       'Orange motes stream along both maces in the first-person view while the rune burns.'),
    'solo_both_runes': ('Solo: both runes', 'Jarl, solo',
                        'Orange and storm-blue motes share the maces; the unit frame\'s bar is the Runic Power bar.'),
    'solo_rune_swing': ('Solo: a swing with the runes', 'Jarl, solo',
                        'The weapon trail takes the rune\'s colour (the maces have no element of their own).'),
    'solo_frenzy': ('Solo: Frenzy', 'Barbarian, solo',
                    'Red motes along the axe, and the portrait medallion glowing blood red (in place of the danger glow) while Frenzy rages.'),
    'solo_frenzy_swing': ('Solo: a swing in Frenzy', 'Barbarian, solo', 'The trail in Frenzy\'s red.'),
}

SOUND_NOTES = {
    'fury_cleave_cast': 'Cast of Cleave (spell 155)',
    'fury_second_wind_cast': 'Cast of Second Wind (156)',
    'fury_frenzy_cast': 'Cast of Frenzy (157)',
    'runes_fire_rune_cast': 'Cast of Fire Rune (158)',
    'runes_thunderclap_cast': 'Cast of Thunderclap (159)',
    'runes_thunder_rune_cast': 'Cast of Thunder Rune (160)',
    'rune_fire_hit': 'A landed blow while Fire Rune burns',
    'rune_thunder_hit': 'A landed blow while Thunder Rune runs',
    'jarl_knockback': 'A Jarl\'s blow shoving the monster back',
}


def captures():
    groups = {}
    for path in sorted(CAPTURES.glob('[0-9][0-9]_*.png')):
        match = re.match(r'(\d\d)_(.+)_(\d{3})\.png$', path.name)
        if match:
            groups.setdefault((match.group(1), match.group(2)), []).append((int(match.group(3)) / 100.0, path))
    return groups


def jpeg(source, name, width=1280):
    target = VIEWER / 'img' / name
    with Image.open(source) as image:
        image = image.convert('RGB')
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        image.save(target, quality=84)
    return f'img/{name}'


def mp3(source, name):
    target = VIEWER / 'audio' / name
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(source), '-codec:a', 'libmp3lame', '-b:a', '128k',
                    str(target)], check=True)
    return f'audio/{name}'


def main():
    for folder in ('img', 'audio'):
        (VIEWER / folder).mkdir(parents=True, exist_ok=True)
    effects = []
    for (number, key), shots in sorted(captures().items()):
        title, who, note = GROUPS.get(key, (key.replace('_', ' '), '', ''))
        frames = [{'t': moment, 'src': jpeg(path, path.stem + '.jpg')} for moment, path in shots]
        effects.append({'id': key.replace('_', '-'), 'title': title, 'who': who, 'note': note, 'frames': frames})

    jobs = yaml.safe_load((SOUNDS / 'jobs.yml').read_text())['jobs']
    picks = yaml.safe_load((SOUNDS / 'picks.yml').read_text())
    sounds = []
    for index, job in enumerate(jobs):
        name = job['id']
        takes = []
        for variant in sorted((SOUNDS / 'out' / name).glob('v*.wav')):
            takes.append({'name': variant.stem, 'src': mp3(variant, f'{name}_{variant.stem}.mp3')})
        sounds.append({'name': name, 'id': FIRST_SOUND_ID + index, 'when': SOUND_NOTES.get(name, ''),
                       'prompt': ' '.join(job['prompt'].split()), 'pick': picks[name]['picked'],
                       'src': mp3(AUDIO / f'{name}.wav', f'{name}.mp3'), 'takes': takes})

    ledger = json.loads((SOUNDS / 'ledger.json').read_text())
    charged = sum(request.get('credits') or 0 for request in ledger['requests'])
    data = {'effects': effects, 'sounds': sounds, 'charged': charged, 'requests': len(ledger['requests'])}
    template = (STUDY / 'scripts' / 'viewer_template.html').read_text()
    page = template.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
    (VIEWER / 'index.html').write_text(page)
    print('wrote', VIEWER / 'index.html', len(effects), 'effects', len(sounds), 'sounds')


if __name__ == '__main__':
    main()
