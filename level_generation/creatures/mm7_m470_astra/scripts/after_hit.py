"""Second review: the hands kept only 67 and 59 % of their speed in the first frame after the peak and then sped up again, because the chest turns into the next blow.
Finds for each hand a new clock for the way after the hit (same path of the arm, other times), so that its speed in the room falls evenly. Writes work/claude/after_hit.json, read by claws.py."""
from motion import *
import json
import claws
from scipy.optimize import least_squares
from scipy.interpolate import PchipInterpolator
f=np.arange(44.); d=np.load(W/'clips.npz'); pos,Rm=d['Attack|p'],d['Attack|R']; table={'R':list(range(44)),'L':list(range(44))}
n0=lambda s:(unit([s*.66,-.49,-.57]),unit([s*.10,-.93,.36])); thrust=curve(f,(0,0),(8,-.25),(12,-.36),(16,.48),(20,1),(25,.94),(35,.27),(43,0))
def hand(side,s):
    claws.AFTER=table; b=claws.attack(CLAW,joints,f); a='B_'+side+'_'; o=pos[:,names.index(a+'UpperArm')]; lu=norm(joints[a+'Forearm']-joints[a+'UpperArm']); lv=norm(joints[a+'Hand']-joints[a+'Forearm']); w=b['w'][:,None]; L=[Rotation.from_rotvec([.22*thrust[i]*b['w'][i],0,0]).as_matrix() for i in range(44)]
    u,v=(unit(n+(np.stack([L[i]@y[i] for i in range(44)])-n)*w) for n,y in zip(n0(s),b[side][:2])); return o+lu*u+lv*v
speed=lambda p: np.r_[0,norm(np.diff(p,axis=0),axis=1)*.03]
kept={}; plain=claws.blow
def blow(r,side,land,fr):        # the donor does not change while the clock does
    if side not in kept: kept[side]=plain(r,side,land,fr)
    return dict(kept[side])
claws.blow=blow
for side,s,h in (('R',-1,19),('L',1,25)):
    v0=speed(hand(side,s)); top=int(v0[:h+2].argmax()); print(side,'before from f',top,v0[top:top+16].round(1).tolist()); at=np.r_[h,h+1,h+2,h+3,h+4,h+6,h+8,h+11,43.]
    def clock(x): t=np.r_[h,h+np.cumsum(np.exp(x))]; t=h+(t-h)*(43-h)/(t[-1]-h); return np.r_[np.arange(h),PchipInterpolator(at,t)(np.arange(h,44))]
    def miss(x):
        table[side]=clock(x[:-1]).tolist(); table['late'+side]=float(x[-1]); v=speed(hand(side,s)); top_=int(v[:h+1].argmax()); v=v[top_:]; want=v[0]*.83**np.arange(0,len(v)); n=min(len(v),15); r=(v[1:n]-want[1:n])/2.; ratio=v[1:n]/np.maximum(v[:n-1],1.); return np.r_[r,9*np.maximum(0,.80-ratio[:6]),4*np.maximum(0,ratio[:9]-1),.05*x]
    x0=np.r_[np.log(np.diff(at)),.02]; q=least_squares(miss,x0,diff_step=.03,max_nfev=60); miss(q.x); print(side,'after',speed(hand(side,s))[top:top+16].round(1).tolist(),'late',round(table['late'+side],3),'clock',np.round(table[side][h:],1).tolist())
(W/'after_hit.json').write_text(json.dumps(table))
