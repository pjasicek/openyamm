"""one_shadow.py <in.glb> <level> <out.glb>: test copy whose four shadow meshes are all that of <level> (`render lod` forces the colour level only)."""
import copy, sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
g = Glb(sys.argv[1]); M = {m['name']: m for m in g.d['meshes']}; N = [f'M226{x}_Shadow' for x in ('', '_LOD1', '_LOD2', '_LOD3')]; p = copy.deepcopy(M[N[int(sys.argv[2])]]['primitives'])
for n in N: M[n]['primitives'] = copy.deepcopy(p)
Path(sys.argv[3]).parent.mkdir(parents=True, exist_ok=True); g.write(sys.argv[3]); print(sys.argv[3])
