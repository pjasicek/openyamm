"""face_in.py: the accepted trial head (work/face_trial) goes into the finished model: work/frozen/{rig,geo_Head,geo_Body}.npz, work/rig.npz and work/maps. Starts from work/bak_ready_face1 every time.
Skeleton, clips and the whole body stay. Head triangles that no camera sees in any clip or look go until LOD0 has at most 12,000."""
import sys, subprocess, shutil
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; B = P / 'work/bak_ready_face1'; FT = P / 'work/face_trial'; T_ = P / 'work/tmp'; LIMIT = 12000
for k in ('rig', 'geo_Head', 'geo_Body'): shutil.copy2(B / f'frozen/{k}.npz', P / f'work/frozen/{k}.npz')      # own files, one inode each
sys.path.insert(0, str(FT)); import shape as TS
z = dict(np.load(P / 'work/frozen/rig.npz')); gb = dict(np.load(P / 'work/frozen/geo_Body.npz')); n0 = len(z['v']); V, f, uv, N, lab, src = TS.build(); nb = len(gb['f'])
rig = dict(z, v=V, w=z['w'][src], part=np.where(np.arange(len(V)) >= n0, [str(x) for x in z['parts']].index('Head'), z['part'][src]), f=np.vstack([gb['f'], f]).astype(np.int32)); np.savez(T_ / 'rig_full.npz', **rig)
U = np.zeros((n0, 3)); v0 = z['v']; nn = gb['n'].reshape(-1, 3, 3)      # the body stays as it was
rig['v'] = V; np.savez(P / 'work/frozen/rig.npz', **rig); fh = rig['f'][nb:]
np.savez(P / 'work/frozen/geo_Body.npz', **dict(gb, v=V, n=nn.reshape(gb['n'].shape), fid=np.arange(nb))); np.savez(P / 'work/frozen/geo_Head.npz', v=V, f=fh, uv=uv * [1, -1] + [0, 1], n=N, lab=lab.astype('U24'), inn=np.zeros(len(fh), bool), fid=nb + np.arange(len(fh)))
# unseen triangles of the head
sys.path.insert(0, str(P / 'scripts/reduce')); sys.modules.pop('shape'); sys.argv = ['x']; import shape as RS
from scipy.spatial.transform import Rotation as Ro
ps = RS.poses(True)[1::3] + [(c, i, y, q) for c, i in (('Standing', 20), ('Standing', 60), ('Walk2', 5), ('Attack', 8), ('Attack', 21), ('Hit', 6), ('Fidget', 40)) for y in (-25, 0, 25) for q in (-4, 10)]; hd = np.isin(np.arange(len(RS.FC)), np.arange(nb, len(RS.FC)))
import ctypes; l = RS.lib('seen'); cnt = np.zeros(len(RS.FC), np.int32); F_ = np.ascontiguousarray(RS.FC, np.int32); D = np.concatenate([RS.D60, RS.dirs(range(0, 360, 15), (-20, -5, 10, 30)), RS.dirs(range(7, 367, 15), (-40, 0, 20, 45))])
for q in ps: x = np.ascontiguousarray(RS.posed(RS.V, RS.W, [q])[0], float); l.seen(RS.ptr(x), RS.ptr(F_), len(F_), RS.ptr(D), len(D), ctypes.c_double(.002), RS.ptr(cnt))
s = cnt[nb:]; un0 = s == 0; k = np.unique((V[fh.ravel()] * 2e4).round().astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3); see = np.zeros(k.max() + 1, bool); see[k[~un0]] = 1; deep = un0 & ~see[k].any(1); import collections
print('head faces never seen', collections.Counter(lab[un0]), 'and none of their neighbours', collections.Counter(lab[deep])); want = max(nb + len(fh) - LIMIT, 0); m = V[fh].mean(1)
face = np.array([str(x) != 'Lid' for x in np.char.partition(lab.astype(str), '.')[:, 0]]); stump = m[:, 2] < 1.70; order = [i for q in (deep & stump, un0 & ~deep & stump, deep & ~stump) for i in np.flatnonzero(q & face)]; np.savez(T_ / 'unseen.npz', s=s, deep=deep, m=m, lab=lab); drop = np.array(order[:want + 8], int); print('taken', len(drop), 'of', want, 'needed', collections.Counter(lab[drop])); print(m[drop].round(3).tolist())
keep = np.setdiff1d(np.arange(len(fh)), drop); fh, uv, N, lab = fh[keep], uv[keep], N[keep], lab[keep]; fa = np.vstack([gb['f'], fh]); u, inv = np.unique(fa, return_inverse=True); fa = inv.reshape(-1, 3).astype(np.int32); V = V[u]
rig.update(v=V, w=rig['w'][u], part=rig['part'][u], f=fa); np.savez(P / 'work/frozen/rig.npz', **rig); shutil.copy2(P / 'work/frozen/rig.npz', P / 'work/rig.npz')
np.savez(P / 'work/frozen/geo_Body.npz', **dict(gb, v=V, f=fa[:nb].astype(gb['f'].dtype), n=nn.reshape(gb['n'].shape), fid=np.arange(nb))); np.savez(P / 'work/frozen/geo_Head.npz', v=V, f=fa[nb:], uv=uv * [1, -1] + [0, 1], n=N, lab=lab.astype('U24'), inn=np.zeros(len(fh), bool), fid=nb + np.arange(len(fh)))
for n in ('m604_basecolor', 'm604_head_basecolor', 'm604_head_normal'): shutil.copy2(FT / f'maps/{n}.png', P / f'work/maps/{n}.png')
# what LOD2, LOD3 and the shadows are reduced from: the same face on the first net, whose lids hang together with the skin (scripts/reduce/shape.py)
gh = dict(np.load(B / 'frozen/geo_Head.npz')); hv, hf, _, hn, hl = [gh['v'], gh['f'], 0, gh['n'].reshape(-1, 3, 3), gh['lab'].astype(str)]; dv = TS.deform(hv.astype(float), hf.astype(int), hl)[0]; dv = dv + U
np.savez(P / 'work/frozen/far_rig.npz', **dict(z, v=dv)); np.savez(P / 'work/frozen/far_geo_Head.npz', **dict(gh, v=dv)); np.savez(P / 'work/frozen/far_geo_Body.npz', **dict(np.load(B / 'frozen/geo_Body.npz'), v=dv, n=nn.reshape(gb['n'].shape)))
print('LOD0', len(fa), 'triangles', len(V), 'points')
