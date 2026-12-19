"""Replace only arm animation samples in the pinned Stage 4b pair."""
from motion5 import *
from collections import Counter
import hashlib
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
out=P/'review/s5'
pinned=json.loads((P/'creature_3d_progress.json').read_text())['stage4b']['sha256']
def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()

def assess(old,new):
    a,b=Glb(old),Glb(new)
    for k in ('nodes','skins','materials','meshes','images','textures','extensions'):
        assert a.json.get(k)==b.json.get(k),k
    outputs={a.json['accessors'][s['output']]['bufferView'] for clip in a.json.get('animations',[]) for s in clip['samplers']}
    for i,v in enumerate(a.json['bufferViews']):
        if i in outputs:continue
        assert v==b.json['bufferViews'][i]
        k=v.get('byteOffset',0)
        assert a.bin[k:k+v['byteLength']]==b.bin[k:k+v['byteLength']]
    return len(a.json['images'])

path=P/'export/mm6_cle.glb'
staff=P/'export/mm6_cle_staff_astra.glb'
for file in (path,staff):
    assert digest(folder/file.name)==pinned['export/'+file.name]
assert digest(staff)==digest(folder/staff.name)
g=Glb(folder/path.name)
model=Model(g)
nodes=[n.get('name') for n in g.json['nodes']]
rest=model.world({})[[nodes.index(k) for k in keys],:3,:3]
B=rx(-90)
refs=Counter(s['output'] for clip in g.json['animations'] for s in clip['samplers'])
data={'names':keys}
for clip in g.json['animations']:
    name=clip['name']
    frames=np.load(folder/(name+'.npz'))
    X=frames['x']*scale/1000
    R=frames['r']
    data[name+'X']=X
    data[name+'R']=R
    assert len(X)==roles[name]+1
    rot=B@R@B.T@rest
    for ch in clip['channels']:
        node=nodes[ch['target']['node']]
        k=keys.index(node)
        attr=ch['target']['path']
        if k not in changed or attr=='scale':continue
        sampler=clip['samplers'][ch['sampler']]
        index=sampler['output']
        pre=trans(rot[:,parent[k]])
        if attr=='translation':
            values=mv(pre,(X[:,k]-X[:,parent[k]])@B.T)
        else:
            assert attr=='rotation'
            values=Rotation.from_matrix(pre@rot[:,k]).as_quat()
            values[1:]*=np.cumprod(np.where(dot(values[1:],values[:-1])<0,-1.,1.))[:,None]
        assert np.isfinite(values).all()
        acc=g.json['accessors'][index]
        assert acc['componentType']==5126 and acc['count']==len(X)
        if refs[index]>1:
            # Identical channels were deduplicated by the previous export.
            sampler['output']=g.append_accessor(values,acc['type'])
        else:
            v=g.json['bufferViews'][acc['bufferView']]
            k=v.get('byteOffset',0)
            buf=values.astype('<f4').tobytes()
            assert len(buf)==v['byteLength'] and not acc.get('byteOffset')
            assert not ('min' in acc or 'max' in acc)
            g.bin[k:k+len(buf)]=buf
    np.save(folder/(name+'_skin.npy'),np.load(folder/(name+'_combined.npy'))[:,:len(V)])
np.savez(folder/'actions.npz',**data)
g.write(path)
for file in (path,staff):
    print(file.name,assess(folder/file.name,file),'images unchanged',digest(file))
print('Motion only',len(changed),'arm and attachment tracks per clip')
