"""facelook.py out.png [npz=skin2|lo] [tint] : her head in the three master views, same framing, with iris and pupil; row 1 master, row 2 model. tint adds lips and brows."""
from geo import *
import sys
from PIL import Image
m = json.loads((P / 'work/skin_map.json').read_text()); Z0 = lambda py: 1.3455 + (767 - py) * .53e-3
LT = (.35, .55, .85); SK, LIP, IRIS, PUP, WH, HAIR = (.80, .57, .47), (.62, .16, .14), (.30, .42, .50), (.03, .03, .04), (.88, .87, .84), (.80, .62, .28)
def eyecol(v, f, c, base):
    """per triangle colours cannot hold an iris; eyes are drawn as their own fine balls"""
    return v, f, c
def ball_eye(e):
    v = e; c = (v.max(0) + v.min(0)) / 2; r = (v.max(0) - v.min(0))[0] / 2; th = np.linspace(0, 1.45, 60)[1:]; ph = np.linspace(0, 2 * math.pi, 72, endpoint=False); w = np.array([[[math.sin(t) * math.cos(p), -math.cos(t), math.sin(t) * math.sin(p)] for p in ph] for t in th]) * r; vv, f = grid(c + w, cap0=True); f = outward(vv, f); ft = tri(f); q = vv[ft].mean(1) - c; g = -.0 * c[0]; d = un(np.array([0 * c[0], -1., .03])); a = np.arccos(np.clip(un(q) @ d, -1, 1)) * r; col = np.tile(np.array(WH), (len(ft), 1)); col[a < .0098] = IRIS; col[(a < .0098) & (a > .0086)] = (.16, .22, .27); col[a < .0042] = PUP; hl = np.linalg.norm(q - r * un(np.array([-.12, -1, .16])), axis=1) < .0016; col[hl] = (1.3, 1.3, 1.3); return vv, ft, col
def load(tag, names=None):
    V, F, C = [], [], []; o = 0; src = [tag] if tag != 'hi' else ['skin2', 'hi_extra', 'hi_cloth']
    for q in src:
        for k, x in Mesh.load(P / f'work/{q}.npz').p.items():
            if k.startswith(('Torso', 'Eye', 'Hand', 'Leg', 'Shoe')) or (names and k not in names): continue
            t = tri(x[1]); c = np.asarray(x[2], float); c = np.tile(c, (len(t), 1)) if c.ndim == 1 else c; V.append(x[0]); F.append(t + o); C.append(c); o += len(x[0])
    for s in 'LR': v, f, c = ball_eye(Mesh.load(P / 'work/skin2.npz').p['Eye.' + s][0]); V.append(v); F.append(f + o); C.append(c); o += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(C)
def tint(v, f, c):
    p = v[f].mean(1); px, py = np.abs(p[:, 0]) / .53e-3, 767 - (p[:, 2] - 1.3455) / .53e-3; J = json.loads((P / 'scripts/lips.json').read_text()) if (P / 'scripts/lips.json').exists() else None; c = c.copy(); sk = (np.abs(c - SK).sum(1) < .02) & (p[:, 1] < -.1)
    if J: u = np.interp(px, *np.array(J['up']).T, right=0); l = np.interp(px, *np.array(J['lo']).T, right=0); k = sk & (py > u) & (py < l) & (px < J['up'][-1][0]); c[k] = LIP; b0 = np.interp(px, *np.array(J['brow_top']).T, left=0, right=0); b1 = np.interp(px, *np.array(J['brow_bot']).T, left=0, right=0); k = sk & (py > b0) & (py < b1); c[k] = (.66, .48, .30)
    r = np.exp(-(((px - 150) / 62) ** 2 + ((py - 560) / 50) ** 2)); c = np.where(sk[:, None], c * (1 - r[:, None] * np.array([-.04, .30, .26])), c); return c
if __name__ == '__main__':
    tag = sys.argv[2] if len(sys.argv) > 2 else 'hi'; v, f, c = load(tag); R = 760; VN = vnorm(v, f)
    if tag == 'lo':                                         # the model's own normals, as it is exported
        r_ = np.load(P / 'work/rig.npz'); d_, i_ = __import__('scipy.spatial', fromlist=['cKDTree']).cKDTree(r_['v'] + r_['part'][:, None] * 7).query(np.vstack([x[0] + 7 * j for j, (k, x) in enumerate(Mesh.load(P / 'work/lo.npz').p.items()) if not k.startswith(('Torso', 'Eye', 'Hand', 'Leg', 'Shoe'))])); VN[:len(i_)] = np.where((d_ < 1e-6)[:, None], r_['n'][i_], VN[:len(i_)])
    if 'clay' in sys.argv: c = np.where((np.abs(c - SK).sum(1) < .02)[:, None], (.72, .60, .53), c)
    if 'tint' in sys.argv: c = tint(v, f, c)
    if 'big' in sys.argv:
        S = 460 * .53e-3; a = Image.open(P / 'references_head/01_front.png').convert('RGB').crop((397, 290, 857, 750)).resize((1000, 1000), Image.LANCZOS); b = view(v, f, c, 0, 0, (0, 0, Z0(520)), S, 1000, light=LT, n=VN); sheet([np.asarray(a) / 255., b], 2, sys.argv[1]); sys.exit()
    ms = [np.asarray(Image.open(P / f'references_head/{n}.png').convert('RGB').resize((R, R), Image.LANCZOS)) / 255. for n in ('01_front', '00_three_quarter', '02_profile')]; S = 1254 * .53e-3; Sp = -1254 * m['PZb']; zc = Z0(627)
    sheet(ms + [view(v, f, c, 0, 0, (0, 0, zc), S, R, light=LT, n=VN), view(v, f, c, -32, 5, (0, -.05, zc), S, R, light=LT, n=VN), view(v, f, c, 90, 0, (0, m['PYa'] + m['PYb'] * 627, m['PZa'] + m['PZb'] * 627), Sp, R, light=LT, n=VN)[:, ::-1]], 3, sys.argv[1])
