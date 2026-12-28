"""Who moves when in the attack: hips, chest, upper arm, hand, bow. energy.py -> table and review/stop0b/energy.txt. Peaks must come in turn from the ground up before the draw."""
from solve import *
d = np.load(P / 'work/clip_Attack.npz'); R, p = d['R'], d['p']; t = np.arange(len(R)) / 30; L = []; yaw = lambda j: np.degrees(np.unwrap(np.arctan2(-R[:, ix[j]][:, 0, 1], R[:, ix[j]][:, 1, 1]))); dd = lambda x: np.abs(np.gradient(gaussian_filter1d(x, .8), 1 / 30)); sp = lambda x: np.linalg.norm(np.gradient(gaussian_filter1d(x, .8, axis=0), 1 / 30, axis=0), axis=1)
py, cy = yaw('B_Pelvis'), yaw('B_Spine2'); cl = np.degrees([np.linalg.norm(Ro.from_matrix((R[f, ix['B_Spine2']].T @ R[f, ix['B_R_Clavicle']]) @ (R[0, ix['B_Spine2']].T @ R[0, ix['B_R_Clavicle']]).T).as_rotvec()) for f in range(len(R))]); hy = -p[:, 0, 1] / PX; b = p[:, NB]; h = p[:, HR]; pull = np.linalg.norm(h - b, axis=1)
L.append('t     hips fwd px  height px | pelvis yaw  chest yaw  R shoulder blade | hand to bow mm | hand m/s  bow m/s')
for f in range(0, len(t), 2): L.append(f'{t[f]:.2f}  {hy[f]:6.1f} {p[f, 0, 2] / PX:9.1f}     | {py[f]:7.0f} {cy[f]:10.0f} {cl[f]:12.0f}     | {pull[f] * 1000:8.0f}      | {sp(h)[f]:6.1f} {sp(b)[f]:8.1f}')
w = (t >= .46) & (t <= .92); pk = lambda x: t[w][x[w].argmax()]
L.append(f'during the draw (.46-.92 s) the fastest moment of: hips back {pk(dd(hy)):.2f}, pelvis turn {pk(dd(py)):.2f}, chest turn {pk(dd(cy)):.2f}, string {pk(dd(pull)):.2f}, shoulder blade {pk(dd(cl)):.2f} s'); print('\n'.join(L)); (P / 'review/stop0b/energy.txt').write_text('\n'.join(L) + '\n')
