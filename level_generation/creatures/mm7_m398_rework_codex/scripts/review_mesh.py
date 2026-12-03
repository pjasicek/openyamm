"""Rebuild affected LOD geometry from the staged pilot and the original MM7 props."""
from pathlib import Path
import ctypes
import hashlib
import json
import subprocess
import sys
import numpy as np
P = Path(__file__).resolve().parents[1]
C = P.parent
ROOT = C.parents[1]
sys.path[:0] = [str(C/'claude_shared/floor'),str(ROOT/'tools')]
from glb_pose import Glb, Model
from merge_head_material import compact

BODY = P/'work/before_review1/mm7_m398.glb'
SOURCE = ROOT/'assets_source/worlds/mm7/models'
EXPORT = P/'export'
PROPS = ['mm7_m398_sword.glb','mm7_m398_arrows.glb']


def geom(g,m):
    p=m['primitives'][0]
    return ({k:(g.accessor(v).astype(int) if k.startswith('JOINTS') else g.accessor(v)) for k,v in p['attributes'].items()},g.accessor(p['indices']).astype(int).reshape(-1,3))


def components(xyz,faces):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _,indices=np.unique(xyz.round(6),axis=0,return_inverse=True)
    t=indices[faces]
    graph=coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,axis=1).ravel())),shape=(indices.max()+1,)*2)
    _,ids=connected_components(graph,directed=False)
    return ids[indices[faces[:,0]]]


from scipy.spatial import cKDTree, ConvexHull
sys.path.insert(0,str(C/'claude_shared'))
from detached_parts_audit import closest_on_triangles


def simplify(a,f,count,lock=None):
    if len(f)<=count: return f
    lib=P/'work/meshopt.so'
    if not lib.exists():
        src=ROOT/'build/_deps/bgfx-src/3rdparty/meshoptimizer/src'
        subprocess.run(['c++','-O2','-fPIC','-shared',str(src/'simplifier.cpp'),str(src/'allocator.cpp'),'-o',str(lib)],check=True)
    fn=ctypes.CDLL(str(lib)).meshopt_simplifyWithAttributes
    ptr=ctypes.c_void_p
    size=ctypes.c_size_t
    fn.restype=size
    fn.argtypes=[ptr,ptr,size,ptr,size,size,ptr,size,ptr,size,ptr,size,ctypes.c_float,ctypes.c_uint,ptr]
    pos=np.ascontiguousarray(a['POSITION'],dtype='f')
    uv=np.ascontiguousarray(a['TEXCOORD_0'],dtype='f'); weights=np.array([.012,.012],'f')
    faces=np.ascontiguousarray(f,dtype='I'); out=np.empty_like(faces)
    locks=np.zeros(len(pos),'B') if lock is None else np.ascontiguousarray(lock,dtype='B')
    n=fn(out.ctypes.data,faces.ctypes.data,faces.size,pos.ctypes.data,len(pos),12,uv.ctypes.data,8,
         weights.ctypes.data,2,locks.ctypes.data,count*3,1.,32,None)
    return out.ravel()[:n].reshape(-1,3)


def subset(a,f):
    used,idx=np.unique(f,return_inverse=True)
    return {k:v[used].copy() for k,v in a.items()},idx.reshape(-1,3)


def join(parts):
    a0=parts[0][0]; names={k:v for a,_ in parts for k,v in a.items()}; faces=[]; offset=0
    for a,f in parts:
        faces.append(f+offset); offset+=len(a['POSITION'])
    return {k:np.concatenate([a[k] if k in a else np.zeros((len(a['POSITION']),v.shape[1])) for a,_ in parts]) for k,v in names.items()},np.vstack(faces)


