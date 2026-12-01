#!/usr/bin/env python3
"""D-243 fallback for the Ghost Rider (Xeen Spirit D): a see-through copy of the Burlock knight `xeen_kni` on foot,
and of its sword, drawn by the engine's blended creature pass the way `mm9_ghost` is.

What the blended pass needs (level_generation/creatures/mm9_ghost_claude/README.md, "How the see-through works"):
a blended creature primitive writes no depth, keeps its authored triangle order, and is drawn back to front by the
centre of its rest-pose bounds after everything opaque; dedicated shadow LODs are refused on blended geometry. So:

  1. Colours baked into one RGBA base colour per LOD texture set (no tiers): the knight's light and shade inside each
     region of its mask (tabard red channel, plate green channel, the rest) mapped onto pale blue-white ramps, alpha
     rising with brightness (dark seams more see-through than lit plate). Normal and metal-rough maps are kept.
  2. One blended, single-sided material per LOD set (alphaMode BLEND, metallic 0, faint blue emission so the ghost
     reads in an unlit corridor). One material variant, `xkni_ghost`, so the binding names its skin like the others.
  3. Every LOD mesh split into five primitives by the dominant bone of each triangle (torso with head, left arm,
     right arm with the sword bones, left leg, right leg), so the engine orders the limbs against the body by view.
     Inside a primitive the triangles run from the part's centre outwards (inner folds first, outer shell last).
  4. Shadow meshes and `openyamm_shadow_lods` dropped; unreferenced buffer data, images and materials compacted away.

The sword gets the same treatment as one primitive.

    python3 level_generation/creatures/xeen_rider_claude/make_ghost_knight.py <out_dir>
writes <out_dir>/xeen_kni_ghost.glb and <out_dir>/xeen_kni_ghost_sword.glb.
"""
from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "level_generation/creatures/claude_shared/floor"))
from glb_pose import Glb  # noqa: E402

KNIGHT = ROOT / "assets_source/worlds/xeen/models/xeen_kni.glb"
SWORD = ROOT / "assets_source/worlds/mm6/models/mm6_kni_sword.glb"
VARIANT = "xkni_ghost"

# Ghost ramps in sRGB 0..1, dark to light: plate a pale blue-white, the tabard a little bluer, the rest a deep blue.
PLATE = [(0.16, 0.22, 0.36), (0.42, 0.55, 0.74), (0.72, 0.84, 0.97), (0.90, 0.96, 1.00)]
TABARD = [(0.12, 0.18, 0.40), (0.30, 0.45, 0.78), (0.58, 0.74, 0.98), (0.78, 0.88, 1.00)]
REST = [(0.08, 0.12, 0.24), (0.26, 0.36, 0.56), (0.55, 0.68, 0.88), (0.80, 0.90, 1.00)]
# Luminance ranges (linear) the ramps span: the knight's own tier ranges (tabard 0.25, plate 0.37), the rest 0.30.
RANGES = {"tabard": 0.25, "plate": 0.37, "rest": 0.30}
ALPHA_LOW, ALPHA_HIGH = 0.40, 0.80
EMISSION = [0.035, 0.055, 0.09]
COMPONENT_BYTES = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def ramp(stops, t):
    stops = np.array(stops, float)
    x = t * (len(stops) - 1)
    i = np.clip(np.floor(x).astype(int), 0, len(stops) - 2)
    f = (x - i)[..., None]
    return stops[i] * (1 - f) + stops[i + 1] * f


def srgb_to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ghost_image(base: Image.Image, mask: Image.Image | None) -> Image.Image:
    rgb = np.asarray(base.convert("RGB"), float) / 255.0
    lum = (srgb_to_linear(rgb) * [0.2126, 0.7152, 0.0722]).sum(-1)
    if mask is not None:
        m = np.asarray(mask.convert("RGB").resize(base.size, Image.BILINEAR), float) / 255.0
        tabard, plate = m[..., 0], m[..., 1]
    else:
        tabard = plate = np.zeros(lum.shape)
    rest = np.clip(1.0 - tabard - plate, 0.0, 1.0)
    out = np.zeros(rgb.shape)
    alpha = np.zeros(lum.shape)
    for weight, stops, key in ((tabard, TABARD, "tabard"), (plate, PLATE, "plate"), (rest, REST, "rest")):
        t = np.clip(lum / RANGES[key], 0.0, 1.0) ** 0.8
        out += weight[..., None] * ramp(stops, t)
        alpha += weight * (ALPHA_LOW + (ALPHA_HIGH - ALPHA_LOW) * t)
    rgba = np.dstack([out, alpha])
    return Image.fromarray(np.clip(rgba * 255.0 + 0.5, 0, 255).astype(np.uint8), "RGBA")


