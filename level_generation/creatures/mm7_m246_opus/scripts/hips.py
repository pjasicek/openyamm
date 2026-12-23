"""hips.py: after rig_mesh.py and pull_soles.py, once: the hip joints sat at the belt's lower edge (z .977, belt .993), so a raised thigh folded up into the belly. They go down to the
groin, the thigh axes follow, and the crease in front lies lower than behind. Positions, normals and UVs stay. Reads work/rig_before_hips.npz, writes work/rig.npz.
crease() is a function of place and old weights only, so the finished LODs take it too (stance_glb.py)."""
import json, shutil; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; HIP = dict(z=.930, x=.118, y=.004, bend=1.300); HIP.update(json.loads((P / 'work/hip.json').read_text()) if (P / 'work/hip.json').exists() else {}); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def crease(v, w, ix):
    """v (n,3) rest places in metres, w (n,J): leg weight above the crease goes to the pelvis. Only trouser vertices carry thigh weight."""
    w = w.copy(); th = [ix['B_L_Thigh'], ix['B_R_Thigh']]; leg = w[:, th].sum(1); f = ss(.02, -.10, v[:, 1]); lo = .905 - .150 * f; hi = .985 - .015 * f; cap = 1 - ss(lo, hi, v[:, 2]); new = np.minimum(leg, cap); k = np.where(leg > 1e-6, new / np.maximum(leg, 1e-6), 1); w[:, th] *= k[:, None]; w[:, ix['B_Pelvis']] += leg - new; return w
def waist(v, w, ix):
    """The vest bent within 7 cm above the belt and folded over the strap: the bend is spread up to z HIP['bend']. A function of place and old weights, like crease()."""
    w = w.copy(); tr = [ix[n] for n in ('B_Spine', 'B_Spine1')]; m = (np.abs(v[:, 0]) < .25) & (v[:, 2] > 1.0) & (v[:, 2] < HIP['bend']) & (w[:, tr + [ix['B_Pelvis']]].sum(1) > .98); h = 1 - ss(1.050, HIP['bend'], v[:, 2]); s = w[:, tr].sum(1); new = np.where(m, np.minimum(s, 1 - h), s); k = np.where(s > 1e-6, new / np.maximum(s, 1e-6), 1); w[:, tr] *= k[:, None]; w[:, ix['B_Pelvis']] += s - new; return w
def vest_weights(x, v, w, F):
    """Weights at the nearest point of the vest (triangles F of v with weights w) for each point x, at most 4 influences."""
    A, B, C = (v[F[:, k]] for k in range(3)); ab, ac = B - A, C - A; d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); dn = d00 * d11 - d01 ** 2 + 1e-18; o = np.zeros((len(x), w.shape[1]))
    for i, y in enumerate(x):
        q = y - A; d20, d21 = (q * ab).sum(1), (q * ac).sum(1); b1, b2 = (d11 * d20 - d01 * d21) / dn, (d00 * d21 - d01 * d20) / dn; b = np.clip(np.c_[1 - b1 - b2, b1, b2], 0, 1); b /= b.sum(1)[:, None]; c = b[:, :1] * A + b[:, 1:2] * B + b[:, 2:] * C; k = np.linalg.norm(c - y, axis=1).argmin(); z = b[k] @ w[F[k]]; z[np.argsort(z)[:-4]] = 0; o[i] = z / z.sum()
    return o
def strap(v, w, f, pn):
    """The baldric moves exactly like the vest under it; its own body weights let the vest come through at the waist."""
    w = w.copy(); m = pn == 'Baldric'; w[m] = vest_weights(v[m], v, w, f[pn[f[:, 0]] == 'Vest']); return w
def joints(pos, R, ix):
    pos, R = pos.copy(), R.copy(); un = lambda v: v / np.linalg.norm(v)
    for s, k in (('L', 1), ('R', -1)): i, c = ix[f'B_{s}_Thigh'], ix[f'B_{s}_Calf']; pos[i] = [k * HIP['x'], HIP['y'], HIP['z']]; x = -un(pos[c] - pos[i]); y = np.array([-1., 0, 0]); y = un(y - x * (y @ x)); R[i] = np.c_[x, y, np.cross(x, y)]
    return pos, R
if __name__ == '__main__':
    r, b = P / 'work/rig.npz', P / 'work/rig_before_hips.npz'
    if not b.exists(): shutil.copy2(r, b)
    g = dict(np.load(b)); ix = {str(n): i for i, n in enumerate(g['names'])}; pn = np.array([str(x) for x in g['parts']])[g['part']]; w = strap(g['v'], waist(g['v'], crease(g['v'], g['w'], ix), ix), g['f'], pn); print('hip', HIP, 'weights changed on', int((np.abs(w - g['w']).max(1) > 1e-4).sum()), 'vertices, most', round(float(np.abs(w - g['w']).max()), 2)); g['w'] = w; g['pos'], g['R'] = joints(g['pos'], g['R'], ix); np.savez_compressed(P / 'work/rig_new.npz', **g); (P / 'work/rig_new.npz').replace(r)
