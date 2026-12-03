"""Measure face/hair against the lateral shoulders, above the jaw used by the original fighter clearance gate."""
from pathlib import Path
import sys
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from contacts import Glb,Model,components,compact_faces,surface,crossings
base=Glb(root/'work/before_rework/mm6_fgt.glb');ref=Model(base)
p=ref.primitives[0];tri=p['triangles'];v=p['positions'];rest=ref.world({})
n={x['name']:i for i,x in enumerate(base.json['nodes'])}
jaw=rest[n['B_Head'],1,3]-.02;axis=rest[n['B_Neck'],0,3]
uv=base.accessor(base.json['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0'])
head=uv[tri][:,:,0].min(1)>.5
head&=v[tri,1].min(1)>jaw
indices=list(components(v,tri));outside=abs(v[tri,0]-axis).min(1)>.12
mask=np.zeros(len(tri),bool)
for ids,faces in indices[:4]:
    mask|=np.isin(tri,ids).all(1)&outside
assert head.sum()>100 and mask.sum()>50
out={}
for tag,file in [('before',root/'work/before_rework/mm6_fgt.glb'),('candidate',root/'export/mm6_fgt.glb')]:
    m=Model(Glb(file));faces=m.primitives[0]['triangles'];upper=compact_faces(faces[head]);shoulder=compact_faces(faces[mask])
    results={}
    for clip in m.clips:
        duration=max(m.clip_times(clip));ts=np.unique(np.r_[m.clip_times(clip),np.linspace(0,duration,int(np.ceil(duration*96))+1)])
        hit=[]
        for t in ts:
            positions=m.skinned_positions(m.world(m.sample(clip,t)))[0][0]
            count=crossings(surface(positions,upper),surface(positions,shoulder))
            if count:hit.append([round(float(t),4),count])
        results[clip]=dict(samples=len(ts),crossings=hit)
    out[tag]=results
(root/'review/gates/face-clearance.json').write_text(json.dumps(out,indent=2))
