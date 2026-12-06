"""Unwrap each native digit around the physical handle before withdrawing the fitted arm. Keep the sword in world space."""
from common import *
import os
from scipy.optimize import minimize
from scipy.ndimage import map_coordinates
from merge_head_material import compact
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
work=ROOT/'work/correction1';src=work/'checkpoint.glb';g=Glb(src);rig=gg.Glb(src);ids=rig.names
meshes=gg.load_meshes(rig);a=next(v for v in rig.doc['animations'] if v['name']=='Death')
anim=next(v for v in g.json['animations'] if v['name']=='Death');report={}
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
def settrack(i,path,v):
    if path=='rotation':
        v=R.from_matrix(v).as_quat()
        v[1:]*=np.cumprod(np.where((v[1:]*v[:-1]).sum(1)<0,-1.,1.))[:,None]
    target=dict(node=i,path=path);ch=next((x for x in anim['channels'] if x['target']==target),None)
    sampler=dict(input=ti,output=g.append_accessor(v,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR')
    if ch:anim['samplers'][ch['sampler']]=sampler
    else:anim['channels'].append(dict(target=target,sampler=len(anim['samplers'])));anim['samplers'].append(sampler)
def align(x,y):
    x,y=unit(x),unit(y);axis=np.cross(x,y);return R.from_rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis,axis=1),(x*y).sum(1))[:,None]).as_matrix()
def slerp(x,y,u):
    a=R.from_matrix(x);b=R.from_matrix(y);return (a*R.from_rotvec((a.inv()*b).as_rotvec()*u[:,None])).as_matrix()
