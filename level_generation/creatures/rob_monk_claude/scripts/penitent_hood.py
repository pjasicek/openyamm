"""Make the Penitent head set from A's face and cloth maps, B's own blue and gold hood design."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rise_of_baa" / "scripts"))
import l6_headlib as HL
from l6_head_split import dump_pieces

head = HL.Head("monk")
textures = head.P / "textures"
tri, _ = head.raster(1024)
covered = tri >= 0
pieces = dump_pieces(head.dump)[head.src]
assert set(np.unique(pieces)) == {7, 8, 9, 10, 13}
inside = covered & (pieces[tri] != 7)


def read_map(name):
    return np.array(Image.open(textures / name).convert("RGB"))


def write_map(name, image):
    padded = head.texlib.pad(image.astype(np.float32), covered)
    Image.fromarray(padded.round().clip(0, 255).astype(np.uint8)).save(textures / f"rob_head_b_{name}.png")


# Preserve the piping painted for B by mapping its colour through the hood's own triangles.
hood = head.carry(read_map("rob_b_raw_graded.png").astype(np.float32), 1024)
face = read_map("rob_head_a_final_basecolor.png")[inside] @ HL.LUMA
hood[inside] = 2 + np.outer(face / 255, [10, 9, 10])
write_map("raw_graded", hood)

# Tangent-space detail belongs to A's head atlas. Suppress specular highlights inside the dark hood.
normal = read_map("rob_head_a_final_normal.png")
orm = read_map("rob_head_a_final_metal_rough.png")
normal[inside] = [128, 128, 255]
orm[inside] = [4, 255, 0]
write_map("normal_1k", normal)
write_map("metal_rough_1k", orm)
print("Penitent face and backdrop pixels", inside.sum())
