"""far_spec.py: what each far level keeps, part by part (see far_geo.py). S: per part (columns, rows) or triangles, for LOD1, LOD2, LOD3; the shadow copies take the row SH and no ornaments. Change the numbers here only."""
from far_geo import *
C = 'c'; O = 'o'                 # closed ring / open strip
GR = dict(                       # part: (old columns, old rows, closed, LOD1, LOD2, LOD3)   None = not there
    Skirt=(60, 10, C, (30, 7), (20, 5), (14, 4)), SkirtIn=(30, 4, C, None, None, None), Belt=(22, 7, C, (12, 4), (9, 3), (8, 3)), Core=(10, 5, C, (6, 3), (5, 3), None), NeckPad=(8, 5, O, (5, 2), None, None),
    Coif=(21, 9, O, (11, 5), (7, 4), (5, 3)), CoifIn=(11, 5, O, (6, 3), None, None), Dome=(12, 3, C, (8, 3), (6, 2), (5, 2)))
GR['Trim.neck'] = (16, 6, C, (10, 3), (8, 2), None); GR['Plate.front'] = (15, 8, O, (8, 5), (6, 4), (4, 3)); GR['Plate.back'] = (15, 7, O, (8, 4), (6, 3), (4, 2)); GR['Tier.two'] = (19, 4, O, (11, 3), (7, 2), (5, 2)); GR['Tier.three'] = (18, 3, C, (12, 3), (9, 2), (8, 2)); GR['Tier.shelf'] = (32, 2, C, (12, 2), None, None); GR['Tier.shelf1'] = (16, 2, O, (8, 2), None, None); GR['Crown.band'] = (24, 8, C, (12, 4), (8, 3), (6, 2)); GR['Crown.in'] = (24, 2, C, (12, 2), (8, 2), None)
for S in 'LR': GR.update({f'Wing.{S}': (22, 3, C, (13, 3), (8, 3), (6, 2)), f'Niche.{S}': (14, 3, C, (6, 2), (5, 2), (4, 2)), f'Sleeve.{S}': (12, 10, C, (8, 5), (6, 3), (5, 2)), f'Cuff.{S}': (14, 5, C, (9, 3), (7, 2), (5, 2)), f'CuffIn.{S}': (14, 3, C, None, None, None), f'Leg.shin.{S}': (6, 3, C, (5, 2), (4, 2), (3, 2)), f'Plug.cuff.{S}': (13, 2, C, (6, 2), None, None)})
TR = {'Trim.arch1': (19, O, (12, 3), (8, 2), (5, 2)), 'Trim.arch2': (32, C, (18, 3), (12, 2), (8, 2))}          # pipes: old stations, closed, (stations, mode)
for S in 'LR': TR.update({f'Trim.armf.{S}': (9, O, (5, 3), (4, 2), None), f'Trim.armb.{S}': (9, O, (5, 3), None, None), f'Trim.wing.{S}': (22, C, (14, 3), (10, 2), (7, 2))})
RN = {}
for S in 'LR': RN.update({f'Trim.elbow.{S}': (14, (8, 3), (6, 2), (5, 2)), f'Trim.wrist.{S}': (14, (8, 2), (6, 2), None)})
SL = {'Skull': (318, 112, 58), 'Jaw': (48, 20, 14), 'Jaw.ramus.L': (18, 6, None), 'Jaw.ramus.R': (18, 6, None), 'Teeth.up': (28, None, None), 'Teeth.low': (24, None, None), 'Throat Throat.back': (26, 12, 8), 'Eye': (20, 8, 4), 'Shoe.L': (40, 15, 10), 'Shoe.R': (40, 15, 10), 'Under.crown': (12, 6, None), 'Blade.L': (44, 14, None), 'Blade.R': (44, 14, None)}
HAND = (dict(segs=(0, .27, .55, .8, 1.), k=4, palm=22), dict(segs=(0, .5, 1.), left=(0, .3, .62, 1.), k=3, palm=9, cap=False), dict(segs=(0, 1.), left=(0, .45, 1.), k=3, palm=6, cap=False))
def arms(L, l):
    for S in 'LR':
        h, u, r = f'Bone.humerus.{S}', f'Bone.ulna.{S}', f'Bone.radius.{S}'
        if l == 1: bar(L, h, [(0, 0), (0, .3), (0, .7), (0, 1)], 5, h); bar(L, u, [(0, 0), (0, .45), (0, 1)], 4, u); bar(L, r, [(0, 0), (0, 1)], 4, r); slim(L, f'Sinew.upperarm.{S}', 12)
        elif l == 2: bar(L, h, [(0, 0), (0, .5), (0, 1)], 3, h, cap=False); bar(L, u, [(0, 0), (0, 1)], 3, u, 1.1, cap=False)
        else: bar(L, h, [(0, 0), (0, 1)], 3, h, cap=False); bar(L, u, [(0, 0), (0, 1)], 3, u, 1.2, cap=False)
