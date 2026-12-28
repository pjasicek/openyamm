"""stop_a.py [body] [head] [hands] [path]: the pictures of STOP A into review/claude/stop_a3/: sprite, the mesh of STOP A2, game mesh and detailed mesh in the same views at equal height; head from 1 m; hands; the way of club head and hand in the attack as lines."""
import json
from ren import *
from scipy.spatial import cKDTree
C_ = P / 'export/mm7_m302_c.glb'; OUT = P / 'review/claude/stop_a3'
class High(Fig):
    """detailed mesh on the same skeleton: weights of the nearest game vertices of the same part"""
    def __init__(s, path=C_):
        super().__init__(path); a = np.load(W / 'high.npz'); v, f, t, j, w = [], [], [], [], []; o = 0; J = len(s.names); full = np.zeros((len(s.v), J)); np.add.at(full, (np.arange(len(s.v))[:, None], s.j), s.w)
        for k in [q[:-2] for q in a.files if q.endswith('_v')]:
            x, q = a[k + '_v'] / 1000., a[k + '_f']; m = np.flatnonzero(s.tags == k); d, i = cKDTree(s.v[m]).query(x, min(5, len(m))); g = 1 / (d + 2e-4) ** 2; g /= g.sum(1, keepdims=True); u = np.zeros((len(x), J), 'f4')
            for c in range(g.shape[1]): u += (g[:, c, None] * full[m[i[:, c]]]).astype('f4')
            ji = np.argsort(-u, 1)[:, :4]; wi = np.take_along_axis(u, ji, 1); v.append(x); f.append(q + o); t += [k] * len(x); j.append(ji); w.append(wi / wi.sum(1, keepdims=True)); o += len(x)
        c_ = np.load(W / 'club_high.npz'); s.cv = c_['v'] / 1000.; s.cf = c_['f'].astype(int); s.cn = s.normals(s.cv, s.cf); nc = len(s.cv); s.v = np.vstack(v).astype(float); s.j = np.vstack(j); s.w = np.vstack(w).astype(float); f = np.vstack(f); s.tags = np.array(t); s.n = s.normals(s.v, f); s.f = f; s.F = np.vstack([f, s.cf + len(s.v)]); s.parts = np.r_[s.tags, np.repeat('club', nc)]; u, k = np.unique(s.parts, return_inverse=True); s.col = np.array([lin(PAL[mat_of(x)]) for x in u])[k]
    def normals(s, v, f):
        a, b, c = v[f].transpose(1, 0, 2); n = np.cross(b - a, c - a); return unit(np.column_stack([np.bincount(f.ravel(), weights=q.repeat(3), minlength=len(v)) for q in n.T]))
    def pose(s, M):
        A = (np.array([M[k] for k in s.names]) @ s.ib)[:, :3]; v = np.zeros_like(s.v)
        for i in range(0, len(s.v), 100000): e = slice(i, i + 100000); v[e] = np.einsum('vk,vkab,vb->va', s.w[e], A[s.j[e]], np.c_[s.v[e], np.ones(len(s.v[e]))])
        a = M['Sword']; return np.vstack([v, s.cv @ a[:3, :3].T + a[:3, 3]]), np.vstack([s.normals(v, s.f), s.cn @ a[:3, :3].T])
def views(fig, cams, size, names, clip='Standing', sec=0, only=None):
    X, N = fig.pose(fig.at(clip, sec)); return [label(shot(X, N, fig.F, fig.col, c, size, only=only), n) for c, n in zip(cams, names)]
