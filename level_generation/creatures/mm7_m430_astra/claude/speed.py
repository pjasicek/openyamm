"""speed.py: Attack: speed of the knife hand, the dagger tip and the head in m/s per frame, and whether anything stands still after the hit. The clip is solved in memory."""
import io,contextlib
import numpy as np
import clipset
from clips import names
from posed import Pose
from scipy.interpolate import CubicSpline
with contextlib.redirect_stdout(io.StringIO()):t,r,v=clipset.Attack()
ix=names.index;p=Pose(0);p.clip('Attack');K=p.knife(0);h=ix('B_R_Hand');loc=(K-v[0,h])@r[0,h];tip=np.linalg.norm(loc,axis=1).argmax();T=np.array([r[i,h]@loc[tip]+v[i,h] for i in range(len(t))])
S=lambda x:np.linalg.norm(np.diff(x,axis=0),axis=1)*30
c={n:S(v[:,ix(b)]) for n,b in (('hand','B_R_Hand'),('left','B_L_Hand'),('head','B_Head'),('hip','B_Pelvis'))};c['tip']=S(T);turn=np.degrees([np.arccos(np.clip((np.trace(r[i,ix('B_Spine2')].T@r[i+1,ix('B_Spine2')])-1)/2,-1,1)) for i in range(len(t)-1)])
print('frame  '+'  '.join(f'{k:>5}' for k in c)+'  chest deg/frame')
for i in range(8,45):print(f'{i:2}-{i+1:2}  '+'  '.join(f'{q[i]:5.2f}' for q in c.values())+f'  {turn[i]:5.2f}'+('   < hit' if i==17 else ''))
f=CubicSpline(np.arange(len(t)),v[:,h]);u=np.linspace(0,len(t)-1,2000);print('peak of the hand between frames %.2f m/s'%(np.linalg.norm(f(u,1),axis=1).max()*30));k=[i for i in range(18,42) if c['hand'][i]<.15 and c['left'][i]<.15 and c['head'][i]<.08];print('frames after the hit on which hands and head stand still:',k)
