"""Rebuild the Pyre-Gog anatomy and its local motion takes from the fitted base in one Blender session."""
from pathlib import Path
import runpy
import sys

p=Path(__file__).resolve().parents[1]
root=p.parents[2]
mx=root/"anim_library/mixamo"
def stage(file,*args):
    path=p/"scripts"/file
    sys.argv=[str(path),"--",*(str(arg) for arg in args)]
    print("PYRE stage",file,flush=True)
    runpy.run_path(str(path),run_name="__main__")
clips=[("Mutant Breathing Idle","Standing"),("Mutant Walking","Walking"),("Mutant Run","Running"),
       ("Mutant Swiping","Attack"),("Standing 1H Magic Attack 01","Throw"),("Fireball","Cast"),
       ("Hit Reaction (4)","Hit"),("Mutant Dying","Death"),("Mutant Roaring","Fidget")]
stage("retarget_mixamo.py",p/"work/rig_weighted.blend",p/"work/anim_source.blend",
      *[str(mx/(file+".fbx"))+":"+role for file,role in clips])

stage("finish_motion.py")
stage("refresh_body_motion.py")
stage("review_body.py")
