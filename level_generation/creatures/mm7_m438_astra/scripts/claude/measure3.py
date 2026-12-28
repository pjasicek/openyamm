"""measure3.py [glb npz [club.npz]]: the limb widths of the second review, in sprite pixels (216 px = height in the stand), on posed frames. Each line: place, view, sprite, model, difference. A section is taken square to the projected limb
(joint to joint) or along a screen row; only the named parts count. Rows: pixels below the crown, stand, front and back."""
import sys; A_ = sys.argv[1:]; sys.argv = sys.argv[:1]
from strip import *
from scipy.spatial.transform import Rotation
from tx import raster
GL_ = A_[0] if A_ else str(P / 'export/mm7_m438.glb'); Z = dict(np.load(A_[1] if len(A_) > 1 else W / 'body.npz')); Kz = dict(np.load(A_[2] if len(A_) > 2 else W / 'club.npz')); V = Z['v'] * 1000; F = Z['f'].astype(int); pt = Z['part']; WD = np.zeros((len(V), len(NAMES))); [np.add.at(WD, (np.arange(len(V)), Z['j'][:, b].astype(int)), Z['w'][:, b]) for b in range(4)]; g = G('', GL_); C_ = {}
def pose(c, s):
    if c not in C_: C_[c] = mats(g, c)
    t, M, Sw = C_[c]; k = int(np.abs(t - s).argmin()); A = np.einsum('ij,jkl->ikl', WD, M[k]); return np.einsum('ikl,il->ik', A[:, :3, :3], V) + A[:, :3, 3], M[k], Kz['v'] * 1000 @ Sw[k][:3, :3].T + Sw[k][:3, 3]
v0, M0, _ = pose('Standing', 0); TOP = v0[:, 2].max(); PX = (TOP - v0[:, 2].min()) / 216; S = 1500; mmpp = 1.5
def ras(v, f, az, c): R = Rotation.from_euler('ZX', [az, 0], degrees=True).as_matrix()[:, [0, 2, 1]]; q = (v - c) @ R; p = np.c_[q[:, 0] / mmpp + S / 2, -q[:, 1] / mmpp + S / 2, q[:, 2] + 4000]; return raster(p, f, S, True)[0] >= 0, R
def longest(b):
    d = np.diff(np.r_[0, b.astype(int), 0]); a, e = np.flatnonzero(d == 1), np.flatnonzero(d == -1); return (0, 0) if not len(a) else max(zip(e - a, a))
