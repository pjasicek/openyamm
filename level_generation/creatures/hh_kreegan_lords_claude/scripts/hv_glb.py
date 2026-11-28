"""Shared helpers for the Sin-Harvester body scripts: quaternions, rest/bind matrices, typed accessor append and buffer
compaction for glb_pose.Glb documents."""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

DTYPES = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def qinv(q):
    return np.array([-q[0], -q[1], -q[2], q[3]])


def qaxis(axis, degrees):
    axis = np.asarray(axis, float)
    axis = axis / max(np.linalg.norm(axis), 1e-12)
    h = np.radians(degrees) / 2
    return np.r_[axis * np.sin(h), np.cos(h)]


def qpow(q, k):
    """Rotation scaled by k (slerp from identity)."""
    q = q if q[3] >= 0 else -q
    return glb_pose.slerp(np.array([0, 0, 0, 1.0]), q, k)


def rot_between(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    axis = np.cross(a, b)
    s = np.linalg.norm(axis)
    if s < 1e-9:
        return np.eye(3)
    axis /= s
    ang = np.arctan2(s, float(a @ b))
    return glb_pose.quaternion_matrix(qaxis(axis, np.degrees(ang)))


def decompose(m):
    t = m[:3, 3].copy()
    sx = np.linalg.norm(m[:3, 0])
    r = m[:3, :3] / sx
    return t, glb_pose.matrix_quaternion(r), np.array([sx, sx, sx])


def append_typed(g, values, kind, ctype):
    values = np.ascontiguousarray(np.asarray(values).astype(DTYPES[ctype])).reshape(len(values), WIDTHS[kind])
    g.bin += b"\0" * (-len(g.bin) % 4)
    views = g.json["bufferViews"]
    views.append({"buffer": 0, "byteOffset": len(g.bin), "byteLength": values.nbytes})
    g.bin += values.tobytes()
    acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(values), "type": kind}
    if kind != "MAT4" and ctype == 5126:
        acc["min"] = values.min(axis=0).tolist()
        acc["max"] = values.max(axis=0).tolist()
    if kind == "SCALAR" and ctype != 5126:
        acc["min"] = [int(values.min())]
        acc["max"] = [int(values.max())]
    g.json["accessors"].append(acc)
    g.json["buffers"][0]["byteLength"] = len(g.bin)
    return len(g.json["accessors"]) - 1


def raw_accessor(g, index):
    a = g.json["accessors"][index]
    dt = np.dtype(DTYPES[a["componentType"]])
    w = WIDTHS[a["type"]]
    v = g.json["bufferViews"][a["bufferView"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = v.get("byteStride", 0) or dt.itemsize * w
    return np.ndarray((a["count"], w), dtype=dt, buffer=g.bin, offset=start, strides=(stride, dt.itemsize)).copy()


def compact(g):
    """Drop accessors and buffer views nothing references (meshes, skins, animations, images)."""
    d = g.json
    used_acc = set()
    for m in d["meshes"]:
        for p in m["primitives"]:
            used_acc.update(p["attributes"].values())
            if "indices" in p:
                used_acc.add(p["indices"])
            for t in p.get("targets", []):
                used_acc.update(t.values())
    for s in d.get("skins", []):
        if "inverseBindMatrices" in s:
            used_acc.add(s["inverseBindMatrices"])
    for a in d.get("animations", []):
        for s in a["samplers"]:
            used_acc.update([s["input"], s["output"]])
    used_acc = sorted(used_acc)
    used_views = sorted({d["accessors"][i]["bufferView"] for i in used_acc}
                        | {im["bufferView"] for im in d.get("images", []) if "bufferView" in im})
    new_bin = bytearray()
    view_map = {}
    views = []
    for vi in used_views:
        v = dict(d["bufferViews"][vi])
        new_bin += b"\0" * (-len(new_bin) % 4)
        off = v.get("byteOffset", 0)
        chunk = g.bin[off:off + v["byteLength"]]
        v["byteOffset"] = len(new_bin)
        new_bin += chunk
        view_map[vi] = len(views)
        views.append(v)
    acc_map = {}
    accs = []
    for ai in used_acc:
        a = dict(d["accessors"][ai])
        a["bufferView"] = view_map[a["bufferView"]]
        acc_map[ai] = len(accs)
        accs.append(a)
    for m in d["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: acc_map[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = acc_map[p["indices"]]
    for s in d.get("skins", []):
        if "inverseBindMatrices" in s:
            s["inverseBindMatrices"] = acc_map[s["inverseBindMatrices"]]
    for a in d.get("animations", []):
        for s in a["samplers"]:
            s["input"] = acc_map[s["input"]]
            s["output"] = acc_map[s["output"]]
    for im in d.get("images", []):
        if "bufferView" in im:
            im["bufferView"] = view_map[im["bufferView"]]
    d["bufferViews"] = views
    d["accessors"] = accs
    g.bin = new_bin
    d["buffers"][0]["byteLength"] = len(new_bin)
