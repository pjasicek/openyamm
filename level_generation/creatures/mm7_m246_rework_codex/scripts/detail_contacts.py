"""Resolve material boundaries and exact Death triangle distances using the closed broadsword blade."""
from pathlib import Path
import sys, hashlib, json
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT.parent/'claude_shared/gates')]
import run_gates as gg
BODY=ROOT/'work/before_rework/mm7_m246.glb'
SWORD=BODY.with_name('mm7_m246_sword.glb')
EXPORT=ROOT/'export'/BODY.name
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def save(f,data):f.write_text(json.dumps(data,indent=2)+'\n')
from bvh_mesh import subset,overlap,add,BVHTree
from mathutils import Vector

def tree(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

def edges(f):
    return np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0)

def clearance(v,f,blade,blade_faces,blade_tree):
    body_tree=tree(v,f)
    if body_tree.overlap(blade_tree):return 0.
    # A separated triangle pair attains its minimum at vertex/face or at interior points of two edges.
    best=min(body_tree.find_nearest(Vector(x))[3] for x in blade[np.unique(blade_faces)])
    vl=v[np.unique(f)];lo=blade[blade_faces].min((0,1));hi=blade[blade_faces].max((0,1))
    candidates=vl[np.linalg.norm(np.maximum(np.maximum(lo-vl,vl-hi),0),axis=1)<=best]
    for x in candidates:
        hit=blade_tree.find_nearest(Vector(x),best)
        if hit[3] is not None:best=min(best,hit[3])
    seg=v[edges(f)];keep=((seg.min(1)<=hi+best)&(seg.max(1)>=lo-best)).all(1);seg=seg[keep]
    for a,b in blade[edges(blade_faces)]:
        near=((seg.min(1)<=np.maximum(a,b)+best)&(seg.max(1)>=np.minimum(a,b)-best)).all(1)
        if not near.any():continue
        d=b-a;e=seg[near,1]-seg[near,0];w=a-seg[near,0];aa=d@d;bb=e@d;cc=(e*e).sum(1)
        dd=w@d;ee=(e*w).sum(1);den=aa*cc-bb*bb
        good=den>1e-14*aa*cc;den=np.where(good,den,1)
        s=(bb*ee-cc*dd)/den;t=(aa*ee-bb*dd)/den;good&=(s>=0)&(s<=1)&(t>=0)&(t<=1)
        if good.any():best=min(best,np.linalg.norm((w+s[:,None]*d-t[:,None]*e)[good],axis=1).min())
    return float(best)*1000

def parts(m):
    m.find_components();labels=np.unique(m.components)
    pieces=[(k,m.vertices[m.components==k]) for k in labels];sizes={k:int(np.sum(m.components[m.faces[:,0]]==k)) for k in labels}
    boxes={k:(v.min(0),v.max(0)) for k,v in pieces}
    if m.index==0:
        panels=[k for k,(lo,hi) in boxes.items() if .5<lo[1]<.84 and .9<hi[1]<.96 and max(abs(lo[0]),abs(hi[0]))<.28]
        assert len(panels)==10 and sum(sizes[k] for k in panels)==450
    else:
        panels=[k for k,(lo,hi) in boxes.items() if .45<lo[1]<.86 and .88<hi[1]<.99 and max(abs(lo[0]),abs(hi[0]))<.30 and hi[1]-lo[1]>.10]
    # The body-mounted hardware is separately identifiable below the helmet; exclude larger panels and trim.
    studs=[k for k,(lo,hi) in boxes.items() if hi[1]<1.4 and np.max(hi-lo)<.077 and sizes[k]<=40]
    links=[]
    if m.index==0:
        assert len(studs)>=56
        major=np.flatnonzero(~np.isin(m.components,studs))
        for k in studs:
            ids=np.flatnonzero(m.components==k)
            dist=np.sum((m.rest[ids,None]-m.rest[major][None])**2,axis=2)
            a,b=np.unravel_index(dist.argmin(),dist.shape);links.append([ids[a],major[b]])
    return panels,studs,np.array(links,dtype=int)

