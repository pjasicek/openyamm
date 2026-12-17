"""Update the shared near mask without rebuilding the rig. Re-transfer the far maps afterwards."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "rob_troll_claude/scripts"))
from glb import Glb

g = Glb(sys.argv[1])
idx, = [i for i, image in enumerate(g.doc["images"]) if image.get("name") == "mg_head_region_mask"]
for tier in "ABC":
    mat, = [m for m in g.doc["materials"] if m["name"] == "BaaDevilHead_" + tier]
    assert g.doc["textures"][mat["extras"]["openyamm_region_mask"]["index"]]["source"] == idx
g.set_image(idx, (Path(__file__).resolve().parents[1] / 'textures/mg_head_region_mask.png').read_bytes())
base, = [i for i, image in enumerate(g.doc["images"]) if image.get("name") == "mg_head_basecolor"]
g.set_image(base, (Path(__file__).resolve().parents[1] / 'textures/mg_head_basecolor.png').read_bytes())
g.save(sys.argv[2])
