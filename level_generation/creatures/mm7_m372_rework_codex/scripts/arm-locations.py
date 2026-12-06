"""Identify the source vertex and contacted face at each recorded standard signed-distance peak."""
from common import P, C, projection, unit
from pathlib import Path
import hashlib, json, numpy as np, sys
gate=C/'mm9_peasantf8_claude/scripts/arm_hand_gate.py'
source=P/'export/mm7_m372.glb'
args=[str(gate),str(source),'unused','--side','L= L ','--side','R= R ','--outer-only','--exact']
sys.argv=args
env={'__file__':str(gate)}
exec(compile(gate.read_text().split("rep = {'chains'")[0],str(gate),'exec'),env)
ref=json.loads((P/'review/gates/revised-arms.json').read_text())
result={}
for clip, sides in ref['clips'].items():
    result[clip]={}
    for side, peak in sides.items():
        subset=env['SID'][side];out=result[clip][side]={}
        for part,key in [('hand','hv'),('forearm','fv')]:
            frame=peak[part+'_frame48'];t=frame/48
            _,p=env['posed'](clip,t)
            idx=subset[key];tris=env['tris'][subset['body_f']]
            tri,bary=projection(p[idx],p,tris,k=40)
            selected=tris[tri];verts=p[selected];q=np.einsum('ij,ijk->ik',bary,verts)
            gap=np.linalg.norm(p[idx]-q,axis=1)
            n=unit(np.cross(verts[:,1]-verts[:,0],verts[:,2]-verts[:,0]))
            z=np.sum((p[idx]-q)*n,axis=1);depth=np.where((z<0)&(gap<=.06),-z,0)
            i=int(depth.argmax());mm=round(float(depth[i])*1000,3)
            assert abs(mm-10*peak[part+'_in_body_cm'])<.55,(clip,side,part,mm)
            out[part]=dict(frame=frame,depth_mm=mm,vertex_bone=env['dom'][idx[i]],target_bones=env['dom'][selected[i]].tolist(),face_barycentric=bary[i].round(5).tolist())
(P/'review/gates/arm-locations.json').write_text(json.dumps(dict(source=hashlib.sha256(source.read_bytes()).hexdigest(),clips=result),indent=1))
