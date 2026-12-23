"""plug.py: a shallow cup behind each armhole (12 triangles a side), so that nobody looks into the empty bodice when the puff turns away from the hem (attack, frames 35 to 45). It hangs on the hem's
inner row and moves with the shoulder girdle; its corners share a small patch of the skirt's lining, so the frozen UVs stay as they are. -> work/geo_plug.npz (v, w, f, uv, n), added by export.py."""
from pathlib import Path
import numpy as np
import raster
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); N = [str(x) for x in g['parts']]; J = [str(x) for x in g['names']]; V, WW, FF, NN = [], [], [], []; R = raster.load('Body', 2048)
rad = R['pos'] * [1, 1, 0]; rad[..., 1] += .03; rad /= np.maximum(np.linalg.norm(rad, axis=2, keepdims=True), 1e-6); m = (R['part'] == N.index('Skirt')) & ((R['nor'] * rad).sum(2) < -.15) & (R['pos'][..., 2] < .80); from scipy import ndimage; d = ndimage.distance_transform_edt(m); y, x = np.unravel_index(d.argmax(), d.shape); print('patch', x, y, 'room', round(float(d.max()), 1)); r = min(d.max() * .5, 10); c = np.array([x, y], float)
for S, s in (('L', 1), ('R', -1)):
    fs = g['f'][g['part'][g['f'][:, 0]] == N.index('Gusset.' + S)]; u = np.unique(fs); v = g['v'][u]; sh = g['pos'][J.index(f'B_{S}_UpperArm')]; q = v - sh; a = np.arctan2(q[:, 2], q[:, 1]); ctr = v.mean(0); inward = np.array([-s, 0, 0.]); ring = []
    for t in np.arange(12) * np.pi / 6: k = np.abs((a - t + np.pi) % (2 * np.pi) - np.pi) < .12; k = np.flatnonzero(k); ring.append(v[k[np.argmin(np.linalg.norm(q[k], axis=1))]])      # the row turned in against the ball lies closest to the joint
    ring = np.array(ring); rc = ring.mean(0); ring = ring + (ring - rc) * .03 + inward * .003; pole = rc + inward * .034; o = sum(map(len, V)); V.append(np.vstack([ring, pole])); w = np.zeros((13, len(J)), 'f4'); w[:, J.index(f'B_{S}_Clavicle')] = 1; WW.append(w); n = np.tile(-inward, (13, 1)); NN.append(n)
    for i in range(12): f = [i, (i + 1) % 12, 12]; t = V[-1][f]; f = f if np.cross(t[1] - t[0], t[2] - t[0]) @ -inward > 0 else f[::-1]; FF.append(np.array(f) + o)
    print(S, 'ring', ring.mean(0).round(3), 'pole', pole.round(3))
V, WW, FF, NN = np.vstack(V), np.vstack(WW), np.array(FF), np.vstack(NN); uv = c + r * np.array([[0, -1], [.87, .5], [-.87, .5]]); uv = np.tile(uv[None], (len(FF), 1, 1)) / 2048 * [1, -1] + [0, 1]; np.savez(P / 'work/geo_plug.npz', v=V, w=WW, f=FF, uv=uv, n=NN[FF]); print('cups', len(FF), 'triangles')
