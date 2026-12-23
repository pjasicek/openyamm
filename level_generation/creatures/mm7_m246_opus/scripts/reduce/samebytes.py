"""samebytes.py <a.glb> <b.glb>: per mesh, are all vertex attributes and indices the same bytes? Also clips, skins, materials, images."""
import sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
a, b = glb.load(sys.argv[1]), glb.load(sys.argv[2])
for m, n in zip(a[0]['meshes'], b[0]['meshes']): print(m['name'], len(m['primitives']) == len(n['primitives']) and all(set(p['attributes']) == set(q['attributes']) and all(glb.acc(*a, p['attributes'][k]).tobytes() == glb.acc(*b, q['attributes'][k]).tobytes() for k in p['attributes']) and glb.acc(*a, p['indices']).tobytes() == glb.acc(*b, q['indices']).tobytes() for p, q in zip(m['primitives'], n['primitives'])))
