"""gv.py: textured pictures of the finished GLB with its scimitar, any level, clip and tier, without Blender or game. View(level).draw(clip, second, az, el, at, size, res, w, tier); python gv.py <sheet ...|all> writes the STOP B sheets to review/stop_b/."""
import io, sys, json
import bvh, tv
from tv import *
from skin import *
from PIL import Image, ImageDraw
G = P / 'export/mm7_m222.glb'; S_ = P / 'export/mm7_m222_sword_opus.glb'; O = P / 'review/stop_b'; Cx = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); LU = np.array([.2126, .7152, .0722])
class View:
    def __init__(s, level=0, sword=True):
        s.d, s.B = load(G); s.sd, s.sB = load(S_); s.im = {}; n = f'_LOD{level}' if level else ''; s.m = next(m for m in s.d['meshes'] if m['name'] == 'Soldier' + n); s.sm = next(m for m in s.sd['meshes'] if m['name'] == 'Sword' + n); s.has = sword; s.sn = [s.d['nodes'][j]['name'] for j in s.d['skins'][0]['joints']].index('Sword')
        s.rest = np.linalg.inv(acc(s.d, s.B, s.d['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)[s.sn].astype(float)); s.key = None
    def image(s, d, B, t):
        k = (id(d), d['textures'][t]['source'])
        if k not in s.im: v = d['bufferViews'][d['images'][k[1]]['bufferView']]; s.im[k] = np.asarray(Image.open(io.BytesIO(B[v['byteOffset']:v['byteOffset'] + v['byteLength']])), float) / 255
        return s.im[k]
    def pose(s, clip, sec):
        if s.key == (clip, sec): return
        s.key = clip, sec; Q = pose(s.d, s.B, clip, sec); q = posed(s.d, s.B, s.m, Q); s.pr = [(X @ Cx, N @ Cx, U, F, s.d, s.B, m) for X, N, U, F, m in q]
        if s.has: M = Q[s.sn] @ s.rest; s.pr += [((X @ M[:3, :3].T + M[:3, 3]) @ Cx, N @ M[:3, :3].T @ Cx, U, F, s.sd, s.sB, m) for X, N, U, F, m in [(*(acc(s.sd, s.sB, p['attributes'][k]).astype(float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')), acc(s.sd, s.sB, p['indices']).reshape(-1, 3).astype(int), p['material']) for p in s.sm['primitives']]]
        o = 0; v, f, s.src, s.rev = [], [], [], []
        for i, (X, N, U, F, d, B, m) in enumerate(s.pr):
            for r in (0, 1) if d['materials'][m].get('doubleSided') else (0,): v.append(X); f.append((F[:, ::-1] if r else F) + o); o += len(X); s.src += [(i, k) for k in range(len(F))]; s.rev += [r] * len(F)
        s.src = np.array(s.src); s.rev = np.array(s.rev, bool); s.T = bvh.Tree(np.vstack(v), np.vstack(f))
    def draw(s, clip='Standing', sec=0., az=0, el=0, at=(0, 0, .9), size=1.95, res=800, w=None, tier='a', ss=2, amb=.42, sun=(-.5, .55, .65), bg=.30):
        s.pose(clip, sec); bvh.C.build(len(s.T.f), bvh.p_(s.T.t)); r, u, d = axes(az, el); W_, H_ = int((w or res) * ss), res * ss; y, x = np.mgrid[:H_, :W_] + .5; o = np.asarray(at) + ((x - W_ / 2) / H_ * size).reshape(-1, 1) * r + ((H_ / 2 - y) / H_ * size).reshape(-1, 1) * u + 4 * d; _, h, b = s.T.trace(o, np.tile(-d, (len(o), 1)), 8., 1); m = h >= 0; h = h[m]; b = b[m]; rv = s.rev[h]; b[rv] = b[rv][:, ::-1]; src = s.src[h]; out = np.zeros((len(h), 3)); L = nrm(sun[0] * r + sun[1] * u + sun[2] * d)
        for i, (X, N, U, F, D, B, mt) in enumerate(s.pr):
            q = np.flatnonzero(src[:, 0] == i)
            if not len(q): continue
            M = D['materials'][mt]; e = M.get('extras', {}); f = F[src[q, 1]]; bb = b[q][..., None]; uv = (U[f] * bb).sum(1); n = nrm((N[f] * bb).sum(1)); back = rv[q] & ((n @ d) < 0); n[back] *= -1; c = look(s.image(D, B, M['pbrMetallicRoughness']['baseColorTexture']['index'])[..., :3], uv); orm = look(s.image(D, B, M['pbrMetallicRoughness']['metallicRoughnessTexture']['index'])[..., :3], uv); z = look(s.image(D, B, M['normalTexture']['index'])[..., :3], uv) * 2 - 1; c = lin(c)
            v = next((k for k in D['materials'] if k['name'].lower() == M['name'][:-1].lower() + tier and 'openyamm_region_mask' in k.get('extras', {})), None)
            if v is not None: e = v['extras']; k = look(s.image(D, B, e['openyamm_region_mask']['index'])[..., :3], uv)[:, :1]; rr = e['openyamm_region_ramps']; rr = rr[0] if isinstance(rr, list) else rr; lo, hi = rr['range']; lu = np.clip((c @ LU - lo) / (hi - lo), 0, 1) * 15; cc = np.array(rr['colors']); a = np.minimum(lu.astype(int), 14); t = (lu - a)[:, None]; c = c * (1 - k) + (cc[a] * (1 - t) + cc[a + 1] * t) * k
            z[:, 2] = np.sqrt(np.maximum(1 - (z[:, :2] ** 2).sum(1), 0)); A = np.stack([X[f[:, 1]] - X[f[:, 0]], X[f[:, 2]] - X[f[:, 0]], n], 1); g = np.zeros((len(q), 3, 2)); g[:, 0] = U[f[:, 1]] - U[f[:, 0]]; g[:, 1] = U[f[:, 2]] - U[f[:, 0]]; A[np.abs(np.linalg.det(A)) < 1e-16] = np.eye(3); g = np.linalg.solve(A, g); g /= np.maximum(np.linalg.norm(g, axis=1).max(1), 1e-9)[:, None, None]; n = nrm(g[..., 0] * z[:, :1] - g[..., 1] * z[:, 1:2] + n * z[:, 2:])
            nl = np.maximum(n @ L, 0); hv = nrm(L + d); al = np.maximum(orm[:, 1], .05) ** 2; nh = np.maximum(n @ hv, 0); Ds = al ** 2 / (np.pi * ((nh ** 2) * (al ** 2 - 1) + 1) ** 2); out[q] = c * (amb * (.75 + .25 * n[:, 2:]) + nl[:, None]) + (.04 * Ds * .25 * nl * 3 * orm[:, 0])[:, None]
        p = np.full((len(m), 3), lin(np.float64(bg))); p[m] = out; return (enc(np.clip(p.reshape(res, ss, -1, ss, 3).mean((1, 3)), 0, 1)) * 255 + .5).astype('u1')
def sheets(names):
    O.mkdir(parents=True, exist_ok=True); v0 = View(0); g = np.load(P / 'work/frozen/clips.npz'); H = (0, -.01, 1.60); want = lambda n: n in names or 'all' in names
    if want('turnaround'): board([[v0.draw('Standing', 0, a, 0, (.03, 0, .92), 1.95, 1000, 920 if a in (90, -90) else 620, t) for a in (0, 90, 180, -90)] for t in 'abc'], O / 'turnaround.png')
    if want('head'): board([[v0.draw('Standing', 0, a, e, H, .46, 760) for a, e in q] for q in (((0, 0), (45, 0), (90, 0)), ((180, 0), (-45, -15), (0, 25)))], O / 'head.png')
    if want('body'): board([[v0.draw('Standing', 0, a, 0, (0, 0, 1.2), .66, 900, 700) for a in (0, 180, 50)], [v0.draw('Standing', 0, a, 0, (0, 0, .46), .96, 900, 700) for a in (0, 180, 60)]], O / 'chest_back_legs.png')
    if want('attack'): board([[v0.draw('Attack', t, 50, 5, (0, -.25, .85), 2.4, 560, 520) for t in q] for q in ((0, .3, .5, .65), (.767, .9, 1.1, 1.4))], O / 'attack_strip.png')
    if want('hands'):
        r = []
        for clip, sec in (('Standing', 0.), ('Walking', .2), ('Running', .3), ('Attack', .5), ('Attack', .767), ('Hit', .4)):
            v0.pose(clip, sec); Q = pose(v0.d, v0.B, clip, sec); jn = [v0.d['nodes'][j]['name'] for j in v0.d['skins'][0]['joints']]; ib = acc(v0.d, v0.B, v0.d['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); i = jn.index('B_R_Finger1') if 'B_R_Finger1' in jn else jn.index('B_R_Hand'); c = (Q[i] @ np.linalg.inv(ib[i]))[:3, 3] @ Cx; r.append(np.hstack([v0.draw(clip, sec, a, e, c, .30, 420) for a, e in ((0, 0), (90, 0), (180, 0))]))
        board([[r[0], r[1]], [r[2], r[3]], [r[4], r[5]]], O / 'hands.png')
    if want('far'):
        rows = []
        for l in range(4): v = v0 if l == 0 else View(l); rows.append([v.draw('Standing', 0, 0, 0, (.03, 0, .92), 1.95, 620, 400), v.draw('Standing', 0, 180, 0, (.03, 0, .92), 1.95, 620, 400), v.draw('Standing', 0, 20, 0, H, .46, 620), v.draw('Running', .3, 40, 0, (0, 0, .9), 1.95, 620, 560), v.draw('Attack', .767, 60, 0, (0, -.3, .8), 2.2, 620, 620), v.draw('Death', .8, 60, 10, (0, .3, .6), 2.2, 620, 620)])
        board(rows, O / 'far_levels.png')
if __name__ == '__main__': sheets(sys.argv[1:])
