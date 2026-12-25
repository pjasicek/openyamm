"""The pictures for STOP A2 -> review/stopA2/: turnaround beside sprite and master, head, cape in Walking / Hit / Death, walk beside the native frames. boards2.py [turn head cape walk]"""
import sys
W2 = sys.argv[1:] or ['turn', 'head', 'cape', 'walk']; sys.argv[1:] = ['none']
from boards import *
O = P / 'review/stopA2'; O.mkdir(parents=True, exist_ok=True); NAT = P.parent / 'mm7_m294/native'; BG = (62, 68, 76)
def native(n, H, W, k):
    """one native frame, pixels kept hard, feet on the same line; k: output pixels per native pixel"""
    im = Image.open(NAT / f'm294{n}.png').convert('RGBA'); a = np.asarray(im); m = a[..., 3] > 0
    y = np.nonzero(m.any(1))[0]; x = np.nonzero(m.any(0))[0]; im = im.crop((int(x[0]), int(y[0]), int(x[-1]) + 1, int(y[-1]) + 1)); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (W, H), BG); o.paste(im, ((W - im.width) // 2, H - round(.03 * H) - im.height), im); return o
def nath(n): a = np.asarray(Image.open(NAT / f'm294{n}.png').convert('RGBA'))[..., 3] > 0; y = np.nonzero(a.any(1))[0]; return y[-1] + 1 - y[0]
def shot(X, a, at, S, H, W, pt=PAINT, el=0): return u8(view(X, F, col, a, el, at, S, H, wh=W / H, cull=True, paint=pt, rest=r.V if pt else None, light=LIGHT))
ht = r.V[:, 2].max(); X0 = fig('Standing', 0)
if 'turn' in W2:
    H, W = 1100, 700; S = 1.80; k = ht / S * H / nath('sa0'); rows = [[lab(native(f'sa{v}', H, W, k), f'native sa{v}') for v in (0, 1, 2, 4)]]; row = []
    for f in ('01_front', '00_three_quarter', '04_right', '02_back'):
        im, b = master(C / f'references_hd/{f}.png'); q = ht * H / S / (b[3] - b[1]); im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS); o = Image.new('RGB', (W, H), im.getpixel((3, 3))); o.paste(im, (W // 2 - round((b[0] + b[2]) / 2 * q), H - round(.03 * H) - round(b[3] * q))); row.append(lab(o, 'master ' + f[3:]))
    rows.append(row)
    for pt, t in ((PAINT, 'Standing, game mesh, preview colours'), (None, 'Standing, flat clay')): rows.append([lab(shot(X0, a, (0, .06 * (a == -90), S * .47), S, H, W, pt), t) for a in (0, -35, -90, 180)])
    Image.fromarray(np.concatenate([np.concatenate(q, 1) for q in rows])).save(O / '1_turnaround.png')
if 'head' in W2:
    R = 860; rows = [np.concatenate([lab(Image.open(P / f'references_head/{f}.png').convert('RGB').resize((R, R), Image.LANCZOS), 'master ' + f) for f in ('front', 'tq', 'left')], 1)]
    for pt, t in ((PAINT, 'game mesh LOD0, preview colours'), (None, 'flat clay')): rows.append(np.concatenate([lab(u8(portrait(r.V, F, col[F[:, 0]], a, 0, (0, -.02 if a != 90 else .0, 1.555), .34, R, paint=pt)), t) for a in (0, -38, 90)], 1))
    Image.fromarray(np.concatenate(rows)).save(O / '2_head.png')
if 'cape' in W2:
    for i, (c, fr, S) in enumerate((('Walking', None, 1.95), ('Hit', None, 1.95), ('Death', (6, 12, 18, -1), 2.5))):
        n = len(d[c + '|R']); fr = fr or [round(x) for x in np.linspace(0, n - 1, 5)[:4]] if c != 'Hit' else (3, 6, 9, 13); rows = []
        for a in (-90, 180): rows.append(np.concatenate([lab(shot(fig(c, f % n), a, (d[c + '|p'][f % n, 0, 0] * (a == 180), .10 + d[c + '|p'][f % n, 0, 1] * (a == -90), S * .47), S, 760, 760), f'{c} frame {f % n} of {n - 1}, {"her right side" if a == -90 else "back"}') for f in fr], 1))
        Image.fromarray(np.concatenate(rows)).save(O / f'{3 + i}_cape_{c.lower()}.png')
if 'walk' in W2:
    H, W, S = 760, 620, 1.95; n = len(d['Walking|R']) - 1; k = ht / S * H / nath('sa2'); Nf = 'abcdef'; rows = [np.concatenate([lab(native(f'w{q}2', H, W, k), f'native w{q}2') for q in Nf], 1)]; ph = float([x[3:] for x in W2 if x.startswith('ph=')][0]) if any(x.startswith('ph=') for x in W2) else .25
    for a, t in ((-90, 'side'), (-35, 'three-quarter')): rows.append(np.concatenate([lab(shot(fig('Walking', f), a, (0, .10, S * .47), S, H, W), f'Walking {t}, frame {f} of {n}') for f in [round((i / 8 + ph) * n) % n for i in range(6)]], 1))
    rows.insert(2, np.concatenate([lab(native(f'w{q}1', H, W, k), f'native w{q}1') for q in Nf], 1)); Image.fromarray(np.concatenate(rows)).save(O / '6_walk_vs_native.png')
print('BOARDS2', W2)
