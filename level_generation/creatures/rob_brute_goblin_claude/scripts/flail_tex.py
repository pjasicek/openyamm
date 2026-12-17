"""The flail chain and ball texture (256x128 RGB) from L1's ball master: left half a spike-free patch of the rusty iron
ball, right half a patch of a copper spike; the ball gets a spherical mapping into the left half, links and spikes a
small area of the right half (build_flail.py). Usage: flail_tex.py <prop dir> <out png>"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

D = Path(sys.argv[1])
ball = Image.open(D / '04_ball.png').convert('RGB')
iron = ball.crop((440, 650, 560, 770)).resize((128, 128), Image.LANCZOS)
copper = ball.crop((600, 160, 660, 230)).resize((128, 128), Image.LANCZOS)
out = Image.new('RGB', (256, 128))
out.paste(iron, (0, 0))
out.paste(copper, (128, 0))
out.save(sys.argv[2])
a = np.asarray(out, np.float64)
print('CHAIN TEX', sys.argv[2], 'iron mean', a[:, :128].reshape(-1, 3).mean(0).round(1), 'copper mean',
      a[:, 128:].reshape(-1, 3).mean(0).round(1))
