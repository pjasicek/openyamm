"""Proportions after the freeze (review of STOP B): one deformation of points and bones; triangles, UVs, weights and bakes stay. Head with hair larger about the neck joint, crown round, shoulders with arms and caps narrower,
armholes closer to the arms, staff thicker and shorter with the right hand opened for it. Reads the first freeze work/frozen/{rig,staff}_0.npz and work/geo_*_0.npz (made here once), writes work/rig.npz, frozen/rig.npz, geo_*.npz,
staff.npz. Paint and rasters keep the first freeze's places (raster.py, compose.py). Settings: SET. Then clips.py, export.py, lods.py: all levels and shadows come from the same points."""
import shutil, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; W = P / 'work'; FZ = W / 'frozen'; sys.path.insert(0, str(P / 'scripts'))
SET = dict(head=1.105, crown=.012, shoulder=.100, shaft=.0215, hole=.45, sink=.012, lift=.007)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
for f in (FZ / 'rig.npz', FZ / 'staff.npz', *(W / f'geo_{k}.npz' for k in ('Body', 'Head', 'Staff'))):
    o = f.with_name(f.stem + '_0.npz')
    if not o.exists(): shutil.copy2(f, o)
g = dict(np.load(FZ / 'rig_0.npz')); V = g['v'].copy(); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; J = g['pos']; w = g['w'] = g['w'].copy(); part = np.array([str(x) for x in g['parts']])[g['part']]; base = np.char.partition(part, '.')[:, 0]
ARM = [i for i, n in enumerate(N) if any(k in n for k in ('UpperArm', 'Forearm', 'Hand', 'Finger')) or n == 'Staff']; CH = [i for i, n in enumerate(N) if n.startswith(('Lock',))]; XS = abs(J[ix['B_L_UpperArm'], 0]); C = J[ix['B_Neck']]
def crown(p):
    """The top of the hair as a dome: the middle rises, the corners come down."""
    x, y, z = p.T; k = ss(1.640, 1.725, z) * ss(-.150, -.105, y); r = p.copy(); q = np.hypot(np.abs(x) / .100, np.maximum(-(y + .06), 0) / .16); dome = 1.694 + .090 * np.sqrt(np.maximum(1 - q ** 2, .04)); top = 1.7665 - .9 * np.maximum(np.abs(x) - .050, 0) ** 1.35 * 1.6
    r[:, 2] += k * np.clip(dome - top, -.012, .024) * ss(.09, .04, y); r[:, 0] *= 1 - .050 * ss(1.655, 1.730, z) * ss(.045, .085, np.abs(x)); return r
JAW = lambda v: v[:, 2] - (1.545 + .33 * np.clip(v[:, 1] + .130, 0, .20))
def field(p, arm, stiff):
    """p points, arm their share of arm bones, stiff: collar (upper part keeps its place beside the hair)."""
    x, y, z = p.T; lo = ss(1.10, 1.36, z); up = 1 - ss(1.43, 1.54, z); u = np.where(stiff, 0, ss(.14, .20, np.abs(x))); s = SET['shoulder']; d = np.zeros_like(p); t = -s * np.sign(x) * np.minimum(np.abs(x), XS + .5 * np.maximum(np.abs(x) - XS, 0)) * lo * (up * (1 - u) + u); d[:, 0] = t * (1 - arm) - s * np.sign(x) * XS * arm
    h = ss(-.050, .005, JAW(p)) * (1 - arm) * ~stiff * (np.abs(x) < .16); return d + h[:, None] * (SET['head'] - 1) * (p - C)
