"""Head-fix lane: one GLB per tier with that tier's variant selected and the region ramps baked into the base colour by
the engine's rule (rise_of_baa/scripts/rob_review_viewer.py bake_skin, as the review viewer shows it), for renders.
Usage: hf_tier_views.py <glb> <out prefix>   ->  <prefix>_a.glb, _b.glb, _c.glb"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / 'tools'))
sys.path.insert(0, str(HERE.parents[1] / 'rise_of_baa' / 'scripts'))
from build_actor_lods import read_glb  # noqa: E402
import rob_review_viewer as RRV  # noqa: E402

src, prefix = sys.argv[1:3]
doc, binary = read_glb(Path(src))
for v in doc['extensions']['KHR_materials_variants']['variants']:
    t = v['name'][-1]
    out = f'{prefix}_{t}.glb'
    RRV.bake_skin(doc, binary, v['name'], out)
    print('WROTE', out)
