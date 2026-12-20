"""Lead's probe: sole angle and heel height of both feet per clip, from the skinned joints. Usage: lead_feet_probe.py <glb>"""
import sys, re, pathlib, numpy as np
project = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project/'review/inputs'))
src = (project.parent / 'mm7_m426_astra/review/inputs/lead_pose_probe.py').read_text().split('P = lambda')[0]
exec(compile(src.replace('__file__', repr(str(pathlib.Path(__file__)))), 'probe', 'exec'))
clips = [a['name'] for a in j['animations']]
ts, S0 = sample('Standing'); 
def pitch(S, s):
    # rotation of the foot joint against Standing's first pose, as tilt of the rest-horizontal sole direction
    f = S0[f'Bip01 {s} Toe0'][0][:3, 3] - S0[f'Bip01 {s} Foot'][0][:3, 3]; f[1] = 0; f /= np.linalg.norm(f)
    loc = np.linalg.inv(S0[f'Bip01 {s} Foot'][0][:3, :3]) @ f
    v = S[f'Bip01 {s} Foot'][:, :3, :3] @ loc; return np.degrees(np.arcsin(np.clip(v[:, 1] / np.linalg.norm(v, axis=1), -1, 1)))
for c in clips:
    if c in ('Dead',): continue
    ts, S = sample(c); L, Rr = pitch(S, 'L'), pitch(S, 'R')
    both = (L < -8) & (Rr < -8)
    al = [(S[f'Bip01 {s} Foot'][:, 1, 3] - S0[f'Bip01 {s} Foot'][0, 1, 3]) for s in 'LR']
    print(f'{c:9s} min pitch L {L.min():6.1f} at {ts[L.argmin()]:.2f}  R {Rr.min():6.1f} at {ts[Rr.argmin()]:.2f}  ankle rise max L {al[0].max()*100:5.1f} R {al[1].max()*100:5.1f} (file units x100)  both heels up: '
          + (f'{ts[both][0]:.2f}-{ts[both][-1]:.2f} s ({both.mean()*100:.0f} %)' if both.any() else 'never'))
    if c in ('Attack', 'Cast', 'Hit'):
        for t in np.arange(0, ts[-1] + .01, ts[-1] / 12):
            k = abs(ts - t).argmin(); print(f'    {ts[k]:.2f}s  L {L[k]:6.1f}  R {Rr[k]:6.1f}')