arm = w[:, ARM].sum(1); stiff = np.isin(base, ('Collar', 'CollarRim')); low = np.isin(base, ('Skirt', 'SkirtIn', 'Band', 'Tab', 'LongCream', 'ShortCream', 'ShortRed', 'Stones', 'Belt', 'Foot')); hair = base == 'Hair'
Q = V.copy(); Q[hair] = crown(Q[hair]); Q = Q + field(Q, arm, stiff) * ~low[:, None]
rm = base == 'CollarRim'; rf = g['f'][rm[g['f'][:, 0]]]; m_ = np.cross(Q[rf[:, 1]] - Q[rf[:, 0]], Q[rf[:, 2]] - Q[rf[:, 0]]); vn_ = np.zeros_like(Q); [np.add.at(vn_, rf[:, i], m_) for i in range(3)]; Q[rm] += .0014 * vn_[rm] / np.maximum(np.linalg.norm(vn_[rm], axis=1), 1e-12)[:, None]      # the collar's sheet stays inside its rim
ja = np.array([float(i in ARM) for i in range(len(N))]); hang = np.array([n.startswith(('Skirt', 'Front')) for n in N]); T = g['tip'].copy(); ok = T[:, 0] < 5; NJ = J + field(J, ja, np.zeros(len(J), bool)) * ~hang[:, None]; T[ok] += (field(T, ja, np.zeros(len(J), bool)) * ~hang[:, None])[ok]
# ---------------------------------------------------------------- the armhole's edge comes closer to the arm
tp = np.isin(base, ('Top', 'TopIn')); f = g['f']; key = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); tf = f[tp[f[:, 0]]]; e = np.sort(np.concatenate([key[tf][:, [0, 1]], key[tf][:, [1, 2]], key[tf][:, [2, 0]]]), 1); q, c = np.unique(e, axis=0, return_counts=True); rim = np.zeros(len(V), bool); np.logical_or.at(rim, np.arange(len(V)), np.isin(key, np.unique(q[c == 1])) & tp); rim &= (np.abs(V[:, 0]) > .13) & (V[:, 2] > 1.15) & (V[:, 2] < 1.53)
if SET['hole'] and rim.any():
    ar = (base == 'Skin') & (np.abs(V[:, 0]) > .13) & (V[:, 2] > 1.12); K = cKDTree(Q[ar]); d, i = K.query(Q[rim], 6); to = (Q[ar][i]).mean(1) - Q[rim]; l = np.linalg.norm(to, axis=1); mv = to / l[:, None] * np.minimum(np.maximum(l - .012, 0) * SET['hole'], .022)[:, None]; dd, jj = cKDTree(V[rim]).query(V[tp], 3); k = 1 / (dd + 2e-3) ** 2; k /= k.sum(1)[:, None]; Q[tp] += (mv[jj] * k[..., None]).sum(1) * ss(.050, .0, dd[:, 0])[:, None]; print('armhole edge', int(rim.sum()), 'points, gap mm', (np.median(l) * 1000).round(), 'moved', (np.linalg.norm(mv, axis=1).max() * 1000).round())
# ---------------------------------------------------------------- skin under the caps lies deeper, so that raised arms do not push it through the cloth
import fast
def sink(Q):
    tf = f[base[f[:, 0]] == 'Top']; sk = np.flatnonzero((base == 'Skin') & (Q[:, 2] > 1.30) & (Q[:, 2] < 1.53) & (np.abs(Q[:, 0]) > .07)); d, h = fast.nearest(Q[sk], Q, tf, .05); cov = (h >= 0) & (d < -.0005); rp = Q[rim]; e = cKDTree(rp).query(Q[sk])[0]; sf = f[base[f[:, 0]] == 'Skin']; kk = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); nn = np.zeros((kk.max() + 1, 3)); m = np.cross(Q[sf[:, 1]] - Q[sf[:, 0]], Q[sf[:, 2]] - Q[sf[:, 0]]); [np.add.at(nn, kk[sf[:, i]], m) for i in range(3)]; n = nn[kk[sk]]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    a = SET['sink'] * ss(.014, .045, e) * ss(.07, .12, np.abs(Q[sk, 0])) * cov; o = np.zeros(kk.max() + 1); np.maximum.at(o, kk[sk], a); Q[sk] -= n * o[kk[sk]][:, None]; print('skin under the caps lower at', int((a > .001).sum()), 'points, up to mm', (a.max() * 1000).round(1))
sink(Q)
def lift(Q):
    """the front and upper edge of the armhole stands a little off the shoulder"""
    kk = np.unique(V.round(5), axis=0, return_inverse=True)[1].ravel(); of = f[base[f[:, 0]] == 'Top']; nn = np.zeros((kk.max() + 1, 3)); m = np.cross(Q[of[:, 1]] - Q[of[:, 0]], Q[of[:, 2]] - Q[of[:, 0]]); [np.add.at(nn, kk[of[:, i]], m) for i in range(3)]; ov = np.flatnonzero(base == 'Top'); al = np.flatnonzero(tp & (np.abs(Q[:, 0]) > .11) & (Q[:, 2] > 1.33)); n = nn[kk[ov]]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; dd, j = cKDTree(Q[ov]).query(Q[al], 4); k = 1 / (dd + 1e-4) ** 2; n = (n[j] * k[..., None]).sum(1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; e = cKDTree(Q[rim]).query(Q[al])[0]; Q[al] += n * (SET['lift'] * ss(.075, .0, e) * ss(1.33, 1.40, Q[al, 2]))[:, None]
lift(Q)
# ---------------------------------------------------------------- staff: shaft 1.5 times as thick, the part over the hand shorter; the right hand opens for it
R0, R1 = .0145, SET['shaft']; s0 = dict(np.load(FZ / 'staff_0.npz')); part_s = lambda v, c: (lambda r, y: (r, y))(np.hypot(v[:, 0], v[:, 2]), v[:, 1])
def fat(v, c):
    r = np.hypot(v[:, 0], v[:, 2]); y = v[:, 1]; k = np.where(c == 1, R1 / R0, np.where(c == 0, 1 + (R1 - R0) * 1.0 / np.maximum(r, .012), np.where(c == 2, 1.12, 1.0))); wing = (c == 0) & (y > .335) & (np.abs(v[:, 0]) > .0165); k = np.where(wing, 1.05, np.where((c == 0) & (y > .335), 1 + (k - 1) * .6, k)); o = v.copy(); o[:, 0] *= k; o[:, 2] *= np.where(wing, 1.5, k); o[:, 1] = np.where(y > .11, .11 + (y - .11) * .82, y); return o
sc = np.zeros(len(s0['v']), int); sc[s0['f'].ravel()] = np.repeat(s0['c'], 3); s1 = dict(s0, v=fat(s0['v'], sc)); sj = ix['Staff']; Rs, ps = g['R'][sj], NJ[sj]
hm = (base == 'Hand') & (V[:, 0] < 0) | (base == 'Skin') & (V[:, 0] < 0) & (arm > .9); l = (Q[hm] - ps) @ Rs; r = np.hypot(l[:, 0], l[:, 2]); k = np.sqrt(r ** 2 + (R1 ** 2 - R0 ** 2) * ss(.130, .060, r)) / np.maximum(r, 1e-6); l[:, 0] *= k; l[:, 2] *= k; Q[hm] = l @ Rs.T + ps; print('hand: nearest point to the staff axis mm', (r.min() * 1000).round(1), '->', (np.hypot(l[:, 0], l[:, 2]).min() * 1000).round(1))
# ---------------------------------------------------------------- normals turn with their surface
def turn(n, v0, v1, f, fc):
    def vn(v): m = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); return m / np.maximum(np.linalg.norm(m, axis=1), 1e-12)[:, None]
    a, b = vn(v0)[fc], vn(v1)[fc]; c = np.cross(a, b); d = 1 / np.maximum(1 + (a * b).sum(1), .2); m = n + np.cross(c, n) + np.cross(c, np.cross(c, n)) * d[:, None]; return m
