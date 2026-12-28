"""Lift frozen per-corner UVs onto the approved triangles. Verify with a blank texture before painting."""
from export import *
import io
from PIL import Image
T=P/'textures'
B=P/'review/stop_b'
U=W/'frozen'
order=['body','head']
for folder in [T,B]:folder.mkdir(exist_ok=True)
def image_data(g,name,raw):
    g.B.extend(bytes(-len(g.B)%4))
    t=len(g.d['images'])
    g.d['images'].append(dict(name=name,mimeType='image/png',bufferView=len(g.d['bufferViews'])))
    g.d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(raw)))
    g.B.extend(raw)
    g.d['textures'].append(dict(source=t))
    return t
def geometry(g,tri,uv=None,norm=n,xyz=v):
    key=tri.ravel()
    if uv is None:
        idx,inv=np.unique(key,return_inverse=True)
    else:
        _,take,inv=np.unique(np.c_[key,uv.reshape(-1,2).round(7)],axis=0,return_index=True,return_inverse=True)
        idx=key[take]
    attrs=dict(POSITION=g.add(xyz[idx],'VEC3',mm=True),JOINTS_0=g.add(j[idx],'VEC4',5123),WEIGHTS_0=g.add(w[idx],'VEC4'))
    if uv is not None:
        attrs.update(NORMAL=g.add(norm[idx],'VEC3'),TEXCOORD_0=g.add(uv.reshape(-1,2)[take],'VEC2'))
    assert np.array_equal(idx[inv.ravel()],key)
    return dict(attributes=attrs,indices=g.add(inv.ravel(),'SCALAR',5123)),idx
def frozen(name):
    q=np.load(U/(name+'.npz'))
    tri=q['f']
    assert np.array_equal(f[q['fid']],tri)
    fixed=tags[tri]!='beard'
    if name=='body':
        # The right fingers and rolled trims moved on the very same corner layout.
        fixed=~(np.char.startswith(tags[tri],'Rdigit')|np.isin(tags[tri],['edge','Rcuff','Lcuff','Rpalm']))
        palm=tags[tri]=='Rpalm'
        assert np.linalg.norm((v[tri]-q['xyz'])[palm],axis=1).max()<.0005
    assert np.allclose(v[tri][fixed],q['xyz'][fixed],atol=1e-8)
    return tri,q['uv']
if __name__=='__main__':
    from texture_quality import measure
    from PIL import Image
    results=[]
    for name in order:
        g=Glb(model)
        g.d.update(images=[],textures=[])
        s=io.BytesIO()
        Image.new('RGB',(1024,1024)).save(s,format='PNG')
        image_data(g,name,s.getvalue())
        p,idx=geometry(g,*frozen(name))
        g.d['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0)))]
        g.d['meshes'][0]['primitives']=[dict(p,material=0)]
        out=W/'tmp/layout.glb'
        g.write(out)
        rec=measure(out,heatmap=str(B/name))['materials'][0]
        results.append(rec)
        print(rec)
    (B/'uv.json').write_text(json.dumps(results,indent=2))