def image_bytes(g: Glb, index: int) -> bytes:
    view = g.json["bufferViews"][g.json["images"][index]["bufferView"]]
    start = view.get("byteOffset", 0)
    return bytes(g.bin[start:start + view["byteLength"]])


def raw(g: Glb, index: int) -> np.ndarray:
    """Accessor values in their own component type (indices, joints)."""
    a = g.json["accessors"][index]
    dtype = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
    width = WIDTHS[a["type"]]
    view = g.json["bufferViews"][a["bufferView"]]
    start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = view.get("byteStride", 0) or np.dtype(dtype).itemsize * width
    return np.ndarray((a["count"], width), dtype, g.bin, start, (stride, np.dtype(dtype).itemsize)).copy()


def append_raw(g: Glb, values: np.ndarray, component: int, kind: str, target: int | None = None) -> int:
    values = np.ascontiguousarray(values)
    g.bin += b"\0" * (-len(g.bin) % 4)
    view = {"buffer": 0, "byteOffset": len(g.bin), "byteLength": values.nbytes}
    if target:
        view["target"] = target
    g.json["bufferViews"].append(view)
    g.bin += values.tobytes()
    g.json["accessors"].append({"bufferView": len(g.json["bufferViews"]) - 1, "componentType": component,
                                "count": int(values.shape[0]), "type": kind})
    return len(g.json["accessors"]) - 1


def append_image(g: Glb, image: Image.Image, name: str) -> int:
    buffer = io.BytesIO()
    image.save(buffer, "PNG", optimize=True)
    data = buffer.getvalue()
    g.bin += b"\0" * (-len(g.bin) % 4)
    g.json["bufferViews"].append({"buffer": 0, "byteOffset": len(g.bin), "byteLength": len(data)})
    g.bin += data
    g.json["images"].append({"bufferView": len(g.json["bufferViews"]) - 1, "mimeType": "image/png", "name": name})
    g.json["textures"].append({"source": len(g.json["images"]) - 1, "sampler": 0})
    return len(g.json["textures"]) - 1


def ghost_material(name: str, base_texture: int, normal_texture: int | None, mr_texture: int | None) -> dict:
    pbr = {"baseColorTexture": {"index": base_texture}, "metallicFactor": 0.0, "roughnessFactor": 0.8}
    if mr_texture is not None:
        pbr["metallicRoughnessTexture"] = {"index": mr_texture}
    material = {"name": name, "alphaMode": "BLEND", "doubleSided": False, "pbrMetallicRoughness": pbr,
                "emissiveFactor": EMISSION, "extras": {"openyamm_specular": 0.5, "openyamm_edge_darkening": 0.0}}
    if normal_texture is not None:
        material["normalTexture"] = {"index": normal_texture}
    return material


