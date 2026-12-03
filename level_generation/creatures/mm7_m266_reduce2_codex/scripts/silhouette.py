"""Measure identical-camera orthographic silhouette IoU from the rendered LOD0 triangles."""
from pathlib import Path
import json
import sys
import numpy as np
from PIL import Image,ImageDraw

p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
m=Model(Glb(p/'work/before_rework/mm7_m266.glb'))
def faces(g):
    body,heads=g.json['meshes'][0]['primitives']
    return np.concatenate([g.accessor(body['indices']),g.accessor(heads['indices'])+len(m.primitives[0]['positions'])]).reshape(-1,3).astype(int)
meshes = {'before':faces(m.glb),'r80':faces(Glb(p/'work/r80.glb')),'r20':faces(Glb(p/'work/r20.glb'))}
report = {}
for clip,time in [('Standing',0),('Walking',.31),('Attack',.62)]:
    points = np.concatenate([x for x,_ in m.skinned_positions(m.world(m.sample(clip,time)))])
    for name,d in dict(front=(0,0,1),back=(0,0,-1),left=(1,0,0),right=(-1,0,0),quarter=(-.78,.44,1),top=(0,1,0)).items():
        direction=np.array(d,dtype=float)
        direction/=np.linalg.norm(direction)
        right=np.cross((0,0,1) if name=='top' else (0,1,0),direction)
        right/=np.linalg.norm(right)
        uv=points@np.stack([right,np.cross(direction,right)],axis=1)
        px=np.rint((uv-uv.min(0))*(736/np.ptp(uv,axis=0).max())+16).astype(int)
        masks={}
        for tag,t in meshes.items():
            im=Image.new('1',(768,768))
            draw=ImageDraw.Draw(im)
            for coords in px[t].reshape(-1,6).tolist():
                draw.polygon(coords,fill=1)
            masks[tag]=np.asarray(im)
        report[f'{clip}_{name}']={tag:float((base & masks['before']).sum()/(base | masks['before']).sum())
                                   for tag,base in masks.items() if tag!='before'}
(p/'review/gates/silhouette.json').write_text(json.dumps(report,indent=2)+'\n')
