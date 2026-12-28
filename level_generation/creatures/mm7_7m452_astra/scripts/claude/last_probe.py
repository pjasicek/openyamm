"""rows of the arm: along, count, radii in the arm's cross axes, weights"""
from kit import *
import skel
b=Rig(P/'work/claude/rig.npz'); B=b.pos
def arm(s):
    S,E,H=(B[b.i[f'B_{s}_'+x]] for x in ('UpperArm','Forearm','Hand')); return S,E,H
if __name__=='__main__':
    c=clips(P/'work/claude/clips.npz')
    for s in 'LR':
        S,E,H=arm(s); u=(H-E)/np.linalg.norm(H-E); uu=(E-S)/np.linalg.norm(E-S)
        J=[b.i[f'B_{s}_'+x] for x in ('Clavicle','UpperArm','ForearmHinge','Forearm','ForearmTwist','Hand')]
        for tag in ('Skin','Cuff'+s):
            q=np.unique(b.f[b.tag==tag]); q=q[(b.w[q][:,J].sum(1)>.5)]
            for name,O,d,L in (('upper',S,uu,np.linalg.norm(E-S)),('fore',E,u,np.linalg.norm(H-E))):
                a=(b.v[q]-O)@d; 
                for lo in np.arange(-.04 if name=='fore' else .06,L+.04,.02):
                    k=q[(a>=lo)&(a<lo+.02)]
                    if len(k)<3: continue
                    r=np.linalg.norm(b.v[k]-O-((b.v[k]-O)@d)[:,None]*d,axis=1)
                    print(s,tag,name,f'{lo*1e3:4.0f}',len(k),'r',(r.min()*1e3).round(0),(r.max()*1e3).round(0),'w',b.w[k][:,J].mean(0).round(2))
        if s=='L': continue
    # twist angle of forearm twist vs forearm over clips
    from scipy.spatial.transform import Rotation as Ro
    for n,(r,p) in c.items():
        for s in 'LR':
            f=r[:,b.i[f'B_{s}_Forearm']];t=r[:,b.i[f'B_{s}_ForearmTwist']]; u=(arm(s)[2]-arm(s)[1]); u/=np.linalg.norm(u)
            a=np.degrees(Ro.from_matrix(np.swapaxes(f,1,2)@t).as_rotvec()@u); e=np.degrees(np.linalg.norm(Ro.from_matrix(np.swapaxes(r[:,b.i[f'B_{s}_UpperArm']],1,2)@f).as_rotvec(),axis=1)); h=t; hh=np.degrees(np.linalg.norm(Ro.from_matrix(np.swapaxes(t,1,2)@r[:,b.i[f'B_{s}_Hand']]).as_rotvec(),axis=1)); print(n,s,'twist',a.min().round(0),a.max().round(0),'elbow',e.min().round(0),e.max().round(0),'hand vs twist',hh.min().round(),hh.max().round())
