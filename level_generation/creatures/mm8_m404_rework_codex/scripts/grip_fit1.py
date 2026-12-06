"""Fit welded physical claw and palm surfaces across held poses to the immutable per-LOD shaft and solid."""
from common import *
from scipy import sparse,ndimage
from scipy.sparse.linalg import lsmr
from merge_head_material import compact
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
near=sys.argv[-1]=='near'
prior=(ROOT/'work/correction1/physical-final.glb' if near else ROOT/'work/review1_before/export/mm8_m404.glb');g=Glb(prior);rig=gg.Glb(prior);c=json.loads((ROOT/'gates.json').read_text())
meshes=gg.load_meshes(rig);work=ROOT/'work/correction1';report={}
def sample_poses():
    data=[]
    for name,times in [('Standing',[0]),('Attack',[.10417,.222,.25,.3125,.46,.520833,.567,.65,.718,.9,1.166667,1.1875,1.208333]),
                       ('Hit',[.08,.25]),('Fidget',[1.65]),('Jog',[.25]),('Sprint',[.48]),('Death',[.020833,.095])]:
        if near and name=='Attack':times=sorted(set(times+[.5375,.6625,.55,.53333,.545833,.658333,.666667]))
        a=next(x for x in rig.doc['animations'] if x['name']==name)
        for t,w in zip(times,rig.pose(a,np.array(times))):data.append((name,t,gg.C@np.linalg.inv(w[rig.names['Socket_Sword']])@w))
    return data
