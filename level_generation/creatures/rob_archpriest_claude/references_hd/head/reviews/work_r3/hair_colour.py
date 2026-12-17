from pathlib import Path
import numpy as np
from PIL import Image

HEAD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archpriest_claude/references_hd/head')
REF = HEAD.parent


def stats(path, box):
    a = np.array(Image.open(path).convert('RGBA').crop(box)).reshape(-1, 4)
    a = a[a[:, 3] > 200][:, :3].astype(float)
    return a.mean(axis=0).round(1), np.median(a, axis=0)


# head front: hair strands on both sides of the face
print('head front hair L', stats(HEAD / '01_front.png', (180, 650, 330, 900)))
print('head front hair R', stats(HEAD / '01_front.png', (930, 650, 1080, 900)))
print('head back hair   ', stats(HEAD / '02_back.png', (450, 500, 800, 900)))
print('head front skin  ', stats(HEAD / '01_front.png', (520, 860, 740, 960)))
# body master crop used as input (grey background, so use the hair region by eye)
print('input head hair L', stats(HEAD / 'raw' / 'input_front_head.png', (110, 330, 170, 480)))
print('input head hair R', stats(HEAD / 'raw' / 'input_front_head.png', (360, 330, 420, 480)))
print('input head skin  ', stats(HEAD / 'raw' / 'input_front_head.png', (220, 470, 300, 520)))
