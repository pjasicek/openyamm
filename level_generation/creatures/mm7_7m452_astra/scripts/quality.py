"""Run texture_quality on each proposed atlas before locking, and again on delivery."""
import numpy as np
from pathlib import Path
import texture_quality as quality
import json,struct,io,sys
from PIL import Image
P=Path(__file__).resolve().parents[1]
O=P/'review/stop_b'
def test(name):
    a=np.load(P/f'work/{name}_uv.npz')
    uv,pos=a['uv'].copy(),a['pos']
    uv[:,:,1]=1-uv[:,:,1]
    n=uv.size//2
    image=io.BytesIO()
    Image.new('RGB',(int(a['size']),)*2).save(image,format='PNG')
    chunks=[pos.astype('f4').tobytes(),uv.astype('f4').tobytes(),np.arange(n,dtype='u4').tobytes(),image.getvalue()]
    accessors=[dict(count=n,type=t,bufferView=i,componentType=c) for i,(t,c) in enumerate([('VEC3',5126),('VEC2',5126),('SCALAR',5125)])]
    views=[dict(buffer=0,byteOffset=sum(map(len,chunks[:i])),byteLength=len(q)) for i,q in enumerate(chunks)]
    mat=dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0)))
    prim=dict(attributes=dict(POSITION=0,TEXCOORD_0=1),indices=2,material=0)
    doc=dict(asset=dict(version='2.0'),accessors=accessors,bufferViews=views,buffers=[dict(byteLength=sum(map(len,chunks)))],
             materials=[mat],textures=[dict(source=0)],images=[dict(mimeType="image/png",bufferView=3)],meshes=[dict(name=name,primitives=[prim])])
    js=json.dumps(doc).encode()
    js+=b' '*(-len(js)%4)
    buf=b''.join(chunks)
    buf+=b'\0'*(-len(buf)%4)
    path=P/'work/tmp/probe.glb'
    path.write_bytes(struct.pack('<III',0x46546C67,2,28+len(js)+len(buf))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(buf),0x004E4942)+buf)
    return quality.measure(path,O/name)['materials'][0]
if 'final' in sys.argv:
    records=sum([quality.measure(P/'ready'/f'mm7_7m452{suffix}.glb')['materials'] for suffix in ('','_billhook_astra')],[])
    dest='quality'
else:
    records=[test(m) for m in ['head','body','bill']]
    dest='layout'
print(*records,sep='\n')
(O/f'checks/{dest}.json').write_text(json.dumps(records,indent=2))
primary=[a for a in records if '_LOD' not in a['material']]
assert len(primary)==3
for a in primary:
    assert a['atlas_pct']>=65 and a['spread']<=1.30 and a['fragment_surface_pct']<=3 and a['stretch_p90']<=1.50,a
