import sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
R=Path('/home/pjasicek/github/OpenYAMM/anim_library/rigs')
for r in sys.argv[1:]:
    g=GLTF2().load(str(R/(r+'.glb'))); N=g.nodes; js=g.skins[0].joints; par={c:i for i,n in enumerate(N) for c in n.children or []}
    print('==',r,len(js),[a.name for a in g.animations]); d=lambda j:0 if par.get(j) not in js else 1+d(par[j])
    for j in js: print(' '*d(j)+N[j].name,end=' | ')
    print()
