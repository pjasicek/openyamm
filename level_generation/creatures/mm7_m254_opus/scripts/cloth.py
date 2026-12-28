"""What hangs on him, in the frame of the bone it hangs on (cloth_motion.py and robe_wobble.py of motion_trace, for the joints of this rig): share of points that turn back and forth, wobble against a 5 frame smoothing, top speed, step where a loop closes."""
from posed import *
c = np.load(P / 'work/clips.npz'); k5 = np.array([1, 4, 6, 4, 1]) / 16
for n in ('Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = c[n + '|R'], c[n + '|p']; X = skin(R, p); lp = n in ('Standing', 'Walk2', 'Running', 'Sprint')
    for lab, base in (('ApronFront', 'B_Pelvis'), ('ApronBack', 'B_Pelvis'), ('HeadCloth', 'B_Head'), ('Beard', 'B_Head'), ('Collar', 'B_Spine2')):
        b = ix[base]; L = np.einsum('fji,fvj->fvi', fr(R, b), X[:, isp(lab)] - p[:, b][:, None]) * 1000; pad = np.concatenate([L[-3:-1], L, L[1:3]]) if lp else np.concatenate([L[:1]] * 2 + [L] + [L[-1:]] * 2); sm = sum(k5[i] * pad[i:i + len(L)] for i in range(5)); wob = np.linalg.norm(L - sm, axis=2); d = np.diff(L, axis=0); sp = np.linalg.norm(d, axis=2); dot = (d[1:] * d[:-1]).sum(2); rev = ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100
        print(f'{"LOOK" if rev.max() > 30 or np.percentile(wob, 95) > 8 else "ok  "} {n:9}{lab:11} wobble mm 95% {np.percentile(wob, 95):5.1f} max {wob.max():5.1f} at f{wob.max(1).argmax()} | top speed {np.percentile(sp, 99):4.0f} mm/frame | turning back at most {rev.max(initial=0):3.0f}% f{rev.argmax() + 1 if len(rev) else 0}' + (f' | loop closes within {np.abs(L[0] - L[-1]).max():.1f} mm' if lp else ''))