def put(g,m,a,f):
    a,f=subset(a,f); p=m['primitives'][0]
    for k,v in [*a.items(),('indices',f.reshape(-1,1))]:
        comp=5123 if k.startswith('JOINTS') or k=='indices' else 5126
        data=np.ascontiguousarray(v,dtype='<u2' if comp==5123 else '<f4')
        g.bin.extend(b'\0'*(-len(g.bin)%4))
        view=len(g.json['bufferViews'])
        g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=data.nbytes))
        g.bin.extend(data.tobytes())
        i=len(g.json['accessors']); typ={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[data.shape[1]]
        g.json['accessors'].append(dict(bufferView=view,componentType=comp,count=len(v),type=typ,min=data.min(0).tolist(),max=data.max(0).tolist()))
        if k=='indices': p['indices']=i
        else: p['attributes'][k]=i


def transfer_uv(a,reference,faces):
    tr=reference['POSITION'][faces]
    p=a['POSITION']; _,near=cKDTree(tr.mean(1)).query(p,k=min(12,len(tr)))
    fs=faces[near].reshape(-1,3); target=reference['POSITION'][fs]
    pts,bary=closest_on_triangles(np.repeat(p,near.shape[1],axis=0),*target.transpose(1,0,2))
    best=np.argmin(np.linalg.norm(pts.reshape(len(p),-1,3)-p[:,None],axis=-1),axis=1)
    ids=np.arange(len(p))*near.shape[1]+best
    a['TEXCOORD_0']=np.einsum('nk,nkj->nj',bary[ids],reference['TEXCOORD_0'][fs[ids]])


def hand_faces(a,f,names):
    d=names[a['JOINTS_0'][np.arange(len(a['POSITION'])),a['WEIGHTS_0'].argmax(1)]]
    h=np.array([n.startswith('Bip01 R ') and n.split()[-1].startswith(('Hand','Thumb','Index','Middle','Ring','Pinky','Finger')) for n in d])
    return h[f].sum(axis=1)>=2


def limb_extrema(a,names):
    # At the far tier an unprotected narrow humerus or neck can collapse to a line.
    pts=a['POSITION']; dominant=names[a['JOINTS_0'][np.arange(len(pts)),a['WEIGHTS_0'].argmax(1)]]
    lock=np.zeros(len(pts),bool)
    for name in ('Bip01 Neck',*[f'Bip01 {s} {n}' for s in 'LR' for n in ('UpperArm','UpperArmTwist','Forearm','Calf','Thigh')]):
        ids=np.flatnonzero(dominant==name)
        if len(ids)<3:continue
        vs=pts[ids];basis=np.linalg.svd(vs-vs.mean(0),full_matrices=False)[2]
        projected=vs@basis.T
        lock[ids[np.r_[projected.argmin(0),projected.argmax(0)]]]=1
    return lock

def body_lods(g):
    m=Model(g); meshes=g.json['meshes']; a,f=geom(g,meshes[0])
    names=np.array([g.json['nodes'][j]['name'] for j in m.joints])
    hand=hand_faces(a,f,names); base=f[hand]
    w=m.world(m.sample('Standing',0)); sword=next(i for i,n in enumerate(g.json['nodes']) if n.get('name')=='Sword')
    pts=m.skinned_positions(w)[0][0]; local=(pts-w[sword,:3,3])@w[sword,:3,:3]
    b=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3])
    samples=np.einsum('bk,tkj->tbj',b,local[base])
    radius=np.linalg.norm(samples[:,:,[0,2]],axis=2)
    lock=np.zeros(len(pts),bool)
    for digit in ('Hand','Thumb','Index','Middle','Ring','Pinky'):
        weight=(np.char.startswith(names[a['JOINTS_0']],'Bip01 R '+digit)*a['WEIGHTS_0']).sum(1)
        eligible=(weight[base]@b.T>.35)&(abs(samples[:,:,1]+.005)<.053)
        dist=np.where(eligible,abs(radius-.0165),np.inf).min(1)
        chosen=np.argsort(dist)[:3]
        lock[base[chosen].ravel()]=1
    skin=w[m.joints]@m.inverse_binds
    blended=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],skin[a['JOINTS_0']])
    posed_axes=w[sword,:3,:3].T@blended[:,:3,:3]
    receipts=[]
    for level,target in [(1,4450),(2,2040),(3,815)]:
        previous,tri=geom(g,meshes[level]); was=hand_faces(previous,tri,names)
        selected=simplify(a,base,{1:275,2:165,3:136}[level],lock)
        used=np.unique(selected)
        h,ht=subset(a,selected)
        # Refit the few decimated inner faces that chord across the cylindrical hilt.
        lp=local[used].copy()
        initial=lp.copy()
        for iteration in range(16):
            samples=np.einsum('bk,tkj->tbj',b,lp[ht])
            radii=np.linalg.norm(samples[:,:,[0,2]],axis=2)
            inside=(radii<.0147)&(samples[:,:,1]>-.063)&(samples[:,:,1]<.05)
            if not inside.any(): break
            move=np.zeros_like(lp)
            counts=np.zeros(len(lp))
            for face,probe in np.argwhere(inside):
                ids=ht[face]; norm=samples[face,probe].copy(); norm[1]=0
                offset=norm*(.0149/max(radii[face,probe],1e-8)-1)
                for vertex,weight in zip(ids,b[probe]):
                    if weight:
                        move[vertex]+=offset*weight/np.dot(b[probe],b[probe]); counts[vertex]+=1
            lp+=move/np.maximum(counts,1)[:,None]
        h['POSITION']+=np.linalg.solve(posed_axes[used],(lp-initial)[:,:,None])[:,:,0]
        if level>=2: transfer_uv(h,previous,tri[was])
        body=tri[~was]
        sole_lock=np.zeros(len(previous['POSITION']),bool)
        for side in ('L','R'):
            toes=np.isin(names[previous['JOINTS_0']],[f'Bip01 {side} Foot',f'Bip01 {side} Toe0'])
            foot=(toes*previous['WEIGHTS_0']).sum(1)>.3
            y=previous['POSITION'][:,1]; sole_lock|=foot&(y<=y[foot].min()+.006)
        if level==3: sole_lock|=limb_extrema(previous,names)
        body=simplify(previous,body,target-len(ht),sole_lock)
        geo=join([subset(previous,body),(h,ht)])
        put(g,meshes[level],*geo); put(g,meshes[level+4],*geo)
        receipts.append([level,len(body),len(ht)])
    return receipts


