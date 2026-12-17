"""Project-local entry for claude_shared/render_glb_views.py (run_creature_blender.sh accepts project scripts only).
Args after --: as render_glb_views.py: <in.glb> <out_prefix> [front_axis -y|+y] [size] [image_substring=override.png ...]"""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'render_glb_views.py'), run_name='__main__')
