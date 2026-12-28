"""The paint sets. One part (or a pair set apart) and one view per picture; nothing hides anything. Each item: parts, height range in its upright frame, turn that makes it upright. Views: name -> (azimuth, elevation) for pic.rot
(0 = from the front, -90 = from his right, 90 = from his left, 180 = from behind)."""
from tx import *
V4 = dict(front=(0, 0), right=(-90, 0), back=(180, 0), left=(90, 0)); LEG = ('Seat', 'L trouser', 'R trouser'); HANDP = ('Palm', 'Thumb', 'Digit1', 'Digit2', 'Digit3', 'Digit4')
def turn(deg):  # about y: brings an arm of the A-pose upright
    a = np.radians(deg); return np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
I3 = np.eye(3); UP = np.array([[1, 0, 0], [0, 0, 1.], [0, -1, 0]])        # the torn forearm stands on its hand, broken end up
AR, AL = turn(29), turn(-29)
if abs((AL @ np.array([.264, 0, -.476]))[0]) > .05: AR, AL = AL, AR
def it(parts, lo=-9, hi=9, R=I3, side=0): return dict(parts=parts, lo=lo, hi=hi, R=R, side=side)
def d(sheet, items, views=V4, tol=.004, **k): return dict(sheet=sheet, items=items, views=views, tol=tol, **k)
SETS = dict(
    face=d('Head', [it(('Skull', 'Teeth', 'Eye'))], dict(front=(0, 0), half_right=(-42, 0), half_left=(42, 0), right=(-90, 0), left=(90, 0), back=(180, 0), top=(180, -55), below=(0, 60)), .003),
    band=d('Head', [it(('Band',))], tol=.003),
    torso=d('Body', [it(('Torso',))]),
    arms=d('Body', [it(('R arm',), R=AR), it(('L arm',), R=AL)]),
    hand=d('Body', [it(HANDP, R=AL)], tol=.002),
    seat=d('Body', [it(LEG, .70, 9)]),
    legs=d('Body', [it(LEG, -9, .86, side=-1), it(LEG, -9, .86, side=1)]),
    shin=d('Body', [it(('Knee', 'Shreds', 'Ankle', 'Shins', 'Tendons'))], dict(V4, half_out=(-45, 0), half_in=(45, 0)), .003),
    feet=d('Body', [it(('R foot', 'R heel', 'R toes')), it(('L foot', 'L heel', 'L toes'))], dict(front=(0, -35), right=(-90, -12), back=(180, -15), left=(90, -12), top=(0, -80), sole=(0, 80))),
    ribs=d('Body', [it(('Ribs',))], dict(right=(-90, 0), front=(-45, 0), back=(-135, 0)), .003),
    flank=d('Body', [it(('Flank',))], dict(right=(-90, 0), front=(-45, 0), back=(-135, 0)), .004),
    stump=d('Body', [it(('Stump', 'Stump splinters'), R=AR)], dict(V4, below=(0, 70)), .003),
    rope=d('Body', [it(('Rope', 'Knot'))], tol=.003),
    club=d('Club', [it(('Club', 'Loose digits'), R=UP)], tol=.003),
    clubend=d('Club', [it(('Elbow', 'Elbow splinters'), R=UP)], dict(V4, top=(0, -68)), .003))
