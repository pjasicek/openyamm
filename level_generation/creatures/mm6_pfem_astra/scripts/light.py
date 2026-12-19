"""Simplify directly from PeasantF1 LOD0. Preserve seam pairs, bind positions and original skin rows."""
import ctypes as ct
import hashlib,sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from pathlib import Path
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
roles=['Standing','Walking','Running','Fidget','Attack','Hit','Death','Dead']
bound=np.load(work/'bound.npz')
V=bound['v'][:,[0,2,1]]*[1,1,-1]
source=work/'before_light/mm6_pfem_astra.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='48450c829bfbda396d632b028583f298c986f2c0971848999e889b8d7c99c298'
shared=P.parent/'lod_repair_claude/scripts'
folder=work/'light'
out=P/'review/lods'
poses=[('Standing',0,0,0),('Walking',13,0,0),('Walking',14,0,0),('Running',10,0,0),
       ('Attack',15,0,0),('Standing',0,60,0)]
def joint_ids(g):
    # The plait follows Head. Rotate each joint subtree around the current look pivot.
    joints=g.json['skins'][0]['joints']
    def descendants(node):
        yield joints.index(node)
        for child in g.json['nodes'][node].get('children',[]):
            yield from descendants(child)
    return [list(descendants(next(j for j in joints if g.json['nodes'][j]['name']==b))) for b in ['Neck','Head']]

def attr(g,mesh,key):
    return np.vstack([g.accessor(pr['attributes'][key]) for pr in mesh['primitives']])

def palette(actor,chain,clip,frame,yaw,pitch):
    world=actor.world(actor.sample(clip,frame/30))[actor.joints]
    # In glTF the actor faces +Z. Apply the same world rotation twice, each time about the moved pivot.
    if yaw or pitch:
        turn=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
        half=Rotation.from_rotvec(.5*turn.as_rotvec()).as_matrix()
        for subset in chain:
            origin=world[subset[0],:3,3].copy()
            world[subset,:3,:3]=half@world[subset,:3,:3]
            world[subset,:3,3]=(world[subset,:3,3]-origin)@half.T+origin
    return (world@actor.inverse_binds)[:,:3]

def posed(g,level,frames,matrices=None):
    actor=Model(g)
    mesh=g.json['meshes'][level]
    v=attr(g,mesh,'POSITION')
    j=attr(g,mesh,'JOINTS_0').astype(int)
    weights=attr(g,mesh,'WEIGHTS_0')
    h=np.column_stack([v,np.ones(len(v))])
    xyz=[]
    if matrices is None:matrices=(palette(actor,joint_ids(g),*args) for args in frames)
    for mat in matrices:
        skin=np.einsum('vi,vijk->vjk',weights,mat[j])
        xyz.append(np.einsum('vij,vj->vi',skin,h))
    return np.array(xyz)
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/np.maximum(norm(a)[...,None],1e-14)
def dot(a,b):return np.einsum('...i,...i->...',a,b)

def interior(points,v,t):
    # A nearest face can give the wrong sign near a concave seam. Use the full solid angle.
    result=[]
    for point in points:
        a,b,c=unit(v[t]-point).transpose(1,0,2)
        angle=np.arctan2(dot(a,np.cross(b,c)),1+dot(a,b)+dot(b,c)+dot(c,a))
        result.append(angle.sum()>np.pi)
    return np.array(result,bool)

def support_points():
    # Keep a sample within ten microns of every floor minimum, including the settled skirt.
    heights=np.concatenate([np.load(work/f'{clip}.npy',mmap_mode='r')[:,:,2] for clip in roles])
    near=heights<heights.min(1,keepdims=True)+1e-5
    selected=[]
    while len(near):
        i=near.sum(0).argmax()
        assert near[:,i].any()
        selected.append(i)
        near=near[~near[:,i]]
    return cKDTree(V[selected])

allowed=ct.CDLL(str(work/'light_contact.so')).allowed
I,D=ct.c_int,ct.c_void_p
allowed.argtypes=[I,I,D,I,D,D,I,I,I,D]
allowed.restype=ct.c_bool

