"""strips.py <out folder>: film strips of the user's review round, every frame: upper row before (work/user1/*_before), lower row after (work)."""
import sys, numpy as np, fast; from pathlib import Path; from multiprocessing import get_context; from PIL import Image, ImageDraw; from pose import Fig
A = dict(front=0, tq=-40, left=90, right=-90, back=180, btq=140); O = Path(sys.argv[1]); G = [Fig('user1/rig_before', 'user1/clips_before'), Fig('rig', 'clips')]
def shot(a):
    w, c, v, f, at, size, R, ch = a; g = G[w]; X, F, col, _ = g.at(c, f, None); q = np.array(at, float)
    if ch: q = g.turned(c, f, None)[1][g.ix['B_Chest']] + q
    im = Image.fromarray((fast.draw(X, F, 1 - (1 - col) ** 1.5, A[v], 0, q, size, R) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'{"AFTER" if w else "before"} f{f} {f / 30:.2f}s', fill=(255, 255, 255)); return np.asarray(im)
JOBS = [('attack_right', 'Attack', 'right', range(40), (0, -.12, .02), 1.25, 10, 1), ('attack_front', 'Attack', 'front', range(40), (0, 0, .02), 1.35, 10, 1)] + [(f'{c.lower()}_{v}', c, v, range(n), (0, -.05, .7), 1.5, 10, 0) for c, n in (('Walking', 28), ('Running', 19)) for v in ('tq', 'left', 'front', 'back')] + [('cast_front', 'Cast', 'front', range(0, 52, 2), (0, 0, 0), 1.6, 13, 1), ('fidget_front', 'Fidget', 'front', range(0, 109, 4), (0, 0, 0), 1.6, 14, 1), ('hit_tq', 'Hit', 'tq', range(20), (0, -.05, .95), 2.0, 10, 0), ('death_left', 'Death', 'left', range(0, 53, 2), (0, .5, .8), 2.6, 9, 0)]
if __name__ == '__main__':
    with get_context('fork').Pool(12) as pool:
        for name, c, v, fr, at, size, cols, ch in JOBS:
            fr = list(fr); im = pool.map(shot, [(w, c, v, f, at, size, 200, ch) for w in (0, 1) for f in fr]); n = len(fr); rows = -(-n // cols); S = np.full((rows * 2 * 202, cols * 202, 3), 30, 'u1')
            for i in range(n):
                for w in (0, 1): y, x = (i // cols * 2 + w) * 202, i % cols * 202; S[y:y + 200, x:x + 200] = im[w * n + i]
            Image.fromarray(S).save(O / f'{name}.png'); print(O / f'{name}.png', S.shape)