def card(a,f,axes,limit):
    pts=np.unique(f); xy=a['POSITION'][pts][:,axes]; hull=list(ConvexHull(xy).vertices)
    while len(hull)>limit+2:
        v=xy[hull]; l=np.roll(v,1,axis=0)-v; r=np.roll(v,-1,axis=0)-v
        hull.pop(int(np.argmin(abs(l[:,0]*r[:,1]-l[:,1]*r[:,0]))))
    ids=pts[hull]
    return np.array([[ids[0],ids[k],ids[k+1]] for k in range(1,len(ids)-1)])


def native_arrow_cards(data,tri,labels,shaft,feathers,nock):
    # Four native triangles must read as a shaft and fletches even when seen edge-on.
    from itertools import combinations
    from PIL import Image,ImageDraw
    pts=data['POSITION']; candidates=[]; groups=[]
    for part in [shaft,*feathers,nock]:
        faces=tri[labels==part]
        vertices=np.unique(faces)
        options=list(faces)
        if part in feathers:
            # The alternate diagonal on a feather preserves its source UV chart.
            assert len(vertices)==4
            options=list(combinations(vertices,3))
        normal=np.cross(pts[faces[0,1]]-pts[faces[0,0]],pts[faces[0,2]]-pts[faces[0,0]])
        for t in options:
            t=list(t); v=pts[t]
            if np.cross(v[1]-v[0],v[2]-v[0])@normal<0 and part in feathers: t.reverse()
            candidates.append(t); groups.append(part)
    all_faces=tri[np.isin(labels,[shaft,*feathers,nock])]
    src=pts[np.unique(all_faces)];center=(src.min(0)+src.max(0))/2
    projections=[]
    for angle in np.linspace(0,np.pi,10,endpoint=False):
        for pitch in (-.35,.24):
            co,si=np.cos(angle),np.sin(angle)
            proj=np.array([[co,0,-si],[si*np.sin(pitch),np.cos(pitch),co*np.sin(pitch)]])
            xy=np.rint((pts-center)@proj.T*270+80).astype(int)
            def mask(fs):
                im=Image.new('1',(160,160));pen=ImageDraw.Draw(im)
                for f in fs: pen.polygon(xy[f].reshape(-1).tolist(),fill=1)
                return int.from_bytes(im.tobytes(),'little')
            whole=mask(all_faces)
            projections.append(([mask([f]) for f in candidates],whole,whole.bit_count()))
    best=None; best_score=-1.
    for pick in combinations(range(len(groups)),4):
        selected={groups[i] for i in pick}
        if shaft not in selected or len(selected.intersection(feathers))<2:continue
        ratios=[]
        i,j,k,l=pick
        for masks,whole,count in projections:
            blob=masks[i]|masks[j]|masks[k]|masks[l]
            ratios.append((blob&whole).bit_count()/(blob|whole).bit_count())
        score=np.mean(ratios)+.5*min(ratios)
        if score>best_score:best_score=score;best=pick
    return np.array([candidates[i] for i in best])


