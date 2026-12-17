"""Restore the T version's pulsing tail after the LOD repair, using the new wind paint for the strand pattern."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from glb import Glb, png

project = Path(__file__).resolve().parents[1]
old = Glb(project / "work/before_t2r/rob_storm_elemental_t.glb")
source = {m["name"]: m for m in old.doc["materials"]}
model = Glb(sys.argv[1])
doc = model.doc
masks = {}


def glow(colour, region):
    base = model.image(doc["textures"][colour]["source"]).convert("RGB")
    size = (base.width // 2, base.height // 2)
    strands = np.asarray(base.resize(size, Image.Resampling.BOX)) @ np.array([0.2126, 0.7152, 0.0722]) / 255
    tail = model.image(doc["textures"][region]["source"]).getchannel("R")
    tail = np.asarray(tail.resize(size, Image.Resampling.BILINEAR)) / 255
    # The new cyan albedo exceeds the old grey tail’s highlights. Keep the pulse on light strands.
    low, high = np.quantile(strands[tail > 0.5], [0.76, 0.985])
    assert high > low
    t = np.clip((strands - low) / (high - low), 0, 1)
    result = np.rint(255 * tail * t * t * (3 - 2 * t)).astype(np.uint8)
    return Image.fromarray(result).filter(ImageFilter.GaussianBlur(1.0))


for material in doc["materials"]:
    tier, _, lod = material["name"].removeprefix("Genie_").partition("_")
    stem = "Genie_A" + ("_" + lod if lod else "")
    ref = source[f"{stem}_rob_storm_elemental_{tier.lower()}"]
    colour = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    region = material["extras"]["openyamm_region_mask"]["index"]
    key = colour, region
    if key not in masks:
        mask = glow(colour, region)
        assert np.any(mask)
        name = f"storm_glow_{colour}"
        print(material["name"], mask.size, "mean glow", round(np.asarray(mask).mean() / 255, 3))
        doc["images"].append({"name": name, "mimeType": "image/png", "bufferView": 0})
        index = len(doc["images"]) - 1
        model.set_image(index, png(mask.convert("RGB")))
        masks[key] = len(doc["textures"])
        doc["textures"].append(dict(doc["textures"][colour], source=index))
    material["emissiveTexture"] = {"index": masks[key]}
    material["emissiveFactor"] = ref["emissiveFactor"]
    material["extras"]["openyamm_pulse"] = ref["extras"]["openyamm_pulse"]
model.save(sys.argv[1])
