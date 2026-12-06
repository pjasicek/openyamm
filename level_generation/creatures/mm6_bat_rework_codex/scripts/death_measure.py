"""Dense Death interval diagnostics in target joint space and on the exported skin."""
from common import *
from surface import palette,surfaces
import numpy as np
from scipy.spatial.transform import Rotation
out=P/'review/death_revision'
result={}
for label,source in [('installed',OLD),('previous',out/'previous-pilot.glb'),('corrected',OUT)]:
    m=Model(Glb(source));a=surfaces(m)[0]
    keys=np.linspace(0,1,97)
    jt=m.joints;names=[m.glb.json['nodes'][i]['name'] for i in jt]
    qs=[];heights=[];positions=[]
    for t in keys:
        values=m.sample('Death',t)
        qs.append([values.get(i,m.rest[i])[1] for i in jt])
        positions.append(a.skin(palette(m,'Death',t))[a.used])
    q=np.array(qs)
    angle=np.rad2deg(2*np.arccos(np.clip(abs((q[1:]*q[:-1]).sum(2)),0,1)))
    pos=np.array(positions);vel=np.diff(pos,axis=0)*96
    speed=np.linalg.norm(vel,axis=2);acc=np.linalg.norm(np.diff(vel,axis=0)*96,axis=2)
    rows=[]
    for i,ang in enumerate(angle):
        rows.append(dict(start_s=i/96,dominant=names[np.argmax(ang)],max_deg=float(ang.max()),rms_speed=float(np.sqrt((speed[i]**2).mean())),max_speed=float(speed[i].max()),p95_acceleration=float(np.percentile(acc[max(i-1,0)],95))))
    dense=np.array([a.skin(palette(m,'Death',t))[a.used] for t in np.linspace(0,1,385)])
    corpse=a.skin(palette(m,'Dead',0))[a.used]
    result[label]=dict(sha=sha(source),intervals=rows,peak_deg=float(angle.max()),peak_speed=float(speed.max()),peak_p95_acceleration=max(r['p95_acceleration'] for r in rows),vertical_range_m=[float(dense[:,:,1].min()),float(dense[:,:,1].max())],settle_m=float(np.linalg.norm(dense[-1]-corpse,axis=1).max()))
    print(label,sorted([(round(r['max_deg'],1),round(r['start_s'],3),r['dominant']) for r in rows],reverse=True)[:6],sorted([(round(r['p95_acceleration']),round(r['start_s'],3)) for r in rows],reverse=True)[:5],flush=True)
save(out/'kinematics.json',result)
