"""Relax the bias cut in bind space against the frozen UV metric."""
from scipy.optimize import minimize
import numpy as np

def relax(work,cloth,V,T,shape,basis,elbow,origin,coords,stretch,strength):
    uv=np.load(work/'body_uv.npz')
    t=T[uv['which']]
    mask=np.isin(t,cloth).any(1)
    t=t[mask]
    fixed,ids=np.unique(t,return_inverse=True)
    ids=ids.reshape(t.shape)
    out=(V[fixed]-elbow)@basis
    rows=np.searchsorted(fixed,cloth)
    ideal=uv['positions'][mask]*1000
    a,b,c=ideal.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    us=uv['uv'][mask].astype(float)
    uvmat=us[:,1:]-us[:,:1]
    uvmat*=np.sqrt(area/abs(np.linalg.det(uvmat)))[:,None,None]
    J=np.linalg.inv(uvmat)@np.array([[-1,1,0],[-1,0,1]])
    A=np.c_[np.ones(len(coords)),coords]
    A[:,1]/=100
    target=shape+origin
    x=np.vstack((np.zeros_like(target),[np.zeros(3)],stretch*[ [100],[1],[1] ]))
    # Keep neighbouring adjustments continuous and the rim profile together.
    edges=np.unique(np.sort(np.stack([ids.ravel(),np.roll(ids,1,1).ravel()],1),1),axis=0)
    inv=np.full(len(out),-1)
    inv[rows]=np.arange(len(rows))
    i,j=inv[edges[(inv[edges]>=0).all(1)]].T
    weight=np.where((i>=40)&(j<140),10.,1.)[:,None]
    pin=np.ones_like(target)
    pin[40:140]=[5,2,2]
    pin[[45,55]]=50
    def fun(z):
        D=z.reshape(-1,3)
        delta=D[:-4]
        out[rows]=target+delta+A@D[-4:]
        u,s,v=np.linalg.svd(J@out[ids],full_matrices=False)
        error=s-s.mean(1,keepdims=True).clip(.80,1.16)
        # Work per chart area, including both sides of the rolled lip.
        loss=(area@(error**2).sum(1))*strength
        dp=J.transpose(0,2,1)@((u*(error*area[:,None])[:,None,:])@v)
        g=np.zeros_like(out)
        np.add.at(g,ids,dp)
        g=g[rows]*strength
        diff=delta[i]-delta[j]
        loss+=np.sum(pin*delta**2)+np.sum(weight*diff**2)
        dg=g+pin*delta
        np.add.at(dg,i,weight*diff)
        np.add.at(dg,j,-weight*diff)
        return loss,2*np.vstack((dg,A.T@g)).ravel()
    result=minimize(fun,x.ravel(),jac=True,method='L-BFGS-B',options=dict(maxiter=120))
    D=result.x.reshape(-1,3)
    return shape+D[:-4],origin+D[-4],D[-3:]/np.array([[100],[1],[1]])