poses=sample_poses()
def face_normal(a):return unit(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))
for mi in ((0,4) if near else (1,2,3,5,6,7)):
    mesh=meshes[mi];level=mi%4
    field=np.load(work/f'field{level}.npz');origin=field['origin'];step=float(field['step']);vol=field['field']
    def query(points,channel,gradient=False):
        q=((points-origin)/step).T
        if gradient:return np.stack([ndimage.map_coordinates(grad[channel][i],q,order=1,mode='nearest',prefilter=False) for i in range(3)],axis=1)
        return ndimage.map_coordinates(vol[:,:,:,channel],q,order=1,mode='nearest',prefilter=False)
    grad=[np.gradient(vol[...,i],step) for i in range(2)]
    vertices=mesh.vertices.copy();v0=vertices.copy();rec={}
    for side in ('L' if near else 'LR'):
        names=[f'B_{side}_Hand']+[b+'*' for b in c['hands'][side]['fingers']]
        sel=mesh.weight([f'B_{side}_Hand*',f'B_{side}_Finger*'])>.3
        ff=mesh.faces[sel[mesh.faces].all(1)]
        uniq,first,inv=np.unique(mesh.vertices.round(6),axis=0,return_index=True,return_inverse=True)
        ffw=inv[ff];ids=np.unique(ffw);remap=np.full(len(uniq),-1);remap[ids]=np.arange(len(ids));ffw=remap[ffw]
        # UV and material seams share a displacement. Keep the two claw webs anatomically independent.
        keep=np.unique(np.sort(ffw,axis=1),axis=0,return_index=True)[1];ff=ff[keep];ffw=ffw[keep]
        first=first[ids];nv=len(ids)
        edges=np.unique(np.sort(np.concatenate([ffw[:,[0,1]],ffw[:,[1,2]],ffw[:,[2,0]]]),axis=1),axis=0)
        edges=edges[edges[:,0]!=edges[:,1]]
        normrows=np.arange(len(edges));dist=np.linalg.norm(vertices[first[edges[:,0]]]-vertices[first[edges[:,1]]],axis=1)
        strength=np.clip(.010/np.maximum(dist,.004),.2,2)
        lap=sparse.csr_matrix((np.r_[strength,-strength],(np.tile(normrows,2),edges.T.ravel())),shape=(len(edges),nv))
        reg=sparse.vstack([sparse.eye(nv)*.045,lap*.14]).tocsr()
        reg=sparse.kron(reg,sparse.eye(3)).tocsr()
        ws=mesh.weights[first];js=mesh.joints[first]
        transforms=np.stack([np.einsum('nk,nkij->nij',ws,(w[mesh.skin_nodes]@mesh.bind)[js])[:,:3] for _,_,w in poses])
        bary=np.array([(i/4,j/4,1-(i+j)/4) for i in range(5) for j in range(5-i)]+[(1/3,1/3,1/3)])
        B=np.tile(bary,(len(ff),1));tr=np.repeat(ffw,len(bary),axis=0)
        shared=np.tile(np.array([np.allclose(b,[1/3]*3) or np.allclose(b*2,np.round(b*2)) for b in bary]),len(ff))
        groups=[((mesh.weight([n])[ff]@bary.T).ravel()>.3)&shared for n in names]
        assert all(gr.any() for gr in groups)
        # Work only on hand surfaces close to the physical shaft/guard.
        x0=vertices[first];x=x0.copy()
        p0=np.einsum('nij,nj->ni',transforms[0,:,:,:3],x0)+transforms[0,:,:,3]
        sy=np.einsum('si,sij->sj',B,p0[tr]);mask=(np.abs(sy[:,0])<.135)&(np.abs(sy[:,1])<.09)&(sy[:,2]>-.206)&(sy[:,2]<.235)
        B,tr=B[mask],tr[mask];groups=[gr[mask] for gr in groups]
        hist=[];best_score=1e5;best=x.copy()
        for it in range(72):
            vals=[];rhs=[];cols=[];depth=0.;gap=0.
            for T in transforms:
                pos=np.einsum('nij,nj->ni',T[:,:,:3],x)+T[:,:,3]
                pts=np.einsum('si,sij->sj',B,pos[tr])
                sd=query(pts,0);gd=query(pts,1);depth=max(depth,-sd.min())
                selected=np.flatnonzero(sd<-.00050)
                # Duplicate samples from seams and adjacent faces are left in the solve at equal physical weight.
                for which,ix,target,wgt in [(0,selected,.00025,.5)]+[(1,np.array([np.flatnonzero(gr)[np.argmin(gd[gr])]]),.00060,2.4) for gr in groups]:
                    if not len(ix):continue
                    current=(sd if which==0 else gd)[ix]
                    if which:gap=max(gap,current[0])
                    if which and current[0]<.00105:continue
                    normal=unit(query(pts[ix],which,True));tri=tr[ix]
                    J=np.einsum('ni,nkij->nkj',normal,T[tri,:,:3])*B[ix,:,None]
                    vals.append((J*wgt).reshape(-1,9));rhs.append((target-current)*wgt);cols.append((tri[:,:,None]*3+np.arange(3)).reshape(-1,9))
            hist.append([float(depth*1000),float(gap*1000)])
            score=max(depth,gap)+.1*(depth+gap)
            if score<best_score:best_score=score;best=x.copy()
            if not vals or (depth<(.00155 if near else .00092) and gap<.00155):break
            v=np.concatenate(vals);ci=np.concatenate(cols);n=len(v)
            A=sparse.csr_matrix((v.ravel(),(np.repeat(np.arange(n),9),ci.ravel())),shape=(n,3*nv))
            rhs=np.r_[np.concatenate(rhs),-.17*(reg@(x-x0).ravel())]
            dx=lsmr(sparse.vstack([A,reg]),rhs,atol=2e-6,btol=2e-6,maxiter=180)[0].reshape(-1,3)
            x+=dx*np.minimum(1,.004/np.maximum(np.linalg.norm(dx,axis=1,keepdims=True),1e-10))*.9
            if near:
                delta=x-x0;x=x0+delta*np.minimum(1,.0011/np.maximum(np.linalg.norm(delta,axis=1,keepdims=True),1e-10))
        dx=best-x0;used=remap[inv]>=0;vertices[used]+=dx[remap[inv[used]]]
        rec[side]=dict(solver_history_mm=hist,max_rest_delta_mm=np.linalg.norm(dx,axis=1).max()*1000)
    pr=g.json['meshes'][mi]['primitives'][0];at=pr['attributes'];at['POSITION']=g.append_accessor(vertices,'VEC3')
    # Preserve the reduction's custom split normals and rotate them with their local surface.
    norm=g.accessor(at['NORMAL']);t=mesh.faces;u=v0[t];v=vertices[t];area=np.linalg.norm(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]),axis=1)
    n0=np.zeros_like(norm);n1=n0.copy()
    for col in t.T:np.add.at(n0,col,face_normal(u)*area[:,None]);np.add.at(n1,col,face_normal(v)*area[:,None])
    n0,n1=unit(n0),unit(n1);ax=np.cross(n0,n1);rot=R.from_rotvec(unit(ax)*np.arctan2(np.linalg.norm(ax,axis=1),(n0*n1).sum(1))[:,None])
    at['NORMAL']=g.append_accessor(unit(rot.apply(norm)),'VEC3')
    report[mi]=rec;save(work/('near-grip.json' if near else 'grip-fit.json'),report);print(mi,[(k,v['solver_history_mm'][-1]) for k,v in rec.items()],flush=True)
g.json,g.bin=compact(g.json,g.bin);g.write(work/('finished.glb' if near else 'gripped.glb'))
