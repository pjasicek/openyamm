"""Builds the review page of the Summoner presentation (viewer/index.html, with viewer/img and viewer/audio): every
native capture grouped by moment, the installed sounds playable, the class picture and the two effect textures.

python3 -I build_viewer.py
"""
import json
import re
import shutil
from pathlib import Path

import yaml
from PIL import Image

STUDY = Path(__file__).resolve().parents[1]
REPO = STUDY.parents[2]
CAPTURES = STUDY / 'captures'
VIEWER = STUDY / 'viewer'
SOUNDS = REPO / 'level_generation/sounds/summoner_20261211'
AUDIO = REPO / 'assets_dev/engine/audio/summoner'

GROUPS = {
    'summon_beast': ('Summon Beast', 'The amber and teal circle of paw and claw glyphs, and a short rise of light as '
                     'the earth elemental steps out (it then walks to its spot).'),
    'ward': ('Ward Ally', 'A teal shell closing round the pet with an amber edge and the bond sigil at its feet.'),
    'ward_held': ('Ward Ally, held', 'The ward held on the pet\'s body while it lasts (creature_hold), following it.'),
    'mend': ('Mend Ally', 'A warm amber-green glow, an amber ring at its feet, soft lights rising.'),
    'empower': ('Empower Ally', 'Two red-gold pulses, a fiery ring at its feet, streaks racing up.'),
    'spirit_link': ('Spirit Link', 'The bond sigil rose and violet at its feet, a glow beating twice, wisps rising.'),
    'summon_fiend': ('Summon Fiend', 'The circle in red and ember, smoke and embers rising (the Beast stays: two '
                     'pets at Grandmaster).'),
    'pet_death': ('Pets dying', 'Every creature near killed from the console: the elemental crumbles and the fade of '
                  'its kind plays where it fell.'),
    'swarm': ('Conjure Swarm', 'Small, quick gold circles, one per creature, and the conjuring at the summoner\'s feet.'),
    'champion': ('Greater Summoning', 'The large circle with a ripple, rays and dust as the champion rises.'),
    'beast_settled': ('A Beast for the retakes', ''),
    'bulwark': ('Bulwark', 'An amber flare at the Beast, shock rings and a ripple racing over the ground to the '
                'taunt\'s edge, dust thrown up.'),
    'sacrifice': ('Sacrifice Ally', 'The Beast\'s fade, then the blood-red burst on the soldier beside it (456 '
                  'damage).'),
    'beast_again': ('A Beast for Swap', ''),
    'swap': ('Swap', 'The teal and amber flash at both ends as the party and the Beast trade places.'),
    'solo_beast': ('Solo: a Beast', 'A MAW solo summoner, HUD off.'),
    'bond_full': ('Solo: bond meter full', 'The pet frame while the Beast fights a boss; the bond sound plays when '
                  'the meter fills.'),
    'feeding_frenzy': ('Feeding Frenzy', 'Its own look (was Spell Surge\'s): the hero\'s red cast, and on the pet '
                       'the circle burning blood red, the body flaring, claw slashes and red streaks.'),
    'feeding_frenzy_held': ('Feeding Frenzy, HUD off', ''),
}


def captures():
    groups = {}
    for path in sorted(CAPTURES.glob('[0-9][0-9]_*.png')):
        match = re.match(r'(\d\d)_(.+)_(\d{3})\.png$', path.name)
        if not match:
            continue
        key = match.group(2)
        groups.setdefault((match.group(1), key), []).append((int(match.group(3)) / 100.0, path))
    return groups


def jpeg(source, name, width=1280):
    target = VIEWER / 'img' / name
    with Image.open(source) as image:
        image = image.convert('RGB')
        if image.width > width:
            image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
        image.save(target, quality=86)
    return f'img/{name}'


def main():
    for folder in ('img', 'audio'):
        (VIEWER / folder).mkdir(parents=True, exist_ok=True)
    effects = []
    for (number, key), shots in sorted(captures().items()):
        title, note = GROUPS.get(key, (key.replace('_', ' '), ''))
        frames = [{'t': moment, 'src': jpeg(path, path.stem + '.jpg')}
                  for moment, path in shots]
        effects.append({'id': f'{number}-{key}'.replace('_', '-'), 'title': title, 'note': note, 'frames': frames})

    jobs = yaml.safe_load((SOUNDS / 'jobs.yml').read_text())['jobs']
    picks = yaml.safe_load((SOUNDS / 'picks.yml').read_text())
    sounds = []
    for index, job in enumerate(jobs):
        name = job['id']
        shutil.copyfile(AUDIO / f'{name}.wav', VIEWER / 'audio' / f'{name}.wav')
        sounds.append({'name': name, 'id': 47101 + index, 'prompt': ' '.join(job['prompt'].split()),
                       'pick': picks[name]['picked'], 'note': picks[name].get('listening', '')})

    extras = [
        ('Class picture', jpeg(REPO / 'assets_dev/engine/hud_x2/menus/classes/summoner.png', 'class_summoner.jpg', 256)),
        ('Party creation', jpeg(CAPTURES / 'party_creation_summoner.png', 'party_creation_summoner.jpg')),
        ('Summoning circle texture', jpeg(STUDY / 'fx/masters/fx_summoning_circle.png', 'tex_circle.jpg', 512)),
        ('Bond sigil texture', jpeg(STUDY / 'fx/masters/fx_bond_sigil.png', 'tex_sigil.jpg', 512)),
    ]
    data = {'effects': effects, 'sounds': sounds, 'extras': [{'title': t, 'src': s} for t, s in extras]}
    template = (STUDY / 'scripts' / 'viewer_template.html').read_text()
    page = template.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False).replace('</', '<\\/'))
    (VIEWER / 'index.html').write_text(page)
    print('wrote', VIEWER / 'index.html', len(effects), 'effects', len(sounds), 'sounds')


if __name__ == '__main__':
    main()
