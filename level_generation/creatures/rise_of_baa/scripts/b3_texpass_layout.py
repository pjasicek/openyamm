#!/usr/bin/env python3
"""Lane B3: point a texpass config's "layout" at work/<canon>.npz, a byte copy of the chosen run work/<chosen>.npz,
and say so in its comment (b3_layout_alias.sh).
Usage: b3_texpass_layout.py <texpass json path> <canon> <chosen>"""
import json
import sys

path, canon, chosen = sys.argv[1:4]
c = json.load(open(path))
c['layout'] = f'work/{canon}.npz'
c['comment'] += (f' work/{canon}.npz is a byte copy of the chosen work/{chosen}.npz (the shared L6/T2R scripts read '
                 f'{canon} by name; the rejected {canon} run is in work/rejected_layouts/); the Meshy upload is '
                 f'texturing/{chosen}_body_upload.glb.')
open(path, 'w').write(json.dumps(c, indent=1) + '\n')
print(path, c['layout'])
