"""Brightness of the Lord in the tomb against the wall beside him: tomb_contrast.py <run>...: review/ingame/<run>/01-close.png (same camera, he stands left). Bone pixels = redder than the wall inside his box; 85th percentile of luma per part."""
import sys, numpy as np
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; L = np.array([.2126, .7152, .0722]); BOX = dict(skull=(270, 238, 345, 262), ribs=(280, 385, 400, 480), pelvis=(280, 505, 400, 560), thighs=(230, 560, 410, 720), arm=(170, 440, 260, 560), blade=(85, 545, 170, 565)); WALL = (20, 250, 150, 500)
for r in sys.argv[1:]:
    a = np.asarray(Image.open(P / f'review/ingame/{r}/01-close.png').convert('RGB')).astype(float); y = a @ L; w = y[WALL[1]:WALL[3], WALL[0]:WALL[2]]; o = [f'wall mean {w.mean():.0f} p90 {np.percentile(w, 90):.0f}']
    for k, (x0, y0, x1, y1) in BOX.items():
        c = a[y0:y1, x0:x1].reshape(-1, 3); l = c @ L; red = c[:, 0] > 1.45 * np.maximum(c[:, 1], 1) if k != 'blade' else l > np.percentile(l, 80); o.append(f'{k} {np.percentile(l[red], 85) if red.sum() > 20 else 0:.0f} (red {np.percentile(c[red, 0], 75) if red.sum() > 20 else 0:.0f}, {red.mean() * 100:.0f} %)')
    print(f'{r:12s}', ' | '.join(o))
