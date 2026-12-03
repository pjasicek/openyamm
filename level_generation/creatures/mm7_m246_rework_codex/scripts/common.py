from pathlib import Path
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation as R
ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[2]
SHARED = ROOT.parent/'claude_shared'
sys.path[:0] = [str(SHARED/'floor'), str(REPO/'tools/mm9_import_discovery'), str(REPO/'tools')]
from glb_pose import Glb, Model, trs_matrix
BEFORE = ROOT/'work/before_rework'
BODY = BEFORE/'mm7_m246.glb'
SWORD = BEFORE/'mm7_m246_sword.glb'
EXPORT = ROOT/'export/mm7_m246.glb'
def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def save(path,data):
    path.write_text(json.dumps(data,indent=2,default=lambda v:v.tolist())+'\n')
import hashlib
SHARED_GATES=SHARED/'gates'
sys.path.insert(0,str(SHARED_GATES))
import run_gates as gg
DONOR=ROOT/'work/donor/true.glb'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def world_at(rig,clip,times):
    anim=next((x for x in rig.doc.get('animations',[]) if x['name']==clip),None)
    assert clip is None or anim
    return np.linalg.inv(gg.C)@rig.pose(anim,np.asarray(times))
def tip_geometry(lod=0):
    g=Glb(SWORD)
    p=g.json['meshes'][lod]['primitives'][0];v=g.accessor(p['attributes']['POSITION'])
    tip=v[v[:,1].argmax()]
    cutting=v[(v[:,1]>.55)&(v[:,1]<.9)]
    if not len(cutting):cutting=v[(v[:,1]>.3)&(v[:,1]<.94)]
    edge=cutting[cutting[:,0].argmax()] if len(cutting) else tip
    return tip,edge
