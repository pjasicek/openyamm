"""Clear the closed left hand from the skirt without moving the laid-out pose."""

import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "claude_shared/floor"))
from glb_pose import Glb, Model

g = Glb(sys.argv[1])
m = Model(g)
names = [n.get("name") for n in g.json["nodes"]]
arm = names.index("Bip01 L UpperArm")
for anim in g.json["animations"]:
    c = anim["name"]
    (sam,) = [
        anim["samplers"][ch["sampler"]]
        for ch in anim["channels"]
        if ch["target"]["node"] == arm and ch["target"]["path"] == "rotation"
    ]
    t = g.accessor(sam["input"]).ravel()
    q = g.accessor(sam["output"])
    if c == "Dead":
        continue
    angle = 4.5
    if not c in ("Standing", "Fidget", "Walking", "Running"):
        if sys.argv[3] == "c":
            continue
        phase = np.minimum(t, (t[-1] - t) if c != "Death" else t)
        z = np.clip(phase / 0.20, 0.0, 1.0)
        angle = angle * (1 - z * z * (3 - 2 * z))
    axes = []
    for sec in t:
        W = m.world(m.sample(c, sec))
        axes.append(W[arm][:3, :3].T @ np.array([0, 0, -1.0]))
    rot = Rotation.from_rotvec(np.array(axes) * np.radians(angle).reshape(-1, 1))
    sam["output"] = g.append_accessor((Rotation.from_quat(q) * rot).as_quat(), "VEC4")
assert sys.argv[3] in ("a", "c")
g.write(sys.argv[2])
