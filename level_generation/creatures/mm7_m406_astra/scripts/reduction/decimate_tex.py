"""House texture QEM from mm7_m406_reduce_claude. Collapse to endpoints to retain exact skin and UVs."""
from pathlib import Path
from scipy.spatial import cKDTree
import os
import struct
import sys,json
import zlib
import numpy as np
import pymeshlab as ml


work = Path(__file__).resolve().parents[2]/'work/s5'
d = np.load(f'{work}/mesh_in.npz')
tmp = f'{work}/obj'; os.makedirs(tmp, exist_ok=True)
chunk = lambda t, b: struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b))
open(f'{tmp}/tex.png', 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 1, 1, 8, 2, 0, 0, 0))
                                    + chunk(b'IDAT', zlib.compress(b'\x00\xff\xff\xff')) + chunk(b'IEND', b''))
open(f'{tmp}/in.mtl', 'w').write('newmtl m\nmap_Kd tex.png\n')

faces, wuv, pv = d['faces'], d['wuv'], d['verts']
assert not cKDTree(pv).query_pairs(1e-6)
def read_obj(path):
    vs, vts, fs, fts = [], [], [], []
    for line in open(path):
        p = line.split()
        if not p:
            continue
        if p[0] == 'v':
            vs.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt':
            vts.append([float(x) for x in p[1:3]])
        elif p[0] == 'f':
            idx = [q.split('/') for q in p[1:4]]
            fs.append([int(q[0]) - 1 for q in idx]); fts.append([int(q[1]) - 1 for q in idx])
    return np.array(vs), np.array(fs, np.int32), np.array(vts)[np.array(fts).reshape(-1)]


def decimate(obj, target):
    ms = ml.MeshSet(); ms.load_new_mesh(obj)
    ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=target, qualitythr=.3, extratcoordw=.1,
        preserveboundary=True, boundaryweight=10.0, optimalplacement=False, preservenormal=True)
    ms.save_current_mesh(f'{tmp}/out.obj', save_textures=False)
    return read_obj(f'{tmp}/out.obj')



