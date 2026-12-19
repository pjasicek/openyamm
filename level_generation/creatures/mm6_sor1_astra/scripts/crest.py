"""Pose each stiff crest on the same frame's cap, in clavicle space."""
import sys,json,numpy as np
from pathlib import Path
from mathutils import Quaternion
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parents[1]
W=P/'work/s2'
s=json.loads((P/'work/sections.json').read_text())
d=np.load(W/'rig.npz')
tri=d['tri']
jw=d['weights']
jj=d['joints']
T=np.c_[d['v'],np.ones(len(jj))]
names=d['names'].tolist()
def mesh(x,f):return BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)
def rot(w):
    return np.array(Quaternion(w,np.linalg.norm(w)).to_matrix()) if np.linalg.norm(w)>1.e-7 else np.eye(3)
chest=names.index('Bip01 Spine3')
def floor_ok(z,R,a):return (z@R[2]+a[2]).min()>.3
def frame(g,i):
    side='LR'[i]
    b=names.index(side+' Wing')
    row=s['wings'][1-i]
    sign=np.array([1-2*i,1,1])
    origin=sign*[145,0,1438]
    cv=names.index('Bip01 '+side+' Clavicle')
    a=g[cv,:3,:3]@origin+g[cv,:3,3]
    R=g[chest,:3,:3]*sign
    sub=np.flatnonzero(~np.isin(np.arange(len(T)),s['wings']) & ((T[:,2]>1180)|(np.arange(len(T))>=s['arms'])))
    m=np.einsum('nk,nkij->nij',jw[sub],g[jj[sub],:3])
    x=np.zeros((len(T),3))+1e4
    x[sub]=(np.einsum('nij,nj->ni',m,T[sub])-a)@R
    f=tri[(np.abs(x[tri])<330).all((1,2))]
    if i:f=f[:,::-1]
    tree=mesh(x,f.tolist())
    cap=mesh(x,f[np.isin(d['tags'][(np.abs(x[tri])<330).all((1,2))],['Robe','Sleeve'])].tolist())
    wt=tri[np.isin(tri[:,0],row)]-row[0]
    v=(T[row,:3]-origin)*sign
    # Test the lining, the boundary and midpoints of the longest edges.
    edges=np.unique(np.sort(wt[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)),axis=0)
    edges=edges[np.linalg.norm(v[edges[:,1]]-v[edges[:,0]],axis=1)>26]
    cloud=np.vstack((v,v[edges].mean(1)))
    cloud=np.vstack((cloud,v[[60,74]]*.5+v[[105,119]]*.5))
    ends=[60,74,105,119]
    tip=np.array([.92,.14,.36])
    tip/=np.linalg.norm(tip)
    def fit(seed,target,show=False,steps=32):
        u=seed.copy()
        goal=np.array(target,float)
        def points(u):
            return (cloud*u[6:])@rot(u[3:6]).T+u[:3]
        best=None
        for it in range(steps):
            z=points(u)
            hits=[tree.find_nearest(y) for y in z.tolist()]
            n=np.array([h[1][:] for h in hits])
            vec=z-np.array([h[0][:] for h in hits])
            ds=np.array([h[3] for h in hits])*np.sign((vec*n).sum(1))
            for j in ends:
                point,nn,_,dist=cap.find_nearest(z[j])
                if ds[j]>0:
                    n[j]=(z[j]-point)/max(.01,dist)
                    ds[j]=dist
            j=60+ds[60:75].argmin()
            hits=tree.overlap(mesh(z[:120],wt.tolist()))
            axis=z[52]-z[7]
            axis/=np.linalg.norm(axis)
            angle=np.degrees(np.arccos(np.clip(axis@tip,-1,1)))
            score=np.linalg.norm((u-goal)*[.5,.5,.5,34,40,38,100,100,160])
            score+=max(ds[ends])*2+max(0,max(ds[ends])-14)*30+max(0,ds[j]-3.4)*20+max(0,angle-34)*30
            if hits or not floor_ok(z,R,a) or ds[j]<0 or ds[ends].min()<0:score+=500+len(hits)*10
            if ds.min()<-2 and not hits and ds[j]>0:score+=25
            if not hits and .35<ds[j]<3.55 and ds[ends].min()>.3 and ds[ends].max()<14.65 and angle<32 and floor_ok(z,R,a):
                return score,u.copy(),ds[ends].round(1),ds[j],angle,len(hits),z
            if best is None or score<best[0]:best=(score,u.copy(),ds[ends].round(1),ds[j],angle,len(hits),z)
            if show and it%5==0:print(it,round(score),u.round(2),ds[ends].round(1),round(ds.min(),1),round(angle,1),len(hits))
            J=np.stack([(points(u+q)-z)*1e4 for q in np.eye(9)*1e-4],axis=2)
            grad=(J*n[:,:,None]).sum(1)
            err=np.minimum(0,ds-2.1)
            w=np.where(ds<2.8,9.,0.)
            err[ends]=ds[ends]-[2.,2.,12.8,12.8]
            w[ends]=np.where(ds[ends]<1.35,12,[2,2,6,6])
            err[j]=ds[j]-2
            w[j]=6
            w0=np.array([.26,.26,.26,16,19,30,88,40,58])
            bound=np.array([[-100,-100,-100,-1.4,-.78,-.9,.60,.64,.76],[160,160,160,1.4,.15,.9,1.05,1.,1.05]])
            dev=u-np.clip(u,*bound)
            # Limit direction in chest space even when the sleeve is vertical.
            direction=(J[52]-J[7])
            direction=(tip-(axis@tip)*axis)@direction/np.linalg.norm(z[52]-z[7])
            floor=z@R[2]+a[2]
            j0=floor.argmin()
            jac=np.vstack((grad*w[:,None],np.diag(w0),np.diag(480*(abs(dev)>0)),
                           direction*(900 if angle>30 else 0),R[2]@J[j0]*(10 if floor[j0]<3 else 0)))
            r=np.r_[err*w,(u-goal)*w0,dev*480,min(0,axis@tip-.865)*900,min(0,floor[j0]-2)*10]
            damp=np.array([.44,.44,.44,37,37,37,35,35,35])
            step=np.linalg.solve(jac.T@jac+np.diag(damp*damp),jac.T@r)
            u-=step*min(.68,16/max(.01,np.linalg.norm(step[:3])),.16/max(.01,np.linalg.norm(step[3:])))
            if np.linalg.norm(step*damp)<.04:break
        return best
    def output(u):
        m=np.eye(4)
        m[:3,:3]=R@(rot(u[3:6])*u[6:])*sign
        m[:3,3]=a+R@u[:3]-m[:3,:3]@origin
        return m
    return fit,output
