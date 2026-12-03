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
BODY = BEFORE/'mm8_m404.glb'
SWORD = BEFORE/'mm8_m404_sword.glb'
EXPORT = ROOT/'export/mm8_m404.glb'
def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def save(path,data):
    path.write_text(json.dumps(data,indent=2,default=lambda v:v.tolist())+'\n')