def patches():
    """the skin behind the holes of the trousers: each patch by itself, turned so that one looks straight at it"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    m = mesh('Body'); f = m['f'].astype(int); k = np.flatnonzero((m['part'][f] == 'Wounds').all(1)); q = np.unique(np.round(m['v'] * 1e5), axis=0, return_inverse=True)[1].ravel(); g = q[f[k]]; n_ = q.max() + 1; _, l = connected_components(coo_matrix((np.ones(2 * len(g)), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (n_, n_)), False); lab = l[g[:, 0]]; out = []
    for c in np.unique(lab):
        t = k[lab == c]; a, b, d_ = (m['v'][f[t, j]] for j in range(3)); n = np.cross(b - a, d_ - a).sum(0); az = np.arctan2(-n[0], n[1]) + np.pi; cs, sn = np.cos(-az), np.sin(-az); out.append(dict(it(('Wounds',)), tris=t, R=np.array([[cs, -sn, 0], [sn, cs, 0], [0, 0, 1.]])))
    return out
def neck():
    """the neck and the top of the shoulders on the body sheet: its triangles belong half to the skull, so neither the head nor the trunk pictures show them"""
    m = mesh('Body'); f = m['f'].astype(int); c = m['v'][f].mean(1); k = np.isin(m['part'][f], ('Torso', 'Skull')).all(1) & (c[:, 2] > 1.385) & (np.abs(c[:, 0]) < .15); u = np.zeros(len(f), bool); u[np.load(F2 / 'uv_Body.npz')['fid']] = True; return dict(it(('Torso',)), tris=np.flatnonzero(k & u))
SETS['neck'] = d('Body', [neck()], tol=.003)
SETS['wounds'] = d('Body', patches(), dict(front=(0, 0)), .004, cols=3)
_b = F2 / 'blind.npz'
def blind():
    """what no picture has seen well (tx_blind.py): pieces of surface, each turned so that one looks straight at it"""
    z = np.load(_b); return [dict(it(('Torso',)), tris=z[f't{i}'], R=z[f'R{i}']) for i in range(len(z.files) // 2)]
if _b.exists(): SETS['blind'] = d('Body', blind(), dict(front=(0, 0)), .003, cols=5)
SIZE = 1254
def basis(az, el): from scipy.spatial.transform import Rotation; return Rotation.from_euler('ZX', [az, el], degrees=True).as_matrix()[:, [0, 2, 1]]          # columns: right, up, away from the eye
def items_of(S, m, faces=None):
    """item number per triangle (-1 none) and the upright frame of each"""
    f = m['f'].astype(int); v = m['v']; pt = m['part']; out = np.full(len(f), -1); c = v[f].mean(1)
    for i, t in enumerate(S['items']):
        if 'tris' in t: out[t['tris']] = i; continue
        k = np.isin(pt[f], t['parts']).all(1) if S['sheet'] != 'Head' else np.isin(pt[f], t['parts']).any(1) & np.isin(pt[f], ('Skull', 'Teeth', 'Eye', 'Band')).all(1); k |= (np.isin(pt[f], t['parts']).sum(1) >= 2); z = c[:, 2]; k &= (z > t['lo']) & (z < t['hi']) & (c[:, 0] * t['side'] >= 0); out[k & (out < 0)] = i
    on = np.zeros(len(f), bool); on[np.load(F2 / f"uv_{S['sheet']}.npz")['fid']] = True; out[~on] = -1; return out
def layout(S, m, item):
    """per view: camera, and for each item its centre and place in the picture; one scale for all views of a set"""
    f = m['f'].astype(int); P_ = [m['v'][np.unique(f[item == i])] @ t['R'].T for i, t in enumerate(S['items'])]; C0 = [(p.min(0) + p.max(0)) / 2 for p in P_]; out = {}; need = 0
    for n, (az, el) in S['views'].items():
        B = basis(az, el); q = [(p - c) @ B for p, c in zip(P_, C0)]; lo = [x.min(0)[:2] for x in q]; hi = [x.max(0)[:2] for x in q]; w = np.array([b - a for a, b in zip(lo, hi)]); gap = .14 * w[:, 0].mean(); order = range(len(q)) if az != 180 else range(len(q))[::-1]; tot = w[:, 0].sum() + gap * (len(q) - 1); x = -tot / 2; off = [None] * len(q)
        for i in order: off[i] = np.array([x - lo[i][0], -(lo[i][1] + hi[i][1]) / 2]); x += w[i, 0] + gap
        if S.get('cols'):
            c_ = S['cols']; cw, ch = w[:, 0].max() * 1.2, w[:, 1].max() * 1.12; r_ = -(-len(q) // c_); off = [np.array([(i % c_ - (c_ - 1) / 2) * cw - (lo[i][0] + hi[i][0]) / 2, ((r_ - 1) / 2 - i // c_) * ch - (lo[i][1] + hi[i][1]) / 2]) for i in range(len(q))]; tot = cw * c_; w = np.array([[0, ch * r_]])
        out[n] = dict(B=B, off=off, C0=C0); need = max(need, tot, w[:, 1].max())
    return out, need * 1.07
def pixels(S, V, span, i, p):
    """bind points of item i -> picture x, y, depth"""
    q = (p @ S['items'][i]['R'].T - V['C0'][i]) @ V['B']; return np.c_[(.5 + (q[:, 0] + V['off'][i][0]) / span) * SIZE, (.5 - (q[:, 1] + V['off'][i][1]) / span) * SIZE, q[:, 2] + 32]
