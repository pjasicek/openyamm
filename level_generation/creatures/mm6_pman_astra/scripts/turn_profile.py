"""Additional angle on the two turns. Stand in front of the chest and look up under the jaw."""
from pathlib import Path
import bpy, runpy, sys
from mathutils import Vector

p=Path(__file__).resolve().parents[1]
script=p.parent/'claude_shared/look_check.py'
@bpy.app.handlers.persistent
def from_chest(scene):
    camera=scene.camera
    target=Vector((0,-.038,1.533))
    camera.location=target+Vector((0,-.702,-.067))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    scene.objects['Sun'].rotation_euler=Vector((-.38,1,-.58)).to_track_quat('-Z','Y').to_euler()

bpy.app.handlers.render_init.append(from_chest)
sys.argv=[str(script),'--',str(p/'export/mm6_pman_astra.glb'),str(p/'review/look/profiles.png'),
          '--turns','60,0;-60,0','--cols','2','--size','760']
try:
    runpy.run_path(str(script),run_name='__main__')
finally:
    bpy.app.handlers.render_init.remove(from_chest)
