import numpy as np
from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
for p in ('rob_eye_claude/references_hd/01_front.png', 'rob_eye_claude/references_hd/tier_c/01_front.png',
          'mm9_eye_claude/references_hd/01_front.png'):
    al = np.array(Image.open(f'{ROOT}/{p}').convert('RGBA'))[..., 3]
    edges = [0, 1, 4, 16, 64, 128, 192, 240, 250, 254, 255, 256]
    h, _ = np.histogram(al, bins=edges)
    print(p, dict(zip([f'{a}-{b-1}' for a, b in zip(edges, edges[1:])], h.tolist())))
