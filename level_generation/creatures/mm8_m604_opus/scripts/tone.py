"""tone.py [new run] [sprite run]: median colour and light spread in the near picture of ingame.py, middle figure: boxes in fractions of its own height (0 crown, 1 sole) and half width; new model against the original sprite."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[1] / 'review/ingame'; new, spr = (sys.argv[1:] + ['day', 'sprite'][len(sys.argv) - 1:])[:2]
#            box on the 1600x900 picture: x0 x1 y0 y1
BOX = dict(new={'head': (775, 822, 222, 262), 'mantle': (720, 770, 285, 330), 'chest': (775, 825, 350, 385), 'thigh': (755, 785, 440, 500), 'shin': (750, 768, 590, 610), 'hand': (895, 925, 455, 480), 'strip': (790, 812, 430, 500), 'knee': (735, 775, 530, 565)},
           spr={'head': (770, 815, 240, 280), 'mantle': (720, 770, 295, 330), 'chest': (765, 815, 345, 380), 'thigh': (755, 785, 430, 500), 'shin': (750, 768, 560, 600), 'hand': (895, 915, 440, 465), 'strip': (785, 805, 430, 500), 'knee': (745, 780, 510, 545)})
A = {k: np.asarray(Image.open(R / r / '02-near.png').convert('RGB').resize((1600, 900))).astype(float) for k, r in (('new', new), ('spr', spr))}
for n in BOX['new']:
    o = []
    for k in ('new', 'spr'): x0, x1, y0, y1 = BOX[k][n]; q = A[k][y0:y1, x0:x1].reshape(-1, 3); l = q @ [.2126, .7152, .0722]; o.append(f'{k} {np.median(q, 0).astype(int).tolist()} luma 10/50/90 {np.percentile(l, [10, 50, 90]).astype(int).tolist()}')
    print(f'{n:7s}', ' | '.join(o))
