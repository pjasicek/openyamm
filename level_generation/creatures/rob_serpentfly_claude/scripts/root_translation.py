#!/usr/bin/env python3
"""Print the translation channels of one clip (node name, first and mean key), to find a hovering body's root offset
for the viewer's head_lift. Read only.

    root_translation.py <model.glb> <clip>"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
anim = next(a for a in doc['animations'] if a.get('name') == sys.argv[2])
for ch in anim['channels']:
    if ch['target']['path'] != 'translation':
        continue
    node = doc['nodes'][ch['target']['node']]
    vals = ar.accessor(doc, binary, anim['samplers'][ch['sampler']]['output'])
    rest = node.get('translation', [0, 0, 0])
    print(node.get('name'), 'rest', np.round(rest, 3), 'first', np.round(vals[0], 3), 'mean', np.round(vals.mean(0), 3))
