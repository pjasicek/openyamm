"""Backplates of the mockups from native captures (native/, 1600x900): the creation sheets lose the roster rail's Add
adventurer row, Solo run row and MAW warning, covered with the same rail's empty stone further down."""
from pathlib import Path
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
RAIL = (54, 234, 268, 412)


def save(image, name):
    image.convert('RGB').save(HERE / 'assets' / f'{name}.jpg', quality=92, subsampling=0)


for source, name in (('creation_ready', 'sheet_maw'), ('creation_solo', 'sheet_solo'), ('creation_standard', 'sheet_std')):
    image = Image.open(HERE / 'native' / f'{source}.png').convert('RGB')
    left, top, right, bottom = RAIL
    patch = image.crop((left, 430, right, 430 + bottom - top))
    mask = Image.new('L', patch.size, 0)
    mask.paste(255, (2, 2, patch.width - 2, patch.height - 8))
    image.paste(patch, (left, top), mask.filter(ImageFilter.GaussianBlur(1.5)))
    save(image, name)
for source, name in (('inn_b', 'inn'), ('inn_hire', 'inn_hire'), ('rules_scrolled', 'rules'), ('creation_ready', 'today'),
                     ('play_fp', 'play_fp'), ('play_classic', 'play_classic'),
                     *((name, name) for name in ('play_solo', 'load_lone', 'load_solo', 'cert_mm6', 'cert_mm7', 'cert_mm8', 'cert_grand'))):
    save(Image.open(HERE / 'native' / f'{source}.png'), name)
