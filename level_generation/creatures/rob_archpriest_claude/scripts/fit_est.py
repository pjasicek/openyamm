"""Joint estimates on the cleaned Archpriest (Blender frame, faces -Y, z up; the donor's L side is at -x as in MM9's raw
ABC space). Spine: our neck and head from the neck's narrowest sections, the lower spine at the donor's heights, all
centred in depth on our torso sections. Arm (-x side, mirrored by fit_ap.py): a march of plane sections down the arm
from the shoulder; wrist = narrowest ring before the hand widens; elbow at the donor's upper-arm : forearm ratio of
our shoulder -> wrist length; tip = the hand's farthest point. Legs are hidden in the gown: they keep the donor's
joints (translated with the pelvis), so the gown is never posed by them in the fit.
Args: <clean npz> <ebora glb> <out fit json>"""
import sys, json
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'mm9_ebora_claude' / 'scripts'))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from meshlib import section
from glb_pose import Glb, Model
NPZ, EB, OUT = sys.argv[1:4]
D = np.load(NPZ); co, tri, lab = D['co'], D['tri'], D['lab']
bt = tri[lab[tri[:, 0]] == 1]
m = Model(Glb(EB)); W0 = m.world({}); names = [n.get('name') for n in m.glb.json['nodes']]
J = {n: np.array([W0[i][0, 3], -W0[i][2, 3], W0[i][1, 3]]) for i, n in enumerate(names) if n}
Z = np.array([0, 0, 1.0])


def torso_y(z, maxx=0.12):
    L = [l for l in section(co, bt, np.array([0, 0, z]), Z) if abs(l['c'][0]) < 0.05]
    if not L: return None
    l = max(L, key=lambda q: q['per'])
    return float(l['c'][1]), float(l['per'])


# neck: narrowest torso->head section between the shoulders and the jaw
prof = []
for z in np.arange(0.74, 0.98, 0.005):
    r = torso_y(z)
    if r: prof.append((z, *r))
prof = np.array(prof)
iz = int(np.argmin(prof[:, 2])); z_neck_min = prof[iz, 0]
# neck base: where the section first exceeds 1.6 x the narrowest below it
below = prof[prof[:, 0] < z_neck_min]
zb = below[below[:, 2] > 1.6 * prof[iz, 2]][-1, 0] if (below[:, 2] > 1.6 * prof[iz, 2]).any() else z_neck_min - 0.05
centre = {}
heights = {'Bip01 Pelvis': J['Bip01 Pelvis'][2], 'Bip01 Spine': J['Bip01 Spine'][2], 'Bip01 Spine1': J['Bip01 Spine1'][2],
           'Bip01 Spine2': J['Bip01 Spine2'][2], 'Bip01 Spine3': zb - 0.08, 'Bip01 Neck': zb, 'Bip01 Head': z_neck_min + 0.035}
for k, z in heights.items():
    r = torso_y(z)
    centre[k] = [0.0, r[0] if r else float(J[k][1]), float(z)]
# arm march from the shoulder, -x side
X = np.array([1.0, 0, 0])
def xring(x):
    L = [q for q in section(co, bt, np.array([x, 0, 0]), X) if q['c'][2] > 0.3 and q['per'] < 0.45]
    return max(L, key=lambda q: q['c'][2])['c'] if L else None
a1, a2 = xring(-0.27), xring(-0.33)
d = (a2 - a1) / np.linalg.norm(a2 - a1)
p = a1 - d * 0.06; arm = []
print('START', a1.round(3), a2.round(3), d.round(3))
for i in range(120):
    L = [q for q in section(co, bt, p, d) if np.linalg.norm(q['c'] - p) < 0.08 and q['per'] < 0.5]
    if not L: break
    l = min(L, key=lambda q: np.linalg.norm(q['c'] - p)); arm.append((*l['c'], l['per']))
    if len(arm) > 3:
        nd = np.array(arm[-1][:3]) - np.array(arm[-4][:3]); nd /= np.linalg.norm(nd); d = 0.7 * d + 0.3 * nd; d /= np.linalg.norm(d)
    p = l['c'] + d * 0.01
arm = np.array(arm); per = arm[:, 3]
n = len(arm); i0 = int(n * 0.45)
ipalm = i0 + int(np.argmax(per[i0:]))
iw = i0 + int(np.argmin(per[i0:ipalm])) if ipalm > i0 else i0
iw2 = iw
while iw2 + 1 < ipalm and per[iw2 + 1] < per[iw] * 1.12: iw2 += 1
wrist = arm[iw2, :3]
# upper arm: line through the first rings (it hangs steeply from the shoulder), extended up to the shoulder height
n_ua = max(4, int(0.25 * n))
c0 = arm[:n_ua, :3].mean(0); U = np.linalg.svd(arm[:n_ua, :3] - c0)[2][0]
U = U if U[2] < 0 else -U
z_sh = zb - 0.075
sh = c0 + U * ((z_sh - c0[2]) / U[2])
# elbow: the largest bend of the ring line between 25 % and 75 % of the rings
dd_ = np.diff(arm[:, :3], axis=0); dd_ /= np.linalg.norm(dd_, axis=1, keepdims=True)
k0 = 3
bend = [np.degrees(np.arccos(np.clip(dd_[i - k0] @ dd_[i + k0], -1, 1))) for i in range(k0, len(dd_) - k0)]
lo, hi = int(0.2 * n), int(0.75 * n)
ie = lo + int(np.argmax(bend[lo - k0:hi - k0]))
el = arm[ie, :3]
s = np.r_[0, np.linalg.norm(el - sh), np.linalg.norm(el - sh) + np.linalg.norm(wrist - el)]
b = co[lab == 1]
hand = b[((b - wrist) @ (wrist - el) > 0) & (np.linalg.norm(b - wrist, axis=1) < 0.25) & (b[:, 0] < 0)]
tip = hand[np.argmax((hand - wrist) @ ((wrist - el) / np.linalg.norm(wrist - el)))]
est = {'Bip01 L UpperArm': sh.tolist(), 'Bip01 L Forearm': el.tolist(), 'Bip01 L Hand': wrist.tolist(), 'TipL': tip.tolist()}
cfg = dict(centre=centre, fixed={'Bip01 {S} Clavicle': [-0.035, centre['Bip01 Neck'][1], centre['Bip01 Neck'][2] - 0.01]},
           estimates=est, limbs=[[['Bip01 {S} UpperArm', 'Bip01 {S} Forearm', 'Bip01 {S} Hand'], 'Tip{S}', 'Bip01 {S} Finger2']],
           limb_radius=0.13, arm_min_x=0.13, blend_iters=6,
           info=dict(neck_min_z=float(z_neck_min), neck_base_z=float(zb), arm_len=float(s[-1]), mm9_arm=float(np.linalg.norm(J['Bip01 L Forearm'] - J['Bip01 L UpperArm']) + np.linalg.norm(J['Bip01 L Hand'] - J['Bip01 L Forearm'])),
                     wrist_ring=int(iw2), elbow_ring=int(ie), palm_ring=int(ipalm), rings=int(n), perims=per[::4].round(3).tolist()))
json.dump(cfg, open(OUT, 'w'), indent=1)
print('EST', json.dumps({k: np.round(v, 3).tolist() for k, v in est.items()}), json.dumps(cfg['info']))
print('CENTRE', json.dumps({k: np.round(v, 3).tolist() for k, v in centre.items()}))
