"""Pictures of STOP A -> review/stopA: stopa.py [form head hands clips blow donors]. Everything from work/rig.npz and work/clips.npz, the installed model from its GLB."""
import sys, json
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from posed import *
sys.path.insert(0, str(P.parent / 'opus_wave/motion_trace')); import fk as FK
O = P / 'review/stopA'; O.mkdir(exist_ok=True); C = dict(np.load(P / 'work/clips.npz')); CM = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]]); FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
def text(a, s, xy=(6, 4)): i = Image.fromarray(a); ImageDraw.Draw(i).text(xy, s, fill=(255, 255, 255), font=FONT, stroke_width=2, stroke_fill=(0, 0, 0)); return np.asarray(i).copy()
_old = {}
def old(clip, t):
    """the installed model with its sword at a time of a clip, in our axes"""
    A = Path('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models')
    if not _old: _old['g'], _old['s'] = FK.G('', str(A / 'mm8_ratman.glb')), FK.G('', str(A / 'mm8_ratman_sword.glb'))
    q = _old['g']; T, Wd = q.world(clip); f = int(np.abs(T - t).argmin()); sk = q.j['skins'][0]; ib = q.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); M = np.stack([Wd[q.n[k]['name']][f] @ ib[i] for i, k in enumerate(sk['joints'])]); vs, fs, o = [], [], 0; out = []
    for x in q.n:
        if 'mesh' in x and 'skin' in x:
            for p in q.j['meshes'][x['mesh']]['primitives']:
                a = p['attributes']; v = q.acc(a['POSITION']).astype(float); J = q.acc(a['JOINTS_0']).astype(int); w = q.acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True); y = np.einsum('vk,vkij,vj->vi', w, M[J], np.c_[v, np.ones(len(v))])[:, :3]; out.append((y @ CM.T, q.acc(p['indices']).reshape(-1, 3).astype(int), 'fur'))
            break
    s = _old['s']; B = Wd['Sword'][f]
    for m in s.j['meshes'][:1]:
        for p in m['primitives']: v = s.acc(p['attributes']['POSITION']).astype(float); out.append(((v @ B[:3, :3].T + B[:3, 3]) @ CM.T, s.acc(p['indices']).reshape(-1, 3).astype(int), 'blade'))
    return out
def shot_(a): ms, kw = a; k = dict(kw); d = k.pop('d'); k['h'] *= 2; return shot.small(shot.view(ms, d, **k))
def many(jobs):
    with Pool(6) as q: return q.map(shot_, jobs, 1)
st = lambda n, f=0: (C[n + '|R'][f], C[n + '|p'][f])
def form():
    B_ = (-.72, .72, -.03, 1.62); h = 700; R, p = st('Standing'); lo, hi, ol = meshes(R, p), detailed(R, p), old('Standing', 0.); im = many([(m, dict(d=around(q), box=B_, h=h, plain=pl)) for m, pl in ((ol, True), (lo, True), (hi, True), (lo, False)) for q in SPR]); sp = [crop(i, *B_, h) for i in range(5)]
    for i, s in enumerate(('native sprite', 'installed model', 'rebuild, game mesh', 'rebuild, detailed mesh', 'rebuild, game mesh, clay colours')): (sp if i == 0 else im)[max(0, i - 1) * 5] = text((sp if i == 0 else im)[max(0, i - 1) * 5], s)
    shot.save(shot.vcat([shot.hcat(sp)] + [shot.hcat(im[k:k + 5]) for k in (0, 5)]), O / '01_form_game.png'); shot.save(shot.vcat([shot.hcat(sp)] + [shot.hcat(im[k:k + 5]) for k in (10, 15)]), O / '02_form_detailed.png')
