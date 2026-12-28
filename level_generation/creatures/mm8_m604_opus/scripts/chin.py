"""Step 8a: Death, frames 14 to 33: the chin comes off the chest so that the mantle's collar has room between them: neck and head 4 degrees back (the floor allows no more), head 14 mm further from the chest. work/tmp/clips_sim0.npz (cloth.py's clips.npz) -> work/tmp/clips_sim.npz"""
from anim import *
d = dict(np.load(P / 'work/tmp/clips_sim0.npz')); R, p = d['Death|R'], d['Death|p']; n = len(R); f_ = np.arange(n); w = ss(12, 17, f_) * (1 - ss(31, 37, f_)); s_ = ss(13, 18, f_) * (1 - ss(31, 37, f_)); nk, hd = ix['B_Neck'], ix['B_Head']; NS, HS = kin('B_Neck'), kin('B_Head')
for f in range(n):
    lat = unit(p[f, ix['B_L_UpperArm']] - p[f, ix['B_R_UpperArm']]); Q = Ro.from_rotvec(lat * math.radians(-2. * w[f])).as_matrix(); up = unit(p[f, hd] - p[f, ix['B_Spine1']])
    for j in NS: R[f, j] = Q @ R[f, j]; p[f, j] = p[f, nk] + Q @ (p[f, j] - p[f, nk])
    c = p[f, hd].copy()
    for j in HS: R[f, j] = Q @ R[f, j]; p[f, j] = c + Q @ (p[f, j] - c) + up * .014 * s_[f]
np.savez(P / 'work/tmp/clips_sim.npz', **d)