start=np.array([0.,0.,3.,0.,0.,0.,1.,.84,1.])
def plan(g,i):
    R=g[chest,:3,:3]*[1-2*i,1,1]
    elbow=names.index('Bip01 '+'LR'[i]+' Forearm')
    arm=names.index('Bip01 '+'LR'[i]+' UpperArm')
    def anchor(b):return (g[b]@d['bind'][b])[:3,3]
    x,y,z=(anchor(elbow)-anchor(arm))@R/230
    lift=np.clip((z+.55)/1.31,0,1)
    lift=lift*lift*(3-2*lift)
    back=np.clip((.78-x)/.41,0,1)
    neutral=np.array([23.71,16.13,7.38,-.148,-.009,.107,.997,.729,.985])
    high=np.array([20.,27.,21.,-.24,-.1,.07,1,.70,.99])
    apex=np.array([4.,72.,-5.,-.71,-.25,.25,.86,.657,.87])
    return neutral+(high+(apex-high)*back-neutral)*lift
def solve(name):
    G=np.load(P/'work/pre4/work/s2'/(name+'_bake.npy'))
    Q=[]
    gaps=np.zeros((len(G),2))
    for i in [0,1]:
        prev=start
        for k,g in enumerate(G):
            goal=plan(g,i)
            fit,output=frame(g,i)
            seed=goal
            if name=='Dead':seed=np.load(P/'work/crest_Death.npy')[i,-1]
            score,u,dist,gap,angle,n,z=fit(seed,goal)
            if score>170 or n or max(dist)>14.9 or gap>3.9:
                for trial in [prev,[0,71,-8,-.64,-.2,.35,.85,.58,.87],[8,61,8,-.52,-.29,.32,.98,.67,1],
                              [30,88,-35,-.94,-.45,.21,.92,.72,.92],[0,-86,-7,.85,-.48,-.03,.98,.64,.98]]:
                    alt=fit(np.array(trial),goal)
                    if alt[0]<score:score,u,dist,gap,angle,n,z=alt
                    if score<110:break
            if gap>3.9 or n or max(dist)>15 or angle>33 or gap<0 or (k and np.linalg.norm((u-prev)*[1,1,1,120,120,120,100,100,100])>24):
                print(name,k,i,round(score),u.round(2),dist,round(gap,2),round(angle,2),n,flush=True)
            Q.append(u)
            prev=u
            g[names.index('LR'[i]+' Wing')]=output(u)
            gaps[k,i]=gap
    np.save(P/f'work/crest_{name}.npy',np.array(Q).reshape(2,-1,9))
    np.save(W/(name+'_bake.npy'),G)
    (W/(name+'.seats.json')).write_text(json.dumps(gaps.ravel().tolist()))
    print(name,'done',gaps.min(),gaps.max(),flush=True)
def soften(name):
    G=np.load(W/(name+'_bake.npy'))
    path=P/f'work/crest_{name}.npy'
    Q=np.load(path)
    gaps=np.zeros((len(G),2))
    for i in [0,1]:
        raw=Q[i].copy()
        for k,g in enumerate(G):
            seed=np.average(raw[np.clip(k+np.arange(-4,5),0,len(G)-1)],weights=[1,3,6,9,10,9,6,3,1],axis=0)
            if name=='Dead':seed=np.load(P/'work/crest_Death.npy')[i,-1]
            if k in (0,len(G)-1) and name not in ['Dead','Death']:seed=raw[k]
            fit,output=frame(g,i)
            best=fit(seed,seed,steps=15)
            def grade(result):
                score,u,dist,gap,angle,n,z=result
                return score+np.linalg.norm((seed-u)*[2,2,2,170,170,170,160,160,160])+400*(n>0 or angle>33.8 or gap>3.9)
            if grade(best)>52:
                for j in [0,-1,1,-2,2,-4,4]:
                    other=fit(raw[np.clip(k+j,0,len(G)-1)],seed,steps=13)
                    if grade(other)<grade(best):best=other
                    if grade(best)<47:break
            score,u,dist,gap,angle,n,z=best
            if gap>3.95 or n or max(dist)>15 or angle>34.5 or gap<0:print('CHECK',name,i,k,gap,n,dist,angle)
            Q[i,k]=u
            g[names.index('LR'[i]+' Wing')]=output(u)
            gaps[k,i]=gap
    np.save(path,Q)
    np.save(W/(name+'_bake.npy'),G)
    (W/(name+'.seats.json')).write_text(json.dumps(gaps.ravel().tolist()))
    print(name,'smooth',gaps.min(),gaps.max(),flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    if args and args[0]=='smooth':
        for name in args[1:]:soften(name)
    else:
        for name in args or json.loads((W/'clips.json').read_text()):
            solve(name)
            soften(name)
