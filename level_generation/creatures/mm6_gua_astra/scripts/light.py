"""Guard distance levels. Collapse to actual LOD0 samples, pricing silhouette loss across the moving poses."""
import hashlib,sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from anatomy import P, work, Glb, Model, C, roles, Rotation

source=work/'before_light/mm6_gua_astra.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='1a8f5a94e298346ee5d03ec2a39830258b66d654092e8d079052cd820e14cd80'
shared=P.parent/'lod_repair_claude/scripts'
folder=work/'light'
out=P/'review/lods'
poses=[('Standing',0,0,0),('Walking',9,0,0),('Jog',3,0,0),('Running',10,0,0),
       ('Attack',15,0,0),('Standing',0,60,0)]
def joint_ids(g):
    bones=('Bip01 Spine2','Bip01 Neck','Bip01 Head')
    names=[g.json['nodes'][j]['name'] for j in g.json['skins'][0]['joints']]
    return [names.index(b) for b in bones]

def attr(g,mesh,key):
    return np.vstack([g.accessor(pr['attributes'][key]) for pr in mesh['primitives']])

def palette(actor,chain,clip,frame,yaw,pitch):
    world=actor.world(actor.sample(clip,frame/30))[actor.joints]
    # In glTF the actor faces +Z. Apply the same world rotation twice, each time about the moved pivot.
    if yaw or pitch:
        turn=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
        half=Rotation.from_rotvec(.5*turn.as_rotvec()).as_matrix()
        for i in (1,2):
            subset=chain[i:]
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
    # Retain the lowest contact in every half-frame, including airborne strides.
    V=np.load(work/'hem.npz')['v']
    heights=np.concatenate([np.load(work/'raised'/f'{clip}.npy',mmap_mode='r')[:,:,2] for clip in roles])
    near=heights<heights.min(1,keepdims=True)+.01
    selected=[]
    while len(near):
        i=near.sum(0).argmax()
        assert near[:,i].any()
        selected.append(i)
        near=near[~near[:,i]]
    return cKDTree(V[selected]@C)

def reduce(points,t,goal,samples,weight,support,corners=None):
    # A plane through each contour edge, parallel to the view, measures its projected displacement.
    size=len(points)
    ids=np.arange(size)
    quad=np.zeros((len(samples),size,4,4))
    a,b,c=t.T
    i,j=np.r_[a,b,c],np.r_[b,c,a]
    key=np.minimum(i,j)*size+np.maximum(i,j)
    values,index,count=np.unique(key,return_index=True,return_counts=True)
    locked=np.unique(np.r_[i[index[count==1]],j[index[count==1]]])
    assert len(locked)==40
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
    sets=poses+[('Standing',0,-60,0),('Death',38,0,0),('Walking',23,0,0),('Attack',5.5,0,0)]
    refs=posed(g,0,sets)
    base=attr(g,g.json['meshes'][0],'POSITION')
    lookup=cKDTree(base)
    support=support_points()
    totals=[sum(pair) for pair in budgets]
    tasks=iter((level,k,n) for level,pair in enumerate(budgets,1) if level>1 for k,n in enumerate(pair))
    def simplify_part(points,faces,n,level,k,corners=None):
        dist,idx=lookup.query(points)
        assert dist.max()<1e-6
        atlas=np.load(work/('head_uv.npz' if k else 'body_uv.npz'))
        tags=atlas['tags']
        weights=np.ones(len(tags))
        def set_weight(tags_to_set,w):
            weights[np.isin(tags,tags_to_set)]=w
        set_weight(['Nail','Lining','Brass','Belt','Rivet','Face','Lash','Limbus','Pupil','Iris','Eye'],.20)
        set_weight(['Dome','Crest','Rim','Nasal'],1.65)
        set_weight(['Arm','Hauberk','Coif trim'],1.4)
        set_weight(['Shoe'],1.9)
        set_weight(['Sole'],.38)
        set_weight(['Hand'],1.15)
        set_weight(['Trousers'],1.32)
        edges=['Binding','Sleeve','Skirt','Window']
        set_weight(edges,2.1)
        if level>1:
            set_weight(['Belt'],4)
            set_weight(['Brass'],18 if level==2 else 5)
            set_weight(['Hand'],1.65)
            set_weight(['Sole'],.88)
        w=np.bincount(faces.ravel(),weights.repeat(3))/np.bincount(faces.ravel())
        pins=support
        if level==1:
            edges+=['Pupil','Iris','Brass']
            edge=points[np.unique(faces[np.isin(tags,edges)])]
            pins=cKDTree(np.vstack([edge,support.data]))
        fingers=np.unique(faces[tags=='Hand'])
        w[fingers[points[fingers,0]<0]]*=10 if level==1 else 4.5
        result=reduce(points,faces,n,np.concatenate([points[None],refs[:,idx]]),w,pins,corners)
        print(level,k,len(result),flush=True)
        return result
    def collapse(points,faces,target,curvature_weight):
        level,k,n=next(tasks)
        return simplify_part(points,faces,n,level,k)
    original=lod.decimate_primitive
    def simplify(doc,binary,p,ratio,weight):
        if abs(11948*ratio-totals[0])>.1:return original(doc,binary,p,ratio,weight)
        k=doc['meshes'][0]['primitives'].index(p)
        tri=lod.source_faces(doc,binary,p)
        points=lod.floats(doc,binary,p['attributes']['POSITION'])
        v,ids=np.unique(points,axis=0,return_inverse=True)
        result=simplify_part(v,ids.ravel()[tri],budgets[0][k],1,k,tri)
        return result,[]
    lod.decimate_primitive=simplify
    lod.collapse=collapse
    sys.argv=['build_lods.py',str(source),'Guard',str(folder/'reduced.glb'),
              ','.join(f'{l}:{n/11948}' for l,n in enumerate(totals,1))]
    lod.main()

if __name__=='__main__':
    folder=folder/sys.argv.pop(1)
    build([tuple(map(int,p.split(','))) for p in sys.argv[1:]])
