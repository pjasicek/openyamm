"""Game meshes of head, neck and chest from skull.py -> work/claude/skin{0..3}.npz (v, f, m, w over all joints) and the detailed skin work/claude/skinhigh.npz. skin.py [high]"""
import sys
import numpy as np
import skull
from skull import *
from reduce import reduce
from scipy.spatial import cKDTree
O=W/'claude';s0=np.load(W/'surface0.npz');NB=len(s0['names']);names=[str(x) for x in s0['names']]
def weights(v,s):
    """v in m: Astra's weights below, the head alone from the jaw line up"""
    k=np.unique(s0['f'][np.isin(s0['labels'],['Throat','Ribs','Tendon'])]);k=k[s0['v'][k,2]<1.53];wo=np.zeros((len(k),NB));np.put_along_axis(wo,s0['j'][k].astype(int),s0['w'][k],1);out=np.zeros((len(v),NB))
    for a in range(0,len(v),100000):d,i=cKDTree(s0['v'][k]).query(v[a:a+100000],6);g=1/(d+.004)**2;out[a:a+100000]=np.einsum('vk,vkj->vj',g/g.sum(1,keepdims=True),wo[i])
    # the shoulder skin belongs to the chest: with the neck's weights it came out of the collar beside the jaw when the head rolled (corpse)
    sh=(ss(.050,.078,np.hypot(v[:,0],.8*(v[:,1]+.055)))*ss(1.515,1.485,v[:,2]))[:,None];out*=1-sh;out[:,names.index('B_Spine2')]+=sh[:,0]
    up=ss(1.495,1.565,v[:,2]-.15*(v[:,1]+.06));h=np.maximum(ss(.25,.75,s),up)[:,None];out*=1-h;out[:,names.index('B_Head')]+=h[:,0];return out/out.sum(1,keepdims=True)
def crop(v,f,m):
    """drop the skin that lay hidden under the robe already; v in m"""
    q=np.load(O/'chest_seen.npz');c=v[f].mean(1);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-20;d,i=cKDTree(q['c']).query(c,3);near=((d<np.where(c[:,2]<1.31,.085,.058)[:,None])&((q['n'][i]*n[:,None]).sum(2)>-.2)).any(1)&(c[:,1]<-.034)&(c[:,2]>1.225)
    keep=(c[:,2]>1.50)|((c[:,2]>neckz(c[:,0],c[:,1])-.034)&(np.hypot(c[:,0],c[:,1]+.03)<.150))   # skin goes on 3 cm under the collar and no further: its edge rests on it
    e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1)   # smooth the cut and keep the large piece only
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    E=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);G=coo_matrix((np.ones(len(E)),E.T),shape=(len(v),)*2).tocsr();G=((G+G.T)>0).astype(float);dg=np.asarray(G.sum(1)).ravel().clip(1);q_=np.zeros(len(v));np.maximum.at(q_,f.ravel(),np.repeat(keep,3).astype(float))
    for _ in range(int(14*(1.6/.9 if len(f)>600000 else 1)**2)):q_=.5*q_+.5*(G@q_)/dg      # a frayed cut has thousands of border edges that no reduction can remove
    keep=q_[f].mean(1)>.5
    k=np.flatnonzero(keep);g=f[k];ee=np.vstack([g[:,[0,1]],g[:,[1,2]]]);_,l=connected_components(coo_matrix((np.ones(len(ee)),ee.T),shape=(len(v),)*2),directed=False);big=np.bincount(l[g[:,0]]).argmax();k=k[l[g[:,0]]==big];return v,f[k],m[k]
from drape import neckz
def compact(v,f,*a):u,i=np.unique(f,return_inverse=True);return (v[u],i.reshape(-1,3))+tuple(x[u] for x in a)
if not (O/'chest_seen.npz').exists():
    q=np.load(O/'mesh0.npz');f=q['f'][np.isin(q['m'],['Throat','Ribs','Tendon'])];v=q['v'];n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None];b=np.array([[1,1,1],[4,1,1],[1,4,1],[1,1,4]],float);b/=b.sum(1)[:,None];np.savez(O/'chest_seen.npz',c=np.einsum('bk,fkj->bfj',b,v[f]).reshape(-1,3),n=np.tile(n,(4,1)))
