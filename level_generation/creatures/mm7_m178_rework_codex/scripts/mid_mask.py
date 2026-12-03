"""Rebuild the mid-distance RGBA data texture with four independent scalar channels."""
from common import *
from PIL import Image
from scipy.ndimage import maximum_filter
from merge_head_material import compact
import io
g=Glb(Path(sys.argv[1]));old=Glb(BODY)
def index(g,l):
    m=g.json['materials'][g.json['meshes'][l]['primitives'][0]['material']]
    return g.json['textures'][m['extras']['openyamm_region_mask']['index']]['source']
def get(g,i):
    v=g.json['bufferViews'][g.json['images'][i]['bufferView']];return bytes(g.bin[v['byteOffset']:v['byteOffset']+v['byteLength']])
im=Image.open(io.BytesIO(get(old,index(old,0)))).convert('RGBA')
planes=[ch.resize((1040,512),Image.Resampling.LANCZOS) for ch in im.split()];a=np.array(Image.merge('RGBA',planes))
classes=[np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{t}material_classes.png')) for t in ('','head_')]
cl=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
cl=np.asarray(Image.fromarray(cl).resize((1040,512),Image.Resampling.NEAREST))
protected=maximum_filter(np.isin(cl,[4,5,6]),size=3);a[protected,:2]=0
assert np.mean(a[:,:,0]>200)>.15 and np.max(a[:,:,1])==255 and np.mean(a[:,:,1]>150)>.006 and np.max(a[:,:,3])==0
b=io.BytesIO();Image.fromarray(a).save(b,format='PNG');data=b.getvalue();i=index(g,1)
g.bin+=b'\0'*(-len(g.bin)%4);g.json['images'][i]['bufferView']=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
g.json,g.bin=compact(g.json,g.bin);p=Path(sys.argv[2]);tmp=p.with_suffix('.tmp');g.write(tmp);tmp.replace(p)
prior=Glb(Path(sys.argv[1]));out=Glb(p)
assert all(np.array_equal(out.accessor(k),prior.accessor(k)) for k in range(len(out.json['accessors'])))
for k in ('animations','skins','materials','meshes','nodes'):assert out.json[k]==prior.json[k]
assert [k for k in range(len(out.json['images'])) if get(out,k)!=get(prior,k)] in ([i],[])
save(ROOT/'review/final-material-receipt.json',dict(input=sha(Path(sys.argv[1])),output=sha(p),only_image=index(out,1),geometry_animation_accessors=len(out.json['accessors']),mid_hide_high=int((a[:,:,0]>200).sum()),mid_plates_high=int((a[:,:,1]>150).sum()),protected=int(protected.sum())))
