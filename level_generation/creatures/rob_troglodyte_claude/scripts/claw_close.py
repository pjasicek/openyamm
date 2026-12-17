"""Bring the two splayed outer claws parallel to the centre one around the prop."""

import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared/floor"))
from glb_pose import Glb, Model

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get("name") for n in g.json["nodes"]]
palm = names.index("Bip02 R Hand")
roots = [names.index("Bip02 R Finger" + d) for d in "123"]
world = m.world(m.sample("Standing", 0))
axis = world[palm, :3, :3].T @ (world[roots, :3, 3].mean(0) - world[palm, :3, 3])
axis /= np.linalg.norm(axis)
for j, angle in zip(roots[::2], [-30, 34]):
    assert m.parent[j] == palm
    offset = Rotation.from_rotvec(axis * np.radians(angle))
    for anim in g.json["animations"]:
        (sam,) = [
            anim["samplers"][ch["sampler"]]
            for ch in anim["channels"]
            if ch["target"] == {"node": j, "path": "rotation"}
        ]
        q = g.accessor(sam["output"])
        sam["output"] = g.append_accessor((offset * Rotation.from_quat(q)).as_quat(), "VEC4")
g.write(sys.argv[2])
