"""elbow_seam.py once more for the shield side only (its forearms and the body beside them); the rest stays as it was.

usage: python girld/elbow_again.py <layer dir>
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

folder = Path(sys.argv[1])
before = {p: Image.open(p).convert('RGBA').copy() for p in folder.glob('*.png')}
subprocess.run([sys.executable, 'elbow_seam.py', '45', str(folder), '--band', '4', '--sigma', '2'], check=True,
               stdout=subprocess.DEVNULL)
for path, image in before.items():
    if path.stem.startswith('grldrh'):
        image.save(path)
    elif path.stem == 'grldbod':
        body, old = np.asarray(Image.open(path).convert('RGBA')).copy(), np.asarray(image)
        body[:, :120] = old[:, :120]  # canvas X < 240
        Image.fromarray(body, 'RGBA').save(path)
