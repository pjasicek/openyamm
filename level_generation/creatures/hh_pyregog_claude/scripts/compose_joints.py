"""Compose the Pyre-Gog source-frame rig from the painted reference and the registered auto-rig.

The elbows, wrists, hips and heels of the fitted rig match the corresponding limb volumes
in the front, side and top projections. Its human upright neck sits behind the entire skull.
The massive projecting jaw hinges immediately behind the horns, in front of the pauldrons.
"""
import json
from pathlib import Path

project = Path(__file__).resolve().parents[1]
joints = json.loads((project / "work/meshy_joints.json").read_text())["joints"]
joints["Spine2"] = [-0.025, 0.055, 1.158]
joints["Neck"] = [-0.024, -0.124, 1.310]
joints["Head"] = [-0.022, -0.293, 1.290]
result = {"height_m": 1.75, "joints": joints,
          "report": {"neck": "Forward skull hinge at horn roots from side and top views"}}
(project / "work/joints_final.json").write_text(json.dumps(result, indent=2) + "\n")
