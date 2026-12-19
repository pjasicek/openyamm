"""Reproject from PeasantF1 LOD0 on the new distant charts, keeping its original colour tiers."""
import sys
from light import folder, shared, Glb, source as installed
sys.path.insert(0,str(shared))
from far_maps import balance
import apply_bake
folder=folder/sys.argv[1]
source=folder/'shadow.glb'
balanced=balance(folder,source,folder/'means.json')
sys.argv=['apply_bake.py',str(source),'PeasantF1',str(balanced),str(folder/'baked.glb'),'2,3']
apply_bake.main()

# Keep even the accessor IDs and byte offsets of the accepted shadow and masks.
from build_actor_lods import write_glb
old=Glb(installed)
new=Glb(folder/'baked.glb')
doc=old.json
views=doc['bufferViews']
start=lambda i:views[i]['byteOffset']
gaps=[[start(2291),start(2303)],[start(2309),start(2315)]]
buf=bytearray(old.bin[:start(2316)])
for a,b in gaps:buf[a:b]=bytes(b-a)
def replace(i,j):
    view=new.json['bufferViews'][j].copy()
    a=view['byteOffset']
    n=view['byteLength']
    at=len(buf)
    for gap in gaps:
        if gap[0]+n<=gap[1]:
            at=gap[0]
            gap[0]+=(n+3)//4*4
            break
    view['byteOffset']=at
    views[i]=view
    buf[at:at+n]=new.bin[a:a+n]
    buf.extend(bytes(-len(buf)%4))
for mi in [1,2,3,5,6,7]:
    for pr,other in zip(doc['meshes'][mi]['primitives'],new.json['meshes'][mi]['primitives'],strict=True):
        attrs=dict(other['attributes'],indices=other['indices'])
        for key,i in dict(pr['attributes'],indices=pr['indices']).items():
            data=new.json['accessors'][attrs[key]]
            view=doc['accessors'][i]['bufferView']
            replace(view,data['bufferView'])
            doc['accessors'][i]=dict(data,bufferView=view)
for i in range(7,21):
    a,b=doc['images'][i],new.json['images'][i]
    assert a['name']==b['name']
    replace(a['bufferView'],b['bufferView'])
write_glb(folder/'pfem.glb',doc,buf)
