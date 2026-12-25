import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from fk import *
np.set_printoptions(precision=2,suppress=True,linewidth=200)
u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
def twist(R,ax):  # per-frame rotation step split into spin about the bone axis and swing
    out=[]
    for a,b,x in zip(R[:-1],R[1:],ax[:-1]):
        D=b@a.T; ang=np.degrees(np.arccos(np.clip((np.trace(D)-1)/2,-1,1))); w=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]]); w=w/(np.linalg.norm(w)+1e-9); out.append((ang*w@x,ang*np.sqrt(max(0,1-(w@x)**2))))
    return np.array(out)
old='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/work/keep_attackend/mm6_mfp.glb'
for lab,p in [('new','/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/work/tmp/try.glb'),('old',old)]:
    g=G('mm6_mfp',p); t,W=g.world('Attack')
    if 'B_R_UpperArm' not in W: print([k for k in W if k and '_R_' in k]); continue
    sh,el,ha=[W[k][:,:3,3] for k in ('B_R_UpperArm','B_R_Forearm','B_R_Hand')]
    ua,fa=u(el-sh),u(ha-el); bend=np.degrees(np.arccos((ua*fa).sum(1))); pole=u(np.cross(ua,fa))
    R=lambda k:W[k][:,:3,:3]/np.linalg.norm(W[k][:,:3,:3],axis=1,keepdims=True)
    tu,tf,th=twist(R('B_R_UpperArm'),ua),twist(R('B_R_Forearm'),fa),twist(R('B_R_Hand'),fa)
    # turn of the elbow's hinge direction about the upper arm, seen by the eye (0 = arm swings as a whole)
    pt=[np.degrees(np.arctan2(np.dot(np.cross(p,q-(q@x)*x),x),p@(q-(q@x)*x))) for p,q,x in zip(pole[:-1],pole[1:],ua[1:])]
    print(lab,'time bend | upperarm spin,swing | hinge turn | forearm spin,swing | hand spin | elbow xyz')
    for i in range(12,26):
        if i<len(t): print(f'{i} {t[i]:.3f} {bend[i]:6.1f} | {tu[i-1][0]:7.1f} {tu[i-1][1]:6.1f} | {pt[i-1]:7.1f} | {tf[i-1][0]:7.1f} {tf[i-1][1]:6.1f} | {th[i-1][0]:7.1f} |',el[i],ha[i])
