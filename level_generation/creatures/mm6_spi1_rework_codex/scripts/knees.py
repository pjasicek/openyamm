"""Find the smallest smooth leg swivel that clears neighboring tibiae and tarsi without lifting a planted tip."""
from common import *
from surface import *
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as R
from glb import Glb as Editor
src,dst=map(Path,sys.argv[1:]);m=Model(Glb(src));ed=Editor(src);s=surfaces(m)[0]
nodes=[n['name'] for n in m.glb.json['nodes']];ix=nodes.index
names=np.array([nodes[i] for i in m.joints]);dom=names[s.j[np.arange(len(s.w)),np.argmax(s.w,axis=1)]]
def norm(a):return np.linalg.norm(a,axis=-1,keepdims=True)
def unit(a):return a/np.maximum(norm(a),1e-12)
def basis(phase,n=12):
    eye=np.eye(n)
    return CubicSpline(np.linspace(0,1,n+1),np.vstack([eye,eye[0]]),bc_type='periodic')(phase)
def rotate(points,orig,axis,angle):
    v=points-orig;parallel=axis*(axis*v).sum(-1,keepdims=True);perp=v-parallel
    return orig+parallel+perp*np.cos(angle)+np.cross(axis,perp)*np.sin(angle)
balls={};rng=np.random.default_rng(20)
for side in 'LR':
 for i in range(1,5):
    l=f'{side}{i}';lst=[]
    for segment in ('Tibia','Tarsus'):
        name=segment+'_'+l;joint=list(names).index(name)
        tri=s.xyz[s.tri[(dom[s.tri[:,0]]==name)]]
        pts=(tri[:,None]*rng.dirichlet([1,1,1],(len(tri),25))[:,:,:,None]).sum(2).reshape(-1,3)
        pts=np.vstack([pts,tri.reshape(-1,3)])
        d=pts-pts.mean(0);axis=np.linalg.svd(d,full_matrices=False)[2][0];z=d@axis
        for sl in np.array_split(np.argsort(z),9):
            cloud=pts[sl];center=(cloud.min(0)+cloud.max(0))/2;rad=norm(cloud-center).max()
            lst.append((joint,center,rad))
    balls[l]=lst

report={}
for c in ['Walk2','Run2','Sprint']:
    end=m.clip_times(c)[-1];times=np.array(m.clip_times(c));ph=times/end
    whole=np.array([m.world(m.sample(c,t)) for t in times])
    rotations={}
    for side in 'LR':
        ls=[side+str(i) for i in range(1,5)]
        hip=whole[:,:,:,3][:,[ix('Femur_'+l) for l in ls],:3]
        knee=whole[:,:,:,3][:,[ix('Tibia_'+l) for l in ls],:3]
        ankle=whole[:,:,:,3][:,[ix('Tarsus_'+l) for l in ls],:3]
        tip=[];centers=[];radii=[]
        for l in ls:
            sel=np.flatnonzero(dom=='Tarsus_'+l);vid=sel[s.xyz[sel,1].argmin()];j=s.j[vid,s.w[vid].argmax()]
            skin=whole[:,m.joints[j]]@m.inverse_binds[j]
            tip.append(np.einsum('tij,j->ti',skin[:,:3],s.h[vid]))
            cc=[];rr=[]
            for j,pt,rad in balls[l]:
                sk=whole[:,m.joints[j]]@m.inverse_binds[j]
                cc.append(np.einsum('tij,j->ti',sk[:,:3],np.r_[pt,1]));rr.append(rad)
            centers.append(np.stack(cc,axis=1));radii.append(rr)
        tip=np.stack(tip,axis=1);axes=unit(tip-hip);centers=np.stack(centers,axis=1);radii=np.array(radii)
        B=basis(ph);n=B.shape[1];lo=.006
        original_axis=unit(ankle-hip)
        pole0=knee-hip-original_axis*((knee-hip)*original_axis).sum(-1,keepdims=True)
        reg=np.eye(4*n).reshape(4,n,4*n)
        D=np.concatenate([.002*np.eye(4*n),.004*np.diff(np.concatenate([reg,reg[:,:1]],axis=1),axis=1).reshape(-1,4*n)])
        def evaluate(x,jac):
            angles=(B@x.reshape(4,n).T)[:,:,None,None]
            pp=rotate(centers,hip[:,:,None],axes[:,:,None],angles)
            speed=np.cross(axes[:,:,None],pp-hip[:,:,None])
            result=[]
            for i,j in [(0,1),(1,2),(2,3),(0,2),(1,3)]:
                delta=pp[:,i,:,None]-pp[:,j,None,:]
                d=norm(delta)[...,0]-radii[i,:,None]-radii[j,None,:]
                # Sorted order keeps each residual and its derivative paired between steps.
                pair=np.argsort(d.reshape(len(ph),-1),axis=1)[:,:4]
                t=np.arange(len(ph))[:,None];u,v=np.unravel_index(pair,d.shape[1:]);d=d[t,u,v]-lo
                if jac:
                    direction=unit(delta[t,u,v]);gradient=np.zeros((len(ph),4,4,n))
                    gradient[:,:,i]=((direction*speed[t,i,u]).sum(-1)*(d<0))[:,:,None]*B[:,None]
                    gradient[:,:,j]=-((direction*speed[t,j,v]).sum(-1)*(d<0))[:,:,None]*B[:,None]
                    result.append(gradient.reshape(-1,4*n))
                else:result.append(np.minimum(d,0).ravel())
            for original,base,limit in [(pole0,0,.002),(ankle,hip,.06)]:
                pos=rotate(original,base,axes,angles[:,:,0]);err=pos[:,:,1]-limit
                if jac:
                    dy=np.cross(axes,pos-base)[:,:,1]*(err<0)
                    gradient=2*np.einsum('ti,ik,tn->tikn',dy,np.eye(4),B)
                    result.append(gradient.reshape(-1,4*n))
                else:result.append(2*np.minimum(err,0).ravel())
            result.append(D if jac else D@x)
            return np.concatenate(result)
        opt=least_squares(lambda x:evaluate(x,False),np.zeros(4*n),jac=lambda x:evaluate(x,True),bounds=(-.60,.60),max_nfev=70,ftol=1e-6)
        angle=B@opt.x.reshape(4,n).T
        print(c,side,round(opt.cost,5),np.round(np.degrees(angle).min(0),1),np.round(np.degrees(angle).max(0),1),flush=True)
        for i,l in enumerate(ls):
            j=ix('Femur_'+l);parent=m.parent[j]
            target=R.from_rotvec(axes[:,i]*angle[:,i,None])*R.from_matrix(whole[:,j,:3,:3])
            local=R.from_matrix(whole[:,parent,:3,:3]).inv()*target
            q=local.as_quat()
            for k in range(1,len(q)):
                if q[k]@q[k-1]<0:q[k]*=-1
            rotations[j]=q
        report[c+side]=dict(angles_deg=np.degrees(angle).round(3).tolist(),phase=ph.tolist(),cost=opt.cost)
    anim=ed.doc['animations'][m.clips[c]]
    for chan in anim['channels']:
        node=chan['target']['node']
        if node in rotations and chan['target']['path']=='rotation':
            sm=anim['samplers'][chan['sampler']]
            assert np.array_equal(ed.accessor(sm['input']),times)
            ed.set_accessor(sm['output'],rotations[node])
ed.save(dst);save(P/'review/knee-fit.json',report)
