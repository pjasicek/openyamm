"""Audit motion, export the rig and record a clay contact sheet on the same UV/weight revision."""
from pathlib import Path
import runpy
import sys
p=Path(__file__).resolve().parents[1];root=p.parents[2]
common=root/"level_generation/projects/hesper_hive/tools"
for path,args in [(common/"creature_motion_check.py",[p]),(common/"creature_export.py",[p])]:
    sys.argv=[str(path),"--",str(p)]
    runpy.run_path(str(path),run_name="__main__")
path=root/"level_generation/creatures/hh_cinderling_claude/scripts/clip_sheet.py"
actions="Attack,Death,Dead,Walking,Running" if "cinderling" in p.name else "Throw,Cast,Attack,Death,Walking,Running"
sys.argv=[str(path),"--",str(p/"work/body_uv.blend"),str(p/"review/reduced_motion.png"),"three_quarter","8",actions]
runpy.run_path(str(path),run_name="__main__")
