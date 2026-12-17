"""Sets every material of a GLB double-sided, in place of a re-splice (the base's materials are all double-sided;
build_actor_lods.py merges shadows only over identical face culling). Usage: set_double_sided.py <in glb> <out glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

g = Glb(sys.argv[1])
for m in g.doc['materials']:
    m['doubleSided'] = True
g.save(sys.argv[2])
print('DOUBLE', [m['name'] for m in g.doc['materials']])
