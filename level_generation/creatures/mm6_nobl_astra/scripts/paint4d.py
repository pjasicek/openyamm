"""Transfer individual chart footprints to the new loops on the locked head textures."""
from surface4d import *

def paint(level):
    mesh=dict(previous(level))
    f=np.load(folder/f'patch{level}.npy')
    mesh['faces']=f
    sel=(f[:,0]>=0)&face
    idx=np.flatnonzero(sel)
    tri=v[f[sel]]
    mid,axis,_=geometry(tri)
    near=np.load(folder/f'nearest{level}.npz')['new']
    expected=original_colour(near)
    # Use one island per triangle. For seams, test both sides without interpolating between islands.
    options,matches=candidates(level,1,tri,mid,axis,idx)
    im=atlas(level,1)
    # The 4c fitter also seeds an inherited triangle. The rebuilt topology has no such correspondence.
    if level==1:
        options=options.reshape(len(idx),7,-1,3,2)[:,:,1:].reshape(len(idx),-1,3,2)
        matches=matches[:,1:]
    costs=[]
    for j in range(0,len(idx),48):
        q=options[j:j+48]
        error=sample(im,samples@q)[...,:3]-expected[j:j+48,None]
        cost=np.mean(error**2,axis=(2,3))
        cost[:,:matches.shape[1]]+=np.where(matches[j:j+48]==3,0,6)-7
        bad=(abs(np.linalg.det(q[:,:,1:]-q[:,:,:1]))*len(im)**2<.001)|((q<0)|(q>1)).any((2,3))
        cost[bad]=1e8
        costs.append(cost)
    cost=np.vstack(costs)
    q=options[np.arange(len(idx)),cost.argmin(1)]
    if level==2:
        # Stay within a painted socket when choosing between the two low-resolution eyes.
        for key in ['Eyes','Moustache']:
            r=regions[idx]==key
            if key=='Eyes':
                start=q[r]*len(im)
                centre=start.mean(1,keepdims=True)
                proposals=[]
                for radius in [1,.6,.3,.12]:
                    patch=centre+radius*(start-centre)
                    shifts=np.indices((7,7)).reshape(2,-1).T/3-1
                    proposals.append(patch[:,None]+shifts[None,:,None])
                options=np.concatenate(proposals,1)/len(im)
                target=expected[r]-4
            else:
                p,u=corners(base,2)
                use=piece[cKDTree(v).query(p[:,0])[1]]==1
                assert use.sum()==60
                p,u=p[use],u[use]
                ids=cKDTree(p.mean(1)).query(mid[r],k=20)[1]
                proposals=[u[ids],np.roll(u[ids],1,2),np.roll(u[ids],2,2)]
                options=np.concatenate(proposals,1)
                target=expected[r]-2
            loss=((sample(im,samples@options)[...,:3]-target[:,None])**2).mean((2,3))
            q[r]=options[np.arange(r.sum()),loss.argmin(1)]
    # Resolve sub-texel gradients in the lids and iris. Small sRGB offsets compensate for atlas filtering.
    r=np.isin(tags[idx],['Lash','Eye','Iris','Pupil'] if level==2 else ['Lash'])
    if level==2:
        r|=(tags[idx]=='Face')&np.isin(f[sel],[388,1350]).any(1)
    u=q[r]*len(im)
    target=expected[r]-(6 if level==2 else 0)
    moves=np.vstack([np.zeros((1,6)),np.eye(6),-np.eye(6)]).reshape(-1,3,2)
    if level==2:
        # Either eye can supply the same triangle reflected, with its own continuous UVs.
        opposite=cKDTree(mid[r]).query(mid[r]*[-1,1,1])[1]
        assert np.allclose(tri[r][opposite,::-1],tri[r]*[-1,1,1])
        moves=np.concatenate([moves,np.random.default_rng(42).normal(size=(14,3,2))])
    for step in np.repeat([.8,.4,.2,.1,.05] if level==2 else [.5,.25,.125],5 if level==2 else 4):
        options=u[:,None]+moves*step
        if level==2:
            options=np.concatenate([options,options[opposite,:,::-1]],1)
        det=np.linalg.det(options[:,:,1:]-options[:,:,:1])
        loss=((sample(im,samples@(options/len(im)))[...,:3]-target[:,None])**2).mean((2,3))
        loss[abs(det)<.001]=1.e9
        if level==1:loss[det*det[:,:1]<0]=1.e9
        u=options[np.arange(r.sum()),loss.argmin(1)]
    q[r]=u/len(im)
    # At the lid and lip creases use the original split normal facing the same way.
    normal=select(level,1,np.where(face[:,None],f,-1))[-1]
    mesh['norm'][idx]=normal
    mesh['uv'][idx]=q
    assert np.isfinite(q).all() and (q>=0).all() and (q<=1).all()
    count=(f[:,0]>=0).sum()
    assert count<=[0,3850,1520][level]
    np.savez(folder/f'mesh{count}.npz',**mesh)
    return count

if __name__=='__main__':
    payload(folder/actor,[paint(1),paint(2)],True)
    identity(folder/actor,True)
