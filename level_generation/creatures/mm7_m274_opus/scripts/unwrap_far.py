"""lod_repair_claude/scripts/unwrap_lods.py (same arguments); in LOD3 the head gets 256 px and the body 512: by its share of the surface the head had 64 px, too few for eyes."""
import sys; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import unwrap_lods as u
u.main(); doc, binary = u.read_glb(Path(sys.argv[1])); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n); mesh = doc['meshes'][doc['meshes'][node['mesh']]['extras']['openyamm_lods'][2]]; out = Path(sys.argv[3]) / 'lod3.npz'; a = dict(np.load(out))
for i, size in ((0, 512), (1, 256)): q = mesh['primitives'][i]; a[f'p{i}_size'] = size; a[f'p{i}_uv'] = u.unwrap(u.floats(doc, binary, q['attributes']['POSITION']), u.source_faces(doc, binary, q), size)
np.savez(out, **a); print('LOD3 sizes', a['p0_size'], a['p1_size'])
