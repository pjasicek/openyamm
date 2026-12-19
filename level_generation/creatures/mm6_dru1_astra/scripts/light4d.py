"""Sample cooked material on a fixed longitudinal line through each quad, independent of pixel coverage."""
from roll4d import *

lights=unit(np.array([[-1,-1,.5],[1,-1,.5],[0,-1,.5]]))
luma=np.array([.2126,.7152,.0722])

def lines(faces,level):
    strips=dict(rolls)
    for i,side in enumerate(rolls):
        edge=grid[:,:,0 if i==0 else -1].T
        strips['return_'+side]=np.vstack([edge[0],np.array(section['rails'])[i].T,edge[7:]])
    strips['hem']=grid[:,-1].T
    for side,arch in zip(rolls,np.array(section['arch'])):
        if level:
            strips['hood_'+side]=arch[:,[0,2]]
        else:
            strips['hood_'+side+'_outer']=arch[:,:2]
            strips['hood_'+side+'_inner']=arch[:,1:]
    strips['hood_base']=np.array(section['Hood'])[:,-1].T
    for name,pairs in strips.items():
        # Walk across triangle edges, including the short extra triangles at the arch crown.
        active=np.flatnonzero(np.isin(faces,pairs).all(1))
        rows=[]
        edge=pairs[0]
        while active.size:
            j,=[i for i in active if np.isin(edge,faces[i]).all()]
            corners=faces[j]
            hit=np.isin(corners,edge)
            new=corners[~hit][0]
            other=pairs[:,int(new in pairs[:,0])]
            end=(hit&np.isin(corners,other))|~hit
            assert end.sum()==2
            frac=(np.arange(64)[:,None]+.5)/64
            bary=.5*((1-frac)*hit+frac*end)
            rows.append((j,bary))
            edge=corners[end]
            active=active[active!=j]
        assert set(edge)==set(pairs[-1]) and len(rows)%2==0
        yield name,np.array([i for i,b in rows]),np.array([b for i,b in rows])

def channels(scene,path,l):
    doc=scene.g.json
    i=0 if len(scene.parts)==2 else 2
    pr=doc['meshes'][l]['primitives'][i]
    mat=doc['materials'][pr['material']]
    normal=mat['normalTexture']
    uri=doc['images'][doc['textures'][normal['index']]['source']]['uri']
    ramps=[doc['materials'][m['material']]['extras']['openyamm_region_ramps']
           for m in pr['extensions']['KHR_materials_variants']['mappings']]
    return scene.parts[i],decode(path.parent/uri),normal.get('scale',1.),ramps

def sample_line(data,triangles,bary):
    (a,t,ids,maps,mask,ext),normals,scale,ramps=data
    ind=t[triangles]
    pos=blender(a['POSITION'])[ind]
    ns=blender(a['NORMAL'])[ind]
    uv=a['TEXCOORD_0'][ind].astype(float)
    uvw=np.einsum('tpi,tij->tpj',bary,uv).reshape(-1,2)
    n=unit(np.einsum('tpi,tij->tpj',bary,ns))
    # Approximate a 3 m footprint, measured directly on the surface, even on hidden faces.
    dp=pos[:,1:]-pos[:,:1]
    du=uv[:,1:]-uv[:,:1]
    derivatives=np.linalg.pinv(dp)@du
    def fetch(chain):
        density=np.linalg.svd(derivatives*chain[0].shape[1::-1],compute_uv=False)[:,0]
        lod=np.maximum(0,np.log2(density*3/(450*np.sqrt(3))))
        return sample(chain,uvw,np.repeat(lod,bary.shape[1]))
    colour=fetch(maps)
    weights=fetch(mask)
    nt=(fetch(normals)[:,:2]/127.5-1)*scale
    nt=nt.reshape(*n.shape[:-1],2)
    basis=np.linalg.inv(du)@dp
    tu=basis[:,:1]
    tangent=unit(tu-n*(tu*n).sum(2,keepdims=True))
    bitangent=np.cross(n,tangent)
    bitangent*=np.sign((bitangent*basis[:,1:]).sum(2,keepdims=True))
    side=tangent*nt[:,:,:1]+bitangent*nt[:,:,1:]
    lit_normal=unit(n*np.sqrt(np.maximum(0,1-(nt*nt).sum(2,keepdims=True)))+side)
    dyes=np.stack([ramp(colour[:,None],weights[:,None],r)[:,0] for r in ramps])
    return dyes.reshape(3,*n.shape),lit_normal,nt

def illuminate(dye,n):
    lit=.58+.42*np.maximum(0,n@lights.T)
    return srgb(linear(dye[:,:,:,None,:]/255)*lit[None,:,:,:,None])*255@luma

def contrast(a,b):
    return abs(a-b)/np.minimum(a,b)*100

def metrics(y):
    # A,B,C x face x samples x key. Average each triangle and each complete segment.
    m=y.mean(2)
    q=.5*(m[:,::2]+m[:,1::2])
    return np.stack([contrast(q[:,1:],q[:,:-1]).max(1),contrast(m[:,::2],m[:,1::2]).max(1)],-1)


def measure():
    results={}
    for name,path in versions.items():
        results[name]={}
        for level in (0,1):
            scene=Scene(path,level)
            data=channels(scene,path,level)
            a,t,v,*_=data[0]
            record=results[name][str(level)]={}
            reached=[]
            for tag,tri,bary in lines(v[t],level):
                reached.extend(tri)
                dye,n,xy=sample_line(data,tri,bary)
                fixed=illuminate(dye,n)
                # Compare the material at equal incidence around curved edges as well.
                local=np.stack([xy[:,:,0],-np.sqrt(1-(xy**2).sum(2)),xy[:,:,1]],axis=2)
                material=illuminate(dye,local)
                world=metrics(fixed)
                surface=metrics(material)
                span=contrast(fixed.max(2),fixed.min(2)).max(1)
                record[tag]=dict(triangles=len(tri),world=world.tolist(),local=surface.tolist(),
                                 within_triangle=span.tolist(),triangle_y=fixed.mean(2).tolist())
                if tag in rolls:
                    print(name,level,tag,'world',world.max((0,1)).round(3),
                          'peak-to-peak',round(float(span.max()),3),flush=True)
            selected=classify(v[t])
            assert len(reached)==len(set(reached))
            collar=np.isin(v[t],grid[:,0]).all(1)
            # The two LOD0 arch ends are single triangular caps without a paired diagonal.
            unseen=np.setdiff1d(np.flatnonzero(np.isin(selected,[3,6])&~collar),reached)
            if level==0:
                caps=np.array(section['arch'])[:,-1]
                assert {tuple(sorted(face)) for face in v[t[unseen]]}=={tuple(sorted(face)) for face in caps}
                rgb,n,_=sample_line(data,unseen,np.full((2,1,3),1/3))
                record['caps']=illuminate(rgb,n)[:,:,0].tolist()
            else:assert not len(unseen)
    (review/'light.json').write_text(json.dumps(results,indent=2)+'\n')
    for l,row in results['4d'].items():
        for tag,part in row.items():
            if tag=='caps':
                assert part==results['v3'][l][tag]
                continue
            raw=np.asarray(part['world'])
            assert np.all(np.asarray(part['local'])<=[4,2]),tag
            if tag in rolls:
                assert np.all(raw<=[4,2]) and np.max(part['within_triangle'])<=2
                assert np.any(np.asarray(results['v3'][l][tag]['world'])>[4,2])
            else:
                assert part==results['v3'][l][tag],tag

if __name__=='__main__':measure()
