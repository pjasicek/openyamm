"""Install new skinned surfaces and PBR images in the proven PeasantFemale animation document."""
from surface import *
import json
import io
from PIL import Image

def build(clay=False):
    a=np.load(P/'work/assembled.npz')
    uv=a['headuv'] if clay else np.load(P/'work/assembled-layout.npz')['uv']
    t=a['t']
    g=Glb(P/'work/mm6_pfem_before.glb')
    from finish_fit import finish,hair_lining
    v,joints,weights=finish(a,g)
    v,t,uv,head,joints,weights=hair_lining(a,v,t,uv,a['head'],joints,weights)
    n=normals(v,t)
    body_mapping=g.j['meshes'][0]['primitives'][0]['extensions']
    g.j['meshes']=[{'name':'PeasantF1','primitives':[]}]
    for region,material in [(False,1),(True,0)]:
        sel=head==region
        pr=primitive(g,v,t[sel],uv[sel],n,material,joints,weights)
        if not region:pr['extensions']=body_mapping
        g.j['meshes'][0]['primitives'].append(pr)
    g.j['textures']=g.j['textures'][:7];g.j['images']=g.j['images'][:7]
    g.j['materials']=g.j['materials'][:4]
    names=['body','body-orm','body-normal','head','head-orm','head-normal','garment-mask']
    for i,name in enumerate(names):
        if clay:
            b=io.BytesIO()
            color=([175,166,146] if i in (0,3) else [128,128,255] if i in (2,5) else [0,220,0])
            Image.new('RGB',(2,2),tuple(color)).save(b,'PNG');data=b.getvalue()
        else:
            data=(P/f'work/textures/{name}.png').read_bytes()
        g.bin.extend(b'\0'*(-len(g.bin)%4));o=len(g.bin);g.bin.extend(data)
        g.j['bufferViews'].append({'buffer':0,'byteOffset':o,'byteLength':len(data)})
        g.j['images'][i]={'name':'pfem_'+name,'mimeType':'image/png','bufferView':len(g.j['bufferViews'])-1}
    if not clay:
        rng=json.loads((P/'work/textures/range.json').read_text())
        for mat in g.j['materials'][1:]:
            mat['extras']['openyamm_region_ramps'][0]['range']=rng
    g.compact();g.save(P/'work'/('clay.glb' if clay else 'near.glb'))
    return g
if __name__=='__main__':build('--clay' in sys.argv)
