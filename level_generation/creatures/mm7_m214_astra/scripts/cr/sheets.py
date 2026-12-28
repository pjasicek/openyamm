"""Pictures of the stop into review/claude/stop_a3: sheets.py [head] [body] [parts] [attack] [paths] [clips]"""
import sys
from view import *
import film
from PIL import Image, ImageDraw
O = P / 'review/claude/stop_a3'; N = P.parent / 'mm7_m214/native'; what = sys.argv[1:] or ['head', 'body', 'parts', 'attack', 'paths', 'clips']; M = Model(); c = np.load(P / 'work/cr/clips.npz'); I = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')) if a.dtype != np.uint8 else Image.fromarray(a)
def label(i, t): ImageDraw.Draw(i).text((8, 6), t, fill=(255, 255, 200)); return i
def stack(rows, out):
    w = max(sum(i.width for i in r) for r in rows); o = Image.new('RGB', (w, sum(max(i.height for i in r) for r in rows)), (60, 60, 60)); y = 0
    for r in rows:
        x = 0
        for i in r: o.paste(i.convert('RGB'), (x, y)); x += i.width
        y += max(i.height for i in r)
    o.save(O / out); print('PICTURE', O / out, o.size)
def native(n, box, s, bg=(88, 95, 104)):
    i = Image.open(N / f'm214{n}.png').convert('RGBA').crop(box); b = Image.new('RGBA', i.size, bg + (255,)); b.alpha_composite(i); return b.convert('RGB').resize((round(i.width * s), round(i.height * s)), 0)
H = np.array(AT['head'][0]); ST = lambda f=0, k='Standing': M.pose(c[k + '|R'][f], c[k + '|p'][f], float(c[k + '|s'][f]))
if 'head' in what:
    vs = [('front', 0, 0), ('three-quarter', -40, 0), ('three-quarter', 40, 0), ('right profile', -90, 0), ('left profile', 90, 0), ('back', 180, 0), ('from above', 0, 40), ('from below', 0, -30)]; hd = [label(I(M.draw(M.v, M.n, a, e, H, .33, 640, 2, ('Arrow.live',), 1.)), t + ', camera at 1 m') for t, a, e in vs]; stack([hd[:4], hd[4:]], 'head.png')
    v, n = ST(); q = M.g['names'].tolist().index('B_Head'); hp = c['Standing|p'][0][q] + [0, -.03, .075]
    # sprite heads beside the same views, same size
    mm = .00836; S = .33; w = S / mm; sp, md = [], []; ez = float(M.eye[2] + v[M.p == 'Head'][:, 2].max() - M.v[M.p == 'Head'][:, 2].max())      # native Standing sa0..sa4 (sa3 shows the head lowered: aa3), one scale, eyes at one height
    for nm, az, ey, dx in (('sa0', 0, 64.5, 8), ('sa1', -45, 64.5, 11), ('sa2', -90, 64.5, 5), ('aa3', -135, 65.0, -16), ('sa4', 180, 64.5, -12)):
        i = Image.open(N / f'm214{nm}.png').convert('RGBA'); a = np.array(i).astype(int); wh = (a[..., 3] > 0) & (a[..., :3].min(-1) > 100); wh[74:] = 0; wh[:45] = 0; xs = np.nonzero(wh)[1]; cx = (np.percentile(xs, 3) + np.percentile(xs, 97)) / 2 + dx; b = Image.new('RGBA', i.size, (88, 95, 104, 255)); b.alpha_composite(i); sp.append(label(b.convert('RGB').transform((512, 512), Image.AFFINE, (w / 512, 0, cx + .5 - w / 2, 0, w / 512, ey + .5 - (w / 2 - .010 / mm)), 0), f'sprite {nm}, same scale'))
        md.append(label(I(M.draw(v, n, az, 0, np.array([hp[0], hp[1], ez + .010]), S, 512, 2, ('Arrow.live',), 0)), 'new, Standing'))
    stack([sp, md], 'head_sprite.png')
    b = Image.open(P / 'review/claude/lead/bar_women_heads.png').convert('RGB'); k = 2560 / b.width; b = label(b.resize((2560, round(b.height * k)), Image.LANCZOS), 'the standard: accepted women'); r = Image.open(P / 'review/user1/head_rejected.png').convert('RGB'); r = label(r.resize((round(r.width * 640 / r.height), 640), Image.LANCZOS), 'rejected'); stack([[b], hd[:3] + [r]], 'head_bar.png')
if 'body' in what:
    v, n = ST(); S = 1.7476 / 206; rows = [[], []]
    for nm, az in (('sa0', 0), ('sa1', -45), ('sa2', -90), ('sa3', -135), ('sa4', 180)): a = np.array(Image.open(N / f'm214{nm}.png').convert('RGBA'))[..., 3] > 0; f = np.where(a[225:250])[1]; cx = int((f.min() + f.max()) / 2); rows[0].append(label(native(nm, (cx - 80, 40, cx + 80, 256), 4), f'sprite {nm}, equal height')); im = M.draw(v, n, az, 0, np.array([0, -.02, 108 * S - .0]), 216 * S, 864, 2, ('Arrow.live',), 0); rows[1].append(label(I(im).crop((112, 0, 752, 864)), 'new'))
    stack(rows, 'body.png'); old = Model(P / 'work/stop_a1/rig.npz', face=False); co = np.load(P / 'work/stop_a1/clips.npz'); vo, no = old.pose(co['Standing|R'][0], co['Standing|p'][0], 1.); stack([[label(I(old.draw(vo, no, az, 0, np.array([0, -.02, 108 * S]), 216 * S, 864, 2, ('Arrow.live',), 0)).crop((112, 0, 752, 864)), 'STOP A') for az in (0, -45, -90, -135, 180)], [i for i in rows[1]]], 'body_before.png')
    stack([[label(I(M.draw(v, n, az, 0, np.array([0, -.02, .87]), 1.80, 1600, 2, ('Arrow.live',), 0)).crop((400, 0, 1200, 1600)), t) for az, t in ((0, 'front'), (-45, 'three-quarter'), (-90, 'right'), (180, 'back'))]], 'body_large.png')