def fingers(L, q):
    for S in 'LR':
        slim(L, f'Hand.carpus.{S}', q['palm'])
        for f in range(1, 6): n = 3 if f == 1 else 4; bar(L, ' '.join(f'Hand.f{f}{i}.{S}' for i in range(n)), [(min(int(x), n - 1), x - min(int(x), n - 1)) for x in np.array(q.get('left', q['segs']) if S == 'L' else q['segs']) * n], q['k'], f'Hand.f{f}.{S}', q.get('grow', 1.), cap=q.get('cap', True))
def crown(L, way):
    """the eight spikes are extruded blocks: six levels (foot, waist, neck, shoulder, head, bevel) of four corners. way 1: a block of three storeys; 2: its outer face in two storeys and one side blade; 3: one leaf and one blade"""
    name = 'Crown.prong'; i = I(name); X = V[i].reshape(8, 52, 3)[:, :24].reshape(8, 4, 6, 3); hd = W[i[0]]; gr = ids(name, 'Pearl', 'Crown.band')          # corners: outer left, outer right, inner left, inner right
    for q in range(8):
        a, b, c, d = X[q]; low = np.array([0, 0, .006 if way < 3 else .02]); ax_ = X[q].mean((0, 1)); up = np.array([0, 0, 1.])
        if way == 1:
            k = [0, 2, 3, 5]; R_ = np.stack([a[k], b[k], d[k], c[k]], 1); R_[0] -= low; R_[2] = R_[2] * .5 + R_[1] * .5 + (R_[2] - R_[1]) * .5; R_[3, :, 2] = a[5, 2]; v = R_.reshape(-1, 3); f = np.vstack([tri(quads(4, 4, False, True), v), [(12, 13, 14), (12, 14, 15)]]); L.add(f'{name}.{q}', v, f, np.repeat(hd[None], len(v), 0), gr, n=flat(v, f, ax_))
        else:
            k = [2, 4] if way == 2 else [4]; m0, m1 = (a * .7 + c * .3), (b * .7 + d * .3); v, f = [], []
            def quad(p0, p1, p2, p3): n = len(v); v.extend([p0, p1, p2, p3]); f.extend([(n, n + 1, n + 2), (n, n + 2, n + 3)])
            top = up * (a[5, 2] - a[4, 2])
            if way == 2: h = up * (m0[3, 2] - m0[2, 2] + .002); quad(m0[0] * .4 + m0[1] * .6 - low, m1[0] * .4 + m1[1] * .6 - low, m1[2] + h, m0[2] + h); quad(m0[3], m1[3], m1[4] + top, m0[4] + top)
            else: quad(m0[1] - low, m1[1] - low, m1[4] + top, m0[4] + top)
            o, u = (a + b) / 2, (c + d) / 2; quad(o[1] - low, u[1] - low, u[4] + top, o[4] + top); v, f = np.array(v), np.array(f); L.add(f'{name}.{q}', v, f, np.repeat(hd[None], len(v), 0), gr, out=ax_ * [.6, .6, 1])
