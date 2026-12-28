"""boards.py <body|head|hands|web|clips|blow|trace|all>: the pictures for the lead in review/stopA/. Models in grey are skinned here (numpy), the old one is read from its GLB; nothing is painted."""
import sys, json, struct
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as Ro
import rt
from geo import *
from tear import border
OUT = P / 'review/stopA'; OUT.mkdir(parents=True, exist_ok=True); r = rt.Rig('work/rig.npz'); c = np.load(P / 'work/clips.npz'); PN = [str(x) for x in r.g['parts']]; F = r.g['f']; COL = r.g['col'][r.g['part']]; GREY = np.array([.66, .64, .61]); DARK = {'Mouth': .30, 'Belt': .55, 'Vest': .60, 'VestIn': .42, 'TrousersIn': .5, 'Trousers': .75, 'Web': .92, 'Spine1': .5, 'Spine2': .5, 'Spine3': .5, 'Eye': 1.2, 'Tongue': .6, 'GumUp': .5, 'GumLow': .5, 'TeethUp': 1.4, 'TeethLow': 1.4, 'Teeth': 1.4, 'TeethU': 1.4, 'TeethL': 1.4, 'Clasp': 1.2, 'Thong0': .4, 'Thong1': .4, 'Gum': .5}
FT = ImageFont.load_default(size=26); K = 187 * .008735
tone = lambda n: np.clip(GREY * DARK.get(n.split('.')[0], 1.), 0, 1)
CLAY = np.array([tone(n) for n in PN])[r.g['part']]
def pose(clip, f): return r.skin(c[clip + '|R'][f:f + 1], c[clip + '|p'][f:f + 1])[0]
def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1'))
def label(im, t, at=(8, 6)): ImageDraw.Draw(im).text(at, t, fill=(255, 235, 140), font=FT); return im
def grid_(rows, out, pad=6):
    W_ = max(sum(i.width + pad for i in q) for q in rows); H_ = sum(max(i.height for i in q) + pad for q in rows); o = Image.new('RGB', (W_, H_), (20, 20, 22)); y = 0
    for q in rows:
        x = 0
        for i in q: o.paste(i, (x, y)); x += i.width + pad
        y += max(i.height for i in q) + pad
    o.save(OUT / out); print(OUT / out, o.size)
def detailed():
    """the detailed mesh in the standing pose: every point follows the game mesh's nearest points of the same part"""
    o = []; KEEP = {}; kin_ = lambda n: n.split('.')[0].rstrip('123') + ('.' + n.split('.')[1] if '.' in n else '')
    lowp = {n: np.nonzero(r.g['part'] == i)[0] for i, n in enumerate(PN)}; R, p = c['Standing|R'][0], c['Standing|p'][0]; A = R @ r.BR.transpose(0, 2, 1); T = p - np.einsum('jab,jb->ja', A, r.Bp)
    for fn in ('skin', 'garments', 'parts'):
        m = Mesh.load(P / f'work/{fn}.npz')
        if fn == 'skin':
            from lids import socket
            for s in 'LR': e = m.p['Eye.' + s][0]; m.p['Skin'] = (*socket(m.p['Skin'][0], tri(m.p['Skin'][1]), (e.min(0) + e.max(0)) / 2, 1 if s == 'L' else -1, 60), m.p['Skin'][2])
        for n, (v, f, _) in m.p.items():
            if fn == 'parts' and n in ('Skin', 'Eye.L', 'Eye.R'): continue
            if n in ('Eye.L', 'Eye.R'): v, f, _ = Mesh.load(P / 'work/low.npz').p[n]
            q = lowp.get(n) if n in lowp else None
            if q is None: b = {'TeethU': 'TeethUp', 'TeethL': 'TeethLow'}.get(n, n.split('.')[0]); q = lowp.get(b, np.nonzero(r.W[:, [r.ix['B_Head'], r.ix['B_Jaw']]].sum(1) > .5)[0])
            if n in ('VestIn', 'Vest'): q = np.r_[lowp['Vest'], lowp['VestIn']]
            if n.endswith('In') and n[:-2] in KEEP and len(KEEP[n[:-2]]) == len(v): W = KEEP[n[:-2]]      # the lining goes with its outer sheet
            else: d, i = cKDTree(r.V[q]).query(v, k=6); w = 1 / (d + .002) ** 2; w /= w.sum(1, keepdims=True); W = np.einsum('vk,vkj->vj', w, r.W[q][i])
            if n == 'Vest': dk, ik = cKDTree(m0[0]).query(v); near_ = np.clip((v[:, 2] - 1.22) / .12, 0, 1) * np.clip((.040 - dk) / .015, 0, 1) * (v[:, 1] < .03); W = W * (1 - near_)[:, None] + m0[1][ik] * near_[:, None]      # where it lies on the chest it moves with the skin under it
            if n == 'Skin': m0 = (v, W)
            KEEP[n] = W; f = tri(f)
            if n == 'Skin':                                    # skin well under a garment is left out, as in the game mesh
                g_ = Mesh.load(P / 'work/garments.npz').p; bad = np.zeros(len(v), bool)
                for b in ('Vest', 'Trousers'): gv, gf = g_[b][0], tri(g_[b][1]); bv = gv[np.unique(np.concatenate(border(gf)))]; bad |= (cKDTree(gv).query(v)[0] < .035) & (cKDTree(bv).query(v)[0] > .030) & (((v[:, 2] < 1.03) & (v[:, 2] > np.where(v[:, 0] > 0, .44, .64))) if b == 'Trousers' else ((v[:, 2] > 1.34) & (v[:, 2] < 1.50) & (v[:, 1] < .0)))
                f = f[~bad[f].any(1)]
            o.append((np.einsum('vj,jab,vb->va', W, A, v, optimize=True) + W @ T, f, tone(n)))
    n0 = np.cumsum([0] + [len(x[0]) for x in o]); return np.vstack([x[0] for x in o]), np.vstack([x[1] + k for x, k in zip(o, n0)]), np.vstack([np.tile(x[2], (len(x[0]), 1)) for x in o])
