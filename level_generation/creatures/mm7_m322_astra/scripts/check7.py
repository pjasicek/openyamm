"""Compare the packed streams and skin each level with the game's two pivot rotations."""
from study import Glb,Model,np,json,P
from jaw import src,W,review,geometric,moved,normals,T,changed
from repaint_glb import digest,payload,path
from scipy.spatial.transform import Rotation
from functools import lru_cache

old=src/'mm7_m322.glb'
target=P/'export/mm7_m322_astra.glb'
conv=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
turns=[(a,b) for a in (-45,0,45) for b in (-25,0,25)]

@lru_cache(None)
def palette(g,turn):
    model=Model(g)
    world=model.world(model.sample('Standing',0))
    yaw,pitch=turn
    full=Rotation.from_euler('xz',[-pitch,yaw],degrees=True)
    half=conv.T@Rotation.from_rotvec(.5*full.as_rotvec()).as_matrix()@conv
    names=[node['name'] for node in g.json['nodes']]
    for key in ('B_Neck','B_Head'):
        i=names.index(key)
        pivot=world[i,:3,3].copy()
        branch={i}
        for j in model.order:
            if model.parent[j] in branch:branch.add(j)
            if j in branch:
                world[j,:3,:3]=half@world[j,:3,:3]
                world[j,:3,3]=pivot+half@(world[j,:3,3]-pivot)
    return world[model.joints]@model.inverse_binds

def points(g,pr,turn=None):
    def attr(name):return g.accessor(pr['attributes'][name])
    t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    v,n=attr('POSITION'),attr('NORMAL')
    if turn is not None:
        mats=np.einsum('nk,nkij->nij',attr('WEIGHTS_0'),palette(g,turn)[attr('JOINTS_0').astype(int)])
        v=np.einsum('nij,nj->ni',mats[:,:3,:3],v)+mats[:,:3,3]
        n=np.einsum('nij,nj->ni',mats[:,:3,:3],n)
    return v@conv.T*1000,t,n@conv.T

def verify():
    a,b=Glb(old),Glb(target)
    gate=json.loads((src/'review/s6/gate.json').read_text())
    assert digest(old)==gate['sha256']
    assert digest(P/'textures/ramps.json')==digest(src/'textures/ramps.json')
    report=dict(source_sha256=digest(old),sha256=digest(target),clips=gate['clips'],levels=[])
    archive={}
    mutable=set()
    for level,mesh in enumerate(b.json['meshes']):
        pr=mesh['primitives'][-1]
        q,tri,n=points(b,pr)
        p=points(a,pr)[0]
        active=np.any(q!=p,axis=1)
        touched=active[tri].any(1)
        assert np.isfinite(n).all() and np.max(abs(np.linalg.norm(n,axis=1)-1))<.0001
        assert touched.any()
        for key in ('POSITION','NORMAL'):
            i=pr['attributes'][key]
            acc=b.json['accessors'][i]
            mutable.add(acc['bufferView'])
            for stat,fun in [('min',np.min),('max',np.max)]:
                if stat in acc:
                    assert np.allclose(acc[stat],fun(b.accessor(i),axis=0))
                    acc[stat]=a.json['accessors'][i][stat]
        if level==0:
            f=np.load(W/'head_uv.npz')['which']
            assert np.max(abs(moved[T[f]]-q[tri]))<.001
            assert np.max(abs(normals[f]-n[tri]))<.001
        count=sum(b.json['accessors'][r['indices']]['count']//3 for r in mesh['primitives'])
        assert count==gate['triangles'][level]
        # Weld all UV copies for the manifold check. A closed mesh has paired directed edges.
        vs,ts=[],[]
        for part in mesh['primitives']:
            pos,t,_=points(b,part)
            ts.extend(t+len(vs))
            vs.extend(pos)
            weights=b.accessor(part['attributes']['WEIGHTS_0'])
            assert (weights>=0).all() and abs(weights.sum(1)-1).max()<1.e-5
            if level<4:
                tex=b.accessor(part['attributes']['TEXCOORD_0'])
                assert tex.min()>=0 and tex.max()<=1
                assert abs(np.linalg.det(tex[t[:,1:]]-tex[t[:,:1]])).min()>1.e-13
        _,ids=np.unique(vs,axis=0,return_inverse=True)
        welded=ids[np.array(ts)]
        edges=np.stack((welded,np.roll(welded,1,axis=1)),axis=-1).reshape(-1,2)
        assert len(np.unique(edges,axis=0))==len(edges)
        assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
        # Edges on the fully head-weighted jaw must stay rigid during look rotations.
        edges=np.stack((tri,np.roll(tri,1,1)),axis=-1).reshape(-1,2)
        joints=b.accessor(pr['attributes']['JOINTS_0'])
        weights=b.accessor(pr['attributes']['WEIGHTS_0'])
        rigid=(weights*(joints==5)).sum(1)>.99999
        assert rigid[active].all()
        i,j=edges[active[edges].any(1)&rigid[edges].all(1)].T
        length=np.linalg.norm(q[i]-q[j],axis=1)
        dot=[]
        error=[]
        saved=[]
        for turn in [None]+turns:
            u,r=[points(g,pr,turn)[0] for g in (a,b)]
            error.append(float(np.max(abs(np.linalg.norm(r[i]-r[j],axis=1)-length))))
            score=(geometric(u,tri[touched])*geometric(r,tri[touched])).sum(1)
            dot.append(float(score.min()))
            if level<4:
                body=mesh['primitives'][0]
                body_v=points(b,body,turn)[0]
                saved.append([np.vstack((body_v,z)) for z in (u,r)])
        print(level,int(active.sum()),min(dot),flush=True)
        assert min(dot)>0 and max(error)<.001,(level,dot,error)
        if level<4:
            archive[f'poses{level}']=np.array(saved,dtype='f')
            archive[f'faces{level}']=np.asarray(ts)
            archive[f'weld{level}']=ids
        report['levels'].append(dict(triangles=count,moved_copies=int(active.sum()),changed_faces=int(touched.sum()),
                                     min_old_new_face_dot=round(min(dot),5),max_rigid_edge_error_mm=max(error)))
    # Ignore storage offsets and lengths only after comparing the actual bytes.
    images={im['bufferView']:path(im['name']) for im in b.json['images']}
    changed_maps=[]
    for i,view in enumerate(b.json['bufferViews']):
        if i in images:assert payload(b,i)==images[i].read_bytes()
        if payload(a,i)!=payload(b,i) and i not in mutable:
            assert i in images and (images[i].name.startswith('head_') or '_p1_' in images[i].name)
            changed_maps.append(images[i].name)
        view['byteOffset']=a.json['bufferViews'][i]['byteOffset']
        if i in images:view['byteLength']=a.json['bufferViews'][i]['byteLength']
    b.json['buffers']=a.json['buffers']
    assert a.json==b.json
    report.update(identical_accessors=len(a.json['accessors'])-len(mutable),changed_images=changed_maps,
                  turns=turns,moved_vertices=int(changed.sum()))
    shadow=json.loads((review/'shadow.json').read_text())['pairs']
    assert max(x['out2u'] for x in shadow.values())==0
    assert 'inverted closed parts: 0' in (review/'winding.txt').read_text()
    np.savez(W/'turns7.npz',**archive)
    (review/'gate.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':verify()
