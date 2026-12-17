#!/usr/bin/env python3
"""Where a staff vertex lies (fix lane, 2026-12-12): its position in the Staff joint's space, for run_gates'
prop_body 'prop_vertex' index. Usage: staff_vertex.py <staff glb> <vertex index> [...]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402

m = Model(Glb(Path(sys.argv[1])))
X = np.vstack([p['positions'] for p in m.primitives])
print('extent', X.min(0).round(3), X.max(0).round(3), 'vertices', len(X))
for v in sys.argv[2:]:
    print('vertex', v, X[int(v)].round(4))
