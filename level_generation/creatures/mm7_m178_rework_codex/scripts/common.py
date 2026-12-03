from pathlib import Path
import hashlib, json, sys
import numpy as np
from scipy.spatial.transform import Rotation as R
ROOT = Path(__file__).resolve().parents[1]
C = ROOT.parent
REPO = C.parents[1]
SHARED = C/'claude_shared'
sys.path[:0] = [str(SHARED/'floor'), str(REPO/'tools')]
from glb_pose import Glb, Model, trs_matrix
BEFORE = ROOT/'work/before_rework'
BODY = BEFORE/'mm7_m178.glb'
EXPORT = ROOT/'export/mm7_m178.glb'
DONOR = C/'mm9_stage1demon_claude/source/tier1/ldemon_true.glb'
def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def save(path,data):
    path.write_text(json.dumps(data,indent=2,default=lambda v:v.tolist())+'\n')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
