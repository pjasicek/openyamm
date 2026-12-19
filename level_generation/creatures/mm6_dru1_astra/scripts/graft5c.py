from sculpt5 import *
import io
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
pw=P.parent/'mm6_pfem_astra/work'
pd=np.load(pw/'bound.npz')
pv,pt,pg=pd['v']*1000,pd['tri'],pd['tag']
av=np.load(cache/'shape.npy')
bs=w/'s5c'
proof=out/'s5c'
candidate=bs/'candidate.glb'
donor=Glb(pfem)
def raw(g,l,k):
    pr=g.json['meshes'][l]['primitives'][k]
    a={k:g.accessor(x) for k,x in pr['attributes'].items()}
    t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    return pr,a,t
def boundary(t):
    ed=np.concatenate([t[:,[k,(k+1)%3]] for k in range(3)])
    _,i,n=np.unique(np.sort(ed,1),axis=0,return_counts=True,return_index=True)
    return ed[i[n==1]]
def loops(t):
    edges=dict(boundary(t).tolist())
    out=[]
    while edges:
        i=next(iter(edges))
        ring=[]
        while i in edges:
            ring.append(i)
            i=edges.pop(i)
        out.append(np.array(ring))
    return out
def disk(t,ids):
    keep=np.isin(t,ids).all(1)
    return keep
faceparts=['Brow','Face','Ear','Eye','Iris','Lash','Limbus','Lip','Pupil']
def verts(g,t,parts):return np.unique(t[np.isin(g,parts)])
skinids=verts(pg,pt,faceparts)
oldids=verts(tags,tri,faceparts)
hairids=part('Hair')
def readlevel(l):
    a=np.load(cache/f'level{l}.npz')
    return a['v'],a['w']

offset=len(av)
floor=bs/'transplant.glb'
def gltf(v):return v[:,[0,2,1]]*[1,1,-1]

def main_face(t):
    # The donor has a separate strip of skin above the white headband.
    keep=disk(t,skinids)
    f=t[keep]
    edges=coo_matrix((np.ones(f.size),(f.ravel(),np.roll(f,1,1).ravel())),shape=(len(pv),)*2)
    _,cc=connected_components(edges,directed=False)
    keep[keep]=cc[f[:,0]]==cc[340]
    return keep

def join_loops(v,inner,outer):
    # Close two ordered rings. Minimise the sum of squared cross-strip lengths.
    j,k=np.unravel_index(np.argmin(norm(v[inner,None]-v[outer],axis=2)),(len(inner),len(outer)))
    i=np.roll(inner,-j)
    o=np.roll(outer,-k)
    i,o=np.r_[i,i[0]],np.r_[o,o[0]]
    cost=((v[i,None]-v[o])**2).sum(2)
    prev=np.zeros(cost.shape,bool)
    for a,b in np.ndindex(cost.shape):
        if not (a or b):continue
        prev[a,b]=b==0 or (a>0 and cost[a-1,b]<cost[a,b-1])
        cost[a,b]+=cost[a-1,b] if prev[a,b] else cost[a,b-1]
    result=[]
    while a or b:
        if prev[a,b]:
            result.append([i[a],i[a-1],o[b]])
            a-=1
        else:
            result.append([i[a],o[b-1],o[b]])
            b-=1
    return np.array(result)

def topology(l,g):
    v,_=readlevel(l)
    hp,h,ht=raw(g,l,1)
    dp,f,ft=raw(donor,l,1)
    def lookup(coords,a):
        d,idx=cKDTree(coords).query(blender(a['POSITION'])*1000)
        assert d.max()<.0003
        return idx
    hi=lookup(v,h)
    fi=lookup(pv,f)
    remove=~disk(hi[ht],np.union1d(hairids,part('Neck','Skin','Gold')))
    if l==0:remove=disk(hi[ht],oldids)
    use=main_face(fi[ft])
    outer,=loops(hi[ht[remove]])
    inner,=loops(fi[ft[use]])
    assert len(outer)==len(boundary(hi[ht[remove]])) and len(inner)==len(boundary(fi[ft[use]]))
    return (hp,h,hi,ht[~remove],outer),(dp,f,fi+offset,ft[use],inner+offset)

