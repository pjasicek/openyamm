"""angles of thighs and skirt panels against the pelvis, and height of the front hem against the belt, per clip"""
import sys
from solve import *
from kit import Rig, clips
def rep(rig,cl,names=('Jog','Attack','Walking','Fidget','Hit','Standing')):
    b=Rig(rig); c=clips(cl); hem=np.unique(b.f[b.tag=='Hem']); v=b.v[hem]; mid=hem[(np.abs(v[:,0])<.05)&(v[:,1]<0)]; fr={'L':hem[(v[:,0]>.05)&(v[:,0]<.13)&(v[:,1]<0)],'R':hem[(v[:,0]<-.05)&(v[:,0]>-.13)&(v[:,1]<0)]}
    ip=b.i['B_Pelvis']
    for n in names:
        r,p=c[n]; pr=r[:,ip]; out=[]
        for i in range(len(r)):
            V=b.skin(r[i],p[i]); loc=lambda q:((V[q]-p[i,ip])@pr[i])[:,2].max()
            th={k:np.degrees(np.arctan2(*(lambda u:(-u[1],-u[2]))(pr[i].T@(p[i,b.i[f'B_{k}_Calf']]-p[i,b.i[f'B_{k}_Thigh']])))) for k in 'LR'}
            an={j:np.degrees(np.linalg.norm(Ro.from_matrix(pr[i].T@r[i,b.i[j]]).as_rotvec())) for j in ('Front','ApronL','ApronR','SkirtL','SkirtR')}
            out.append([th['L'],th['R'],*an.values(),1e3*loc(mid),1e3*loc(fr['L']),1e3*loc(fr['R'])])
        o=np.array(out); print(n,'cols thighL thighR Front ApL ApR SkL SkR hemMid hemL hemR (mm over pelvis joint)'); st=1 if n in('Jog',) else 3
        for i in range(0,len(o),st): print(f'{i:3d}',o[i].round(0).astype(int).tolist())
    print('pelvis z',b.pos[ip])
if __name__=='__main__': rep(P/'work/claude/rig.npz',P/'work/claude/clips.npz')
