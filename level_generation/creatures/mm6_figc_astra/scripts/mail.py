"""Fit ring rows in millimetres on the bind surface, independent of atlas cuts."""
import numpy as np
from scipy import sparse
from scipy.ndimage import map_coordinates, gaussian_filter
from texels import P
pitch=16.4
rise=8.2

def panels():
    d=np.load(P/'work/bound.npz')
    t,label=d['tri'],d['tag']
    p=d['v'][t]*1000.
    layout=np.zeros((*t.shape,2))
    sleeve=label=='Sleeve'
    chain=label=='Mail'
    mid=p.mean(1)
    zones={'Sleeve':sleeve,'Bib':(label=='Collar')&(mid[:,1]<0),'Nape':(label=='Collar')&(mid[:,1]>=0),'Hips':chain&(mid[:,2]>818)&(mid[:,2]<1100),
           'Thigh':chain&(mid[:,2]<=818)&(mid[:,2]>554),'Knee':chain&(mid[:,2]<=554)&(mid[:,2]>424)}
    patches=[(name,m&(mid[:,0]*side>=0)) for name,m in zones.items()
             for side in ([-1,1] if name in ['Thigh','Knee'] else [0])]
    for name,m in patches:
        x,y,z=p[m].transpose(2,0,1)
        if name=='Sleeve':
            u=np.arctan2(y-11,.912*(abs(x)-271)+.41*(z-1275))
            v=.912*(z-1275)-.41*(abs(x)-271)
        elif name in ['Thigh','Knee']:
            u=np.arctan2(abs(x)-np.interp(z,[420,520,643,778,817],[183,170,149,105,99]),y-6)
            v=z-540
        else:
            u=np.arctan2(x,-y)
            v=z-1450
        n={'Hips':58,'Bib':45,'Nape':45,'Sleeve':29,'Thigh':36,'Knee':28}[name]
        period=n*pitch
        u=u*period/(2*np.pi)
        # One vertex on both banks of the cut. Allow a full period between its copies.
        u+=period*np.round((u[:,:1]-u)/period)
        q=np.stack((u,v),axis=2)
        ids,idx=np.unique(t[m],return_inverse=True)
        idx=idx.reshape(-1,3)
        off=np.zeros_like(q)
        init=q.reshape(-1,2)[np.unique(t[m],return_index=True)[1]]
        off[:,:,0]=period*np.round((u-init[idx,0])/period)
        # Project triangle gradients onto rotations, then integrate them together on the mesh.
        a,b=(p[m,1:]-p[m,:1]).transpose(1,0,2)
        length=np.linalg.norm(a,axis=1)
        area=np.linalg.norm(np.cross(a,b),axis=1)
        base=np.stack([length,0*length,np.sum(a*b,1)/length,area/length],1).reshape(-1,2,2)
        grad=np.linalg.inv(base)@np.array([[-1,1,0],[-1,0,1]])
        sign=np.sign(np.median(np.linalg.det(grad@q)))
        if name in ['Sleeve','Thigh','Knee']:
            sign=np.where(x.mean(1)<0,1,-1)
        grad[:,1]*=np.asarray(sign).reshape(-1,1)
        w=np.sqrt(area)[:,None,None]
        G=sparse.coo_matrix(((grad*w).ravel(),(np.arange(len(idx)*2).repeat(3),idx.repeat(2,axis=0).ravel())),
                            shape=(len(idx)*2,len(ids))).tocsr()
        anchor=.015
        solve=sparse.linalg.factorized((G.T@G+anchor*sparse.eye(len(ids))).tocsc())
        for _ in range(60):
            J=grad@q
            c=J[:,0,0]+J[:,1,1]
            s=J[:,0,1]-J[:,1,0]
            r=np.stack([c,s,-s,c],1).reshape(-1,2,2)/np.hypot(c,s)[:,None,None]
            q=solve(G.T@((r-grad@off)*w).reshape(-1,2)+anchor*init)[idx]+off
        assert np.min(np.linalg.det(grad@q))>0,(name,t[m][np.linalg.det(grad@q)<=0][:8])
        layout[m]=q
        sv=np.linalg.svd(grad@q,compute_uv=False)
        stretch=np.maximum(sv[:,0],1/sv[:,1])
        order=np.argsort(stretch)
        p90=np.interp(.90,np.cumsum(area[order])/area.sum(),stretch[order])
        print(name,len(idx),'size factor p90',p90)
        assert p90<1.3
    # Narrow returns under the arm and at the ankle.
    edge=chain&(layout==0).all((1,2))
    layout[edge]=p[edge][:,:,[1,2]]
    return layout

def tile():
    # Two opposed rows. Tilt brings the left shank through the ring below it.
    v,u=np.mgrid[0:256,0:256]/256
    height=np.zeros_like(u)-4
    light=np.full_like(u,.024)
    for j in range(-1,4):
        sign=1 if j%2==0 else -1
        for i in range(-1,2):
            x=(u-i-.5*(j%2))*pitch
            y=(v*2-j)*rise
            t=x/7.12
            b=(y+.20*sign*x)/5.85
            d=(np.hypot(t,b)-1)*6.45/1.78
            h=np.sqrt(np.clip(1-d*d,0,1))
            bolt=np.exp(-((x-sign*5.7)**2+(y-2.37)**2)/.67)
            top=1.05*t+.34*b+1.3*h+.65*bolt
            hit=(top>height)&(h>0)
            shine=np.exp(-((d-.18*b+.12*t)/.44)**2)
            flash=np.exp(-((t-.52*sign)/.25)**2)
            value=.083+.30*h+.32*shine+.39*flash*shine+.45*bolt+.084*t+.078*b*sign
            light[hit]=value[hit]
            height[hit]=top[hit]
    # A staggered course in shadow is visible through the eyes of the foremost rings.
    behind=np.roll(light,(48,107),(0,1))
    light=np.maximum(light,.165+.19*behind)
    return np.stack([gaussian_filter(light,1.35,mode='wrap'),gaussian_filter(height.clip(-1),4,mode='wrap')])

def links(a,layout,f,xyz):
    q=layout[a['which']]
    delta=np.linalg.pinv(1000*(a['positions'][:,1:]-a['positions'][:,:1]))@(q[:,1:]-q[:,:1])
    origin=q[:,0]-np.einsum('ij,ijk->ik',a['positions'][:,0]*1000,delta)
    pattern=tile()
    out=np.empty((2,len(f)),'f')
    for start in range(0,len(f),300000):
        k=slice(start,start+300000)
        u,v=(origin[f[k]]+np.einsum('ij,ijk->ik',xyz[k],delta[f[k]])).T
        u+=.61*np.cos(.069*v+.042*u)+.31*np.sin(.22*u)
        v+=.64*np.sin(.062*u-.07*v)+.27*np.sin(.25*v)
        for j in range(2):
            out[j,k]=map_coordinates(pattern[j],[v*128/rise,u*256/pitch],mode='grid-wrap',order=1)
    return out

if __name__=='__main__':panels()
