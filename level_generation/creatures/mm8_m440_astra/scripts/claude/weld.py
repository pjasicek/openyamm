import numpy as np, scipy.sparse as sp
def weld(V,F,tol=.05):
    _,inv=np.unique(np.round(V/tol).astype(np.int64),axis=0,return_inverse=True); inv=inv.ravel(); G=inv[F]; n=inv.max()+1
    e=np.vstack([G[:,[0,1]],G[:,[1,2]],G[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr(); A=((A+A.T)>0).astype(float); A.setdiag(0); A.eliminate_zeros()
    return inv,n,A,sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
