from checks.texture_quality import report
from pathlib import Path
import numpy as np
import hashlib,sys
P=Path(__file__).resolve().parents[1]
folder=P/'work/uv'
frozen=[]
for q in ['Body','Head','Bow']:
    file=folder/(q+'.npz')
    if not file.exists() and 'freeze' not in sys.argv:continue
    d=np.load(file)
    gathered={0:dict(name=q,size=(1024,1024),pos=[d['v']],uv=[d['uv'].astype(float)],bone=[])}
    result=report(gathered,q,None if 'freeze' in sys.argv else str(P/'review/b'/q))
    print(result)
    if 'freeze' in sys.argv:
        m=result['materials'][0]
        assert m['atlas_pct']>=65 and m['spread']<=1.30 and m['stretch_p90']<=1.50 and m['fragment_surface_pct']<=3
        assert np.min(np.abs(np.linalg.det(d['uv'][:,1:]-d['uv'][:,:1])))>0
        import json
        assert not json.loads((folder/(q+'.json')).read_text())['fallbacks']
    frozen.append(hashlib.sha256(file.read_bytes()).hexdigest()+'  '+file.name)
if 'freeze' in sys.argv:
    with (folder/'FROZEN').open('x') as f:print(*frozen,sep='\n',file=f)
