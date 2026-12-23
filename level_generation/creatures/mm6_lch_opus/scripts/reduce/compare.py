"""compare.py <project> <tag old> <tag new> [--levels ..] [--sheet name] [--poses ..] [--rows N] [--kind s|m] : numbers of two bench runs (per level: mean and 99th-percentile pixel difference inside the
union outline, 0-255, mean of the channels; outline overlap IoU) and sheets old | new at the shown size and enlarged three times -> work/reduce/sheets/<name>_L<level>.png"""
import argparse, json, math, functools; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
p = argparse.ArgumentParser(); p.add_argument('project', type=Path); p.add_argument('old'); p.add_argument('new'); p.add_argument('--levels', default='3,2,1,0'); p.add_argument('--sheet'); p.add_argument('--poses'); p.add_argument('--views', default='front,side,back'); p.add_argument('--kind', default='s'); p.add_argument('--zoom', type=int, default=3); p.add_argument('--pop', action='store_true', help='per run: level L against level L-1 at the same distance'); p.add_argument('--quiet', action='store_true'); p.add_argument('--cross', action='store_true', help='level L of the new run against level L-1 of the old run (that level stays)'); a = p.parse_args()
W = a.project.resolve() / 'work/reduce'; O, N = W / 'bench' / a.old, W / 'bench' / a.new; px = {0: 900, 1: 550, 2: 220, 3: 88}; C = json.loads((W / 'bench.json').read_text()); poses = a.poses.split(',') if a.poses else list(C['actors']); 
@functools.lru_cache(400)
def im(f): i = Image.open(f); w, h = i.size; return np.asarray(i.crop((w // 2 - 450, 0, w // 2 + 450, h)).convert('RGB')).astype(np.int32)
def crop(x, half, up=0): h, w = x.shape[:2]; return x[max(0, h // 2 - half):h // 2 + half, max(0, w // 2 - half):w // 2 + half]
def outline(x, bg):      # not the background and not the soft blob shadow at the feet (the background times .45 to 1)
    k = (x * bg).sum(2) / np.maximum((bg * bg).sum(2), 1); return (np.abs(x - bg).max(2) > 5) & ~((np.abs(x - k[..., None] * bg).max(2) < 5) & (k > .4))
def one(L, q, v, O=O, N=N, k1='m', k2='m'):
    half = min(450, int(px[L] * (1.5 if q == 'dead' and L else 1) * .62)); r = {}
    m = {t: outline(crop(im(D / f'{K}_{L}_{q}_{v}.png'), half), crop(im(D / f"bg_{L}_{q.split('-')[0]}.png"), half)) for t, D, K in (('o', O, k1), ('n', N, k2))}; mo, mn = crop(im(O / f'{k1}_{L}_{q}_{v}.png'), half), crop(im(N / f'{k2}_{L}_{q}_{v}.png'), half); U = m['o'] | m['n']; I = m['o'] & m['n']; d = np.abs(mo - mn).mean(2)
    return dict(mean=d[U].mean(), p99=np.percentile(d[U], 99), iou=I.sum() / U.sum(), inside=d[I].mean(), gone=int((m['o'] & ~m['n']).sum()), new=int((m['n'] & ~m['o']).sum()), area=int(m['o'].sum())), half
if a.cross:
    for L in map(int, a.levels.split(',')):
        R = [one(L, q, v, O, N, 'u', 'm')[0] for q in poses for v in a.views.split(',') if (O / f'u_{L}_{q}_{v}.png').exists() and (N / f'm_{L}_{q}_{v}.png').exists()]; print(f"switch old L{L - 1} -> {N.name} L{L}: mean {np.mean([r['mean'] for r in R]):.2f} p99 {np.mean([r['p99'] for r in R]):.1f} IoU {np.mean([r['iou'] for r in R]):.4f} ({len(R)})")
    raise SystemExit
if a.pop:
    for L in map(int, a.levels.split(',')):
        for D in (O, N):
            R = [one(L, q, v, D, D, 'u', 'm')[0] for q in poses for v in a.views.split(',') if (D / f'u_{L}_{q}_{v}.png').exists() and (D / f'm_{L}_{q}_{v}.png').exists()]
            if R: print(f"switch L{L - 1}->L{L} {D.name}: mean {np.mean([r['mean'] for r in R]):.2f} p99 {np.mean([r['p99'] for r in R]):.1f} IoU {np.mean([r['iou'] for r in R]):.4f}")
    raise SystemExit
out = {}
for L in map(int, a.levels.split(',')):
    R = []
    for q in poses:
        for v in a.views.split(','):
            if (N / f'm_{L}_{q}_{v}.png').exists() and (O / f'm_{L}_{q}_{v}.png').exists(): R.append((q, v))
    with ThreadPoolExecutor(4) as E: R = [(q, v, *r) for (q, v), r in zip(R, E.map(one, [L] * len(R), *zip(*R)))] if R else []
    if not R: continue
    k = {x: float(np.mean([r[2][x] for r in R])) for x in ('mean', 'p99', 'iou', 'inside')}; w = max(R, key=lambda r: r[2]['mean']); wi = min(R, key=lambda r: r[2]['iou']); out[L] = k
    print(f"L{L} {a.old} -> {a.new}: mean {k['mean']:.2f}  p99 {k['p99']:.1f}  IoU {k['iou']:.4f}  inside {k['inside']:.2f} | worst mean {w[2]['mean']:.2f} {w[0]} {w[1]}, worst IoU {wi[2]['iou']:.3f} {wi[0]} {wi[1]} | {len(R)} pictures")
    if a.sheet:
        z = a.zoom if L > 1 else 1; cells = []
        for q, v, r, half in R:
            A, B = (Image.fromarray(crop(im(D / f'{a.kind}_{L}_{q}_{v}.png'), half).astype('u1')) for D in (O, N)); A, B = ((i.crop((int(i.width * .2), 0, int(i.width * .8), i.height)) if q[:4] in ('stan', 'walk') else i.crop((0, int(i.height * .25), i.width, int(i.height * .75))) if q == 'dead' else i) for i in (A, B)); w0 = A.width; h0 = A.height; c = Image.new('RGB', ((w0 * z) * 2 + (w0 * 2 if z > 1 else 0) + 6, h0 * z + 16), (24, 24, 24)); x = 0
            if z > 1: c.paste(A, (0, 16)); c.paste(B, (w0, 16)); x = 2 * w0 + 2
            c.paste(A.resize((w0 * z, h0 * z), Image.LANCZOS), (x, 16)); c.paste(B.resize((w0 * z, h0 * z), Image.LANCZOS), (x + w0 * z + 2, 16)); ImageDraw.Draw(c).text((3, 2), f"L{L} {q} {v}: old | new   mean {r['mean']:.1f} IoU {r['iou']:.3f}", fill=(255, 255, 255)); cells.append(c)
        n = len(a.views.split(',')); rows = [cells[i:i + n] for i in range(0, len(cells), n)] if L > 1 else [cells[i:i + 2] for i in range(0, len(cells), 2)]; hs = [max(c.height for c in r) for r in rows]; S = Image.new('RGB', (max(sum(c.width + 4 for c in r) for r in rows), sum(hs) + 4 * len(hs))); y = 0
        for r, h in zip(rows, hs):
            x = 0
            for c in r: S.paste(c, (x, y)); x += c.width + 4
            y += h + 4
        (W / 'sheets').mkdir(exist_ok=True); f = W / 'sheets' / f'{a.sheet}_L{L}.png'; S.save(f); print(f, S.size)
(W / 'bench' / f'{a.old}__{a.new}.json').write_text(json.dumps(out))
