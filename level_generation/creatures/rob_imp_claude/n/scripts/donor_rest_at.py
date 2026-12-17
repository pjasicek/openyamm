"""Copy of the donor GLB whose node rest TRS is a clip's pose at a time (clips_mm9.py measures clip offsets from the
source rest; our bind pose is fitted from Stand at 0 s, not from the donor's flight bind).
Args: <donor glb> <clip> <time> <out glb>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
SRC, CLIP, T, OUT = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
m = Model(Glb(SRC))
pose = m.sample(CLIP, T)
nodes = m.glb.json['nodes']
for i, (t, r, s) in pose.items():
    nodes[i]['translation'] = [float(x) for x in t]
    nodes[i]['rotation'] = [float(x) for x in r]
    nodes[i]['scale'] = [float(x) for x in s]
m.glb.write(OUT)
print('REST', CLIP, T, len(pose), OUT)
