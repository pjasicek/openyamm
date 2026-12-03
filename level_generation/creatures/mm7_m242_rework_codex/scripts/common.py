from pathlib import Path
import sys
import json
import numpy as np
P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
MET = P/'review/metrics'
OLD = P/'work/before_rework/mm7_m242.glb'
OUT = P/'export/mm7_m242.glb'
DONOR = C/'mm9_ghost_claude/source/tier1/ghost1.glb'
sys.path[:0] = [str(x) for x in (C/'claude_shared/floor', C/'claude_shared/postprocess', REPO/'tools',
                    REPO/'tools/mm9_import_discovery', next((C/'claude_shared/gltf_venv/lib').glob('python*/site-packages')))]
from glb_pose import Glb, Model
def save(name, value):
    (MET/name).write_text(json.dumps(value,indent=2)+'\n')
