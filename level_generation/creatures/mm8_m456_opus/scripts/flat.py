"""flat.py out.png [tier]: the body's painted colour without any light, from the front, his left front and behind, on the frozen stand; second row = the tier's weight. For tuning the paint in seconds."""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image; import raster
P = Path(__file__).resolve().parents[1]; M = P / 'work/maps'; N = 2048; R = raster.load('Body', N); t = sys.argv[2] if len(sys.argv) > 2 else 'a'; img = np.asarray(Image.open(M / f'tier_m456_dragon_hunter_{t}.png').convert('RGB').resize((N, N))); w = np.asarray(Image.open(M / 'm456_region_mask.png').split()[2].resize((N, N)))
own = R['part'] >= 0; X, Nn = R['pos'][own], R['nor'][own]; rows = []
def view(c, az, S=560):
    a = np.radians(az); r = np.array([np.cos(a), np.sin(a), 0]); f = np.array([np.sin(a), -np.cos(a), 0]); k = Nn @ f > .02; u = ((X[k] @ r + .36) * S).astype(int); v = ((1.80 - X[k][:, 2]) * S).astype(int); d = X[k] @ f; o = np.argsort(d); im = np.full((int(1.85 * S), int(.72 * S), 3), 90, 'u1'); ok = (u >= 0) & (u < im.shape[1]) & (v >= 0) & (v < im.shape[0]); o = o[ok[o]]; im[v[o], u[o]] = c[k][o]; return im
for c in (img[own], np.repeat(w[own][:, None], 3, 1)): rows.append(np.concatenate([view(c, a) for a in (0, 40, 180)], 1))
Image.fromarray(np.concatenate(rows, 1)).save(sys.argv[1])
