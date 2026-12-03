"""Protected texture-aware collapse on the December near mesh, plus the accepted October far geometries."""
from pathlib import Path
import copy, json, os, subprocess, sys
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image
from glb import Glb,png
P=Path(__file__).resolve().parents[1]
g=Glb(P/'work/before_rework/mm6_hrp.glb')
old=Glb(P.parent/'mm6_hrp_reduce_claude/export/mm6_hrp.glb')
d=g.doc
joints=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
def set_arrays(pr,attrs,idx):
    # Detach accessors; shadow and colour can share a source buffer.
    for attr,values in attrs.items():
        a=pr['attributes'].get(attr,pr['attributes'][attr.replace('_1','_0')]); d['accessors'].append(copy.deepcopy(d['accessors'][a]))
        a=len(d['accessors'])-1;pr['attributes'][attr]=a;g.set_accessor(a,values)
    a=pr['indices'];d['accessors'].append(copy.deepcopy(d['accessors'][a]));pr['indices']=len(d['accessors'])-1
    g.set_accessor(pr['indices'],idx.reshape(-1))

def get(obj,pr):
    return {k:obj.accessor(v) for k,v in pr['attributes'].items()},obj.accessor(pr['indices']).reshape(-1,3)
def pairs(pos,faces):
    _,ids=np.unique(pos,axis=0,return_inverse=True)
    _, inv,counts=np.unique(np.sort(ids[faces],axis=1),axis=0,return_inverse=True,return_counts=True)
    return counts[inv]>1
stats={}
for part,(name,ratio) in enumerate([('body',.902),('head',1),('wings',float(os.environ.get('A10_WING_RATIO','.832')))]):
    pr=d['meshes'][0]['primitives'][part]
    attrs,tri=get(g,pr);pos=attrs['POSITION'];uv=attrs['TEXCOORD_0']
    double=pairs(pos,tri)
    stats[name]={'before':len(tri),'reverse':int(double.sum()//2)}
    if ratio==1:stats[name]['after']=len(tri);continue
    where=P/'work'/('reduce_'+name);where.mkdir(exist_ok=True)
    protect=double.copy()
    if name=='body':
        top=attrs['JOINTS_0'][np.arange(len(pos)),attrs['WEIGHTS_0'].argmax(1)]
        fragile=np.array([any(s in joints[j] for s in ('Hand','Finger','Toe','Foot','Head','Neck','Thigh','Shin','Tarsus','Shoulder')) for j in top])
        protect|=fragile[tri].any(1)
    # Lock both sides of UV seams, material cuts and reverse faces against disconnected drift.
    _,geom=np.unique(pos,axis=0,return_inverse=True)
    edges=np.sort(np.concatenate([geom[tri][:,[0,1]],geom[tri][:,[1,2]],geom[tri][:,[2,0]]]),axis=1)
    e,c=np.unique(edges,axis=0,return_counts=True)
    fragile=np.unique(e[c!=2])
    protect|=np.isin(geom[tri],fragile).any(1)
    if (P/f'work/lock_{name}.npy').exists():
        protect|=np.load(P/f'work/lock_{name}.npy')
    for attempt in range(8):
        if '--reuse' in sys.argv:
            protect=np.load(where/'keep.npy');mesh=np.load(where/f'mesh_r{int(ratio*100)}.npz');break
        np.save(where/'keep.npy',protect)
        np.savez(where/'mesh_in.npz',verts=np.unique(pos,axis=0),faces=geom[tri],wuv=uv[tri],protect=protect)
        env=dict(os.environ,REA_KEEP_FACES=str(where/'keep.npy'))
        subprocess.run([P.parent/'claude_shared/meshlab_venv/bin/python',P/'scripts/decimate_tex.py',where,str(ratio)],env=env,check=True)
        mesh=np.load(where/f'mesh_r{int(ratio*100)}.npz')
        v,f=mesh['verts'],mesh['faces']
        newdouble=pairs(v,f)
        if newdouble.sum()==double.sum():break
        ref=pos[tri[double]].mean(1)
        centers=v[f[newdouble]].mean(1)
        novel=centers[cKDTree(ref).query(centers)[0]>1.e-6]
        assert len(novel)>0
        protect|=cKDTree(novel).query(pos[tri].mean(1))[0]<.055
    else: raise RuntimeError('unprotected shell collapse')
    pts=mesh['verts'][mesh['faces']].reshape(-1,3);newuv=mesh['wuv'].reshape(-1,2)
    # Endpoint collapse keeps original skinning, shading and UV coordinates.
    groups={}
    for i,xyz in enumerate(pos):groups.setdefault(tuple(xyz),[]).append(i)
    ids=np.array([group[np.square(uv[group]-u).sum(1).argmin()] for xyz,u in zip(pts,newuv) for group in [groups[tuple(xyz)]]])
    ids[:3*int(protect.sum())]=tri[protect].reshape(-1)
    err=np.linalg.norm(pos[ids]-pts,axis=1)
    print(name,'corner displacement',np.percentile(err,[95,99,100]),flush=True)
    ix,remap=np.unique(np.c_[ids,newuv],axis=0,return_inverse=True)
    vat={k:v[ix[:,0].astype(int)] for k,v in attrs.items()};vat['TEXCOORD_0']=ix[:,1:]
    vat['POSITION']=mesh['verts'][mesh['faces']].reshape(-1,3)[np.unique(remap,return_index=True)[1]]
    ixtri=remap.reshape(-1,3);set_arrays(pr,vat,ixtri)
    assert pairs(vat['POSITION'],ixtri).sum()==double.sum()
    stats[name].update(after=len(ixtri),protected=int(protect.sum()),max_endpoint_mm=float(err.max()*1000))
# Reuse the previously accepted protected far ladder. Its UVs address the original three near sets.
for lod in [2,3]:
    for k,(pr,orig) in enumerate(zip(d['meshes'][lod]['primitives'],old.doc['meshes'][lod]['primitives'],strict=True)):
        if k in (0,2): continue  # retain the December finger and vane topology at distance
        attrs,tri=get(old,orig)
        set_arrays(pr,attrs,tri)
    # Far materials retain their own sizes, region masks and ramps.
    for dest_offset,i in enumerate([1,2,9,0,4,5,3,7,8,10,6]):
        j=11*(lod-1)+dest_offset
        # texture indices can differ from image indices
        src=d['textures'][i]['source'];dest=d['textures'][j]['source']
        size=g.image(dest).size
        g.set_image(dest,png(g.image(src).resize(size,Image.Resampling.LANCZOS)))
# Construct each shadow from exactly its visible triangles, including the deliberate reverse copies.
for lod in range(4):
    shadow=d['meshes'][4+lod]['primitives'][0];keys=shadow['attributes'].keys()
    sets=[];indices=[];v=0
    for pr in d['meshes'][lod]['primitives']:
        attrs,tri=get(g,pr);sets.append(attrs);indices.append(tri+v);v+=len(attrs['POSITION'])
    keys=set.union(*(set(a) for a in sets))
    set_arrays(shadow,{k:np.concatenate([a[k] if k in a else np.zeros_like(a[k.replace('_1','_0')]) for a in sets]) for k in keys},np.concatenate(indices))
g.save(P/'work/reduced.glb')
(P/'review/reduction.json').write_text(json.dumps(stats,indent=2))
