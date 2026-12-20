"""Run the shared Blender inspection through the isolated project launcher."""
import runpy,sys
from pathlib import Path
p=Path(__file__).resolve().parents[1]
script=p.parent/'claude_shared/look_check.py'
sys.argv=[str(script),'--',str(p/'export/mm7_m322_astra.glb'),str(p/'review/s2/look.png'),
          '--size','392','--cols','3','--turns=0,0;45,0;-45,0;0,25;45,25;-45,25;0,-25;45,-25;-45,-25']
runpy.run_path(str(script),run_name='__main__')
