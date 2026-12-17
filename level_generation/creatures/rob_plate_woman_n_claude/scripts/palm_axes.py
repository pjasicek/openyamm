"""Hand-local palmar axes for run_gates' gates.json (hands.L/R.palm_axis): per raw side 'Bip01 L'/'Bip01 R', the
normal of the knuckle plane (a = little -> index MCP, h = wrist -> MCP centroid, n = a x h for the physical right hand
= raw Bip01 L, h x a for the raw Bip01 R), turned into the hand joint's local frame; the sign is checked against the
fingertips (they curl palmar in the bind pose). Args: <glb>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model
unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
g = Glb(sys.argv[1]); m = Model(g); names = [n.get('name') for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
W = m.world({})
for s in ('L', 'R'):
    p = f'Bip01 {s} '; H = W[ni[p + 'Hand']]
    mcp = np.array([W[ni[p + f + '1']][:3, 3] for f in ('Index', 'Middle', 'Ring', 'Pinky')])
    tips = np.array([W[ni[p + f + '3']][:3, 3] for f in ('Index', 'Middle', 'Ring', 'Pinky')])
    kn = mcp.mean(0); h = unit(kn - H[:3, 3]); a = mcp[0] - mcp[-1]; a = unit(a - h * (a @ h))
    n = np.cross(a, h) if s == 'L' else np.cross(h, a)
    curl = float(((tips.mean(0) - kn) @ n))
    loc = unit(np.linalg.inv(H[:3, :3]) @ n)
    print(s, 'palm_axis', [round(float(x), 4) for x in loc], f'fingertip DIPs {curl * 100:+.1f} cm along it')
