"""bound_copy.py <in.glb> <out.glb> <clip> ...: copy keeping only the named animations (gate input)."""
import sys
from glb import Glb
g = Glb(sys.argv[1]); keep = set(sys.argv[3:])
g.doc['animations'] = [a for a in g.doc['animations'] if a['name'] in keep]
g.save(sys.argv[2]); print('kept', [a['name'] for a in g.doc['animations']])
