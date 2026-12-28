"""Small software renderer for any GLB of this rig (numpy, runs on the bench server): skins one key, true perspective or flat cameras, backfaces culled as in the game.
A GLB is described by <glb>.tags.npy (part name per vertex); without that file the Codex export's work/tags.npy is used."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = Path(__file__).resolve().parent; P = D.parents[1]; W = P / 'work/claude'; sys.path.insert(0, str(D.parent))
from fk import G
REPO = P.parents[2]; CLUB = P / 'export/mm7_m302_club_c.glb'; BEFORE = P / 'work/before_claude/mm7_m302.glb'
PAL = dict(suede='c6b8a0', skin='dbaf90', hair='80563c', knit='51826b', hide='926956', fleece='efe6d2', leather='705040', stud='ddd9ce', dark='30201d', sole='402f29', white='ddd4c6', iris='416375', club='7b6048')
PART = {}
for m, t in dict(knit='shirt sleeve yoke hook cap', hide='vest', fleece='edge armhole cuff wool', skin='throat face nose ear lid palm digit hand', leather='belt laces boot brace', stud='buckle stud rivets', suede='seat leg', sole='sole', hair='brow burn nape beard lock tache', dark='nares pupil', white='eye', iris='iris', club='club').items():
    for k in t.split(): PART[k] = m
def mat_of(t):
    t = str(t); s = t[1:] if t[:1] in 'RL' and t[1:2].islower() else t; s = 'digit' if s.startswith('digit') else s
    return PART.get(s.rstrip('0123456789'), 'skin')
lin = lambda h: (np.frombuffer(bytes.fromhex(h), 'u1') / 255.) ** 2.2
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def geom(g, level=0):
    v, f, n, j, w = [], [], [], [], []; o = 0
    for p in g.j['meshes'][level]['primitives']:
        a = p['attributes']; x = g.acc(a['POSITION']); v.append(x); n.append(g.acc(a['NORMAL'])); f.append(g.acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(x)
        if 'JOINTS_0' in a: j.append(g.acc(a['JOINTS_0']).astype(int)); w.append(g.acc(a['WEIGHTS_0']).astype(float))
    return np.vstack(v).astype(float), np.vstack(f), np.vstack(n).astype(float), np.vstack(j) if j else None, np.vstack(w) if w else None
class Fig:
    """one GLB with its club: pose(clip, second) -> vertices, normals; faces, colours and part names stay fixed"""
    def __init__(s, path=BEFORE, club=True, flat=False):
        s.path = Path(path); s.g = G('', s.path); s.v, f, s.n, s.j, s.w = geom(s.g); t = Path(str(path) + '.tags.npy'); s.tags = np.load(t if t.exists() else P / 'work/tags.npy').astype(str); assert len(s.tags) == len(s.v), (len(s.tags), len(s.v))
        own = s.path.parent / CLUB.name; s.cv, cf, s.cn, *_ = geom(G('', own if own.exists() else CLUB)); s.club = club; s.F = np.vstack([f, cf + len(s.v)]) if club else f; s.parts = np.r_[s.tags, np.repeat('club', len(s.cv))] if club else s.tags
        u, k = np.unique(s.parts, return_inverse=True); s.col = np.array([lin(PAL[mat_of(x)]) for x in u])[k]; sk = s.g.j['skins'][0]; s.names = [s.g.n[i]['name'] for i in sk['joints']]; s.ib = s.g.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); s.cache = {}
    def clips(s): return [a['name'] for a in s.g.j['animations']]
    def world(s, clip):
        if clip not in s.cache: s.cache[clip] = s.g.world(clip)
        return s.cache[clip]
    def at(s, clip, sec):
        t, w = s.world(clip); i = int(np.argmin(abs(t - sec))); return {k: m[i] for k, m in w.items()}
    def pose(s, M):
        A = np.array([M[k] for k in s.names]) @ s.ib; m = np.einsum('vk,vkab->vab', s.w, A[s.j]); v = np.einsum('vab,vb->va', m[:, :3], np.c_[s.v, np.ones(len(s.v))]); n = np.einsum('vab,vb->va', m[:, :3, :3], s.n)
        if s.club: a = M['Sword']; v = np.vstack([v, s.cv @ a[:3, :3].T + a[:3, 3]]); n = np.vstack([n, s.cn @ a[:3, :3].T])
        return v, unit(n)
def look(eye, target, up=(0, 1, 0)):
    z = unit(np.subtract(eye, target).astype(float)); x = unit(np.cross(up, z)); return np.stack([x, np.cross(z, x), z], 1)
def cam(az=0, el=5, target=(0, .7, 0), H=1.6, dist=None, fov=None):
    """flat camera of height H, or with dist a perspective one that shows the height H at the target. az 0 = his front, -90 = his right side (the club), 90 = his left"""
    a, e = np.radians(az), np.radians(el); d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); D_ = dist or 30.; return dict(eye=np.array(target) + d * D_, R=look(np.array(target) + d * D_, target), k=D_ / H, persp=dist is not None, H=H, target=np.array(target, float))
def victim(dist=2.4, target=(0, .62, .1), H=2.1):               # the player's eyes: 160 units over the floor at scale 89.57
    e = np.array([0, 1.786, dist]); return dict(eye=e, R=look(e, target), k=np.linalg.norm(e - target) / H, persp=True, H=H, target=np.array(target, float))
BG = np.array([196, 202, 206.])
def shot(v, n, F, col, c, size=(360, 360), ss=2, cull=True, only=None, light=True):
    w, h = size[0] * ss, size[1] * ss; x = (v - c['eye']) @ c['R']; z = -x[:, 2]
    p = x[:, :2] / np.maximum(z, .05)[:, None] * c['k'] * h if c['persp'] else x[:, :2] / c['H'] * h
    p = p * [1, -1] + [w / 2, h / 2]; f = F if only is None else F[only]; f = f[(z[f] > .06).all(1)] if c['persp'] else f; a, b, d = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]; b, d = b - a, d - a; det = b[:, 0] * d[:, 1] - b[:, 1] * d[:, 0]
    lo = np.maximum(0, np.ceil(p[f].min(1))).astype(int); hi = np.minimum([w - 1, h - 1], np.floor(p[f].max(1))).astype(int); dx, dy = (hi - lo + 1).T; ids = np.flatnonzero(((det < -1e-9) if cull else (abs(det) > 1e-9)) & (dx > 0) & (dy > 0))
    Z = np.full(w * h, np.inf); T = np.full(w * h, -1); BB = np.zeros((w * h, 2)); area = dx[ids] * dy[ids]; cut = np.flatnonzero(np.diff(np.cumsum(area) // 900000)) + 1
    for bl in np.split(ids, cut):
        if not len(bl): continue
        m = dx[bl] * dy[bl]; i = np.repeat(bl, m); q = np.arange(len(i)) - np.repeat(np.cumsum(m) - m, m); px = lo[i, 0] + q % dx[i]; py = lo[i, 1] + q // dx[i]; u, t = px - a[i, 0], py - a[i, 1]; l = (u * d[i, 1] - t * d[i, 0]) / det[i]; r = (t * b[i, 0] - u * b[i, 1]) / det[i]; ok = (l >= -1e-6) & (r >= -1e-6) & (l + r <= 1 + 1e-6)
        i, l, r, k = i[ok], l[ok], r[ok], (py * w + px)[ok]; zz = z[f[i]]; zd = 1 / ((1 - l - r) / zz[:, 0] + l / zz[:, 1] + r / zz[:, 2]) if c['persp'] else (1 - l - r) * zz[:, 0] + l * zz[:, 1] + r * zz[:, 2]
        np.minimum.at(Z, k, zd); s = Z[k] == zd; T[k[s]] = i[s]; BB[k[s]] = np.c_[l[s], r[s]]
    hit = np.flatnonzero(T >= 0); q = f[T[hit]]; B = np.c_[1 - BB[hit].sum(1), BB[hit]]; N = unit(np.einsum('va,vab->vb', B, n[q])); C = np.einsum('va,vab->vb', B, col[q]); img = np.tile((BG / 255) ** 2.2, (w * h, 1)); R = c['R']
    L = lambda d_, s_: s_ * np.maximum(N @ (R @ unit(np.array(d_, float))), 0)
    img[hit] = C * (.30 + L((-.55, .75, .62), .85) + L((.9, .25, .1), .22) + .10 * N[:, 1])[:, None] + (.02 * np.maximum(N @ (R @ unit(np.array([-.35, .5, 1.]))), 0) ** 24)[:, None]
    zi = np.where(np.isfinite(Z), Z, 1e3).reshape(h, w); sh = np.zeros((h, w)); px_m = c['H'] / h                # hollows and overlaps get a soft dark rim, else clay hides them
    for r in (.006, .018, .045):
        u = max(1, int(r / px_m))
        for ax in (0, 1):
            for d_ in (-u, u): dz = zi - np.roll(zi, d_, ax); sh += np.clip(dz / r - .5, 0, 1) * np.clip(1.2 - dz / .12, 0, 1)
    img = img.reshape(h, w, 3) * np.exp(-.075 * sh * (zi < 900))[..., None]; im = Image.fromarray((np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype('u1')); return im.resize(size, Image.LANCZOS) if ss > 1 else im
try: FONT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except OSError: FONT = ImageFont.load_default()
def label(im, t, hot=False): ImageDraw.Draw(im).text((6, 4), t, fill=(200, 30, 20) if hot else (30, 36, 52), font=FONT); return im
def sheet(rows, out, gap=4):
    w = max(sum(i.width + gap for i in r) for r in rows); h = sum(max(i.height for i in r) + gap for r in rows); im = Image.new('RGB', (w, h), (110, 114, 118)); y = 0
    for r in rows:
        x = 0
        for i in r: im.paste(i, (x, y)); x += i.width + gap
        y += max(i.height for i in r) + gap
    Path(out).parent.mkdir(parents=True, exist_ok=True); im.save(out, quality=92); print(out, im.size); return im
