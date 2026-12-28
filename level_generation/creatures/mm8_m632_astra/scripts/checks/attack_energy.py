"""energy.py <project> <glb> <weapon glb> <side L|R> <impact> [clip=Attack] [weapon node=Sword]: per-frame trace of an attack in export/ (blade, arms, order of hips, chest, arm and blade, clearance of the arm to the head). x = his/her left, y = towards the victim, z = up."""
import json, struct, sys
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.spatial import cKDTree
C=Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures'); pr,g,sg,S,imp=sys.argv[1:6]; imp=float(imp); WN=sys.argv[7] if len(sys.argv)>7 else 'Sword'; O='R' if S=='L' else 'L'
def load(p):
    b=p.read_bytes(); n=struct.unpack('<I',b[12:16])[0]; return json.loads(b[20:20+n]), b[20+n+8:]
D=C/pr/__import__('os').environ.get('M632_DIR','export'); j,buf=load(D/g)
def acc(j,buf,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; c={'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]
    t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; s=np.dtype(t).itemsize*c; st=v.get('byteStride',s); o=v.get('byteOffset',0)+a.get('byteOffset',0)
    r=np.stack([np.frombuffer(buf,t,c,o+k*st) for k in range(a['count'])]).astype(float)
    if a.get('normalized'): r/={5123:65535,5121:255,5122:32767,5120:127}[a['componentType']]
    return r
N=j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; A=next(a for a in j['animations'] if a['name']==(sys.argv[6] if len(sys.argv)>6 else 'Attack'))
ch={(c['target']['node'],c['target']['path']):(acc(j,buf,A['samplers'][c['sampler']]['input'])[:,0],acc(j,buf,A['samplers'][c['sampler']]['output'])) for c in A['channels']}
T1=max(v[0].max() for v in ch.values()); times=np.arange(round(T1*30)+1)/30
def local(i,t):
    n=N[i]
    if 'matrix' in n: return np.array(n['matrix']).reshape(4,4).T
    tr,q,s=n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1]); M=np.eye(4)
    if (i,'translation') in ch: k,v=ch[i,'translation']; tr=[np.interp(t,k,v[:,a]) for a in range(3)]
    if (i,'rotation') in ch: k,v=ch[i,'rotation']; q=v[0] if len(k)==1 else Slerp(k,Ro.from_quat(v))(np.clip(t,k[0],k[-1])).as_quat()
    if (i,'scale') in ch: k,v=ch[i,'scale']; s=[np.interp(t,k,v[:,a]) for a in range(3)]
    s=[x if abs(x)>1e-6 else 1. for x in s]; M[:3,:3]=Ro.from_quat(q).as_matrix()*np.array(s); M[:3,3]=tr; return M
def pose(t):
    W={}
    def go(i):
        if i not in W: W[i]=(go(par[i]) if i in par else np.eye(4))@local(i,t)
        return W[i]
    for i in range(len(N)): go(i)
    return W
nm={n.get('name'):i for i,n in enumerate(N)}; P=[pose(t) for t in times]; Y=lambda v:np.stack([v[...,0],v[...,2],v[...,1]],-1)
# mesh LOD0
mi=[i for i,n in enumerate(N) if 'mesh' in n and 'skin' in n]; n0=N[mi[0]]; print('mesh nodes',[(N[i].get('name')) for i in mi][:6],'clip',round(T1,2))
sk=j['skins'][n0['skin']]; IB=acc(j,buf,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); JN=[N[k]['name'] for k in sk['joints']]
VV,JJ,WW=[],[],[]
for p in j['meshes'][n0['mesh']]['primitives']:
    a=p['attributes']; VV.append(acc(j,buf,a['POSITION'])); JJ.append(acc(j,buf,a['JOINTS_0']).astype(int)); w=acc(j,buf,a['WEIGHTS_0']); WW.append(w/w.sum(1,keepdims=True))
V,J_,W_=map(np.vstack,(VV,JJ,WW)); own=np.array(JN)[J_[np.arange(len(V)),W_.argmax(1)]]
def sk_(k):
    M=np.stack([P[k][q] for q in sk['joints']])@IB; Vh=np.c_[V,np.ones(len(V))]; return Y((np.einsum('vkab,vb->vka',M[J_],Vh)*W_[...,None]).sum(1)[:,:3])
