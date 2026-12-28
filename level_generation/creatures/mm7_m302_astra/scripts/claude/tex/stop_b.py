"""stop_b.py <head|body|accepted|materials|looks|attack> ...: the boards of STOP B in review/claude/stop_b/. Same renderer, light and camera for the candidate and the accepted models."""
import os
from texren import *
import stop_a as A
from PIL import Image
GLB = Path(os.environ.get('GLB', P / 'export/mm7_m302_p.glb')); CL = GLB.with_name('mm7_m302_club_p.glb'); OUT = P / 'review/claude' / os.environ.get('BOARDS', 'stop_b2'); REF = P.parent / 'lod_repair_claude/export'
LOOKS = ['m302_' + l + str(k) for l in 'abc' for k in (1, 2, 3)]
def cand(look='m302_b1'): return Tex(GLB, look, [(CL, 'Sword')])
def headc(g, a, e=0, H=.60, dist=1., up=.0): M = g.at('Standing', 0); m = M['B_Head']; return cam(a, e, m[:3, 3] + m[:3, :3] @ [0, up, .02], H, dist)
def head():
    g = cand(); az = [(0, 0), (-45, 0), (-90, 0), (-135, 0), (180, 0), (135, 0), (90, 0), (45, 0)]; s = (640, 720); im = [label(g.shot('Standing', 0, headc(g, a, e, .56, 1., -.03), s), f'{a}') for a, e in az]; sheet([im[:4], im[4:]], OUT / 'head_eight.jpg')
    sheet([[label(g.shot('Standing', 0, headc(g, a, e, .26, 1., .02), (900, 800)), f'face {a}/{e}') for a, e in ((0, 0), (-35, 10))]], OUT / 'face_close.jpg')
def outline(im, bg):
    """edge of the figure drawn on a plain ground, three pixels wide"""
    from scipy import ndimage
    m = np.abs(np.asarray(im.convert('RGB'), 'i4') - np.array(bg)).max(2) > 6; m = ndimage.binary_opening(m, iterations=1); return m ^ ndimage.binary_erosion(m, iterations=3)
def body():
    g = cand(); H, w = 900, 660; V, N = g.pose(g.at('Standing', 0)); lo, hi = V[0][:, 1].min(), V[0][:, 1].max(); h = (hi - lo) * (H + 40) / H; sh = lambda i, **k: g.shot('Standing', 0, cam(-45 * i, 0, (0, lo + (H / 2 + 4) / H * (hi - lo), 0), h), (w, H + 40), **k); over = []
    for i in range(5):                                          # laid over each other where they agree best sideways: the sprite carries no origin
        im = np.array(A.sprite(i, H, w, True)); a = np.abs(im.astype('i4') - np.array([196, 202, 206])).max(2) > 6; a[:26] = 0; mg = np.array([255., 0, 255]); b = np.abs(np.asarray(sh(i, bg=mg).convert('RGB'), 'i4') - mg).max(2) > 6
        iou = {d: (a & np.roll(b, d, 1)).sum() / (a | np.roll(b, d, 1)).sum() for d in range(-120, 121, 2)}; d = max(iou, key=iou.get); im[np.roll(outline(sh(i, bg=mg), (255, 0, 255)), d, 1)] = (255, 40, 200); im[:24] = (196, 202, 206); over.append(label(Image.fromarray(im), f'our outline over native {-45 * i}: overlap {100 * iou[d]:.0f} %'))
    sheet([[A.sprite(i, H, w, n) for i in range(5)] for n in (True, False)] + [[label(sh(i), f'{-45 * i}') for i in range(5)], over], OUT / 'body_five.jpg')
def accepted():
    r = []; g = cand()
    for name, q in [('candidate mm7_m302', g)] + [(f'accepted {m}', Tex(REF / f'{m}.glb')) for m in ('mm6_dwa1', 'mm7_m406', 'mm8_m456')]:
        V, _ = q.pose(q.at('Standing', 0)); hi = V[0][:, 1].max(); r.append([label(q.shot('Standing', 0, cam(a, 4, (0, hi * .49, 0), hi * 1.14), (520, 800)), f'{name} {a}') for a in (0, -50, 180)] + [label(q.shot('Standing', 0, headc(q, 30, 4, .60, 1.), (620, 800)), name + ' head from 1 m')])
    sheet([r[0] + r[1], r[2] + r[3]], OUT / 'accepted.jpg')
