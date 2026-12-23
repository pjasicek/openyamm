"""Median native colours of the parts that keep their colour in all tiers, by boxes on the standing front view (x across, y down, in shares of the figure)."""
from pathlib import Path
import numpy as np
from PIL import Image
P = Path(__file__).resolve().parents[1]; a = np.array(Image.open(P.parent / 'mm7_m170/native/m170sa0.png').convert('RGBA')); m = a[..., 3] > 0; ys, xs = np.nonzero(m); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = a[..., 3] > 0; H, W = m.shape; print(W, H)
for n, x0, x1, y0, y1 in (('face', .45, .56, .205, .275), ('cap', .43, .57, .105, .155), ('band', .42, .58, .165, .195), ('crescent L', .14, .26, .16, .31), ('collar', .40, .62, .30, .36), ('hand L', .12, .26, .53, .60), ('rope', .36, .66, .545, .565), ('pendant', .50, .57, .37, .43), ('banner', .02, .10, .25, .50), ('robe', .40, .70, .45, .52)):
    b = a[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)]; c = b[b[..., 3] > 0][:, :3]; print(f'{n:11s}', len(c), [np.percentile(c, k, axis=0).round().astype(int).tolist() for k in (10, 50, 90)])