keys=np.unique(np.concatenate([rig.accessor(s['input']).ravel() for s in a['samplers']]))
t=np.unique(np.r_[keys,np.linspace(.10,.245,145),np.linspace(.35,.47,145)].astype('f'));ti=g.append_accessor(t,'SCALAR')
W=rig.pose(a,t);sock=W[:,ids['Socket_Sword']]@np.linalg.inv(gg.C)
fields=[np.load(work/f'field{i}.npz') for i in range(4)]
vol=[f['field'][...,0].copy() for f in fields]
origin=fields[0]['origin'];step=float(fields[0]['step'])
for side,start,end in [('L',.10,.236),('R',.35,.456)]:
    end=float(os.getenv('A9_RETURN_'+side,str(end)))
    duration=float(os.getenv('A9_RELEASE_'+side,'.045' if side=='L' else '.03'))
    mark=np.argmin(abs(t-start));H=ids[f'B_{side}_Hand'];A=ids[f'B_{side}_UpperArm'];E=ids[f'B_{side}_Forearm']
    held=np.linalg.inv(sock[mark])@W[mark]
    dir=1 if side=='L' else -1
    def path(u):
        lift=smooth((u-.22)/.78)
        delta=lift[:,None]*np.array([.135,.016,-.022] if side=='L' else [-.045,-.145,-.005])
        if side=='R':
            delta[:,1]-=.0028*np.sin(np.pi*np.clip(u/.37,0,1))**2
            delta[:,0]+=.0028*np.sin(np.pi*np.clip((u-.34)/.32,0,1))**2
        return delta
    fingers={};rec={}
    for dig in '0124':
        root=ids[f'B_{side}_Finger{dig}'];nodes=[root]
        for j in nodes:nodes.extend(rig.nodes[j].get('children',[]))
        assert len(nodes)==3
        def matrices(u,theta):
            # Express every hinge in the common shaft frame. The root, middle and tip turn around their actual pivots.
            d=np.tile(np.eye(4),(len(u),1,1));d[:,:3,3]=path(u);mats=[d.copy()]
            for j,deg in zip(nodes,theta):
                pivot=held[j,:3,3];rot=R.from_euler('z',deg*smooth(u/.86),degrees=True).as_matrix()
                local=np.tile(np.eye(4),(len(u),1,1));local[:,:3,:3]=rot;local[:,:3,3]=pivot-rot@pivot
                d=d@local;mats.append(d.copy())
            return np.stack(mats,axis=1)
        sets=[]
        reuse=work/'release-curls.json'
        for l in (() if reuse.exists() else (0,1,2,3,5,6,7)):
            m=meshes[l];fc=m.faces[(m.weight([rig.nodes[root]['name']+'*'])[m.faces].max(1)>.38)]
            if not len(fc):continue
            uix,inv=np.unique(fc,return_inverse=True);fc=inv.reshape(-1,3)
            # Linear combination of homogeneous points under each hinge's rigid change.
            basis=np.zeros((len(uix),4,4));bind=held[m.skin_nodes]@m.bind
            for j in range(m.weights.shape[1]):
                bone=m.joints[uix,j];wt=m.weights[uix,j]
                loc=np.einsum('nij,nj->ni',bind[bone],np.c_[m.vertices[uix],np.ones(len(uix))])
                ix=np.array([nodes.index(b)+1 if b in nodes else 0 for b in m.skin_nodes[bone]])
                basis[np.arange(len(ix)),ix]+=wt[:,None]*loc
            bary=np.array([[1,0,0],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3,[0,1,0],[0,0,1]])
            data=np.einsum('bc,fcij->fbij',bary,basis[fc]).reshape(-1,4,4)
            take=np.unique(data.round(5).reshape(len(data),-1),axis=0,return_index=True)[1]
            sets.append((l%4,data[take]))
        u=np.linspace(.025,.98,16)
        def score(theta):
            mat=matrices(u,theta);loss=0
            for l,data in sets:
                pts=np.einsum('ukij,pkj->upi',mat[:,:,:3],data,optimize=True)
                signed=map_coordinates(vol[l],((pts.reshape(-1,3)-origin)/step).T,order=1,mode='nearest',prefilter=False).reshape(len(u),-1)
                depth=np.maximum(0,.00045-signed)*1000
                loss+=depth.max(1).mean() + .6*depth.max() + .22*np.mean(depth**2)
            return loss+.000085*np.sum(np.asarray(theta)**2)
        if reuse.exists():
            rec[dig]=json.loads(reuse.read_text())[side]['digits'][dig];theta=np.array(rec[dig]['degrees'])
        else:
            sign=dir*(-1 if dig=='0' else 1);bounds=[(-100,100)]*3
            seeds=[np.array([x,y,z])*sign for x in (10,30,50,75) for y in (0,25,55) for z in (0,25,50)]
            starts=sorted(seeds,key=score)[:2]
            opts=[minimize(score,x,method='Powell',bounds=bounds,options={'xtol':.8,'ftol':.004,'maxiter':6}) for x in starts]
            best=min(opts,key=lambda x:x.fun)
            theta=min([best.x,*starts],key=score);rec[dig]=dict(degrees=theta,loss=float(score(theta)))
        u=np.clip((t-start)/duration,0,1)
        target=matrices(u,theta)
        for k,j in enumerate(nodes):fingers[j]=sock@target[:,k+1]@held[j]
    u=np.clip((t-start)/duration,0,1)
    trans_start=start+duration*.72
    blend=smooth((t-trans_start)/(end-trans_start))
    orient_start=float(os.getenv('A9_TURN_'+side,'.173' if side=='L' else '.394'))
    orient=smooth((t-orient_start)/(end-orient_start))
    target=sock@held[H];target[:,:3,3]+=np.einsum('tij,tj->ti',sock[:,:3,:3],path(u))
    pos=target[:,:3,3]*(1-blend[:,None])+W[:,H,:3,3]*blend[:,None]
    if side=='L' and 'A9_LEFT_BYPASS' in os.environ:
        a0,a1=json.loads(os.getenv('A9_LEFT_WINDOW','[0.118,0.150]'))
        arc=np.sin(np.pi*np.clip((t-a0)/(a1-a0),0,1))**2
        pos+=np.einsum('tij,tj->ti',sock[:,:3,:3],arc[:,None]*np.asarray(json.loads(os.environ['A9_LEFT_BYPASS'])))
    if side=='R':
        # The outer guard tip passes the retreating claws as they turn back toward the corpse.
        arc=np.sin(np.pi*np.clip((t-.391)/.058,0,1))**2
        pos+=np.einsum('tij,tj->ti',sock[:,:3,:3],arc[:,None]*np.asarray(json.loads(os.getenv('A9_GUARD_ARC','[0,0,-0.032]'))))
    rot=slerp(target[:,:3,:3],W[:,H,:3,:3],orient)
    active=(t>start+1e-8)&(t<end);pos[~active]=W[~active,H,:3,3];rot[~active]=W[~active,H,:3,:3]
    hip,knee,ankle=[W[:,i,:3,3] for i in (A,E,H)]
    upper=knee-hip;lower=ankle-knee;axis=unit(pos-hip);distance=np.linalg.norm(pos-hip,axis=1)
    reachable=np.clip(distance,abs(np.linalg.norm(upper,axis=1)-np.linalg.norm(lower,axis=1))+1e-5,
                      np.linalg.norm(upper,axis=1)+np.linalg.norm(lower,axis=1)-1e-5)
    along=(reachable**2+(upper*upper).sum(1)-(lower*lower).sum(1))/(2*reachable)
    bend=unit(upper-(upper*axis).sum(1)[:,None]*axis)
    if side=='L':
        theta=np.deg2rad(float(os.getenv('A9_ELBOW_SWIVEL','0')))*np.sin(np.pi*np.clip((t-.10)/.062,0,1))**2
        bend=R.from_rotvec(axis*theta[:,None]).apply(bend)
    knew=hip+along[:,None]*axis+bend*np.sqrt(np.maximum(0,(upper*upper).sum(1)-along**2))[:,None]
    actual=hip+reachable[:,None]*axis
    dr1=align(upper,knew-hip);dr2=align(lower,actual-knew)
    if os.getenv('A9_ELBOW_HINGE')=='1':
        # Match the fitted hinge axis to the plane through shoulder, elbow and wrist.
        config=json.loads((ROOT/'gates-after.json').read_text())
        long=unit(knew-hip);hinge=dr1@W[:,A,:3,:3]@np.array(config['hands'][side]['elbow_hinge_axis'])
        normal=unit(np.cross(long,actual-knew));normal*=np.where((hinge*normal).sum(1)<0,-1.,1.)[:,None]
        hproj=unit(hinge-(long*hinge).sum(1)[:,None]*long)
        twist=np.arctan2((long*np.cross(hproj,normal)).sum(1),(hproj*normal).sum(1))
        gain=smooth((t-start)/.012)*smooth((end-t)/.012)
        dr1=R.from_rotvec(long*(twist*gain)[:,None]).as_matrix()@dr1
    dr1[~active]=np.eye(3);dr2[~active]=np.eye(3);actual[~active]=ankle[~active]
    # The planted grip, post-withdrawal arm and relaxed corpse retain their original local tracks.
    D={A:dr1@W[:,A,:3,:3],E:dr2@W[:,E,:3,:3],H:rot}
    for node,ww in fingers.items():
        parent=rig.parents[node]
        if side=='L' and os.getenv('A9_LOCAL_CURL')=='1':
            unwrapped_parent=fingers[parent][:,:3,:3] if parent in fingers else target[:,:3,:3]
            free=np.linalg.solve(W[:,parent,:3,:3],W[:,node,:3,:3])
            opened=np.linalg.solve(unwrapped_parent,ww[:,:3,:3])
            curl_start=float(os.getenv('A9_CURL_START',orient_start));curl=smooth((t-curl_start)/(end-curl_start))
            val=D[parent]@slerp(opened,free,curl)
        else:val=slerp(ww[:,:3,:3],W[:,node,:3,:3],orient)
        val[~active]=W[~active,node,:3,:3];D[node]=val
    for node,v in D.items():settrack(node,'rotation',np.linalg.solve(D.get(rig.parents[node],W[:,rig.parents[node],:3,:3]),v))
    hpar=W[:,E].copy();hpar[:,:3,3]=knew;hpar[:,:3,:3]=D[E];hpar[~active]=W[~active,E]
    # Forearm length includes the native welded wrist translation in the previous fit.
    settrack(H,'translation',np.linalg.solve(hpar[:,:3,:3],(actual-hpar[:,:3,3])[:,:,None])[:,:,0])
    if side=='R':
        hw=W[:,H].copy();hw[:,:3,:3]=rot;hw[:,:3,3]=actual;local=np.linalg.solve(hw,W[:,ids['Socket_Sword']])
        for prop,vals in [('rotation',local[:,:3,:3]),('translation',local[:,:3,3])]:settrack(ids['Socket_Sword'],prop,vals)
    report[side]=dict(digits=rec,max_reach_error_mm=float(np.linalg.norm(actual-pos,axis=1).max()*1000))
g.json,g.bin=compact(g.json,g.bin);g.write(work/'unhook.glb');save(work/'unhook.json',report)
