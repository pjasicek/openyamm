"""Stage 6. Collapse to actual Stage 5 samples, pricing silhouette loss across the moving poses."""
import hashlib,sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from head_turn import P, work, Glb, Model, joint_ids, attr
from turn_gate import palette
from anatomy import C,V,roles

source=work/'before_s6/mm6_pman_astra.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='baf8c982bcd1521496852e35d511ac40729cde4f46829344f77b712b17b3f3ed'
shared=P.parent/'lod_repair_claude/scripts'
folder=work/'s6'
out=P/'review/lods'
poses=[('Standing',0,0,0),('Walking',8,0,0),('Jog',15.5,0,0),('Standing',0,45,0)]
def posed(g,level,frames):
    actor=Model(g)
    mesh=g.json['meshes'][level]
    v=attr(g,mesh,'POSITION')
    j=attr(g,mesh,'JOINTS_0').astype(int)
    weights=attr(g,mesh,'WEIGHTS_0')
    h=np.column_stack([v,np.ones(len(v))])
    xyz=[]
    for args in frames:
        matrices=palette(actor,joint_ids(g),*args)
        skin=np.einsum('vi,vijk->vjk',weights,matrices[j])
        xyz.append(np.einsum('vij,vj->vi',skin,h))
    return np.array(xyz)
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/np.maximum(norm(a)[...,None],1e-14)
def dot(a,b):return np.einsum('...i,...i->...',a,b)

def support_points():
    # Cover all 615 floor contacts with a small subset of the original sole vertices.
    heights=np.concatenate([np.load(work/'s5'/f'{clip}_actual.npy',mmap_mode='r')[:,:,2] for clip in roles])
    near=heights<.05
    selected=[]
    while len(near):
        i=near.sum(0).argmax()
        assert near[:,i].any()
        selected.append(i)
        near=near[~near[:,i]]
    return cKDTree(V[selected]@C/1000)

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
    assert len(locked)==32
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
        if k>=5:continue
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
    folder.mkdir(exist_ok=True)
    g=Glb(source)
    sets=poses+[('Standing',0,-45,0),('Death',23,0,0),('Walking',25,0,0),('Jog',5,0,0)]
    refs=posed(g,0,sets)
    base=attr(g,g.json['meshes'][0],'POSITION')
    lookup=cKDTree(base)
    support=support_points()
    totals=[sum(pair) for pair in budgets]
    tasks=iter((level,k,n) for level,pair in enumerate(budgets,1) if level>1 for k,n in enumerate(pair))
    def collapse(points,faces,target,curvature_weight):
        level,k,n=next(tasks)
        _,idx=lookup.query(points)
        assert np.max(norm(base[idx]-points))<1e-6
        atlas=np.load(work/('head_uv.npz' if k else 'body_uv.npz'))
        tags=atlas['tags']
        weights=np.ones(len(tags))
        weights[np.isin(tags,['Nail','Lining','Brass','Belt','Ear','Lip','Lash'])]=.22
        weights[np.isin(tags,['Binding','Sleeve','Skirt'])]=1.7
        weights[np.isin(tags,['Hair','Tunic'])]=1.25
        weights[tags=='Shoe']=2.4
        weights[tags=='Sole']=.4
        weights[tags=='Arm']=2.
        weights[tags=='Hand']=.53
        if level==2:
            weights[np.isin(tags,['Belt','Cuff','Brass'])]=2.4
            weights[np.isin(tags,['Binding','Sleeve','Skirt'])]=3.
        vertex_weight=np.bincount(faces.ravel(),weights.repeat(3))/np.bincount(faces.ravel())
        result=reduce(points,faces,n,np.concatenate([points[None],refs[:,idx]]),vertex_weight,support)
        print(level,k,len(result),flush=True)
        return result
    original=lod.decimate_primitive
    subset=lod.subset_primitive
    prior=posed(g,1,sets)
    def simplify(doc,binary,p,ratio,weight):
        if abs(11998*ratio-totals[0])>.1:return original(doc,binary,p,ratio,weight)
        k=doc['meshes'][0]['primitives'].index(p)
        old=doc['meshes'][1]['primitives'][k]
        tri=lod.source_faces(doc,binary,old)
        points=lod.floats(doc,binary,old['attributes']['POSITION'])
        samples=prior[:,-len(points):] if k else prior[:,:len(points)]
        attrs=old['attributes'].copy()
        if not k:
            # Use the S5 upper body and cuffs. Rebuild below its fixed hem for the bent knees.
            from scipy.sparse.csgraph import connected_components
            full=lod.source_faces(doc,binary,p)
            base=lod.floats(doc,binary,p['attributes']['POSITION'])
            tags=np.load(work/'body_uv.npz')['tags']
            edge=cKDTree(base[full[np.isin(tags,['Skirt','Binding'])].ravel()])
            def legs(v,faces):
                q,ix=np.unique(v,axis=0,return_inverse=True)
                t=ix.ravel()[faces]
                pin=edge.query(q)[0]<1.e-6
                a,b=t.ravel(),np.roll(t,1,1).ravel()
                use=~pin[a]&~pin[b]
                x=csr_matrix((np.ones(use.sum()),(a[use],b[use])),shape=(len(q),len(q)))
                _,comp=connected_components(x)
                inside=(comp[t]==comp[np.argmin(q[:,1])]).any(1)
                ring=np.intersect1d(t[inside],t[~inside])
                assert len(ring)==40
                return inside,np.flatnonzero(np.isin(ix.ravel(),ring))
            below,joint=legs(points,tri)
            lower,ring=legs(base,full)
            dist,link=cKDTree(points[joint]).query(base[ring])
            assert dist.max()<1.e-6
            count=len(points)
            tri=np.vstack([tri[~below],full[lower]+count])
            for key,idx in attrs.items():
                a=lod.rows(doc,binary,idx)
                b=lod.rows(doc,binary,p['attributes'][key]).copy()
                if key in ['POSITION','JOINTS_0','WEIGHTS_0']:b[ring]=a[joint[link]]
                data=np.vstack([a,b])
                attrs[key]=lod.append_accessor(doc,binary,dict(doc['accessors'][idx],count=len(data)),data.tobytes())
            points=lod.floats(doc,binary,attrs['POSITION'])
            samples=np.concatenate([samples,refs[:,:len(base)]],axis=1)
        used,tri=np.unique(tri,return_inverse=True)
        tri=tri.reshape(-1,3)
        v,first,ids=np.unique(points[used],axis=0,return_index=True,return_inverse=True)
        samples=np.concatenate([v[None],samples[:,used[first]]])
        w=np.ones(len(v))
        if not k:
            w[(v[:,1]>1.03)&(v[:,1]<1.12)]=300.
            w[v[:,1]<.77]=.65
            w[v[:,1]<.13]=.34
        result=reduce(v,ids.ravel()[tri],budgets[0][k],samples,w,support,tri)
        print(1,k,len(result),flush=True)
        return used[result],attrs
    def subset_lod(doc,binary,p,corners,extra):
        if isinstance(extra,dict):
            return subset(doc,binary,dict(p,attributes=extra),corners,[])
        return subset(doc,binary,p,corners,extra)
    lod.subset_primitive=subset_lod
    lod.decimate_primitive=simplify
    lod.collapse=collapse
    sys.argv=['build_lods.py',str(source),'Peasant',str(folder/'reduced.glb'),
              ','.join(f'{l}:{n/11998}' for l,n in enumerate(totals,1))]
    lod.main()

if __name__=='__main__':
    folder=folder/sys.argv.pop(1)
    build([tuple(map(int,p.split(','))) for p in sys.argv[1:]])
