"""Clay boards -> review/stopB: boards.py [shape head hands joints blow paths audition holes]"""
import sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
from posed import *
from nb import load as part_, Tree
O = P / 'review/stopB'; O.mkdir(parents=True, exist_ok=True); c = np.load(P / 'work/clips.npz'); D_ = shot.DIR; D_['side'] = D_['right']; pil = lambda a: a if isinstance(a, Image.Image) else Image.fromarray(np.asarray(a))
def draw_(v, d, h, F=FC, m=MATS, **k): return pil(shot.small(shot.view([(v, F, m)], D_[d] if isinstance(d, str) else d, h=2 * h, ao=k.pop('ao', 5), **k)))
def at(n, f): return skin(c[n + '|R'][f:f + 1], c[n + '|p'][f:f + 1])[0]
def label(i, t): ImageDraw.Draw(i).text((6, 4), t, fill=(255, 255, 0)); return i
def table(rows, out, pad=6):
    H = [max(i.height for i in r) for r in rows]; w = max(sum(i.width + pad for i in r) for r in rows); b = Image.new('RGB', (w, sum(H) + pad * len(H)), (70, 70, 70)); y = 0
    for r, h in zip(rows, H):
        x = 0
        for i in r: b.paste(i, (x, y)); x += i.width + pad
        y += h + pad
    b.save(O / out); print(O / out, b.size, flush=True)
