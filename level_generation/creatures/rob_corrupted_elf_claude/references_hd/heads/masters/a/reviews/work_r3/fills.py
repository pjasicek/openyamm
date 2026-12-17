from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads')
HEAD = ROOT / 'masters/a/head'
OUT = ROOT / 'masters/a/reviews/work_r3'

for v in ['01_front', '02_back', '03_left', '04_right']:
    f = np.array(Image.open(HEAD / f'raw/conform_fill_{v}.png'))
    fill = (f[..., 1] == 200) | (f[..., 0] == 255)
    lab, n = ndimage.label(fill, structure=np.ones((3, 3)))
    objs = ndimage.find_objects(lab)
    sizes = ndimage.sum(fill, lab, range(1, n + 1))
    order = np.argsort(sizes)[::-1][:6]
    print(v, 'fill regions:', n)
    for i in order:
        sl = objs[i]
        print('   size', int(sizes[i]), 'x', sl[1].start, sl[1].stop, 'y', sl[0].start, sl[0].stop)
    cm = HEAD / f'raw/conform_codex_mask_{v}.png'
    if cm.exists():
        c = np.array(Image.open(cm).convert('L')) > 127
        lab, n = ndimage.label(c, structure=np.ones((3, 3)))
        objs = ndimage.find_objects(lab)
        sizes = ndimage.sum(c, lab, range(1, n + 1))
        print('  codex mask regions:', n)
        for i in np.argsort(sizes)[::-1][:6]:
            sl = objs[i]
            print('   size', int(sizes[i]), 'x', sl[1].start, sl[1].stop, 'y', sl[0].start, sl[0].stop)
    # visualise fills in red on master
    m = Image.open(HEAD / f'{v}.png').convert('RGBA')
    bg = Image.new('RGBA', m.size, (128, 128, 128, 255))
    bg.alpha_composite(m)
    arr = np.array(bg.convert('RGB'))
    arr[fill] = (255, 0, 0)
    Image.fromarray(arr).save(OUT / f'fills_{v}.png')
