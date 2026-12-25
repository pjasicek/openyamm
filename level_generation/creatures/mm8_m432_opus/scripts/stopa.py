"""Pictures for STOP A, without Blender: stopa.py [turn] [high] [head] [hands] [path] [hit] [far] -> review/stopa/*.png. The game mesh stands in frame 0 of Standing; 'high' shows the detailed parts in the bind pose beside the masters."""
import sys
from posed import *
from PIL import Image
OUT = P / 'review/stopa'; OUT.mkdir(parents=True, exist_ok=True); c = np.load(P / 'work/clips.npz'); what = sys.argv[1:] or ['turn', 'high', 'head', 'hands', 'path', 'hit', 'far']; HD, HH = P / 'references_hd', P / 'references_head'
def ref(f, h):                                             # a master, cut to the figure, height h
    a = Image.open(f).convert('RGB'); q = np.asarray(a, float); bg = np.median(np.concatenate([q[:8].reshape(-1, 3), q[-8:].reshape(-1, 3)]), 0); m = np.abs(q - bg).max(-1) > 34; ys, xs = np.where(m.sum(1) > 6)[0], np.where(m.sum(0) > 6)[0]; a = a.crop((max(xs[0] - 10, 0), max(ys[0] - 10, 0), xs[-1] + 10, ys[-1] + 10)); return np.asarray(a.resize((round(a.width * h / a.height), h), Image.LANCZOS))
R, p = c['Standing|R'][0], c['Standing|p'][0]
def high():
    h = np.load(WK / 'high/Skin.npz'); return [(h['v'], h['f'], h['m'])] + [m for n in sorted(f.stem for f in (WK / 'parts').glob('*.npz')) if n != 'Skin' for m in shot.parts([n])]
if 'turn' in what:                                         # the sprite's five views, same scale: soles to crown
    a = np.asarray(Image.open(P / 'review/native_stand.png').convert('RGB')); X = skin(R[None], p[None])[0]; pm = (1105 - 265) / X[:, 2].max(); h_, cz = a.shape[0], (1105 - a.shape[0] / 2) / pm; top = [shot.small(view(R, p, d, center=(0, -.12, cz), wide=h_ / pm, h=2 * h_, ao=12)) for d in ('front', 'qr', 'right', 'qbr', 'back')]
    cols = [(0, 485, 330), (520, 935, 700), (1035, 1390, 1200), (1470, 1925, 1600), (1935, 2425, 2085)]; print('px per metre', pm); shot.save(shot.vcat([shot.hcat([t[:, max(0, h_ // 2 - 330):h_ // 2 + 280] for t in top]), shot.hcat([np.pad(a[:, x0:x1], ((0, 0), (0, 610 - x1 + x0), (0, 0)), constant_values=95) for x0, x1, _ in cols])]), OUT / 'turnaround.png')
if 'high' in what:
    ms = high(); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.03, .87), wide=1.8, h=2200, ao=10))[:, 200:900] for d in ('front', 'qr', 'left', 'back')] + [ref(HD / f, 1040) for f in ('01_front.png', '03_left.png')]), OUT / 'detail_turnaround.png')
if 'head' in what:
    for name, ms, o_ in (('game', meshes(R, p, props=False), p[ix['B_Head']] + [0, -.02, .05]), ('detail', high(), (0, -.045, 1.50))): shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=o_, wide=.40, h=1500, ao=14)) for d in ('front', 'qr', 'left', 'back')] + ([ref(HH / f, 750) for f in ('01_front.png', '00_three_quarter.png', '03_left.png')] if name == 'detail' else [])), OUT / f'head_{name}.png')
if 'hands' in what:
    rows = []
    for k, f in (('Standing', 0), ('Attack', 12), ('Attack', 17), ('Attack', 24), ('Cast', 17), ('Dead', 0)):
        r, q = c[k + '|R'][f], c[k + '|p'][f]; row = []
        for s in 'RL': h = r[ix[f'B_{s}_Hand']]; o = q[ix[f'B_{s}_Hand']] - h[:, 0] * .05; N_ = np.cross(h[:, 0], h[:, 1]); row += [shot.small(view(r, q, d, up=h[:, 1], center=o, wide=.34, h=760)) for d in (N_, -N_, unit(-h[:, 0] * .8 + N_ * .5))]
        rows.append(shot.hcat(row))
    shot.save(shot.vcat(rows), OUT / 'hands.png')
HIT = 17
if 'path' in what:                                         # the way of the blade in the attack: blade lines over the pose of the blow
    from PIL import ImageDraw
    ims = []; R_, p_ = c['Attack|R'], c['Attack|p']; tip = p_[:, ix['Sword']] + R_[:, ix['Sword']][:, :, 1] * 1.2; hd_ = p_[:, ix['Sword']]
    for d in ('front', 'left', 'top'):
        w, h, cz, cy = 4.0, 1100, 1.25, -.55; im = Image.fromarray(shot.small(view(R_[HIT], p_[HIT], d, center=(0, cy, cz), wide=w, h=2 * h))); g_ = ImageDraw.Draw(im); sc = im.width / w; o = np.array([0, cy, cz]); D_ = np.asarray(shot.DIR[d], float); up = np.array([0, 1., 0]) if abs(D_[2]) > .9 * np.linalg.norm(D_) else Z; D_ = unit(D_); u_ = unit(np.cross(up, D_)); v_ = np.cross(D_, u_); px = lambda x: (im.width / 2 + float((x - o) @ u_) * sc, im.height / 2 - float((x - o) @ v_) * sc)
        for f in range(len(R_)):
            t = f / (len(R_) - 1); col = (int(255 * t), 90, int(255 * (1 - t))) if f != HIT else (255, 230, 0); g_.line([px(hd_[f]), px(tip[f])], fill=col, width=1 if f != HIT else 4)
            if f: g_.line([px(tip[f - 1]), px(tip[f])], fill=col, width=4)
            if f % 3 == 0: g_.text(px(tip[f]), f'{f / 30:.2f}', fill=(0, 0, 0))
        ims.append(np.asarray(im))
    shot.save(shot.hcat(ims), OUT / 'attack_path.png')
if 'hit' in what:                                          # what the player sees: his eyes 1.65 m high, 1.9 m in front of the warrior
    rows = []
    for fs in (range(9, 15), range(15, 21)): rows.append(shot.hcat([shot.small(shot.view(meshes(c['Attack|R'][f], c['Attack|p'][f]), shot.DIR['front'], center=(0, -.2, 1.05), wide=2.6, h=1000, persp=((0, -2.6, 1.65), (0, 0, 1.15), 62), ao=5)) for f in fs]))
    shot.save(shot.vcat(rows), OUT / 'attack_player.png')
if 'far' in what:                                          # the silhouette at 200 and 96 pixels, frames of the attack and the other clips
    fr_ = [('Standing', 0), ('Walking', 8), ('Running', 6), ('Attack', 10), ('Attack', 14), ('Attack', 17), ('Attack', 22), ('Hit', 6), ('Cast', 18), ('Fidget', 26), ('Death', 30), ('Dead', 0)]; ims = [view(c[k + '|R'][f], c[k + '|p'][f], 'q', center=(0, c[k + '|p'][f][0, 1] - .1, 1.0), wide=2.6, h=800, ao=4) for k, f in fr_]; rows = [shot.hcat([np.asarray(Image.fromarray(a).resize((s, s), Image.LANCZOS)) for a in ims]) for s in (200, 96)]; shot.save(shot.vcat(rows), OUT / 'far.png')
