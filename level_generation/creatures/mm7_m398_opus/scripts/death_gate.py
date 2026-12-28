"""death_gate.py [file]: Death and Dead, every frame: helmet, skull, jaw, collar, plate, arms, boots and both arrows against each other (edges through faces and how deep, mm; what already touches in Standing f0 does not count), thumb and fingers of the
sword hand against hilt, guard and blade, lowest points of both arms at rest."""
import sys
import solid; from solid import *
c = np.load(sys.argv[1] if len(sys.argv) > 1 else P / 'work/clips.npz'); R, p = c['Death|R'], c['Death|p']; n = len(R); A = skin(R, p); S = c['Standing|R'][:1], c['Standing|p'][:1]; A0 = skin(*S)[0]; bad = []
free = ['helmet', 'skull', 'jaw']; arms = [k + s for s in 'LR' for k in ('humerus', 'fore', 'hand')]; pairs = [('helmet', 'skull'), ('helmet', 'jaw')] + [(a, b) for a in free for b in ['collar', 'plate', 'neck'] + arms + ['arrow', 'arrowF', 'bootL', 'bootR']]
pairs += [(a, b) for a in arms for b in ('collar', 'plate', 'arrow', 'arrowF')] + [(a, b) for a in arms[:3] for b in arms[3:]] + [(a, 'bootR') for a in arms]
for a, b in pairs:
    base = hits(a, b, A0, S[0][0], S[1][0]); r = [hits(a, b, A[i], R[i], p[i]) for i in range(n)]; f = [i for i in range(n) if r[i][0] > 0]; d = np.array([x[1] for x in r]); lim = max(base[1] + 1.0, 1.0); over = [i for i in f if d[i] > lim]; own = a.startswith('humerus') and b == 'plate' or (a in ('skull', 'jaw') and b == 'neck')      # joints: the ball sits in the armhole, the skull on the neck
    if f: print(f"{'joint' if own and over else 'FAIL ' if over else 'ok   '} {a:8s} {b:8s} standing {base[0]:3d} edges {base[1]:5.1f} mm | frames {f[0]}-{f[-1]} ({len(f)}), deeper than {lim:.1f}: {over[:1]}..{over[-1:]} ({len(over)}), worst {d.max():5.1f} mm at f{d.argmax()}, edges {max(x[0] for x in r)}")
    if over and not own: bad.append(f'{a}/{b}')
print('SOLIDS', 'FAIL' if bad else 'PASS', bad); v, f_, pn = prop('Sword'); e_ = edges(f_); bad = []
for part_, lab in (('Thumb', 'thumb'), ('Index|Middle|Ring|Pinky', 'fingers')):
    f = FC[np.array([x.endswith('.R') and any('Finger.' + q in x for q in part_.split('|')) for x in FN])]; ef = edges(f); o = []
    for i in range(0, 16): x = v @ R[i, ix['Sword']].T + p[i, ix['Sword']]; o.append(max(through(A[i], ef, x, f_)[1], through(x, e_, A[i], f)[1]))
    o = np.array(o); print(f'{lab} in the sword mm, frames 0 to 15:', o.round(1).tolist()); bad += [lab] * int((o[4:] > max(o[0], 1) + 1).any())
print('RELEASE', 'FAIL' if bad else 'PASS', bad); bad = []
for s in 'LR':
    q = {k: round(A[-1][np.isin(PN, ks)][:, 2].min() * 1000, 1) for k, ks in (('upper arm', ['Bone.humerus.' + s]), ('cuff', ['Rim.cuff.' + s, 'Cuff.plate.' + s]), ('palm', ['Hand.plate.' + s]), ('fingers', hand_(s)[1:]))}; print('at rest, lowest mm', s, q); bad += [f'{k} {s}' for k in ('upper arm', 'cuff') if q[k] > 4] + [f'{k} {s}' for k in ('palm', 'fingers') if q[k] > 12] + [f'{k} {s} in the floor' for k in q if q[k] < 0]
print('ARMS', 'FAIL' if bad else 'PASS', bad); low = A[..., 2].min(1); print('lowest point of all frames mm', round(low.min() * 1000, 1), 'at f', low.argmin())
