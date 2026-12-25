"""lod0_test.py <old.glb> <new.glb> <out.glb>: the old model with the new model's LOD0 in the place of LOD1, so that specks.py levels=1 compares the new LOD0 with the old one on every frame"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from glblib import Glb
a, b = Glb(sys.argv[1]), Glb(sys.argv[2]); m = next(m for m in b.d['meshes'] if m['name'] == 'Cleric'); t = next(m for m in a.d['meshes'] if m['name'] == 'Cleric_LOD1')
for p, q in zip(t['primitives'], m['primitives']): p['attributes'] = {k: a.add(b.acc(i), b.d['accessors'][i]['type'], b.d['accessors'][i]['componentType'], k == 'POSITION') for k, i in q['attributes'].items()}; p['indices'] = a.add(b.acc(q['indices']), 'SCALAR', b.d['accessors'][q['indices']]['componentType'])
a.write(sys.argv[3])