def sprite(i, H, w, native):
    nat = P.parent / 'mm7_m302'; k = f'm302sa{i}'
    if native: im = Image.open(nat / 'native' / (k + '.png')).convert('RGBA'); q = np.array(im); q[(q == q[0, 0]).all(-1), 3] = 0; im = Image.fromarray(q)
    else: x, y, a, h = json.loads((nat / 'manifest.json').read_text())['frames'][k]['atlas_xywh']; im = Image.open(nat / 'atlas/base_0.png').convert('RGBA').crop((x, y, x + a, y + h))
    im = im.crop(im.getbbox()); im = im.resize((round(im.width * H / im.height), H), Image.NEAREST if native else Image.LANCZOS); b = Image.new('RGB', (w, H + 40), (196, 202, 206)); b.paste(im, ((w - im.width) // 2, 24), im); return label(b, ('native' if native else 'restored') + f' {-45 * i}')
def body(F):
    H, w = 620, 500; rows = [[sprite(i, H, w, n) for i in range(5)] for n in (True, False)]
    for name, f in F.items():
        X, _ = f.pose(f.at('Standing', 0)); m = f.parts != 'club'; lo, hi = X[m, 1].min(), X[m, 1].max(); h = (hi - lo) * (H + 40) / H; rows.append(views(f, [cam(-45 * i, 0, (0, lo + (H / 2 + 4) / H * (hi - lo), 0), h) for i in range(5)], (w, H + 40), [f'{name} {-45 * i}' for i in range(5)]))
    sheet(rows, OUT / 'mesh_five_views.jpg')
def head(F):
    rows = []; az = ((0, 0), (-45, 0), (-90, 0), (-135, 0), (180, 0), (45, 0), (0, -28), (0, 32))
    for name, f in F.items(): M = f.at('Standing', 0); q = M['B_Head'][:3, 3] + M['B_Head'][:3, :3] @ [0, -.03, .02]; r = views(f, [cam(a, e, q, .60, 1.) for a, e in az], (430, 520), [f'{name} {a}/{e}' for a, e in az]); rows += [r]
    sheet(rows, OUT / 'mesh_head_1m.jpg')
def hands(F):
    rows = []
    for S in 'RL':
        for name, f in F.items():
            M = f.at('Standing', 0); Q = M[f'B_{S}_Hand']; R0 = Q[:3, :3]; p = Q[:3, 3] + R0 @ [0, -.055, .01]; bas = np.char.lstrip(f.parts, S); own = np.char.startswith(f.parts, S) & np.isin([mat_of(x) for x in f.parts], ['skin', 'leather', 'stud']) & ~np.isin(f.parts, [S + k for k in ('laces', 'boot', 'leg')]); cs, nm = [], []; z = 1 if S == 'L' else -1
            for a in (90 * z, 35 * z, -35 * z, -90 * z, 180): c = cam(a, 5, (0, 0, 0), .25, 1.); c['eye'] = p + R0 @ c['eye']; c['R'] = R0 @ c['R']; cs.append(c); nm.append(f'{name} {S} {a}')
            row = views(f, cs, (430, 430), nm, only=np.flatnonzero(own[f.F].all(1)))
            if S == 'R': m = own | (f.parts == 'club'); row += views(f, [cs[1], cs[3]], (430, 430), [name + ' with club'] * 2, only=np.flatnonzero(m[f.F].all(1)))
            rows.append(row)
    sheet(rows, OUT / 'mesh_hands.jpg')
def path(F):
    CC = dict(eye=victim(H=2.35, target=(0, .8, .2)), front=cam(0, 4, (0, .85, .2), 2.0), right=cam(-90, 4, (0, .85, .2), 2.0), above=cam(-90, 89, (0, .8, .2), 2.0)); rows = []; s = (560, 600)
    for name, f in F.items():
        t, w = f.world('Attack'); it = np.linalg.norm(f.cv, axis=1).argmax(); tip = np.array([w['Sword'][i, :3, :3] @ f.cv[it] + w['Sword'][i, :3, 3] for i in range(len(t))]); ha = w['Sword'][:, :3, 3]; row = []
        for v, c in CC.items():
            im = views(f, [c], s, [f'{name} {v}'], 'Attack', 20 / 30)[0]; d = ImageDraw.Draw(im)
            for q, base in ((tip, (200, 40, 20)), (ha, (20, 60, 190))):
                x = (q - c['eye']) @ c['R']; z = -x[:, 2]; p = (x[:, :2] / z[:, None] * c['k'] if c['persp'] else x[:, :2] / c['H']) * s[1] * [1, -1] + [s[0] / 2, s[1] / 2]
                for i in range(len(p) - 1): g = 0 if i < 24 else .45; d.line([tuple(p[i]), tuple(p[i + 1])], fill=tuple(int(b * (1 - g) + 190 * g) for b in base), width=3)
                for i in range(0, len(p), 2):
                    r = 6 if i == 20 else 3; d.ellipse([p[i, 0] - r, p[i, 1] - r, p[i, 0] + r, p[i, 1] + r], fill=(20, 20, 20) if i == 20 else base)
                    if q is tip and i in (0, 4, 8, 12, 16, 18, 20, 22, 26, 34, 40): d.text((p[i, 0] + 6, p[i, 1] - 8), str(i), fill=(20, 20, 20), font=FONT)
            row.append(im)
        rows.append(row)
    sheet(rows, OUT / 'attack_path.jpg')
if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); a = sys.argv[1:] or ['body', 'head', 'hands', 'path']; old, new = Fig(W / 'stop_a2_state/mm7_m302_c.glb'), Fig(C_)
    if 'path' in a: path({'STOP A2': old, 'new': new})
    if set(a) & {'body', 'head', 'hands'}:
        F = {'STOP A2': old, 'game mesh': new, 'detailed mesh': High()}
        for k in ('body', 'head', 'hands'):
            if k in a: globals()[k](F)
