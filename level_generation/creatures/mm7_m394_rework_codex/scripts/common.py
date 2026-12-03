from pathlib import Path
import hashlib
import json
import sys

P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
OLD = P / 'work/before_rework/mm7_m394.glb'
OUT = P / 'export/mm7_m394.glb'
DONOR = C / 'mm9_seamon_claude/source/seaM/seaM.glb'
ABC = REPO / 'mm9/extracted/MODELS/MODELS/SEAMONSTER.abc'
sys.path.insert(0, str(C / 'claude_shared/floor'))
from glb_pose import Glb, Model

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def save(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')
