"""hairput.py <in.glb> <out.glb> [make <repaired.glb>]: moves the vertices of LOD1 to LOD3 by cfg/hair_moves.npz (the hair over the dress: found once with hairvert.py at LOD1, hairfix.py at LOD2, both at LOD3; counted with hairdots.py). Refuses another vertex count. make = writes the npz from a repaired file."""
import sys, numpy as np; from pathlib import Path; from glblib import Glb
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
N = Path(__file__).resolve().parent / 'cfg/hair_moves.npz'; g = Glb(sys.argv[1]); r = Glb(sys.argv[4]) if 'make' in sys.argv else None; Z = {} if r else np.load(N)
for l in (1, 2, 3):
    m = next(m for m in g.d['meshes'] if m['name'] == f'M428_LOD{l}')
    for i, p in enumerate(m['primitives']):
        X = g.acc(p['attributes']['POSITION'])
        if r: Z[f'{l}_{i}'] = r.acc(next(q for q in r.d['meshes'] if q['name'] == m['name'])['primitives'][i]['attributes']['POSITION']) - X
        d = Z[f'{l}_{i}']; assert d.shape == X.shape, (l, i, d.shape, X.shape); p['attributes']['POSITION'] = g.add(X + d, 'VEC3', 5126, True); print(f'LOD{l} part {i}', int((np.abs(d).max(1) > 1e-5).sum()), 'vertices moved')
if r: np.savez_compressed(N, **Z)
write_glb(Path(sys.argv[2]), g.d, bytes(compact(g.d, g.B)))
