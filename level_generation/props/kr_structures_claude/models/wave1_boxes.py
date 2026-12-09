"""Wave 1's structures as true-size boxes (P.md section 5, "Names and sizes first"; wave1.py STRUCTURES): out/<name>.glb
for the hook, flat convex faces on lane T's hull panel (kr_hullpn), a skirt of -raise under the ground line, the front
(door side) toward -Y. The finished structure replaces its box under the same name (one batch before a map's bake)."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
sys.path.insert(0, os.path.join(HERE, '..'))
import lm  # noqa: E402
import wave1  # noqa: E402

OUTDIR = os.path.abspath(os.path.join(HERE, '..', 'out'))
# Built for real by models/wave1_structures.py (stint 3): never put a box back over them.
BUILT = {'kr_halt', 'kr_glasshouse_s', 'kr_glasshouse_l', 'kr_glasshouse_pane', 'kr_ice_block', 'kr_lift_door_frame'}
for name, (w, d, h), title, rise, note in wave1.STRUCTURES:
    if name in BUILT:
        continue
    p = lm.Part(name)
    lm.box(p, -w / 2, -d / 2, rise, w / 2, d / 2, h, 'kr_hullpn', top='kr_hulltr', bottom='kr_hulltr')
    # The front mark: a slab a third of the width proud of the front face, on its lower half.
    lm.box(p, -w / 6, -d / 2 - 16, max(rise, 0) + h * 0.05, w / 6, -d / 2, h * 0.45, 'kr_hulltr', top='kr_hulltr',
           bottom='kr_hulltr')
    lm.export(os.path.join(OUTDIR, name + '.glb'), [p])
