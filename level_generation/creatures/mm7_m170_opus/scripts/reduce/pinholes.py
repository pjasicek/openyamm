"""pinholes.py <film dir> <reference build> <builds...>: background seen through the figure in the game's own pictures (the ones on a plain ground): pixels that are background in a build, drawn in the reference, and at least 2 pixels inside its outline."""
import json, sys, numpy as np
from collections import Counter
from pathlib import Path
from PIL import Image
from scipy.ndimage import binary_erosion
D = Path(sys.argv[1]); S = json.loads((D / 'shots.json').read_text()); key = lambda s: (s['pose'], s['tier'], s['view'])
def mask(f): x = np.asarray(Image.open(D / f).convert('RGB')).astype(int); return np.abs(x - x[2, 2]).max(2) > 4
M = {(s['build'], *key(s)): mask(s['file']) for s in S if s['bare']}; ref = sys.argv[2]
for b in sys.argv[3:]:
    n = Counter(); a = 0
    for k, m in M.items():
        if k[0] == b and (ref, *k[1:]) in M: r = M[(ref, *k[1:])]; n[k[1:]] += int((binary_erosion(r, np.ones((5, 5))) & ~m).sum()); a += int(r.sum())
    print(f'{ref}/{b:8s} inside {sum(n.values())} px = {100 * sum(n.values()) / max(a, 1):.3f} %  worst', n.most_common(4))
