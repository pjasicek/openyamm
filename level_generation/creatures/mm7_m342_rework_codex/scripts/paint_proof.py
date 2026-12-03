"""Verify retained MM7 atlas texels, region ramps and the distant baked images against the rollback source."""
from common import *
from PIL import Image,ImageDraw
import io,hashlib
old=Glb(oldpath);new=Glb(P/'export/mm7_m342.glb')
assert old.j['materials']==new.j['materials']
def blob(g,i):
    v=g.j['bufferViews'][g.j['images'][i]['bufferView']];o=v.get('byteOffset',0)
    return bytes(g.bin[o:o+v['byteLength']])
out={}
for i,img in enumerate(old.j['images']):
    src,dst=blob(old,i),blob(new,i)
    if i>=4:
        assert src==dst;out[img['name']]=dict(identical_encoded_bytes=True);continue
    a,b=(np.asarray(Image.open(io.BytesIO(s))) for s in (src,dst))
    mask=Image.new('1',(a.shape[1],a.shape[0]));draw=ImageDraw.Draw(mask)
    for lod in (0,1):
        p=old.prim(lod,0);hand=hands(p['POSITION'],p['idx'])
        for face in p['TEXCOORD_0'][p['idx'][~hand[p['idx'][:,0]]]]:
            draw.polygon([tuple(x) for x in face*[a.shape[1],a.shape[0]]],fill=1)
    different=np.any(a!=b,axis=-1) if a.ndim==3 else a!=b
    body=int((np.asarray(mask)&different).sum());out[img['name']]=dict(changed_pixels=int(different.sum()),changed_original_nonhand_pixels=body)
    assert body==0,(img['name'],body)
(P/'review/gates/paint_proof.json').write_text(json.dumps(out,indent=2))
