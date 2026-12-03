from pathlib import Path
import bpy,sys
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parents[2]/'tools'))
from build_actor_lods import generate
bpy.ops.wm.read_factory_settings(use_empty=True)
generate(p/'work/06_floor.glb',p/'work/09_lods.glb','M352',(.5,.25,.135),4)
