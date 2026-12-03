"""Measure the skinned mesh in all eight render paths, including both glTF joint sets on far LODs."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.spatial import cKDTree
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared'),str(P.parent/'claude_shared/floor')]
from glb_pose import Model,Glb
from detached_parts_audit import closest_on_triangles
from glb import Glb as Raw
def arrays(g,level):
    pts=[];faces=[];joints=[];weights=[]
    for pr in g.doc['meshes'][level]['primitives']:
        at=pr['attributes'];pos=g.accessor(at['POSITION']);tri=g.accessor(pr['indices']).reshape(-1,3)
        faces.extend(tri+len(pts));pts.extend(pos)
        j=g.accessor(at['JOINTS_0']);w=g.accessor(at['WEIGHTS_0'])
        if 'JOINTS_1' in at:
            j=np.c_[j,g.accessor(at['JOINTS_1'])];w=np.c_[w,g.accessor(at['WEIGHTS_1'])]
        else:j=np.pad(j,((0,0),(0,4)));w=np.pad(w,((0,0),(0,4)))
        joints.extend(j);weights.extend(w)
    return np.array(pts),np.array(faces),np.array(joints),np.array(weights)
def skin(a,mat):
    v,tr,j,w=a
    assert np.abs(w.sum(1)-1).max()<2e-4
    return np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',w,mat[j]),np.c_[v,np.ones(len(v))])[:,:3]
def distances(pts,xyz,faces,exact=True):
    surface=xyz[faces];centers=surface.mean(1);tree=cKDTree(centers);ids=tree.query(pts,k=12)[1]
    near=surface[ids].reshape(-1,3,3)
    close,bary=closest_on_triangles(np.repeat(pts,12,axis=0),*near.transpose(1,0,2))
    bound=np.minimum(np.linalg.norm(close.reshape(len(pts),12,3)-pts[:,None],axis=2).min(1),cKDTree(xyz).query(pts)[0])
    # Any triangle closer than the current upper bound has its centroid within upper bound plus circumradius.
    rad=np.linalg.norm(surface-centers[:,None],axis=2).max(1)
    for i in np.flatnonzero(bound>.003) if exact else ():
        ix=np.array(tree.query_ball_point(pts[i],bound[i]+rad.max()))
        ix=ix[np.linalg.norm(centers[ix]-pts[i],axis=1)<=bound[i]+rad[ix]]
        if len(ix):
            exact,_=closest_on_triangles(np.repeat(pts[i,None],len(ix),axis=0),*surface[ix].transpose(1,0,2))
            bound[i]=min(bound[i],np.linalg.norm(exact-pts[i],axis=1).min())
    return bound
def mask(x,t,angle,bounds):
    xy=np.c_[x[:,0]*np.cos(angle)-x[:,2]*np.sin(angle),-x[:,1]]
    im=Image.new('1',(400,400));dd=ImageDraw.Draw(im)
    for tri in ((xy-bounds)*140).astype('i')[t]:dd.polygon([tuple(y) for y in tri],fill=1)
    return np.asarray(im)
def doubles(x,tr):
    _,v=np.unique(np.round(x,6),axis=0,return_inverse=True)
    _,c=np.unique(np.sort(v[tr],axis=1),axis=0,return_counts=True)
    return int((c==2).sum())
def oriented_pair_stats(g):
    stats={}
    for lod,mesh in enumerate(g.doc['meshes']):
        part=[]
        for pr in mesh['primitives']:
            x=g.accessor(pr['attributes']['POSITION'])
            tr=g.accessor(pr['indices']).reshape(-1,3)
            _,ix=np.unique(x.round(6),axis=0,return_inverse=True)
            keys=ix[tr];groups={}
            for i,key in enumerate(keys):groups.setdefault(tuple(sorted(key)),[]).append(i)
            rev=0;same=0;area=0
            surf=x[tr]
            norm=np.cross(surf[:,1]-surf[:,0],surf[:,2]-surf[:,0])
            for group in groups.values():
                if len(group)<2:continue
                for j in group[1:]:
                    if np.dot(norm[group[0]],norm[j])<0:
                        rev+=1;area+=np.linalg.norm(norm[j])/2
                    else:same+=1
            part.append(dict(reverse=rev,same_orientation=same,reverse_surface_m2=float(area)))
        stats[mesh.get('name',str(lod))]=part
    return stats
src=P/'work/before_rework/mm6_hrp.glb';red=P/'work/reduced.glb';dst=P/'export/mm6_hrp.glb'
original=Model(Glb(src));candidate=Model(Glb(dst))
before=arrays(Raw(src),0);reduce=arrays(Raw(red),0);g=Raw(dst)
paths=[arrays(g,i) for i in range(8)]
rows=[];drift=[];rng=np.random.default_rng(413)
# Same native pose on both sides isolates geometric drift from intentionally changed motion.
for role in original.clips:
    for t in np.linspace(0,max(original.clip_times(role)),7):
        pal=original.world(original.sample(role,t))[original.joints]@original.inverse_binds
        aa,bb=skin(before,pal),skin(reduce,pal)
        errors=[]
        for x,tr,y,to in [(aa,before[1],bb,reduce[1]),(bb,reduce[1],aa,before[1])]:
            # Every face centroid plus every surviving endpoint, including thin/reverse faces.
            errors.extend(distances(np.r_[x,x[tr].mean(1)],y,to))
        ious=[]
        for angle in [0,.7854,1.5708]:
            ma=mask(aa,before[1],angle,[-1.42,-2.14]);mb=mask(bb,reduce[1],angle,[-1.42,-2.14])
            ious.append(float((ma&mb).sum()/(ma|mb).sum()))
        drift.append(dict(role=role,t=float(t),p99_mm=float(np.percentile(errors,99)*1000),max_mm=float(max(errors)*1000),min_iou=min(ious)))
if '--geometry-only' in sys.argv:
    (P/'work/geometry-trial.json').write_text(json.dumps(drift,indent=2))
    print('near drift',max(q['p99_mm'] for q in drift),max(q['max_mm'] for q in drift),min(q['min_iou'] for q in drift),flush=True)
    sys.exit(0)
# The same triangle in the shadow pass must have the same pose, regardless of vertex ordering or seam splits.
for role in candidate.clips:
    dur=max(candidate.clip_times(role))
    for t in np.linspace(0,dur,11):
        pal=candidate.world(candidate.sample(role,t))[candidate.joints]@candidate.inverse_binds
        pos=[skin(a,pal) for a in paths]
        angles=(0,.7854,1.5708)
        base_masks=[mask(pos[0],paths[0][1],angle,[-1.42,-2.14]) for angle in angles]
        for lod in range(4):
            a=pos[lod][paths[lod][1]];b=pos[lod+4][paths[lod+4][1]]
            delta=float(abs(a-b).max())
            assert delta<2.e-5,(role,t,lod,delta)
            de=distances(pos[lod][paths[lod][1]].mean(1)[::5],pos[0],paths[0][1],False) if lod else np.zeros(1)
            iou=[]
            for angle,base_mask in zip(angles,base_masks):
                cmp=mask(pos[lod],paths[lod][1],angle,[-1.42,-2.14]) if lod else base_mask
                iou.append(float((cmp&base_mask).sum()/(cmp|base_mask).sum()))
            rows.append(dict(role=role,t=float(t),lod=lod,min_silhouette_iou=min(iou),shadow_delta_m=delta,far_p95_mm=float(np.percentile(de,95)*1000),
                minY=float(a[:,:,1].min()),maxY=float(a[:,:,1].max())))
for lod in range(4):
    assert [r['name'] for r in g.doc['extensions']['KHR_materials_variants']['variants']]==['hrp_a','hrp_b','hrp_c']
    for k,pr in enumerate(g.doc['meshes'][lod]['primitives']):
        ids=[pr['material']]*3
        for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
            for i in m['variants']:ids[i]=m['material']
        assert len(set(ids))==(1 if k==1 else 3)
result=dict(oriented_pairs_before=oriented_pair_stats(Raw(src)),oriented_pairs_after=oriented_pair_stats(g),triangles=[len(a[1]) for a in paths],doubles=[doubles(a[0],a[1]) for a in paths],drift=drift,poses=rows)
(P/'review/lods.json').write_text(json.dumps(result,indent=2))