def reduce(points,t,goal,samples,weight,support,tests,corners=None):
    # A plane through each contour edge, parallel to the view, measures its projected displacement.
    tests=np.ascontiguousarray(tests,dtype=np.float64)
    t=np.ascontiguousarray(t,dtype=np.int64)
    size=len(points)
    ids=np.arange(size)
    quad=np.zeros((len(samples),size,4,4))
    a,b,c=t.T
    i,j=np.r_[a,b,c],np.r_[b,c,a]
    key=np.minimum(i,j)*size+np.maximum(i,j)
    values,index,count=np.unique(key,return_index=True,return_counts=True)
    locked=np.unique(np.r_[i[index[count==1]],j[index[count==1]]])
    assert len(locked)==48
    locked=np.union1d(locked,np.flatnonzero(support.query(points)[0]<1.e-6))
    if corners is not None:
        splits=np.bincount(np.unique(np.column_stack([t.ravel(),corners.ravel()]),axis=0)[:,0])
        locked=np.union1d(locked,np.flatnonzero(splits>2))
    interior=np.flatnonzero(~np.isin(key,values[count==1]))
    first,second=interior[np.argsort(key[interior])].reshape(-1,2).T
    directions=unit(np.array([[0,0,1],[1,0,0],[0,.15,1],[1,.15,0],[.75,.3,.75]],float))
    for k,x in enumerate(samples):
        def add(ind,normal,w):
            plane=np.column_stack([normal,-dot(normal,x[ind])])
            np.add.at(quad[k],ind,(w*weight[ind])[:,None,None]*plane[:,:,None]*plane[:,None,:])
        cross=np.cross(x[b]-x[a],x[c]-x[a])
        n=unit(cross)
        for ind in t.T:add(ind,n,np.clip(norm(cross)**.42,.006,.08))
        if k>len(poses):continue
        for direction in directions:
            front=n@direction>=0
            edges=first[front[first%len(t)]!=front[second%len(t)]]
            p,q=i[edges],j[edges]
            line=x[p]-x[q]
            normal=unit(np.cross(line,direction))
            value=norm(line)*(.42 if k==0 else .8)
            add(p,normal,value)
            add(q,normal,value)
    xyz=np.concatenate([samples,np.ones((*samples.shape[:2],1))],axis=2)
    while len(t)>goal:
        i,j=t.ravel(),np.roll(t,-1,axis=1).ravel()
        use=~np.isin(i,locked)
        indices=np.flatnonzero(use)
        i,j=i[use],j[use]
        v=xyz[:,j]
        cost=np.einsum('kvi,kvij,kvj->v',v,quad[:,i]+quad[:,j],v)
        cost+=.00015*weight[i]*norm(points[i]-points[j])**2
        if corners is not None:
            # Across a seam both sides of the contracted edge must keep their own corner.
            a,b=corners.ravel(),np.roll(corners,-1,axis=1).ravel()
            direct=t.ravel()*size+np.roll(t,-1,axis=1).ravel()
            order=np.argsort(direct)
            reverse=order[np.searchsorted(direct[order],j*size+i)]
            valid=(splits[i]==1)|((a[indices]!=b[reverse])&(b[indices]!=a[reverse]))
            cost[~valid]=np.inf
            replace=np.arange(corners.max()+1)
        link=csr_matrix((np.ones(t.size), (t.ravel(),np.roll(t,-1,1).ravel())),shape=(size,size))
        links=(link@link)
        ok=np.asarray(links[i,j]).ravel()==2
        order=np.argsort(cost)
        # One independent batch. Exclude flips in bind and keep each vertex fan a disk.
        busy=np.zeros(size,bool)
        remap=ids.copy()
        local=np.column_stack((t[:,[1,2]].T,t[:,[2,0]].T,t[:,[0,1]].T)).T
        incident=t.T.ravel()
        by=np.argsort(incident)
        fan=local[by]
        start=np.r_[0,np.cumsum(np.bincount(incident,minlength=size))]
        left=max(1,min((len(t)-goal)//2,len(t)//24))
        for index in order:
            u,r=i[index],j[index]
            if not np.isfinite(cost[index]):break
            if not ok[index] or busy[u] or busy[r]:continue
            cycle=fan[start[u]:start[u+1]]
            if busy[cycle].any():continue
            l,h=cycle[(cycle!=r).all(1)].T
            line=points[h]-points[l]
            old=np.cross(line,points[u]-points[l])
            new=np.cross(line,points[r]-points[l])
            if (dot(old,new)<.08*norm(old)*norm(new)).any() or (norm(new)<1.e-10).any():continue
            triangles=np.column_stack([np.full_like(l,r),l,h])
            if not allowed(len(tests),size,tests.ctypes.data,len(t),t.ctypes.data,remap.ctypes.data,
                           u,r,len(triangles),triangles.ctypes.data):continue
            if corners is not None:
                e=indices[index]
                replace[a[e]]=b[e]
                if splits[u]==2:
                    e=reverse[index]
                    replace[b[e]]=a[e]
            remap[u]=r
            busy[u]=busy[r]=True
            quad[:,r]+=quad[:,u]
            left-=1
            if left==0:break
        assert np.any(remap!=ids),(len(t),goal)
        t=remap[t]
        keep=(t!=np.roll(t,1,1)).all(1)
        if corners is not None:corners=replace[corners[keep]]
        t=t[keep]
    assert len(t)==goal
    return corners if corners is not None else t

def build(budgets):
    sys.path.insert(0,str(shared))
    import build_lods as lod
    folder.mkdir(exist_ok=True,parents=True)
    g=Glb(source)
    sets=poses+[('Standing',0,-60,0),('Death',28,0,0),('Death',38,0,0),('Dead',0,0,0),
                ('Walking',0,0,0),('Running',21,0,0),('Fidget',24,0,0)]
    refs=posed(g,0,sets)
    base=attr(g,g.json['meshes'][0],'POSITION')
    lookup=cKDTree(base)
    support=support_points()
    # Check more deformations than those used for the error metric, especially the falling hem.
    clips={'Walking':[2,6,9,13,16,19,23,26], 'Running':[0,3,6,6.5,8,10,14,17,19,21],
           'Attack':[4,12,16,17,19,21,24], 'Hit':[5,10], 'Fidget':[2,17,30,44],
           'Death':[8,17,21,24,27,29,30,31,32,33,34,35,36,37,38,39,40,42,45,48,53,56]}
    checks=[np.load(work/(name+'.npy'),mmap_mode='r')[(np.array(frames)*2).astype(int)] for name,frames in clips.items()]
    checks=np.concatenate(checks)[:,:,[0,2,1]]*[1,1,-1]
    totals=[sum(pair) for pair in budgets]
    tasks=iter((level,k,n) for level,pair in enumerate(budgets,1) if level>1 for k,n in enumerate(pair))
    def simplify_part(points,faces,n,level,k,corners=None):
        dist,idx=lookup.query(points)
        assert dist.max()<1e-6
        atlas=np.load(work/('head_uv.npz' if k else 'body_uv.npz'))
        tags=atlas['tags']
        weights=np.ones(len(tags))
        for group,cost in [
            (['Ear','Lash','Eye','Limbus','Iris','Pupil','Nail','Lining','Calf'],.28),
            (['Braid','Hair','Band'],1.2),(['Hand'],2.4),(['Lip'],9. if level==1 else 4.),(['Arm','Bodice'],1.5),
            (['Cuff','Sleeve'],2.),(['Shoe'],5.),(['Sole'],1.),
            (['Skirt','Hem upper','Hem lower'],1.8),(['Belt'],4),(['Brass'],24.)]:
            weights[np.isin(tags,group)]=cost
        w=np.bincount(faces.ravel(),weights.repeat(3))/np.bincount(faces.ravel())
        def verts(names):return np.unique(faces[np.isin(tags,names)])
        # The rim and the lining's two rings define the shared hollow below the skirt.
        lining=verts(['Lining'])
        fixed=[support.data,points[lining[points[lining,1]<.34]],points[lining[points[lining,1]>.36]]]
        if level==3:
            fixed.append(points[lining])
        if level==1:
            fixed.append(points[verts(['Brass','Pupil','Iris'])])
            if not k:
                nails=verts(['Nail'])
                w[nails]*=18.
                for hem in ['Hem upper','Hem lower']:
                    fixed.append(points[np.intersect1d(verts([hem]),verts(['Skirt']))])
        if not k:
            # Keep the two closest pairs of hand vertices in the Standing clasp.
            hands=verts(['Hand'])
            a,b=hands[points[hands,0]>0],hands[points[hands,0]<0]
            dist,target=cKDTree(refs[0,idx[b]]).query(refs[0,idx[a]])
            closest=np.argsort(dist)[:2]
            fixed.extend([points[a[closest]],points[b[target[closest]]]])
        pins=cKDTree(np.vstack(fixed))
        samples=np.concatenate([points[None],refs[:,idx]])
        if k:
            tests=samples[[0,1,6,10,13]]
        else:
            ids=cKDTree(V).query(points)[1]
            tests=np.concatenate((samples[:2],checks[:,ids]))
        result=reduce(points,faces,n,samples,w,pins,tests,corners)
        print(level,k,len(result),flush=True)
        return result
    def collapse(points,faces,target,curvature_weight):
        level,k,n=next(tasks)
        return simplify_part(points,faces,n,level,k)
    original=lod.decimate_primitive
    def simplify(doc,binary,p,ratio,weight):
        if abs(11476*ratio-totals[0])>.1:return original(doc,binary,p,ratio,weight)
        k=doc['meshes'][0]['primitives'].index(p)
        tri=lod.source_faces(doc,binary,p)
        points=lod.floats(doc,binary,p['attributes']['POSITION'])
        v,ids=np.unique(points,axis=0,return_inverse=True)
        result=simplify_part(v,ids.ravel()[tri],budgets[0][k],1,k,tri)
        return result,[]
    lod.decimate_primitive=simplify
    lod.collapse=collapse
    sys.argv=['build_lods.py',str(source),'PeasantF1',str(folder/'reduced.glb'),
              ','.join(f'{l}:{n/11476}' for l,n in enumerate(totals,1))]
    lod.main()

if __name__=='__main__':
    folder=folder/sys.argv.pop(1)
    build([tuple(map(int,p.split(','))) for p in sys.argv[1:]])
