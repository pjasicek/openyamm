"""one_shadow.py <in.glb> <level> <out.glb>: test copy whose four shadow meshes are all that of <level>. `render lod` forces only the colour level; the shadow level goes by shadow-map texels, so this is how a shadow LOD is filmed."""
import copy, json, sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import glb
d, B = glb.load(sys.argv[1]); N = json.loads((Path(__import__('os').environ.get('REDUCE_PROJECT', H.parents[1])) / 'work/reduce/config.json').read_text())['node']; M = {m['name']: m for m in d['meshes']}; names = [N + x + '_Shadow' for x in ('', '_LOD1', '_LOD2', '_LOD3')]; p = copy.deepcopy(M[names[int(sys.argv[2])]]['primitives'])
for n in names: M[n]['primitives'] = copy.deepcopy(p)
glb.save(sys.argv[3], d, B); print(sys.argv[3], glb.counts(d))
