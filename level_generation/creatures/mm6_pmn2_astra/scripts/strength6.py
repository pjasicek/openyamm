"""Apply the lead's identical 61 times to all three meshes, adding the otherwise omitted Running."""
from take6 import *
sys.path.insert(0,str(P/'review/inputs'))
import motion_strength
for path in [P/'work/before_install/mm6_pmn2.glb',P/'work/s6a/stage5/pmn2_a_lod0.glb',out/'preview.glb']:
    print(path)
    motion_strength.run(str(path),('Walking','Jog','Running','Attack','Cast','Hit','Death'))
