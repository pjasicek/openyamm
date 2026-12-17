"""Mask A's goatee on all levels. Run 'prepare' between l6_head_paint and the LOD build,
run with <path> names before LOD repair, then with <path> after it. The repair transfers only RGB on base
colour, but all four channels on region masks, so carry the cutout on the unused fourth
channel of the head mask until the final step. B and C keep their opaque beards.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from glb import Glb, png

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / "rise_of_baa" / "scripts"))
from l6_headlib import Head
from l6_head_split import dump_pieces


def prepare():
    head = Head("djinn")
    tri, _ = head.raster(1024)
    pieces = dump_pieces(head.dump)[head.src]
    assert 10 in pieces
    cut = pieces[tri] == 10
    nearest = ndimage.distance_transform_edt(tri < 0, return_distances=False, return_indices=True)
    mask = project / "textures/rob_head_a_final_region_mask.png"
    img = Image.open(mask).convert("RGBA")
    img.putalpha(Image.fromarray(cut[tuple(nearest)].astype(np.uint8) * 255))
    img.save(mask)
    print("Goatee texels before padding", (cut & (tri >= 0)).sum())


def name_heads(path):
    """Use the Monk scheme for the head. This family calls its mesh Body.002 but its materials Genie.
    A split on mismatched names gives Genie_A_LOD2_Head, which loses the LOD suffix on the material.
    """
    model = Glb(path)
    count = 0
    for m in model.doc["materials"]:
        name = m["name"]
        if name.startswith("Genie_") and name.endswith("_Head"):
            m["name"] = "GenieHead_" + name[len("Genie_"):-len("_Head")]
            count += 1
    assert count == 9, count
    model.save(path)


def finish(path, preview):
    model = Glb(path)
    doc = model.doc
    masks = set()
    for material in doc["materials"]:
        name = material["name"]
        if name != "GenieHead_A" and (preview or name not in ("GenieHead_A_LOD2", "GenieHead_A_LOD3")):
            continue
        ext = material.get("extras", {})
        if "openyamm_region_mask" not in ext:
            continue
        mi = doc["textures"][ext["openyamm_region_mask"]["index"]]["source"]
        if mi in masks:
            continue
        regions = model.image(mi).convert("RGBA")
        cut = regions.getchannel("A")
        if cut.getextrema()[1] == 0:
            continue
        assert "Head_A" in material["name"] and len(ext["openyamm_region_ramps"]) < 4, material["name"]
        ci = doc["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]
        col = model.image(ci).convert("RGBA")
        hidden = np.asarray(cut.resize(col.size, Image.Resampling.BILINEAR)) >= 128
        assert hidden.any() and hidden.mean() < 0.25
        col.putalpha(Image.fromarray((~hidden).astype(np.uint8) * 255))
        model.set_image(ci, png(col))
        regions.putalpha(0)
        model.set_image(mi, png(regions))
        material.update(alphaMode="MASK", alphaCutoff=0.5)
        masks.add(mi)
        print(material["name"], col.size, int(hidden.sum()), "transparent pixels")
    assert len(masks) == (1 if preview else 3), masks
    model.save(path)


if sys.argv[1] == "prepare":
    prepare()
elif sys.argv[2:] == ["names"]:
    name_heads(sys.argv[1])
else:
    assert sys.argv[2:] in ([], ["preview"])
    finish(sys.argv[1], sys.argv[2:] == ["preview"])
