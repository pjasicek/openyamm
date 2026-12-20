"""Sample the frozen Stage 5b skin matrices and the welded mesh on the 60 Hz clip grid."""
from skin import C,Glb,Model,labels,norm,trans,P,W,s,T,tags,np,json
from scipy.spatial import cKDTree
import hashlib
D=W/'s6'
out=P/'review/s6'
base=W/'s5b/attack.glb'
candidate=D/'shoulders.glb'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
assert sha(base)==json.loads((P/'review/s5b/receipt.json').read_text())['sha256']
g=Glb(base)
model=Model(g)
names=np.array(labels(model))[model.joints].tolist()
ix=names.index
v=np.load(W/'s5/mesh_in.npz')['verts'].astype(float)*1000
tree=cKDTree(v)
def match(positions):
    dist,ids=tree.query(positions@C.T*1000)
    assert dist.max()<.002,dist.max()
    return ids
def weightmap(file):
    weights=np.zeros((len(v),len(names)))
    for pr in file.json['meshes'][4]['primitives']:
        p={k:file.accessor(i) for k,i in pr['attributes'].items()}
        ids=match(p['POSITION'])
        np.add.at(weights,(ids[:,None],p['JOINTS_0'].astype(int)),p['WEIGHTS_0'])
    return weights
master=np.load(W/'s5/mesh_in.npz')
original=master['W'][:,[master['names'].tolist().index('Bip01 '+k if 'Bip01 '+k in master['names'] else k) for k in names]].astype(float)
mesh=np.load(W/'s5/mesh_safe.npz')
src=mesh['src_index']
assert np.allclose(original[src],weightmap(g)[src])
tri=src[mesh['faces']]
levels=[tri]
for count in (5000,2016,1200):
    f=np.load(W/f's4/faces{count}.npy')
    levels.append(f[f[:,0]>=0])
kind=tags[mesh['sel']]
bind=model.world({})[model.joints,:3,3]@C.T*1000
def joint(name):return bind[ix(name)]
def data(side):
    sh=joint(side+' UpperArm')
    arm=joint(side+' Forearm')-sh
    length=norm(arm)
    along=(v-sh)@arm/length**2
    radial=norm(v-sh-along[:,None]*arm)/length
    return sh,arm,along,radial
def near(f,side,lead=False):
    delta=v[f].mean(1)-joint(side+' UpperArm')
    return (norm(delta)<250)&((delta[:,0]*(1 if side=='L' else -1)>-120) if lead else True)
def area(x):
    return norm(np.cross(x[...,1,:]-x[...,0,:],x[...,2,:]-x[...,0,:]))
clips=json.loads((P/'review/s4/clips.json').read_text())
frames=[(role,k) for role in clips for k in range(clips[role]['keys'])]
def cache():
    world=np.array([model.world(model.sample(role,k/60)) for role,k in frames])
    skin=world[:,model.joints]@model.inverse_binds
    transforms=skin[:,:,:3].copy()
    transforms[:,:,:3,:3]=C@skin[:,:,:3,:3]@C.T
    transforms[:,:,:,3]=skin[:,:,:3,3]@C.T*1000
    np.savez(D/'palettes.npz',world=world,M=transforms,base=sha(base))
def palette():
    a=np.load(D/'palettes.npz')
    assert a['base']==sha(base)
    return a['M']
def posed(weights,mat,ids):
    j=np.argsort(-weights[ids])[:,:4]
    w=np.take_along_axis(weights[ids],j,axis=1)
    assert np.allclose(w.sum(1),1)
    x=np.column_stack([v[ids],np.ones(len(ids))])
    return np.einsum('fvij,vj->fvi',np.einsum('vk,fvkij->fvij',w,mat[:,j]),x)
if __name__=='__main__':cache()
def directions(side,ids,samples):
    arm=data(side)[1]
    axis=arm/norm(arm)
    across=np.cross(axis,[0.,1.,0.])
    across/=norm(across)
    a=np.linspace(0,np.pi,samples,endpoint=False)
    dirs=np.outer(np.sin(a),across)+np.outer(np.cos(a),np.cross(axis,across))
    return dirs/np.ptp(v[ids]@dirs.T,axis=0)[:,None]