isin=lambda *q:np.array([any(x in o for x in q) for o in own]); armm=isin(f'{S}_Forearm',f'{S}_Wrist',f'{S}_Hand',f'{S}_Finger',f'{S}_UpperArm',f'{S}_Thumb'); fore=armm&~isin(f'{S}_UpperArm'); head=isin('Head')
jw,bw=load(D/sg); PW=np.vstack([acc(jw,bw,p['attributes']['POSITION']) for m in jw['meshes'] for p in m['primitives']]); ax=np.ptp(PW,0).argmax(); e=[PW[PW[:,ax].argmin()],PW[PW[:,ax].argmax()]]; e.sort(key=lambda v:-np.linalg.norm(v)); tipl,buttl=e
wd=[a for a in range(3) if a!=ax]; wd=max(wd,key=lambda a:np.ptp(PW[:,a][np.abs(PW[:,ax]-(tipl[ax]*.6))<.15] if (np.abs(PW[:,ax]-(tipl[ax]*.6))<.15).any() else [0])); ew=np.eye(3)[wd]
# Follow the actual centre line of the bolt track.
tipl,buttl=np.array([[0,.030,.411],[0,.030,-.207]])*np.load(D.parent/'work/groups.npz')['fac']*1000
rows=[]; pos=lambda k,b:Y(P[k][nm[b]][:3,3]); rot=lambda k,b:P[k][nm[b]][:3,:3]/np.linalg.norm(P[k][nm[b]][:3,:3],axis=0)
def yaw(k,b):                       # turn of the joint against frame 0, about the vertical, plus lean
    r=Ro.from_matrix(rot(k,b)@rot(0,b).T); f=Y(r.apply([0,0,1])); u=Y(r.apply([0,1,0])); return np.degrees(np.arctan2(f[0],f[1])),np.degrees(np.arctan2(u[1],u[2]))
ang=lambda k,b:np.degrees(Ro.from_matrix(rot(k,b)@rot(k-1,b).T).magnitude())*30 if k else 0
sp='B_Spine2' if 'B_Spine2' in nm else 'B_Spine1'
print(f'dt 1/30. off = blade against straight ahead, side/up = its parts; tipv m/s; edge = angle of cutting edge to path of the tip; pel/che = yaw,lean against frame 0; wP wC wU wF wB = turning speed deg/s of pelvis, chest, upper arm, forearm, blade; clr = forearm+hand mesh to head mesh cm; ahd = how far the elbow..hand line lies in front of face')
print(' f    t |  off side  up | tip  x    y    z | tipv  fwd  edge | hand x    y    z | elbow x   y    z | free elb x  y  z | free hnd x  y  z | pelvis y z | pel yaw/lean  che yaw/lean |  wP   wC   wU   wF   wB | clr  shoulderZ(sword, free)')
pt=None
for k,t in enumerate(times):
    M=P[k][nm[WN]]; tip=Y((M@[*tipl,1])[:3]); bt=Y((M@[*buttl,1])[:3]); d=(tip-bt)/np.linalg.norm(tip-bt); v=(tip-pt)*30 if pt is not None else np.zeros(3); pt=tip
    ed=Y((M[:3,:3]@ew)); ed/=np.linalg.norm(ed); vn=v/np.linalg.norm(v) if np.linalg.norm(v)>1e-6 else np.array([0,0,1.]); eg=np.degrees(np.arccos(min(1,abs(ed@vn))))
    X=sk_(k); clr=cKDTree(X[head]).query(X[fore])[0].min()*100
    q=lambda b:' '.join(f'{x:5.2f}' for x in pos(k,b)); a,b_=yaw(k,'B_Pelvis'),yaw(k,sp)
    print(f"{k:2d} {t:5.2f}{'*' if abs(t-imp)<.017 else ' '}| {np.degrees(np.arccos(np.clip(d[1],-1,1))):4.0f} {np.degrees(np.arctan2(d[0],d[1])):4.0f} {np.degrees(np.arcsin(d[2])):4.0f} | {' '.join(f'{x:5.2f}' for x in tip)} | {np.linalg.norm(v):4.1f} {v[1]:5.1f} {eg:4.0f} | {q(f'B_{S}_Hand')} | {q(f'B_{S}_Forearm')} | {q(f'B_{O}_Forearm')} | {q(f'B_{O}_Hand')} | {pos(k,'B_Pelvis')[1]:5.2f} {pos(k,'B_Pelvis')[2]:5.2f} | {a[0]:4.0f} {a[1]:4.0f}  {b_[0]:4.0f} {b_[1]:4.0f} | "+' '.join(f'{ang(k,x):4.0f}' for x in ('B_Pelvis',sp,f'B_{S}_UpperArm',f'B_{S}_Forearm',WN))+f" | {clr:4.1f}  {pos(k,f'B_{S}_UpperArm')[2]:.2f} {pos(k,f'B_{O}_UpperArm')[2]:.2f}")
