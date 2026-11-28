"""Assemble the Spoils Cage from its two painted Meshy masters, with two independently hinged banks.

Run after finish.sh hh_spoils_cage and finish.sh hh_spoils_cage_leaf. All dimensions below are glTF metres.
"""
from pathlib import Path
import sys

import numpy as np

from chest_hinge import Glb, add_hinge
from finalize import main as finalize


PROJECT = Path(__file__).resolve().parents[1]
EXPORT = PROJECT / "export"
BODY = "hh_spoils_cage"
LEAF = "hh_spoils_cage_leaf"
PIVOT_HEIGHT = 0.56
PIVOT_DEPTH = 0.54
OPEN_ANGLE = 99


def smooth(value):
    t = np.clip(value, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def fitted_bowl(positions):
    """Level each of the four short feet while preserving the rim and the deep inner well."""
    low = np.empty((2, 2))
    x, _, z = positions.T
    for ix, side_x in enumerate((-1, 1)):
        for iz, side_z in enumerate((-1, 1)):
            foot = (x * side_x > 0.55) & (z * side_z > 0.26)
            low[ix, iz] = positions[foot, 1].min()

    def project(points):
        x, y, z = points.T
        corners = smooth((abs(x) - 0.32) / 0.30) * smooth((abs(z) - 0.09) / 0.25)
        drop = low[(x > 0).astype(int), (z > 0).astype(int)] * corners * (1 - smooth((y - 0.13) / 0.20))
        return np.column_stack((x, y - drop, z))

    return project


def fitted_bank(side, ridge):
    def project(points):
        x, y, z = points.T
        depth = z - ridge
        # The body's ends curve back from its broad middle. The centre seam winds between adjacent bone tips.
        ends = 1.08 - 0.28 * (x / 0.955) ** 2
        tips = 0.030 * np.sin(4 * np.pi * x / 0.95) * np.exp(-(depth / 0.17) ** 2) * smooth((y - 0.21) / 0.24)
        return np.column_stack((x, 0.52 + 1.12 * y, side * ends * depth + tips))

    return project


def write_accessor(glb, index, values):
    spec = glb.json["accessors"][index]
    view = glb.json["bufferViews"][spec["bufferView"]]
    dtype = {5123: "<u2", 5125: "<u4", 5126: "<f4"}[spec["componentType"]]
    values = np.ascontiguousarray(values, dtype=dtype).reshape(spec["count"], -1)
    assert view.get("byteStride", values.strides[0]) == values.strides[0]
    offset = view.get("byteOffset", 0) + spec.get("byteOffset", 0)
    glb.bin[offset:offset + values.nbytes] = values.tobytes()
    if "min" in spec:
        spec["min"], spec["max"] = values.min(0).tolist(), values.max(0).tolist()


def unit(vectors):
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)


def fit(source, output, side=0):
    glb = Glb(source)
    near = glb.json["meshes"][0]["primitives"][0]
    ridge = glb.accessor(near["attributes"]["POSITION"])[:, 2].min()
    for mesh in glb.json["meshes"]:
        prim, = mesh["primitives"]
        attrs = prim["attributes"]
        pos = glb.accessor(attrs["POSITION"]).astype(float)
        project = fitted_bank(side, ridge) if side else fitted_bowl(pos)
        fitted = project(pos)
        if not side:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    foot = fitted[(sx * fitted[:, 0] > 0.55) & (sz * fitted[:, 2] > 0.26)]
                    assert abs(foot[:, 1].min()) < 0.001, "unseated horn foot"
        # Fitting the end profile changes the tangent basis. Carry the painted normal map with the surface.
        epsilon = 0.0001
        jacobian = np.stack([(project(pos + axis) - project(pos - axis)) / (2 * epsilon)
                             for axis in np.eye(3) * epsilon], axis=2)
        mirrored = side < 0
        assert np.all(np.linalg.det(jacobian) * (-1 if mirrored else 1) > 0.1)
        normals = glb.accessor(attrs["NORMAL"])
        normals = unit(np.linalg.solve(jacobian.transpose(0, 2, 1), normals[:, :, None])[:, :, 0])
        write_accessor(glb, attrs["POSITION"], fitted)
        write_accessor(glb, attrs["NORMAL"], normals)
        if "TANGENT" in attrs:
            tangent = glb.accessor(attrs["TANGENT"])
            vectors = (jacobian @ tangent[:, :3, None])[:, :, 0]
            vectors -= normals * (vectors * normals).sum(1, keepdims=True)
            write_accessor(glb, attrs["TANGENT"], np.column_stack((unit(vectors), tangent[:, 3] * (-1 if mirrored else 1))))
        if mirrored:
            tris = glb.accessor(prim["indices"]).reshape(-1, 3)
            write_accessor(glb, prim["indices"], tris[:, [0, 2, 1]])

    if side < 0:
        # The near membrane shows the core from outside; the open bowl has the same amber cue in its lining.
        for material in glb.json.get("materials", []):
            material.pop("emissiveTexture", None)
            material.pop("emissiveFactor", None)
            material.get("extensions", {}).pop("KHR_materials_emissive_strength", None)
            material.get("extras", {}).pop("openyamm_pulse", None)
    glb.write(output)
    if side:
        add_hinge(output, (0, PIVOT_HEIGHT, side * PIVOT_DEPTH), side * OPEN_ANGLE)


if __name__ == "__main__":
    # Start from the original accepted paints even when rerunning the fit on an existing export.
    if "--preview-geometry" in sys.argv:
        work = PROJECT / "work" / BODY / "fit_preview"
        work.mkdir(exist_ok=True)
        body = PROJECT / "meshy" / BODY / "upload_v1.glb"
        leaf = PROJECT / "work" / LEAF / "fitted_bank.glb"
    else:
        finalize(BODY)
        finalize(LEAF)
        work = EXPORT
        body, leaf = EXPORT / (BODY + ".glb"), EXPORT / (LEAF + ".glb")
    fit(body, work / (BODY + ".glb"))
    for side, suffix in ((1, "left"), (-1, "right")):
        fit(leaf, work / (BODY + "_" + suffix + ".glb"), side)
