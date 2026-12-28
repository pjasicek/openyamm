"""F37 to F45: pairs from stored pictures (work/d) and the final game pictures (review/claude/game). Run after game.py shoot."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; O = P / 'review/claude/fixes'; D = P / 'work/d'; G = P / 'review/claude/game'; WD = P / 'work/t'
def save(ims, name, h=460): ims = [i.convert('RGB') for i in ims]; ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; s = Image.new('RGB', (sum(i.width for i in ims), h)); [(s.paste(i, (sum(q.width for q in ims[:k]), 0))) for k, i in enumerate(ims)]; s.save(O / f'{name}.jpg', quality=84)
def cut(p, *b): return Image.open(p).crop(b)
# F37: the crest from the front in the material map, the modelled studs drawn over it
Y = np.asarray(Image.open(WD / 'Gear_id.png').convert('L').resize((2048, 2048), Image.NEAREST))
for k, f in (('before', D / 'mesh_before_crest.npz'), ('after', WD / 'mesh.npz')):
    m = dict(np.load(f)); lab = m['part'].astype(str); im = Image.new('RGB', (460, 460), (60, 78, 110)); dr = ImageDraw.Draw(im); c = m['V'][m['F'][lab == 'Crest']]; lo, hi = c.min((0, 1)), c.max((0, 1)); S = 430 / (hi[2] - lo[2]); xy = lambda v: ((v[..., 0] - (lo[0] + hi[0]) / 2) * S + 230, 445 - (v[..., 2] - lo[2]) * S)
    tri = np.nonzero(lab == 'Crest')[0]; rng = np.random.default_rng(1); b = rng.dirichlet((1, 1, 1), 6000)
    for t in tri:
        v = m['V'][m['F'][t]]; n = np.cross(v[1] - v[0], v[2] - v[0])
        if n[1] > 0: continue
        uv = m['UV'][t]; q = b @ v; u = b @ uv; ids = Y[np.clip(((1 - u[:, 1]) * 2048).astype(int), 0, 2047), np.clip((u[:, 0] * 2048).astype(int), 0, 2047)]; x, y = xy(q)
        for a, e, g in zip(x.astype(int), y.astype(int), ids): im.putpixel((min(max(a, 0), 459), min(max(e, 0), 459)), (int(g) * 3 % 256, int(g) * 7 % 256, 90))
    for t in np.nonzero(lab == 'Crest stud')[0]: x, y = xy(m['V'][m['F'][t]]); dr.polygon(list(zip(x, y)), outline=(255, 230, 60))
    save([im], f'F37_{k}')
save([cut(D / 'game1/od.png', 840, 0, 1680, 960)], 'F38_before'); save([cut(G / 'day/02-near.png', 960, 360, 1170, 600)], 'F38_after')
save([cut(D / 'game1/day/03-one.png', 990, 330, 1150, 450)], 'F40_after')
save([cut(D / 'game1/dark/03-one.png', 640, 420, 820, 600), cut(D / 'game1/day/03-one.png', 870, 340, 1000, 470)], 'F41_before'); save([cut(G / 'dark/03-one.png', 640, 420, 820, 600), cut(G / 'day/03-one.png', 870, 340, 1000, 470)], 'F41_after')
for k, f in (('before', 'ul_before.png'), ('after', 'ul.png')): save([cut(D / f, 0, 560, 560, 1120)], 'F42_' + k)
save([cut(D / 'before_knee.png', 890, 700, 1020, 830)], 'F43_before'); save([cut(G / 'day/03-one.png', 890, 700, 1020, 830)], 'F43_after')
save([cut(D / 'before_knee.png', 870, 350, 1000, 480)], 'F44_before'); save([cut(G / 'day/03-one.png', 870, 350, 1000, 480)], 'F44_after')
for k, q in (('before', D / 'before_face.png'), ('after', G / 'day/03-one.png')): save([cut(q, 1000, 320, 1150, 470)], 'F45_' + k)
n = ['F37', 'F38', 'F41', 'F42', 'F43', 'F44', 'F45']; s = Image.new('RGB', (1000, 330 * len(n)), (30, 30, 30))
for i, k in enumerate(n):
    for j, a in enumerate(('before', 'after')): im = Image.open(O / f'{k}_{a}.jpg'); im.thumbnail((490, 310)); s.paste(im, (j * 500, i * 330 + 18)); ImageDraw.Draw(s).text((j * 500 + 4, i * 330 + 3), f'{k} {a}', fill=(255, 230, 120))
s.save(P / 'review/claude/before_after_4.png')
