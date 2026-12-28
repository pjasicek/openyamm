"""far_holes.py: the head at every switch (550 / 220 / 88 px for the body), after the tier ramps, the level before against the level after: light of the whole head, and light of the holes (the darkest 15 % of the face without eyes and neck: sockets, nose, mouth, in each level its own). Front and three-quarter, jaw at rest and 23.6 degrees open; also LOD0 before the dark paint"""
import json, sys
from far_view import *
import far_view as FV
from far_face import jaw
sys.path.insert(0, str(P.parent / 'claude_shared')); from region_variants import srgb_to_linear, luminance
T = P / 'work/tmp/tiers'; T.mkdir(exist_ok=True); R = json.loads((M / 'ramps.json').read_text())['bone']
for l in '123':
    b = np.asarray(Image.open(O / f'maps/{l}_basecolor.png').convert('RGB')) / 255.; m = np.stack([np.asarray(c.resize(b.shape[1::-1], Image.BILINEAR)) for c in Image.open(O / f'maps/{l}_mask.png').split()], -1) / 255.; li = srgb_to_linear(b); y = luminance(b)
    for t in 'abc':
        o = li.copy()
        for i, r in enumerate(R['ske_' + t]): x = np.linspace(*r['range'], 16); c = np.array(r['colors']); q = np.stack([np.interp(y, x, c[:, j]) for j in range(3)], -1); o = o * (1 - m[..., i:i + 1]) + q * m[..., i:i + 1]
        Image.fromarray((enc(o).clip(0, 1) * 255 + .5).astype('u1')).save(T / f'{l}_{t}.png')
def lv(l, t):
    ms = level(l)
    if l == 0: ms[0][4], ms[1][4] = M / f'tier_ske_{t}.png', M / f'tier_ske_head_{t}.png'
    else: ms[0][4] = T / f'{l}_{t}.png'
    return ms
HL = ('Skull', 'Jaw', 'Teeth', 'Dark', 'Pad', 'Cheek', 'Eye'); PN = np.load(P / 'work/frozen/body.npz')['parts'].astype(str)
def heads(l):
    ms = level(l, True)
    for m in ms: lab = np.array(['Sword'] * len(m[1])) if m[6] is None else np.array([x.split('.')[0] for x in (PN[m[7]] if l == 0 else np.load(O / f'geo_{l}.npz')['lab'].astype(str))]); m.append(np.repeat(np.isin(lab, HL)[:, None].astype(float), 3, 1))
    return ms
AT = np.array([0, -.09, 1.47]); S = .30; bad = 0
for l, H in ((1, 550), (2, 220), (3, 88)):
    px = int(round(S * H / 1.9)); ss = 6 if l > 1 else 4
    for t in 'abc':
        o = []
        for deg in (0, 23.6):
            w = {'head': [0, 0], 'holes': [0, 0]}
            for az, el in ((0, 0), (35, 5), (-35, 5)):
                im = []; hol = []
                for k in (l - 1, l):
                    a, c = picture(*jaw(lv(k, t), deg), az, el, AT, S, px, ss, bg=(0, 0, 0)); d, _ = picture(*jaw(heads(k), deg), az, el, AT, S, px, ss, bg=(0, 0, 0)); im.append(a); hol.append(d.max(2))
                face = np.zeros((px, px), bool); face[int(px * .36):int(px * .82), int(px * .2):int(px * .8)] = 1
                for i in (0, 1): a = im[i]; eye = a[..., 0] / np.maximum(a[..., 1], 1e-3) > 4.5; f = face & ~eye & (hol[i] > .2); v = np.sort(a[f] @ [.2126, .7152, .0722]); n = max(int(len(v) * .15), 1); w['head'][i] += v.mean(); w['holes'][i] += v[:n].mean()
            o.append(f'jaw {deg:4.1f}: ' + ', '.join(f'{n} {(b / a - 1) * 100:+.0f} %' for n, (a, b) in w.items()))
        print(f'LOD{l - 1} -> LOD{l} tier {t.upper()} at {H} px | ' + ' | '.join(o), flush=True)
