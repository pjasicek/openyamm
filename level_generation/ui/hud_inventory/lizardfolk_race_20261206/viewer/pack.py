"""Pack the viewer's images from the engine captures and the installed icons.

    python3 -I pack.py <shots dir from the doll tour>

dolls/<set>_<outfit>.jpg: the character screen's doll pane of each engine capture; screens/<set>.jpg: a whole
1600x900 capture per set (the knight outfit); faces/<set>.webp: the 56 installed face frames in one strip;
roster/<set>.png: the roster portraits; bar.jpg: the party bar with all four lizards.
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ICONS = Path('/home/pjasicek/github/OpenYAMM/assets_dev/engine/icons_x2')
SETS = {'lzm1': 8043, 'lzm2': 8044, 'lzf1': 8045, 'lzf2': 8046}
OUTFITS = ['unarmed', 'traveller', 'knight', 'spear', 'two_spears', 'two_handed', 'caster', 'archer']
shots = Path(sys.argv[1])
for folder in ('dolls', 'screens', 'faces', 'roster'):
    (HERE / folder).mkdir(exist_ok=True)

for key, npc in SETS.items():
    for outfit in OUTFITS:
        shot = Image.open(shots / f'{key}_{outfit}.png').convert('RGB')
        shot.crop((1080, 45, 1410, 695)).save(HERE / 'dolls' / f'{key}_{outfit}.jpg', quality=90)
    Image.open(shots / f'{key}_knight.png').convert('RGB').save(HERE / 'screens' / f'{key}.jpg', quality=86)
    strip = Image.new('RGBA', (118 * 56, 158), (0, 0, 0, 0))
    for slot in range(1, 57):
        strip.paste(Image.open(ICONS / f'{key}-{slot:02d}.png').convert('RGBA'), ((slot - 1) * 118, 0))
    strip.save(HERE / 'faces' / f'{key}.webp', quality=92, method=6)
    Image.open(ICONS / f'npc{npc}.png').convert('RGB').save(HERE / 'roster' / f'{key}.png')

Image.open(shots / 'lzm1_unarmed.png').convert('RGB').crop((215, 722, 1115, 898)).save(HERE / 'bar.jpg', quality=90)
print('packed')
