"""Forearm sweep: print each GLB's skin joints whose names look like arm, forearm, hand or wrist joints.
Usage: arm_joints.py <glb> [<glb> ...]"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

pat = re.compile(r'arm|hand|wrist|elbow|palm', re.I)
for path in sys.argv[1:]:
    doc = Glb(path).doc
    names = [n.get('name', '') for n in doc['nodes']]
    j = [names[i] for i in doc['skins'][0]['joints']] if doc.get('skins') else []
    print(Path(path).name, [n for n in j if pat.search(n) and not re.search(r'finger|thumb|twist', n, re.I)])
