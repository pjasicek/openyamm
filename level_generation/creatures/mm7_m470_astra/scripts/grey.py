"""posed.py in plain grey without the current mesh of shape.py: draws any GLB of this character (MODEL), also older ones."""
import posed
from posed import *
TONE=dict(Metal=.36,Nail=.20,Hollow=.12,Leather=.40,Strap=.35,Cord=.26,Crest=.56,Ivory=.66,Eye=.70)
posed.rgb[:]=A([[TONE.get(str(m),.54)]*3 for m in np.repeat([g.j['materials'][p['material']]['name'] for p in g.j['meshes'][0]['primitives']],[len(g.acc(p['indices']).reshape(-1,3)) for p in g.j['meshes'][0]['primitives']])])
