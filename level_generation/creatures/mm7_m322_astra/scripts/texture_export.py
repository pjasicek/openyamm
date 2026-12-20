"""Split the approved preview only at UV seams. Carry positions, normals, joints and keys verbatim."""
from study import *
sys.path.insert(0,str(C/'claude_shared'))
import region_variants as rv
W=P/'work'
tex=P/'textures'
source=W/'original_s2/mm7_m322_astra.glb'
target=W/'lod0.glb'
g=Glb(source)
doc=g.json
old,=doc['meshes'][0]['primitives']
tri=g.accessor(old['indices']).astype(int).reshape(-1,3)
doc['meshes'][0]['primitives']=[]
doc.update(materials=[],textures=[],images=[])


def acc(q,typ,integer):
    if not integer:return g.append_accessor(q,typ)
    q=np.ascontiguousarray(q,dtype='<u2')
    g.bin+=bytes(-len(g.bin)%4)
    views=doc['bufferViews']
    views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=q.nbytes))
    g.bin+=q.tobytes()
    doc['accessors'].append(dict(bufferView=len(views)-1,componentType=5123,count=len(q),type=typ))
    doc['buffers'][0]['byteLength']=len(g.bin)
    return len(doc['accessors'])-1

def texture(name):
    png=(tex/(name+'.png')).read_bytes()
    g.bin+=bytes(-len(g.bin)%4)
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(png)))
    g.bin+=png
    index=len(doc['images'])
    doc['images'].append(dict(name=name,mimeType='image/png',bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=index))
    return dict(index=index)

for i,part in enumerate(('body','head')):
    a=np.load(W/f'{part}_uv.npz')
    uv=a['uv'].reshape(-1,2).copy()
    uv[:,1]=1-uv[:,1]
    rows=np.column_stack([tri[a['which']].ravel(),uv])
    unique,ids=np.unique(rows,axis=0,return_inverse=True)
    j=unique[:,0].astype(int)
    attrs=dict(TEXCOORD_0=acc(unique[:,1:],'VEC2',False))
    for k,index in old['attributes'].items():
        if k!='COLOR_0':
            attrs[k]=acc(g.accessor(index)[j],doc['accessors'][index]['type'],k=='JOINTS_0')
    doc['meshes'][0]['primitives'].append(dict(attributes=attrs,indices=acc(ids.ravel(),'SCALAR',True),material=i))
    doc['materials'].append(dict(name=part,pbrMetallicRoughness=dict(baseColorTexture=texture(part+'_basecolor'),
         metallicRoughnessTexture=texture(part+'_orm'),metallicFactor=0,roughnessFactor=1),
         normalTexture=texture(part+'_normal'),extras=dict(openyamm_specular_mask=True,openyamm_specular=1.)))
doc['buffers'][0]['byteLength']=len(g.bin)
g.write(W/'paint.glb')
rv.apply_variants(W/'paint.glb',target,tex/'ramps.json')
old,new=Glb(source),Glb(target)
assert len(new.json['images'])==8 and len(new.json['materials'])==18
assert new.json['nodes']==old.json['nodes']
assert len(new.json['meshes'])==1 and len(new.json['meshes'][0]['primitives'])==2
for i,part in enumerate(('body','head')):
    a=np.load(W/f'{part}_uv.npz')
    p=new.json['meshes'][0]['primitives'][i]
    ix=new.accessor(p['indices']).astype(int).reshape(-1,3)
    for k in ('POSITION','NORMAL','WEIGHTS_0','JOINTS_0'):
        before=old.accessor(old.json['meshes'][0]['primitives'][0]['attributes'][k])[tri[a['which']]]
        assert np.array_equal(before,new.accessor(p['attributes'][k])[ix])
    cfg=json.loads((tex/'ramps.json').read_text())
    ext='KHR_materials_variants'
    names=[v['name'] for v in new.json['extensions'][ext]['variants']]
    assert names==cfg['variants'] and len(names)==9
    for j,mapping in enumerate(p['extensions'][ext]['mappings']):
        assert mapping['variants']==[j]
        mat=new.json['materials'][mapping['material']]
        assert mat['extras']['openyamm_region_ramps']==cfg['materials'][i]['ramps'][names[j]]
    assert j==8
def actions(g):
    return [(a['name'],a['channels'],[g.accessor(s[k]).tobytes() for s in a['samplers'] for k in ('input','output')])
            for a in g.json['animations']]
assert actions(old)==actions(new)
assert np.array_equal(*[g.accessor(g.json['skins'][0]['inverseBindMatrices']) for g in (old,new)])
print('Exact corner, inverse bind and track parity',len(tri),'triangles',len(actions(new)),'clips')
