"""Plate Woman's sword hand, detached wrist strips, hairline and collar. Apply to all colour and shadow levels."""

import re
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared/floor"))
from glb_pose import Glb, Model

original = Glb(sys.argv[1])
g = Glb(sys.argv[1])
d = g.json
tier = sys.argv[3]
radius = {"a": 17, "b": 9, "c": 19}[tier]


def write(key, values):
    a = d["accessors"][key]
    v = d["bufferViews"][a["bufferView"]]
    assert a["componentType"] == 5126 and "byteStride" not in v
    out = np.frombuffer(
        g.bin, dtype="<f4", count=values.size, offset=v.get("byteOffset", 0) + a.get("byteOffset", 0)
    ).reshape(values.shape)
    assert np.isfinite(values).all()
    out[:] = values
    if "min" in a:
        a["min"] = out.min(0).tolist()
        a["max"] = out.max(0).tolist()


def close_hand():
    m = Model(g)
    d = g.json
    names = [d["nodes"][i]["name"] for i in m.joints]
    pre = "Bip01 L "

    def gidx(name):
        return next(i for i, n in enumerate(d["nodes"]) if n.get("name") == name)

    def unit(q):
        return q / np.linalg.norm(q)

    W = m.world(m.sample("Walking", 0))
    C = W[gidx("Sword")][:3, 3]
    axis = unit(W[gidx("Sword")][:3, 1])
    wrist = W[gidx(pre + "Hand")][:3, 3]
    fingers = ["Index", "Middle", "Ring", "Pinky"]
    roots = np.array([W[gidx(pre + t + "1")][:3, 3] for t in fingers])
    h = roots.mean(0) - wrist
    h = unit(h - axis * (axis @ h))
    N = np.cross(axis, h)
    basis = np.column_stack([h, N, axis])
    I = np.linalg.inv(m.inverse_binds)[m.joints.index(gidx(pre + "Hand"))]
    rot = I @ np.linalg.inv(W[gidx(pre + "Hand")])
    C = rot[:3, :3] @ C + rot[:3, 3]
    basis = rot[:3, :3] @ basis
    M = W[m.joints] @ m.inverse_binds
    C0 = W[gidx("Sword")][:3, 3]
    B0 = rot[:3, :3].T @ basis
    seen = set()
    # Fitted cross-section control points in millimetres, relative to the Sword socket.
    base = np.array(
        [
            [15, -43],
            [27, -19],
            [16, -9],
            [6, -14],
            [-7, -18],
            [-13, -30],
            [3, -35],
            [26, -37],
            [9, -53],
            [1, -56],
            [-22, -51],
            [-43, -44],
            [-52, -32],
            [-50, -58],
            [-66, -58],
            [-69, -26],
            [35, -24],
            [10, 4],
        ]
    )
    goal = np.array(
        [
            [21, -32],
            [31, 2],
            [22, 22],
            [6, 26],
            [-11, 22],
            [-13, 14],
            [14, -8],
            [36, -22],
            [12, -44],
            [-1, -45],
            [-20, -41],
            [-40, -40],
            [-50, -30],
            [-50, -57],
            [-66, -58],
            [-69, -26],
            [38, -1],
            [15, 34],
        ]
    )
    goal = goal + (radius - 17) * goal / np.linalg.norm(goal, axis=1)[:, None]
    curve = RBFInterpolator(base, goal - base, smoothing=6)
    for mesh in d["meshes"]:
        for prim in mesh["primitives"]:
            at = prim["attributes"]
            if at["POSITION"] in seen:
                continue
            seen.add(at["POSITION"])
            P = g.accessor(at["POSITION"]).astype(float)
            J = g.accessor(at["JOINTS_0"]).astype(int)
            weights = g.accessor(at["WEIGHTS_0"]).astype(float)
            wlong = np.array([bool(re.match("Bip01 L (Index|Middle|Ring|Pinky)", n)) for n in names])
            wthumb = np.array([n.startswith("Bip01 L Thumb") for n in names])
            finger = (wlong[J] * weights).sum(1)
            thumb = (wthumb[J] * weights).sum(1)
            mm = (P - C) @ basis * 1000
            mask = (finger > 0.0001) | (thumb > 0.0001)
            if not mask.any():
                continue
            raw = mm[mask].copy()
            blend = np.clip(finger[mask] * 2.0, 0, 1)
            target = raw.copy()
            target[:, :2] += curve(raw[:, :2]) * blend[:, None]
            transforms = (M[J[mask]] * weights[mask, :, None, None]).sum(1)
            old = (
                (np.einsum("ijk,ik->ij", transforms[:, :3], np.c_[P[mask], np.ones(mask.sum())]) - C0) @ B0 * 1000
            )
            q = target.copy()
            wt = np.clip(thumb[mask] * 2, 0, 1)
            q = old + (q - old) * np.clip(finger[mask] * 4.0, 0, 1)[:, None]
            radial = np.linalg.norm(q[:, :2], axis=1)
            q[:, :2] *= np.maximum(1, (radius + 0.2) / np.maximum(0.3, radial))[:, None]
            # Bend thumb toward the fingers.
            start, length, skew = {17: (60, 40, 20), 9: (40, 30, -5), 19: (56, 37, 8)}[int(radius)]
            a = np.clip((old[:, 0] + start) / length, 0, 1)
            thumbpose = old.copy()
            curveangle = np.radians(221 - 74 * a)
            r = radius + 4 + (0.5 - a) * 6 - 0.6 * (old[:, 0] + old[:, 1] + skew)
            thumbpose[:, 0] = np.cos(curveangle) * r - (1 - a) * 10
            thumbpose[:, 1] = np.sin(curveangle) * r
            thumbpose[:, 2] = old[:, 2] + 8 - 7 * a
            q += (thumbpose - q) * wt[:, None]
            # Keep the inside of the ring finger on the rim.
            if radius == 17:
                ring = (np.abs(q[:, 2] + 3) < 12) & (blend > 0.15)
                u = np.arctan2(q[:, 1], q[:, 0])
                v = u + 0.32 * np.exp(-(((u - 0.04) / 0.94) ** 2)) - 0.38 * np.exp(-(((u - 1.91) / 0.52) ** 2))
                r = np.maximum(np.linalg.norm(q[:, :2], axis=1), 19)
                q[ring, :2] = np.column_stack([np.cos(v), np.sin(v)])[ring] * r[ring, None]
            # Blend adjacent hand vertices across the UV seams.
            T = g.accessor(prim["indices"]).astype(int).reshape(-1, 3)
            T = T[mask[T].any(1)]
            pt, iv = np.unique(P.round(6), axis=0, return_inverse=True)
            iv = iv.ravel()
            Q = iv[T]
            a, b = Q.ravel(), np.roll(Q, 1, 1).ravel()
            shift = np.zeros_like(pt)
            shift[iv[mask]] = q - old
            deg = np.bincount(a, minlength=len(pt))
            for k in range(3):
                tmp = np.zeros_like(pt)
                np.add.at(tmp, a, shift[b])
                weight = 0.12 if radius == 19 else 0.29
                shift = (1 - weight) * shift + weight * tmp / np.maximum(1, deg[:, None])
            q = old + shift[iv[mask]]
            r = np.linalg.norm(q[:, :2], axis=1)
            q[:, :2] *= np.maximum(1, (radius + (1.5 if tier == "b" else 1.3)) / np.maximum(0.3, r))[:, None]
            # Restrict fairing to posed fingers. Weld UV splits, smooth both directions and project off the handle.
            if tier == "b":
                ring = np.unique(np.vstack((np.c_[a, b], np.c_[b, a])), axis=0)
                src, dst = ring.T
                deg = np.bincount(src, minlength=len(pt))
                y = np.zeros_like(pt)
                basepos = np.einsum(
                    "ijk,ik->ij", (M[J] * weights[:, :, None, None]).sum(1)[:, :3], np.c_[P, np.ones(len(P))]
                )
                y[iv] = (basepos - C0) @ B0 * 1000
                y[iv[mask]] = q
                msk = iv[mask]
                tmp = np.zeros_like(pt)
                np.add.at(tmp, src, y[dst])
                q += (
                    0.37
                    * (tmp[msk] / np.maximum(1, deg[msk, None]) - q)
                    * np.clip((thumb[mask] * 0.45 + finger[mask]) * 4, 0, 1)[:, None]
                )
                r = np.linalg.norm(q[:, :2], axis=1)
                q[:, :2] *= np.maximum(1, (radius + 1.5) / np.maximum(0.3, r))[:, None]

            P[mask] = np.einsum(
                "ijk,ik->ij", np.linalg.inv(transforms)[:, :3], np.c_[q @ B0.T * 0.001 + C0, np.ones(mask.sum())]
            )
            write(at["POSITION"], P)