def tooth_mesh(n):v,f=teeth(n);return v/1000,f,np.array(['Teeth']*len(f))
def unturn(v,f,m,vn):
    """the reduction leaves single triangles folded over (they look into the head: black in the picture). A corner of such a triangle moves towards the middle of its neighbours when that lessens the turned area around it. vn: normals of the dense skin at the surviving corners"""
    v=v.copy()
    def turned(g):n=np.cross(v[g[:,1]]-v[g[:,0]],v[g[:,2]]-v[g[:,0]]);d=(n*vn[g].sum(1)).sum(1);return np.where(d<0,np.linalg.norm(n,axis=1),0)
    a=turned(f);first=(int((a>0).sum()),a.sum()*5e5);E=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);u,c=np.unique(np.sort(E,1),axis=0,return_counts=True);fix=np.zeros(len(v),bool);fix[u[c==1]]=True
    for _ in range(12):
        a=turned(f);bad=np.unique(f[a>0]);moved=0
        for k in bad:
            if fix[k]:continue
            fk=f[(f==k).any(1)];nb=np.setdiff1d(fk,[k]);old=v[k].copy();best=turned(fk).sum();to=v[nb].mean(0);take=None
            for t in (.15,.3,.45,.6,.8,1.):
                v[k]=old+(to-old)*t;q=turned(fk).sum()
                if q<best*.98-1e-12:best,take=q,v[k].copy()
            v[k]=old if take is None else take;moved+=take is not None
        if not moved:break
    # what moving does not cure: merge the corner into the neighbour that leaves the least turned area
    f=f.copy();m=m.copy()
    for _ in range(3):
        a=turned(f);done=0
        for k in np.unique(f[a>0]):
            if fix[k]:continue
            i=np.flatnonzero((f==k).any(1))
            if not len(i):continue
            fk=f[i];now=turned(fk).sum()
            if now<=0:continue
            best=(now*.5,None)
            for o in np.setdiff1d(fk,[k]):
                g=np.where(fk==k,o,fk);g=g[(g[:,0]!=g[:,1])&(g[:,1]!=g[:,2])&(g[:,2]!=g[:,0])];common=len(np.intersect1d(f[(f==k).any(1)],f[(f==o).any(1)]))-2
                if common!=2:continue
                q=turned(g).sum()
                if q<best[0]:best=(q,o)
            if best[1] is not None:
                f[i]=np.where(fk==k,best[1],fk);z=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);f,m=f[z],m[z];done+=1
        if not done:break
    a=turned(f);print('turned triangles %d, %.0f mm2'%first,'after',int((a>0).sum()),'%.0f mm2'%(a.sum()*5e5),flush=True);return v,f,m
def main():
    v,f,lab,s=make(1.6);v=v/1000;fl=label(v[f].mean(1)*1000,s[f].mean(1));v,f,fl=crop(v,f,fl);v,f,s=compact(v,f,s)
    fl[np.isin(fl,['Ribs','Tendon'])]='Throat'      # one label for all skin below the head: the reduction keeps label edges, and those ate the budget of the face
    # smooth labels: a triangle whose three neighbours agree on another label takes it
    u=abs(v[:,0]);y,z=v[:,1]-BK/1000*ss(1.50,1.56,v[:,2]),v[:,2];w=np.full(len(v),1.);w[(y<-.10)&(z>1.505)]=6;w[(y<-.115)&(z>1.545)&(z<1.70)]=11;w[(z<1.49)]=.5;w[(z<1.49)&(z<neckz(v[:,0],v[:,1])-.006)]=.03;w[(u>.083)&(z<1.67)&(z>1.59)&(y>-.07)]=9;w[(z>1.70)&(y>-.13)]=1.1
    w[(z>1.60)&(z<1.70)&(y>-.13)&(y<-.02)&(u<.083)]=4;lk=np.zeros(len(v));print('dense',len(f),flush=True)
    for lv,n in ((0,1580),(1,800),(2,380),(3,200)):
        a,b,c,k=reduce(v,f,fl,n,lk,w,border=4,label=2.);a,b,c=unturn(a,b,c,vnorm(v,f)[k]);sk=s[k];tv,tf,tm=tooth_mesh(1);
        tf=tf[:0];tm=tm[:0]      # the mouth is a dark slit, no teeth
        wt=weights(a,sk);V=np.vstack([a,tv]);F_=np.vstack([b,tf+len(a)]);M_=np.r_[c,tm];tw=np.zeros((len(tv),NB));tw[:,names.index('B_Head')]=1;nn=vnorm(v,f)[cKDTree(v).query(a)[1]];np.savez(O/f'skin{lv}.npz',v=V,f=F_,m=M_,w=np.vstack([wt,tw]),n=np.vstack([nn,vnorm(tv,tf) if len(tf) else np.zeros((len(tv),3))]));print(lv,len(F_),dict(zip(*[q.tolist() for q in np.unique(M_,return_counts=True)])),flush=True)
def high():
    v,f,lab,s=make(.9,True);v=v/1000;fl=label(v[f].mean(1)*1000,s[f].mean(1));v,f,fl=crop(v,f,fl);v,f,s=compact(v,f,s);tv,tf,tm=tooth_mesh(1);tf=tf[:0];tm=tm[:0];wt=weights(v,s);tw=np.zeros((len(tv),NB));tw[:,names.index('B_Head')]=1;np.savez(O/'skinhigh.npz',v=np.vstack([v,tv]).astype('f4'),f=np.vstack([f,tf+len(v)]).astype('i4'),m=np.r_[fl,tm],w=np.vstack([wt,tw]).astype('f4'));print('high',len(f)+len(tf))
if __name__=='__main__':high() if len(sys.argv)>1 else main()
