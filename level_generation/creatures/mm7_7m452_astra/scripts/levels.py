"""Separate close, middle and distance silhouette budgets. All weights come from the bind."""
import bpy,numpy as np,sys,json,os
from pathlib import Path
P=Path(__file__).resolve().parents[1]
W=P/'work'
sys.path.insert(0,str(P/'scripts'))
from uv_atlas import _xatlas,_signed
limits={
 "Skin": [1640,562,306,480,382,238,130],
 "Lock": [110,44,20,36,26,12,18],
 "Tie": [24,12,0,0,0,0,0],
 "Doublet": [276,110,66,106,82,52,30],
 "Fleece": [224,110,56,94,76,44,24],
 "Belt": [92,56,36,0,0,0,0],
 "Buckle": [44,0,0,0,0,0,0],
 "Panels": [232,112,68,88,84,48,32],
 "Hem": [148,60,0,0,0,0,0],
 "PalmL": [202,72,34,64,54,30,18],
 "PalmR": [202,72,34,64,54,30,18],
 "CuffL": [64,32,16,24,20,12,0],
 "CuffR": [64,32,16,24,20,12,0],
 "Hose": [282,112,58,102,90,54,32],
 "Boot": [184,76,44,66,58,36,24],
 "Instep": [114,52,32,46,40,28,20],
 "Sole": [80,36,20,0,0,0,0],
 "Hook": [150,84,48,90,74,44,26],
 "Haft": [96,46,34,50,42,30,20],
 "Bands": [104,44,0,32,16,0,0]
}
bpy.ops.wm.read_factory_settings(use_empty=True)
def simplify(v,f,w,n):
    idx,tri=np.unique(f,return_inverse=True)
    mesh=bpy.data.meshes.new("Part")
    mesh.from_pydata(v[idx].tolist(),[],tri.reshape(-1,3).tolist())
    mesh.update()
    obj=bpy.data.objects.new("Part",mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    for j in np.flatnonzero(w[idx].max(0)):
        group=obj.vertex_groups.new(name=str(j))
        for i in np.flatnonzero(w[idx,j]):group.add([int(i)],float(w[idx[i],j]),"REPLACE")
    mod=obj.modifiers.new("Budget","DECIMATE")
    mod.ratio=(n+.25)/len(f)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    V=np.array([p.co[:] for p in mesh.vertices])
    F=np.array([p.vertices[:] for p in mesh.polygons])
    weights=np.zeros((len(V),w.shape[1]))
    for p in mesh.vertices:
        for a in p.groups:weights[p.index,int(obj.vertex_groups[a.group].name)]=a.weight
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    assert np.min(weights.sum(1))>.98
    weights[np.arange(len(V))[:,None],np.argsort(-weights)[:,4:]]=0
    weights/=weights.sum(1,keepdims=True)
    # Decimation must not open the skin.
    e=np.vstack((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]))
    assert np.array_equal(np.sort(e[:,0]*len(V)+e[:,1]),np.sort(e[:,1]*len(V)+e[:,0]))
    assert np.min(np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1))>1.e-10
    # A collapsed, sealed shell can end as a single triangle and its reverse.
    # Such a pair has no volume and cancels its own normal.
    _,inv,counts=np.unique(np.sort(F,axis=1),axis=0,return_inverse=True,return_counts=True)
    F=F[counts[inv.ravel()]==1]
    ids,tri=np.unique(F,return_inverse=True)
    return V[ids],tri.reshape(-1,3),weights[ids]