def remove_cuff_flaps():
    for m in d["meshes"]:
        for pi, pr in enumerate(m["primitives"]):
            P = g.accessor(pr["attributes"]["POSITION"])
            T = g.accessor(pr["indices"]).astype(int).reshape(-1, 3)
            pts, ix = np.unique(P.round(5), axis=0, return_inverse=True)
            f = ix.ravel()[T]
            cc, l = connected_components(
                coo_matrix((np.ones(T.size), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(len(pts),) * 2),
                directed=False,
            )
            parts = l[f[:, 0]]
            if P[:, 0].min() > -0.60:
                continue
            remove = np.zeros(len(T), bool)
            for i in np.unique(parts):
                X = P[T[parts == i]].reshape(-1, 3)
                if X[:, 0].max() < -0.64 and X[:, 0].min() < -0.69 and X[:, 2].max() < -0.12:
                    remove |= parts == i
            print(m["name"], remove.sum())
            if not remove.any():
                continue
            assert 2 <= remove.sum() <= 52
            a = d["accessors"][pr["indices"]]
            v = d["bufferViews"][a["bufferView"]]
            dtype = {5121: "u1", 5123: "<u2", 5125: "<u4"}[a["componentType"]]
            out = np.frombuffer(
                g.bin, dtype=dtype, count=a["count"], offset=v.get("byteOffset", 0) + a.get("byteOffset", 0)
            )
            keep = T[~remove].ravel()
            assert len(keep) > 0
            out[: len(keep)] = keep
            a["count"] = len(keep)
            if "min" in a:
                a["min"], a["max"] = [int(keep.min())], [int(keep.max())]


def seal_neck_and_hair():
    def step(v):
        x = np.clip(v, 0, 1)
        return x * x * (3 - 2 * x)

    seen = set()

    for mesh in d["meshes"]:
        for pr in mesh["primitives"]:
            pos = pr["attributes"]["POSITION"]
            if pos in seen:
                continue
            seen.add(pos)
            P = g.accessor(pos).astype(float)
            T = g.accessor(pr["indices"]).astype(int).reshape(-1, 3)
            pts, ix = np.unique(P.round(5), axis=0, return_inverse=True)
            ix = ix.ravel()
            f = ix[T]
            cc, l = connected_components(
                coo_matrix((np.ones(T.size), (f.ravel(), np.roll(f, 1, 1).ravel())), shape=(len(pts),) * 2),
                directed=False,
            )
            component = l[ix]
            for i in np.unique(component):
                region = component == i
                X = P[region] * 1000
                if X[:, 1].max() < 1620:
                    continue
                x, y, z = X.T
                if tier == "c":
                    if y.min() < 1590 and y.max() > 1690 and y.max() < 1820:
                        shrink = step((1627 - y) / 66) * step((-z - 46) / 26)
                        x *= 1 - 0.14 * shrink
                        z += (-63 - z) * 0.14 * shrink
                    if y.min() > 1600 and y.max() < 1650:
                        z -= 37
                    if y.max() < 1650 and y.min() < 1170:
                        scale = step((y - 1540) / 45) * step((107 - np.abs(x)) / 36)
                        y += 26 * scale * step((-z - 69) / 24)
                        x *= 1 + 0.08 * scale * step((-z - 55) / 17)
                        z += (z + 60) * 0.08 * scale
                else:
                    if z.min() < -153 and y.max() > 1830 and np.abs(x).max() < 105:
                        z -= 10 * step((y - 1762) / 36) * step((z + 22) / 28) * step((39 - np.abs(x)) / 20)
                    if z.max() > 20 and z.min() > -159 and y.max() > 1810 and np.abs(x).max() < 85:
                        z += 5 * step((y - 1763) / 33) * step((z + 30) / 30) * step((42 - np.abs(x)) / 29)
                        y -= 2 * step((1686 - y) / 23)
                    if np.abs(x).max() > 400 or (z.min() < -153 and np.abs(x).max() < 105 and y.max() > 1830):
                        factor = (
                            step((1680 - y) / 62)
                            * step((y - 1460) / 82)
                            * step((z + 57) / 54)
                            * step((143 - np.abs(x)) / 49)
                        )
                        z -= 52 * factor * step((1690 - y) / 52)
                        x *= 1 - 0.19 * factor
                        if np.abs(x).max() > 400:
                            y += 9 * step((y - 1590) / 56) * step((67 - np.abs(x)) / 23) * step((z + 125) / 44)
                P[region] = X / 1000
            write(pos, P)


def rotate_normals():
    def unit(x):
        return x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-14)

    seen = set()
    for mesh in d["meshes"]:
        for pr in mesh["primitives"]:
            at = pr["attributes"]
            if "NORMAL" not in at or at["NORMAL"] in seen:
                continue
            seen.add(at["NORMAL"])
            k = at["POSITION"]
            P = original.accessor(k).astype(float)
            Q = g.accessor(k).astype(float)
            if np.array_equal(P, Q):
                continue
            T = g.accessor(pr["indices"]).astype(int).reshape(-1, 3)
            _, ix = np.unique(P.round(6), axis=0, return_inverse=True)
            ix = ix.ravel()

            def surface(X):
                v = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
                n = np.zeros_like(X)
                for i in range(3):
                    np.add.at(n, ix[T[:, i]], v)
                return unit(n[ix])

            n0, n1 = surface(P), surface(Q)
            ax = np.cross(n0, n1)
            theta = np.arctan2(np.linalg.norm(ax, axis=1), np.sum(n0 * n1, axis=1))
            rot = Rotation.from_rotvec(unit(ax) * theta[:, None])
            for key in ("NORMAL", "TANGENT"):
                if key not in at:
                    continue
                X = g.accessor(at[key]).copy()
                X[:, :3] = rot.apply(X[:, :3])
                assert np.isfinite(X).all()
                write(at[key], X)


close_hand()
remove_cuff_flaps()
seal_neck_and_hair()
rotate_normals()
g.write(sys.argv[2])
