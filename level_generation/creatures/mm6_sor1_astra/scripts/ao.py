"""Short-range occlusion across the two static bind subsets."""
from pathlib import Path
import bpy,sys,runpy
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
for part in ['body','head']:
    bpy.ops.import_scene.gltf(filepath=str(P/f'work/{part}.glb'))
parts=['head'] if 'head' in sys.argv else ['body','head']
for part in parts:
    size=1024 if part=='head' else 2048
    sys.argv=['blender','--',part,str(P/f'work/{part}_ao.png'),'0.032',str(size)]
    runpy.run_path(str(P.parent/'claude_shared/bake_creature_ao.py'))
