"""Audit payloads, skinned seams, colour means and sampling margins before publishing."""
from roll4d import *
from cloth4c import mip
from gate4c import edges,view
from means4c import means

def margin(chain,rect,size):
    stats=[]
    for a in chain[:5]:
        h,w=a.shape[:2]
        lo,hi=np.array(rect)*[w,h]/size
        y,x=np.mgrid[int(lo[1])-5:int(hi[1])+6,int(lo[0])-5:int(hi[0])+6]
        pts=np.c_[x.ravel(),y.ravel()]+.5
        nearest=np.clip(pts,lo,hi)
        distance=norm(pts-nearest,axis=1)
        use=(distance>0)&(distance<=4)
        src=sample([a],nearest[use]/[w,h],np.zeros(use.sum()))
        outside=a[y.ravel()[use]%h,x.ravel()[use]%w]
        e=norm(outside-src,axis=1)/norm(src,axis=1)
        stats.append(float(e.max()*100))
    return stats

def compare(old,new):
    a,b=old.json,new.json
    for key in a.keys()-{'asset','buffers','bufferViews','accessors'}:
        assert a[key]==b[key],key
    assert len(a['accessors'])==len(b['accessors'])
    assert len(a['bufferViews'])==len(b['bufferViews'])
    changed=set()
    for l in (0,1):
        p=a['meshes'][l]['primitives'][2]
        changed.update([p['indices'],*p['attributes'].values()])
        data,t,v=geometry(old,p)
        after,u,w=geometry(new,p)
        # Cooking reorders triangles for the vertex cache. Preserve winding and corner order.
        if not np.array_equal(v[t],w[u]):
            t=t[np.lexsort(v[t].T)]
            u=u[np.lexsort(w[u].T)]
        assert np.array_equal(v[t],w[u])
        sel=np.isin(v[t],rolls['left']).all(1)|np.isin(v[t],rolls['right']).all(1)
        assert sel.sum()==12
        for key in data:
            keep=~sel if key in ['TEXCOORD_0','NORMAL'] else slice(None)
            assert data[key][t[keep]].tobytes()==after[key][u[keep]].tobytes(),(l,key)
        assert np.allclose(norm(after['NORMAL'][u[sel]],axis=2),1,atol=1e-6)
        assert (abs(np.linalg.det(np.diff(after['TEXCOORD_0'][u[sel]],axis=1)))>1e-9).all()
        assert edges(new,l)['edges']==edges(old,l)['edges']
    exempt={a['accessors'][i]['bufferView'] for i in changed}
    for i,desc in enumerate(a['accessors']):
        if i not in changed:assert b['accessors'][i]==desc
    for i in range(len(a['bufferViews'])):
        if i not in exempt:assert view(old,i)==view(new,i),i
    errors=[]
    for mesh in b['meshes']:
        for pr in mesh['primitives']:
            attrs=pr['attributes']
            weights=new.accessor(attrs['WEIGHTS_0'])
            assert weights.shape[1]==4 and weights.min()>=0 and new.accessor(attrs['JOINTS_0']).max()<110
            errors.append(abs(weights.sum(1)-1).max())
    assert max(errors)<1e-5
    return dict(identical_views=len(a['bufferViews'])-len(exempt),weight_error=float(max(errors)),
                clips=len(b['animations']),seams=[edges(new,l) for l in (0,1)])

def audit():
    g=Glb(candidate)
    old=Glb(v3)
    desktop_glb=Glb(desktop)
    src=compare(old,g)
    cooked_data=compare(Glb(versions['v3']),desktop_glb)
    for image in desktop_glb.json['images']:
        uri=image['uri']
        assert digest(desktop.parent/uri)==digest(versions['v3'].parent/uri)
    borders={}
    for l in (0,1):
        pr=g.json['meshes'][l]['primitives'][2]
        ref=g.json['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
        im=np.asarray(img(g,ref))
        size=im.shape[1::-1]
        a,t,v=geometry(old,pr)
        uv=a['TEXCOORD_0'][t]*size
        x,y=patch[l]
        rect=np.array([[x-7,y-3],[x+7,y+3]])
        assert not ((uv.min(1)<rect[1]).all(1)&(uv.max(1)>rect[0]).all(1)).any()
        source=[im]
        for _ in range(4):source.append(mip(source[-1]))
        cooked_chain=Scene(desktop,l).parts[2][3]
        borders[l]=dict(source=margin(source,rect,size),desktop=margin(cooked_chain,rect,size))
        print(l,borders[l],flush=True)
        assert max(max(m) for m in borders[l].values())<=5
    result=dict(sha256=digest(candidate),v3_sha256=digest(v3),bytes=candidate.stat().st_size,
                source=src,desktop=cooked_data,identical_cooked_images=len(desktop_glb.json['images']),
                padding_percent=borders,mean_max_percent=means(g,review))
    (review/'parity.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['sha256'])
if __name__=='__main__':audit()
