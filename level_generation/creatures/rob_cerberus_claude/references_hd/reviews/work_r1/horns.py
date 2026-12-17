import numpy as np
from PIL import Image

NEW = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/01_front.png'
BASE = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_hound_claude/references_hd/01_front.png'
for name, p in (('new', NEW), ('base', BASE)):
    a = np.asarray(Image.open(p).convert('RGBA'))[..., 3] > 127
    print(name)
    for y in (15, 25, 40, 60, 80, 100, 120):
        xs = np.nonzero(a[y])[0]
        if xs.size == 0:
            print('  y', y, 'none')
            continue
        # runs
        runs = []
        start = xs[0]
        prev = xs[0]
        for x in xs[1:]:
            if x != prev + 1:
                runs.append((start, prev))
                start = x
            prev = x
        runs.append((start, prev))
        print('  y', y, runs)
