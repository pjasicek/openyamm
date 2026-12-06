"""Exact triangle-feature distance at each original worst intersection and its two 48 Hz neighbours."""
from revision_common import *
from triangle_points import closest
from scipy.spatial import cKDTree
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
def triangle_distance(a,b):
    # For disjoint triangles the minimum is vertex/face or edge/edge. A face crossing has distance zero.
    out=np.full(len(a),np.inf);cross=np.zeros(len(a),bool)
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    for p,q in ((a,b),(b,a)):
        for i in range(3):
            loc,_=closest(q,p[:,i]);out=np.minimum(out,np.linalg.norm(loc-p[:,i],axis=1))
            s=p[:,i];d=p[:,(i+1)%3]-s;e=q[:,1]-q[:,0];f=q[:,2]-q[:,0];z=np.cross(d,f);det=dot(e,z)
            inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-14)
            v=s-q[:,0];u=dot(v,z)*inv;n=np.cross(v,e);w=dot(d,n)*inv;h=dot(f,n)*inv
            cross|=(abs(det)>1e-14)&(u>=0)&(w>=0)&(u+w<=1)&(h>=0)&(h<=1)
    for i in range(3):
        for j in range(3):
            u=a[:,(i+1)%3]-a[:,i];v=b[:,(j+1)%3]-b[:,j];w=a[:,i]-b[:,j]
            x,y,z,d,e=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w);det=x*z-y*y
            s=np.divide(y*e-z*d,det,out=np.zeros_like(det),where=det>1e-18);t=np.divide(x*e-y*d,det,out=np.zeros_like(det),where=det>1e-18)
            valid=(det>1e-18)&(s>=0)&(s<=1)&(t>=0)&(t<=1)
            dist=np.linalg.norm(w+s[:,None]*u-t[:,None]*v,axis=1);out=np.minimum(out,np.where(valid,dist,np.inf))
    out[cross]=0;return out,cross
def nearest(p,q):
    vp=p.mean(1);vq=q.mean(1);tr=cKDTree(vq);dist,js=tr.query(vp);i=dist.argmin()
    best=triangle_distance(p[i:i+1],q[js[i]:js[i]+1])[0][0]
    rp=np.linalg.norm(p-vp[:,None],axis=2).max(1);rq=np.linalg.norm(q-vq[:,None],axis=2).max(1)
    inds=tr.query_ball_point(vp,best+rp+rq.max()+1e-9);ii=np.repeat(np.arange(len(p)),[len(x) for x in inds]);jj=np.concatenate([x for x in inds if len(x)]).astype(int)
    ok=np.linalg.norm(vp[ii]-vq[jj],axis=1)<=best+rp[ii]+rq[jj]+1e-8;ii=ii[ok];jj=jj[ok]
    ds,cross=triangle_distance(p[ii],q[jj]);k=ds.argmin()
    return int(ii[k]),int(jj[k]),ds[k],int(cross.sum())
parent=json.loads((V/'parent-overlaps.json').read_text());result=[]
for label,path in [('parent',PARENT),('revision',EXPORT)]:
    rig=gg.Glb(path);meshes={m.label:m for m in gg.load_meshes(rig)}
    for clip,anim,start,end in rig.clips():
        for lod,rec in parent[clip].items():
            m=meshes[lod]
            for pair,row in rec.items():
                hand,region=pair.split(' vs ');side=hand[0]
                def triangles(pats):
                    mask=m.weight(pats)>.65;return np.flatnonzero(mask[m.faces].all(1))
                h=triangles([f'B_{side}_Hand',f'B_{side}_Finger*'])
                target=triangles(['B_*_Thigh','B_*_Calf'] if region=='legs' else ['B_*_Foot','B_*_Toe0'])
                times=np.clip(row['time']+np.array([-1/48,0,1/48]),0,end)
                for t,w in zip(times,rig.pose(anim,times)):
                    tri=m.posed(w)[m.faces];a,b,dist,n=nearest(tri[h],tri[target])
                    result.append(dict(asset=label,clip=clip,lod=lod,pair=pair,original_s=row['time'],sample_s=t,triangles=[int(h[a]),int(target[b])],clearance_mm=dist*1000,crossing_pairs=n))
save(V/'clearance-frames.json',dict(source=sha(EXPORT),rows=result))
# The legacy length checker recognises zero segments on this fitted skeleton. Use the actual skin joints.
rig=gg.Glb(EXPORT);joint_set=set(rig.doc['skins'][0]['joints'])
segments=[(i,j) for j,i in rig.parents.items() if i in joint_set and j in joint_set and rig.nodes[j]['name']!='B_Pelvis']
ia,ib=np.array(segments).T;rest=np.linalg.norm(rig.rest[ia,:3,3]-rig.rest[ib,:3,3],axis=1)
assert len(segments)>50
records={}
for clip,anim,start,end in rig.clips():
    keys=np.concatenate([rig.accessor(s['input']).ravel() for s in anim['samplers']])
    times=np.unique(np.r_[keys,np.linspace(start,end,541)]);pose=rig.pose(anim,times)
    delta=1000*(np.linalg.norm(pose[:,:,:3,3][:,ia]-pose[:,:,:3,3][:,ib],axis=2)-rest)
    stamp,index=np.unravel_index(abs(delta).argmax(),delta.shape)
    records[clip]=dict(samples=len(times),max_length_change_mm=float(delta[stamp,index]),time_s=float(times[stamp]),
        segment=[rig.nodes[j]['name'] for j in segments[index]])
save(V/'joint-spans.json',dict(source=sha(EXPORT),segments=len(segments),clips=records))
