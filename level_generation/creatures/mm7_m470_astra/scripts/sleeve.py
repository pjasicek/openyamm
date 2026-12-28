"""How much of the sleeve's opening the arm fills: width of the arm 15 mm outside the rim and of the rim itself, seen from the two sides, per frame. sleeve.py [Clip:frame:side ...]"""
from shape import *
L_=A(labels)
def fill(R,pos,skin,side,s):
    x=np.einsum('vj,vja->va',skin,np.einsum('jab,vjb->vja',R,verts[:,None]-rest[None])+pos); a='B_'+side+'_'; e,w=pos[names.index(a+'Forearm')],pos[names.index(a+'Hand')]; d=unit(w-e); l=np.linalg.norm(w-e); E=R[names.index(a+'Forearm')]; db=unit(joints[a+'Hand']-joints[a+'Forearm']); u=E@unit(np.cross(db,Z))*-s; o=np.cross(d,u); out=[]
    T=tri[:len(f)][np.isin(L_[tri[:len(f)][:,0]],[side+'Arm'])]; q=x[T]-e; h=q@d; cut=(.098*l-15); p=[]
    for i in range(3):
        j=(i+1)%3; m=(h[:,i]-cut)*(h[:,j]-cut)<0; k=(cut-h[m,i])/(h[m,j]-h[m,i]); p.append(q[m,i]+k[:,None]*(q[m,j]-q[m,i]))
    p=np.vstack(p); p=p[np.linalg.norm(p-cut*d,axis=1)<95]; rim=x[L_==side+'Cuff']-e; rim=rim[abs(rim@d-.12*l)<12]
    return [(np.ptp(p@b)/np.ptp(rim@b)).round(2) for b in (u,o)],[(p@b).round(0).min().tolist() for b in (u,o)]+[(p@b).round(0).max().tolist() for b in (u,o)],[(rim@b).min().round().tolist() for b in (u,o)]
if __name__=='__main__':
    c=np.load(W/'clips.npz')
    for n,i,side in (('Standing',0,'R'),('Attack',21,'L'),('Attack',13,'R'),('Attack',9,'R'),('Attack',26,'L'),('Death',18,'R'),('Dead',0,'R'),('Dead',0,'L'),('Walking',15,'R'),('Fidget',30,'L')): print(n,i,side,'arm / sleeve from the ring edge side and across',*fill(c[n+'|R'][i],c[n+'|p'][i],skin,side,1 if side=='L' else -1))
