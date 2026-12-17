import struct
import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_fire_elemental_claude/references_hd'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for d in [ROOT, ROOT + '/tier_b', ROOT + '/tier_c']:
    for v in VIEWS:
        p = f'{d}/{v}.png'
        data = open(p, 'rb').read()
        pos = 8
        chunks = []
        while pos < len(data):
            ln = struct.unpack('>I', data[pos:pos + 4])[0]
            typ = data[pos + 4:pos + 8].decode('latin1')
            if typ != 'IDAT':
                chunks.append(typ)
            pos += 12 + ln
        a = np.array(Image.open(p).convert('RGBA'))[..., 3]
        vals, cnt = np.unique(a, return_counts=True)
        top = sorted(zip(cnt.tolist(), vals.tolist()), reverse=True)[:4]
        print(d.split('/')[-1], v, chunks, 'alpha max', int(a.max()), 'top values', top)
