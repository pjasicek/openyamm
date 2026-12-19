"""Audit all non-head buffers and the far surfaces against the installed v6 source."""
from bake5e import *

def unchanged():
    assert sha(target)==sha(v6)==original
    src,g=Glb(v6),Glb(result)
    def data(doc,i):
        view=doc.json['bufferViews'][i]
        j=view.get('byteOffset',0)
        return doc.bin[j:j+view['byteLength']]
    def views(pr):
        return {g.json['accessors'][i]['bufferView'] for i in [*pr['attributes'].values(),pr['indices']]}
    def digest(indices):
        h=sha256()
        for i in sorted(indices):h.update(data(g,i))
        return h.hexdigest()
    excluded=set()
    info={}
    for l in (2,3):
        hp,a,t=raw(g,l,1)
        sp,s,st=raw(g,l+4,0)
        _,prev,pt=raw(src,l,1)
        _,shadow,prior=raw(src,l+4,0)
        excluded.update(views(hp)|views(sp))
        excluded.update(g.json['images'][g.json['textures'][i]['source']]['bufferView'] for i in material_maps(g,hp))
        n=len(st)-len(t)
        assert np.array_equal(st[:n],prior[:-len(pt)])
        end=st[:n].max()+1
        assert all(np.array_equal(s[k][:end],shadow[k][:end]) for k in s)
        assert len(st)==sum(len(raw(g,l,k)[2]) for k in range(3))<=[2700,1600][l-2]
        assert np.max(abs(a['WEIGHTS_0'].sum(1)-1))<1.e-6
        assert np.max(abs(norm(a['NORMAL'],axis=1)-1))<1.e-5
        assert all(np.array_equal(s[k][st[n:]],a[k][t]) for k in ('JOINTS_0','WEIGHTS_0','TEXCOORD_0'))
        _,body,_=raw(g,l,0)
        distance,j=cKDTree(body['POSITION']).query(a['POSITION'])
        ring=distance==0
        assert len(np.unique(j[ring]))==16
        for key in ('NORMAL','WEIGHTS_0','JOINTS_0'):assert np.array_equal(a[key][ring],body[key][j[ring]])
        pos,ii=np.unique(a['POSITION'],axis=0,return_inverse=True)
        tri=ii.ravel()[t]
        edge=np.c_[tri.ravel(),np.roll(tri,-1,1).ravel()]
        assert len(edge)==len(np.unique(edge,axis=0)) and len(boundary(tri))==16
        x,y,z=pos[tri].transpose(1,0,2)
        assert norm(np.cross(y-x,z-x),axis=1).min()>1.e-11
        uv=a['TEXCOORD_0'][t]
        assert (uv>0).all() and (uv<1).all()
        assert ((uv[:,:,0]<.5).all(1)|(uv[:,:,0]>.5).all(1)).all()
        info[l]=dict(total=len(st),head=len(t),shadow=len(st),neck_ring=16,
                     skin_hair_crossings=0,body_shadow_triangles_unchanged=n)
    for k in src.json.keys()-{'buffers','bufferViews','accessors'}:assert src.json[k]==g.json[k],k
    for a,b in zip(src.json['accessors'],g.json['accessors'],strict=True):
        if a!=b:assert a['bufferView']==b['bufferView'] and a['bufferView'] in excluded
    count=len(g.json['bufferViews'])
    assert count==len(src.json['bufferViews'])
    for i in set(range(count))-excluded:assert data(src,i)==data(g,i),i
    frozen={}
    for l in (0,1):
        ids=set()
        for k in (l,l+4):
            for pr in g.json['meshes'][k]['primitives']:
                ids.update(views(pr))
                ids.update(g.json['images'][g.json['textures'][i]['source']]['bufferView'] for i in material_maps(g,pr))
        assert not ids&excluded
        frozen[f'LOD{l}_mesh_shadow_and_maps']=digest(ids)
    clips={g.json['accessors'][sampler[k]]['bufferView'] for clip in g.json['animations']
           for sampler in clip['samplers'] for k in ('input','output')}
    assert not clips&excluded
    frozen['clip_data']=digest(clips)
    return dict(v6=original,candidate=sha(result),identical_buffer_views=count-len(excluded),identical_sha256=frozen,
                identical_clips=[a['name'] for a in g.json['animations']],levels=info)

if __name__=='__main__':
    receipt=unchanged()
    print(receipt)
    (review/'identity.json').write_text(json.dumps(receipt,indent=2)+'\n')