def old(clip='Standing', t=0.):
    """the installed model, read only"""
    b = open('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models/mm8_m468.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); B = b[28 + n:]; Ty = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4', 5122: '<i2', 5120: 'i1'}; Kd = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
    def acc(i): q = d['accessors'][i]; v = d['bufferViews'][q['bufferView']]; y = np.dtype(Ty[q['componentType']]); k = Kd[q['type']]; x = np.ndarray((q['count'], k), y, B, v.get('byteOffset', 0) + q.get('byteOffset', 0), (v.get('byteStride', y.itemsize * k), y.itemsize)).astype(float); return x / {5123: 65535, 5121: 255, 5122: 32767, 5120: 127}[q['componentType']] if q.get('normalized') else x
    N = d['nodes']; par = {k: i for i, x in enumerate(N) for k in x.get('children', [])}; an = next(a for a in d['animations'] if a['name'] == clip); L = {i: [np.array(x.get('translation', [0, 0, 0]), float), np.array(x.get('rotation', [0, 0, 0, 1]), float), np.array(x.get('scale', [1, 1, 1]), float)] for i, x in enumerate(N)}
    for h in an['channels']: s = an['samplers'][h['sampler']]; ti = acc(s['input'])[:, 0]; v = acc(s['output']); k = min(np.searchsorted(ti, t - 1e-4), len(ti) - 1); L[h['target']['node']][{'translation': 0, 'rotation': 1, 'scale': 2}[h['target']['path']]] = v[k]
    M = {}
    def w(i):
        if i not in M: m = np.eye(4); m[:3, :3] = Ro.from_quat(L[i][1]).as_matrix() * L[i][2]; m[:3, 3] = L[i][0]; M[i] = w(par[i]) @ m if i in par else m
        return M[i]
    i0 = next(i for i, x in enumerate(N) if 'mesh' in x and 'skin' in x and 'LOD' not in x.get('name', '').replace('LOD0', '')); sk = d['skins'][N[i0]['skin']]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); J = np.array([w(j) for j in sk['joints']]) @ IB; V, G, o = [], [], 0
    for p in d['meshes'][N[i0]['mesh']]['primitives']: a = p['attributes']; v = acc(a['POSITION']); W = acc(a['WEIGHTS_0']); W /= W.sum(1, keepdims=True); I = acc(a['JOINTS_0']).astype(int); V.append(np.einsum('vk,vkab,vb->va', W, J[I], np.c_[v, np.ones(len(v))])[:, :3]); G.append(acc(p['indices'])[:, 0].astype(int).reshape(-1, 3) + o); o += len(v)
    V = np.vstack(V); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); return V, np.vstack(G), np.tile(GREY, (len(V), 1))
