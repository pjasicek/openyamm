"""Measure the skinned helmet, head tilt and supporting joints over closed locomotion cycles."""
import argparse
import json
from common import BODY, DONOR, EXPORT, ROOT, Glb, Model, names, np

OUT = ROOT / 'review/head_bob'
GAITS = ('Walking', 'Jog', 'Sprint', 'Running')
SPEED = (1.85, 3.70, 6.26, 0)  # Swordsman A wander/chase and the candidate sprint's authored speed.
STRIDE = {'installed': (1.715, 2.9094, 4.0482), 'candidate': (1.7108, 1.9986, 2.9207)}
def sample(path, label):
    g = Glb(path)
    m = Model(g)
    ns = names(g)
    donor = label == 'donor'
    old = 'B_Head' in ns
    prefix = 'B_' if old else 'Bip01 '
    joint = lambda suffix: ns[prefix + suffix]
    head, pelvis, chest = (joint(n) for n in ('Head', 'Pelvis', 'Spine2' if old else 'Spine3'))
    foot = [joint(s) for s in (('L_Foot', 'R_Foot') if old else ('L Foot', 'R Foot'))]
    rest = m.world(m.sample('stand' if donor else 'Standing', 0))
    standing = m.skinned_positions(rest)
    prim_index = 0  # LOD0 body in MM7; separate domehelm.mesh on the raw donor.
    p = m.primitives[prim_index]
    pos = standing[prim_index][0]
    helmet = pos[:, 1] > pos[:, 1].max() - .02 * np.ptp(pos[:, 1])
    # Donor meshes include weapon and shield. Measure standing body height from the helmet and actual body.
    body = np.concatenate([s[0] for s in standing[:2 if donor else 1]])
    H = np.ptp(body[:, 1])
    feet_body = standing[1 if donor else 0][0]
    soles = [(feet_body[:,1]<feet_body[:,1].min()+.15*H)&(s*feet_body[:,0]>0) for s in (1,-1)]
    assert np.count_nonzero(helmet) >= 3 and all(np.any(mask) for mask in soles)
    up = np.linalg.solve(rest[head, :3, :3], [0, 1, 0])
    out = {}
    for i, gait in enumerate(GAITS):
        clip = ('walk' if i == 0 else 'run') if donor else gait
        dur = float(max(m.clip_times(clip)))
        N = 120
        times = np.arange(N+1) * dur/N
        rows = []
        for t in times:
            w = m.world(m.sample(clip,t))
            posed = m.skinned_positions(w)
            points = posed[prim_index][0]
            foot_points = posed[1 if donor else 0][0]
            lows = [foot_points[mask,1].min() for mask in soles]
            axis = w[head,:3,:3] @ up
            rows.append([points[helmet,1].mean(), w[head,1,3], w[chest,1,3], w[pelvis,1,3],
                         np.degrees(np.arctan2(axis[2],axis[1])), w[foot[0],1,3], w[foot[1],1,3], *lows])
        series = np.array(rows)
        crown,h,c,pel,pitch,lf,rf,left_sole,right_sole = series[:-1].T
        rate = 1 if donor or gait == 'Running' else SPEED[i] * dur / STRIDE['installed' if old else 'candidate'][i]
        dt = dur/N/rate
        # Central differences around the full loop, including the final-to-first neighborhood.
        deriv = lambda a: (np.roll(a,-1) - np.roll(a,1)) / (2*dt)
        vel = deriv(crown)
        acc = deriv(vel)
        fft = abs(np.fft.rfft(crown-crown.mean()))
        # Use the same real-time window on all clips for velocity changes at authored key boundaries.
        phase = np.arange(N)/N
        dphase = rate / (48*dur)
        previous = np.interp(phase-dphase,phase,crown,period=1)
        following = np.interp(phase+dphase,phase,crown,period=1)
        step48 = np.max(abs(following-crown))
        accel48 = 48**2*np.max(abs(previous+following-2*crown))
        contacts = []
        for sole in (left_sole,right_sole):
            touching = sole < sole.min()+.01*H
            contacts.append((np.where(touching & ~np.roll(touching,1))[0]/N).tolist())
        pk = (np.roll(crown,1) < crown) & (np.roll(crown,-1) <= crown)
        out[gait] = dict(clip=clip, duration=dur, rate=rate, height=H, helmet_m=np.ptp(crown),
            helmet_body_pct=100*np.ptp(crown)/H, head_audit_pct=100*np.ptp(h)/(rest[head,1,3]-body[:,1].min()),
            chest_m=np.ptp(c), pelvis_m=np.ptp(pel), helmet_chest_m=np.ptp(crown-c),
            helmet_pelvis_m=np.ptp(crown-pel), pitch_deg=np.ptp(pitch), uneven=fft[1]/max(fft[2],1e-10),
            peak_speed_Hz=max(abs(vel))/H, peak_accel_Hz2=max(abs(acc))/H,
            step48_mm=1000*step48,accel48_H_s2=accel48/H,plant_phase=contacts,
            loop_seam_m=abs(series[-1,0]-series[0,0]), peaks_phase=(np.where(pk)[0]/N).tolist(),
            foot_low_phase=[a.argmin()/N for a in (lf,rf)], phase_samples=series[:-1].round(6).tolist())
    return out

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--revised')
    args = parser.parse_args()
    paths = [('installed',BODY),('candidate',ROOT/'work/before-head-bob.glb'),('donor',DONOR)]
    if args.revised:
        paths.append(('revised',args.revised))
    results = {label: sample(path, label) for label,path in paths}
    (OUT/'metrics.json').write_text(json.dumps(results,indent=2))
    for label,clips in results.items():
        for name,v in clips.items():
            print(label,name, ' '.join(f'{k}={v[k]:.3f}' for k in ('rate','height','helmet_m','helmet_body_pct','head_audit_pct','helmet_pelvis_m','pitch_deg','uneven','peak_accel_Hz2','loop_seam_m')))
