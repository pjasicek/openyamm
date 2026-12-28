"""Lift the cloth over the fitted boot shafts. Solve in position space on the 36 existing skirt controls."""
from parts import *
from near import Tree
from scipy.ndimage import gaussian_filter1d

dress=np.flatnonzero(lab=='Robe')
outside=F[np.isin(F,dress[:11*36]).all(1)]
outside=outside[np.ptp((outside-dress.min())//36,axis=1)>0]
boot=np.flatnonzero(np.char.endswith(lab,'Boot'))
leg=F[np.isin(F,boot).all(1)]
ids=np.array([i for i,k in enumerate(names) if k.startswith('Skirt')])
influence=np.zeros((len(V),len(names)))
np.add.at(influence,(np.arange(len(V))[:,None],J),W)
influence=influence[:,ids]
def correct(m):
    t=m.copy()
    t[:,:3,3]-=np.einsum('iab,ib->ia',t[:,:3,:3],np.array(list(pos.values())))
    u=skin(t)
    pts=np.r_[u[boot],u[leg].mean(1)]
    amount=np.zeros((len(ids),3))
    for _ in range(5):
        mesh=Tree(.001*u,outside)
        d,i,q,b,n=mesh.near(pts*.001)
        q*=1000
        n=unit(n)
        depth=((pts-q)*n).sum(1)
        # Omit the exposed part of the boot below the open hem.
        ring=(outside[i]-dress[0])//36
        rim=(ring*b).sum(1)
        keep=(depth>-13)&(rim<9.998)&(rim>.1)&(pts[:,2]>77)
        if not keep.any():break
        blend=(influence[outside[i[keep]]]*b[keep,:,None]).sum(1)
        normal=n[keep].copy()
        normal[:,2]=0
        normal=unit(normal)
        # Push the nearest panel and spread its tension a little to its neighbours.
        diff=normal*(depth[keep,None]+13)
        adjust=(blend.T@diff)/np.maximum(.16,blend.sum(0)[:,None])
        adjust=gaussian_filter1d(adjust.reshape(12,3,3),.52,axis=0,mode='wrap').reshape(-1,3)
        new=(amount+adjust).clip([-48,-140,-2],[48,140,2])
        u[dress]+=influence[dress]@(new-amount)
        amount=new
    return amount
def apply(role,M):
    if role not in ('Walk2','Jog','Attack','Hit','Death','Fidget'):return
    loop=role in ('Walk2','Jog')
    fr=M[:-1] if loop else M
    deltas=np.array([correct(m) if role!='Death' or k<22 else np.zeros((36,3)) for k,m in enumerate(fr)])
    smooth=gaussian_filter1d(deltas,1,axis=0,mode='wrap' if loop else 'nearest')
    fr[:,:,:3,3][:,ids]+=1.14*smooth
    if role=='Jog':
        # The ankle follows faster than the weighted hem during flight.
        extra=np.array([correct(m) for m in fr])
        extra[:,:,0]*=.24
        fr[:,:,:3,3][:,ids]+=gaussian_filter1d(extra,.83,axis=0,mode='wrap')
    if loop:
        # Ease the folds at the belt. The hem needs the full displacement to clear the toes.
        top=ids[::3]
        fr[:,:,:3,3][:,top]=gaussian_filter1d(fr[:,:,:3,3][:,top],.66,axis=0,mode='wrap')
        M[-1]=M[0]
