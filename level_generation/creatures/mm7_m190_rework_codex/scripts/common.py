"""Project paths and the existing OpenYAMM GLB readers."""
from pathlib import Path
import sys
import json
import numpy as np
P = Path(__file__).resolve().parents[1]
C = P.parent
ROOT = C.parents[1]
OLD = P/'work/before_rework/mm7_m190.glb'
AXE = OLD.with_name('mm7_m190_axe.glb')
DONOR = C/'mm9_dwarf_claude/source/true/dwarf_true.glb'
GRAFT = C/'mm9_dwarf_reduce_claude/export_mp/mm9_dwarf.glb'
OUT = P/'export/mm7_m190.glb'
MET = P/'review/metrics'
sys.path[:0] = [str(d) for d in (C/'claude_shared/floor', C/'claude_shared', C/'claude_shared/postprocess',
                                  ROOT/'tools', ROOT/'tools/mm9_import_discovery',
                                  C/'lod_repair_claude/scripts')]
from glb_pose import Glb, Model
sys.path.extend(str(next((C/'claude_shared'/env/'lib').glob('python*/site-packages'))) for env in ('meshlab_venv','gltf_venv'))
from transfer_textures import pieces as components

def save(path,data):
    path.write_text(json.dumps(data,indent=2,default=lambda v:v.tolist())+'\n')

def primitive(g,mesh=0):
    p=g.json['meshes'][mesh]['primitives'][0]
    pos=g.accessor(p['attributes']['POSITION'])
    tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    return p,pos,tri

def index(model):
    return {n['name']:i for i,n in enumerate(model.glb.json['nodes'])}

def normalize(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)

def axes(a,b):
    a=normalize(a);b=normalize(b-np.dot(b,a)*a)
    return np.column_stack([a,b,np.cross(a,b)])

def finger(side,digit,segment):
    prefix='B_'+side+'_Finger'+str(digit)
    return prefix+(('.00' if side=='R' and digit==0 else '')+str(segment-1) if segment>1 else '')

def bone_map():
    names={'B_Pelvis':'Bip01 Spine','B_Spine':'Bip01 Spine1','B_Spine2':'Bip01 Neck','B_Head':'Bip01 Head'}
    for side in 'LR':
        for part in ('UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0'):
            names['B_'+side+'_'+part]='Bip01 '+side+' '+part
        for digit,word in enumerate(('Thumb','Index','Middle','Ring','Pinky')):
            for segment in (1,2,3):
                names[finger(side,digit,segment)]='Bip01 '+side+' '+word+str(segment)
    return names

def graft_frames(old,donor):
    oi,di=index(old),index(donor)
    ow,dw=old.world({}),donor.world({})
    fits={}
    for s in 'LR':
        wrist='B_'+s+'_Hand'; dwrist='Bip01 '+s+' Hand'
        def palm(wrist,index,world,base,end):
            ids=[index[n] for n in (base[0],base[1],end,wrist)]
            a,b,c,d=world[ids,:3,3]
            return axes(c-d,a-b)
        src=palm(dwrist,di,dw,('Bip01 '+s+' Index1','Bip01 '+s+' Pinky1'),'Bip01 '+s+' Middle1')
        dst=palm(wrist,oi,ow,(finger(s,1,1),finger(s,4,1)),finger(s,2,1))
        rot=dst@src.T
        fits[s]=(rot,dw[di[dwrist],:3,3],ow[oi[wrist],:3,3])
    return fits

def effective_scales(rows):
    from floor_audit import standing_sprite_scales
    scale=standing_sprite_scales('mm7')
    return [r['scale']*scale[r['descriptor']]/scale[r.get('scale_reference',r['descriptor'])] for r in rows]