def flat(v, f, c):
    """flat faces, turned away from c (f is turned in place)"""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m = ((v[f].mean(1) - c) * n).sum(1) < 0; f[m] = f[m][:, ::-1]; n[m] *= -1; return np.repeat(un(n)[:, None], 3, 1)
def buckle(L, n):
    """the buckle: a cushion of n x n points in the size of the round plate, its middle as high as the knot; the knot is in the texture"""
    d, k = V[I('Knot.disc')], V[I('Knot.lace')]; w = W[I('Knot.disc')].mean(0); lo, hi = np.minimum(d.min(0), k.min(0)), np.maximum(d.max(0), k.max(0)); a = np.linspace(-1, 1, n); x, z = np.meshgrid(a, a); y = np.percentile(d[:, 1], 40) + (np.percentile(k[:, 1], 30) - np.percentile(d[:, 1], 40)) * (1 - np.maximum(np.abs(x), np.abs(z)) ** 2 if n > 2 else x * 0 + .6); s = 1 - .14 * (np.abs(x * z) > .9) if n > 2 else x * 0 + .95
    v = np.stack([(lo[0] + hi[0]) / 2 + x * s * (hi[0] - lo[0]) / 2, y, (lo[2] + hi[2]) / 2 + z * s * (hi[2] - lo[2]) / 2], -1).reshape(-1, 3); f = tri(quads(n, n, False, False), v); L.add('Knot.disc', v, f, np.repeat(w[None], len(v), 0), ids('Knot.disc', 'Knot.lace'), out=v.mean(0) + [0, .3, 0])
    i = np.arange(n * n).reshape(n, n); q = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]; m = len(q); b = v[q].copy(); b[:, 1] = -.094; e = np.vstack([v[q], b]); f = tri(np.array([(k, (k + 1) % m, (k + 1) % m + m, k + m) for k in range(m)]), e); L.add('Knot.disc', e, f, np.repeat(w[None], len(e), 0), ids('Knot.disc'), out=e.mean(0))          # its edge, down into the belt
AT = {'Tier.two': ((0, 1, 2, 4, 7, 9, 11, 14, 16, 17, 18), (0, 1, 2, 4, 9, 14, 16, 17, 18), (0, 1, 3, 9, 15, 17, 18))}          # columns taken as they are: its ends turn back at the flanks, a mean cut them off (164 mm half width became 121)
def reach(L, r, d):
    """the last part added, a grid with r rows: both ends d metres longer, so that they stand inside the gold rings"""
    v = L.v[-1].reshape(-1, r, 3); a = un(v[:, 0].mean(0) - v[:, -1].mean(0)); v[:, 0] += a * d; v[:, -1] -= a * d
def lid(L, g):
    """LOD3 has no lining: a dark sheet across the skirt just inside the hem, else the fall shows bright mail where LOD0 is black. g: the far skirt, columns x rows; stands on the skirt's own points"""
    m, r = g.shape[:2]; w = L.w[-1].reshape(m, r, -1); t = .72; v = g[:, -2] * (1 - t) + g[:, -1] * t; c = v.mean(0); v = c + (v - c) * .82; ww = w[:, -2] * (1 - t) + w[:, -1] * t; o = np.vstack([v, c]); L.add('SkirtIn', o, np.array([(k, (k + 1) % m, m) for k in range(m)]), np.vstack([ww, ww.mean(0)]), ids('SkirtIn'), out=c + [0, 0, .3], src=np.vstack([V[I('SkirtIn')[np.arange(m) * 4 % len(I('SkirtIn'))]], V[I('SkirtIn')[0]]]))
def dome(L, g):
    """the cap on the dome (all of it rides on the head): LOD0 closes its top ring with one point. g: the far grid, columns x rows"""
    i = I('Dome'); X = g[:, 0]; m = len(X); v = np.vstack([X, V[i[36]]]); L.add('Dome', v, np.array([(k, (k + 1) % m, m) for k in range(m)]), np.repeat(W[i[36]][None], m + 1, 0), ids('Dome'), out=v.mean(0) - [0, 0, .1])
