from pathlib import Path
import runpy,sys
p=Path(__file__).resolve().parents[1]
for stage,args in [("finish_motion.py",[]),("body_uv.py",["work/anim_final.blend","work/body_uv.blend","export/body_upload.glb"])]:
 path=p/"scripts"/stage;sys.argv=[str(path),"--",*args];runpy.run_path(str(path),run_name="__main__")
