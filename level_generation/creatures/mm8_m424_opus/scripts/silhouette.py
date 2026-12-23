"""Silhouette of the standing man with his dagger at 96 and 200 px height, five directions, native views above. Writes review/st_silhouette.png. Run with the glTF venv."""
from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as nd
P = Path(__file__).resolve().parents[1]; R = P / 'review'; a = Image.open(R / 'stopA2_native.png').convert('RGB'); W, H = a.size; cw = W // 5; top = 1025; rows = []
for y0, y1, pad, thr in ((0, top - 30, 100, 12), (top, H - 25, 6, 7)):
    cells = []
    for k in range(5):
        c = np.asarray(a.crop((k * cw + pad, y0 + 4, (k + 1) * cw - pad, y1 - 4))).astype(int); bg = np.median(c[:, :8].reshape(-1, 3), 0); m = np.abs(c - bg).max(2) > thr; m = nd.binary_closing(m, iterations=2); l, n = nd.label(m); z = nd.sum(m, l, range(1, n + 1)); m = np.isin(l, 1 + np.nonzero(z > 400)[0])
        h, n = nd.label(~m); z = nd.sum(~m, h, range(1, n + 1)); m |= np.isin(h, 1 + np.nonzero(z < 2500)[0]); cells.append(Image.fromarray(np.where(m, 20, 200).astype(np.uint8)))
    rows.append(cells)
out = Image.new('L', (5 * 260, 680), 200); y = 0
for px in (200, 96):
    for cells in rows:
        for k, c in enumerate(cells): s = px / 982; out.paste(c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS), (k * 260 + 20, y))
        y += round(px * 1.12)
out = out.crop((0, 0, out.width, y)).resize((out.width * 2, y * 2), Image.NEAREST); out.save(R / 'st_silhouette.png'); print(R / 'st_silhouette.png', out.size)