def build(lv, L):
    sh = lv[0] == 's'
    if lv[0] == 'w': return staff(L, int(lv[1]))
    l = {'s0': 1, 's1': 2, 's2': 3, 's3': 3}[lv] if sh else int(lv[0]); j = l - 1; low = lv[-1] == 'b'          # 1b 2b 3b: the refused step below, about a fifth fewer triangles, only to see what breaks
    fewer = lambda t: t if not low or t is None else (max(4, round(t[0] * .74)), t[1]); less = lambda t: t if not low or t is None else max(4, round(t * .68)); _ = ('Teeth', 'Eye', 'Knot', 'Strap', 'Under', 'Pearl', 'Tier.shelf', 'CoifIn', 'SkirtIn', 'CuffIn', 'Plug', 'Niche', 'NeckPad', 'Core', 'Trim', 'Crown.in', 'Jaw.ramus', 'Sinew') if sh else ()
    if sh: return shadow(L, lv)
    for n, (a, b, c, *t) in GR.items():
        if t[j]: e = AT.get(n, (None,) * 4)[min(j + low, 2)]; q = fewer(t[j]) if e is None else (len(e), t[j][1]); v = grid(L, n, a, b, *q, at=e, soft=1. if e is None else 0, rat=((0, 2.5, 5), (.8, 4), (.8, 4))[j] if n == 'Trim.neck' else (1., 2) if n[:8] == 'Leg.shin' and l == 3 else None, ca=c == C, idx=I(n)[:a * b], full=c == C and n not in ('Core',), grp=GRP.get(n), shrink=.95 if n == 'Crown.in' else (.8, .6, 1)[j] if n == 'Core' else {'Dome': (0, .94, .87)[j], 'Crown.band': 1.025}.get(n, 1.) if j else 1.); lid(L, v.reshape(*q, 3)) if n == 'Skirt' and l == 3 else dome(L, v.reshape(*q, 3)) if n == 'Dome' else reach(L, q[1], .006) if n[:5] == 'Cuff.' else None
    for n, (a, c, *t) in TR.items():
        if t[j]: pipe(L, n, a, *fewer(t[j]), closed=c == C)
    for n, (a, *t) in RN.items():
        if t[j]: ring4(L, n, a, *fewer(t[j]), V[I('Cuff.' + n[-1])].mean(0))
    for n, t in SL.items():
        if t[j]: slim(L, n, less(t[j]), grp={'Skull': 'Skull Teeth.up', 'Jaw': 'Jaw Teeth.low Jaw.ramus.L Jaw.ramus.R'}.get(n) if l > 1 else None)
    if l < 3: grid(L, 'SkirtIn', 60, 10, 30 if l == 1 else 20, 2, ca=True, idx=I('Skirt')[:600], full=True, rat=(7.5, 9) if l == 1 else (6.75, 9), grp=('SkirtIn', 'SkirtEdge'), out=-.007, turn=True)
    for S in 'LR': grid(L, f'WingIn.{S}', 22, 3, *GR[f'Wing.{S}'][3 + j], ca=True, idx=I(f'Wing.{S}')[:66], full=True, grp=(f'WingIn.{S}',), out=-(.005, .006, .007)[j], turn=True)
    for S in 'LR': m, a = ((9, (0, 2, 4)), (7, (0, 4)), (5, (0, 4)))[j]; grid(L, f'CuffIn.{S}', 14, 5, m, 2, ca=True, idx=I(f'Cuff.{S}')[:70], full=True, rat=a, grp=(f'CuffIn.{S}',), shrink=(.92, .90, .88)[j], turn=True); reach(L, len(a), .005)
    buckle(L, (3, 2, 2)[j]); arms(L, l); fingers(L, HAND[min(j + low, 2)]); crown(L, min(l + low, 3))
