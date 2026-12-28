from fk import G
from pathlib import Path
import numpy as np, json
P=Path(__file__).resolve().parents[1]
for key,(src,*clips) in json.loads((P/'work/sources.json').read_text()).items():
    root=P.parents[2]/'anim_library'
    g=G('',(root if key=='r' else root/'rigs')/f'{src}.glb')
    for index,c in enumerate(clips):
        t,W=g.world(c)
        print(key,index,len(t),t[-1])
        assert len(t)>1 and t[-1]>0 and W
    if key=='r':
        # The local axe set faces +Y after glTF conversion. Rotate it to face -Y.
        def axes(w):
            q={('Bip01 '+n[2:].replace('_',' ')):np.diag([-1,1,-1,1])@m for n,m in w.items() if n.startswith('B_')}
            return q
        np.savez(P/'work/r.npz',**{'0:'+n:v for n,v in dict(axes(W),t=t).items()})
        continue
    np.savez(P/'work'/f'{key}.npz',**{f'{i}:{n}':v for i,c in enumerate(clips) for t,m in [g.world(c)] for n,v in dict(m,t=t).items() if n})

