"""Copies the Fallen Angel's LOD scripts into another L5 project with its rig, token and node name (one-off helper,
kept for the record). Usage: port_lod_scripts.py <project dir> <token> <node> <sole y> <elbow joints, comma or ->"""
import re
import sys
from pathlib import Path

proj, token, node, sole, elbows = sys.argv[1:6]
proj = Path(proj)
src = Path(__file__).resolve().parents[2] / 'rob_fallen_angel_claude' / 'scripts'
name = proj.name
ej = () if elbows == '-' else tuple(elbows.split(','))
for f in ('build_lods_seam.py', 'lod1_seam_loop.sh', 'shrink_shadow_lods.py', 'ladder_step.py', 'lod1_escape_points.py',
          'shadow_feet.py'):
    t = (src / f).read_text()
    t = t.replace('rob_fallen_angel_claude', name)
    t = t.replace('2b4897b03dec49d4a1909dbc519ef79a', token)
    t = re.sub(r"else 'M150'", f"else '{node}'", t)
    t = t.replace('"$src" "$out" M150 ', f'"$src" "$out" {node} ')
    if f == 'build_lods_seam.py':
        t = re.sub(r"ELBOW_JOINTS = \(.*?\)(.*)", f"ELBOW_JOINTS = {ej!r}   # {name} rig", t)
        t = re.sub(r"SOLE, ELBOW = [0-9.]+, ", f"SOLE, ELBOW = {sole}, ", t)
    (proj / 'scripts' / f).write_text(t)
    print('PORTED', f)
