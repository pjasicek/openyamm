"""Audit the shared staff map on each exported LOD, weighting by 3D area."""
import io,json,sys
import numpy as np
from PIL import Image
from texels import P
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb

g=Glb(P/'export/mm6_cle_staff_astra.glb')
mat=g.json['meshes'][0]['primitives'][0]['material']
base=g.json['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']
texture=g.json['textures'][base]
assert g.json['images'][texture['source']]['name']=='cle_staff_basecolor'
sampler=g.json['samplers'][texture['sampler']]
assert all(sampler.get(key,10497)==10497 for key in ('wrapS','wrapT'))
view=g.json['bufferViews'][g.json['images'][texture['source']]['bufferView']]
start=view.get('byteOffset',0)
im=np.asarray(Image.open(io.BytesIO(g.bin[start:start+view['byteLength']])))
meshes=g.json['meshes']
order=[0]+meshes[0]['extras']['openyamm_lods']
assert len(order)==4
s,t=(np.indices((32,32)).reshape(2,-1)+.5)/32
points=np.stack([1-np.sqrt(s),np.sqrt(s)*(1-t),np.sqrt(s)*t],1)
report={}
for level,k in enumerate(order):
    pr,=meshes[k]['primitives']
    assert pr['material']==mat
    idx=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    p,uv=[g.accessor(pr['attributes'][key])[idx] for key in ('POSITION','TEXCOORD_0')]
    area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    # The approved reduced UVs cross the atlas edge. Use the glTF repeat sampler.
    x,y=np.moveaxis(((points@uv%1)*len(im)).astype(int),-1,0)
    weight=np.broadcast_to(area[:,None],x.shape)
    # The wood spans -1048 to -318 mm. The shoe at the bottom is also gold.
    z=p[:,:,1]@points.T
    tags=np.where(z>.286,'head',np.where((z<-.318)&(z>-1.048),'wood','shaft'))
    for tag in ('head','shaft','wood'):
        m=tags==tag
        avg=np.average(im[y[m],x[m]],axis=0,weights=weight[m].astype(float))
        data=report.setdefault(tag,{})
        data[str(level)]={'rgb':avg.tolist()}
        error=float(100*np.max(abs(avg/data['0']['rgb']-1)))
        data[str(level)]['max_channel_pct']=error
        print(tag,level,avg.round(2),round(error,3))
        assert error<5
(P/'review/s4b/staff_means.json').write_text(json.dumps(report,indent=2)+'\n')