def smooth_turn(q, v0, v1):
    """each corner's normal takes the mean turn of the faces that share its normal"""
    f = q['f']; n = q['n'].reshape(-1, 3); fc = np.repeat(np.arange(len(f)), 3); m = turn(n, v0, v1, f, fc); k = np.unique(np.c_[v0[f.ravel()].round(5), n.round(3)], axis=0, return_inverse=True)[1].ravel(); s = np.zeros((k.max() + 1, 3)); ar = np.linalg.norm(np.cross(v1[f[:, 1]] - v1[f[:, 0]], v1[f[:, 2]] - v1[f[:, 0]]), axis=1)[fc] + 1e-9; np.add.at(s, k, m * ar[:, None]); m = s[k]; return (m / np.linalg.norm(m, axis=1)[:, None]).reshape(q['n'].shape)
import face, armhole; Q = face.shape(Q, base)      # eyes, hairline and brow shells (user's second review)
w = armhole.cloth(Q, f, w, tp, rim); from soften import soften; g['w'] = soften(Q, f, w, part, NJ, N, 25, .12, .18)      # skin round the shoulders: under the vest it moves with the vest, outside it fades softly towards the chest
PN = [str(x) for x in g['parts']]; Q, g['w'] = armhole.even(Q, f, g['w'], g['part'][f[:, 0]] == PN.index('Skin'), g['mat'] == [str(x) for x in g['mats']].index('lining'), np.stack([(lambda d: d / np.linalg.norm(d))(NJ[ix[f'B_{s}_Forearm']] - NJ[ix[f'B_{s}_UpperArm']]) for s in 'RL']))
o4 = np.argsort(-g['w'], 1, kind='stable')[:, 4:]; np.put_along_axis(g['w'], o4, 0, 1); g['w'] /= g['w'].sum(1)[:, None]      # the engine takes four joints a point
g.update(v=Q, pos=NJ, tip=T); [np.savez_compressed(o, **g) for o in (W / 'rig.npz', FZ / 'rig.npz')]; [np.savez(o, **s1) for o in (W / 'staff.npz', FZ / 'staff.npz')]
for k in ('Body', 'Head', 'Staff'):
    q = dict(np.load(W / f'geo_{k}_0.npz')); v0 = q['v']
    if k == 'Staff': c = np.zeros(len(v0), int); c[q['f'].ravel()] = np.repeat(q['part'], 3); v1 = fat(v0, c)
    else: a = np.zeros_like(v0); a[:] = v0; a[q['f'].ravel()] = Q[q['ri'].ravel()]; v1 = a
    q['n'] = smooth_turn(q, v0, v1); q['uv'] = face.mirror_uv(q, PN) if k == 'Head' else q['uv']; q['v'] = v1; np.savez(W / f'geo_{k}.npz', **q)
z = Q[hair][:, 2].max(); ch = Q[(base == 'Skin') & (JAW(V) > -.02) & (V[:, 1] < -.08)][:, 2]; print('hair top', z.round(3), 'staff', (s1['v'][:, 1].max() + 1.300).round(3), 'half shoulder with caps', np.abs(Q[base == 'Top'][:, 0]).max().round(3), 'was', np.abs(V[base == 'Top'][:, 0]).max().round(3), 'shoulder joint', NJ[ix['B_L_UpperArm']].round(3), 'neck, head', NJ[ix['B_Neck']].round(3), NJ[ix['B_Head']].round(3))
