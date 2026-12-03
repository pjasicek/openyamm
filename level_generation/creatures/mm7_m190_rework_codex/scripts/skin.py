"""Repair the braced fist in its solved pose and move the concealed hip skin inside its mail skirt."""
from common import *
from scipy.spatial import cKDTree
from body import accessor
from scipy.spatial.transform import Rotation as R

def attributes(g,p):
    return {k:g.accessor(i) for k,i in p['attributes'].items()}

def fix_trunk(g):
    old=Glb(OLD)
    names=[g.json['nodes'][j]['name'] for j in g.json['skins'][0]['joints']]
    result={}
    for lod in range(4):
        _,ref,reftri=primitive(old,lod);fc,vc=components(ref,reftri)
        # Identify the bare thighs and fused torso on each reduced topology.
        stats={c:(ref[reftri[fc==c].ravel()].min(0),ref[reftri[fc==c].ravel()].max(0)) for c in np.unique(fc)}
        thigh=next(c for c,(lo,hi) in stats.items() if .25<lo[1]<.33 and .60<hi[1]<.69)
        torso=max(np.unique(fc),key=lambda c:np.sum(fc==c))
        tree=cKDTree(ref)
        p,xyz,faces=primitive(g,lod);a=attributes(g,p);_,near=tree.query(xyz)
        is_leg=(vc[near]==thigh)
        height=xyz[:,1]
        # Shrink only upper thighs beneath the mail and gradually relax at the visible hem.
        cover=np.clip((height-.372)/.062,0,1)*np.clip((.67-height)/.05,0,1)*is_leg
        radial=xyz-np.column_stack([np.sign(xyz[:,0])*.105,np.zeros(len(xyz)),np.full(len(xyz),.036)])
        radial[:,1]=0
        # The mail already models the hips. Taper the covered leg ends into its hollow and keep the exposed knees.
        upper=np.maximum(height-.385,0)*is_leg
        taper=np.clip(upper/.10,0,1)
        offset=-radial*(.72*taper[:,None])
        offset[:,1]=.055*np.tanh(upper/.055)-upper
        other=(vc[near]==torso)&(height>.65)&(height<.79)
        dense=np.zeros((len(xyz),len(names)))
        for key in ('0','1'):
            if 'WEIGHTS_'+key in a:
                ww=a['WEIGHTS_'+key];jj=a['JOINTS_'+key].astype(int)
                np.add.at(dense,(np.arange(len(xyz))[:,None],jj),ww)
        th=[names.index('B_'+s+'_Thigh') for s in 'LR'];cl=[names.index('B_'+s+'_Clavicle') for s in 'LR']
        bad=other&(dense[:,th].sum(1)>.001)&(dense[:,cl].sum(1)>.001)
        for k in th+cl:
            dense[bad,names.index('B_Spine')]+=dense[bad,k];dense[bad,k]=0
        # Beneath the mail, let the upper leg follow the enclosing skirt as the knee bends.
        skirt=np.flatnonzero(np.isin(vc[near],[6,10]))
        d,kk=cKDTree(xyz[skirt]).query(xyz,k=8)
        mix=(cover*.66*np.clip((.08-d[:,0])/.04,0,1))[:,None]
        factor=1/np.maximum(d,.004)**2;factor/=factor.sum(1,keepdims=True)
        dense=dense*(1-mix)+np.einsum('nk,nkj->nj',factor,dense[skirt[kk]])*mix
        changed=bad|(mix[:,0]>0)
        # In LOD0/1 three mouth fans share the position of a remote braid vertex.
        # Their UV vertices are separate. Seat each fan just inside its own lip boundary.
        tips=np.zeros(len(xyz),bool)
        if lod<2:
            point=np.array([-.112,.821,.177])
            fpos=xyz[faces]
            has_tip=np.linalg.norm(fpos-point,axis=-1)<.001
            bad_faces=np.flatnonzero(has_tip.any(1)&(fpos[:,:,1].max(1)>1.05))
            groups=[]
            for fi in bad_faces:
                edge={tuple(v) for v in fpos[fi,~has_tip[fi]]}
                overlap=[i for i,(other,_) in enumerate(groups) if edge&other]
                grouped=[fi]
                for i in reversed(overlap):
                    old_edge,indices=groups.pop(i);edge.update(old_edge);grouped+=indices
                groups.append((edge,grouped))
            assert bad_faces.size and groups
            for edge,group in groups:
                ids=np.unique(faces[group][has_tip[group]])
                center=np.mean(list(edge),axis=0)-[0,0,.002]
                assert np.all(center[1]>1.00)
                offset[ids]=center-xyz[ids]
                dense[ids]=0;dense[ids,names.index('B_Head')]=1.
                tips[ids]=True
            changed|=tips
        order=np.argsort(-dense,axis=1,kind='stable')
        if changed.any():
            for n in range(1+int('WEIGHTS_1' in a)):
                js=a[f'JOINTS_{n}'];ws=a[f'WEIGHTS_{n}'];take=order[changed,n*4:n*4+4]
                js[changed]=take
                total=np.take_along_axis(dense[changed],order[changed,:(8 if 'WEIGHTS_1' in a else 4)],axis=1).sum(1)
                ws[changed]=np.take_along_axis(dense[changed],take,axis=1)/total[:,None]
                for k,buf,ctype in [(f'JOINTS_{n}',js,5123),(f'WEIGHTS_{n}',ws,5126)]:
                    ind=accessor(g,buf,'VEC4',ctype)
                    for mi in (lod,lod+4):g.json['meshes'][mi]['primitives'][0]['attributes'][k]=ind
        for mi in (lod,lod+4):
            q,coords,_=primitive(g,mi)
            q['attributes']['POSITION']=accessor(g,coords+offset,'VEC3',5126)
        result[lod]={'concealed_vertices':int((cover>0).sum()),'conflicting_belly_weights':int(bad.sum()),'mouth_fan_corners':int(tips.sum())}
    return result