def sprite(k, h, t='a'): a = Image.open(P / f'review/lead_native/raw/m254sa{k}_{t}.png').convert('RGBA'); return a.crop(a.getbbox())
BOX = (-.62, .62, -.06, 1.81); VW = [('front', '0'), ('q', '1'), ('side', '2'), ('qb', '3'), ('back', '4')]
def shape():
    from oldmodel import Old
    h = 700; px = h / 1.87; det = [(lambda p: (p.v, p.f, p.m))(part_(f.stem)) for f in sorted((P / 'work/parts').glob('*.npz'))]; S = at('Standing', 0); S[:, :2] -= c['Standing|p'][0, 0, :2]; o = Old(); ov = o.at('Standing', 0.); ov[:, :2] -= (ov.max(0) + ov.min(0))[:2] / 2; rows = [[], [], [], []]
    for d, k in VW:
        a = sprite(k, h); s = 1.70 * px / a.height; a = a.resize((round(a.width * s), round(a.height * s)), 0); w = round(1.24 * px); i = Image.new('RGB', (w, h), (104, 104, 104)); i.paste(a, ((w - a.width) // 2, h - round(.06 * px) - a.height), a); rows[0].append(label(i, 'sprite')); rows[1].append(label(pil(shot.small(shot.view(det, D_[d], h=2 * h, box=BOX, ao=5))), 'detailed mesh, rest pose')); rows[2].append(label(draw_(S, d, h, box=BOX), 'game mesh, Standing')); rows[3].append(label(draw_(ov, d, h, o.F, 'gold', box=BOX), 'installed model, Standing'))
    table(rows, '1_shape.png')
def head():
    h = 520; det = [(lambda p: (p.v, p.f, p.m))(part_(f.stem)) for f in sorted((P / 'work/parts').glob('*.npz'))]; kw = dict(center=(0, -.03, 1.52), wide=.60); vs = ('front', 'q', 'side', 'left', 'back', 'qb', 'top'); r1 = [label(pil(shot.small(shot.view(det, D_[d], h=2 * h, ao=6, **kw))), 'detailed') for d in vs]; r2 = [label(draw_(pose('rest'), d, h, **kw), 'game mesh') for d in vs]; r3 = []
    for k in '01234': a = sprite(k, 1); a = a.crop((0, 0, a.width, round(a.height * .34))); a = a.resize((round(a.width * h / a.height), h), 0); i = Image.new('RGB', a.size, (104, 104, 104)); i.paste(a, (0, 0), a); r3.append(label(i, 'sprite'))
    r4 = []
    for n in ('01_front', '00_three_quarter', '04_right', '02_back'): a = Image.open(P.parent / f'mm7_m254_claude/references_hd/{n}.png').convert('RGB'); w = a.width; a = a.crop((round(w * .27), round(a.height * .08), round(w * .73), round(a.height * .34))); r4.append(label(a.resize((round(a.width * h / a.height), h)), 'master'))
    table([r1, r2, r3, r4], '2_head.png')
def hands():
    R0 = BR[None]; F = json.loads((P / 'scripts/fist.json').read_text()) if (P / 'scripts/fist.json').exists() else None; rows = []
    for nm, closed in (('open', 0), ('fist', 1)):
        for s in 'LR':
            R = BR[None].copy()
            if closed: fingers(R, s, np.array(F['hinge'], float), np.array(F['base'], float) if s == 'L' else np.array(F['base'], float) * [1, -1, -1])
            if 0: f0 = c['Attack|R'][16:17]; hh = ix['B_R_Hand']; [R.__setitem__((0, j), R[0, hh] @ f0[0, hh].T @ f0[0, j]) for j in range(NJ) if 'B_R_Finger' in NM[j]]
            rolls(R); halves(R); v = skin(R, fk(R, Bp[:1]))[0]; hh = ix[f'B_{s}_Hand']; H = BR[hh]; q = Bp[hh] - H[:, 0] * .075; sel = np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Hand.' + s, 'Bracer.' + s)]); m = sel[FC].all(1); rows.append([label(draw_(v, d, 380, FC[m], MATS[m], up=H[:, 0], center=q, wide=.27), f'{nm} {s}') for d in (H[:, 2], -H[:, 2], H[:, 1], -H[:, 1])])
    sel = np.isin(part, [i for i, n in enumerate(PARTS) if n in ('Foot.L', 'Anklet.L', 'Shin.L')]); m = sel[FC].all(1); q = Bp[ix['B_L_Foot']] + [0.02, -.07, .02]; rows.append([label(draw_(pose('rest'), d, 380, FC[m], MATS[m], center=q, wide=.42), 'foot') for d in ('front', 'left', 'back', 'top')]); table(rows, '3_hands_feet.png')
def joints():
    L = [('up', 'front', 'L', 'UpperArm'), ('up', 'qb', 'L', 'UpperArm'), ('side', 'front', 'L', 'UpperArm'), ('side', 'back', 'R', 'UpperArm'), ('up', 'q', 'R', 'Forearm'), ('side', 'front', 'R', 'Forearm'), ('fwd', 'q', 'R', 'Forearm'), ('fwd', 'left', 'L', 'UpperArm'), ('squat', 'left', 'L', 'Calf'), ('squat', 'qb', 'L', 'Calf'), ('kick', 'left', 'L', 'Thigh'), ('squat', 'q', 'L', 'Thigh')]; out = []
    def one(a):
        n, d, s, j = a; R = pose(n); q = np.array([0, 0, 1.2]); i = ix[f'B_{s}_{j}']; o = np.argsort(-W[:, i])[:30]; q = R[W[:, i] > .9].mean(0) if (W[:, i] > .9).any() else R[o].mean(0); return label(draw_(R, d, 430, center=q, wide=.55), f'{n}: {j} {s}, {d}')
    with ThreadPoolExecutor(3) as ex: out = list(ex.map(one, L))
    table([out[:6], out[6:]], '5_joints.png')
def blow():
    cam = dict(box=(-.62, .62, -.06, 2.12)); fr_ = list(range(12, 36)); 
    def one(f): v = at('Attack', f); return label(draw_(v, 'front', 400, **cam), f'f{f} {f / 30:.2f}s' + ('  HIT' if f == 24 else ''))
    with ThreadPoolExecutor(3) as ex: im = list(ex.map(one, fr_))
    table([im[i:i + 8] for i in range(0, 24, 8)], '4_attack_blow_from_victim.png')
def paths():
    X = skin(c['Attack|R'], c['Attack|p']); n = len(X); h = 900; out = []; box = (-1.0, 1.0, -.1, 2.1); px = h / 2.2
    for d, f, ab in (('front', 24, lambda q: (q[0], q[2])), ('side', 24, lambda q: (-q[1], q[2])), ('top', 24, None)):
        kw = dict(box=box) if d != 'top' else dict(box=(-1.0, 1.0, -1.1, 1.1)); i = draw_(X[f], d, h, **kw); dr = ImageDraw.Draw(i)
        def scr(q):
            if d == 'front': x, y = q[0], q[2]
            elif d == 'side': x, y = -q[1], q[2]
            else: x, y = q[0], q[1]
            return (x - kw['box'][0]) * px, h - (y - kw['box'][2]) * px
        for s, col in (('L', (255, 200, 0)), ('R', (255, 60, 60))):
            m = X[:, isp('Hand.' + s)].mean(1); pts = [scr(q) for q in m]; dr.line(pts, fill=col, width=3)
            for k, q in enumerate(pts):
                r = 3 if k != 24 else 8; dr.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=col)
                if k in (0, 6, 12, 18, 21, 24, 27, 30, 40): dr.text((q[0] + 9, q[1] - 6), str(k), fill=(0, 0, 0))
        out.append(label(i, f'{d}: path of both fists, dots = frames, big = hit (f24, .80 s); yellow his left, red his right'))
    table([out], '4_attack_paths.png')
def audition():
    from oldmodel import Old
    a = np.load(P / 'work/tmp/aud.npz'); o = Old(); rows = []
    for d in ('front', 'q', 'side'):
        for nm in ('installed', 'AttackA', 'AttackB', 'AttackC', 'Attack'):
            T = o.len['Attack'] if nm == 'installed' else (len((c if nm == 'Attack' else a)[nm + '|R']) - 1) / 30; r = []
            for t in np.linspace(.08, .92, 8) * T:
                if nm == 'installed': v = o.at('Attack', t); i = draw_(v, d, 330, o.F, 'gold', box=(-1., 1., -.06, 2.2), ao=3)
                else: q = c if nm == 'Attack' else a; f = round(t * 30); v = skin(q[nm + '|R'][f:f + 1], q[nm + '|p'][f:f + 1])[0]; i = draw_(v, d, 330, box=(-1., 1., -.06, 2.2), ao=3)
                r.append(label(i, f'{dict(AttackA="donor 1", AttackB="donor 2", AttackC="donor 3", Attack="CHOSEN, reworked").get(nm, nm)} {t:.2f}s'))
            rows.append(r)
    table(rows, '6_attack_audition.png')
def holes():
    """back faces magenta: whatever shines violet is an open place one can look into"""
    os_cull = shot.CULL; shot.CULL = False; L = [('Standing', 0, 'low'), ('Standing', 0, 'top'), ('Walk2', 10, 'low'), ('Attack', 16, 'front'), ('Attack', 16, 'low'), ('Attack', 24, 'qb'), ('Attack', 30, 'back'), ('Death', 56, 'top')]; r = [label(draw_(at(n, min(f, len(c[n + '|R']) - 1)), d, 480, center=at(n, min(f, len(c[n + '|R']) - 1)).mean(0), wide=1.9), f'{n} f{f} {d}') for n, f, d in L]; shot.CULL = os_cull; table([r[:4], r[4:]], '7_openings_magenta.png')
if __name__ == '__main__':
    for n in sys.argv[1:] or ['shape', 'head', 'hands', 'joints', 'blow', 'paths', 'audition', 'holes']: globals()[n]()
