"""Bake on the two static UV subsets. Each receives occlusion from both."""
import bpy,sys,runpy
from pathlib import Path
P=Path(__file__).resolve().parents[1]
parts=sys.argv[sys.argv.index('--')+1:] or ['head','body']
for part in parts:
    assert part in ('head','body')
    n=1024
    bpy.ops.wm.open_mainfile(filepath=str(P/'work/bake.blend'))
    for ob in bpy.context.scene.objects:ob.location=(0,0,0)
    sys.argv=['blender','--',part,str(P/f'work/{part}_ao.png'),'0.028',str(n)]
    runpy.run_path(str(P.parent/'claude_shared/bake_creature_ao.py'))
