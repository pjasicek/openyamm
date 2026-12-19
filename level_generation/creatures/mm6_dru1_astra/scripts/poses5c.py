"""Evaluate the final weights at the GLB key times and both axes of the aim limits."""
from graft5c import *
from scipy.sparse import csr_matrix

def evaluate():
    model=Model(Glb(candidate))
    frames=[]
    spans={}
    for name in roles:
        times=model.clip_times(name)
        start=len(frames)
        frames.extend(model.world(model.sample(name,t))[model.joints] for t in times)
        spans[name]=[start,len(frames)]
    assert len(frames)==713
    to_local=np.eye(4)
    to_local[:3,:3]=np.array([[1,0,0],[0,0,-1],[0,1,0]])
    for yaw in (-45,0,45):
        for pitch in (-20,0,20):
            if not (yaw or pitch):continue
            turn=Rotation.from_euler('ZX',[yaw,-pitch],degrees=True)
            half=Rotation.from_rotvec(.5*turn.as_rotvec()).as_matrix()
            pose=to_local@frames[0]
            for joint in (4,5):
                chain=[joint]
                for i,parent in enumerate(par):
                    if parent in chain:chain.append(i)
                pivot=pose[joint,:3,3].copy()
                pose[chain,:3,3]-=pivot
                pose[chain,:3]=half@pose[chain,:3]
                pose[chain,:3,3]+=pivot
            frames.append(to_local.T@pose)
    spans['Look']=[713,len(frames)]
    (bs/'spans.json').write_text(json.dumps(spans))
    m=to_local@np.array(frames)@model.inverse_binds@to_local.T
    for l in range(4):
        saved=np.load(bs/f'level{l}.npz')
        v,wt=saved['v'],saved['w']
        visible=np.unique(saved['head'])
        face=visible[visible>=offset]
        assert np.all(wt[face,5]==1)
        weights=csr_matrix(wt)
        points=np.c_[v,np.full(len(v),1000)]
        x=np.lib.format.open_memmap(bs/f'skin{l}.npy',mode='w+',dtype='f',shape=(len(frames),len(v),3))
        for i,tf in enumerate(m):
            x[i]=np.einsum('vij,vj->vi',(weights@tf[:,:3].reshape(-1,12)).reshape(-1,3,4),points)
        assert np.max(abs(x[:713,part('Arm','Armlet','Bracer','Hand')]-np.load(cache/'new_skin.npy',mmap_mode='r')[:,part('Arm','Armlet','Bracer','Hand')]))<.001
        print(l,x.shape,flush=True)
if __name__=='__main__':evaluate()
