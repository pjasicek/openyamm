"""Joint names of an actor GLB's skin. Args: <glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
m = Model(Glb(sys.argv[1]))
print(' | '.join(m.glb.json['nodes'][j]['name'] for j in m.joints))
