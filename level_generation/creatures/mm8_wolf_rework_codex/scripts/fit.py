"""Fit MM9's WOLF joint frames and topology to the approved mesh landmarks in model space."""
from common import *
from scipy.spatial.transform import Rotation as R
from glb import Glb as Editor
DREF=P.parent/'mm9_wolf_claude/source/wolf/wolf.glb'
DONOR=REPO/'assets_source/worlds/mm9/models/mm9_wolf.glb'
MAP=dict(zip('Scene_Root Bone33 Bone35 Bone32 Bone26 Bone27 Bone28 Bone30 Bone37 Bone39 Bone34 Bone21 Bone22 Bone23 Bone24'.split(),
             'Root Spine1 Spine2 Spine3 Neck1 Head Muzzle Jaw Ear_L Ear_R Tail1 Tail2 Tail3 Tail4 Tail5'.split()))
MAP['Scene Root']=MAP.pop('Scene_Root')
for suffix,front,hind in [('L',[11,12,13,19],[1,2,3,9]),('R',[16,17,18,5],[6,7,8,42])]:
    for j,n in zip(front+hind,['UpperArm','ForeArm','FrontPaw','FrontToe','Thigh','Shin','HindPaw','HindToe']):
        MAP[f'Bone{j:02}']=n+'_'+suffix
def names(m):return {n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
def decompose(m):
    s=np.linalg.norm(m[:3,:3],axis=0)
    return m[:3,3].copy(),R.from_matrix(m[:3,:3]/s).as_quat(),s
def fit():
    g=Glb(P/'work/paint.glb'); src=Model(g); ns=names(src); old=src.world({})
    donor=Model(Glb(DONOR)); ds=names(donor); dw=donor.world({})
    raw=Model(Glb(DREF))
    assert {raw.glb.json['nodes'][i]['name'] for i in raw.joints}==set(MAP) and len(raw.clips)==17
    doc=g.json;nodes=doc['nodes']; skin=doc['skins'][0]; nativej=skin['joints'][:]
    xyz={n:old[i,:3,3] for n,i in ns.items()}
    xyz.update(Root=[0,0,0],Muzzle=[.021,.285,.464],Ear_L=[.071,.388,.346],Ear_R=[-.059,.389,.321])
    for s,sign in [('L',1),('R',-1)]:
        xyz['FrontToe_'+s]=[sign*.152,.029,xyz['FrontPaw_'+s][2]+.043]
        xyz['HindToe_'+s]=[sign*.179,.03,xyz['HindPaw_'+s][2]+.059]
    for n in MAP.values():
        if n not in ns:
            ns[n]=len(nodes);nodes.append(dict(name=n));skin['joints'].append(ns[n])
    W={i:old[i].copy() for i in range(len(old))}
    for d,n in MAP.items():
        i=ns[n]; W[i]=np.eye(4);W[i][:3,:3]=R.from_matrix(dw[ds[d],:3,:3]).as_matrix();W[i][:3,3]=xyz[n]
        nodes[i]['extras']={'mm9_donor_joint':d}
    joint=set(skin['joints']);parent={}
    for i in joint:nodes[i].pop('children',None)
    rig=ns['Wolf_Rig'];nodes[rig]['children']=[ns['Wolf'],ns['Root']];parent[ns['Root']]=rig
    for d,n in MAP.items():
        if n=='Root':continue
        parent[ns[n]]=ns[MAP[donor.glb.json['nodes'][donor.parent[ds[d]]]['name']]]
    parent[ns['Tail6']]=ns['Tail5']
    for i in joint:
        pi=parent[i]
        if pi!=rig:nodes[pi].setdefault('children',[]).append(i)
        loc,q,s=decompose(np.linalg.inv(W[pi])@W[i])
        nodes[i].update(translation=loc.tolist(),rotation=q.tolist(),scale=s.tolist())
    ib=np.array([np.linalg.inv(W[i])@(old[i]@src.inverse_binds[j] if i in nativej else np.eye(4)) for j,i in enumerate(skin['joints'])])
    skin['inverseBindMatrices']=g.append_accessor(ib.transpose(0,2,1).reshape(-1,16),'MAT4')
    doc['animations']=[];g.write(P/'work/bind.glb')
    editor=Editor(P/'work/bind.glb')
    ji={nodes[i]['name']:j for j,i in enumerate(skin['joints'])}
    for mesh in editor.doc['meshes']:
        for pr in mesh['primitives']:
            a=pr['attributes'];pos=editor.accessor(a['POSITION']);js=editor.accessor(a['JOINTS_0']);ws=editor.accessor(a['WEIGHTS_0'])
            dense=np.zeros((len(js),len(ji)));np.add.at(dense,(np.arange(len(js))[:,None],js),ws)
            if mesh is editor.doc['meshes'][0]:
                from scipy.spatial import cKDTree
                unique,first=np.unique(pos.round(6),axis=0,return_index=True)
                tree=cKDTree(unique); ref_weights=dense[first].copy()
            # Diffuse the elbow and shoulder transitions in 3D, across duplicate UV/fur vertices.
            dist,neigh=tree.query(pos,k=120)
            kernel=np.exp(-.5*(dist/.036)**2)*(pos[:,0,None]*unique[neigh,0]>=0)
            kernel/=np.maximum(kernel.sum(1,keepdims=True),1e-10)
            weights=np.einsum('nk,nkj->nj',kernel,ref_weights[neigh])
            x,y,z=pos.T
            smooth=lambda v: np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
            amount=smooth((z-.085)/.09)*smooth((.334-z)/.044)*smooth((y-.062)/.071)*smooth((.42-y)/.085)
            dense+=(weights-dense)*amount[:,None]
            def transfer(parent,child,share):
                amount=dense[:,ji[parent]]*np.clip(share,0,1)
                dense[:,ji[parent]]-=amount;dense[:,ji[child]]+=amount
            x,y,z=pos.T
            for s,sign in [('L',1),('R',-1)]:
                for kind in ['Front','Hind']:
                    n=kind+'Toe_'+s
                    transfer(kind+'Paw_'+s,n,(z-xyz[n][2]+.018)/.05*np.clip((.083-y)/.05,0,1))
                transfer('Head','Ear_'+s,np.clip((x*sign-.025)/.035,0,1)*np.clip((y-.383)/.05,0,1)*np.clip((.413-z)/.05,0,1))
            transfer('Head','Muzzle',np.clip((z-.428)/.051,0,1))
            order=np.argsort(-dense,axis=1,kind='stable')[:,:4];values=np.take_along_axis(dense,order,axis=1)
            assert values.sum(1).min()>.84
            editor.set_accessor(a['JOINTS_0'],order);editor.set_accessor(a['WEIGHTS_0'],values/values.sum(1,keepdims=True))
    editor.save(P/'work/rig.glb')
    save(P/'review/after/skeleton-fit.json',{d:dict(target=n,pivot=W[ns[n]][:3,3]) for d,n in MAP.items()})
if __name__=='__main__':fit()
