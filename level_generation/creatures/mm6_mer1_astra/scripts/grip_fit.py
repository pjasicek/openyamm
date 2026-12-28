"""Fit closing angles against the grip in wrist coordinates. Only the metal-free straight portion of the club is used."""
from motion import *
from scipy.optimize import least_squares
idx=np.flatnonzero(lab=='R_Palm')
p=V[idx]
j,w=J[idx],W[idx]
w0=np.array(names)[j[np.arange(len(w)),w.argmax(1)]]
groups=[np.char.startswith(w0,'R_'+s) for s in ['Hand','Thumb','Finger0','Finger1','Finger2','Finger3']]
centres=[np.r_[32.5,-65]]
seed=np.array([44,-63,60,64,59,39,49,49,49,49,48,48,48,48,29,-5,-11,28,6,-11,8,7,-31])
def solve(a,trace=False):
    matrix=np.zeros((len(names),3,4))
    hand=pos['R_Hand']
    matrix[names.index('R_Hand')]=np.column_stack([I,-hand])
    for k in range(5):
        rm=I
        q=np.zeros(3)
        last=hand
        for b in range(3):
            key='R_'+('Thumb' if k==4 else 'Finger'+str(k))+str(b)
            pt=pos[key]
            q+=rm@(pt-last)
            last=pt
            if k==4:
                rm=axis(down,a[14+3*b:17+3*b])
            else:rm=rm@Y(-a[2+k+4*b])
            matrix[names.index(key)]=np.column_stack([rm,q-rm @ pt])
    world=np.einsum('nk,nkab,nb->na',w,matrix[j],np.c_[p,np.ones(len(p))])
    d=np.linalg.norm(world[:,[0,2]]-a[:2],axis=1)-16
    def soft(r):
        rmin=r.min()
        return rmin-np.log(np.exp((rmin-r)*1.8).sum())/1.8
    costs=[(a-seed)/np.r_[4,5,np.ones(12)*10,np.ones(9)*5],np.minimum(0,d+1.9)*4]
    for k,sub in enumerate(groups):
        contact=soft(d[sub])
        costs.append(np.r_[contact+1.6])
        if k:
            tip=sub&np.char.endswith(w0,'2')
            costs.append(np.r_[soft(d[tip])+1.3]*1.3)
        if trace:print(k,d[sub].min(), 'tip',d[tip].min() if k else '-')
    tip=world[w0=='R_Thumb2']
    for name in ('R_Finger02','R_Finger12'):
        sample=world[w0==name]
        sep=np.linalg.norm(tip[:,None]-sample,axis=2)
        costs.append(np.r_[soft(sep)+.12]*3)
        if trace: print(name,sep.min().round(1),tip.mean(0).round(1),sample.mean(0).round(1))
    return np.concatenate(costs)
result=least_squares(solve,seed,max_nfev=40)
print(result.x.round(2))
solve(result.x,True)
