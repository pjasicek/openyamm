"""Print every translation channel's first key and the node's rest translation for one clip of a GLB. Read only.

    clip_translations.py <model.glb> <clip>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
anim = next(a for a in doc['animations'] if a.get('name') == sys.argv[2])
for ch in anim['channels']:
    if ch['target']['path'] != 'translation':
        continue
    node = doc['nodes'][ch['target']['node']]
    out = ar.accessor(doc, binary, anim['samplers'][ch['sampler']]['output'])
    print(node.get('name'), 'rest', [round(v, 4) for v in node.get('translation', [0, 0, 0])],
          'key0', [round(float(v), 4) for v in out[0]], 'scale', node.get('scale'))
