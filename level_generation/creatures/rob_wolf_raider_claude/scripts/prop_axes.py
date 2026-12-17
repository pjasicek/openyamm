"""Where the scimitar's blade lies in its own glTF coordinates (the frame the engine and run_gates place on the Sword
node) and where the runtime GLB's Sword node points at rest, against the dump's Sword bone axes.
Usage: python3 prop_axes.py <prop glb> <runtime glb>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'gates'))
import run_gates as G  # noqa: E402

prop = G.Glb(sys.argv[1])
for m in G.load_meshes(prop):
    v = G.transform(np.linalg.inv(G.C), m.rest)
    far = v[np.argmax(np.linalg.norm(v, axis=1))]
    print(m.label, 'glTF extent min', np.round(v.min(0), 3), 'max', np.round(v.max(0), 3), 'farthest', np.round(far, 3))
    break
body = G.Glb(sys.argv[2])
anims = body.doc.get('animations', []) if hasattr(body, 'doc') else []
print('Sword node index', body.names.get('Sword'), 'hand', body.names.get('B_R_Hand'))
