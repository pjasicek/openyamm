"""Pictures for STOP A, without Blender: stopa.py [turn] [high] [head] [hands] [path] -> review/stopa/*.png. The game mesh stands in frame 0 of Standing; 'high' shows the detailed parts in the bind pose beside the masters."""
import sys
from posed import *
from PIL import Image
OUT = P / 'review/stopa'; OUT.mkdir(parents=True, exist_ok=True); c = np.load(P / 'work/clips.npz'); what = sys.argv[1:] or ['turn', 'high', 'head', 'hands', 'path', 'skirt', 'close']; HD, HH = P / 'references_hd', P / 'references_head'
def ref(f, h):                                             # a master, cut to the figure, height h
    a = Image.open(f).convert('RGB'); q = np.asarray(a, float); bg = np.median(np.concatenate([q[:8].reshape(-1, 3), q[-8:].reshape(-1, 3)]), 0); m = np.abs(q - bg).max(-1) > 34; ys, xs = np.where(m.sum(1) > 6)[0], np.where(m.sum(0) > 6)[0]; a = a.crop((max(xs[0] - 10, 0), max(ys[0] - 10, 0), xs[-1] + 10, ys[-1] + 10)); return np.asarray(a.resize((round(a.width * h / a.height), h), Image.LANCZOS))
R, p = c['Standing|R'][0], c['Standing|p'][0]
def high():
    h = np.load(WK / 'high/Skin.npz'); return [(h['v'], h['f'], h['m'])] + [m for n in sorted(f.stem for f in (WK / 'parts').glob('*.npz')) if n != 'Skin' for m in shot.parts([n])]
if 'turn' in what:                                         # the sprite's five views, same scale: soles to horn tips
    a = Image.open(P / 'review/native_stand.png').convert('RGB'); q = np.asarray(a).astype(int); cw = a.width // 5; m = np.abs(q - q[3, 3]).max(-1) > 26; foot = np.where(m.sum(1) > 6)[0].max(); horn = int(a.height * .09) + 22; X = skin(R[None], p[None])[0]; pm = (foot - horn) / X[:, 2].max(); h_, cz = 2 * a.height, (foot - a.height / 2) / pm      # sprite pixels per metre, height of the picture's middle
    v = ['front', 'qr', 'right', 'qbr', 'back']; top = [shot.small(view(R, p, d, center=(0, -.03, cz), wide=a.height / pm, h=h_, ao=12)) for d in v]; k_ = (a.height - cw) // 2; print('px per metre', pm); shot.save(shot.vcat([shot.hcat([t[:, k_:k_ + cw] for t in top]), shot.hcat([np.asarray(a)[:, c_ * cw:(c_ + 1) * cw] for c_ in range(5)])]), OUT / 'turnaround.png')
if 'skirt' in what:                                        # hem in the stand, walk, run and attack from front and side
    rows = []
    for d in ('front', 'left'): rows.append(shot.hcat([shot.small(view(c[k + '|R'][f], c[k + '|p'][f], d, center=(c[k + '|p'][f][0, 0], c[k + '|p'][f][0, 1], c[k + '|p'][f][0, 2] - .14), wide=.80, h=720, ao=8)) for k, f in (('Standing', 0), ('Walking', 0), ('Walking', 8), ('Running', 3), ('Running', 9), ('Attack', 19), ('Attack', 30))]))
    shot.save(shot.vcat(rows), OUT / 'skirt.png'); X = skin(R[None], p[None])[0]; PN = np.array(PARTS)[part]; w_ = lambda n, z: np.ptp(X[np.isin(PN, n) & (np.abs(X[:, 2] - z) < .012), 0]); zb = X[PN == 'Belt'][:, 2].mean(); zh = X[(PN == 'Tunic')][:, 2].min() + .006; print('belt width', w_(['Belt'], zb).round(3), 'hem width', w_(['Tunic'], zh).round(3), 'hem to belt', (w_(['Tunic'], zh) / w_(['Belt'], zb)).round(2))
