"""Also inspect all colour levels with the normal closed-shell winding rule, including double-sided paint."""
from common import *
sys.path.insert(0,str(ROOT/'level_generation/decorations/mm8_3d/animated/scripts'))
import check_winding
read=check_winding.read_glb
for k in range(4):
    def level(path):
        doc,data=read(path)
        doc['meshes']=[doc['meshes'][k]]
        for mat in doc['materials']: mat['doubleSided']=False
        return doc,data
    check_winding.read_glb=level
    for p in (BASE,OUT):
        print('LOD',k,p.name,'baseline' if p==BASE else 'candidate')
        n=check_winding.check(p)
        if p==BASE: base=n
        else: assert n==base
