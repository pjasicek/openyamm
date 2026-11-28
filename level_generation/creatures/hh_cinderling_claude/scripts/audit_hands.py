"""Measure the seated rig's limb changes and end-to-end joint motion."""
from pathlib import Path
import runpy,sys
p=Path(__file__).resolve().parents[1]
common=p.parents[2]/"level_generation/projects/hesper_hive/tools"
audit=common/"creature_motion_check.py"
sys.argv=[str(audit),"--",str(p)];runpy.run_path(str(audit),run_name="__main__")
source=p.parent/"hh_pyregog_claude/scripts/jerk_probe.py"
import bpy
actions=[name for name in ("Standing","Walking","Running","Attack","Throw","Cast","Hit","Death","Dead","Fidget") if name in bpy.data.actions]
sys.argv=[str(source),"--",str(p/"work/body_uv.blend"),*actions];runpy.run_path(str(source),run_name="__main__")
