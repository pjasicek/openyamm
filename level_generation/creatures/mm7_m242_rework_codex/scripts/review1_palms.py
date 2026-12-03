"""Surface-to-surface distances at the exact failing gate samples, in GLB metres."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'scripts'))
from cloth_contacts import pieces,Glb,Model

def closed_components(v,f,labels):
    _,weld=np.unique(v.round(5),axis=0,return_inverse=True)
    closed=[]
    for group in np.unique(labels):
        pick=labels[f[:,0]]==group
        t=weld[f[pick]]
        edges=np.sort(t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1)
        if len(t)>=4 and (np.unique(edges,axis=0,return_counts=True)[1]==2).all():closed.append(group)
    return closed

def enclosed(v,f,labels,closed,probe,target):
    # Disjoint connected closed surfaces can nest without crossing. Test the hand piece against
    # every closed body component whose box contains its representative surface vertex.
    from mathutils import Vector
    result=[]
    samples=[v[f[np.flatnonzero(probe&(labels[f[:,0]]==k))[0],0]] for k in np.unique(labels[f[probe,0]])]
    for k in closed:
        t=f[target&(labels[f[:,0]]==k)]
        if not len(t):continue
        lo=v[t].min(axis=(0,1));hi=v[t].max(axis=(0,1))
        tree=None
        for pt in samples:
            if (pt<lo).any() or (pt>hi).any():continue
            if tree is None:tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
            votes=0
            for ray in [(1,.31,.16),(-.21,1,.43),(.36,-.17,1)]:
                d=Vector(ray).normalized();start=Vector(pt);n=0
                while True:
                    hit,_,_,_=tree.ray_cast(start,d)
                    if hit is None:break
                    n+=1;start=hit+d*.000002
                votes+=n%2
            if votes>=2:result.append(int(k))
    return result

def clearance(v,f,probe,target):
    # For disjoint triangles a closest pair is vertex/face or edge/edge.
    a,b=f[probe],f[target]
    vertices=v.tolist()
    tree=lambda t:BVHTree.FromPolygons(vertices,t.tolist(),all_triangles=True)
    hand,body=tree(a),tree(b)
    hits=body.overlap(hand)
    best=float('inf')
    for src,ref,reverse in [(a,body,False),(b,hand,True)]:
        for i in np.unique(src):
            q,_,face,d=ref.find_nearest(vertices[i])
            if d<best:
                best=d
                if reverse:
                    face_id=np.nonzero(np.any(b==i,axis=1))[0][0]
                    target_point=v[i];delta=np.array(q)-target_point
                else:
                    face_id=face
                    target_point=np.array(q);delta=v[i]-target_point
    def edges(t):
        ends=t[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
        e,ii=np.unique(np.sort(ends,axis=1),axis=0,return_index=True)
        return v[e[:,0]],v[e[:,1]],ii//3
    x,y,_=edges(a)
    s,t,bi=edges(b)
    blo,bhi=np.minimum(s,t),np.maximum(s,t)
    for begin,end in zip(x,y):
        gap=np.maximum(0,np.maximum(blo-np.maximum(begin,end),np.minimum(begin,end)-bhi))
        idx=np.flatnonzero(np.einsum('ij,ij->i',gap,gap)<best*best)
        if not len(idx):continue
        u,w,h=end-begin,t[idx]-s[idx],begin-s[idx]
        uu=u@u
        ww=(w*w).sum(1);uw=w@u;uh=h@u;wh=(w*h).sum(1)
        det=uu*ww-uw*uw
        valid=det>1e-18
        sc=np.divide(uw*wh-ww*uh,det,out=np.zeros_like(det),where=valid)
        tc=np.divide(uu*wh-uw*uh,det,out=np.zeros_like(det),where=valid)
        good=valid&(sc>0)&(sc<1)&(tc>0)&(tc<1)
        if not good.any():continue
        disp=h+sc[:,None]*u-tc[:,None]*w
        distances=np.where(good,np.linalg.norm(disp,axis=1),np.inf)
        j=distances.argmin()
        if distances[j]<best:
            best=distances[j];delta=disp[j];face_id=bi[idx[j]];target_point=s[idx[j]]+tc[j]*w[j]
    tri=v[b[face_id]]
    sign=1 if delta@np.cross(tri[1]-tri[0],tri[2]-tri[0])>=0 else -1
    return dict(signed_mm=round(float(sign*best*1000),3) if not hits else 0,
                probe_point_m=(target_point+delta).round(6).tolist(),target_point_m=target_point.round(6).tolist(),
                intersecting_pairs=len(hits),target_face=int(np.flatnonzero(target)[face_id]))

path=p/'export/mm7_m242.glb'
sha=hashlib.sha256(path.read_bytes()).hexdigest()
gate=json.loads((p/'review/gates/gates.json').read_text())
assert gate['assets'][0]['sha256']==sha
g=Glb(path);m=Model(g);names=np.array([g.json['nodes'][i]['name'] for i in m.joints]);out=[];weights={}
for mi,mesh in enumerate(g.json['meshes']):
    pr=mesh['primitives'][0];a=pr['attributes']
    v=g.accessor(a['POSITION']);f=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    ids=g.accessor(a['JOINTS_0']).astype(int);wt=g.accessor(a['WEIGHTS_0']);wt/=wt.sum(1,keepdims=True)
    weights[mesh['name']]={n:int(np.any((ids==j)&(wt>0),axis=1).sum()) for j,n in enumerate(names) if 'Thigh' in n or 'Foot' in n}
    dom=names[ids[np.arange(len(v)),wt.argmax(1)]]
    labels=pieces(v,f)
    group={}
    for i in np.unique(labels):
        ns,counts=np.unique(dom[labels==i],return_counts=True)
        group[i]=ns[counts.argmax()]
    part=np.array([group[i] for i in labels[f[:,0]]])
    closed=closed_components(v,f,labels)
    # The long cowl and hanging sheets reach below the pelvis. Restrict the comparison
    # to their below-waist faces to measure the actual cloth where a thigh would be.
    hanging=[i for i in group if v[labels==i,1].min()<1.07 and
             (np.ptp(v[labels==i,1])>.42 or group[i].startswith('Robe'))]
    skirt=np.isin(labels[f[:,0]],hanging)&(v[f,1].mean(1)<1.20)
    assert skirt.any()
    lod='M242/'+('colour' if mi<4 else 'shadow')+str(mi%4)
    for row in gate['gates']:
        if row['lod']!=lod or row['gate']!='palm_thigh_deg' or row['status']!='FAIL':continue
        side=row['region'];prefix='B_'+side+'_'
        palm=part==prefix+'Hand';digits=np.char.startswith(part,prefix+'Finger')
        target=~(palm|digits|(part==prefix+'Forearm'))
        pal=m.world(m.sample(row['clip'],row['time_s']))[m.joints]@m.inverse_binds
        xyz=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',wt,pal[ids]),np.c_[v,np.ones(len(v))])[:,:3]
        entry={k:row[k] for k in ('lod','clip','region','frame_48hz','time_s','worst','threshold')}
        for k,probe in [('palm',palm),('digits',digits)]:
            hit=clearance(xyz,f,probe,target)
            hit['target_component_driver']=part[hit['target_face']]
            hit['enclosed_by_closed_body_components']=enclosed(xyz,f,labels,closed,probe,target)
            entry[k]=hit
        entry['palm_to_lower_shroud']=clearance(xyz,f,palm,skirt&target)
        out.append(entry)
assert len(out)==32
(p/'review/metrics/review1-palms.json').write_text(json.dumps(dict(sha256=sha,thigh_foot_influenced_vertices=weights,
    signed_convention='Nearest target face winding, positive on normal side. At an open edge or an edge/vertex tie the sign belongs to the reported incident face. Intersection count measures actual triangle crossings.',rows=out),indent=2)+'\n')
