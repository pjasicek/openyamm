"""Refit the existing coarse claw/palm surfaces to the actual hilt. Leave LOD0, joint contacts and socket motion intact."""
from common import *
from scipy.spatial import cKDTree
sys.path.insert(0,str(SHARED))
from detached_parts_audit import closest_on_triangles
from merge_head_material import compact
g=Glb(EXPORT);m=Model(g);vg=Glb(SWORD);n={node['name']:i for i,node in enumerate(g.json['nodes'])}
w=m.world(m.sample('Standing',0));socket=np.linalg.inv(w[n['Socket_Sword']])
rep={}
for l in (1,2,3):
    sp=vg.json['meshes'][l]['primitives'][0];sv=vg.accessor(sp['attributes']['POSITION']);tri=sv[vg.accessor(sp['indices']).astype(int).reshape(-1,3)]
    use=(tri[:,:,1].min(1)>-.175)&(tri[:,:,1].max(1)<.151)&(abs(tri[:,:,0]).max(1)<.049)
    shaft=tri[use];assert len(shaft)>=4
    def closest(pts):
        count=len(shaft);q,_=closest_on_triangles(np.repeat(pts,count,axis=0),*np.tile(shaft,(len(pts),1,1)).transpose(1,0,2))
        q=q.reshape(len(pts),count,3);dist=np.linalg.norm(q-pts[:,None],axis=-1);ix=dist.argmin(1);return q[np.arange(len(pts)),ix]
    orig=g.json['meshes'][l]['primitives'][0]['attributes']
    v=g.accessor(orig['POSITION']);js=g.accessor(orig['JOINTS_0']).astype(int);ws=g.accessor(orig['WEIGHTS_0']);ws/=ws.sum(1)[:,None]
    skin=socket@w[m.joints]@m.inverse_binds
    mix=np.einsum('nk,nkij->nij',ws,skin[js])
    loc=np.einsum('nij,nj->ni',mix[:,:3,:3],v)+mix[:,:3,3]
    dom=np.array([g.json['nodes'][i]['name'] for i in m.joints])[js[np.arange(len(v)),ws.argmax(1)]]
    delta=np.zeros_like(v)
    for side in 'LR':
        hand=np.array([s.startswith(f'B_{side}_Finger') or s==f'B_{side}_Hand' for s in dom])
        vv=loc[hand].copy();base=vv.copy()
        for it in range(3):
            # Move penetrating vertices first, then bring the nearest point of each native claw to the shaft.
            q=closest(vv);normal=q.copy();normal[:,1]=0;normal=unit(normal)
            signed=((vv-q)*normal).sum(1)
            near=(vv[:,1]>-.145)&(vv[:,1]<.132)&(signed<.0005)
            vv[near]+=normal[near]*(.0005-signed[near,None])
            for chain in ['Hand','Finger0','Finger1','Finger2','Finger4']:
                group=np.char.startswith(dom[hand],f'B_{side}_{chain}')
                if not group.any():continue
                ix=np.flatnonzero(group);qq=closest(vv[ix]);dist=np.linalg.norm(vv[ix]-qq,axis=1);k=dist.argmin()
                if dist[k]<.0016:continue
                anchor=ix[k];shift=(qq[k]-vv[anchor])*(1-.0016/dist[k])
                # Keep the contour continuous across each finger's adjacent joint and the connected palm web.
                r=np.linalg.norm(v[hand]-v[hand][anchor],axis=1)
                influence=np.exp(-.5*(r/.025)**2)*np.where(group,1.,.28)
                vv+=influence[:,None]*shift
        displacement=vv-base;limit={1:.004,2:.009,3:.015}[l]
        displacement*=np.minimum(1,limit/np.maximum(np.linalg.norm(displacement,axis=1,keepdims=True),1e-8))
        delta[hand]=np.linalg.solve(mix[hand,:3,:3],displacement[:,:,None])[:,:,0]
    # The shadow mesh uses the same fit at the same physical surface point, with its own accepted bias.
    for index in (l,l+4):
        a=g.json['meshes'][index]['primitives'][0]['attributes']
        pos=g.accessor(a['POSITION']);di,ix=cKDTree(v).query(pos)
        dd=delta[ix] if index!=l else delta
        a['POSITION']=g.append_accessor(pos+dd,'VEC3')
        # Preserve the approved custom normals, transported through each affected face's deformation gradient.
        pr=g.json['meshes'][index]['primitives'][0];idx=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        normal=g.accessor(a['NORMAL']);old=pos[idx];new=(pos+dd)[idx]
        def face_normal(pts):return unit(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]))
        f0,f1=face_normal(old),face_normal(new);area=np.linalg.norm(np.cross(old[:,1]-old[:,0],old[:,2]-old[:,0]),axis=1)
        n0=np.zeros_like(normal);n1=n0.copy()
        for c in idx.T:np.add.at(n0,c,f0*area[:,None]);np.add.at(n1,c,f1*area[:,None])
        n0,n1=unit(n0),unit(n1);axis=np.cross(n0,n1);rot=R.from_rotvec(unit(axis)*np.arctan2(np.linalg.norm(axis,axis=1),(n0*n1).sum(1))[:,None])
        a['NORMAL']=g.append_accessor(unit(rot.apply(normal)),'VEC3')
    rep[l]=dict(vertices=int(np.sum(np.linalg.norm(delta,axis=1)>1e-6)),max_mm=float(1000*np.linalg.norm(delta,axis=1).max()))
g.json,g.bin=compact(g.json,g.bin);g.write(EXPORT);save(ROOT/'review/coarse-grips.json',rep)
