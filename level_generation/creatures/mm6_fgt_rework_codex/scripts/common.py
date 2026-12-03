from pathlib import Path
import sys
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[1]
SHARED=ROOT.parent/'claude_shared'
sys.path.insert(0,str(SHARED/'floor'))
from glb_pose import Glb, Model
BEFORE=ROOT/'work/before_rework'
BODY=BEFORE/'mm6_fgt.glb'
MACE=BEFORE/'mm6_fgt_mace.glb'
DONOR=ROOT.parent/'mm9_highwayman_claude/source/true/highwayman1_true.glb'
EXPORT=ROOT/'export/mm6_fgt.glb'
def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def basis(along,across):
    a=unit(along)
    c=unit(np.cross(a,across))
    return np.column_stack((a,np.cross(c,a),c))
def swing(a,b):
    a,b=unit(a),unit(b)
    axis=np.cross(a,b)
    return Rotation.from_rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis),a@b)).as_matrix()
def trs(node,mat):
    node['translation']=mat[:3,3].tolist()
    node['rotation']=Rotation.from_matrix(mat[:3,:3]).as_quat().tolist()
    node.pop('scale',None)
def names(g):
    return {n['name']:i for i,n in enumerate(g.json['nodes'])}