MAT = dict(beard=('B_Head', (0, -.20, .16), 15, .30), cap=('B_Head', (0, .13, 0), -70, .30), knit=('B_R_UpperArm', (0, -.10, 0), -90, .30), vest=('B_Spine2', (0, .02, -.1), 180, .40), fleece=('B_Spine2', (.12, .0, .12), 50, .34), bracer=('B_R_ForearmTwist', (0, -.02, 0), -90, .24), belt=('B_Pelvis', (0, .06, .1), 0, .34), trousers=('B_R_Thigh', (0, -.10, .0), -60, .34), boots=('B_L_Foot', (0, .10, .02), 60, .36), hand=('B_L_Hand', (0, -.05, 0), 70, .22), club=('Sword', (0, .35, 0), -40, .5))
REFM = dict(beard=('B_Head', (0, -.12, .16), 15, .30), cap=('B_Head', (0, .13, 0), -70, .30), knit=('B_Spine2', (0, -.05, .1), 20, .30), vest=('B_Spine2', (0, .12, .1), -20, .30), fleece=('B_L_Foot', (0, .26, .0), 40, .30), bracer=('B_R_ForearmTwist', (0, -.02, 0), -90, .24), belt=('B_Pelvis', (0, .06, .1), 0, .34), trousers=('B_R_Thigh', (0, -.10, .0), -60, .34), boots=('B_L_Foot', (0, .10, .02), 60, .36), hand=('B_L_Hand', (0, -.05, 0), 70, .22))
def materials():
    g, d = cand(), Tex(REF / 'mm6_dwa1.glb'); s = (560, 500); rows = []; M, D = g.at('Standing', 0), d.at('Standing', 0); one = lambda q, m, t, n: label(q.shot('Standing', 0, cam(t[2], 4, m[t[0]][:3, 3] + (m[t[0]][:3, :3] @ np.array(t[1]) if t[0] in ('Sword',) else np.array(t[1])), t[3], 1.), s), n)
    a = [one(g, M, t, k) for k, t in MAT.items()]; b = [one(d, D, t, 'mm6_dwa1 ' + k) for k, t in REFM.items()]; sheet([a[:4], b[:4], a[4:8], b[4:8], a[8:], b[8:]], OUT / 'materials_1m.jpg')
def looks():
    import native; rows = [[], [], []]
    from palettes import swatches
    for l, p in zip(LOOKS, swatches):
        g = cand(l); V, _ = g.pose(g.at('Standing', 0)); hi = V[0][:, 1].max()
        for r, (i, a) in enumerate(((0, 0), (2, -90))):
            k, m = native.index(i); im = swatches[p][k].astype('u1').copy(); im[~m] = (196, 202, 206); y, x = np.where(m); im = Image.fromarray(im[y.min():y.max() + 1, x.min():x.max() + 1]); im = im.resize((im.width * 3, im.height * 3), 0); b = Image.new('RGB', (330, 480), (196, 202, 206)); b.paste(im, ((330 - im.width) // 2, 480 - im.height - 6)); rows[0].append(label(b, f'{l} {p}')) if r == 0 else None
            rows[1 + r].append(g.shot('Standing', 0, cam(a, 2, (0, hi * .5, 0), hi * 1.06), (330, 480)))
    sheet(rows, OUT / 'looks_nine.jpg')
def attack():
    g = cand(); ks = (0, 6, 10, 14, 17, 18, 19, 20, 21, 22, 24, 28, 34, 40); s = (360, 400); rows = []
    for n, c in (('eye', victim(H=2.2, target=(0, .72, .15))), ('right', cam(-90, 4, (0, .72, .2), 1.95)), ('left', cam(90, 4, (0, .72, .2), 1.95)), ('above', cam(-90, 80, (0, .7, .2), 1.95))): im = [label(g.shot('Attack', k / 30, c, s, ss=1), f'{n} k{k}' + (' HIT' if k == 20 else ''), k == 20) for k in ks]; rows += [im]
    sheet(rows, OUT / 'attack.jpg')
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for a in sys.argv[1:]: globals()[a]()
