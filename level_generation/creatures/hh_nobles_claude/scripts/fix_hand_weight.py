"""Reweight stray hand vertices: fix_hand_weight.py <in.glb> <out.glb> <vertex>...  (positions taken from the first LOD0 primitive; every LOD0 and shadow mesh vertex at
those positions is reweighted)
Vertex 7019 of the carried body sits between the left middle-finger vertices but is skinned to the ring finger
(B_L_Finger41 0.61), so any fist stretches its edge to 5.5x rest (hand-stretch gate). Each listed vertex gets the mean
weights of its edge neighbours (top four joints), written in place into the shared JOINTS_0/WEIGHTS_0 data."""
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

DT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def raw(g, index):
    acc = g.json['accessors'][index]
    view = g.json['bufferViews'][acc['bufferView']]
    width = {'VEC4': 4, 'SCALAR': 1, 'VEC3': 3}[acc['type']]
    dtype = DT[acc['componentType']]
    start = view.get('byteOffset', 0) + acc.get('byteOffset', 0)
    stride = view.get('byteStride', 0) or np.dtype(dtype).itemsize * width
    assert stride == np.dtype(dtype).itemsize * width, 'interleaved data not supported'
    return start, dtype, width, acc['count']


def main():
    src, dst, verts = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3:]]
    g = glb_pose.Glb(src)
    model = glb_pose.Model(g)
    first = g.json['meshes'][g.json['nodes'][model.primitives[0]['node']]['mesh']]['primitives'][0]
    targets = g.accessor(first['attributes']['POSITION'])[verts]
    buf = bytearray(g.bin)
    done = set()
    for mesh in g.json['meshes']:
        if re.search(r'LOD[1-9]', mesh.get('name', '')):
            continue
        for prim in mesh['primitives']:
            attrs = prim['attributes']
            if 'JOINTS_0' not in attrs or attrs['JOINTS_0'] in done:
                continue
            pos = g.accessor(attrs['POSITION'])
            hits = [int(i) for t in targets for i in np.flatnonzero(np.linalg.norm(pos - t, axis=1) < 1e-5)]
            if not hits:
                continue
            done.add(attrs['JOINTS_0'])
            tri = g.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
            edges = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
            (js, jd, jw, n), (ws, wd, ww, _) = raw(g, attrs['JOINTS_0']), raw(g, attrs['WEIGHTS_0'])
            joints = np.frombuffer(bytes(buf[js:js + n * jw * np.dtype(jd).itemsize]), jd).reshape(n, 4).copy()
            weights = np.frombuffer(bytes(buf[ws:ws + n * ww * np.dtype(wd).itemsize]), wd).reshape(n, 4).copy()
            # Coincident copies (UV seam splits) share one set: the summed weights of all their edge neighbours.
            acc = {}
            for v in hits:
                nb = np.unique(edges[(edges == v).any(1)])
                for u in nb[~np.isin(nb, hits)]:
                    for j, w in zip(joints[u], weights[u]):
                        acc[int(j)] = acc.get(int(j), 0.0) + float(w)
            top = sorted(acc.items(), key=lambda kv: -kv[1])[:4]
            total = sum(w for _, w in top)
            shared = ([j for j, _ in top] + [0] * (4 - len(top)), [w / total for _, w in top] + [0.0] * (4 - len(top)))
            same = {v: shared for v in hits}
            for v, (j, w) in same.items():
                joints[v], weights[v] = j, w
                print('reweighted', mesh.get('name'), v, joints[v], np.round(weights[v], 3))
            buf[js:js + joints.nbytes] = joints.astype(jd).tobytes()
            buf[ws:ws + weights.nbytes] = weights.astype(wd).tobytes()
    g.bin = bytes(buf)
    g.write(dst)


if __name__ == '__main__':
    main()
