"""Numbers of the claw attack, from the exported GLB: order of hips, chest, upper arm and claw, bend of wrist and fingers, where the face looks, how far the hand runs on.
claw_trace.py -> table per frame in $STOP/claw_trace.tsv and a short summary. Angles in degrees, places in cm (x = his left, y = up, z = towards the victim)."""
from posed import *
from numpy.linalg import norm
t, w = g.world('Attack'); n = len(t)
R = lambda b: w[b][:, :3, :3]; P3 = lambda b: w[b][:, :3, 3] * 100
def speed(b):
    r = R(b); q = [0.]
    for i in range(1, n): q.append(np.degrees(np.arccos(np.clip((np.trace(r[i] @ r[i-1].T) - 1) / 2, -1, 1))) * 30)
    return A(q)
def yaw(b): z = R(b)[:, :, 2]; return np.degrees(np.arctan2(z[:, 0], z[:, 2]))
head = yaw('B_Head'); hips = speed('B_Pelvis'); chest = speed('B_Spine2'); body = P3('B_Pelvis')
print('height', round(float(V[:, 1].max()), 3))
with (OUT / 'claw_trace.tsv').open('w') as f:
    print('frame side tip_x tip_y tip_z tip_m_s wrist_bend finger_bend head_yaw hand_from_pelvis_z hand_low_z', file=f)
    for s, k, hit in (('R', -1, 19), ('L', 1, 25)):
        a = f'B_{s}_'; hand = P3(a + 'Hand'); fa = unit(hand - P3(a + 'Forearm')); H_ = R(a + 'Hand'); along = -H_[:, :, 1]; palm = -k * H_[:, :, 0]
        bend = np.degrees(np.arctan2((along * palm).sum(1) * 0 + (fa * -palm).sum(1), (fa * along).sum(1)))      # + = towards the palm
        last = -R(a + 'Finger22')[:, :, 1]; mid = -R(a + 'Finger21')[:, :, 1]; base = -R(a + 'Finger2')[:, :, 1]; finger = (np.degrees(np.arccos(np.clip((base * along).sum(1), -1, 1))) + np.degrees(np.arccos(np.clip((mid * along).sum(1), -1, 1))) + np.degrees(np.arccos(np.clip((last * along).sum(1), -1, 1)))) / 3
        rows = np.flatnonzero((dom == a + 'Finger22')); claw = rows[V[rows, 1].argmin()]; tip = A([skin(w, i)[claw] for i in range(n)]) * 100
        v = np.r_[0, norm(np.diff(tip, axis=0), axis=1) * 30 / 100]; upper = speed(a + 'UpperArm')
        for i in range(n): print(i, s, *np.round(tip[i], 1), round(v[i], 1), round(bend[i]), round(finger[i]), round(head[i], 1), round(hand[i, 2] - body[i, 2], 1), file=f)
        win = slice(hit - 9, hit + 3); print(s, 'peak frame: hips', hips[win].argmax() + hit - 9, 'chest', chest[win].argmax() + hit - 9, 'upper arm', upper[win].argmax() + hit - 9, 'claw', v[win].argmax() + hit - 9, f'{v[win].max():.1f} m/s;',
              'at the hit: claw', np.round(tip[hit], 0), f'{v[hit]:.1f} m/s, wrist {bend[hit]:.0f}, fingers {finger[hit]:.0f}, head yaw {head[hit]:.1f};',
              'reach', np.round(tip[:, 2].max(), 0), 'at f', tip[:, 2].argmax(), '; hand behind pelvis', np.round((hand - body)[hit:, 2].min(), 0), 'cm at f', (hand - body)[hit:, 2].argmin() + hit)
        print('  fingers f8 to hit', np.round([finger[8:hit + 1].min(), finger[8:hit + 1].max()]), ' wrist per frame from wind-up', np.round(bend[hit - 8:hit + 8]).astype(int).tolist(), ' claw m/s', np.round(v[hit - 5:hit + 9], 1).tolist())
print('head yaw', np.round([head[15:32].min(), head[15:32].max()], 1), 'largest step in 0.1 s', np.round(max(abs(head[i + 3] - head[i]) for i in range(12, 32)), 1))
