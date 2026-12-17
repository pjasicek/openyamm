"""Clean up the two tier B wrist textures. Sample the skin and cuff on either side of the bind-pose wrist."""

import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import cKDTree

C = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(C / "rob_outlaw_claude/scripts"))
sys.path.insert(0, str(C / "claude_shared"))
from clone_fill import raster
from glb import Glb

g = Glb(sys.argv[1])
d = g.doc
assert sys.argv[3] in ("plate", "outlaw")
pw = sys.argv[3] == "plate"
name = "PlateWoman_B" if pw else "Thief_B"
names = [d["nodes"][i]["name"] for i in d["skins"][0]["joints"]]
I = np.linalg.inv(g.accessor(d["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1))
for level in (0, 2, 3):
    suffix = "" if not level else "_LOD" + str(level)
    mat = next(m for m in d["materials"] if m["name"] == name + suffix)
    p = d["meshes"][level]["primitives"][0]
    a = p["attributes"]
    J = g.accessor(a["JOINTS_0"]).astype(int)
    W = g.accessor(a["WEIGHTS_0"])
    T = g.accessor(p["indices"]).reshape(-1, 3)
    P = g.accessor(a["POSITION"])
    N = g.accessor(a["TEXCOORD_0"])
    tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    slots = [tex]
    if not pw:
        slots.append(mat["extras"]["openyamm_region_mask"]["index"])
    for slot in slots:
        idx = d["textures"][slot]["source"]
        rgb = np.array(g.image(idx).convert("RGB"))
        size = len(rgb)
        for side in ["L"] if pw else ["L", "R"]:
            arm = I[names.index("Bip01 " + side + " Forearm"), :3, 3]
            wrist = I[names.index("Bip01 " + side + " Hand"), :3, 3]
            n = (wrist - arm) / np.linalg.norm(wrist - arm)
            sel = np.array(
                [
                    name.startswith("Bip01 " + side + " ")
                    and ("Hand" in name or "Forearm" in name or "Finger" in name or "Thumb" in name)
                    for name in names
                ]
            )
            hand = (W * sel[J]).sum(1) > 0.25
            ids, xyz = raster(P, N, T, size, size, hand[T].any(1))
            v = ids >= 0
            cm = ((xyz[v] - wrist) @ n) * 100
            col = rgb[v]
            skin = (cm > (0.42 if pw else -0.6)) & (cm < 5.4)
            cuff = (cm < -1.12) & (cm > -4.0)
            if slot != tex:
                col[skin] = [255, 0, 0]
                col[cuff] = 0
            else:
                value = col.mean(1)
                for region, source, defect in [
                    (skin, (cm > 4.5) & (cm < 8), (value < (122 if pw else 72)) | (value > (180 if pw else 99))),
                    (
                        cuff,
                        (cm < -2) & (cm > -5),
                        (value > 45) if not pw else (col[:, 0].astype(int) > col[:, 2] + 30),
                    ),
                ]:
                    bad = region & defect
                    if not bad.any():
                        continue
                    donor = source & ~defect
                    assert donor.sum() >= 2
                    _, near = cKDTree(xyz[v][donor]).query(xyz[v][bad])
                    col[bad] = col[donor][near]
            changed = np.zeros_like(v)
            changed[v] = (rgb[v] != col).any(1)
            rgb[v] = col
            print(name, level, side, slot, changed.sum())
            if level == 0:
                assert changed.any()
            dist, (r, c) = nd.distance_transform_edt(~v, return_indices=True)
            pad = (dist > 0) & (dist < max(2, size // 400)) & changed[r, c]
            rgb[pad] = rgb[r[pad], c[pad]]
        out = io.BytesIO()
        Image.fromarray(rgb).save(out, format="PNG")
        g.set_image(idx, out.getvalue())
g.save(sys.argv[2])
