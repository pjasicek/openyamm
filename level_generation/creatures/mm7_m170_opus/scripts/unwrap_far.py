"""lod_repair_claude/scripts/unwrap_lods.py (same arguments), but LOD3 gets 512 px and signature parts a larger share of the atlas: at 256 px and by surface alone the crescent lost its scrolls."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from scipy.spatial import cKDTree
import unwrap_lods as u
g = np.load(P / 'work/rig.npz'); N = np.array([str(x) for x in g['parts']]); part = N[g['part']]; T = cKDTree(g['v'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T); SHARE = dict(Crescent=1.7, Skin=1.8, Eye=1.8, Pendant=1.6, Hand=1.25, Cap=1.3, Collar=1.3, Plate=1.3, ZHem=.6, ZSleeve=.6, ZBanner=.7, Shin=.5); plain = u.unwrap
def unwrap(positions, faces, size):
    d, i = T.query(positions); k = np.array([next((s for n, s in SHARE.items() if p.startswith(n)), 1.) for p in part[i]]); k[d > 1e-4] = .5
    return plain((positions * k[:, None]).astype('f4'), faces, size)
u.unwrap = unwrap; sys.argv[4] = sys.argv[4].replace('3:256', '3:512'); u.main()
out = Path(sys.argv[3]) / 'lod3.npz'; a = dict(np.load(out)); doc, binary = u.read_glb(Path(sys.argv[1])); node = next(n for n in doc['nodes'] if n.get('name') == sys.argv[2] and 'mesh' in n); q = doc['meshes'][doc['meshes'][node['mesh']]['extras']['openyamm_lods'][2]]['primitives'][1]      # the head by its share of the surface had 128 px
a['p1_size'] = 256; a['p1_uv'] = unwrap(u.floats(doc, binary, q['attributes']['POSITION']), u.source_faces(doc, binary, q), 256); np.savez(out, **a)
