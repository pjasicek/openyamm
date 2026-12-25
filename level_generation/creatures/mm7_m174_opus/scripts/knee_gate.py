"""Knee against foot on every frame (lead's rule of 2026-12-24): the angle, seen from above, between where the knee points (off the hip-ankle line) and where the foot points, minus the same angle in the
stand, and how far the knee leaves the plane through hip, ankle and foot direction. knee_gate.py [clips file]; + = knee to the outside. Limit 12 degrees in clips with planted feet."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/base.npz'); c = np.load(P / f'work/{sys.argv[1] if len(sys.argv) > 1 else "body_clips"}.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; bad = 0
def measure(clip):
    R, p = c[clip + '|R'], c[clip + '|p']; o = {}
    for s, k in (('L', 1), ('R', -1)):
        h, n, a = (p[:, ix[f'B_{s}_{x}']] for x in ('Thigh', 'Calf', 'Foot')); u = a - h; u /= np.linalg.norm(u, axis=1)[:, None]; d = n - h; d = d - (d * u).sum(1)[:, None] * u; fw = R[:, ix[f'B_{s}_Foot']] @ g['R'][ix[f'B_{s}_Foot']].T @ np.array([0, -1., 0]); fw = fw - (fw * u).sum(1)[:, None] * u; fw /= np.linalg.norm(fw, axis=1)[:, None]
        side = np.cross(u, fw) * k; m = np.linalg.norm(d, axis=1); o[s] = (np.degrees(np.arctan2(-(d * side).sum(1), (d * fw).sum(1))), -(d * side).sum(1) * 1000, m * 1000)
    return o
if __name__ == '__main__':
    S = measure('Standing'); print('stand: knee outside of the foot, deg', {s: round(float(S[s][0][0]), 1) for s in 'LR'}, 'knee off the straight leg, mm', {s: round(float(S[s][2][0])) for s in 'LR'})
    for clip in ('Standing', 'Attack', 'Cast', 'Fidget', 'Hit', 'Walking', 'Running'):
        t = []
        for s, (a, side, m) in measure(clip).items(): i = int(np.abs(a).argmax()); t.append(f'{s}: {a.min():.0f}..{a.max():.0f} deg (worst f{i}), sideways {side.min():.0f}..{side.max():.0f} mm, swings {np.abs(np.diff(side)).max():.1f} mm a frame'); bad += clip in ('Standing', 'Attack', 'Cast', 'Fidget', 'Hit') and np.abs(a).max() > 12
        print(f'{clip:9s}', ' | '.join(t))
    print('KNEE', f'{bad} legs over 12 degrees' if bad else 'clean'); sys.exit(bool(bad))