def head():
    R, p = st('Standing'); c = p[ix['B_Head']] + [0, -.13, .02]; D = [(0, -1, 0), (-.7, -.72, .1), (-1, 0, 0), (1, 0, 0), (0, 1, .35), (0, -.25, 1)]; im = many([(m, dict(d=d, center=c, wide=.62, h=620)) for m in (detailed(R, p), meshes(R, p)) for d in D]); im[0], im[6] = text(im[0], 'detailed mesh'), text(im[6], 'game mesh')
    shot.save(shot.vcat([shot.hcat(im[:3]), shot.hcat(im[3:6])]), O / '03_head_detailed.png'); shot.save(shot.vcat([shot.hcat(im[6:9]), shot.hcat(im[9:])]), O / '04_head_game.png')
    ol = old('Standing', 0.); z = FK; Wd = _old['g'].world('Standing')[1]['B_Head'][0][:3, 3] @ CM.T; a = many([(ol, dict(d=d, center=Wd + [0, -.10, .03], wide=.62, h=460)) for d in D[:4]]); nat = [np.asarray(Image.fromarray(crop(v, p_[0] - .31, p_[0] + .31, c[2] - .31, c[2] + .31, 460))) for v, p_ in ((0, (0,)), (1, (-.30,)), (2, (.36,)))]; shot.save(shot.vcat([shot.hcat([text(nat[0], 'native')] + nat[1:]), shot.hcat([text(a[0], 'installed')] + a[1:]), shot.hcat([np.asarray(Image.fromarray(i).resize((460, 460))) for i in im[:4]])]), O / '05_head_compare.png')
def hands():
    R, p = st('Standing'); m = detailed(R, p); g_ = p[ix['B_R_Hand']] * .5 + p[ix['Sword']] * .5; l = p[ix['B_L_Hand']] + [0, 0, -.07]; J = []
    J += [(m, dict(d=d, center=g_, wide=.34, h=560)) for d in ((0, -1, 0), (-1, 0, .1), (.8, .5, .2), (0, -.2, 1))] + [(m, dict(d=d, center=l, wide=.40, h=560)) for d in ((0, -1, 0), (1, 0, 0), (-.9, .2, 0), (0, 1, .1))]
    for s, d in (('L', (.35, -1, .5)), ('L', (1, -.2, .15)), ('R', (-.35, -1, .5)), ('R', (-1, -.1, .15))): J.append((m, dict(d=d, center=p[ix[f'B_{s}_Foot']] * .5 + p[ix[f'B_{s}_Toe0']] * .5 + [0, 0, .05], wide=.46, h=560)))
    im = many(J); shot.save(shot.vcat([shot.hcat(im[k:k + 4]) for k in (0, 4, 8)]), O / '06_hands_feet.png')
def strip(n, name, aud=False):
    N = len(C[n + '|R']); fs = np.linspace(0, N - 1, 16).round().astype(int) if n != 'Dead' else np.array([0]); h = 330; b = (-1.15, 1.15, -.06, 1.85) if n not in ('Death', 'Dead') else (-1.5, 1.5, -.06, 1.75); J = [(meshes(*st(n, f)), dict(d=around(a), box=b, h=h, ao=6)) for a in (20, -90) for f in fs]; im = many(J); k = len(fs); im = [text(x, f'f{fs[i % k]} {fs[i % k] / 30:.2f}s') for i, x in enumerate(im)]
    shot.save(shot.vcat([shot.hcat(im[i:i + 8], 4) for i in range(0, len(im), 8)]), O / f'{name}_{n}.png')
def paths(im, pts, d, box, w, h, col, mark=None):
    f_ = -unit(np.array(d, float)); r_ = unit(np.cross(f_, (0, 0, 1) if abs(d[2]) < .95 else (0, 1, 0))); u_ = np.cross(r_, f_); x = (pts @ r_ - box[0]) / (box[1] - box[0]) * w; y = (box[3] - pts @ u_) / (box[3] - box[2]) * h; i = Image.fromarray(im); dr = ImageDraw.Draw(i); dr.line(list(map(tuple, np.c_[x, y])), fill=col, width=3)
    for a, b in zip(x, y): dr.ellipse((a - 3, b - 3, a + 3, b + 3), fill=col)
    if mark is not None: a, b = x[mark], y[mark]; dr.ellipse((a - 9, b - 9, a + 9, b + 9), outline=(255, 255, 0), width=4)
    return np.asarray(i).copy()