GRP = {'Crown.band': ('Crown.band', 'Pearl')}          # small things that a level leaves out come through in the texture
SHG = dict(          # shadow copies: 1200 / 1000 / 600 / 350: outline only, a little inside the seen surface
    s0=dict(inn=.004, Skirt=(24, 6), Belt=(12, 3), Coif=(9, 4), Dome=(7, 2), F=(8, 4), B=(8, 3), T2=(9, 2), T3=(10, 2), Band=(10, 2), Wing=(11, 3), Sl=(7, 4), Cu=(8, 2), Shin=(4, 2), Skull=110, Jaw=24, Shoe=24, Blade=26, crown=2, hand=dict(segs=(0, .3, .62, 1.), k=3, palm=12, cap=False), arm=2),
    s1=dict(inn=.005, Skirt=(20, 5), Belt=(10, 3), Coif=(8, 3), Dome=(6, 2), F=(7, 3), B=(7, 3), T2=(8, 2), T3=(8, 2), Band=(8, 2), Wing=(9, 3), Sl=(6, 4), Cu=(7, 2), Shin=(4, 2), Skull=80, Jaw=18, Shoe=18, Blade=18, crown=2, hand=dict(segs=(0, .35, 1.), k=3, palm=10, cap=False), arm=2),
    s2=dict(inn=.007, Skirt=(14, 4), Belt=(8, 2), Coif=(6, 3), Dome=(5, 2), F=(5, 3), B=(5, 2), T2=(6, 2), T3=(6, 2), Band=(6, 2), Wing=(7, 2), Sl=(5, 3), Cu=(5, 2), Shin=(3, 2), Skull=48, Jaw=12, Shoe=12, Blade=8, crown=1, hand=dict(segs=(0, 1.), k=3, palm=6, cap=False), arm=3),
    s3=dict(inn=.010, Skirt=(10, 3), Belt=(6, 2), Coif=(5, 2), Dome=(4, 2), F=(4, 2), B=(4, 2), T2=(5, 2), T3=(5, 2), Band=(5, 2), Wing=(6, 2), Sl=(4, 2), Cu=(4, 2), Shin=(3, 2), Skull=28, Jaw=8, Shoe=8, Blade=4, crown=1, hand=None, arm=3))
def shadow(L, lv):
    q = SHG[lv]; g = lambda n, a, b, t, c: grid(L, n, a, b, *t, ca=c, idx=I(n)[:a * b], out=-(q['inn'] + (.006 if n.startswith('Tier') else 0)))
    g('Skirt', 60, 10, q['Skirt'], True); g('Belt', 22, 7, q['Belt'], True); g('Coif', 21, 9, q['Coif'], False); g('Plate.front', 15, 8, q['F'], False); g('Plate.back', 15, 7, q['B'], False); grid(L, 'Tier.two', 19, 4, 0, 2, idx=I('Tier.two')[:76], at=AT['Tier.two'][min(int(lv[1]), 2)], soft=0, out=-(q['inn'] + .006)); g('Tier.three', 18, 3, q['T3'], True); g('Crown.band', 24, 8, q['Band'], True)
    for S in 'LR': g(f'Wing.{S}', 22, 3, q['Wing'], True); g(f'Sleeve.{S}', 12, 10, q['Sl'], True); g(f'Cuff.{S}', 14, 5, q['Cu'], True); g(f'Leg.shin.{S}', 6, 3, q['Shin'], True); slim(L, f'Shoe.{S}', q['Shoe'])
    slim(L, 'Skull', q['Skull']); slim(L, 'Jaw', q['Jaw']); arms(L, q['arm']); crown(L, 2 if q['crown'] == 2 else 3)
    if q['hand']: fingers(L, q['hand'])
    else:
        for S in 'LR': slim(L, f'Hand.carpus.{S}', 4); bar(L, f'Hand.f30.{S} Hand.f31.{S} Hand.f32.{S}', [(0, 0), (1, .5), (2, 1)], 3, f'Hand.f3.{S}', 1.8, cap=False); bar(L, f'Hand.f10.{S} Hand.f11.{S}', [(0, 0), (1, 1)], 3, f'Hand.f1.{S}', 1.2, cap=False)
