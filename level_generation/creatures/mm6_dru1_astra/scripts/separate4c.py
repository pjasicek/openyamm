"""Prevent the thin closed cloth from turning inside out when the shoulders flex."""
from pixels4c import *
from scipy.optimize import minimize

def separate():
    g=Glb(backup)
    rail=np.array(section['rails']).transpose(0,2,1).reshape(-1,2)
    arch=np.array(section['arch'])[:,:,[0,2]].reshape(-1,2)
    pairs=np.unique(np.vstack([rail,arch]+[np.array(section[key]).reshape(2,-1).T
                                          for key in ('Hood','Cloak')]),axis=0)
    link=np.arange(len(V))
    link[pairs[:,0]]=pairs[:,1]
    faces=[]
    for l in range(4):
        a,t,v=geometry(g,g.json['meshes'][l]['primitives'][0])
        f=v[t]
        faces.append(f[np.isin(classify(f),[1,4])])
    ids=np.unique(pairs)
    f=np.unique(np.vstack(faces),axis=0)
    # Seat the upper shoulder panels after fitting the exposed rails.
    grid=np.array(section['Cloak'])
    fixed=np.r_[grid[:,2:5].ravel(),np.asarray(section['rails'])[:,:,2:8].ravel()]
    # Keep the attachment at the armpits seated through Jog and prone motion.
    bounds=np.full((len(ids),3,2),[-24.,24.])
    for side in range(2):
        rail_ids=np.asarray(section['rails'])[side,:,8:10].ravel()
        corners=grid[:,5,1 if not side else -2]
        ix=np.isin(ids,np.r_[rail_ids,corners])
        upper=np.isin(ids,fixed)&(fit['v'][ids,0]*(2*side-1)>.085)
        bounds[upper,0,side]=0
        bounds[upper,1,0]=0
        bounds[upper,2,0]=0
        bounds[ix,0,side]=0
        bounds[ix,1,0]=0
        bounds[ix,2]=[-.2,.2]
    base=np.zeros((len(ids),3))
    base[np.isin(ids,np.array(section['Hood'])[:,-1]),2]=-6.

    seated=np.tile(np.isin(f,fixed).any(1),2)
    outer=np.searchsorted(ids,f)
    inner=np.searchsorted(ids,link[f])
    # Each corner must lie on the inside of its partner triangle, on both sheets.
    left=np.vstack([outer,inner[:,::-1]])
    right=np.vstack([inner,outer[:,::-1]])
    rest=fit['v'][ids]*1000.
    positions=[rest]
    rotations=[np.broadcast_to(I,(len(ids),3,3))]
    for key,i in [('Standing',0),('Standing',147),('Walking',14),('Attack',42)]:
        positions.append(np.load(w/f's4b/{key}_skin.npy',mmap_mode='r')[i,ids]*1000.)
        rotations.append((W[ids]@d[key+'R'][i].reshape(len(H),9)).reshape(-1,3,3))
    r=np.array(rotations)
    p=np.asarray(positions)
    q=rest[left]
    margin=.3*norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1,keepdims=True)
    def score(delta,strength):
        x=delta.reshape(-1,3)
        v=p+np.einsum('svij,vj->svi',r,x+base)
        q=v[:,left]
        ab=q[:,:,1]-q[:,:,0]
        ac=q[:,:,2]-q[:,:,0]
        raw=np.cross(ab,ac)
        length=np.sqrt((raw*raw).sum(2,keepdims=True)+margin**2)
        n=raw/length
        gap=q-v[:,right]
        thickness=np.einsum('sfvi,sfi->sfv',gap,n)
        penalty=np.minimum(thickness-(.4 if step<6 else .12),0.)
        if not solve_upper:penalty[:,seated]=0
        if not strength:return thickness
        energy=(x*x).sum()+strength*(penalty**2).sum()
        s,j=np.where((penalty<0).any(2))
        wgt=strength*penalty[s,j,:,None]
        normal=n[s,j]
        dn=(wgt*gap[s,j]).sum(1)
        dn=(dn-(dn*normal).sum(1,keepdims=True)*normal)/length[s,j]
        db=np.cross(ac[s,j],dn)
        dc=np.cross(dn,ab[s,j])
        corner=wgt*normal[:,None]
        grad=x.copy()
        for idx,dv in [(left,corner+np.stack([-db-dc,db,dc],1)),(right,-corner)]:
            k=idx[j]
            np.add.at(grad,k,np.einsum('bvij,bvi->bvj',r[s[:,None],k],dv))
        return energy,2*grad.ravel()
    changes=np.zeros(rest.size)
    for step,strength in enumerate([4,50,500,4,50,500,1500]):
        solve_upper=step>=3
        run=minimize(score,changes,args=(strength,),jac=True,bounds=bounds.reshape(-1,2),method='L-BFGS-B',
                     options=dict(maxiter=400,maxls=60,ftol=1e-10))
        changes=run.x
        gap=score(changes,0)
        print(strength,'negative',np.sum(gap<0,axis=(1,2)),'min',np.round(gap.min((1,2)),2),
              np.round(np.percentile(norm(changes.reshape(-1,3),axis=1),[50,75,90,99,100]),3),flush=True)
    full=np.zeros_like(fit['v'])
    full[ids]=(changes.reshape(-1,3)+base)/1000
    full[norm(full,axis=1)<.00001]=0
    assert (gap>0).all()
    # Extend the bottom return to meet the collar. Move the arch midpoints too.
    full[np.array(section['Hood'])[:,-1],2]-=.013
    full[np.array(section['arch'])[:,-1,1],2]-=.019
    np.save(job/'offset.npy',full)
if __name__=='__main__':separate()
