"""tools/build_actor_lods.py with the LOD0 atlas's chart borders protected: every welded position whose glTF copies
carry more than one UV (a UV seam) is passed as a protected point, so Blender's collapse never moves a chart border
vertex and no LOD1 triangle spans two charts (the plain collapse left 48 LOD1 faces off their charts, the island-vote
rebuild of lod_repair_claude/build_lods.py 305). LOD2/LOD3 are rebuilt by the repair ladder afterwards.
Blender: run_creature_blender.sh ... build_lods_seam.py <source glb> <out glb> <mesh node> [r1 r2 r3 rings]"""
import json, struct, sys
from pathlib import Path
import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'tools'))
import build_actor_lods as bal  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:]
src, dst, node_name = Path(argv[0]).resolve(), Path(argv[1]).resolve(), argv[2]
r1 = float(argv[3]) if len(argv) > 3 else 0.5
r2, r3 = (float(argv[4]), float(argv[5])) if len(argv) > 5 else (0.45, 0.40)   # replaced by the ladder
RINGS = int(argv[6]) if len(argv) > 6 else 0
SOLE, ELBOW = 0.03, 0.05
ELBOW_JOINTS = ('B_L_Forearm', 'B_R_Forearm')   # Blooddrinker (mm8_m468) rig
EXTRA = json.load(open(argv[7])) if len(argv) > 7 else []   # more protected points (glTF coordinates)
doc, binary = bal.read_glb(src)
node = next(n for n in doc['nodes'] if n.get('name') == node_name and 'mesh' in n)
points = []
for prim in doc['meshes'][node['mesh']]['primitives']:
    a = prim['attributes']
    pos = np.frombuffer(bal.accessor_bytes(doc, binary, a['POSITION']), np.float32).reshape(-1, 3)
    uv = np.frombuffer(bal.accessor_bytes(doc, binary, a['TEXCOORD_0']), np.float32).reshape(-1, 2)
    key = np.round(pos, 6)
    _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
    seen = {}
    for i, k in enumerate(inv):
        seen.setdefault(k, set()).add((round(float(uv[i, 0]), 6), round(float(uv[i, 1]), 6)))
    seam = {k for k, s in seen.items() if len(s) > 1}
    # RINGS rings of welded neighbours inside the borders too: a fan of border vertices alone can cut across a concave
    # chart border (7 LOD1 faces off their charts with the border alone)
    faces = np.frombuffer(bal.accessor_bytes(doc, binary, prim['indices']),
                          {5123: np.uint16, 5125: np.uint32}[doc['accessors'][prim['indices']]['componentType']])
    wf = inv[faces.astype(np.int64).reshape(-1, 3)]
    for _ in range(RINGS):
        touch = np.isin(wf, list(seam)).any(1)
        seam |= set(np.unique(wf[touch]).tolist())
    first = {}
    for i, k in enumerate(inv):
        if k in seam and k not in first:
            first[k] = i
    # glTF y-up -> Blender z-up model space
    points += [(float(pos[i, 0]), float(-pos[i, 2]), float(pos[i, 1])) for i in first.values()]
    # also the sandal soles (bind y < SOLE: the gate's foot yaw and floor rows read them) and the elbows (within ELBOW
    # of a forearm joint: the far arm stretch rows), so LOD1 keeps LOD0's shape there
    skin = doc['skins'][node['skin']]
    ibm = np.frombuffer(bal.accessor_bytes(doc, binary, skin['inverseBindMatrices']), np.float32).reshape(-1, 4, 4)
    joints = {doc['nodes'][j]['name']: k for k, j in enumerate(skin['joints'])}
    elbows = [np.linalg.inv(ibm[joints[n]].T)[:3, 3] for n in ELBOW_JOINTS]
    near = pos[:, 1] < SOLE
    for e in elbows:
        near |= np.linalg.norm(pos - e, axis=1) < ELBOW
    _, keep = np.unique(key[near], axis=0, return_index=True)
    extra_pts = pos[near][keep]
    points += [(float(x), float(-z), float(y)) for x, y, z in extra_pts]
    print('SOLE+ELBOW protected', len(extra_pts))
points += [(float(x), float(-z), float(y)) for x, y, z in EXTRA]
print("SEAM protected points", len(points), "extra", len(EXTRA))
bal.generate(src, dst, node_name, ratios=(r1, r2, r3), protected_points=points)
print('BUILT', dst)