TURNED = {'Staff.wood': ((6, [(-.985, .019), (-.30, .0195), (.217, .019)]), (4, [(-.985, .019), (.217, .019)]), (3, [(-.98, .019), (.21, .019)])),
    'Staff.foot': ((6, [(-1.044, .0255), (-.985, .024), (-.964, .0385), (-.915, .0385), (-.904, .017)]), (5, [(-1.044, .0255), (-.978, .023), (-.962, .0385), (-.912, .0385), (-.904, .017)]), (4, [(-1.044, .025), (-.965, .037), (-.912, .0385), (-.904, .015)])),
    'Staff.bead': ((6, [(.201, .0165), (.21, .038), (.28, .039), (.29, .0235), (.303, .0395), (.361, .0395), (.374, .0215), (.408, .021), (.466, .0445), (.474, .036), (.4745, .001)]), (5, [(.201, .017), (.212, .039), (.281, .039), (.291, .025), (.304, .0395), (.363, .0395), (.392, .021), (.467, .0445), (.468, .001)]), (4, [(.201, .017), (.215, .037), (.363, .0385), (.395, .021), (.467, .0445), (.468, .001)])),
    'Staff.crystal': ((8, [(.473, .001), (.497, .042), (.531, .0515), (.57, .045), (.599, .025), (.619, .001)]), (6, [(.473, .001), (.512, .048), (.57, .046), (.619, .001)]), (5, [(.473, .001), (.535, .053), (.619, .001)]))}
def staff(L, l):
    """the staff in its own space: everything round is turned anew, the horns by quadrics"""
    import far_geo as FG; z = np.load(P / 'work/frozen/geo_Staff.npz', allow_pickle=True); keep = (FG.V, FG.W, FG.F, FG.part, FG.fp, FG.PN, FG.FN0); FG.V, FG.F, FG.PN = z['v'], z['f'], [str(x) for x in z['parts']]; FG.fp = z['part'].astype(int); FG.FN0 = z['n']; FG.W = np.ones((len(FG.V), 1)); FG.part = np.full(len(FG.V), -1); FG.part[FG.F.ravel()] = np.repeat(FG.fp, 3)
    for n, t in TURNED.items():
        k, pr = t[l - 1]; zz, r = np.array(pr).T; r = np.where(r < .002, 0, r * np.cos(np.pi / k) ** -.5); a = 2 * np.pi * np.arange(k) / k + .2; v = np.stack([r[:, None] * np.cos(a), r[:, None] * np.sin(a), np.repeat(zz[:, None], k, 1)], -1).reshape(-1, 3); f = tri(quads(len(pr), k, False, True), v); c = v[f].mean(1) * [0, 0, 1]; m = np.abs(np.diff(zz)).max(); f = f if n != 'Staff.foot' else np.vstack([f, [(0, j, j + 1) for j in range(1, k - 1)]]); c = np.vstack([c, np.repeat([[0, 0, -1.]], len(f) - len(c), 0)]) if len(f) > len(c) else c
        L.add(n, v, f, np.ones((len(v), 1)), ids(n), n=split(v, f, c))
    slim(L, 'Staff.horn', (134, 54, 30)[l - 1])
    FG.V, FG.W, FG.F, FG.part, FG.fp, FG.PN, FG.FN0 = keep
def split(v, f, c, hard=.62):
    """corner normals: smooth, but edges sharper than acos(hard) stay hard; f is turned in place away from c"""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); m = ((v[f].mean(1) - c) * n).sum(1) < 0; f[m] = f[m][:, ::-1]; n[m] *= -1; u = un(n); key = np.unique(v.round(5), axis=0, return_inverse=True)[1].reshape(-1)[f]; o = np.zeros((len(f), 3, 3))
    for i in range(len(f)):
        for k in range(3): q = (key == key[i, k]).any(1) & (u @ u[i] > hard); o[i, k] = n[q].sum(0)
    return un(o)