def native(n, h, wh=None):
    im = Image.open(P / f'work/native_png/{n}.png').convert('RGBA'); a = np.asarray(im)[..., 3] > 0; y = np.nonzero(a.any(1))[0]; x = np.nonzero(a.any(0))[0]; im = im.crop((x[0], y[0], x[-1] + 1, y[-1] + 1)); return im
def put_native(n, res, wid, size, cz=.82):
    """a sprite at the scale of the renders: 8.735 mm a pixel"""
    im = native(n, 0); k = .008735 * res / size; im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (wid, res), (105, 105, 105)); o.paste(im, ((wid - im.width) // 2, round(res / 2 + cz * res / size) - im.height), im); return o
FIVE = [(0, 0), (-45, 0), (-90, 0), (-135, 0), (180, 0)]
def body():
    S, res, wh = 1.85, 900, .74; wid = int(res * wh); D = detailed(); G = (pose('Standing', 0), F, CLAY); O = old(); print('old height', O[0][:, 2].max() - O[0][:, 2].min()); z0 = O[0][:, 2].min(); O = ((O[0] - [0, 0, z0]) * K / (O[0][:, 2].max() - z0), O[1], O[2]); rows = [[label(put_native(f'm468sa{i}', res, wid, S), 'native sprite' if i == 0 else '') for i in range(5)]]
    for nm, (v, f, col) in (('detailed mesh, %d points' % len(D[0]), D), ('game mesh, %d triangles' % len(F), G), ('installed model', O)):
        cx = lambda az: np.array([(v[:, 0].max() + v[:, 0].min()) / 2, (v[:, 1].max() + v[:, 1].min()) / 2, .82]); rows.append([label(img(view(v, f, col, az, el, cx(az), S, res, wh=wh, cull=nm[0] == 'g')), nm if az == 0 else '') for az, el in FIVE])
    grid_([rows[0], rows[2]], '1a_body_game.png'); grid_([rows[1], rows[3]], '1b_body_detailed_installed.png')
def head():
    D = detailed(); G = (pose('Standing', 0), F, CLAY); e = G[0][np.isin(np.array([n.split('.')[0] for n in PN])[r.g['part']], ['Eye'])].mean(0); at = e + [0, .05, -.03]; V7 = [(0, 0), (-40, 0), (-90, 0), (90, 0), (180, 0), (0, 60)]; res = 760; rows = []
    for nm, (v, f, col) in (('game mesh, from 1 m', G), ('detailed mesh', D)): rows.append([label(img(view(v, f, col, az, el, at, .40, res, persp=1.0, cull=nm[0] == 'g')), nm if i == 0 else '') for i, (az, el) in enumerate(V7)])
    sp = []
    for i in (0, 1, 2, 4): im = native(f'm468sa{i}', 0); h = im.crop((0, 0, im.width, 46)); k = .008735 * res / .40; h = h.resize((round(h.width * k), round(h.height * k)), Image.NEAREST); o = Image.new('RGB', (h.width, h.height), (105, 105, 105)); o.paste(h, (0, 0), h); sp.append(o)
    m = Image.open(P / 'review/lead_native/masters.png').convert('RGB'); m = m.crop((0, int(m.height * .62), int(m.width * .725), m.height)); m = m.resize((round(m.width * 760 / m.height), 760)); grid_(rows, '2a_head.png'); grid_([sp, [m]], '2b_head_native_masters.png')
def hands():
    X = pose('Standing', 0); p = c['Standing|p'][0]; res = 560; rows = []; four = [('front', 0, 0), ('his left', 90, 0), ('back', 180, 0), ('his right', -90, 0)]
    D = detailed()
    for b, nm, s in (('B_R_Hand', 'right hand', .30), ('B_L_Hand', 'left hand', .30), ('B_R_Foot', 'right foot', .36), ('B_L_Foot', 'left foot', .36)):
        i = r.ix[b]; at = p[[i] + [r.ix[n] for n in r.NM if n.startswith(b[:4]) and ('Finger' in n if 'Hand' in b else 'Toe' in n)]].mean(0); sel = lambda V_, F_: F_[(np.linalg.norm(V_[F_].mean(1) - at, axis=1) < s * .62)]
        rows.append([label(img(view(X, sel(X, F), CLAY, az, el, at, s, res)), f'{nm}, {t}' if k == 0 else t) for k, (t, az, el) in enumerate(four)] + [label(img(view(D[0], sel(D[0], D[1]), D[2], az, el, at, s, res)), 'detailed' if k == 0 else '') for k, (t, az, el) in enumerate(four[:3:2])])
    grid_(rows[:2], '3a_hands.png'); grid_(rows[2:], '3b_feet.png')
def web():
    rows = []; res = 620
    for clip, f, az, el, b in (('Standing', 0, -115, 0, 'B_R_Forearm'), ('Standing', 0, 180, 0, 'B_L_Forearm'), ('Fidget', 30, 0, 0, 'B_R_Forearm'), ('Fidget', 30, 180, 0, 'B_R_Forearm'), ('Attack', 10, -35, 0, 'B_R_Forearm'), ('Attack', 17, 35, 0, 'B_L_Forearm'), ('Cast', 13, 0, 0, 'B_L_Forearm'), ('Jog', 7, 90, 0, 'B_L_Forearm')): X = pose(clip, f); at = c[clip + '|p'][f, r.ix[b]]; rows.append(label(img(view(X, F, COL, az, el, at, .75, res, cull=True)), f'{clip} {f}'))
    grid_([rows[:4], rows[4:]], '4x_webbing.png')
def clips():
    for n in ('Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death'):
        N_ = len(c[n + '|R']); k = {'Attack': 18, 'Death': 18, 'Cast': 16, 'Fidget': 14, 'Standing': 6}.get(n, 12); fr = np.unique(np.linspace(0, N_ - 1 - (n in ('Walk2', 'Jog', 'Sprint', 'Standing')), k).round().astype(int)); res, wh = (300, .95) if n != 'Death' else (300, 1.25); rows = []; h = (len(fr) + 1) // 2
        for part in (fr[:h], fr[h:]):
            for vn, az in (('front', 0), ('his right side', -90)): rows.append([label(img(view(pose(n, f), F, COL, az, 0, np.array([0, -.10 if n != 'Death' else -.35 * (az != 0), .85 if n != 'Death' else .80]), 2.15 if n != 'Death' else 2.0, res, wh=wh, cull=True)), f'{n} {f}' + (f'  {vn}' if i == 0 else '')) for i, f in enumerate(part)])
        grid_(rows, f'4_{n}.png', 2)
def blow():
    n = 'Attack'; V_ = np.array([0, -1.45, 1.45]); res = 420; a = []; b = []
    for f in range(4, 27): X = pose(n, f); t = f'{f}' + (' HIT' if f == 15 else ''); a.append(label(img(view(X, F, COL, 0, 4, np.array([0, -.30, 1.15]), 1.55, res, wh=1.2, cull=True, persp=1.35)), t)); b.append(label(img(view(X, F, COL, -90, 0, np.array([0, -.25, .95]), 2.1, 300, cull=True)), t))
    grid_([a[i:i + 6] for i in range(0, len(a), 6)], '4b_blow_from_victims_eyes.png', 2)
def trace():
    n = 'Attack'; p = c[n + '|p']; res = 900; cells = []
    for nm, az, el, at, S in (('front, as the victim sees it', 0, 0, (0, 0, .95), 2.2), ('his right side', -90, 0, (0, -.25, .95), 2.2), ('from above', 0, 89.9, (0, -.30, 1.), 2.2)):
        X = pose(n, 15); at = np.array(at, float); im = img(view(X, F, COL * .75, az, el, at, S, res, cull=True)); g = ImageDraw.Draw(im); a, e = math.radians(az), math.radians(el); d = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)]); rr = np.array([math.cos(a), math.sin(a), 0]); u = np.cross(d, rr); P2 = lambda q: (res / 2 + (q - at) @ rr * res / S, res / 2 - (q - at) @ u * res / S)
        for b, col in (('B_R_Finger33', (255, 120, 60)), ('B_L_Finger33', (90, 190, 255))):
            q = p[:, r.ix[b]]; pt = [P2(x) for x in q]; g.line(pt, fill=col, width=3)
            for f, (x, y) in enumerate(pt):
                R_ = 7 if f == 15 else 3; g.ellipse((x - R_, y - R_, x + R_, y + R_), fill=(255, 255, 255) if f == 15 else col)
                if f % 3 == 0 and f < 27: g.text((x + 6, y - 6), str(f), fill=col, font=ImageFont.load_default(size=17))
        cells.append(label(im, nm + ': right claw orange, left blue, white = hit (frame 15)'))
    grid_([cells], '4c_blow_traced.png')
for q in (['body', 'head', 'hands', 'web', 'clips', 'blow', 'trace'] if sys.argv[1] == 'all' else sys.argv[1].split(',')): globals()[q]()
