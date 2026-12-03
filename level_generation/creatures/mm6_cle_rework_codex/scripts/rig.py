"""Fit the Sorcerer hierarchy to the backed-up cleric and recover anatomical MPFB finger skinning."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
CROOT=P.parent
sys.path.insert(0,str(CROOT/'claude_shared/floor'))
from glb_pose import Glb, Model
sys.path.insert(0,str(CROOT/'claude_shared/gates'))
import run_gates as gates

BASE=P/'work/before_rework/mm6_cle.glb'
DONOR=CROOT/'mm9_evilsorcerer_claude/export/mm9_evilsorcerer.glb'
FINGERS=('Thumb','Index','Middle','Ring','Pinky')
MAP={'Hips':'Bip01 Pelvis','Spine02':'Bip01 Spine','Spine01':'Bip01 Spine1','Spine':'Bip01 Spine2',
     'neck':'Bip01 Neck','Head':'Bip01 Head'}
for full,short in [('Left','L'),('Right','R')]:
    for joint,other in [('Shoulder','Clavicle'),('Arm','UpperArm'),('ForeArm','Forearm'),('Hand','Hand'),
                        ('UpLeg','Thigh'),('Leg','Calf'),('Foot','Foot'),('ToeBase','Toe0')]:
        MAP[full+joint]='Bip01 '+short+' '+other
KEEP={'Spine02','Head','neck'}
TO_GLTF=gates.C[:3,:3].T
def unit(x):return x/np.linalg.norm(x)
def frame(x,y):
    x=unit(x);y=unit(y-x*np.dot(x,y))
    return np.column_stack((x,y,np.cross(x,y)))
def matrices(file):
    model=Model(Glb(file))
    return {n['name']:m for n,m in zip(model.glb.json['nodes'],model.world({}))}
def tqs(m):
    return {'translation':m[:3,3].tolist(),'rotation':R.from_matrix(m[:3,:3]).as_quat().tolist()}
def components(xyz,tri):
    vertices,iv=np.unique(np.round(xyz,5),axis=0,return_inverse=True)
    corners=iv[tri].reshape(-1,3)
    graph=coo_matrix((np.ones(corners.size),(corners.ravel(),np.roll(corners,1,1).ravel())),shape=(len(vertices),len(vertices)))
    return connected_components(graph,directed=False)[1][iv]
def bind(g):
    doc=g.json
    base=matrices(BASE); donor=matrices(DONOR)
    source=Model(Glb(BASE))
    skin=doc['skins'][0]
    joints=skin['joints']
    nodes=doc['nodes']
    names=[n['name'] for n in nodes]
    rest=[base[n].copy() for n in names]
    parent=list(source.parent)
    for old,new in MAP.items():
        i=names.index(old)
        rest[i][:3,:3]=donor[new][:3,:3]
        if old not in KEEP:nodes[i]['name']=new
    def add(name,p,m,skinned=True):
        i=len(nodes);nodes.append({'name':name});names.append(name);rest.append(m);parent.append(p)
        if skinned:joints.append(i)
        return i
    root=add('Scene Root',names.index('Cleric_Rig'),donor['Scene Root'].copy(),False)
    parent[names.index('Hips')]=root
    chest=donor['Bip01 Spine3'].copy()
    chest[:3,3]=(base['Spine'][:3,3]+base['neck'][:3,3])*.5
    k=add('Bip01 Spine3',names.index('Spine'),chest)
    for old in ('neck','LeftShoulder','RightShoulder'):parent[names.index(old)]=k
    for old in ('LeftUpLeg','RightUpLeg'):parent[names.index(old)]=names.index('Spine02')
    hands=np.load(P/'work/posed_mpfb.npz')
    handdir=CROOT/'mm6_cle_reduce_claude/hands'
    fr=json.loads((handdir/'mpfb_frames.json').read_text())
    spec=json.loads((handdir/'measure.json').read_text())
    finger_sources={}
    for side,full in [('L','Left'),('R','Right')]:
        record=fr['Hand'+side];w=np.array(record['wrist']); scale=fr['scale']
        wrist=np.array(spec[full]['wrist'])
        if side=='L':
            ax=np.array(spec['staff']['axis']);centre=np.array(spec['staff']['origin'])
            oldaxis=np.array(record['axis']); orig=np.array(record['centre'])
            rot=frame(ax,wrist-centre)@frame(oldaxis,w-orig).T
            origin=centre+ax*((wrist-centre)@ax-(w-orig)@oldaxis*scale)
        else:
            rot=frame(np.array(spec[full]['centroid'])-wrist,np.array([1.,0,0]))@frame(np.array(record['h']),np.array(record['n'])).T
            origin=wrist;orig=w
        orient=TO_GLTF@rot
        def pos(p):return (p-orig)@orient.T*scale+TO_GLTF@origin
        ids=[joints.index(names.index(full+'Hand'))]
        for j,(mat,tip) in enumerate(zip(hands[side+'matrices'],hands[side+'tips'])):
            idx=j//3; seg=j%3
            rootname='Bip01 '+side+' '+FINGERS[idx]
            name=rootname+('' if seg==0 else str(seg+1))
            p=names.index(full+'Hand') if seg==0 else len(nodes)-1
            m=np.eye(4);m[:3,:3]=orient@mat[:3,:3];m[:3,3]=pos(mat[:3,3])
            ix=add(name,p,m);ids.append(joints.index(ix))
            if seg==2:
                m=m.copy();m[:3,3]=pos(tip)
                add(rootname+'Tip',ix,m,False)
        finger_sources[side]=(cKDTree(pos(hands[side+'positions'])),hands[side+'weights'],np.array(ids))
    halfpairs={}
    for full in ('Left','Right'):
        for parname,childname in [('Shoulder','Arm'),('Arm','ForeArm'),('ForeArm','Hand')]:
            first=names.index(full+parname);second=names.index(full+childname)
            helper=add(full+childname+'Twist',first,rest[second].copy())
            halfpairs[helper]=(first,second)
    for i,n in enumerate(nodes):
        n.pop('children',None)
        n.update(tqs(np.linalg.inv(rest[parent[i]])@rest[i] if parent[i]>=0 else rest[i]))
    for i,p in enumerate(parent):
        if p>=0:nodes[p].setdefault('children',[]).append(i)
    inverse=np.linalg.inv(np.array(rest)[joints]).transpose(0,2,1).reshape(-1,16)
    skin['inverseBindMatrices']=g.append_accessor(inverse,'MAT4')
    for level,mesh in enumerate(doc['meshes']):
        for primitive in mesh['primitives']:
            a=primitive['attributes'];xyz=g.accessor(a['POSITION'])
            jj=g.accessor(a['JOINTS_0']).astype(int);ww=g.accessor(a['WEIGHTS_0'])
            weights=np.zeros((len(xyz),len(joints)))
            row=np.arange(len(xyz))[:,None]
            np.add.at(weights,(row,jj),ww)
            if 'WEIGHTS_1' in a:
                np.add.at(weights,(row,g.accessor(a.pop('JOINTS_1')).astype(int)),g.accessor(a.pop('WEIGHTS_1')))
            # Spread sleeve flexion along the sleeve. The old heat weights change abruptly across elbow folds.
            for full in ('Left','Right'):
                ids=[joints.index(names.index(full+n)) for n in ('Arm','ForeArm','Hand')]
                upper,elbow,wrist=[base[full+n][:3,3] for n in ('Arm','ForeArm','Hand')]
                along=(xyz-elbow)@unit(wrist-upper)
                ratio=np.clip(.5+along/.23,0,1)
                ratio=ratio*ratio*(3-2*ratio)
                sleeve=weights[:,ids[0]]+weights[:,ids[1]]
                weights[:,ids[0]]=sleeve*(1-ratio)
                weights[:,ids[1]]=sleeve*ratio
            labels=components(xyz,g.accessor(primitive['indices']).astype(int))
            for side,(tree,fw,ids) in finger_sources.items():
                dist,near=tree.query(xyz,k=3)
                centre=tree.data[fw[:,8]>.3].mean(0)
                label=labels[np.argmin(np.linalg.norm(xyz-centre,axis=1))]
                take=(weights[:,ids[0]]>.05)&(labels==label)
                # The original grip presses into a circular shaft. Keep the pad just outside the faceted shaft.
                if side=='L':
                    st=base['Staff'];vs=(xyz-st[:3,3])@st[:3,:3]
                    radius=np.linalg.norm(vs[:,[0,2]],axis=1)
                    delta=np.maximum(0,.0147-radius)*take
                    radial=vs.copy();radial[:,1]=0
                    xyz=xyz+(radial/np.maximum(radius[:,None],1e-8)*delta[:,None])@st[:3,:3].T
                    a['POSITION']=g.append_accessor(xyz,'VEC3')
                frac=1/np.maximum(dist[take],.00025)**2
                f=np.einsum('nk,nkj->nj',frac,fw[near[take]])
                f/=np.maximum(f.sum(1,keepdims=True),1e-12)
                weights[np.ix_(take,ids)]=f*weights[take,ids[0],None]
            for helper,(first,second) in halfpairs.items():
                j1,j2=joints.index(first),joints.index(second)
                take=np.minimum(weights[:,j1],weights[:,j2])
                weights[:,j1]-=take;weights[:,j2]-=take;weights[:,joints.index(helper)]=2*take
            # Keep the actual shoe sole rigid, with a soft transition into the existing ankle skin.
            for full in ('Left','Right'):
                ids=[joints.index(names.index(full+n)) for n in ('ToeBase','Foot','Leg')]
                fraction=np.clip((.078-xyz[:,1])/.055,0,1)*(weights[:,ids].sum(1)>.55)
                weights*=1-fraction[:,None];weights[:,ids[1]]+=fraction
            cloak_weight=weights[:,[j for j,i in enumerate(joints) if names[i].startswith('Cloak')]].sum(1)
            drape=cloak_weight*np.clip((1.26-xyz[:,1])/.48,0,1)
            # Let the side folds clear the tunic and boots even on the coarser triangulations.
            margin=(.020,.024,.038,.057)[level%4]
            xyz[:,0]+=drape*margin*np.tanh(xyz[:,0]*8.)
            xyz[:,2]-=drape*margin
            a['POSITION']=g.append_accessor(xyz,'VEC3')
            order=np.argsort(weights,axis=1)[:,-4:][:,::-1]
            v=np.take_along_axis(weights,order,axis=1)
            assert np.all(v.sum(1)>.75)
            a['WEIGHTS_0']=g.append_accessor(v/v.sum(1,keepdims=True),'VEC4')
            # JOINTS must be unsigned integers; pack exactly four indices per vertex.
            binary=np.ascontiguousarray(order,dtype='uint8').tobytes()
            g.bin+=b'\0'*(-len(g.bin)%4)
            views=doc['bufferViews'];views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(binary)))
            g.bin+=binary;acc=doc['accessors']
            acc.append(dict(bufferView=len(views)-1,componentType=5121,count=len(order),type='VEC4'))
            a['JOINTS_0']=len(acc)-1
    return names, np.array(rest), parent, halfpairs

