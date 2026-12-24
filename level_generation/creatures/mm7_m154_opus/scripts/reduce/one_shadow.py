"""one_shadow.py <in.glb> <level> <out.glb>: test copy with the shadow mesh of <level> in all four slots (`render lod` forces only the colour level)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
g = Glb(sys.argv[1]); m = g.d['meshes'][0]; s = m['extras']['openyamm_shadow_lods']; g.d['meshes'][0]['extras']['openyamm_shadow_lods'] = s
for i in s:
    if i != s[int(sys.argv[2])]: g.d['meshes'][i]['primitives'] = [dict(p) for p in g.d['meshes'][s[int(sys.argv[2])]]['primitives']]
g.write(sys.argv[3])
