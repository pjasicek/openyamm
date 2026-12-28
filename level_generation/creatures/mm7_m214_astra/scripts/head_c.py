"""Review 5, in bind millimetres. Keep all surviving UV corners in place."""
from raster import P
import numpy as np
from scipy.optimize import minimize
from scipy.spatial import cKDTree
from shading import finish

work=P/'work'
src=work/'bind_b3'
g=dict(np.load(src/'rig.npz'))
# B3 appended nine overlapping caps. Retire only those charts.
assert g['f'][-90:].min()==6091 and g['f'][:-90].max()==6090
for k in ('v','n','w','part'):g[k]=g[k][:6091]
for k in ('f','mat'):g[k]=g[k][:-90]
v=g['v']*1000
f=g['f']
mt=g['mats'][g['mat']]
tags=g['parts'][g['part']]
X,y,z=v.copy().T
x=abs(X)
def ga(d,s):return np.exp(-(d/s)**2)
def ramp(a,b,t):return np.clip((t-a)/(b-a),0,1)
def unit(d):return d/np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-10)
head=(tags=='Head')|(tags=='Neck')
# Define the mandibular angle and indent the throat behind the chin.
jaw=head*ga(z-1542-.32*y,13)*ga(y+17,43)*ramp(17,42,x)
v[:,0]+=np.sign(X)*(5.35*jaw-2.0*head*ga(z-1520,13)*ga(y+12,27))
v[:,2]-=1.9*jaw
v[:,1]+=head*ga(z-1502,16)*ga(y+52,24)*ga(x,35)*8
v[:,2]+=head*ga(z-1507,10)*ga(y+56,21)*2.1
eye=head*ga(z-1610,12)*ga(x-31,22)*ramp(-55,-78,y)
v[:,2]-=.16*(z-1610-.06*(x-31))*eye
v[:,2]-=.24*(z-1547)*head*ga(z-1547,12)*ramp(-85,-101,y)*ga(x,20)
v[:,1]+=1.7*head*ga(z-1545,8)*ramp(-85,-101,y)
# Raise the inner slope, soften the cap of the deltoid. Pin x=214.
upper=(z>1390)&(z<1510)&(x<214)&(abs(y)<72)
shoulder=upper*ramp(1400,1460,z)*ramp(35,63,x)*ramp(214,191,x)*ga(y+9,51)
v[:,2]+=shoulder*(12*ga(x-72,46)-7*ga(x-162,39))
v[:,1]+=shoulder*2.7*ga(x-170,34)*ga(y+40,21)
print('outer shoulder',v[1187], 'mandibular angle',v[190])
hair=np.unique(f[mt=='Hair'])
cap=hair[hair<4099]
locks=hair[hair>=4099]
# Broad uneven volumes on the one shared scalp surface.
for p,w,h in [((-34,-61,1728),30,6),((42,-25,1730),36,5),((-73,29,1685),30,5),
              ((74,48,1655),32,4),((9,79,1687),38,6),((-27,87,1596),25,6)]:
    v[cap]+=g['n'][cap]*ga(np.linalg.norm(v[cap]-p,axis=1),w)[:,None]*h
v[cap,1]-=ga(z[cap]-1681,37)*ramp(-50,-93,y[cap])*5
# Narrow free ends. Sink their broad proximal rings under the continuous scalp.
for i,j,h in [(4099,4120,5),(4120,4140,7),(4140,4155,2),(4155,4170,-4),(4170,4186,0),
              (4186,4201,4),(4201,4217,0)]:
    a=v[i:j]
    u=ramp(a[:,2].min(),a[:,2].max(),a[:,2])
    if i<4186:
        a[:,1]+=1.8+10*u
        if i in (4099,4120,4140):
            # Fit each ring to the measured centre of the painted curl in the
            # registered front view. Thin the last ring in depth as well.
            if i==4120:a[:,2]+=10*(1-u)
            rings={
                4099:[(8,13,16,-111,20),(13,18,24.3,-113,6),(18,21,23.7,-104,1.1)],
                4120:[(7,12,-27,-112,15),(12,17,-23.3,-111,6),(17,20,-17.4,-104,1.3)],
                4140:[(7,12,-48.3,-102,11),(12,15,-45.9,-99,1.2)]
            }
            for start,end,cx,cy,width in rings[i]:
                ring=a[start:end,:2]
                ring[:]=(ring-np.mean(ring,axis=0))*[width/np.ptp(ring[:,0]),min(.8,width/np.ptp(ring[:,1]))]+[cx,cy]
        else:
            a[:,1]+=8*(1-u)
            a[:,0]*=.97
    else:a[:,0]*=1-.08*u
    a[:,2]+=h*(1-u)**2
# Limit dihedrals on the continuous hair, with a least-movement penalty.
tri=f[(mt=='Hair')&(f.max(1)<4099)]
assert np.array_equal(np.unique(tri),cap)
tri=np.searchsorted(cap,tri)
edges={}
for i,t in enumerate(tri):
    for a,b in zip(t,np.roll(t,1)):edges.setdefault(tuple(sorted((a,b))),[]).append(i)
l,r=np.array([p for p in edges.values() if len(p)==2]).T
base=v[cap].copy()
def energy(flat,weight,report=False):
    a,b,c=flat.reshape(-1,3)[tri].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    n=unit(cross)
    dots=np.sum(n[l]*n[r],axis=1)
    if report:print('continuous scalp',len(l),'internal edges max degrees',np.degrees(np.arccos(dots.min())), 'over 35',sum(dots<np.cos(np.radians(35))))
    err=np.maximum(0,np.cos(np.radians(33))-dots)
    dn=np.zeros_like(n)
    np.add.at(dn,l,-weight*err[:,None]*n[r])
    np.add.at(dn,r,-weight*err[:,None]*n[l])
    dcross=(dn-n*np.sum(n*dn,axis=1,keepdims=True))/np.linalg.norm(cross,axis=1)[:,None]
    db=np.cross(c-a,dcross)
    dc=np.cross(dcross,b-a)
    grad=flat.reshape(-1,3)-base
    val=(np.sum(grad**2)+weight*sum(err**2))*.5
    for i,d in zip(tri.T,(-db-dc,db,dc)):np.add.at(grad,i,d)
    return val,grad.ravel()
p=base.ravel()
energy(p,0,True)
for weight in (500,30000):
    p=minimize(energy,p,args=(weight,),jac=True,method='L-BFGS-B',options=dict(maxiter=500)).x
energy(p,0,True)
v[cap]=p.reshape(-1,3)
print('maximum rounding mm',np.linalg.norm(v[cap]-base,axis=1).max())
d=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
assert np.linalg.norm(d,axis=1).min()>1e-5
n=np.zeros_like(v)
for i in f.T:np.add.at(n,i,unit(d))
n=finish(unit(n),f,mt)
_,near=cKDTree(v[cap]).query(v[locks],4)
n[locks]=unit(.08*n[locks]+.92*n[cap][near].mean(1))
changed=(v!=g['v']*1000).any(1)
g['v'][changed]=v[changed]/1000
g['n']=n
np.savez(work/'rig.npz',**g)
for group in ('Body','Head'):
    q=dict(np.load(src/f'geo_{group}.npz'))
    for k in ('tri','part','uv','f'):q[k]=q[k][:sum(q['tri']<len(f))]
    assert np.array_equal(q['f'],f[q['tri']])
    q.update(v=g['v'],n=n[q['f']])
    np.savez(work/f'geo_{group}.npz',**q)
    print(group,len(q['tri']),'B3 faces with identical UVs')
