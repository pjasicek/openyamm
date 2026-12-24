"""eye_shot.py <blend> <head png> <body png>: calls shot.py with the camera level with the eyes (EYEZ read from the eye balls or body_joints of the blend)."""
import bpy,sys
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); z=bpy.context.scene.get('eyez',None)
f=Path(__file__).with_name('shot.py')
for out,kw in ((a[1],f'views=front,tqr,right size=.30 at=0,-.06,{z:.4f} res=800'),(a[2],'views=front,back,left size=1.92 at=0,0,.90 res=900')):
    sys.argv=['x','--',a[0],out,*kw.split()]; exec(compile(f.read_text(),str(f),'exec'),{'__file__':str(f),'__name__':'__main__'})
