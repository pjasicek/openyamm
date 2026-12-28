"""Texel density per texture set, area-weighted, level 0: density.py <glb ...>. Measured from the finished GLB, so it is the same number for every model."""
import sys,json,numpy as np
from pathlib import Path
from glblib import Glb
from texture_quality import weighted_percentile as wp
for f in sys.argv[1:]:
    g=Glb(Path(f)); D={}
    for p in g.d['meshes'][0]['primitives']:
        m=g.d['materials'][p['material']]; t=m.get('pbrMetallicRoughness',{}).get('baseColorTexture')
        if not t: continue
        q=g.d['textures'][t['index']]; i=g.d['images'][q.get('source',q.get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]; b=g.d['bufferViews'][i['bufferView']]; o=b.get('byteOffset',0)
        import io; from PIL import Image; w=Image.open(io.BytesIO(bytes(g.B[o:o+b['byteLength']]))).size[0]
        F=g.acc(p['indices']).reshape(-1,3).astype(int); x=g.acc(p['attributes']['POSITION']).astype(float)[F]; u=g.acc(p['attributes']['TEXCOORD_0']).astype(float)[F]
        D.setdefault((i.get('name',''),w),[]).append((x,u))
    for (n,w),L in D.items():
        x,u=(np.concatenate([l[k] for l in L]) for k in (0,1)); A=np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=1)/2; e=u[:,1]-u[:,0]; h=u[:,2]-u[:,0]; d=np.sqrt(np.abs(e[:,0]*h[:,1]-e[:,1]*h[:,0])/2/np.maximum(A,1e-12))*w
        print(f'{Path(f).name:28s} {n:34s} {w:5d} px  triangles {len(x):6d}  px/m p10 {wp(d,A,10):6.0f}  p50 {wp(d,A,50):6.0f}  p90 {wp(d,A,90):6.0f}')
