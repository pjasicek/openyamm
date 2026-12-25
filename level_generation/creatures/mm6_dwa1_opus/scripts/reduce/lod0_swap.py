"""lod0_swap.py <in.glb> <L0.npz> <key> <out.glb>: puts the lighter triangle list in as LOD0; every vertex stays as it was, unused ones leave the file. Everything else in the file stays."""
import copy, sys, numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[2]; R = P.parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(R / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb
a = Glb(sys.argv[1]); T = np.load(sys.argv[2])[sys.argv[3]]; m = next(m for m in a.d['meshes'] if m['name'] == 'Dwarf'); n = [a.d['accessors'][p['attributes']['POSITION']]['count'] for p in m['primitives']]; assert all(T[T[:, 0] == i][:, 1:4].max() < k for i, k in enumerate(n)), 'not the full LOD0 (already lighter?)'; print('was', sum(a.d['accessors'][p['indices']]['count'] // 3 for p in m['primitives']), 'now', len(T))
for i, p in enumerate(m['primitives']):
    F = T[T[:, 0] == i][:, 1:4]; u, ix = np.unique(F, return_inverse=True); old = p['attributes']; p['attributes'] = {s: a.add(a.acc(j)[u], a.d['accessors'][j]['type'], a.d['accessors'][j]['componentType'], s == 'POSITION') for s, j in old.items()}; p['indices'] = a.add(ix.reshape(-1, 1), 'SCALAR', 5123)
B = compact(a.d, bytearray(a.B)); write_glb(Path(sys.argv[4]), a.d, bytes(B)); print('WROTE', sys.argv[4])
