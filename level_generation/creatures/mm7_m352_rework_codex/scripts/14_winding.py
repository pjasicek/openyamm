"""Also inspect the source's double-sided color geometry with the ordinary closed-component winding test."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parents[1]/'decorations/mm8_3d/animated/scripts'))
import check_winding
read=check_winding.read_glb
def lod_zero(path):
    doc,data=read(path)
    for material in doc['materials']:
        material['doubleSided']=False
    doc['meshes']=[doc['meshes'][0]]
    return doc,data
check_winding.read_glb=lod_zero
for path in [P/'work/before_rework/mm7_m352.glb',P/'export/mm7_m352.glb']:
    print(path)
    assert check_winding.check(path)==0
