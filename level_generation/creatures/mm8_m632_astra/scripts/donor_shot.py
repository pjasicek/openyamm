"""What a donor's shot does with hips, chest and weapon, on our clock. The clips are named in work/shots.json (ignored), sampled in work/donors/.
channels(code, t) -> hip (mm, scaled to this dwarf), turn, yaw, lean, roll in degrees, gun pitch and heading in degrees; all relative to the aim just before the release."""
import json, sys
from pathlib import Path
import numpy as np
from functools import lru_cache
from fk import G
P = Path(__file__).resolve().parents[1]; LIB = P.parents[2] / 'anim_library/rigs'
RPG = ('B_Pelvis', 'B_Neck', 'B_L_UpperArm', 'B_R_UpperArm', 'B_L_Hand', 'B_R_Hand', 'B_L_Thigh', 'B_R_Thigh', 'B_L_Foot', 'B_R_Foot')
MX = ('Hips', 'Neck', 'LeftArm', 'RightArm', 'LeftHand', 'RightHand', 'LeftUpLeg', 'RightUpLeg', 'LeftFoot', 'RightFoot')
@lru_cache(None)
def clip(stem):
    """times, points (T, 10, 3) in our axes: x his left, y forward, z up, hips 610 mm above the floor."""
    if stem.startswith('lomm:'):
        _, rig, name = stem.split(':'); t, w = G('', LIB / f'lomm/{rig}.glb').world(name); w = {k[6:]: m[:, [0, 2, 1], 3] for k, m in w.items() if k and k.startswith('Bip01 ')}
        p = np.stack([w[k] for k in ('Pelvis', 'Neck', 'L UpperArm', 'R UpperArm', 'L Hand', 'R Hand', 'L Thigh', 'R Thigh', 'L Foot', 'R Foot')], 1)
    else:
        d = np.load(P / f'work/donors/{stem}.npz'); n = [str(x) for x in d['names']]; p = d['pos'][:, [n.index(k) for k in (RPG if 'B_Pelvis' in n else MX)]].copy(); t = np.linspace(0, float(d['dur']), len(p))
        p = p * ([-1, 1, 1] if (p[0, 6] - p[0, 7])[0] < 0 else [1, -1, 1])      # imported right-handed: facing +y his left is -x, facing -y it is +x
    f = p[0, 8:, 2].min(); return t, p * (610 / (p[0, 0, 2] - f)), t[-1]
def feats(stem):
    t, p, _ = clip(stem); hip = (p[:, 6] + p[:, 7]) / 2; sh = (p[:, 2] + p[:, 3]) / 2; ang = lambda y, x: np.degrees(np.unwrap(np.arctan2(y, x))); d = p[:, 2] - p[:, 3]; g = p[:, 4] - p[:, 5]; h = p[:, 6] - p[:, 7]; s = sh - hip
    return t, np.c_[hip, ang(h[:, 1], h[:, 0]), ang(d[:, 1], d[:, 0]), s, ang(d[:, 2], np.hypot(d[:, 0], d[:, 1])), ang(g[:, 2], np.hypot(g[:, 0], g[:, 1])), ang(-g[:, 0], g[:, 1]), p[:, 5] - sh]
PLAN = json.loads((P / 'work/shots.json').read_text())
def raw(code, t):
    for stem, a0, a1, b0, b1, _ in PLAN[code]:
        if t <= a1 + 1e-9 or stem == PLAN[code][-1][0]:
            T, F = feats_c(stem); u = b0 + np.clip((t - a0) / (a1 - a0), 0, 1) * (b1 - b0); return stem, np.array([np.interp(u, T, F[:, k]) for k in range(F.shape[1])])
feats_c = lru_cache(None)(feats)
@lru_cache(None)
def table(code):
    """One curve over 1.9 s at 120 Hz: the pieces joined without steps, turned so that the weapon points at the victim at the release."""
    ts = np.linspace(0, 1.9, 229); rows, last, off = [], None, 0; hd = {s[0]: 0 for s in PLAN[code]}
    ref = next(s for s in PLAN[code] if s[1] <= 1.05 <= s[2]); T, F = feats_c(ref[0]); u = ref[3] + (1.05 - ref[1]) / (ref[2] - ref[1]) * (ref[4] - ref[3]); H = np.interp(u, T, F[:, 9])
    for t in ts:
        st, x = raw(code, t); c, s = np.cos(np.radians(-H)), np.sin(np.radians(-H)); x = x.copy()
        for k in (0, 5, 10): x[k], x[k + 1] = c * x[k] - s * x[k + 1], s * x[k] + c * x[k + 1]
        x[3] -= H; x[4] -= H; x[9] -= H; rows.append(x if last in (None, st) else x); last = st
    X = np.array(rows); names = [raw(code, t)[0] for t in ts]
    for i in range(1, len(ts)):                                             # the joins
        if names[i] != names[i - 1]:
            j = X[i - 1] - X[i]; e = np.exp(-((ts[i:] - ts[i]) / .18) ** 2)[:, None] * np.ones(X.shape[1]); e[:, :3] = 1; X[i:] += j * e
    lean = np.degrees(np.arctan2(X[:, 6], X[:, 7])); side = np.degrees(np.arctan2(X[:, 5], X[:, 7])); return ts, np.c_[X[:, :3], X[:, 3], X[:, 4], lean, -X[:, 8] * 0 + side, X[:, 8], X[:, 9], X[:, 10:13]]
def channels(code, t):
    ts, X = table(code); r = np.array([np.interp(1.05, ts, X[:, k]) for k in range(X.shape[1])]); x = np.array([np.interp(t, ts, X[:, k]) for k in range(X.shape[1])]); return dict(hip=x[:3] - r[:3], turn=x[3], yaw=x[4], lean=x[5], side=x[6], pitch=x[7], heading=x[8], hand=x[9:12] - r[9:12], ref=dict(turn=r[3], yaw=r[4], lean=r[5], side=r[6], pitch=r[7]))
if __name__ == '__main__':
    np.set_printoptions(precision=0, suppress=True, linewidth=180)
    for c in PLAN:
        print(c, 'hipXYZ turn yaw lean side gunpitch heading')
        ts, X = table(c); print(np.c_[ts[::12] * 100, X[::12] - np.r_[X[126, :3], np.zeros(6), X[126, 9:12]]])