def section(clip, s, az, parts, a, b, t, club=False, join=True):
    v, M, kv = pose(clip, s); J_ = lambda n: (M[NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3]
    if club: v, f = kv, Kz['f'].astype(int)[np.isin(Kz['part'][Kz['f']], parts).all(1)]
    else: f = F[np.isin(pt[F], parts).any(1)]
    pa, pb = (J_(a), J_(b)) if not club else (a, b); c = pa + (pb - pa) * t; im, R = ras(v, f, az, c); u = ((pb - pa) @ R)[:2]; u = u / np.linalg.norm(u); n = np.array([-u[1], u[0]]); k = np.arange(-300, 301); x = S / 2 + n[0] * k; y = S / 2 - n[1] * k; row = im[y.round().astype(int), x.round().astype(int)]; w = np.ptp(np.flatnonzero(row)) + 1 if join and row.any() else longest(row)[0]; return w * mmpp / PX
def level(az, px, parts=None, x0=None):
    c = np.array([0, 0, TOP - px * PX]); f = F if parts is None else F[np.isin(pt[F], parts).any(1)]; im, R = ras(v0, f, az, c); r = im[S // 2]; return (np.ptp(np.flatnonzero(r)) + 1) * mmpp / PX if r.any() else 0
if __name__ == '__main__':
    KF, AR, RA = ('Knee', 'Shreds', 'Ankle', 'Shins'), ('L arm',), ('R arm',); T_ = [
        ('neck 25 px', 'front', None, level(0, 25, ('Skull', 'Torso'))), ('neck 27 px', 'front', 16, level(0, 27, ('Skull', 'Torso'))), ('neck 29 px', 'front', None, level(0, 29, ('Skull', 'Torso'))), ('neck 31 px', 'front', None, level(0, 31, ('Skull', 'Torso'))),
        ('calf 166 px', 'front', 16, level(0, 166, KF)), ('bones 184 px', 'front', 7, level(0, 184, KF)), ('above foot 197 px', 'front', 9, level(0, 197, KF)),
        ('above ankle, Attack .40', 'front', 7.1, section('Attack', .4, 0, KF, 'R_Calf', 'R_Foot', .83)), ('upper calf, Walk .30', 'side', 13.4, section('Walk2', .3, -90, KF, 'R_Calf', 'R_Foot', .30)), ('half way, Walk .30', 'side', 13.4, section('Walk2', .3, -90, KF, 'R_Calf', 'R_Foot', .58)),
        ('upper calf, Walk .90', 'side', 13.8, section('Walk2', .9, -90, KF, 'R_Calf', 'R_Foot', .30)), ('half way, Walk .90', 'side', 9.5, section('Walk2', .9, -90, KF, 'R_Calf', 'R_Foot', .58)), ('above ankle, Walk .90', 'side', 11.7, section('Walk2', .9, -90, KF, 'R_Calf', 'R_Foot', .86)),
        ('torn arm above cut', 'front', 13.9, section('Standing', 0, 0, RA, 'R_UpperArm', 'R_Forearm', .74)), ('wound (level)', 'front', 15, max(level(0, 70 + q, ('Stump', 'R arm')) for q in (3, 5, 7, 9))), ('torn arm profile', 'side', 11.5, section('Standing', 0, -90, RA, 'R_UpperArm', 'R_Forearm', .6)),
        ('left wrist, stand', 'front', 9.3, section('Standing', 0, 0, AR + ('Palm',), 'L_Forearm', 'L_Hand', .88)), ('left forearm, Attack .40', 'front', 12., section('Attack', .4, 0, AR, 'L_Forearm', 'L_Hand', .55)), ('left wrist, Attack .40', 'front', 7.6, section('Attack', .4, 0, AR + ('Palm',), 'L_Forearm', 'L_Hand', .84)), ('left forearm, Attack .60', 'side', 10.3, section('Attack', .6, -90, AR, 'L_Forearm', 'L_Hand', .62)), ('left wrist, Attack .60', 'side', 9.1, section('Attack', .6, -90, AR + ('Palm',), 'L_Forearm', 'L_Hand', .84)),
        ('left elbow, stand', 'front', 13.3, section('Standing', 0, 0, AR, 'L_UpperArm', 'L_Forearm', .98)), ('left forearm, stand', 'front', 13., section('Standing', 0, 0, AR, 'L_Forearm', 'L_Hand', .45)),
        ('left trouser 184 px', 'side', 19, level(-90, 184, ('L trouser',))), ('left hem', 'side', 19, max(level(-90, q, ('L trouser',)) for q in (200, 202, 204))), ('left trouser 184 px', 'front', 19, level(0, 184, ('L trouser',))),
        ('club, thick part', 'side', 13, section('Standing', 0, -90, ('Club', 'Elbow'), (lambda k: k)(pose('Standing', 0)[2][Kz['v'][:, 1] > -.07].mean(0)), pose('Standing', 0)[2][Kz['v'][:, 1] < -.20].mean(0), .75, True))]
    z = v0; s_ = lambda q: (TOP - z[np.isin(pt, q), 2].min()) / PX; print(f'one sprite pixel {PX:.2f} mm; torn arm: flesh ends at {s_(("Stump",)):.1f} px (sprite 76), bones at {s_(("Stump splinters",)):.1f} px (sprite 84)')
    for n, v, a, b in T_: print(f'{n:28s}{v:7s}' + (f'{a:7.1f} {b:7.1f}  {100 * (b / a - 1):+4.0f} %' if a else f'      - {b:7.1f}'))
