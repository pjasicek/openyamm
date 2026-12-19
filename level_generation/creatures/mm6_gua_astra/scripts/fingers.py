"""Compress the S1 trial sections onto three phalanges and the palm per digit."""
from anatomy import *
from itertools import combinations

def fit(x,y,start,centres,goals):
    # Alternate rigid fits and bounded barycentric weights. A small prior keeps a phalanx
    # local to its own two joints when there are several ways to hit the pad.
    A=np.tile(I,(4,1,1))
    b=np.zeros((4,3))
    u=np.arange(len(x))//8
    bias=np.stack([np.interp(u,start,z) for z in np.eye(4)],1)
    w=bias.copy()
    for _ in range(24):
        q=x@A.transpose(0,2,1)+b[:,None]
        for j in range(1,4):
            t=w[:,j,None]
            r=y-np.einsum('ij,jik->ik',w,q)+t*q[j]
            pivot=centres[j-1]
            goal=goals[j-1]
            keep=5.
            X=((t*t*x).sum(0)+keep*pivot)/((t*t).sum()+keep)
            Y=((t*r).sum(0)+keep*goal)/((t*t).sum()+keep)
            a,_,c=np.linalg.svd((t*(x-X)).T@(r-t*Y)+keep*np.outer(pivot-X,goal-Y))
            A[j]=c.T@np.diag([1,1,np.linalg.det(a@c)])@a.T
            b[j]=Y-A[j]@X
            q[j]=x@A[j].T+b[j]
        cost=np.full(len(x),1e9)
        for k in range(1,5):
            for ids in combinations(range(4),k):
                m=q[list(ids)].transpose(1,0,2)
                D=m[:,1:]-m[:,:1]
                W=np.zeros_like(w)
                if k>1:
                    B=np.eye(4)[list(ids)]
                    L=B[1:]-B[:1]
                    rhs=(D@(y-m[:,0])[:,:,None])[:,:,0]+.5*(bias-B[0])@L.T
                    W[:,ids[1:]]=np.linalg.solve(D@D.transpose(0,2,1)+.5*L@L.T,rhs[:,:,None])[:,:,0]
                W[:,ids[0]]=1-W.sum(1)
                err=np.sum((np.einsum('ij,jik->ik',W,q)-y)**2,1)+.5*np.sum((W-bias)**2,1)
                ok=(err<cost)&(W.min(1)>=0)
                cost[ok]=err[ok]
                w[ok]=W[ok]
    return A[1:],b[1:],w

def solve():
    for s,side in enumerate(sides):
        base=np.array([487*(1-2*s),21,1038])
        x=(V-base)@hands[s]
        trial=x.copy()
        for row,c,d,R in targets(x,paths[s*5:],r+.35):
            trial[row]=(x[row]-c)@R.T+d+[0,.35,0]
            if d[0]>25:trial[row,0]+=1.95
            elif 5<d[0]<20:trial[row,0]+=.45
        q=x.copy()
        for j,digit in enumerate(digits):
            path=np.array(paths[5*s+j])
            ids=path[int(j>0):].flatten()
            rings=path[[0,3,6]]
            A,b,w=fit(x[ids],trial[ids],[-2,1,4.2,8],x[rings].mean(1),trial[rings].mean(1))
            y=x[ids]@A.transpose(0,2,1)+b[:,None]
            q[ids]=x[ids]*w[:,0,None]+np.einsum('ij,jik->ik',w[:,1:],y)
            yield s,digit,path[[0,3,6]],ids,A,b,w
        t=T[np.isin(tags,['Hand','Nail'])&(np.sign(V[T[:,0],0])==1-2*s)]
        for a,b in nails:q[a]=q[b]+x[a]-x[b]
        gap=clearance(q,t,r)
        print(side,'min gap',gap.min(),t[gap.argmin()],q[t[gap.argmin()]].round(2))
if __name__=='__main__':
    data={}
    for s,digit,path,ids,A,b,w in solve():
        for key,x in zip(['rows','ids','A','b','w'],[path,ids,A,b,w]):data[sides[s]+digit+key]=x
    np.savez(work/'curl.npz',**data)
