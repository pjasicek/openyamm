"""STOP A sheets: clay turnaround beside the masters (LOD0 and sculpt), head, hands."""
from geo import *
from PIL import Image, ImageDraw
import sys
OUT = P / 'review/stop_a'; OUT.mkdir(parents=True, exist_ok=True); CLAY = (.66, .62, .57); C = {}
lo = Mesh.load(P / 'work/lo.npz'); lv, lf, lc = lo.tris(); hs = [Mesh.load(P / f'work/hi_{x}.npz') for x in ('cloth', 'extra')] + [Mesh.load(P / 'work/skin2.npz')]; hv, hf, o = [], [], 0
for m in hs:
    for n, x in m.p.items():
        if n in ('Eye.L', 'Eye.R', 'Torso'): continue
        hv.append(x[0]); hf.append(tri(x[1]) + o); o += len(x[0])
hv, hf = np.vstack(hv), np.vstack(hf)
def img(v, f, az, el, at, size, res, wh=None, col=CLAY): return Image.fromarray((np.clip(view(v, f, col, az, el, at, size, res, wh=wh), 0, 1) * 255).astype('u1'))
def ref(p, h):
    a = Image.open(P / p).convert('RGB'); k = np.asarray(a).astype(int); bg = k[2, 2]; m = np.abs(k - bg).sum(2) > 60; y, x = np.where(m); s = 12; a = a.crop((max(x.min() - s, 0), max(y.min() - s, 0), x.max() + s, y.max() + s)); return a.resize((int(a.width * h / a.height), h), Image.LANCZOS)
def row(ims, h, pad=8, bg=(43, 47, 53)):
    W = sum(i.width for i in ims) + pad * (len(ims) + 1); o = Image.new('RGB', (W, h), bg); x = pad
    for i in ims: o.paste(i, (x, (h - i.height) // 2)); x += i.width + pad
    return o
def stack(rows): W = max(r.width for r in rows); o = Image.new('RGB', (W, sum(r.height for r in rows)), (43, 47, 53)); y = 0; [(o.paste(r, (0, sum(q.height for q in rows[:i])))) for i, r in enumerate(rows)]; return o
MA = sorted(str(p.relative_to(P)) for p in (P / 'references_hd').glob('0*.png')); print(MA)
if __name__ == '__main__':
    pick = lambda *k: next(m for m in MA if any(q in m for q in k)); H = 900; at = (0, -.03, .865); q = [('front', 0, 0), ('left', 90, 0), ('back', 180, 0), ('three', None, 6)]; r1 = [ref(pick(*{'front': ('front',), 'left': ('left',), 'back': ('back',), 'three': ('three', '3q', 'quarter')}[n]), H - 40) for n, *_ in q]
    TQ = float(sys.argv[1]) if len(sys.argv) > 1 else -35
    for tag, v, f in (('lod0', lv, lf), ('sculpt', hv, hf)): row([x for (n, az, el), m in zip(q, r1) for x in (m, img(v, f, TQ if az is None else az, el, at, 1.82, H, .62))], H).save(OUT / f'turnaround_{tag}.png')
    h = [(0, 0), (-35, 4), (90, 0)]; HM = sorted((P / 'references_head').glob('0*.png')); stack([row([ref(str(p.relative_to(P)), 700) for p in HM[:3]], 720), row([img(hv, hf, a, e, (0, -.05, 1.50), .50, 760) for a, e in h], 760), row([img(lv, lf, a, e, (0, -.05, 1.50), .50, 760) for a, e in h], 760)]).save(OUT / 'head.png')
    hd = [(150, 5), (-120, 5), (-60, 0), (15, 0)]; hn = lambda s: [n for n in lo.p if n.endswith('.L' if s > 0 else '.R') and n[:4] in ('Hand', 'Cuff', 'Slee')]
    stack([row([img(*lo.tris(hn(s))[:2], a * s, e, (.355 * s, -.03, .85), .28, 560) for a, e in hd], 560) for s in (1, -1)]).save(OUT / 'hands_rest.png')
