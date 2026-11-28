"""Forge the High Pyre's open horn crown and its brow ember. glTF metres, Y up, +Z toward the face."""
import math
import sys
from pathlib import Path

import numpy as np

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "tools"))
from build_actor_lods import write_glb
from split_attachment import add_accessor

materials = []
for name, color, metallic, roughness in [
    ("Forged black iron", [.065, .041, .054], .60, .55),
    ("Burnished edge", [.17, .099, .076], .55, .39),
    ("Brow ember", [.85, .19, .014], .05, .29),
    ("Coal seam", [.53, .07, .009], .10, .48),
]:
    material = {"name": name, "pbrMetallicRoughness": {
        "baseColorFactor": [*color, 1], "metallicFactor": metallic, "roughnessFactor": roughness}}
    if name in ("Brow ember", "Coal seam"):
        material.update(emissiveFactor=([.94, .40, .048] if name == "Brow ember" else [.47, .074, .006]),
                        extras={"openyamm_bloom": True, "openyamm_pulse": [.19, 1.7]})
    materials.append(material)
doc = {"asset": {"version": "2.0", "generator": "OpenYAMM forged Pyre Crown"}, "scene": 0,
       "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Pyre Crown"}], "meshes": [],
       "materials": materials, "buffers": [{}], "bufferViews": [], "accessors": []}
binary = bytearray()


def crown(lod, divisions, horn_sides):
    positions = [[] for _ in materials]
    normals = [[] for _ in materials]

    def tri(a, b, c, material=0):
        abc = np.array([a, b, c], np.float32)
        normal = np.cross(abc[1] - abc[0], abc[2] - abc[0])
        norm = np.linalg.norm(normal)
        if norm > 1.e-8:
            positions[material].extend(abc)
            normals[material].extend([normal / norm] * 3)

    def quad(a, b, c, d, material):
        tri(a, b, c, material)
        tri(a, c, d, material)

    def band(angle, radius, height):
        bend = .016 * math.cos(angle) - .004 * math.cos(4 * angle)
        return np.array([radius * .213 * math.sin(angle), height + bend,
                         radius * .165 * math.cos(angle)])

    # The edge folding back to the inside remains visible below the horn bases.
    profile = [(1.00, -.035), (1.035, -.029), (1.035, .023),
               (1.01, .037), (.91, .030), (.91, -.030)]
    for i in range(divisions):
        a, b = 2 * math.pi * i / divisions, 2 * math.pi * (i + 1) / divisions
        for k, p in enumerate(profile):
            q = profile[(k + 1) % len(profile)]
            quad(band(a, *p), band(b, *p), band(b, *q), band(a, *q), 1 if k in (0, 2) else 0)
        if i % (divisions // 6) == 0:
            quad(band(a+.015, 1.039, -.022), band(a+.047, 1.039, -.020),
                 band(a+.115, 1.039, .019), band(a+.086, 1.039, .025), 3)

    # Six broad, asymmetric black-iron horns are swept from sockets in the rim.
    for i, angle in enumerate([-.50, .50, -1.55, 1.55, -2.56, 2.56]):
        along = np.array([math.sin(angle), 0, math.cos(angle)])
        tangent = np.array([math.cos(angle), 0, -math.sin(angle)])
        up = np.array([0, 1., 0])
        height = [.188, .196, .147, .152, .116, .123][i]
        foot = band(angle, 1., .022)
        rings = []
        path = [(0, .045), (.25, .039), (.60, .022), (.86, .009)] if lod < 2 else [(0, .045), (.56, .022)]
        for h, width in path:
            center = foot + up * h * height + along * (.064*h + .026*h*h)
            center += tangent * (.025*h*h * (-1 if i % 2 else 1))
            rings.append([center + width * (tangent * math.cos(t) + along * .72 * math.sin(t))
                          for t in np.linspace(0, 2*math.pi, horn_sides, endpoint=False)])
        for k, (lower, upper) in enumerate(zip(rings, rings[1:])):
            for j in range(horn_sides):
                n = (j+1) % horn_sides
                quad(lower[j], upper[j], upper[n], lower[n], 1 if k==0 and j==1 else 0)
        tip = foot + height*up + .09*along + .026*tangent*(-1 if i % 2 else 1)
        for j in range(horn_sides):
            tri(rings[-1][j], tip, rings[-1][(j+1)%horn_sides])

    # Diamond-shaped setting faces forward. Its central ember stands proud of both bezel rings.
    bezel = [[-.048, .005, .178], [0, -.047, .179], [.048, .005, .178], [0, .062, .179]]
    inset = [[-.034, .004, .188], [0, -.033, .19], [.034, .004, .188], [0, .046, .19]]
    for j in range(4):
        n = (j+1) % 4
        quad(bezel[j], bezel[n], inset[n], inset[j], 1)
        tri(inset[j], inset[n], [0, .010, .213], 2)
    primitives = []
    for mat, (verts, ns) in enumerate(zip(positions, normals)):
        vertex_data = np.column_stack((verts, ns)).astype(np.float32)
        unique, indices = np.unique(vertex_data, axis=0, return_inverse=True)
        pos = add_accessor(doc, binary, unique[:, :3], 5126, "VEC3", 34962)
        norm = add_accessor(doc, binary, unique[:, 3:], 5126, "VEC3", 34962)
        index = add_accessor(doc, binary, indices.astype(np.uint16), 5123, "SCALAR", 34963)
        primitives.append({"attributes": {"POSITION": pos, "NORMAL": norm}, "indices": index, "material": mat})
    doc["meshes"].append({"name":f"CrownLOD{lod}","primitives":primitives})


for lod, dimensions in enumerate([(30, 7), (24, 6), (18, 5), (12, 4)]):
    crown(lod, *dimensions)
doc["meshes"][0]["extras"] = {"openyamm_lods":[1,2,3]}
doc["buffers"][0]["byteLength"] = len(binary)
write_glb(project / "export/hh_pyregog_crown.glb",doc,binary)
