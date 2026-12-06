"""Measure torso-relative face direction and the held gaze under locomotion on the actual source."""
from common import *
import hashlib
out={}
for name,src in [('installed',oldpath),('candidate',P/'export/mm7_m372.glb')]:
    m=model(src);ids={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
    head,pel=ids['B_Head'],ids['B_Pelvis' if name=='installed' else 'FHP Pelvis']
    rest=m.world({});r={}
    for cl in ('Standing','Walk2','Walking','Jog','Hit','Fidget'):
        a=[]
        for t in np.linspace(0,max(m.clip_times(cl)),121):
            w=m.world(m.sample(cl,t));f=(w[head,:3,:3]@rest[head,:3,:3].T)[:,2];p=(w[pel,:3,:3]@rest[pel,:3,:3].T).T@f
            a.append([np.rad2deg(np.arctan2(f[1],np.linalg.norm(f[[0,2]]))),np.rad2deg(np.arctan2(p[0],p[2]))])
        v=np.asarray(a);r[cl]=dict(world_pitch_deg=[round(float(i),2) for i in [v[:,0].min(),v[:,0].max()]],pelvis_relative_yaw_deg=[round(float(i),2) for i in [v[:,1].min(),v[:,1].max()]])
    out[name]=dict(source=hashlib.sha256(src.read_bytes()).hexdigest(),clips=r)
(P/'review/gates/gaze.json').write_text(json.dumps(out,indent=2))
