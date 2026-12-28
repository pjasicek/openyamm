"""boards_b.py: the numbered boards of STOP B in review/stopB/ from the game runs (review/ingame), the textured pictures of stop_b.sh, the painted pictures and the native sprites."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = P / 'review/ingame'; S = P / 'review/stopB'; N = P / 'review/lead_native'
def op(f, w=None, crop=None):
    m = Image.open(f).convert('RGB'); m = m if crop is None else m.crop(tuple(int(c * (m.width if i % 2 == 0 else m.height)) for i, c in enumerate(crop))); return m if w is None else m.resize((w, round(m.height * w / m.width)), Image.LANCZOS if w < m.width else Image.NEAREST)
def sheet(out, rows, pad=6):
    """rows of (label, picture)"""
    W = max(sum(m.width + pad for _, m in r) for r in rows); H = sum(max(m.height for _, m in r) + 20 for r in rows); o = Image.new('RGB', (W, H), (12, 12, 14)); d = ImageDraw.Draw(o); y = 0
    for r in rows:
        x = 0
        for t, m in r: d.text((x + 4, y + 4), t, fill=(255, 220, 90)); o.paste(m, (x, y + 20)); x += m.width + pad
        y += max(m.height for _, m in r) + 20
    o.save(S / out); print(S / out, o.size)
c = (0, .05, 1, .72); n = (.2, .18, .82, .78)
sheet('1_tiers_game.png', [[(t, op(G / f'{r}/01-close.png', 1100, c)), (t + ', near', op(G / f'{r}/02-near.png', 1100, n))] for t, r in (('new', 'day'), ('sprite in the same light', 'sprite'), ('installed', 'before'), ('new, tomb', 'dark'))])
sheet('2_far.png', [[(t, op(G / f'{r}/03-mid.png', 1000, (.3, .3, .7, .6)))] for t, r in (('new, 12 m', 'day'), ('sprite', 'sprite'), ('installed', 'before'))])
sheet('3_head.png', [[('new, 1:1 of 900 px', op(S / 'face.png', 2400, (0, 0, 1, 1)))], [('game, day', op(G / 'face/02-face_2.png', 1000)), ('game, tomb', op(G / 'dark/01-close.png', 1000, (.42, .05, .6, .4))), ('sprite', op(N / 'head.png', 1000))]])
F = lambda run, stem, ks, w, cr: [(f'{stem} {k}', op(G / f'{run}/{stem}_{k:02d}.png', w, cr)) for k in ks]
q = (.22, 0, 1, .86)
sheet('4_attack_from_victim.png', [F('fight', 'fight', range(a, a + 5), 500, q) for a in (1, 6, 11, 16)])
w = lambda k: op(G / f'walk_jpg/walk_{k:02d}.jpg', 500, (.15, .1, .85, .8))
sheet('5_walk_and_chase.png', [[(f'walk {k}', w(k)) for k in range(a, a + 25, 5)] for a in (6, 31)] + [F('chase', 'chase', range(a, a + 15, 3), 500, (.25, .1, .85, .95)) for a in (10, 25)])
sheet('6_death_corpse.png', [F('fight', 'death', range(1, 4), 840, (.25, .2, .75, .75)), [('the clip', op(S / 'death.png', 2520))], [(p.stem, op(p, 840)) for p in sorted((G / 'corpse').glob('*front*.png'))] + [(p.stem, op(p, 840)) for p in sorted((G / 'corpse').glob('*behind_close*.png'))], [('sprite', op(N / 'death.png', 1200))]])
R = lambda s, v: op(P / f'references_repaint/{s}_{v}.png', 600)
sheet('7_painted_against_model.png', [[('painted: face', R('face', 'front')), ('model', op(S / 'face.png', 600, (0, 0, .25, 1))), ('painted: mantle', R('mantle', 'front')), ('model, trunk', op(S / 'trunk.png', 600, (0, 0, .25, 1)))], [('painted: legs', R('legs', 'front')), ('model', op(S / 'legs.png', 600, (0, 0, .25, 1))), ('painted: belt', R('belt', 'front')), ('painted: knees', R('knees', 'front'))]])
