from pathlib import Path
import numpy as np,sys,json
P=Path(__file__).resolve().parents[1]
sys.path.append(str(P.parent/'claude_shared'))
from texture_quality import islands
from glb import Glb
g=Glb(P/'work/reduced.glb');pr=g.doc['meshes'][2]['primitives'][2]
tr=g.accessor(pr['indices']).reshape(-1,3);v=g.accessor(pr['attributes']['POSITION'])[tr]
uv=np.load(P/'work/chart2_2.npy');ids=islands(uv,v)
a=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
pct=float(100*a[np.bincount(ids)[ids]<8].sum()/a.sum())
print(f'LOD2 wing fragments {pct:.2f}%',flush=True)
sys.exit(0 if pct<4.95 and json.loads((P/'review/chart2_2.json').read_text())['use']>.55 else 1)
