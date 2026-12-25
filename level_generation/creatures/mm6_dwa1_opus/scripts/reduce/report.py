"""report.py <new tag> <arm tag>: sheets for the lead -> review/reduce/. LOD<n>.png: old | new, enlarged, with the same pair at the size the game shows under it; LOD<n>_tiers.png; LOD<n>_arm.png: the repaired right arm; switches.png: both levels at every switch, old and new"""
import sys; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[2]; D = P / 'work/reduce/film'; O = P / 'review/reduce'; O.mkdir(parents=True, exist_ok=True); new, arm = sys.argv[1:3]; TIE = {'bf', 'bb', 'cf', 'cb'}
def pic(t, v, px, l): return Image.open(D / t / f'{v}_{px}_L{l}.png').convert('RGB')
def box(items):
    m = None
    for t, v, px, l in items:
        x = np.asarray(Image.open(D / t / f'{v}_{px}_L{l}_m.png').convert('RGB')).astype(int); z = x.reshape(-1, 3); z = z[z.max(1) > 0]; bg = np.median(np.r_[z[:3000], z[-3000:]], 0); n = (np.abs(x - bg).max(2) > 12) & (x.max(2) > 0); m = n if m is None else m | n
    c = m.shape[1] // 2; w = int(px * .55); m[:, :max(c - w, 0)] = 0; m[:, c + w:] = 0; e = np.argwhere(m); a = np.maximum(e.min(0) - 3, 0); b = e.max(0) + 4; return a[1], a[0], b[1], b[0]
def sheet(rows, k, out, small=True, W=2300):
    T = []
    for items, name in rows:
        b = box(items); Q = [pic(*i).crop(b) for i in items]; w, h = Q[0].size; s = 26 + int(h * k) + (h + 6 if small else 0); r = Image.new('RGB', (len(Q) * (int(w * k) + 6), s), (28, 28, 32)); d = ImageDraw.Draw(r)
        for i, (q, it) in enumerate(zip(Q, items)): x = i * (int(w * k) + 6); d.text((x + 2, 2), name[i], fill='white'); r.paste(q.resize((int(w * k), int(h * k)), Image.NEAREST if k > 2.5 else Image.LANCZOS), (x, 20)); small and r.paste(q, (x, 24 + int(h * k)))
        T.append(r)
    x = y = hh = 0; pl = []
    for r in T:
        if x and x + r.width > W: x = 0; y += hh + 8; hh = 0
        pl.append((r, x, y)); x += r.width + 16; hh = max(hh, r.height)
    o = Image.new('RGB', (max(p[1] + p[0].width for p in pl), y + hh), (14, 14, 16)); [o.paste(*((r, (x, y)))) for r, x, y in pl]; o.save(out); print(out, o.size)
NAME = dict(sf='front', ss='side', sb='back', rf='run', rs='run side', up='lift .40 s', ht='blow .633 s', hs='blow side', dh='fall', wk='walk', bf='B', bb='B back', cf='C', cb='C back')
for l, px, k in ((1, 550, 1.4), (2, 220, 3), (3, 88, 6)):
    sheet([([('old', v, px, l), (new, v, px, l)], [f'{NAME[v]}: old LOD{l}', f'new LOD{l}']) for v in ('sf', 'ss', 'sb', 'up', 'hs', 'rf', 'dh')], k, O / f'LOD{l}.png')
    sheet([([('old', v, px, l), (new, v, px, l)], [f'tier {NAME[v]}: old LOD{l}', f'new LOD{l}']) for v in ('bf', 'bb', 'cf', 'cb')], k, O / f'LOD{l}_tiers.png')
    sheet([([('old_arm', f'a{i}{x}', px, l), (arm, f'a{i}{x}', px, l)], [f'Attack {i / 30:.3f} s {dict(s="side", f="front")[x]}: old', 'new']) for x in 'sf' for i in range(16, 22)], {1: .8, 2: 2, 3: 4}[l], O / f'LOD{l}_arm.png', False, 2700)
sheet([([('old', v, px, a), ('old', v, px, a + 1), (new, v, px, a), (new, v, px, a + 1)], [f'{px} px old LOD{a}', f'old LOD{a + 1}', f'new LOD{a}', f'new LOD{a + 1}']) for px, a, vs in ((550, 0, ('sf',)), (220, 1, ('sf', 'hs')), (88, 2, ('sf', 'ss', 'hs', 'sb'))) for v in vs], 1.6, O / 'switches.png', False, 2300)