def fit_grip(g):
    m=Model(g);ix=index(m);w=m.world(m.sample('Standing',0));socket=w[ix['Sword']]
    pal=w[m.joints]@m.inverse_binds
    names=np.array([g.json['nodes'][i]['name'] for i in m.joints]);metrics={}
    for lod in range(4):
        p,pos,tri=primitive(g,lod);a=attributes(g,p);j=a['JOINTS_0'].astype(int);weights=a['WEIGHTS_0']
        dom=names[j[np.arange(len(pos)),weights.argmax(1)]]
        hand=np.array([n.startswith('B_R_Finger') or n=='B_R_Hand' for n in dom])
        mat=np.einsum('nk,nkij->nij',weights,pal[j])
        if 'WEIGHTS_1' in a:
            mat+=np.einsum('nk,nkij->nij',a['WEIGHTS_1'],pal[a['JOINTS_1'].astype(int)])
        h=np.c_[pos,np.ones(len(pos))]
        xyz=(np.einsum('nij,nj->ni',mat,h)@np.linalg.inv(socket).T)[:,:3]
        radial=xyz[:,[0,2]];r=np.linalg.norm(radial,axis=1)
        # Ease to zero over the outer pad to keep the thumb and knuckle silhouettes.
        pad=np.maximum(.0165-r,0)*hand*np.clip((.079-np.abs(xyz[:,1]))/.012,0,1)
        shift=np.zeros_like(pos);shift[:,[0,2]]=normalize(radial)*pad[:,None]
        delta=np.linalg.solve(mat[:,:3,:3],(shift@socket[:3,:3].T)[...,None])[...,0]
        def normals(x):
            a,b,c=x[tri].transpose(1,0,2);fn=np.cross(b-a,c-a)
            _,group=np.unique(pos,axis=0,return_inverse=True);group=group.ravel();n=np.zeros((group.max()+1,3))
            for k in range(3):np.add.at(n,group[tri[:,k]],fn)
            return normalize(n)[group]
        n0,n1=normals(pos),normals(pos+delta);orig=a['NORMAL'].copy()
        edited=hand&(np.linalg.norm(n1-n0,axis=1)>1.e-5)
        for k in np.flatnonzero(edited):
            axis=np.cross(n0[k],n1[k]);angle=np.arctan2(np.linalg.norm(axis),n0[k]@n1[k])
            orig[k]=R.from_rotvec(normalize(axis)*angle).apply(orig[k])
        ind=accessor(g,orig,'VEC3',5126)
        for mi in (lod,lod+4):
            pr,coords,_=primitive(g,mi);pr['attributes']['POSITION']=accessor(g,coords+delta,'VEC3',5126)
            pr['attributes']['NORMAL']=ind
        metrics[lod]={'moved':int((pad>.0001).sum()),'max_mm':float(pad.max()*1000)}
    return metrics
