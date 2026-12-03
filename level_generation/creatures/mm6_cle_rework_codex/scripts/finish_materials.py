"""Generate far-LOD texture sets in the repacked layout and carry each tier onto its matching material."""
import copy
import io
from PIL import Image
from rig import *
p=P/'export/mm6_cle.glb'
g=Glb(p);d=g.json
for level,(start,size) in enumerate(((4,(800,512)),(8,(400,256))),2):
    prim=d['meshes'][level]['primitives'][0]
    prim['material']=3*(level-1)
    for mapping in prim['extensions']['KHR_materials_variants']['mappings']:
        mapping['material']+=prim['material']
    for off,source in enumerate((0,1,3,2)):
        v=d['bufferViews'][d['images'][source]['bufferView']]
        image=Image.open(io.BytesIO(g.bin[v['byteOffset']:v['byteOffset']+v['byteLength']])).convert('RGB')
        result=image.resize(size,Image.Resampling.LANCZOS)
        if source==2:
            n=np.asarray(result,dtype=float)/127.5-1
            n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-10)
            result=Image.fromarray(np.uint8(np.round((n+1)*127.5).clip(0,255)))
        saved=io.BytesIO();result.save(saved,format='PNG');g.bin+=b'\0'*(-len(g.bin)%4)
        v=d['bufferViews'][d['images'][start+off]['bufferView']];v.update(byteOffset=len(g.bin),byteLength=saved.tell())
        g.bin+=saved.getvalue()
d['buffers'][0]['byteLength']=len(g.bin)
g.write(p)

