"""Gate for a static attachment copy (the titan sword): every primitive's vertex attributes and indices are byte-equal
to the base's, and the node tree is the same. Exit 0 only when all match.

    geometry_unchanged.py <base.glb> <copy.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def signature(path):
    doc, binary = xt.read(path)
    prims = []
    for mesh in doc['meshes']:
        for prim in mesh['primitives']:
            entry = {k: ar.accessor(doc, binary, v).tobytes() for k, v in sorted(prim['attributes'].items())}
            entry['indices'] = ar.accessor(doc, binary, prim['indices']).tobytes()
            prims.append(entry)
    nodes = [(n.get('name'), n.get('mesh'), n.get('children'), n.get('translation'), n.get('rotation'), n.get('scale'))
             for n in doc['nodes']]
    return prims, nodes


p0, n0 = signature(sys.argv[1])
p1, n1 = signature(sys.argv[2])
ok = p0 == p1 and n0 == n1
print(f'{Path(sys.argv[2]).name} vs {Path(sys.argv[1]).name}: {len(p0)} primitives, {len(n0)} nodes:',
      'IDENTICAL' if ok else 'DIFFERENT')
sys.exit(0 if ok else 1)
