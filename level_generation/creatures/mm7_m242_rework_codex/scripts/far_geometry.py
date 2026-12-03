"""Rebuild missing distant wrists and claw pieces on every visible and shadow mesh with existing bone texels."""
from common import *
from hands import components
from build_actor_lods import append_accessor
from scipy.spatial import ConvexHull,cKDTree
from PIL import Image
from io import BytesIO
from glb_pose import COMPONENTS

def write(g,old,x):
    info=g.json['accessors'][old].copy()
    dt=COMPONENTS[info['componentType']]
    if info.get('normalized'):x=np.rint(x*np.iinfo(dt).max)
    x=np.asarray(x,dtype=dt)
    info.update(count=len(x),min=x.min(0).tolist(),max=x.max(0).tolist())
    return append_accessor(g.json,g.bin,info,x.tobytes())

def image(g,material,kind):
    mat=g.json['materials'][material]
    index=mat['extras']['openyamm_region_mask']['index'] if kind=='mask' else mat['pbrMetallicRoughness']['baseColorTexture']['index']
    i=g.json['images'][g.json['textures'][index]['source']];v=g.json['bufferViews'][i['bufferView']];off=v['byteOffset']
    return np.asarray(Image.open(BytesIO(g.bin[off:off+v['byteLength']])).convert('RGB'))
def samples(img,uv):
    ij=(uv%1*np.array(img.shape[1::-1])).astype(int)
    return img[ij[...,1],ij[...,0]].astype(float)
def read(g,mesh):
    p=mesh['primitives'][0];a=p['attributes']
    return p,{k:g.accessor(x) for k,x in a.items()},g.accessor(p['indices']).astype(int).reshape(-1,3)
def extremal(points,cap):
    # Start on the long axis; then add the farthest point from the segment, plane and resulting hull.
    unique,idx=np.unique(points,axis=0,return_index=True)
    if len(idx)<=cap: return idx
    a=np.argmax(np.linalg.norm(unique-unique.mean(0),axis=1));b=np.argmax(np.linalg.norm(unique-unique[a],axis=1))
    v=unique[b]-unique[a];c=np.argmax(np.linalg.norm(np.cross(unique-unique[a],v),axis=1))
    normal=np.cross(v,unique[c]-unique[a]);d=np.argmax(abs((unique-unique[a])@normal))
    selected=[a,b,c,d]
    while len(selected)<cap:
        eq=ConvexHull(unique[selected]).equations
        dist=(unique@eq[:,:3].T+eq[:,3]).max(1);dist[selected]=-1
        if dist.max()<.0001:break
        selected.append(int(np.argmax(dist)))
    return idx[selected]
def repair(g,rig):
    names=np.array([g.json['nodes'][i]['name'] for i in rig.joints])
    source,attrs,faces=read(g,g.json['meshes'][0]);pos=attrs['POSITION']
    ids=attrs['JOINTS_0'].astype(int);wt=attrs['WEIGHTS_0']
    dom=names[ids[np.arange(len(ids)),wt.argmax(1)]]
    limb=np.array([any(v in n for v in ['Hand','Finger','Forearm']) for n in dom]);labels=components(pos,faces)
    # Only entire rigid arm pieces; the trailing cape must keep its own cloth weights.
    parts=[np.where(labels==x)[0] for x in np.unique(labels[limb]) if limb[labels==x].all()]
    s_img=image(g,source['material'],'paint')
    stats={}
    for mi in [1,2,3,5,6,7]:
        mesh=g.json['meshes'][mi];lod=mi%4
        p,a,f=read(g,mesh);v=a['POSITION'];ids=a['JOINTS_0'].astype(int);weights=a['WEIGHTS_0']
        who=names[ids[np.arange(len(v)),weights.argmax(1)]]
        arm=np.array([any(n in b for n in ['Hand','Finger','Forearm']) for b in who])
        rm=arm[f].all(1);remain=f[~rm];bags={k:[] for k in a}
        # Pick triangles from the far atlas's already-painted bone islands by actual paint colour.
        pal=image(g,p['material'],'paint');mask=image(g,p['material'],'mask')
        u=a['TEXCOORD_0'][f];uv4=np.concatenate((u,u.mean(1)[:,None,:]),axis=1)
        valid=(samples(mask,uv4)[:,: ,0]<20).all(1)
        valid&=(np.ptp(u,axis=1).max(1)>.0001)
        templates=u[valid];lookup=cKDTree(samples(pal,uv4[valid]).reshape(-1,12))
        added=[]
        for picked in parts:
            xyz=pos[picked]
            cap={1:10,2:7,3:5}[lod] if np.max(np.ptp(xyz,axis=0))>.12 else {1:7,2:5,3:4}[lod]
            chosen=extremal(xyz,cap);pts=xyz[chosen]
            hull=ConvexHull(pts);idx=hull.simplices.copy()
            tris=pts[idx];flipped=(np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])*hull.equations[:,:3]).sum(1)<0
            idx[flipped]=idx[flipped][:,[0,2,1]]
            sf=picked[chosen[idx]]
            source_faces=faces[np.isin(faces[:,0],picked)]
            near=cKDTree(pos[source_faces].mean(1)).query(pos[sf].mean(1))[1]
            uv=attrs['TEXCOORD_0'][source_faces[near]]
            if lod>1:
                colors=samples(s_img,np.concatenate((uv,uv.mean(1)[:,None,:]),axis=1)).reshape(-1,12)
                uv=templates[lookup.query(colors)[1]]
            for k,raw in attrs.items():
                bags[k].append(uv.reshape(-1,2) if k=='TEXCOORD_0' else raw[sf.ravel()])
            added.extend(sf)
        count=sum(len(x) for x in bags['POSITION'])
        extra=np.arange(len(v),len(v)+count).reshape(-1,3)
        used,indices=np.unique(np.r_[remain,extra].ravel(),return_inverse=True)
        for k,old in a.items():p['attributes'][k]=write(g,p['attributes'][k],np.concatenate([old]+bags[k])[used])
        p['indices']=write(g,p['indices'],indices.reshape(-1,1))
        stats[mesh['name']]=dict(retained=len(remain),removed=int(rm.sum()),new_limb_triangles=len(extra),pieces=len(parts))
    save('far-repair.json',stats)
