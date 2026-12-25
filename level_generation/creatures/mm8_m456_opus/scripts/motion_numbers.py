"""The limits of the motion repair and a table per frame: motion_numbers.py <clips.npz> <clip> [table] [contact=.60]. Metres; x = workshop left (his right in the game), ahead = towards the victim, z = up; angles in degrees.
side: blade sideways against straight ahead (+ = his left); elev: above level; edge: angle between the edge and the way the blade cuts (0 = clean, 90 = slap), at .72 m up the blade; yaw + = right side forward."""
import sys
from motion import *
def yaw(R, j): f = np.einsum('nij,j->ni', R[:, ix[j]] @ BR[ix[j]].T, -Y); return np.degrees(np.arctan2(f[:, 0], -f[:, 1])), np.degrees(np.arcsin(np.clip(-f[:, 2], -1, 1)))
def numbers(c, clip):
    R, p = c[clip + '|R'], c[clip + '|p']; n = len(R); T = np.arange(n) / 30; S = R[:, ix['Sword']]; b = S[:, :, 1]; q = p[:, ix['Sword']]; tip = q + b * 1.074; mid = q + b * .72; v = np.gradient(mid, T, axis=0); vt = np.gradient(tip, T, axis=0); w = v - (v * b).sum(1)[:, None] * b; l = np.linalg.norm(w, axis=1)
    # one-sided differences at the ends only; the edge is the sword's x axis
    e = np.degrees(np.arccos(np.clip(np.abs((w * S[:, :, 0]).sum(1)) / np.maximum(l, 1e-9), 0, 1))); ang = np.degrees(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1].reshape(-1, 3, 3), R[1:].reshape(-1, 3, 3))).magnitude()).reshape(n - 1, NJ); fa = R[:, ix['B_R_Forearm']][:, :, 0]; F = lambda x: x * [1, -1, 1]
    lean = np.degrees(np.arctan2(-(R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ Z)[:, 1], (R[:, ix['B_Spine1']] @ BR[ix['B_Spine1']].T @ Z)[:, 2]))
    return dict(t=T, side=np.degrees(np.arctan2(b[:, 0], -b[:, 1])), elev=np.degrees(np.arcsin(b[:, 2])), tip=F(tip), mid=F(mid), v=np.linalg.norm(vt, axis=1), vf=-vt[:, 1], v52=np.linalg.norm(v, axis=1), edge=np.where(l > 1.5, e, np.nan), hand=F(q), lh=F(p[:, ix['B_L_Hand']]), le=F(p[:, ix['B_L_Forearm']]), hips=F(p[:, 0]), head=F(p[:, ix['B_Head']]), hy=yaw(R, 'B_Pelvis')[0], cy=yaw(R, 'B_Spine1')[0], lean=lean, turn=np.r_[0, ang.max(1)], who=[''] + [NM[k] for k in ang.argmax(1)],
                elbow=np.degrees(np.arccos(np.clip(-(R[:, ix['B_R_UpperArm']][:, :, 0] * fa).sum(1) * -1, -1, 1))), lf=F(p[:, ix['B_L_Foot']]), rf=F(p[:, ix['B_R_Foot']]), R=R, p=p)
def table(d):
    print(' f    t  side elev | tip x ahead z       | tipv  fwd edge | hand x ahead z      | left hand           | hips x ahead z      | hipY chY lean | elb | turn'); f = lambda v: ' '.join(f'{x:6.2f}' for x in v)
    for i in range(len(d['t'])): print(f"{i:2d} {d['t'][i]:4.2f} {d['side'][i]:5.0f} {d['elev'][i]:4.0f} | {f(d['tip'][i])} | {d['v'][i]:4.1f} {d['vf'][i]:5.1f} {d['edge'][i]:4.0f} | {f(d['hand'][i])} | {f(d['lh'][i])} | {f(d['hips'][i])} | {d['hy'][i]:4.0f} {d['cy'][i]:4.0f} {d['lean'][i]:4.0f} | {180 - d['elbow'][i]:3.0f} | {d['turn'][i]:3.0f} {d['who'][i]}")
