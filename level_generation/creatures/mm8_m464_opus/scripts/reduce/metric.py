"""metric.py <film folder> [old]: every variant against `old` in the same frozen frame: outline overlap (IoU), mean and 99th percentile of the pixel difference inside the union of both outlines (0-255, worst channel);
`x+up` is variant x at the level above, filmed at this size: old against old+up is the pop of the switch today, new against its own or old's +up the pop then."""
import json, sys; from pathlib import Path; import numpy as np; from PIL import Image; from scipy import ndimage as nd
D = Path(sys.argv[1]); J = json.loads((D / 'info.json').read_text()); I = J['info']; BOX = 420; REF = sys.argv[2] if len(sys.argv) > 2 else 'old'
def load(i): n = J['shots'][i]; f = next(iter((D / 'shots').glob(f'{i + 1:02d}-{n}.png'))); return np.asarray(Image.open(f).convert('RGB')).astype(np.int16)
im = {(x['lod'], x['pose'], x['variant'], x['skin'], x['view']): x['shot'] for x in I}; empty = {}
for i, n in enumerate(J['shots']):
    if n.endswith('_empty'): empty[tuple(n[1:-6].split('_', 1))] = i
def mask(a, e, px):
    m = np.abs(a - e).max(-1) > 10; r = int(px * .75) + 6; z = np.zeros_like(m); z[max(0, 450 - r):450 + r, max(0, 800 - r):800 + r] = 1; m = nd.binary_closing(m & z, iterations=1); l, n = nd.label(m, np.ones((3, 3))); s = nd.sum(m, l, range(1, n + 1)); 
    if not n: return m
    h = int(px * .3); s = np.bincount(l[max(0, 450 - 2 * h):450 + 2 * h, 800 - h:800 + h].ravel(), minlength=n + 1)[1:]; near = nd.binary_dilation(l == 1 + s.argmax(), iterations=max(3, int(px * .03))); return np.isin(l, np.unique(l[near & (l > 0)]))      # the figure, and what lies right beside it (a hand cut off by a gap); not the glitter of the wet sand
CACHE = {}
def cut(i, e, px):
    if i not in CACHE: r = int(px * .75) + 8; A, E = load(i), load(e); m = mask(A, E, px); w = np.s_[max(0, 450 - r):450 + r, max(0, 800 - r):800 + r]; CACHE[i] = (A[w].copy(), m[w].copy())
    return CACHE[i]
GROUP = {}; LOST = {}
def body(i, e, px):
    """where the figure can be: what most pictures of the same level, pose and view show, plus 2 % of its size around. Specks of glitter that touch one picture's figure are left out, the same for old and new; LOST counts what each picture loses."""
    k = next((K[0], K[1], K[3], K[4]) for K, x in im.items() if x == i)
    if k not in GROUP: M = [cut(x, e, px)[1] for K, x in im.items() if (K[0], K[1], K[3], K[4]) == k]; GROUP[k] = nd.binary_dilation(np.mean(M, 0) > .5, iterations=max(4, round(px * .02)))
    A, m = cut(i, e, px); LOST[i] = int((m & ~GROUP[k]).sum()); return A, m & GROUP[k]
def compare(a, b, e, px): (A, p), (B, q) = body(a, e, px), body(b, e, px); u = p | q; d = np.abs(A - B).max(-1)[u]; return (p & q).sum() / max(u.sum(), 1), d.mean(), np.percentile(d, 99), u.sum()
if __name__ == '__main__':
    out = {}; V = [v for v in dict.fromkeys(x['variant'] for x in I)]
    for l in sorted({x['lod'] for x in I}):
        px = {(x['pose']): x['px'] for x in I if x['lod'] == l}
        for v in V:
            for ref, tag in ((REF, 'against old'), (REF + '-up', 'against level above (old)'), (v + '-up', 'against own level above')):
                if v == ref or v.endswith('-up') or (tag == 'against own level above' and v == REF): continue
                r = {}
                for (L, p, w, s, view), i in im.items():
                    j = im.get((l, p, ref, s, view))
                    if L == l and w == v and j is not None: r[p, view, s] = compare(j, i, empty[str(l), p], px[p])
                if not r: continue
                x = np.array(list(r.values())); w = min(r, key=lambda k: r[k][0]); y = max(r, key=lambda k: r[k][1]); out[f'L{l} {v} {tag}'] = x.mean(0).tolist(); print(f'L{l} {v:8s} {tag:26s} IoU {x[:, 0].mean():.4f} (worst {r[w][0]:.3f} {w[0]} {w[1]})  mean {x[:, 1].mean():5.2f} (worst {r[y][1]:.2f} {y[0]} {y[1]})  p99 {x[:, 2].mean():5.1f} (worst {x[:, 2].max():.0f})  n {len(x)}')
    w = max(LOST, key=LOST.get); print('left out as glitter: most', LOST[w], 'pixels in', J['shots'][w], '; pictures with more than 50:', sum(x > 50 for x in LOST.values()), 'of', len(LOST))
    (D / 'metric.json').write_text(json.dumps(out, indent=1))