def margins(v):
    # Keep a free neck ring below the donor throat and the widow's peak above her forehead.
    ids=np.intersect1d(part('Face'),part('Neck'))
    v[ids,2]=1446+3*smooth(abs(v[ids,0])/35)
    v[ids,1]*=.90
    ids=part('Hair')
    x,y,z=v[ids].T
    # Tuck the join behind each ear.
    lift=smooth((abs(x)-33)/19)*smooth((1583-z)/46)*smooth((z-1464)/32)
    lift*=smooth((99-abs(x))/18)
    v[ids,0]+=np.sign(x)*lift*(7+11*smooth((y+44)/47))
    v[ids,1]-=lift*6*smooth((-y+2)/24)
    # Let the leading hair strands cover the ears while the back turns under them.
    fall=smooth((z-1461)/24)*smooth((1570-z)/30)*smooth((-y-8)/13)*smooth((95-abs(x))/23)
    fall*=smooth((abs(x)-45)/13)
    v[ids,0]-=np.sign(x)*fall*17
    v[ids,1]-=fall*17
    # Carry the framing wave past the lobe and down to the angle of the jaw.
    lobe=smooth((z-1461)/24)*smooth((1528-z)/23)*smooth((66-abs(x))/9)
    lobe*=smooth((-y-4)/8)*smooth((abs(x)-36)/16)
    v[ids,0]-=np.sign(x)*lobe*8
    v[ids,1]-=lobe*26
    # Keep the inner lip of the lock on the cheek contour through the turn.
    mirror=cKDTree(base)
    for k,q in [(4772,[55,-53,1514]),(4773,[52,-46,1497]),(4774,[48,-35,1480]),
                (4723,[63,-46,1509]),(4736,[58,-41,1493]),(4749,[51,-33,1479]),
                (4737,[66,-40,1493]),(4750,[58,-36,1480])]:
        v[k]=q
        other=mirror.query(base[k]*[-1,1,1])[1]
        assert base[other,0]<0
        v[other]=np.array(q)*[-1,1,1]
    return v

def placed():
    return (pv-[0,0,1530.45])*.94+[0,-5,1547.4]

def vertex_normals(v,t):
    a,b,c=v[t].transpose(1,0,2)
    n=np.zeros_like(v)
    np.add.at(n,t.ravel(),np.repeat(unit(np.cross(b-a,c-a)),3,axis=0))
    return unit(n)

def replace_views(g,edits):
    buf=bytearray()
    for j,dsc in enumerate(g.json['bufferViews']):
        pos=dsc.get('byteOffset',0)
        data=edits.get(j,g.bin[pos:pos+dsc['byteLength']])
        buf+=b'\0'*(-len(buf)%4)
        dsc.update(byteOffset=len(buf),byteLength=len(data))
        buf+=data
    g.bin=buf
    g.json['buffers'][0]['byteLength']=len(buf)

def mesh_edit(g,pr,attrs,indices,edits):
    for k,i in {**pr['attributes'],'indices':pr['indices']}.items():
        a=g.json['accessors'][i]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]
        data=indices.reshape(-1,1) if k=='indices' else attrs[k]
        values=np.ascontiguousarray(data,dtype=dtype)
        assert (values==data).all() if dtype!='<f4' else np.isfinite(values).all()
        assert a.get('byteOffset',0)==0
        a['count']=len(values)
        if 'min' in a:a.update(min=values.min(0).tolist(),max=values.max(0).tolist())
        edits[a['bufferView']]=values.tobytes()

def image_edit(g,slot,im,edits):
    info=g.json['images'][g.json['textures'][slot]['source']]
    stream=io.BytesIO()
    im.save(stream,format='PNG',compress_level=2)
    info['mimeType']='image/png'
    edits[info['bufferView']]=stream.getvalue()

def material_maps(g,pr):
    m=g.json['materials'][pr['material']]
    p=m['pbrMetallicRoughness']
    return [p['baseColorTexture']['index'],p['metallicRoughnessTexture']['index'],m['normalTexture']['index']]
