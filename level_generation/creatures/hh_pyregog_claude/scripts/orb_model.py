"""Build the Pyre-Gog's right-hand fireball and its nested LOD meshes in glTF metres."""
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_actor_lods import write_glb
from split_attachment import add_accessor, add_view

VARIANTS = ("hh_pyregog_a", "hh_pyregog_b", "hh_pyregog_c", "hh_high_pyre")
gltf = {"asset": {"version": "2.0", "generator": "OpenYAMM Pyre-Gog orb"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "Orb"}],
        "meshes": [], "materials": [], "textures": [], "images": [], "accessors": [],
        "bufferViews": [], "buffers": [{}], "extensionsUsed": ["KHR_materials_variants"],
        "extensions": {"KHR_materials_variants": {"variants": [{"name": s} for s in VARIANTS]}}}
binary = bytearray()


def add_material(layer, tier):
    name = f"orb_{layer}_{tier}"
    view = add_view(gltf, binary, (PROJECT / "textures" / f"{name}.png").read_bytes())
    tex = len(gltf["images"])
    gltf["images"].append({"name": name, "bufferView": view, "mimeType": "image/png"})
    gltf["textures"].append({"source": tex})
    shell = layer == "shell"
    material = {"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": tex},
                "metallicFactor": 0, "roughnessFactor": 1},
                "emissiveTexture": {"index": tex}, "emissiveFactor": [.85, .85, .85],
                "extras": {"openyamm_bloom": True, "openyamm_flicker": [.12, 3.5],
                           "openyamm_uv_scroll": [-.17, .15] if shell else [.11, .08]}}
    if shell:
        material["alphaMode"] = "BLEND"
        material["extras"]["openyamm_additive"] = True
    gltf["materials"].append(material)
    return len(gltf["materials"]) - 1


def sphere(layer, segments, rings, materials):
    radius = .117 if layer == "shell" else .088
    normals, uvs, indices = [], [], []
    for row in range(rings + 1):
        polar = math.pi * row / rings
        for col in range(segments + 1):
            angle = 2 * math.pi * col / segments
            normals.append([math.sin(polar) * math.cos(angle), math.cos(polar),
                            math.sin(polar) * math.sin(angle)])
            uvs.append([col / segments, row / rings])
    for row in range(rings):
        for col in range(segments):
            a = row * (segments + 1) + col
            c = a + segments + 1
            if row:
                indices.extend([a, a + 1, c])
            if row + 1 < rings:
                indices.extend([a + 1, c + 1, c])
    n = np.array(normals, np.float32)
    pos = add_accessor(gltf, binary, n * radius, 5126, "VEC3", 34962)
    normal = add_accessor(gltf, binary, n, 5126, "VEC3", 34962)
    uv = add_accessor(gltf, binary, np.array(uvs, np.float32), 5126, "VEC2", 34962)
    idx = add_accessor(gltf, binary, np.array(indices, np.uint16), 5123, "SCALAR", 34963)
    mappings = [{"material": mat, "variants": [i] if i < 2 else [2, 3]}
                for i, mat in enumerate(materials)]
    return {"attributes": {"POSITION": pos, "NORMAL": normal, "TEXCOORD_0": uv},
            "indices": idx, "material": materials[0],
            "extensions": {"KHR_materials_variants": {"mappings": mappings}}}


layers = {name: [add_material(name, t) for t in "abc"] for name in ["core", "shell"]}
for lod, (segments, rings) in enumerate([(14, 8), (10, 6), (8, 4), (6, 3)]):
    gltf["meshes"].append({"name": f"OrbLOD{lod}", "primitives": [
        sphere(name, segments, rings, materials) for name, materials in layers.items()]})
gltf["meshes"][0]["extras"] = {"openyamm_lods": [1, 2, 3]}
gltf["buffers"][0]["byteLength"] = len(binary)
write_glb(PROJECT / "export/hh_pyregog_orb.glb", gltf, binary)