def compact(g: Glb) -> None:
    """Rewrite the buffer with only the views that accessors and images still use."""
    doc = g.json
    used_accessors = set()
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            used_accessors.update(p["attributes"].values())
            used_accessors.add(p["indices"])
    for skin in doc.get("skins", []):
        if "inverseBindMatrices" in skin:
            used_accessors.add(skin["inverseBindMatrices"])
    for anim in doc.get("animations", []):
        for s in anim["samplers"]:
            used_accessors.update((s["input"], s["output"]))
    # images and textures: keep those the materials use
    used_textures = set()
    for m in doc["materials"]:
        for key in ("normalTexture", "emissiveTexture", "occlusionTexture"):
            if key in m:
                used_textures.add(m[key]["index"])
        pbr = m.get("pbrMetallicRoughness", {})
        for key in ("baseColorTexture", "metallicRoughnessTexture"):
            if key in pbr:
                used_textures.add(pbr[key]["index"])
        mask = (m.get("extras") or {}).get("openyamm_region_mask")
        if mask:
            used_textures.add(mask["index"])
    texture_map = {old: new for new, old in enumerate(sorted(used_textures))}
    textures = [doc["textures"][old] for old in sorted(used_textures)]
    used_images = sorted({t["source"] for t in textures})
    image_map = {old: new for new, old in enumerate(used_images)}
    for t in textures:
        t["source"] = image_map[t["source"]]
    images = [doc["images"][old] for old in used_images]
    for m in doc["materials"]:
        for key in ("normalTexture", "emissiveTexture", "occlusionTexture"):
            if key in m:
                m[key]["index"] = texture_map[m[key]["index"]]
        pbr = m.get("pbrMetallicRoughness", {})
        for key in ("baseColorTexture", "metallicRoughnessTexture"):
            if key in pbr:
                pbr[key]["index"] = texture_map[pbr[key]["index"]]
    doc["textures"], doc["images"] = textures, images
    accessor_map = {old: new for new, old in enumerate(sorted(used_accessors))}
    accessors = [doc["accessors"][old] for old in sorted(used_accessors)]
    views_used = sorted({a["bufferView"] for a in accessors} | {im["bufferView"] for im in images})
    new_bin = bytearray()
    view_map = {}
    views = []
    for old in views_used:
        v = dict(doc["bufferViews"][old])
        start = v.get("byteOffset", 0)
        data = g.bin[start:start + v["byteLength"]]
        new_bin += b"\0" * (-len(new_bin) % 4)
        v["byteOffset"] = len(new_bin)
        new_bin += data
        view_map[old] = len(views)
        views.append(v)
    for a in accessors:
        a["bufferView"] = view_map[a["bufferView"]]
    for im in images:
        im["bufferView"] = view_map[im["bufferView"]]
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            p["attributes"] = {k: accessor_map[v] for k, v in p["attributes"].items()}
            p["indices"] = accessor_map[p["indices"]]
    for skin in doc.get("skins", []):
        if "inverseBindMatrices" in skin:
            skin["inverseBindMatrices"] = accessor_map[skin["inverseBindMatrices"]]
    for anim in doc.get("animations", []):
        for s in anim["samplers"]:
            s["input"], s["output"] = accessor_map[s["input"]], accessor_map[s["output"]]
    doc["accessors"], doc["bufferViews"] = accessors, views
    doc["buffers"] = [{"byteLength": len(new_bin)}]
    g.bin = new_bin


def part_of(name: str) -> int:
    """0 torso and head, 1 left arm, 2 right arm (with the sword bones), 3 left leg, 4 right leg."""
    if name in ("Sword", "SwordTip"):
        return 2
    limb = any(k in name for k in ("Clavicle", "UpperArm", "Forearm", "Hand", "Finger"))
    leg = any(k in name for k in ("Thigh", "Calf", "Foot", "Toe"))
    if "_L_" in name:
        return 1 if limb else 3 if leg else 0
    if "_R_" in name:
        return 2 if limb else 4 if leg else 0
    return 0


PART_NAMES = ["Torso", "ArmL", "ArmR", "LegL", "LegR"]


def dominant_joint(g: Glb, attributes: dict) -> np.ndarray:
    joints = [raw(g, attributes["JOINTS_0"]).astype(np.int64)]
    weights = [g.accessor(attributes["WEIGHTS_0"])]
    if "JOINTS_1" in attributes:
        joints.append(raw(g, attributes["JOINTS_1"]).astype(np.int64))
        weights.append(g.accessor(attributes["WEIGHTS_1"]))
    J, W = np.hstack(joints), np.hstack(weights)
    return J[np.arange(len(J)), W.argmax(1)]


def split_and_order(g: Glb, primitive: dict, joint_part: np.ndarray, material: int) -> list[dict]:
    attributes = primitive["attributes"]
    tris = raw(g, primitive["indices"]).reshape(-1, 3).astype(np.int64)
    positions = g.accessor(attributes["POSITION"]).astype(np.float64)
    vertex_part = joint_part[dominant_joint(g, attributes)]
    votes = np.stack([(vertex_part[tris] == k).sum(1) for k in range(len(PART_NAMES))], 1)
    tri_part = votes.argmax(1)
    out = []
    for k in range(len(PART_NAMES)):
        sel = tris[tri_part == k]
        if len(sel) == 0:
            continue
        centroids = positions[sel].mean(1)
        centre = 0.5 * (positions[np.unique(sel)].min(0) + positions[np.unique(sel)].max(0))
        order = np.argsort(np.linalg.norm(centroids - centre, axis=1), kind="stable")
        index = append_raw(g, sel[order].astype(np.uint32).reshape(-1), 5125, "SCALAR", 34963)
        out.append({"attributes": dict(attributes), "indices": index, "material": material,
                    "extensions": {"KHR_materials_variants": {"mappings": [{"material": material, "variants": [0]}]}}})
    return out