def blow(n='Attack', imp=.80, name='20_blow', a0=.40, a1=1.10):
    R, p = C[n + '|R'], C[n + '|p']; j = ix['Sword']; tip = p[:, j] + R[:, j] @ [0, SW[0].lv[:, 1].max(), 0]; hr, hl = p[:, ix['B_R_Hand']], p[:, ix['B_L_Hand']]; f0, f1 = round(a0 * 30), round(a1 * 30); hit = round(imp * 30); b = (-1.3, 1.3, -.05, 1.95); h = 420; J = [(meshes(R[f], p[f]), dict(d=(0, -1, .08), box=b, h=h, ao=6)) for f in range(f0, f1 + 1)]; im = many(J); w = im[0].shape[1]
    im = [text(paths(paths(x, tip[f0:f0 + i + 1], (0, -1, .08), b, w, h, (255, 60, 60)), hr[f0:f0 + i + 1], (0, -1, .08), b, w, h, (60, 200, 255)), f'f{f0 + i} {(f0 + i) / 30:.2f}s' + (' HIT' if f0 + i == hit else '')) for i, x in enumerate(im)]; shot.save(shot.vcat([shot.hcat(im[i:i + 6], 4) for i in range(0, len(im), 6)]), O / f'{name}_victim.png')
    q = []
    for d, bx in (((0, -1, .001), (-1.4, 1.4, -.05, 1.95)), ((-1, 0, .001), (-.8, 2.0, -.05, 1.95)), ((0, -.0005, 1), (-1.4, 1.4, -.6, 1.4))):
        up = (0, 0, 1) if d[2] < .9 else (0, 1, 0); x = shot.small(shot.view(meshes(R[hit], p[hit]), d, up=up, box=bx if d[2] < .9 else (-1.4, 1.4, -1.4, .6), h=1280)); bb = bx if d[2] < .9 else (-1.4, 1.4, -1.4, .6); w, h = x.shape[1], x.shape[0]
        for pts, c_ in ((tip, (255, 60, 60)), (hr, (60, 200, 255)), (hl, (90, 255, 90))): x = paths(x, pts, d, bb, w, h, c_, hit)
        q.append(x)
    q[0] = text(q[0], f'{n}, hit {imp:.2f} s: tip red, sword hand blue, free hand green; ring = hit'); shot.save(shot.hcat(q), O / f'{name}_paths.png')
def donors():
    rows = []; b = (-1.3, 1.3, -.05, 1.95); h = 330
    L = [('Attack', .80, 'ours: backhand, own sword arm'), ('AudBack', None, 'donor 1: backhand from the left shoulder'), ('AudLevel', None, 'donor 2: level backhand'), ('AudFore', None, 'donor 3: forehand')]
    for n, _, s in L:
        N = len(C[n + '|R']); fs = np.linspace(0, N - 1, 9).round().astype(int)[:8] if n == 'Attack' else np.linspace(0, N - 1, 9).round().astype(int)[:8]; fs = np.unique(np.r_[0, np.linspace(.45, 1.1, 7) * 30].round().astype(int)); im = many([(meshes(*st(n, min(f, N - 1))), dict(d=(0, -1, .08), box=b, h=h, ao=6)) for f in fs]); im = [text(x, f'{f / 30:.2f}s') for x, f in zip(im, fs)]; im[0] = text(im[0], s, (6, 30)); rows.append(shot.hcat(im, 4))
    fs = np.r_[0, np.linspace(.75, 1.45, 7)]; im = many([(old('Attack', t), dict(d=(0, -1, .08), box=b, h=h, ao=6)) for t in fs]); im = [text(x, f'{f:.2f}s') for x, f in zip(im, fs)]; im[0] = text(im[0], 'installed', (6, 30)); rows.append(shot.hcat(im, 4)); shot.save(shot.vcat(rows), O / '21_donors_victim.png')
if __name__ == '__main__':
    w = sys.argv[1:] or ['form', 'head', 'hands', 'clips', 'blow', 'donors']
    for f in ('form', 'head', 'hands', 'blow', 'donors'):
        if f in w: globals()[f]()
    if 'clips' in w:
        for i, n in enumerate(('Standing', 'Walking', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death', 'Dead')): strip(n, f'{10 + i}')
