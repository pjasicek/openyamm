"""Two local deformations on the accepted triangulation. Work in construction mm."""
from pathlib import Path
import numpy as np,sys,json,subprocess
import fairing
from outline import curves,hair_edge
P=Path(__file__).resolve().parents[1]
w=P/'work'
out=P/'review/s3'
out.mkdir(exist_ok=True)
assert not (w/'uv.blend').exists()
d=np.load(w/'surface.npz')
v=d['v'].copy()
t,tags=d['tri'],d['tags']
x,y,z=v.T
front=(y<-101)&(abs(x)<36)&(z>1653)&(z<1690)&np.isin(np.arange(len(v)),t[tags=='Face'])
# One shallow parabola through the upper brow plane, feathered towards the temples.
y[front]+=(.010*x[front]**2+.23*(z[front]-1664)-123-y[front])*np.clip((36-abs(x[front]))/12,0,1)
rear=(y>24)&(z>1515)&(z<1574)&np.isin(np.arange(len(v)),t[tags=='Hair'])
# Roll the free ends inwards. Lift the outer arc, leaving the skin junction in place.
f=np.clip((y[rear]-40)/25,0,1)*np.exp(-((z[rear]-1532)/19)**2)
y[rear]-=f*4.5
x[rear]*=1-.042*f
z[rear]+=f*4.3
rim=hair_edge(t,tags,v)
c=d['v'][t].mean(1)
use=(tags=='Hair')|((tags=='Neck')&(c[:,2]>1500))|((tags=='Face')&(c[:,2]>=1648))
use|=(np.isin(t,rim).sum(1)>=2)&np.isin(tags,['Face','Ear'])
tri,labels=t[use],tags[use]
free=np.flatnonzero(front|rear)
np.savez(w/'turn.npz',v=v,tri=tri,tags=labels,free=free,sharp=d['sharp'],rim=rim,bottom=[],cloth=np.empty((0,2),int))
subprocess.run([sys.executable,'-B',fairing.__file__,w/'turn.npz',w/'turn.npy'],check=True)
v=np.load(w/'turn.npy')
delta=v-d['v']
assert np.allclose(delta[~(front|rear)],0)
stats=dict(changed=int((np.linalg.norm(delta,axis=1)>1e-6).sum()),max_move_mm=float(np.linalg.norm(delta,axis=1).max()*1578/1750))
stats['smooth']=fairing.angles(v,tri,fairing.pairs(v,tri,labels,set(map(tuple,d['sharp']))))
stats['hair_turn']={}
for key,row,a,_ in curves(rim,[]):
    angle=np.radians(a)
    e=np.diff(v[row]@[[np.cos(angle),0],[np.sin(angle),0],[0,1]],axis=0)
    e/=np.linalg.norm(e,axis=1)[:,None]
    stats['hair_turn'][key]=float(np.degrees(np.arccos((e[1:]*e[:-1]).sum(1).clip(-1,1))).max())
print(stats)
assert max(stats['hair_turn'].values())<=35 and all(i['over_35']==0 for i in stats['smooth'].values())
(out/'shape.json').write_text(json.dumps(stats,indent=2))