def props():
    for name in PROPS:
        g=Glb(SOURCE/name); meshes=g.json['meshes']
        a,f=geom(g,meshes[0]); labels=components(a['POSITION'],f)
        if 'sword' in name:
            for i,mesh in enumerate(meshes):
                src,tri=geom(g,mesh); ids=components(src['POSITION'],tri)
                if i==0:
                    idx=np.unique(f[labels==3]); a['POSITION'][idx[:,None],[0,2]]*=1.26
                    put(g,mesh,a,f); continue
                # A continuous eight-sided hilt keeps the same bearing surface down to the last LOD.
                ang=np.arange(8)*np.pi/4
                ring=np.stack([.0158*np.cos(ang),np.zeros(8),.0158*np.sin(ang)],axis=1)
                points=np.vstack([ring+[0,-.065,0],ring+[0,.052,0]])
                normal=np.tile(ring/.0158,(2,1))
                handle={'POSITION':points,'NORMAL':normal}
                transfer_uv(handle,a,f[labels==3])
                htri=np.array([t for k in range(8) for t in ((k,k+8,(k+1)%8),((k+1)%8,k+8,(k+1)%8+8))])
                # Source components are ordered by bind-space X. Identify the handle by its axial span.
                handle_id=next(k for k in np.unique(ids) if src['POSITION'][tri[ids==k],1].min()<0<src['POSITION'][tri[ids==k],1].max())
                if i<3:
                    other=subset(src,tri[ids!=handle_id])
                else:
                    # Keep the native far blade's exact tip and taper. Two planes retain the guard and pommel edge-on.
                    profiles=[card(src,tri[ids==part],axes,n) for part,axes,n in
                              [(0,[0,1],4),(0,[2,1],3),(1,[0,1],5),(1,[2,1],2)]]
                    other=subset(src,np.vstack([tri[ids==2],*profiles]))
                put(g,mesh,*join([other,(handle,htri)]))
        else:
            src,tri=geom(g,meshes[3]); ids=components(src['POSITION'],tri)
            upper=native_arrow_cards(src,tri,ids,5,[6,7,8],9)
            lower=native_arrow_cards(src,tri,ids,3,[0,2,4],1)
            put(g,meshes[3],src,np.vstack([upper,lower]))
        pack(g,EXPORT/name)


def pack(g,path):
    g.json,g.bin=compact(g.json,g.bin)
    g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(path)