def detail(side):
    path=BODY if side=='before' else EXPORT;g=gg.Glb(path);ms=gg.load_meshes(g)[:4];sws=gg.load_meshes(gg.Glb(SWORD))
    result=dict(body=sha(path),sword=sha(SWORD),lods=[])
    for lod,(m,sw) in enumerate(zip(ms,sws)):
        panels,studs,links=parts(m);sw.find_components()
        blade=sw.components==sw.components[sw.vertices[:,1].argmax()];bf=subset(sw.faces,blade)
        solid=gg.Surface(sw,blade).build(sw.rest);assert solid.closed
        guard=np.zeros(len(sw.rest),bool)
        for k in np.unique(sw.components):
            ids=sw.components==k
            if not np.any(blade&ids) and sw.vertices[ids,1].min()>.07 and sw.vertices[ids,1].max()>.1:guard|=ids
        gf=subset(sw.faces,guard)
        def faces(patterns):return subset(m.faces,m.weight(patterns)>.5)
        regions={'head':faces(['B_Head','B_Neck']),'right wrist / forearm':faces(['B_R_Forearm*']),
            'right hand':faces(['B_R_Hand','B_R_Finger*']),'legs':faces(['B_*_Thigh','B_*_Calf','B_*_Foot','B_*_Toe*'])}
        feet={s:faces([f'B_{s}_Foot',f'B_{s}_Toe*']) for s in 'LR'}
        thighs={s:faces([f'B_{s}_Thigh']) for s in 'LR'}
        panels_f=subset(m.faces,np.isin(m.components,panels));skinid=np.bincount(m.components).argmax()
        skin_thigh=subset(m.faces,(m.components==skinid)&(m.weight(['B_*_Thigh'])>.3))
        lr=dict(blade_closed=True,body_components=len(np.unique(m.components)),panel_components=len(panels),
                identifiable_body_hardware=len(studs),clips={});result['lods'].append(lr)
        for clip,anim,start,end in g.clips():
            keys=np.unique(np.concatenate([g.accessor(s['input']).ravel() for s in anim['samplers']]))
            death=np.r_[np.arange(27,31.01,.5)/30,.95333333] if clip=='Death' else np.array([])
            times=np.unique(np.r_[keys,(keys[:-1]+keys[1:])*.5,np.linspace(start,end,481),death])
            rec={};static=0.;peak=None;details=[]
            for t,pose in zip(times,g.pose(anim,times)):
                v=m.posed(pose);M=pose[g.names['Sword']]@np.linalg.inv(gg.C);wp=gg.transform(M,sw.rest)
                for name,group in regions.items():add(rec,'crescent + crossbar / '+name,float(t),len(overlap(v,group,wp,gf)))
                for a,b in [('L','R'),('R','L')]:add(rec,a+' boot / '+b+' thigh',float(t),len(overlap(v,feet[a],v,thighs[b])))
                add(rec,'panels / thigh skin',float(t),len(overlap(v,skin_thigh,v,panels_f)))
                if len(links):
                    dist=np.linalg.norm(v[links[:,0]]-v[links[:,1]],axis=1)-np.linalg.norm(m.rest[links[:,0]]-m.rest[links[:,1]],axis=1)
                    if dist.max()>static:static=float(dist.max());i=int(dist.argmax());peak=[float(t),int(m.components[links[i,0]])]
                if not np.any(death==t):continue
                bt=tree(wp,bf);dh={}
                for name,f in regions.items():
                    samples=np.vstack((v[np.unique(f)],v[f].mean(1)));local=gg.transform(np.linalg.inv(M),samples)
                    d,_=solid.signed(local);finite=d[np.isfinite(d)]
                    dh[name]={'triangle_clearance_mm':clearance(v,f,wp,bf,bt),'closed_blade_interior_depth_mm':float(max(0,-finite.min())*1000) if len(finite) else 0.}
                details.append(dict(seconds=float(t),regions=dh))
            lr['clips'][clip]=dict(samples=len(times),overlap=rec,hardware_bind_contact_growth_mm=static*1000 if len(links) else None,hardware_peak=peak)
            if details:lr['clips'][clip]['death_clearance']=details
            save(ROOT/'review'/side/'detail-contacts.json',result)
        print(side,lod,flush=True)
for side in ('after','before'):detail(side)
