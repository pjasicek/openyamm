"""Light review copy. Reuse the LOD0 viewer, changing only motion and attaching the original staff."""
import io
from transfer6 import *
import candidate
folder=P/'work/s6a/stage5'
g=Glb(folder/'pmn2_a_lod0.glb')
staffglb=Glb(folder/'ash_lod0.glb')
j=g.json
assert [o['name'] for o in j['nodes'][:-1]]==keys
def replace(i,a):
    acc=j['accessors'][i]
    v=j['bufferViews'][acc['bufferView']]
    b=np.asarray(a,dtype='<f4').tobytes()
    assert len(b)==v['byteLength'] and not acc.get('byteOffset')
    off=v['byteOffset']
    g.bin[off:off+len(b)]=b
    acc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
poses={}
for clip in j['animations']:
    k=clip['name']
    if k not in ('Standing','Fidget'):
        data=np.load(w/(k+'_pose.npz'))
        X=data['X']/1000
        R=data['R']@axes@trans(rest['basis'])
    else:X,R=rest[k+'X'],rest[k+'R']
    poses[k+'X']=X;poses[k+'R']=R
    if k in ('Standing','Fidget'):continue
    for ch in clip['channels']:
        a=clip['samplers'][ch['sampler']]
        n=ch['target']['node']
        pos,m=candidate.local(X,R,n)
        val=pos if ch['target']['path']=='translation' else candidate.quat(m)
        replace(a['output'],val)
np.savez(w/'motion.npz',**poses)
# A rigid child keeps the socket and staff transform exactly as in the split actor.
pole=staffglb.json
offsets={k:len(j[k]) for k in ['bufferViews','accessors','textures','images','materials']}
for view in pole['bufferViews']:view['byteOffset']=view.get('byteOffset',0)+len(g.bin)
for acc in pole['accessors']:acc['bufferView']+=offsets['bufferViews']
for img in pole['images']:img['bufferView']+=offsets['bufferViews']
for tex in pole['textures']:tex['source']+=offsets['images']
for mat in pole['materials']:
    mat.pop('extras',None)
    for field in [mat,*[mat['pbrMetallicRoughness']]]:
        for key,val in field.items():
            if key.endswith('Texture'):val['index']+=offsets['textures']
for prim in pole['meshes'][0]['primitives']:
    for tag in prim['attributes']:prim['attributes'][tag]+=offsets['accessors']
    prim['indices']+=offsets['accessors']
    prim['material']+=offsets['materials']
for name in offsets:j[name].extend(pole[name])
j['nodes'][staff]['mesh']=len(j['meshes'])
j['meshes'].extend(pole['meshes'])
g.bin+=staffglb.bin
# Keep full geometry. Limit texture resolution only on this light review copy.
packed=bytearray()
images={o['bufferView']:o for o in j['images']}
for index,v in enumerate(j['bufferViews']):
    start=v.get('byteOffset',0)
    buf=g.bin[start:start+v['byteLength']]
    if index in images:
        im=Image.open(io.BytesIO(buf))
        im.thumbnail((768,768),Image.Resampling.LANCZOS)
        stream=io.BytesIO()
        im.save(stream,'PNG')
        buf=stream.getvalue()
    packed+=bytes(-len(packed)%4)
    v.update(byteOffset=len(packed),byteLength=len(buf))
    packed+=buf
j['buffers'][0]['byteLength']=len(packed)
g.bin=packed
g.write(out/'preview.glb')
m=Model(Glb(out/'preview.glb'))
print(len(packed),m.clips)
assert len(m.primitives)==3
for k in roles:
    x=poses[k+'X']
    track=m.clip_times(k)
    assert len(x)==len(track)
    err=max(np.max(abs(m.world(m.sample(k,t))[:len(keys),:3,3]@C.T-x[i])) for i,t in enumerate(track))
    print(k,len(track),'joints mm',err*1000)
    assert err<.00001