def build_knight(out: Path) -> None:
    g = Glb(KNIGHT)
    doc = g.json
    names = [doc["nodes"][j]["name"] for j in doc["skins"][0]["joints"]]
    joint_part = np.array([part_of(n) for n in names])
    # LOD texture sets: the materials of variant 0 on each LOD mesh (Body and LOD1 share set A, LOD2, LOD3).
    sets = {}
    mesh_key = []
    for mesh_index in range(4):
        material = doc["materials"][doc["meshes"][mesh_index]["primitives"][0]["material"]]
        key = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        mesh_key.append(key)
        if key in sets:
            continue
        tex = doc["textures"]
        base_image = Image.open(io.BytesIO(image_bytes(g, tex[key]["source"])))
        mask_index = (material.get("extras") or {}).get("openyamm_region_mask", {}).get("index")
        mask_image = Image.open(io.BytesIO(image_bytes(g, tex[mask_index]["source"]))) if mask_index is not None \
            else None
        suffix = "" if not sets else f"_LOD{len(sets) + 1}"
        ghost = ghost_image(base_image, mask_image)
        ghost.save(out / f"ghost_basecolor{suffix or '_LOD0'}.png")
        base_texture = append_image(g, ghost, f"kni_ghost_basecolor{suffix}")
        sets[key] = ghost_material(f"KnightGhost{suffix}", base_texture,
                                   material.get("normalTexture", {}).get("index"),
                                   material["pbrMetallicRoughness"].get("metallicRoughnessTexture", {}).get("index"))
    doc["materials"] = list(sets.values())
    material_of = {key: i for i, key in enumerate(sets)}
    new_meshes = []
    for mesh_index, mesh in enumerate(doc["meshes"][:4]):
        prims = []
        for p in mesh["primitives"]:
            prims += split_and_order(g, p, joint_part, material_of[mesh_key[mesh_index]])
        new_mesh = {"name": mesh["name"], "primitives": prims}
        if mesh_index == 0:
            new_mesh["extras"] = {"openyamm_lods": [1, 2, 3]}
        new_meshes.append(new_mesh)
    doc["meshes"] = new_meshes
    doc["extensions"]["KHR_materials_variants"] = {"variants": [{"name": VARIANT}]}
    compact(g)
    g.write(out / "xeen_kni_ghost.glb")
    print("knight:", [(m["name"], [len(raw(g, p["indices"])) // 3 for p in m["primitives"]]) for m in doc["meshes"]])


def build_sword(out: Path) -> None:
    g = Glb(SWORD)
    doc = g.json
    material = doc["materials"][0]
    tex = doc["textures"]
    base = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    base_image = Image.open(io.BytesIO(image_bytes(g, tex[base]["source"])))
    ghost = ghost_image(base_image, None)
    base_texture = append_image(g, ghost, "sword_ghost_basecolor")
    doc["materials"] = [ghost_material("KnightSwordGhost", base_texture, material.get("normalTexture", {}).get("index"),
                                       material["pbrMetallicRoughness"].get("metallicRoughnessTexture", {}).get("index"))]
    for mesh in doc["meshes"]:
        for p in mesh["primitives"]:
            p["material"] = 0
            p.pop("extensions", None)
    doc.pop("extensions", None)
    doc["extensionsUsed"] = [e for e in doc.get("extensionsUsed", []) if e != "KHR_materials_variants"]
    if not doc["extensionsUsed"]:
        doc.pop("extensionsUsed")
    compact(g)
    g.write(out / "xeen_kni_ghost_sword.glb")
    print("sword:", [m["name"] for m in doc["meshes"]])


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    build_knight(out)
    build_sword(out)


if __name__ == "__main__":
    main()
