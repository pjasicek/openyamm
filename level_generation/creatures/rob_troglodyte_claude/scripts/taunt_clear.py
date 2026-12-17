"""Turn the upper arm briefly when the claw passes the thigh or torso."""

import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared/floor"))
from glb_pose import Glb, Model

g = Glb(sys.argv[1])
m = Model(g)
arm = next(i for i, n in enumerate(g.json["nodes"]) if n.get("name") == "Bip02 R UpperArm")
for c, at, width, deg, axis in [
    ("Taunt", 0.19, 0.17, 5.0, [0.0, 0.0, -1.0]),
    ("Hit", 1.23, 0.22, 2.7, [0.0, 0.0, -1.0]),
    ("AttackMelee2", 0.21, 0.2, 19.0, [0.0, -0.707, -0.707]),
]:
    (a,) = [a for a in g.json["animations"] if a["name"] == c]
    (sam,) = [
        a["samplers"][ch["sampler"]] for ch in a["channels"] if ch["target"] == {"node": arm, "path": "rotation"}
    ]
    t = g.accessor(sam["input"]).ravel()
    q = g.accessor(sam["output"]).copy()

    for i, sec in enumerate(t):
        z = abs((sec - at) / width)
        if z >= 1:
            continue
        W = m.world(m.sample(c, sec))
        rot = Rotation.from_rotvec(W[arm][:3, :3].T @ axis * np.radians(deg) * (1 - z * z * (3 - 2 * z)))
        q[i] = (Rotation.from_quat(q[i]) * rot).as_quat()
    assert np.array_equal(q[[0, -1]], g.accessor(sam["output"])[[0, -1]])
    sam["output"] = g.append_accessor(q, "VEC4")
g.write(sys.argv[2])
