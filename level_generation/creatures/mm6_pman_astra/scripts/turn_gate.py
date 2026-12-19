"""Look and neck measurements on the delivered skin. The previous engine schedule includes release in Death."""
from head_turn import *
from anatomy import roles
from scipy.spatial.transform import Rotation
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra

turns=[(0,0),(60,0),(-60,0),(35,0),(-35,0),(60,-20),(-60,-20),(60,20),(-60,20),
       (0,30),(0,-30),(45,-30)]+[(s*60,t*35) for s in (1,-1) for t in (1,-1)]
engine=json.loads((P/'review/s2/look.json').read_text())['engine']
assert len(engine)==1016
samples=[['Standing',0,y,p] for y,p in turns]+engine+[[k,i/2,0,0] for k,n in roles.items() for i in range(2*n+1)]
groups=dict(turns=slice(0,16),engine=slice(16,1032),clips=slice(1032,None))

def palette(actor,chain,clip,frame,yaw,pitch):
    world=actor.world(actor.sample(clip,frame/30))[actor.joints]
    # In glTF the actor faces +Z. Apply the same world rotation twice, each time about the moved pivot.
    if yaw or pitch:
        turn=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
        half=Rotation.from_rotvec(.5*turn.as_rotvec()).as_matrix()
        for i in (1,2):
            subset=chain[i:]
            origin=world[subset[0],:3,3].copy()
            world[subset,:3,:3]=half@world[subset,:3,:3]
            world[subset,:3,3]=(world[subset,:3,3]-origin)@half.T+origin
    return (world@actor.inverse_binds)[:,:3]

def norm(x):return np.linalg.norm(x,axis=-1)

def ratios(v,q,t,r):
    e=np.unique(np.sort(np.vstack([t[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
    i,j=e.T
    length=norm(v[i]-v[j])
    ratio=norm(q[:,i]-q[:,j])/length
    a,b,c=t.T
    normals=np.cross(v[b]-v[a],v[c]-v[a])
    # Compare in the co-rotating frame, never to a fixed world-space normal.
    carried=np.einsum('pfij,fj->pfi',(r[:,a]+r[:,b]+r[:,c])/3,normals)
    actual=np.cross(q[:,b]-q[:,a],q[:,c]-q[:,a])
    flip=np.einsum('pfi,pfi->pf',actual,carried)<=0
    data={}
    for name,s in groups.items():
        values=ratio[s]
        bad=(values<.6)|(values>1.6)
        data[name]=dict(edge_count=len(e),min=float(values.min()),max=float(values.max()),
                        outside=int(bad.sum()),failed_poses=int(bad.any(1).sum()),
                        flipped=int(flip[s].sum()),flip_poses=int(flip[s].any(1).sum()))
    return data

def bound(ids,v,q,t):
    # A long chord needs at least this much edge stretch even with free intermediate vertices.
    from anatomy import sections
    e=np.unique(np.sort(np.vstack([t[:,[i,i-1]] for i in range(3)]),axis=1),axis=0)
    i,j=e.T
    graph=coo_matrix((norm(v[i]-v[j]),(i,j)),shape=(len(v),len(v))).tocsr()
    ia,ib=[int(np.flatnonzero(ids==k)[0]) for k in [828,sections['neck'][4][16]]]
    d,prev=dijkstra(graph,directed=False,indices=ia,return_predecessors=True)
    path=[ib]
    while path[-1]!=ia:
        path.append(prev[path[-1]])
        assert path[-1]>=0
    chord=norm(q[:,ia]-q[:,ib])
    return dict(chain=ids[path].tolist(),rest_mm=d[ib],poses=[
        dict(pose=samples[k],separation_mm=chord[k],minimum_stretch=chord[k]/d[ib])
        for k in [1,13,15,int(chord.argmax())]])

def audit():
    g=Glb(target)
    actor=Model(g)
    chain=joint_ids(g)
    matrices=np.stack([palette(actor,chain,*s) for s in samples])
    result={}
    for level,mesh in enumerate(g.json['meshes']):
        v,ids,tri=topology(g,level)
        # Evaluate coincident UV copies against one welded vertex before testing edges and neighbours.
        points,first,back=np.unique(v,axis=0,return_index=True,return_inverse=True)
        back=back.ravel()
        j=attr(g,mesh,'JOINTS_0').astype(int)
        w=attr(g,mesh,'WEIGHTS_0')
        on_head=np.isin(ids,rigid)
        assert np.all(((j==chain[2])*w)[on_head].sum(1)==1)
        assert np.allclose(w[first[back]],w,atol=1.e-6)
        assert np.all(((j[first[back]]==j)|(w==0))[np.isin(ids,np.union1d(neck,rigid))])
        j,w,ids=j[first],w[first],ids[first]
        tri=back[tri]
        v=points@C
        local=np.column_stack([v/1000,np.ones(len(v))])
        on_head=np.isin(ids,rigid)
        on_neck=np.isin(ids,neck)
        t=tri[on_neck[tri].all(1)&(~on_head[tri]).any(1)]
        assert len(t)
        q=np.empty((len(samples),len(v),3),'f')
        rot=np.empty((len(samples),on_neck.sum(),3,3),'f')
        worst=0.
        for begin in range(0,len(samples),24):
            sl=slice(begin,begin+24)
            x=matrices[sl]
            p=sum(x[:,j[:,k]]*w[None,:,k,None,None] for k in range(4) if w[:,k].any())
            q[sl]=1000*np.einsum('pvij,vj->pvi',p,local)
            rot[sl]=p[:,on_neck,:,:3]
            head=x[:,chain[2]]
            rel=(q[sl][:,on_head]-1000*head[:,None,:,3])@np.linalg.inv(head[:,:,:3]).transpose(0,2,1)
            worst=max(worst,float(norm(rel-v[on_head]).max()))
        assert worst<=.1
        data=ratios(v[on_neck],q[:,on_neck].astype(float),np.searchsorted(np.where(on_neck)[0],t),rot)
        if level==0:
            # Welded ids let the path follow both material sets across the UV cut.
            data['lower_bound']=bound(ids,v,q.astype(float),t)
            data['floor_mm']=float(q[:,:,1].min())
            data['engine_floor_mm']=float(q[groups['engine'],:,1].min())
            assert data['floor_mm']>=-.001
        data.update(max_head_error_mm=worst,head_set=int(on_head.sum()))
        data['edges_and_normals_pass']=all(data[k]['outside']==data[k]['flipped']==0 for k in groups)
        result[mesh['name']]=data
        # The full actor for the earlier engine gate. Other levels need the head and its surroundings.
        keep=np.ones(len(tri),bool) if not level else (v[tri,1].max(1)>1300)&(v[tri,1].min(1)<1640)
        check=tri[keep]
        used=np.unique(check)
        np.savez(work/f'posed5_{level}.npz',q=q[:,used],tri=np.searchsorted(used,check),ids=ids[used],
                 head=on_head[used],neck=on_neck[used],bind=v[used])
        print(mesh['name'],worst,data['turns'],data['engine'],flush=True)
    (out/'turns.json').write_text(json.dumps(result,indent=2)+'\n')
    (work/'look5_samples.json').write_text(json.dumps(samples))

if __name__=='__main__':audit()
