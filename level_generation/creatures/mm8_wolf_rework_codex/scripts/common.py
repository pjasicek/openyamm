from pathlib import Path
import json
import sys
import numpy as np
P = Path(__file__).resolve().parents[1]
C = P.parent / 'claude_shared'
REPO = P.parents[2]
sys.path[:0] = [str(C / 'floor'), str(C), str(P.parent / 'mm8_wolf_texpass_claude/scripts')]
from glb_pose import Glb, Model
OLD = P / 'work/before_rework/mm8_wolf.glb'
OUT = P / 'export/mm8_wolf.glb'
def save(path, data):
    path.write_text(json.dumps(data, indent=2, default=lambda x:x.tolist())+'\n')
