from pathlib import Path
import runpy
import os
os.environ['LOD_RENDER_CULL']='1'
runpy.run_path(str(Path(__file__).resolve().parents[2]/'lod_repair_claude/scripts/lod_render.py'),run_name='__main__')
