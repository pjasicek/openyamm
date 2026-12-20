"""Invoke the shared Workbench switch renderer in the leased project Blender session."""
from pathlib import Path
import runpy,sys
p=Path(__file__).resolve().parents[1]
sys.argv.extend(['--',str(p/'work/switch'),'mm7_m322_astra'])
runpy.run_path(str(p.parent/'lod_repair_claude/scripts/lod_render.py'),run_name='__main__')
