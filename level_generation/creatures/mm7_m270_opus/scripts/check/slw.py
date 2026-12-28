"""width of the upper-arm mail across the projected upper arm, front view of the stand, y66..69 (point 18)"""
import sys; sys.argv=['x',*sys.argv[1:]]; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/scripts/check')
from skprof import *
N=[str(x) for x in g['names']]
for S_ in 'LR':
    s=I(f'Sleeve.{S_}'); s=s[part[s]==PN.index(f'Sleeve.{S_}')]; X=skin('Standing',0,s); e=edges(s); a,b=(c['Standing|p'][0,N.index(f'B_{S_}_{k}')][[0,2]] for k in ('UpperArm','Forearm')); d=(b-a)/np.linalg.norm(b-a); n=np.array([d[1],-d[0]]); o=[]
    for y in range(58,72):
        z=(199-y-.5)*PX; m=a+d*((z-a[1])/d[1]); Y=np.c_[X[:,0]*0,(X[:,[0,2]]-m)@n,(X[:,[0,2]]-m)@d]; p,q=Y[e[:,0]],Y[e[:,1]]; k=p[:,2]*q[:,2]<0; t=(-p[k,2]/(q[k,2]-p[k,2]))[:,None]; v=(p[k]+(q[k]-p[k])*t)[:,1]; o.append(f'{y}:{np.ptp(v)/PX:.1f}' if len(v) else f'{y}:-')
    print(S_,' '.join(o))
