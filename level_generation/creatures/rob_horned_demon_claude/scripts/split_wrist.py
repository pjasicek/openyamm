"""Insert a bend loop under the left cuff. Formerly a few large faces spanned the entire wrist."""

import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rise_of_baa/scripts"))
from graft_seam_gate import glb_pose, load

g = glb_pose.Glb(sys.argv[1])
d = g.json
m = glb_pose.Model(g)
P, _, _, _, weld, _, piece = load(m)
n = [d["nodes"][i]["name"] for i in m.joints]
A, B = [np.linalg.inv(m.inverse_binds[n.index("Bip01 L " + s)])[:3, 3] for s in ("Forearm", "Hand")]
delta = B - A
# Match the separate hand by its location in the bind pose, independent of vertex ordering.
tip = np.linalg.norm(P - [0.71649, 1.212, 0.01031], axis=1)
assert tip.min() < 1e-4
hand = piece[weld[tip.argmin()]]
assert n[31] == "Bip01 L Hand_h" and n[29] == "Bip01 L Hand"
tree = cKDTree(P)


def put(k, x):
    # Each attribute owns a packed view. Grow it in place, keeping all other views aligned.
    a = d["accessors"][k]
    v = d["bufferViews"][a["bufferView"]]
    ty = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]]
    out = x.astype(ty)
    assert np.isfinite(out).all()
    if ty != "<f4":
        assert np.array_equal(out, x)
    assert not v.get("byteStride") and not a.get("byteOffset") and out[: a["count"]].nbytes == v["byteLength"]
    off = v["byteOffset"]
    raw = out.tobytes()
    raw += b"\0" * (-len(raw) % 4)
    grow = len(raw) - v["byteLength"]
    assert grow >= 0 and grow % 4 == 0
    g.bin = g.bin[:off] + raw + g.bin[off + v["byteLength"] :]
    for b in d["bufferViews"]:
        if b["byteOffset"] > off:
            b["byteOffset"] += grow
    v["byteLength"] = out.nbytes
    a["count"] = len(out)
    if "min" in a:
        a["min"] = out.min(0).tolist()
        a["max"] = out.max(0).tolist()
    d["buffers"][0]["byteLength"] = len(g.bin)


# Match the bracer rim and its two weights in bracer_fix_hd.py.
cut = 1.08
for l in (0, 4):
    pr = d["meshes"][l]["primitives"][0]
    attrs = pr["attributes"]
    a = {k: g.accessor(x) for k, x in attrs.items()}
    X = a["POSITION"]
    t = (X - A) @ delta / (delta @ delta)
    rad = np.linalg.norm(X - A - t[:, None] * delta, axis=1)
    distance, k = tree.query(X)
    valid = (distance < 0.00005) & (rad < 0.092)
    palm = valid & (piece[weld[k]] == hand)
    T = g.accessor(pr["indices"]).astype(int).reshape(-1, 3)
    triangles = T.tolist()
    edges = np.unique(np.sort(np.stack([T.ravel(), np.roll(T, 1, 1).ravel()], 1), axis=1), axis=0)
    edges = edges[palm[edges].all(1) & (t[edges].min(1) < cut - 0.002) & (t[edges].max(1) > cut + 0.002)]
    print("Wrist split edges", l, len(edges))
    assert 5 < len(edges) < 90
    u, v = edges.T
    blend = ((cut - t[u]) / (t[v] - t[u]))[:, None]
    for k, array in a.items():
        ext = array[u] + blend * (array[v] - array[u])
        if k == "JOINTS_0":
            ext[:] = [31, 29, 0, 0]
        elif k == "WEIGHTS_0":
            ext[:] = [0.668, 0.332, 0, 0]
        elif k == "NORMAL":
            ext /= np.linalg.norm(ext, axis=1)[:, None]
        a[k] = np.vstack([array, ext])
    for j, (u, v) in enumerate(edges):
        mid = j + len(X)
        added = []
        for i, tri in enumerate(triangles):
            if u not in tri or v not in tri:
                continue
            pos = next(i for i, k in enumerate(tri) if k != u and k != v)
            x, y, z = tri[pos:] + tri[:pos]
            triangles[i] = [x, y, mid]
            added.append([x, mid, z])
        assert len(added) in (1, 2)
        triangles.extend(added)
    for k, x in attrs.items():
        put(x, a[k])
    put(pr["indices"], np.array(triangles).reshape(-1, 1))
g.write(sys.argv[2])