# Ask the house filter to simplify many small patches in one OBJ. Each patch has two
# interior vertices. With preserveboundary it can return at most one collapse.
def proposals(tri,edges):
    links=[[] for _ in pv]
    for i,f in enumerate(tri):
        for j in f:links[j].append(i)
    patch=[sorted(set(links[i]+links[j])) for i,j in edges]
    p=np.repeat(np.arange(len(patch)),list(map(len,patch)))
    ii=np.concatenate(patch)
    m=len(pv)
    key,idx=np.unique((tri[ii]+m*p[:,None]).ravel(),return_inverse=True)
    label=key//m
    # Keep coincident copies disjoint even if the importer welds by position.
    offset=np.column_stack([label%24,label//24%24,label//576])*2.
    xyz=pv[key%m]+offset
    uv=corner[key%m]
    path=f'{tmp}/patch.obj'
    with open(path,'w') as f:
        f.write('mtllib in.mtl\n')
        np.savetxt(f,xyz,fmt='v %.9f %.9f %.9f')
        np.savetxt(f,wuv.reshape(-1,2)[uv],fmt='vt %.9f %.9f')
        f.write('usemtl m\n')
        np.savetxt(f,np.repeat(idx.reshape(-1,3)+1,2,axis=1),fmt='f %d/%d %d/%d %d/%d')
    v,f,w=decimate(path,2)
    dist,index=cKDTree(xyz).query(v)
    assert dist.max()<.00002
    got=key[index[f]]
    assert not np.ptp(got//m,axis=1).any()
    keys=got[:,0]//m
    starts=np.r_[0,np.bincount(keys,minlength=len(edges)).cumsum()]
    got=got[np.argsort(keys)]%m
    for n,(i,j) in enumerate(edges):
        updated=got[starts[n]:starts[n+1]]
        if len(updated)!=len(patch[n])-2:continue
        if j not in updated:i,j=j,i
        assert j in updated and i not in updated
        old=np.array(links[i])
        moved=old[~(tri[old]==j).any(1)]
        original=np.take_along_axis(tri[moved],((tri[moved]==i).argmax(1)[:,None]+np.arange(3))%3,axis=1)
        if len(original)==0:continue
        new=original.copy()
        new[:,0]=j
        if not {tuple(sorted(t)) for t in new}.issubset({tuple(sorted(t)) for t in updated}):continue
        yield i,j,old,original,new

setup=np.load(work/'sets.npz')
keep,region,lining=setup['keep'],setup['region'],setup['lining']
outer=(lining[faces]>=0).all(1)
inner=np.isin(faces,lining[lining>=0]).all(1)
assert outer.sum()==inner.sum()==348
ids=np.arange(faces.size).reshape(-1,3)
corner=np.empty(len(pv),int)
corner[faces]=ids
def seams(uv):
    different=(uv.reshape(-1,2)[corner[faces]]!=uv).any(2)
    return np.unique(faces[different])
split=np.isin(np.arange(len(pv)),seams(wuv))
split[lining>=0]|=split[lining[lining>=0]]
fixed=np.isin(np.arange(len(pv)),faces[keep])|split
for name in np.unique(region):
    fixed[np.intersect1d(faces[region==name],faces[region!=name])]=True
fixed[lining>=0]|=fixed[lining[lining>=0]]
pose=np.concatenate([pv[None]*1000]+[np.load(x)[::15] for x in sorted((work.parent/'s4').glob('*_actual.npy'))])
hidden=np.load(work/'visible.npy')==0
paint=wuv.reshape(-1,2)[corner]
def signed(t):
    x,y,z=paint[t].transpose(1,0,2)
    return (y[:,0]-x[:,0])*(z[:,1]-x[:,1])-(y[:,1]-x[:,1])*(z[:,0]-x[:,0])
def rank(batch):
    # Compare each replacement plane with the removed point over the entire motion range.
    ix=np.repeat(np.arange(len(batch)),[len(b[3]) for b in batch])
    old=np.concatenate([b[3] for b in batch])
    new=np.concatenate([b[4] for b in batch])
    scores=np.zeros(len(batch))
    for k in range(0,len(ix),6000):
        s=slice(k,k+6000)
        x,y,z=pose[:,old[s]].transpose(2,0,1,3)
        dest=pose[:,new[s,0]]
        before=np.cross(x-y,z-y)
        after=np.cross(dest-y,z-y)
        dist=abs(((x-y)*after).sum(-1))/(np.linalg.norm(after,axis=-1)+1e-10)
        value=dist.max(0)
        value[((before*after).sum(-1)<=0).any(0)]+=100
        value[signed(new[s])*signed(old[s])<=0]+=50
        np.maximum.at(scores,ix[s],value)
    return scores

# Collapse only independent patches per pass. Replay the accepted MeshLab edits
# in order so that every rung has exactly the same locked strips and UVs.
tri=faces.copy()
active=~inner
log=[]
face_cut=0
stress='stress' in sys.argv
portrait='portrait' in sys.argv
if portrait:
    keep=np.load(work/'locked.npy')|(region!='face')
    fixed|=np.isin(np.arange(len(pv)),faces[keep])
if stress:
    # Continue to the lock floor. Keep the face at its requested ratio, and
    # keep the sewn panels and their paired border out of cross-region edits.
    log=json.loads((work/'collapses.json').read_text())
    for i,j,name,_ in log:
        rows=active&(tri==i).any(1)
        active[rows&(tri==j).any(1)]=False
        tri[rows]=np.where(tri[rows]==i,j,tri[rows])
    keep=setup['exact']|np.isin(region,['face','panels','hands','helmet','knees','belt'])
    fixed=split|setup['pins']|np.isin(np.arange(len(pv)),faces[keep])
    print("Remaining movable vertices",len(np.setdiff1d(tri[active],np.flatnonzero(fixed))),flush=True)
limits=iter([5,10,18,35,49] if stress else [3,5,7,10,14,20,30,49])
limit=next(limits)
for step in range(60):
    choice=active&~keep
    if face_cut>=550:choice&=region!='face'
    f=tri[choice]
    edges=np.unique(np.sort(np.stack((f,np.roll(f,1,1)),2).reshape(-1,2),1),axis=0)
    edges=edges[~fixed[edges].all(1)&~split[edges].any(1)]
    if not len(edges):break
    indices=np.flatnonzero(active | inner)
    batch=list(proposals(tri[indices],edges))
    if not batch:break
    cost=rank(batch)
    cost*=np.array([.7 if hidden[indices[q[2]]].any() else 1 for q in batch])
    taken=np.zeros(len(pv),bool)
    n=0
    for j in np.argsort(cost):
        i,target,local,_,_=batch[j]
        rows=indices[local]
        if fixed[i] or taken[i] or not active[rows].all():continue
        name=region[rows[0]]
        if name=='face' and face_cut>=550:continue
        if cost[j]>limit:continue
        taken[tri[rows]]=True
        drop=rows[(tri[rows]==target).any(1)]
        assert len(drop)==2
        active[drop]=False
        tri[rows]=np.where(tri[rows]==i,target,tri[rows])
        log.append((int(i),int(target),str(name),float(cost[j])))
        face_cut+=2*(name=='face')
        n+=1
    print(step,len(edges),n,active.sum()+sum(active&outer),flush=True)
    if n<25:
        limit=next(limits,None)
        if limit is None:break
(work/('stress.json' if stress else 'portrait.json' if portrait else 'collapses.json')).write_text(json.dumps(log))
