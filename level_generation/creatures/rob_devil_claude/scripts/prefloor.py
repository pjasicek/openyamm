#!/usr/bin/env python3
"""Floor pre-pass helper: hide or restore the whip for floor_fix.py on the clip GLB before the whip simulation, so
the corpse is grounded on its body (not on the unsimulated bind coil) and the simulated lash then lies on that floor.
Args: hide|show <in.glb> <out.glb>   (sets Whip_Grip's node scale to 0.001 or back to 1)"""
import sys
from pygltflib import GLTF2
g = GLTF2().load(sys.argv[2])
n = next(n for n in g.nodes if n.name == 'Whip_Grip')
n.scale = [1e-3] * 3 if sys.argv[1] == 'hide' else None
g.save(sys.argv[3]); print('PREFLOOR', sys.argv[1])
