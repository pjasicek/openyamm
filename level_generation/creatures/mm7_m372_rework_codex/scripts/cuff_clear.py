"""Fit wrist corrections within the moving bell sleeve, on actual intersecting triangle pairs."""
from common import *
from scipy.ndimage import gaussian_filter1d
from igl.copyleft.cgal import intersect_other
import igl
path=Path(sys.argv[1]);out=Path(sys.argv[2]);m=model(path);g=Glb(path)
pr=m.primitives[0];pos=pr['positions'];tri=pr['triangles'];names=np.array([v['name'] for v in m.glb.json['nodes']])
ni={v:i for i,v in enumerate(names)};dom=names[np.asarray(m.joints)[pr['joints'][np.arange(len(pos)),pr['weights'].argmax(1)]]]
lab=components(pos,tri);isg=lab==lab[np.argmin(abs(pos[:,1]-.65)+abs(pos[:,0]))]
lining=isg&(np.char.startswith(dom,'Sleeve')|np.array([any(k in s for k in ('UpperArm','Forearm','Hand','Finger')) for s in dom]))
hand=hands(pos,tri);rest=m.world({});rep={};ends={}
def submesh(ok):
    v,t=np.unique(tri[ok],return_inverse=True)
    return v,np.ascontiguousarray(t.reshape(-1,3),dtype=np.int64)
def channel(a,node):
    return next(s for ch in a['channels'] if ch['target']==dict(node=node,path='rotation') for s in [a['samplers'][ch['sampler']]])
