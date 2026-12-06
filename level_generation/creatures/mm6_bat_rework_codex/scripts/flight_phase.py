"""Measure the active part of the beat separately from the closed clip duration."""
from common import P,OLD,OUT,Model,Glb,save
from PIL import Image
from scipy.spatial.transform import Rotation
import numpy as np

def measure(times,height,unit):
    y=np.asarray(height);dy=np.diff(y)/np.diff(times);speed=abs(dy)
    return dict(cycle_s=float(times[-1]),sample_count=len(times),height_unit=unit,top_s=float(times[np.argmax(y)]),
        bottom_s=float(times[np.argmin(y)]),above_ten_percent_peak_speed_s=float(np.diff(times)[speed>speed.max()*.1].sum()),
        downstroke_above_threshold_s=float(np.diff(times)[dy<-speed.max()*.1].sum()),
        closed_height_difference=float(abs(y[-1]-y[0])),samples=[[round(float(t),5),round(float(h),6)] for t,h in zip(times,y)])
heights=[]
for l in 'abcdef':
    a=np.asarray(Image.open(P.parent/'mm6_bat/native'/f'batwa{l}0.png').getchannel('A'))
    y,x=np.where(a>127);w=np.ptp(x);trunk=abs(x-(x.max()+x.min())*.5)<w*.06
    h=np.median(y[trunk])-.5*(np.median(y[x<x.min()+w*.08])+np.median(y[x>x.max()-w*.08]))
    heights.append(h)
result={'native':measure(np.arange(7)*.125,heights+heights[:1],'sprite pixels relative to central silhouette')}
for label,path,clip,pivot in [('donor',P/'work/donor/bat.glb','StandAir','Bcenter'),('before',OLD,'Fly','Spine1'),('after',OUT,'Fly','Spine1')]:
    m=Model(Glb(path));root=next(i for i,n in enumerate(m.glb.json['nodes']) if n.get('name')==pivot)
    def vertices(w):return np.vstack([v for v,tr in m.skinned_positions(w)])
    bind=vertices(m.world({}));x=bind[:,0];span=np.ptp(x)
    left=x<x.min()+span*.08;right=x>x.max()-span*.08
    end=m.clip_times(clip)[-1];times=np.linspace(0,end,round(end*192)+1);height=[]
    for t in times:
        w=m.world(m.sample(clip,t));v=vertices(w);height.append(.5*(np.median(v[left,1])+np.median(v[right,1]))-w[root,1,3])
    result[label]=measure(times,height,'model units above trunk joint')
    if label in ['before','after']:
        n=next(i for i,a in enumerate(m.glb.json['nodes']) if a.get('name')=='Spine1')
        t=np.linspace(0,1,97);q=Rotation.from_quat([m.sample('Death',e).get(n,m.rest[n])[1] for e in t])
        result[label]['death_root_largest_deg_per_96Hz_interval']=float(np.rad2deg((q[1:]*q[:-1].inv()).magnitude()).max())
result['method']='Sprite: median of outer 8% on each side relative to central 12%, linearly interpolated between native ticks. Models: same bind-space subsets tracked through skinning, relative to moving trunk. Active = absolute relative vertical speed above 10% of each cycle peak.'
save(P/'review/flight-phase.json',result)
