from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
BASE = ROOT / 'mm6_gua_rebuild_claude/references_head'
HEAD = ROOT / 'rob_soldier_claude/references_hd/head'
OUT = HEAD / 'reviews/work_r3'
VIEWS = {'01_front': '00_front', '02_back': '03_back', '03_left': '02_left', '04_right': '04_right'}
TIERS = {'A': HEAD, 'B': HEAD / 'tier_b', 'C': HEAD / 'tier_c'}


def comp(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    return bg.convert('RGB')


for view, bview in VIEWS.items():
    b = comp(BASE / f'{bview}.png')
    # base edges in red over the new paint
    be = np.asarray(b.convert('L').filter(ImageFilter.FIND_EDGES)).astype(np.float32)
    rows = []
    for tier, folder in TIERS.items():
        n = comp(folder / 'clean' / f'{view}.png')
        arr = np.asarray(n).astype(np.float32) * 0.7
        mask = be > 40
        arr[mask] = [255, 40, 40]
        edge = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
        blend = Image.blend(b, n, 0.5)
        crop = (240, 120, 1040, 1120)
        row = Image.new('RGB', (2400, 1000))
        row.paste(b.crop(crop), (0, 0))
        row.paste(n.crop(crop), (800, 0))
        row.paste(edge.crop(crop), (1600, 0))
        rows.append(row)
        blend.crop(crop).save(OUT / f'blend_{tier}_{view}.png')
    sheet = Image.new('RGB', (2400, 3000))
    for i, r in enumerate(rows):
        sheet.paste(r, (0, i * 1000))
    sheet.resize((1200, 1500)).save(OUT / f'sheet_{view}.png')
    for i, r in enumerate(rows):
        r.crop((1600, 0, 2400, 1000)).save(OUT / f'edges_{list(TIERS)[i]}_{view}.png')
