"""bob_cand.py old=<glb> installed=<glb> candidate=<glb>: opus_wave/bob.py on named files."""
"""Head movement in walks and runs, old against new, from viewer/data.js. Numbers are % of the head joint's height, so sizes compare.
up = vertical travel of the head, pel = of the pelvis, side / fwd = head sideways / forward-back, nod / tilt / turn = head rotation range in degrees.
bumps = head rises per cycle (a gait has 2), quick = bounce faster than that, jump = largest vertical step in 1/16 of the cycle. Last column: what is over the limit."""
import json
import sys; sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave'); from sway import *
ro={'walking':'Walk','run':'Run','sprint':'Sprint'}; D=[dict(id='lizardman peasant',**{k:dict(url='../'+str(__import__('pathlib').Path(v).resolve()),clips=ro) for k,v in (x.split('=') for x in sys.argv[1:])})]
def head(P,names):
    n=next(x for x in names if x in P[0]); return np.array([f[n] for f in P])
def rot(p,clip,T):
    pass
for c in D:
    for k in [x for x in c if x!='id']:
        p=c[k]['url'][3:]; d,_=load(p); have=[a['name'] for a in d['animations']]
        roles=c[k].get('clips') or c[k].get('roles'); seen=set()
        for r in('walking','run','sprint','running'):
            v=roles.get(r) if isinstance(roles,dict) else None
            v=v.get('clip') if isinstance(v,dict) else v
            if not v or v in seen or v not in have: continue
            seen.add(v); P,T=pose(p,v,48); h=head(P,['B_Head','Head']); q=head(P,['B_Pelvis','Hips']); H=h[:,1].mean()/100
            rk='_RB_Head' if '_RB_Head' in P[0] else None; ang='      -'
            if rk:
                M=np.array([f[rk] for f in P]); M=M/np.linalg.norm(M,axis=1,keepdims=True); m=M[0]; A=np.einsum('nij,kj->nik',M,m)  # relative to frame 0, world axes
                nod=np.degrees(np.unwrap(np.arctan2(A[:,2,1],A[:,2,2]))); tilt=np.degrees(np.unwrap(np.arctan2(A[:,1,0],A[:,1,1]))); turn=np.degrees(np.unwrap(np.arctan2(A[:,0,2],A[:,2,2])))
                ang=f'nod {np.ptp(nod):4.0f} tilt {np.ptp(tilt):4.0f} turn {np.ptp(turn):4.0f}'
            y=h[:-1,1]/H; n=len(y); amp=np.abs(np.fft.rfft(y-y.mean()))*2/n; extra=np.sqrt((amp[3:9]**2).sum())  # bounce faster than two per cycle
            smooth=np.fft.irfft(np.where(np.arange(len(amp))<=10,np.fft.rfft(y),0),n); hits=int(((smooth>np.roll(smooth,1))&(smooth>=np.roll(smooth,-1))&(smooth-smooth.min()>.35*np.ptp(smooth))).sum())
            jump=max(abs(y-np.roll(y,3)))
            lim=(4.0,4.5,6,6) if r=='walking' else (5.5,5.0,7,7); val=(np.ptp(h[:,1])/H,np.ptp(h[:,0])/H,np.ptp(nod) if rk else 0,np.ptp(tilt) if rk else 0)
            bad=[t for t,a,b in zip(('up','side','nod','tilt'),val,lim) if a>b+.05]+(['jerky'] if extra>.8 else [])
            ang+=f' bumps {hits} quick {extra:3.1f} jump {jump:3.1f}  {",".join(bad)}'
            print(f"{c['id'][:16]:17}{k:10}{r:8}{v:9}{T:.2f}s up {np.ptp(h[:,1])/H:5.1f} pel {np.ptp(q[:,1])/H:5.1f} side {np.ptp(h[:,0])/H:5.1f} fwd {np.ptp(h[:,2])/H:5.1f} {ang}")