def across(d, a, b):
    """Frames in which the blade lies level across the trunk as seen from the front: in the picture within 20 degrees of level and over 60 to the side, part of it before the trunk."""
    o = []
    for f in range(a, b + 1):
        q0, q1 = d['hand'][f], d['tip'][f]; s = q0 + (q1 - q0) * np.linspace(0, 1, 24)[:, None]; hit = (np.abs(s[:, 0] - d['hips'][f, 0]) < .2) & (s[:, 2] > .75) & (s[:, 2] < 1.45) & (s[:, 1] > d['hips'][f, 1]); w = q1 - q0
        if hit.any() and abs(d['elev'][f]) < 20 and abs(d['side'][f]) > 60: o.append(f)
    return o
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=') for x in sys.argv[1:] if '=' in x); d = numbers(np.load(a[0]), a[1]); 'table' in a and table(d); T = d['t']
    if a[1] == 'Attack':
        k = int(round(float(kw.get('contact', .63)) * 30)); m = (T > .42) & (T < .64); s = (T > .39) & (T < 1.01); print(f"contact f{k} {T[k]:.2f}: side {d['side'][k]:.0f} (<15), tip ahead {d['tip'][k, 1]:.2f} (>1.15), tip x {d['tip'][k, 0]:.2f} (<.15), tip speed {d['v'][k]:.1f} (>9), z {d['tip'][k, 2]:.2f}\nedge .43-.63: {np.nanmax(d['edge'][m]):.0f} (<20)   {np.round(d['edge'][m])}\nleft hand out .40-1.0: {d['lh'][s, 0].max():.2f} (<.45)\nlevel across the trunk before contact: {across(d, 0, k)}; later {across(d, k + 1, len(T) - 1)}")
        w = lambda x: (x[max(k - 3, 0)], x[k], x.max(), x.argmax()); print('chest yaw 3 before, contact, max, at', *np.round(w(d['cy'])), ' hips', *np.round(w(d['hy'])), ' foot step', round(float(np.ptp(d['lf'][:, 1])), 3), 'peak v', d['v'].max().round(1), 'f', d['v'].argmax())
    if a[1] in ('Walking', 'Running', 'Sprint', 'Standing'):
        h = d['hand'] - np.einsum('nij,j->ni', np.eye(3)[None], np.zeros(3)); sh = d['p'][:, ix['B_R_UpperArm']] * [1, -1, 1]; r = d['hand'] - sh; H = d['head']; print(f"hips side {np.ptp(d['hips'][:, 0]) * 100:.1f} cm, up {np.ptp(d['hips'][:, 2]) * 100:.1f}; hip yaw {np.ptp(d['hy']):.0f}, chest yaw {np.ptp(d['cy']):.0f}, against each other {np.ptp(d['cy'] - d['hy']):.0f}; lean {d['lean'].mean():.1f}; sword hand fore-aft against shoulder {np.ptp(r[:, 1]) * 100:.0f} cm, up {np.ptp(r[:, 2]) * 100:.0f}; blade side/elev {d['elev'].min():.0f}..{d['elev'].max():.0f}; left hand out {d['lh'][:, 0].max():.2f}; head side {np.ptp(H[:, 0]) * 100:.1f} up {np.ptp(H[:, 2]) * 100:.1f} fwd {np.ptp(H[:, 1]) * 100:.1f} cm; ankles apart {np.median(d['lf'][:, 0] - d['rf'][:, 0]):.2f}")
    if a[1] == 'Fidget': print('level across the trunk:', across(d, 0, len(T) - 1))
    print('turn per frame', round(d['turn'].max(), 1), 'at', d['who'][d['turn'].argmax()], 'f', int(d['turn'].argmax()), [(i, round(x), d['who'][i]) for i, x in enumerate(d['turn']) if x > 34])
