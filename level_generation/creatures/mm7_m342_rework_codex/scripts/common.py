from pathlib import Path
import json
import sys
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
P=Path(__file__).resolve().parents[1]
C=P.parent
R=P.parents[2]
sys.path[:0]=[str(C/'mm6_pfem_rebuild_claude/scripts'),str(C/'claude_shared/floor'),str(C/'claude_shared')]
from glbio import Glb
from glb_pose import Glb as PoseGlb, Model
from detached_parts_audit import closest_on_triangles
from scipy.spatial import cKDTree
oldpath=P/'work/before_rework/mm7_m342.glb'
donorpath=P/'work/pfemale.glb'
def model(path):
    return Model(PoseGlb(path))
def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
def basis(axis,cross):
    a=unit(axis);b=unit(cross-(cross@a)*a)
    return np.stack([a,b,np.cross(a,b)],axis=1)
def swing(a,b):
    a,b=unit(a),unit(b);v=np.cross(a,b)
    return Rotation.from_rotvec(unit(v)*np.arctan2(np.linalg.norm(v),a@b)).as_matrix()
def smooth(x):
    t=np.clip(x,0,1);return t*t*(3-2*t)
def components(pos,tri):
    _,inv=np.unique(pos.round(5),axis=0,return_inverse=True)
    t=inv[tri];_,labels=connected_components(coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,1).ravel())),
        shape=(inv.max()+1,inv.max()+1)),directed=False)
    return labels[inv]
def hands(pos,tri):
    lab=components(pos,tri);out=np.zeros(len(pos),bool)
    for i in np.unique(lab):
        v=pos[lab==i]
        if np.abs(v[:,0]).min()>.22 and v[:,1].min()<.86 and v[:,1].max()>1.0:out[lab==i]=True
    assert out.any()
    return out
def projection(points,verts,tri,k=12):
    a,b,c=verts[tri].transpose(1,0,2);tree=cKDTree((a+b+c)/3)
    ix=tree.query(points,k=min(k,len(a)))[1];dist=np.full(len(points),np.inf);idx=np.zeros(len(points),int);bary=np.zeros((len(points),3))
    for j in ix.T:
        q,bc=closest_on_triangles(points,a[j],b[j],c[j]);d=np.linalg.norm(q-points,axis=1);ok=d<dist
        idx[ok]=j[ok];bary[ok]=bc[ok];dist[ok]=d[ok]
    return idx,bary
def hand_fit(src,side,orig):
    frame=json.loads(str(src['frame']));w=orig['B_'+side+'_Hand'][:3,3]
    def joint(k):return orig['B_'+side+'_'+k][:3,3]
    finger=joint('Finger2')-w;across=joint('Finger1')-joint('Finger4')
    B=basis(finger,across);A=basis(np.array(frame['hd']),np.array(frame['t']))
    # MakeHuman +X left becomes glTF +X left. The other hand is its geometric reflection.
    B[:,2]*=1 if side=='L' else -1
    scale=np.linalg.norm(joint('Finger22')-w)/np.linalg.norm(np.array(json.loads(str(src['joints']))['finger3-3'])-frame['w'])
    T=B@A.T
    def place(x):return (x-frame['w'])@T.T*scale+w
    return place(src['co']),{b:place(np.array(v)) for b,v in json.loads(str(src['joints'])).items()},T
names5=['Thumb','Index','Middle','Ring','Pinky']