for clip in (('Death','Hit','Fidget') if out.stem=='final' else ('Hit','Fidget','Death')):
    a=g.j['animations'][m.clips[clip]];rep[clip]={}
    for side,sign in [('L',1),('R',-1)]:
        pre='FHP '+side+' ';w=ni[pre+'Hand'];sampler=channel(a,w);ts=g.acc(sampler['input']);qs=g.acc(sampler['output'])
        previous=path.parent/'wrist.glb'
        if out.stem=='final' and clip!='Death' and previous.is_file() and previous.with_suffix('.wrist-fit.json').is_file():
            # Only reuse a wrist when its whole original clip, fitted mesh and inverse binds are identical.
            initial=Glb(path.parent/'mm7_m372.glb');prior=Glb(previous)
            assert initial.j['nodes']==g.j['nodes'] and initial.j['skins']==g.j['skins']
            for pi,gi in zip(initial.j['meshes'],g.j['meshes']):
                for x,y in zip(pi['primitives'],gi['primitives']):
                    assert np.array_equal(initial.acc(x['indices']),g.acc(y['indices']))
                    for attr in ('POSITION','JOINTS_0','WEIGHTS_0'):
                        assert np.array_equal(initial.acc(x['attributes'][attr]),g.acc(y['attributes'][attr]))
            old=initial.j['animations'][m.clips[clip]]
            assert old['channels']==a['channels'] and all(np.array_equal(initial.acc(x[key]),m.glb.accessor(y[key]).reshape(initial.acc(x[key]).shape)) for x,y in zip(old['samplers'],a['samplers']) for key in ('input','output'))
            fitted=channel(prior.j['animations'][m.clips[clip]],w)
            g.put(sampler['output'],prior.acc(fitted['output']))
            receipt=json.loads(previous.with_suffix('.wrist-fit.json').read_text())
            rep[clip][side]=dict(receipt[clip][side],identical_inputs=True);continue
        wrist=rest[w,:3,3];ax=unit(rest[ni[pre+'Middle1'],:3,3]-wrist)
        across=unit(rest[ni[pre+'Index1'],:3,3]-rest[ni[pre+'Pinky1'],:3,3]);normal=unit(np.cross(ax,across))
        axes=np.array([across,normal])@rest[w,:3,:3]
        hv,hf=submesh(hand[tri[:,0]]&(pos[tri[:,0],0]*sign>0)&(((pos-wrist)@ax)[tri]>0).all(1))
        sv,sf=submesh(lining[tri].any(1)&(pos[tri].mean(1)[:,0]*sign>0))
        subtree={w};todo=[w]
        while todo:
            children=g.j['nodes'][todo.pop()].get('children',[]);subtree.update(children);todo.extend(children)
        weights=pr['weights'][hv]*np.isin(np.asarray(m.joints)[pr['joints'][hv]],list(subtree))
        homogeneous=np.c_[pos[hv],np.ones(len(hv))]
        frame=[]
        for t in ts:
            world=m.world(m.sample(clip,t));pts=m.skinned_positions(world)[0][0];mat=world[m.joints]@m.inverse_binds
            dynamic=np.einsum('vk,vkij,vj->vi',weights,mat[pr['joints'][hv]],homogeneous)[:,:3]-weights.sum(1)[:,None]*world[w,:3,3]
            rot=world[w,:3,:3];h=(pts[hv]-world[w,:3,3])@rot;b=(pts[sv]-world[w,:3,3])@rot
            dynamic=dynamic@rot
            radius=np.max(np.linalg.norm(h-dynamic,axis=1)+np.linalg.norm(dynamic,axis=1))+.004
            faces=b[sf];dist=np.maximum(0,np.maximum(faces.min(1),-faces.max(1)))
            keep=sf[np.linalg.norm(dist,axis=1)<=radius];assert len(keep)
            vi,inds=np.unique(keep,return_inverse=True);b=np.ascontiguousarray(b[vi]);faces=np.ascontiguousarray(inds.reshape(-1,3))
            tree=igl.AABB();tree.init(b,faces)
            frame.append((h,dynamic,b,faces,tree,rot[1,:],world[w,1,3]))
        def clear(i,rv,margin=False):
            h,d,b,faces,tree,vertical,height=frame[i];q=np.ascontiguousarray(h+d@(Rotation.from_rotvec(rv).as_matrix()-np.eye(3)).T)
            if (q@vertical+height).min() < -.0005 or len(intersect_other(q,hf,b,faces,True,True)[0]):return False
            if margin:return tree.squared_distance(b,faces,q)[0].min()>.002**2
            return True
        zero=np.zeros(3);bad=sum(not clear(k,zero) for k in range(len(ts)))
        if not bad:
            rep[clip][side]=dict(before=0,after=0)
            if clip=='Death':ends[side]=qs[-1]
            continue
        rv=np.array([zero,*[np.deg2rad(ang)*(np.cos(theta)*axes[0]+np.sin(theta)*axes[1]) for ang in (9,18,28,40,52,64) for theta in np.arange(12)*np.pi/6]])
        # Choose a smooth path through feasible wrist rotations. Penalise a crossed surface before angular cost.
        jump=np.square(np.linalg.norm(rv[:,None]-rv[None],axis=2))*24
        route=[];cost=np.square(np.linalg.norm(rv,axis=1))*1000
        hits=[];n=len(ts)
        for k in range(n):
            ok=np.array([clear(k,angle,True) for angle in rv])
            exact=np.array([clear(k,rv[j]) if not v else True for j,v in enumerate(ok)])
            local=np.where(ok,0,np.where(exact,2,1000))+np.sum(rv*rv,axis=1)*.12
            if k==0 or k==n-1 and clip!='Death':local[1:]+=1000
            graph=cost[:,None]+jump;prev=graph.argmin(0);cost=local+graph[prev,np.arange(len(rv))];route.append(prev)
        selected=[];j=cost.argmin()
        for prev in reversed(route):selected.append(j);j=prev[j]
        rotations=rv[np.array(selected[::-1])]
        fitted=gaussian_filter1d(rotations,1.8,axis=0,mode='nearest');fitted[0]=0
        if clip!='Death':fitted[-1]=0
        for it in range(3):
            missed=np.array([not clear(k,r) for k,r in enumerate(fitted)])
            if not missed.any():break
            influence=gaussian_filter1d(missed.astype(float),1,mode='nearest');gain=np.minimum(1,influence*2)
            fitted+=(rotations-fitted)*gain[:,None]
        missed=[k for k,r in enumerate(fitted) if not clear(k,r)]
        new=(Rotation.from_quat(qs)*Rotation.from_rotvec(fitted)).as_quat()
        new*=np.where(np.sum(new*qs,axis=1,keepdims=True)<0,-1.,1.)
        g.put(sampler['output'],new)
        if clip=='Death':ends[side]=new[-1]
        rep[clip][side]=dict(before=bad,after=len(missed),authored_keys=n,remaining_keys=missed,max_degrees=float(np.rad2deg(np.linalg.norm(fitted,axis=1)).max()))
        print(clip,side,rep[clip][side],flush=True)
for side,q in ends.items():
    sm=channel(g.j['animations'][m.clips['Dead']],ni['FHP '+side+' Hand']);g.put(sm['output'],np.tile(q,(len(g.acc(sm['input'])),1)))
g.save(out);out.with_suffix('.wrist-fit.json').write_text(json.dumps(rep,indent=2))
