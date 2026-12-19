"""Fit upper-shirt bend channels to the original arm action with edge and lining springs."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

def fit(V,T,W,names,heads,X,R,s,b,data,seat=False):
    inner,rings,grid,under,seam,controls,root=data
    bones=[names.index(n) for n in [b+'Clavicle',*sum((list(p) for p in controls),[]),b+'Sleeve3',b+'Sleeve4',b+'Sleeve5']]
    if seat:
        bones[1]=names.index(b+'MailCrown')
        bones.append(names.index(b+'Sleeve6'))
    active=np.where(W[:,bones].sum(1)>0)[0]
    plate=np.r_[grid.ravel(),under.ravel()]
    tr=T[np.isin(T,active).any(1)]
    opposite={}
    for t in tr:
        for i,j,k in [t,np.roll(t,1),np.roll(t,2)]:
            opposite.setdefault(tuple(sorted((i,j))),[]).append(k)
    e=np.array(list(opposite))
    spring=np.array([v for v in opposite.values() if len(v)==2])
    # Short diagonals keep the cloth and its adjacent plate at the same separation.
    body=np.r_[inner,rings[:4].ravel(),seam]
    h=np.array([[i,j] for i,nn in zip(under.ravel(),cKDTree(V[body]).query(V[under.ravel()],k=5)[1]) for j in body[nn]])
    # Protect the return fold where the raised biceps comes back against the chest.
    fold=np.array([(i,j) for row,last in [(0,2),(1,3),(0,3)] for i in rings[row,4:11] for j in rings[last,4:11]])
    if seat:h=h[:0]
    edges=np.vstack([e,spring,h,fold])
    ids,sub=np.unique(edges,return_inverse=True)
    a,c=sub.reshape(-1,2).T
    length=np.linalg.norm(V[edges[:,0]]-V[edges[:,1]],axis=1)
    mult=np.where(np.isin(edges,plate).all(1),1.85,1.)
    mult[len(e):len(e)+len(spring)]*=.55
    mult[-len(h)-len(fold):]=1.25
    mult[-len(fold):]=.1
    scale=mult/np.maximum(length,14)
    # Derivative in a joint's local frame about the weighted centre.
    w=W[ids][:,bones]
    center=(w.T@V[ids])/w.sum(0)[:,None]
    pivots=center-heads[bones]
    n=len(X)
    count=len(bones)
    all_w=W[ids]
    x=X[:,bones].copy()
    mat=R[:,bones].copy()
    origin=x+(mat@pivots[...,None])[...,0]
    shift=origin.copy()
    fixed=np.zeros((n,len(ids),3))
    for j in np.nonzero(all_w.sum(0))[0]:
        if j in bones:continue
        mask=all_w[:,j]>0
        fixed[:,mask]+=(X[:,j,None]+(V[ids[mask]]-heads[j])@R[:,j].transpose(0,2,1))*all_w[mask,j,None]
    rest=(V[ids,None]-center)*w[...,None]
    D=(w[a]-w[c])[None,:,:,None]
    # Signed area relative to each triangle's transported bind normal.
    triangles=np.searchsorted(ids,tr)
    normal=np.cross(V[tr[:,1]]-V[tr[:,0]],V[tr[:,2]]-V[tr[:,0]])
    normal/=np.sum(normal**2,axis=1)[:,None]
    basis=W[tr].mean(1)
    if seat:
        j=names.index(b+'Plate')
        sign=1-2*s
        # The top of the mail is padded into the rigid arch. The lateral loops can
        # still slide across the arm as the elbow and the cloth below them move.
        aim=np.array([[sign*x,y,z] for x,y,z in [(222,9,1474),(272,13,1436),(310,15,1391)]])
        order=np.array([-2,-1,0,1,2])
        selected=np.searchsorted(ids,rings[:3,order].ravel())
        goals=aim[:,None]+np.stack([-sign*8*order**2,43*order,-9*order**2],1)
        goals=X[:,j,None]+(goals.reshape(-1,3)-heads[j])@R[:,j].transpose(0,2,1)
        strength=(np.array([.032,.053,.128])[:,None]*[.50,.86,1,.86,.50]).ravel()
        # Hold the crown against the pad when the shield arm opens.
        if not s:strength*=1.5
        # Control the front and back corners independently of the crown.
        end=np.searchsorted(ids,rings[2,[-2,-1,1,2]])
        corner=X[:,j,None]+(V[grid[-1,[1,3,8,10]]]-heads[j])@R[:,j].transpose(0,2,1)
        side_ids=np.searchsorted(ids,rings[:4].ravel())
        # The front of the axe sleeve pulls hardest as the elbow opens.
        tension=np.array([2.,.95,.95,.95] if s else [.38]*4)
        limit_mm=22.5 if s else 24.5
        # Convex upper envelope of the outer steel. Keep the sleeve below
        # each supporting plane, leaving clearance for the rolled edge.
        steel=T[np.isin(T,grid).all(1)]
        N=np.cross(V[steel[:,1]]-V[steel[:,0]],V[steel[:,2]]-V[steel[:,0]])
        N/=np.linalg.norm(N,axis=1)[:,None]
        # Fit supports to the shell, so that a bevel cannot cut across the crown.
        nrm=N[::3]
        limits=((V[grid.ravel()]-heads[j])@nrm.T).max(0)-7
        plane=R[:,j]@nrm.T
        anchor=X[:,j].copy()
    def objective(M,Y):
        delta=(M[:,None]@rest[...,None])[...,0]
        pts=fixed+w@Y+delta.sum(2)
        ab=pts[:,a]-pts[:,c]
        size=np.linalg.norm(ab,axis=-1)
        err=size-length
        limit=-len(fold)
        err[:,limit:]=np.minimum(size[:,limit:]-length[limit:]*.78,0.)
        extra=np.where(err>0,err-(.36 if seat and s else .45)*length,err+.42*length)
        hard=(err*extra>0)&(np.arange(len(err[0]))<len(e))
        penalty=47 if seat and s else 23
        factor=scale*np.sqrt(1+hard*penalty)
        residual=(err*scale**2+penalty*hard*extra*scale**2)/factor
        factor[:,limit:]*=np.where(err[:,limit:]<0,40.,0)
        residual[:,limit:]=err[:,limit:]*factor[:,limit:]
        grad=ab[:,:,None,:]*(factor/size)[:,:,None,None]
        J=np.concatenate([(D*grad).reshape(n,len(a),-1),
             np.cross(delta[:,a]-delta[:,c],grad).reshape(n,len(a),-1)/60],axis=2)
        jt=J.transpose(0,2,1)
        A=jt@J
        B=(jt@residual[...,None])[...,0]
        rot=R.copy()
        rot[:,bones]=M
        axis=((basis@rot.reshape(n,-1,9)).reshape(n,-1,3,3)@normal[...,None])[...,0]
        u=pts[:,triangles[:,1]]-pts[:,triangles[:,0]]
        v=pts[:,triangles[:,2]]-pts[:,triangles[:,0]]
        signed=np.sum(np.cross(u,v)*axis,axis=2)
        for f in range(n):
            sel=signed[f]<.32
            if not sel.any():continue
            i,j,k=triangles[sel].T
            ga=np.cross(v[f,sel],axis[f,sel])[:,None]
            gb=np.cross(axis[f,sel],u[f,sel])[:,None]
            g=(w[j]-w[i])[...,None]*ga+(w[k]-w[i])[...,None]*gb
            twist=np.cross(delta[f,j]-delta[f,i],ga)+np.cross(delta[f,k]-delta[f,i],gb)
            gain=(22 if s else 15) if seat else 6
            jac=gain*np.c_[g.reshape(len(i),-1),twist.reshape(len(i),-1)/60]
            A[f]+=jac.T@jac
            B[f]+=jac.T@(gain*(signed[f,sel]-.32))
        if seat:
            for f in range(n):
                res=pts[f,selected]-goals[f]
                g=w[selected,:,None,None]*np.eye(3)
                rot=np.cross(delta[f,selected,None],np.eye(3)[:,None,:])
                J1=np.concatenate([g.transpose(0,2,1,3),rot/60],2).reshape(-1,6*count)
                J1*=np.repeat(strength,3)[:,None]
                A[f]+=J1.T@J1
                B[f]+=J1.T@(res*strength[:,None]).ravel()
                gap=pts[f,end]-corner[f]
                length3=np.linalg.norm(gap,axis=1)
                dn=(gap/length3[:,None])[:,None]
                J3=tension[:,None]*np.concatenate([w[end,:,None]*dn,np.cross(delta[f,end],dn)/60],1).reshape(len(end),-1)
                J3[length3<=limit_mm]=0
                A[f]+=J3.T@J3
                B[f]+=J3.T@(tension*(length3-limit_mm))
                values=(pts[f,side_ids]-anchor[f])@plane[f]-limits
                off=values.max(1)
                mask=off>0
                if not mask.any():continue
                ii=side_ids[mask]
                dn=plane[f].T[values.argmax(1)[mask],None]
                J2=.7*np.concatenate([w[ii,:,None]*dn,np.cross(delta[f,ii],dn)/60],1).reshape(len(ii),-1)
                A[f]+=J2.T@J2
                B[f]+=J2.T@(.7*off[mask])
        return A,B
    reg=np.r_[np.repeat([.035]+[.009]*6+[.012,.017,.024],3),np.repeat([.045]+[.016]*6+[.016,.02,.025],3)]
    if seat:
        t=[.05]+[.008]*6+[.009,.012,.014,.025]
        reg=np.repeat(t+t,3)
    initial=mat.copy()
    for _ in range(34 if seat else 16):
        A,B=objective(mat,shift)
        diff=np.hstack([(shift-origin).reshape(n,-1),
            60*Rotation.from_matrix((mat@initial.transpose(0,1,3,2)).reshape(-1,3,3)).as_rotvec().reshape(n,-1)])
        A+=np.diag(reg**2+.00018)
        B+=diff*(reg**2)
        update=-np.linalg.solve(A,B[...,None])[...,0]*((.22 if s else .28) if seat else .65)
        step,angle=np.split(update,2,axis=1)
        shift+=step.reshape(n,count,3)
        mat=Rotation.from_rotvec(angle.reshape(-1,3)/60).as_matrix().reshape(mat.shape)@mat
    R[:,bones]=mat
    X[:,bones]=shift-(mat@pivots[...,None])[...,0]
