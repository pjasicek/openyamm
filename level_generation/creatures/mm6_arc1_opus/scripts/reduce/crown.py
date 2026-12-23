"""crown.py <in.glb> <out.glb>: LOD3's crown ended in a small point: the top vertex 6 mm lower, the one left of it higher and nearer. Positions only."""
import sys, numpy as np; from pathlib import Path; from glblib import Glb
P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]; from splice_lods import compact; from build_actor_lods import write_glb
g = Glb(sys.argv[1]); m = next(m for m in g.d['meshes'] if m['name'] == 'Archer_LOD3')
for p in m['primitives']:
    X = g.acc(p['attributes']['POSITION'])
    for a, b in (((-.0028, 1.7337, .0643), (-.0028, 1.7277, .0643)), ((-.0722, 1.6996, .0392), (-.0600, 1.7075, .0395))):
        i = np.linalg.norm(X - np.array(a, 'f4'), axis=1) < 3e-4; X[i] = b; print(a, int(i.sum()), 'corners')
    p['attributes']['POSITION'] = g.add(X, 'VEC3', 5126, True)
write_glb(Path(sys.argv[2]), g.d, bytes(compact(g.d, g.B)))
