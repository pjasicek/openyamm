"""stop_b.py <board> ...: boards of STOP B in review/claude/stop_b/ (BOARDS=other folder below review/claude; GLB=other file). One renderer, light and camera for the candidate and for the accepted models (texren.py, copied from mm7_m302_astra)."""
import os
from texren import *
from PIL import Image
GLB = Path(os.environ.get('GLB', P / 'work/cand/mm7_m214.glb')); OUT = P / 'review/claude' / os.environ.get('BOARDS', 'stop_b'); REF = P.parent / 'lod_repair_claude/export'; NAT = P.parent / 'mm7_m214/native'; REPO_ = P.parents[2]
LOOKS = [('m214_a', 215, 'A'), ('m214_b', 216, 'B'), ('m214_c', 217, 'C')]; C_ = {}
def cand(look='m214_b'): return C_.setdefault(look, Tex(GLB, look))
def acc(m, look=0): return C_.setdefault((m, look), Tex(REF / f'{m}.glb', look))
def hp(g, up=.05, fwd=.03): m = g.at('Standing', 0)['B_Head']; return m[:3, 3] + np.array([0, up, fwd])
def headc(g, a, e=0, H=.36, up=.06): return cam(a, e, hp(g, up), H, 1.)
PALS = {p: np.fromfile(REPO_ / f'assets_dev/worlds/mm7/textures/pal{p}.act', 'u1', count=768).reshape(256, 3) for p in (215, 216, 217)}
def native(name, pal, H, size, bg=(196, 202, 206)):
    """a native bitmap in its palette, enlarged so that the figure is H pixels high"""
    a = np.asarray(Image.open(REPO_ / f'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m214{name}.bmp')); m = a != 0; y, x = np.nonzero(m); im = PALS[pal][a].copy(); im[~m] = bg; im = Image.fromarray(im[y.min():y.max() + 1, x.min():x.max() + 1]); k = H / im.height; im = im.resize((round(im.width * k), round(H)), 0); o = Image.new('RGB', size, bg); o.paste(im, ((size[0] - im.width) // 2, size[1] - im.height - 12)); return o
def natural_head(name, pal, s, bg=(196, 202, 206)):
    a = np.asarray(Image.open(REPO_ / f'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites/m214{name}.bmp')); m = a != 0; q = PALS[216][a].astype(int); w = m & (q.min(-1) > 100) & (np.ptp(q, -1) < 14); y0 = np.nonzero(m.any(1))[0][0]; w[y0 + 22:] = False; xs = np.nonzero(w)[1]; cx = int(np.median(xs)); im = PALS[pal][a].copy(); im[~m] = bg; im = Image.fromarray(im).crop((cx - 21, y0 - 2, cx + 21, y0 + 40)); return im.resize((s, s), 0)
AZ = [0, -45, -90, -135, 180, 135, 90, 45]
def head(): g = cand(); s = (640, 700); im = [label(g.shot('Standing', 0, headc(g, a), s), f'{a} deg, camera at 1 m') for a in AZ]; sheet([im[:4], im[4:]], OUT / 'head_eight.jpg')
def face(): g = cand(); sheet([[label(g.shot('Standing', 0, headc(g, a, e, .24, .05), (900, 900)), f'{a}/{e}') for a, e in ((0, 0), (-35, 5))]], OUT / 'face_close.jpg')
def top(): g = cand(); sheet([[label(g.shot('Standing', 0, headc(g, a, e, .34, .07), (640, 640)), f'{a}/{e}') for a, e in ((0, 45), (180, 40), (-60, 25), (0, -30))]], OUT / 'head_above_below.jpg')
def women(models=('mm7_m222', 'mm6_mfp')):
    g = cand(); rows = []
    for n, q in [('candidate mm7_m214', g)] + [(f'accepted {m}', acc(m)) for m in models]: rows.append([label(q.shot('Standing', 0, headc(q, a), (640, 700)), f'{n}, {a} deg, 1 m') for a in (0, -40, -90, 180)])
    sheet(rows, OUT / 'head_beside_accepted_women.jpg')
def fig(q, a, size, e=2, grow=1.08): V, _ = q.pose(q.at('Standing', 0)); hi = V[0][:, 1].max(); return q.shot('Standing', 0, cam(a, e, (0, hi * .5, 0), hi * grow), size)
def body():
    g = cand(); H = 900; w = 640; sheet([[label(native(f'sa{i}', 216, H * 1 / 1.08, (w, H)), f'native sa{i}') for i in range(5)], [label(fig(g, -45 * i, (w, H), 0), f'{-45 * i}') for i in range(5)]], OUT / 'body_five.jpg')
def accepted():
    r = [[label(fig(q, a, (520, 800), 4), f'{n} {a}') for a in (0, -50, 180)] for n, q in [('candidate mm7_m214', cand())] + [(f'accepted {m}', acc(m)) for m in ('mm6_mfp', 'mm7_m222', 'mm6_dwa1')]]; sheet([r[0] + r[1], r[2] + r[3]], OUT / 'body_beside_accepted.jpg')
def looks():
    rows = [[], [], [], []]
    for l, p, n in LOOKS:
        g = cand(l)
        for i, a in ((0, 0), (2, -90), (4, 180)): rows[0].append(label(native(f'sa{i}', p, 740, (400, 800)), f'{n} palette {p}, native sa{i}')); rows[1].append(label(fig(g, a, (400, 800), 0), f'{n} {a}'))
        for i, a in ((0, 0), (1, -45), (2, -90)): rows[2].append(label(natural_head(f'sa{i}', p, 400), f'{n} native sa{i}')); rows[3].append(label(g.shot('Standing', 0, headc(g, a, 0, .36), (400, 400)), f'{n} {a}, 1 m'))
    sheet(rows, OUT / 'looks_three.jpg')
MAT = [('skin, belly', 'B_Spine', (0, .02, .10), 0, .28), ('skin, upper arm', 'B_L_UpperArm', (.02, -.12, 0), 60, .28), ('hand', 'B_R_Hand', (0, -.07, 0), -60, .24), ('foot', 'B_R_Foot', (0, -.02, .06), -50, .28), ('fur, collar', 'B_Neck', (0, -.03, 0), 180, .34), ('suede, vest', 'B_Spine1', (.08, -.03, .1), 25, .30), ('wool, thigh', 'B_L_Thigh', (0, -.16, .05), 20, .30), ('pocket', 'B_R_Thigh', (0, -.12, 0), -80, .30), ('hem, lacing', 'B_R_Calf', (0, -.18, 0), -90, .30), ('bracer', 'B_L_Forearm', (0, -.10, 0), 60, .28), ('quiver hide', 'B_Spine1', (0, -.02, -.15), 180, .34), ('arrows', 'B_Head', (-.17, .05, -.15), 160, .34), ('feathers', 'B_Spine1', (.0, .02, -.15), 180, .30), ('bow, grip', 'Bow', (0, 0, 0), 60, .30), ('teeth', 'B_Pelvis', (.13, .02, .1), 25, .24), ('pouch', 'B_Pelvis', (-.15, .03, .0), -80, .26)]
REFM = [('face', 'B_Head', (0, .05, .1), 0, .30), ('hand', 'B_L_Hand', (0, -.05, 0), 70, .24), ('belt', 'B_Pelvis', (0, .06, .1), 0, .30), ('vest', 'B_Spine2', (0, .0, .1), -20, .30), ('legs', 'B_R_Thigh', (0, -.12, 0), -60, .30), ('boot', 'B_L_Foot', (0, .10, .02), 60, .30), ('arm', 'B_R_UpperArm', (0, -.10, 0), -90, .28), ('back', 'B_Spine2', (0, 0, -.1), 180, .34)]
def materials():
    r = []
    for n, q, L in (('', cand(), MAT), ('accepted mm6_dwa1: ', acc('mm6_dwa1'), REFM)):
        M = q.at('Standing', 0); r += [label(q.shot('Standing', 0, cam(a, 4, M[b][:3, 3] + np.array(o), H, 1.), (600, 520)), f'{n}{t}, 1 m') for t, b, o, a, H in L]
    sheet([r[i:i + 4] for i in range(0, len(r), 4)], OUT / 'materials_1m.jpg')
def attack():
    g = cand(); ks = (0, 5, 9, 13, 17, 21, 25, 29, 32, 33, 34, 36, 40, 46); s = (400, 460)
    for part, kk in ((1, ks[:7]), (2, ks[7:])):
        rows = [[label(g.shot('Attack', k / 30, c, s, ss=1), f'{n} k{k}' + (' RELEASE' if k == 33 else ''), k == 33) for k in kk] for n, c in (('eye of the victim', victim(2.6, (0, .95, .1), 1.9)), ('right', cam(-90, 4, (0, .95, .2), 1.9)), ('left', cam(90, 4, (0, .95, .2), 1.9)))]; sheet(rows, OUT / f'attack_{part}.jpg')
def at_(g, clip, k, b, o, a, e, H, s=(520, 520)): M = g.at(clip, k / 30); return label(g.shot(clip, k / 30, cam(a, e, M[b][:3, 3] + np.array(o), H, 1.), s), f'{clip} k{k} {b} {a}/{e}')
def poses():
    g = cand(); s = (420, 460); r = [[label(g.shot(c, k / 30, cam(a, 6, (0, .9, 0), 2.), s, ss=1), f'{c} k{k} {a}') for k in ks for a in (-30, 150)] for c, ks in (('Walking', (0, 8, 17)), ('Running', (0, 5, 11)), ('Hit', (4, 8, 13)), ('Death', (10, 18, 28)), ('Fidget', (20, 42, 60)))]
    r.append([label(g.shot('Dead', 0, cam(a, e, (0, .2, 0), 2.), s, ss=1), f'Dead {a}/{e}') for a, e in ((0, 12), (90, 12), (180, 12), (-90, 12), (0, 80), (180, 45))]); sheet(r, OUT / 'poses.jpg')
def close():
    g = cand(); sheet([[at_(g, 'Attack', 32, 'B_R_Hand', (0, 0, 0), -60, 5, .34), at_(g, 'Attack', 32, 'B_L_Hand', (0, 0, 0), 70, 5, .34), at_(g, 'Attack', 13, 'B_R_Hand', (0, 0, 0), -90, 10, .40), at_(g, 'Attack', 32, 'B_Head', (0, 0, 0), 20, 5, .40)], [at_(g, 'Attack', 32, 'B_L_UpperArm', (0, -.08, 0), 30, -20, .36), at_(g, 'Attack', 32, 'B_R_UpperArm', (0, -.08, 0), -60, -15, .36), at_(g, 'Attack', 13, 'B_R_UpperArm', (0, -.08, 0), -40, -10, .36), at_(g, 'Attack', 36, 'B_Spine1', (0, 0, 0), -50, 0, .45)],
           [at_(g, 'Running', 5, 'B_R_UpperArm', (0, -.08, 0), -60, 0, .36), at_(g, 'Dead', 0, 'B_Head', (0, 0, 0), 60, 50, .40), at_(g, 'Dead', 0, 'B_L_Hand', (0, 0, 0), 90, 50, .40), at_(g, 'Standing', 0, 'B_R_Calf', (0, -.25, 0), 150, -35, .34)]], OUT / 'close_checks.jpg')
def outline():
    """the picture of the outline measured by cr/outline_fit.py, beside the figures (work/tmp/outline_final.jpg), added below body_five.jpg"""
    a, b = Image.open(OUT / 'body_five.jpg').convert('RGB'), Image.open(P / 'work/tmp/outline_final.jpg').convert('RGB'); k = a.width / b.width; b = b.resize((a.width, round(b.height * k))); o = Image.new('RGB', (a.width, a.height + b.height + 6), (110, 114, 118)); o.paste(a, (0, 0)); o.paste(b, (0, a.height + 6)); o.save(OUT / 'body_five.jpg', quality=92); print(OUT / 'body_five.jpg', o.size)
def film(clip, ks, views, size=(300, 400), per=9):
    g = cand(); rows = []
    for n, a, e, lo, hi in views:
        r = [label(g.shot(clip, k / 30, cam(a, e, (0, lo, .1), hi), size, ss=1), f'{n} k{k}' + (' RELEASE' if clip == 'Attack' and k == 33 else ''), clip == 'Attack' and k == 33) for k in ks]; rows += [r[i:i + per] for i in range(0, len(r), per)]
    sheet(rows, OUT / f'film_{clip.lower()}.jpg')
V3 = (('front', 0, 4, .95, 2.05), ('right', -90, 4, .95, 2.05), ('back', 180, 4, .95, 2.05))
def f_walk(): film('Walking', range(0, 33, 4), V3)
def f_run(): film('Running', range(0, 21, 2), V3, per=11)
def f_shot(): film('Attack', (0, 2, 4, 6, 8, 10, 13, 16, 19, 22, 26, 30, 32, 33, 34, 36, 38, 41, 44, 47, 50, 53), (('front', 0, 4, .95, 2.05), ('right', -90, 4, .95, 2.05)), per=11)
def f_death(): film('Death', range(0, 37, 3), (('front', 0, 10, .75, 2.2), ('right', -90, 10, .75, 2.2)), per=13)
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for a in sys.argv[1:]: globals()[a]()