def rails(v,f,w,name,k):
    # Both sides of a panel must follow the same diagonal when the skirt flexes.
    # Preserve the knee ring on the last level so the thigh cannot fold inside out.
    idx=np.unique(f)
    parts=[]
    def shell(ids,inset=0):
        m,n=ids.shape
        a=v[ids].copy()
        b=w[ids].copy()
        if inset:
            a[:,n//2:,:2]*=1-inset
            b[:,n//2:]=b[:,:n//2][:,::-1]
        q=[]
        def quad(i,j,k,l):
            q.extend([(i,j,k),(k,l,i)])
        for r in range(m-1):
            for i in range(n):
                j=(i+1)%n
                x,y=r*n+i,r*n+j
                if inset and i>=n//2:quad(x+n,x,y,y+n)
                else:quad(x,y,y+n,x+n)
        for start in (0,(m-1)*n):
            if inset:
                for i in range(n//2-1):
                    j=n-1-i
                    quad(start+i,start+i+1,start+j-1,start+j)
            else:
                q.extend((start,start+i,start+i+1) for i in range(1,n-1))
            if start==0:q[-(n-2):]=[p[::-1] for p in q[-(n-2):]]
        a=a.reshape(-1,3)
        q=np.array(q)
        p0,p1,p2=(a[q]-a.mean(0)).transpose(1,0,2)
        if np.sum(np.cross(p0,p1)*p2)<0:q=q[:,::-1]
        parts.append((a,q+sum(len(c[0]) for c in parts),b.reshape(-1,w.shape[1])))
    if name.startswith('Palm'):
        shell(idx.reshape(5,4))
    elif name=='Panels':
        ids=idx.reshape(4,3,18)
        for rows in ids:
            columns=[[0,2,4,6,8],[0,3,5,8],[0,4,8]][k]
            shell(rows[::1 if k==0 else 2][:,columns+[17-i for i in columns[::-1]]],.058)
    else:
        for leg in idx[:-90].reshape(2,11,12):
            shell(leg[[0,3,7,9]][:,::2])
        shell(idx[-90:].reshape(5,18)[[1,3]][:,[0,4,9,14]])
    return tuple(map(np.vstack,zip(*parts)))

def build(source,k):
    src=dict(np.load(W/f'{source}.npz'))
    v,f,w=[src[a] for a in 'vfw']
    verts=[];faces=[];bones=[];tags=[]
    totals={}
    l=k+1
    suffix=f'_LOD{l}' if k<3 else f'_shadow{k-3}'
    for i,name in enumerate(src['mats']):
        if name not in limits or not limits[name][k]:continue
        n=limits[name][k]
        group=f[src['mat']==i]
        if k==2 and name.startswith('Palm'):
            # Preserve a C-section around the shaft at the last switch. A
            # decimated web folds between fingers that share a single facet.
            side=name[-1]
            joint=list(src['names']).index('B_'+side+'_Hand')
            anchor=list(src['names']).index('B_R_FingerBase') if side=='R' else joint
            shell=[]
            for arc,width in [(-52,33),(6,46),(67,47),(128,45),(198,41)]:
                t=np.radians(arc)
                for x,r in [(-width,37),(width,37),(width,63),(-width,63)]:
                    y,z=77+r*np.sin(t),48-r*np.cos(t)
                    if arc==-52:y,z=(7,15) if r==37 else (-10,-19)
                    shell.append([x,y,z if side=='R' else -z])
            V=src['pos'][joint]+np.array(shell)@src['R'][joint].T*.001
            A=np.zeros((20,w.shape[1]))
            A[:,anchor]=1
            V,F,A=rails(V,np.arange(20),A,name,k)
        elif (name=='Panels' and k<3) or (name=='Hose' and k==2):
            V,F,A=rails(v,group,w,name,k)
        else:
            V,F,A=simplify(v,group,w,n)
        if k>=2 and name=='Lock':
            # Without the tie, continue the root inside the skull. The knot
            # turns in Death, so the bottom of the root follows B_Head.
            root=np.argsort(np.linalg.norm(V-[0,-.004,1.725],axis=1))[:2]
            V[root,1:]-=np.mean(V[root,1:],axis=0)-[-.034,1.674]
            A[root]=0
            A[root,list(src['names']).index('B_Head')]=1
        if k>=2 and name=='Skin' and k!=6:
            # Widen the ear attachments where decimation shaves the temples.
            x,y,z=V.T
            ear=(abs(x)>.068)&(abs(x)<.082)&(y>-.064)&(y<-.048)&(z>1.578)&(z<1.606)
            if k==2:assert ear.sum()==4
            V[ear,0]*=.74
        if k==6 and name=='Boot':
            V[V[:,2]>.32,2]+=.057
        if k==6 and name.startswith('Palm'):
            # Shadow 3 omits cuffs. Bridge to the forearm under them.
            arm=list(src['names']).index('B_'+name[-1]+'_ForearmTwist')
            wrist=src['pos'][list(src['names']).index('B_'+name[-1]+'_Hand')]
            end=np.argsort(np.linalg.norm(V-wrist,axis=1))[:2]
            V[end]+=.32*(src['pos'][arm]-wrist)
            A[end]=0
            A[end,arm]=1
        faces.extend(F+len(verts))
        bones.extend(A)
        verts.extend(V)
        tags.extend([i]*len(F))
        totals[str(name)]=len(F)
    print(source,suffix,len(faces),totals,flush=True)
    v,f,w=map(np.asarray,(verts,faces,bones))
    assert len(f)<=([4000,1600,900,1200,1000,600,350] if source=='rig' else [352,176,84,176,132,76,46])[k]
    target=W/f'{source}{suffix}.npz'
    if k<3 and target.exists():
        # Keep chart corners fixed after paint, including the distance sets.
        assert np.array_equal(f,np.load(target)['f'])
    np.savez(W/f'{source}{suffix}.npz',v=v,f=f,w=w,mat=tags,mats=src['mats'])
    if k>=3:return totals
    centre=v[f].mean(1)
    head=(centre[:,2]>1.44)&(abs(centre[:,0])<.135)
    for part in (['bill'] if source=='bill' else ['head','body']):
        which=np.arange(len(f)) if part=='bill' else np.flatnonzero(head==(part=='head'))
        size=([1024,512,256] if part=='body' else [512,256,256])[k]
        path=W/f'{part}{suffix}_uv.npz'
        if path.exists():
            old=np.load(path)
            assert np.array_equal(old['which'],which) and old['size']==size
            np.savez(path,which=which,uv=old['uv'],pos=v[f[which]],size=size)
            continue
        ids,tri=np.unique(f[which],return_inverse=True)
        tri=tri.reshape(-1,3)
        uv=_xatlas('charts',dict(positions=v[ids],triangles=tri))['uv']
        uv=_xatlas('pack',dict(uv=uv,vert=tri),'--size',size,'--padding',2,'--steps',1)['uv']
        assert np.min(abs(_signed(uv)))>0 and uv.min()>=0 and uv.max()<=1
        np.savez(W/f'{part}{suffix}_uv.npz',which=which,uv=uv,pos=v[f[which]],size=size)
    return totals
record=P/'review/stop_b/checks/budgets.json'
totals=json.loads(record.read_text()) if record.exists() else {}
for src in ['rig','bill']:
    for i in (2,1,0,3,4,5,6):
        if os.getenv('DISTANT') and (src!='rig' or i<2):continue
        totals[src+str(i)]=build(src,i)
(P/'review/stop_b/checks/budgets.json').write_text(json.dumps(totals,indent=2))
