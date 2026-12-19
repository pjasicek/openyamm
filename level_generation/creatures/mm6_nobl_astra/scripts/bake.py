from pathlib import Path
import bpy,sys,runpy
P=Path(__file__).resolve().parents[1]
W=P/'work'
sys.dont_write_bytecode=True
bpy.ops.wm.open_mainfile(filepath=str(W/'uv.blend'))
for part,reach in [('body',.047),('head',.019),('sword',.01)]:
    if (W/f'{part}_ao.png').exists():continue
    sys.argv=['blender','--',part,str(W/f'{part}_ao.png'),str(reach),'1024']
    runpy.run_path(str(P.parent/'claude_shared/bake_creature_ao.py'))
