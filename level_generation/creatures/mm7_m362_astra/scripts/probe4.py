"""Close light probe from the current two materials. No use of unbaked far levels."""
from takes import *
g=Glb(work/'s4/tiers.glb')
g.json['meshes']=g.json['meshes'][:1]
del g.json['meshes'][0]['extras']
g.write(work/'s4/probe.glb')
