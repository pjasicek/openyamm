"""Pose mesh{level}.npz with the clips of a GLB (Blender axes, metres). pose = Pose(level); t, get = pose.clip('Attack', look=(yaw, pitch)); get(frame) -> vertices, knife(frame) -> dagger."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'scripts')]
import numpy as np
from fk import G
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1];C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
CLIPS='Standing Walking Jog Sprint Running Attack Hit Fidget Death Dead'.split()
class Pose:
    def __init__(s,level=0,glb=None,npz=None):
        s.g=G('',glb or (P/'work/claude/anim.glb' if (P/'work/claude/anim.glb').exists() else P/'export/mm7_m430.glb'));q=np.load(npz or P/f'work/claude/mesh{level}.npz');s.v,s.f,s.m,s.j,s.w=[q[k] for k in ('v','f','m','j','w')];s.map=q['map'];s.uv=q['uv'];k=s.g.j['skins'][0];s.names=[s.g.n[i]['name'] for i in k['joints']];s.ib=s.g.acc(k['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        s.k=G('',P/'work/claude/mm7_m430_dagger_astra.glb');p=s.k.j['meshes'][0]['primitives'][0];s.kv=s.k.acc(p['attributes']['POSITION']).astype(float);s.kf=s.k.acc(p['indices']).reshape(-1,3).astype(int)
    def clip(s,c,look=None,sample=None):
        t,W=s.g.world(c,sample)
        if look:
            half=Rotation.from_rotvec(Rotation.from_euler('YX',[look[0],-look[1]],degrees=True).as_rotvec()/2).as_matrix()
            for key in ('B_Neck','B_Head'):
                o=W[key][:,:3,3].copy()
                for k in (('B_Neck','B_Head','LockCrown') if key=='B_Neck' else ('B_Head','LockCrown')):W[k][:,:3,3]=(W[k][:,:3,3]-o)@half.T+o;W[k][:,:3,:3]=half@W[k][:,:3,:3]
        M=np.stack([W[n] for n in s.names],1)@s.ib;x=np.c_[s.v@C,np.ones(len(s.v))]
        s.W=W
        def get(i):return np.einsum('vk,vkij,vj->vi',s.w,M[i][s.j],x)[:,:3]@C.T
        s.knife=lambda i:(np.c_[s.kv,np.ones(len(s.kv))]@W['Dagger'][i].T)[:,:3]@C.T
        return t,get
