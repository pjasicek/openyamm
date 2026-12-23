"""STOP A sheets: clay beside the master, body and head."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; O = P / 'review/stop_a'
def crop(f, h):                                            # cut to what is not background
    im = Image.open(f).convert('RGB'); import numpy as np; a = np.asarray(im).astype(int); bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3)]), 0); m = np.abs(a - bg).sum(2) > 60; y, x = np.nonzero(m); im = im.crop((x.min(), y.min(), x.max() + 1, y.max() + 1)); return im.resize((round(im.width * h / im.height), h), Image.LANCZOS)
def row(ims, w, h, bg=(70, 74, 82)):
    r = Image.new('RGB', (w * len(ims), h), bg)
    for i, im in enumerate(ims): im = im if im.width <= w else im.resize((w, round(im.height * w / im.width))); r.paste(im, (i * w + (w - im.width) // 2, h - im.height - 10 if im.height < h - 10 else 0))
    return r
def sheet(refs, clay, n, out, h, w):
    c = Image.open(clay).convert('RGB'); s = c.width // n; top = row([crop(f, h - 20) for f in refs], w, h); k = h / s; bot = Image.new('RGB', (w * n, h), (70, 74, 82))
    for i in range(n): q = c.crop((i * s, 0, (i + 1) * s, c.height)).resize((round(s * h / c.height), h), Image.LANCZOS); x = (q.width - w) // 2; q = q.crop((x, 0, x + w, h)) if x > 0 else q; bot.paste(q, (i * w + (w - q.width) // 2, 0))
    im = Image.new('RGB', (w * n, 2 * h)); im.paste(top, (0, 0)); im.paste(bot, (0, h)); im.save(out); print(out)
R, H = sorted((P / 'references_hd').glob('*.png')), sorted((P / 'references_head').glob('*.png')); print([x.name for x in R + H])
sheet([R[1], R[3], R[2], R[0]], O / 'clay.png', 4, O / 'turnaround_vs_master.png', 1000, 640)
sheet(([H[0], H[1], H[2]] + H[3:4])[:4], O / 'head_clay.png', len(H[:4]), O / 'head_vs_master.png', 800, 800)