if 'parts' in what:
    v, n = ST(); J = lambda b: c['Standing|p'][0][RIG.ix[b]]; q = [('shoulder', -35, 5, J('B_R_UpperArm') + [.03, 0, -.02], .42), ('shoulder', -90, 0, J('B_R_UpperArm') + [0, 0, -.02], .42), ('shoulder', 180, 10, J('B_L_UpperArm') + [-.03, 0, -.02], .42), ('collarbones, throat', 0, 10, np.array([0, -.05, 1.40]), .30), ('free hand', -90, 0, J('B_R_Hand') + [0, 0, -.07], .24), ('free hand', 0, 0, J('B_R_Hand') + [0, 0, -.07], .24), ('grip', 90, 0, J('B_L_Hand') + [0, 0, -.07], .24), ('grip', -60, 0, J('B_L_Hand') + [0, 0, -.07], .24), ('nape fur', 180, 20, J('B_Neck') + [0, 0, 0], .40), ('collar, armhole', -90, 5, J('B_Neck') + [0, 0, -.05], .45), ('waist', 0, 0, J('B_Pelvis') + [0, 0, .02], .50), ('waist, seat', 180, 0, J('B_Pelvis') + [0, 0, -.02], .50), ('pocket', -60, 0, J('B_R_Thigh') + [0, 0, -.15], .45), ('knee, hem', -90, 0, J('B_R_Calf') + [0, 0, -.10], .60), ('knee, hem', -20, 0, J('B_L_Calf') + [0, 0, -.10], .60), ('foot', -60, 14, J('B_R_Foot') + [0, -.05, -.03], .30)]; im = [label(I(M.draw(v, n, a, e, x, s, 640, 2, ('Arrow.live',), 0)), t) for t, a, e, x, s in q]; stack([im[:4], im[4:8], im[8:12], im[12:]], 'parts.png')
if 'attack' in what:
    for w in ('front', 'eye', 'right', 'left', 'above'): stack([[Image.fromarray(film.strip(M, c, 'Attack', list(range(0, 54)), [w], 8, 330, 2.3, (0, -.12, .98), (33,)))]], f'attack_{w}.png')
if 'paths' in what:
    n_ = c['Attack|p'].shape[0]; g = c['Attack|p']; R = c['Attack|R']; tip = g[:, RIG.ix['Arrow']] + R[:, RIG.ix['Arrow']][:, :, 2] * .386 * c['Attack|s'][:, None]; cells = []
    for w, a, e in (('front', 0, 0), ('right', -90, 0), ('left', 90, 0), ('above', 0, 80)):
        at = np.array([0, -.15, 1.05]); size = 2.4; res = 900; v, n = M.pose(R[33], g[33], 1.); im = I(M.draw(v, n, a, e, at, size, res, 2, (), 0)); d = ImageDraw.Draw(im); A, E = np.radians(a), np.radians(e); r = np.array([np.cos(A), np.sin(A), 0]); fh = np.array([-np.sin(A), np.cos(A), 0]); u = np.cos(E) * np.array([0, 0, 1.]) + np.sin(E) * fh; pr = lambda X: np.c_[res / 2 + (X - at) @ r * res / size, res / 2 - (X - at) @ u * res / size]
        for X, col, fr in ((g[:, RIG.ix['B_L_Hand']], (90, 170, 255), range(0, 54)), (g[:, RIG.ix['B_R_Hand']], (255, 170, 60), range(0, 54)), (tip, (110, 230, 110), range(11, 34))):
            q = pr(X); fr = list(fr); d.line([tuple(q[i]) for i in fr], fill=col, width=3)
            for i in fr[::3]: d.ellipse([q[i][0] - 3, q[i][1] - 3, q[i][0] + 3, q[i][1] + 3], fill=col); d.text((q[i][0] + 5, q[i][1] - 5), str(i), fill=col)
        cells.append(label(im, f'{w}, release (frame 33): bow hand blue, string hand orange, arrow tip green, numbers = frames at 30/s'))
    stack([cells[:2], cells[2:]], 'attack_paths.png')
if 'clips' in what:
    for k, st, fol in (('Walking', 3, 1), ('Running', 2, 1), ('Hit', 1, 0), ('Fidget', 5, 0), ('Death', 2, 0), ('Dead', 15, 0), ('Standing', 12, 0)): fr = list(range(0, len(c[k + '|R']), st)); stack([[Image.fromarray(film.strip(M, c, k, fr, ['right', 'eye'] + (['above'] if k in ('Death', 'Dead') else []), 8, 330, 2.4, (0, -.10, .95), (), bool(fol)))]], f'clip_{k}.png')