if 'close' in what:                                        # the buckle; the left wrist where it bends or rolls most
    b = p[0] + [0, 0, .0]; X = skin(R[None], p[None])[0]; bc = X[np.array(PARTS)[part] == 'Buckle'].mean(0); shot.save(shot.hcat([shot.small(view(R, p, d, center=bc, wide=.20, h=1100, ao=12)) for d in ('front', 'q')]), OUT / 'buckle.png'); rows = []
    for k, f in (('Standing', 0), ('Walking', 8), ('Running', 9), ('Attack', 19), ('Death', 40), ('Death', 54)):
        r, q = c[k + '|R'][f], c[k + '|p'][f]; hl = r[ix['B_L_Hand']]; ol = q[ix['B_L_Hand']]; Nl = np.cross(hl[:, 0], hl[:, 1]); rows.append(shot.vcat([shot.small(view(r, q, d, up=hl[:, 0], center=ol, wide=.42, h=760)) for d in (Nl, -Nl, hl[:, 1])]))
    shot.save(shot.hcat(rows), OUT / 'left_wrist.png')
if 'high' in what:
    ms = high(); shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.03, .87), wide=1.8, h=2200, ao=10))[:, 200:900] for d in ('front', 'q', 'left', 'back')]), OUT / 'detail_turnaround.png')
if 'head' in what:
    for name, ms in (('game', meshes(R, p, props=False)), ('detail', high())): shot.save(shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=(0, -.045, 1.50), wide=.40, h=1500, ao=14)) for d in ('front', 'q', 'left', 'back')] + ([ref(HH / f, 750) for f in ('01_front.png', '00_three_quarter.png', '03_left.png')] if name == 'detail' else [])), OUT / f'head_{name}.png')
if 'hands' in what:
    rows = []
    for k, f in (('Standing', 0), ('Attack', 12), ('Attack', 19), ('Fidget', 36), ('Death', 54)):
        r, q = c[k + '|R'][f], c[k + '|p'][f]; hx = r[ix['B_R_Hand']]; F_, A_, N_ = -hx[:, 0], hx[:, 1], np.cross(hx[:, 0], hx[:, 1]); o = q[ix['Sword']]; hl = r[ix['B_L_Hand']]; ol = q[ix['B_L_Hand']] - hl[:, 0] * -.0 + hl[:, 0] * .05; Nl = np.cross(hl[:, 0], hl[:, 1])
        rows.append(shot.hcat([shot.small(view(r, q, d, up=A_, center=o, wide=.30, h=760)) for d in (N_, -N_, unit(F_ * .8 + N_ * .5))] + [shot.small(view(r, q, d, up=hl[:, 1], center=ol, wide=.30, h=760)) for d in (Nl, -Nl)]))
    shot.save(shot.vcat(rows), OUT / 'hands.png')
if 'path' in what:                                         # the way of the blade in the attack: blade lines over the pose of the blow
    from PIL import ImageDraw
    ims = []; R_, p_ = c['Attack|R'], c['Attack|p']; tip = p_[:, ix['Sword']] + R_[:, ix['Sword']][:, :, 1] * .78; hd_ = p_[:, ix['Sword']]
    for d in ('front', 'left'):
        w, h, cz = 2.8, 1000, 1.2; im = Image.fromarray(shot.small(view(R_[19], p_[19], d, center=(0, 0, cz), wide=w, h=2 * h))); g_ = ImageDraw.Draw(im); right = np.array([1, 0, 0]) if d == 'front' else np.array([0, 1, 0]); sc = im.width / w; px = lambda x: (im.width / 2 + float(x @ right) * sc, im.height / 2 - (x[2] - cz) * sc)
        for f in range(len(R_)):
            t = f / (len(R_) - 1); col = (int(255 * t), 90, int(255 * (1 - t))) if f != 19 else (255, 230, 0); g_.line([px(hd_[f]), px(tip[f])], fill=col, width=1 if f != 19 else 4)
            if f: g_.line([px(tip[f - 1]), px(tip[f])], fill=col, width=4)
            if f % 3 == 0: g_.text(px(tip[f]), f'{f / 30:.2f}', fill=(0, 0, 0))
        ims.append(np.asarray(im))
    shot.save(shot.hcat(ims), OUT / 'attack_path.png')
