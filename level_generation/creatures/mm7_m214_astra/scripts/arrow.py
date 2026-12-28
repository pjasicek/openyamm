"""The arrow's way from the quiver to the string: the calmest chain of directions, in quarter frames, that keeps the shaft clear of her skinned mesh and of the stave.
Used by clips.py. The hand itself, the quiver and the string are left out; the first directions follow the quiver's axis, the last one is the arrow on the bow."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
from motion import P, V, W, FC, ix, isp, skin, unit, ss
BW = np.load(P / 'work/bow.npz'); HAND = W[:, [ix['B_R_Hand']] + [ix[f'B_R_Finger{f}{i}'] for f in range(5) for i in ('', 1, 2)]].sum(1) > .3
F_ = FC[~(isp('String', 'Bow', 'Arrow.', 'Quiver', 'Arrows', 'Fletching', 'Boot', 'Sole') | HAND)[FC].any(1)]; E_ = np.unique(np.sort(np.concatenate([F_[:, :2], F_[:, 1:], F_[:, ::2]]), 1), axis=0); U_ = np.unique(F_)
def cloud(v): return np.concatenate([v[U_], v[F_].mean(1), v[E_].mean(1)])
def bowcloud():
    v, f = BW['v'], BW['f']; e = np.unique(np.sort(np.concatenate([f[:, :2], f[:, 1:], f[:, ::2]]), 1), axis=0); return np.concatenate([v] + [v[e[:, 0]] * (1 - u) + v[e[:, 1]] * u for u in np.linspace(.1, .9, 8)])
def solve(R, p, hs, B, G, dn, qd, k0, k1, grow, sub=4, m=1400, clear=.045):
    """hs: nock in the hand (n,3), B/G: axes and grip point of the bow, dn: direction on the string at k1, qd: down the quiver. Returns directions for frames k0..k1 and the clearance in mm."""
    i = np.arange(m) + .5; ph = np.arccos(1 - 2 * i / m); th = np.pi * (1 + 5 ** .5) * i; DD = np.c_[np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)]
    T = np.arange(k0 * sub, k1 * sub + 1) / sub; s = np.linspace(.04, .80, 44); C = np.zeros((len(T), m)); near = np.zeros((len(T), m)); mesh = {f: cloud(skin(R[f:f + 1], p[f:f + 1])[0]) for f in range(k0, k1 + 1)}; bc = bowcloud()
    mix = lambda a, t: a[int(t)] * (1 - t % 1) + a[min(int(t) + 1, k1)] * (t % 1)
    for a, t in enumerate(T):
        h, gr = mix(hs, t), np.interp(t, np.arange(len(grow)), grow); pts = h + DD[:, None] * (s * gr)[None, :, None]; d = cKDTree(mix(mesh, t)).query(pts.reshape(-1, 3), distance_upper_bound=.06)[0].reshape(m, -1); d = np.minimum(d, .06)
        Bt = mix(B, t); Bt = np.linalg.qr(Bt)[0] * np.sign(np.diag(np.linalg.qr(Bt)[1])); gt = mix(G, t); last = ss(k1 - 1.2, k1 - .1, t); db = np.minimum(cKDTree(bc @ Bt.T + gt).query(pts.reshape(-1, 3), distance_upper_bound=.06)[0].reshape(m, -1), .06)
        # the finished aim lies on the bow hand and close to the sleeve: the margin shrinks towards the end
        cl = clear * (1 - .75 * last); body = np.maximum(0, cl - d); near[a] = np.minimum(d.min(1), db.min(1) + .0 + 9 * last); C[a] = (body * 40).sum(1) + 60 * np.maximum(0, .013 * (1 - .6 * last) - d.min(1)) / .013 + (1 - last) * (np.maximum(0, .024 - db) * 60).sum(1)
        # side of the stave: once it can cross the bow's plane the shaft must pass on the side of the arrow rest
        q0 = (h - gt) @ Bt; dq = DD @ Bt; u = -q0[1] / np.where(np.abs(dq[:, 1]) < 1e-6, 1e-6, dq[:, 1]); x = q0[0] + u * dq[:, 0]; z = q0[2] + u * dq[:, 2]; hit = (u > 0) & (u < .85 * gr) & (np.abs(z) < .56)
        # A rotated head must fit under the passing arrow, including the ears.
        hd=mix(p[:,ix['B_Head']],t)+np.array([0,0,.082])
        ds=np.linalg.norm(pts-hd,axis=2).min(1)
        C[a]+=700*np.maximum(.191-ds,0)
        if t > k1 - 3: C[a] += 80 * (hit & (x < .0170 - .002 * last))
        if t <= k0 + 1: C[a] += (np.degrees(np.arccos(np.clip(DD @ mix(qd, t), -1, 1))) / 6) ** 2
    C[-1] = 1e3 * np.degrees(np.arccos(np.clip(DD @ dn[k1], -1, 1))); an = np.degrees(np.arccos(np.clip(DD @ DD.T, -1, 1))); D_ = (an / (30 / sub)) ** 2 * .35 + 1e4 * (an > 60 / sub); J = C[0].copy(); back = []
    for a in range(1, len(T)): X = J[:, None] + D_; back.append(X.argmin(0)); J = X.min(0) + C[a]
    k = [int(J.argmin())]
    for b in back[::-1]: k.append(int(b[k[-1]]))
    k = np.array(k[::-1]); way = DD[k]; way[-1] = dn[k1]; way = np.concatenate([way[:1], unit(gaussian_filter1d(way, 1.6, axis=0, mode='nearest'))[1:-1], way[-1:]])
    print('arrow path: cost', C[np.arange(len(T)), k][:-1].round(1).tolist(), '\n clearance mm', (near[np.arange(len(T)), k] * 1000).round().astype(int).tolist(), '\n turn per frame', np.degrees(np.arccos(np.clip((way[:-1:sub] * way[sub::sub]).sum(1), -1, 1))).round().tolist())
    return finish(way[::sub],B,G,hs,grow,k0)
def finish(way,B,G,hs,grow,k0):
    result=way.copy()
    # Check every smoothed key against the bow again.
    for j in range(1,len(result)-1):
        f=j+k0
        q0=(hs[f]-G[f])@B[f]
        d=result[j]@B[f]
        if d[1]<-.01 and q0[1]>0 and -q0[1]/d[1]<.81*grow[f]:
            meets=q0-q0[1]/d[1]*d
            if abs(meets[2])<.57 and abs(meets[0])<.033:
                point=meets.copy()
                point[0]=.035 if j>len(result)-4 or meets[0]>0 else -.035
                result[j]=unit(B[f]@(point-q0))
    # Lead the feathers around the upper limb while bringing the shaft down.
    for j in range(1,len(result)-1):
        extra=np.interp(j+k0,[15,16,17,18,19,20],[0,.045,.02,.27,.11,0])
        result[j]=unit(result[j]+extra*B[j+k0,:,0])
    return result
