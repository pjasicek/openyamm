"""Attack from a real clip: joint tracks of a donor put on the wight's own bones, with its own stand at both ends. solve(key, keys, ...) -> OVERRIDE entry for clips.animation('Attack').
Body turn and lean from the lines hip-chest and shoulder-shoulder, arms by direction, blade in the plane of the forearm, wrist cocked and let go by hand (the donor's hand carries another weapon)."""
import sys,json
from pathlib import Path
import numpy as np
import clips
from clips import names,rest,rx,ry,rz,smooth
from donor import load
from scipy.interpolate import PchipInterpolator,CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation,Slerp
unit=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
ix=names.index
def frames(up,side):
    z=unit(up);x=unit(side-(side*z).sum(-1,keepdims=True)*z);return np.stack([x,np.cross(z,x),z],-1)
def fore(f,plane):
    """forearm axes: -y along f, blade side (-z) towards the vector plane"""
    y=-unit(f);z=-(plane-(plane*y).sum(-1,keepdims=True)*y);z=unit(z);return np.stack([np.cross(y,z),y,z],-1)
def upper(u,f):
    """upper arm axes: -z along u, x is the axis of the elbow"""
    z=-unit(u);x=np.cross(unit(f),unit(u));x=unit(x-(x*z).sum(-1,keepdims=True)*z);return np.stack([x,np.cross(z,x),z],-1)
def mix(A,B,w):
    out=np.empty_like(A)
    for i in range(len(A)):out[i]=Slerp([0,1],Rotation.from_matrix(np.stack([A[i],B[i]])))(np.clip(w[i],0,1)).as_matrix()
    return out
def rv(M,s):
    q=Rotation.from_matrix(M).as_quat();q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None];return Rotation.from_quat(gaussian_filter1d(q,s,axis=0,mode='nearest')).as_matrix()
def solve(key,keys,n=46,ends=(6,14),cock=((0,0),(45,0)),hip=(1,1,1),push=None,yaw0=0,gaze=.35,sm=.7,arm_out=0,yaw=None,tweak=None,lean=None,to=None,legs=0,to_arms=None):
    """keys: ((game frame, donor frame), ...)"""
    t,q=load(key);g,d=np.array(keys,float).T;u=PchipInterpolator(g,d)(np.arange(n));T={k:CubicSpline(np.arange(len(v)),v)(u) for k,v in q.items()}
    if yaw0:Z=rz(yaw0);T={k:v@Z.T for k,v in T.items()}
    _,Rs,Ps=clips.animation('Standing');S={k:Rs[0][ix(k)] for k in names};w=smooth(np.arange(n)/ends[0])*(smooth((n-1-np.arange(n))/ends[1]) if ends[1] else 1);one=lambda M:np.repeat(M[None],n,0)
    if yaw:   # turn everything above the hips back by a part of its own turn
        c0=frames(T['chest']-T['hip'],T['ls']-T['rs']);a=np.unwrap(np.arctan2(c0[:,1,0],c0[:,0,0]));e=gaussian_filter1d(yaw(a*180/np.pi)-a*180/np.pi,1.);o=T['hip'].copy();T={k:(np.einsum('tij,tj->ti',np.stack([rz(q*(.5 if k in ('lth','rth') else 1)) for q in e]),v-o)+o if k!='hip' else v) for k,v in T.items()}
    che=frames(T['chest']-T['hip'],T['ls']-T['rs']);pel=frames(.6*np.repeat([[0,0,1.]],n,0)+.4*unit(T['chest']-T['hip']),T['lth']-T['rth']) if not legs else frames((1-legs)*unit(T['chest']-T['hip'])+legs*unit(2*T['hip']-T['rf']-T['lf']),T['ls']-T['rs']);hd=np.stack([rz(gaze*np.degrees(np.arctan2(M[1,0],M[0,0])))@rx(.45*np.degrees(np.arctan2(-M[1,2],M[2,2]))+4) for M in che])
    pos=(T['hip']-T['hip'][0])*hip
    if push is not None:
        for (y,z),(c,s) in push:pos[:,1]+=y*np.exp(-((np.arange(n)-c)/s)**2);pos[:,2]+=z*np.exp(-((np.arange(n)-c)/s)**2)
    P0=Ps[0][0]-rest[0];pos=P0+(pos)*w[:,None];R={}
    if lean is not None:che=np.stack([rx(a)@M for a,M in zip(lean,che)]);pel=np.stack([rx(.6*a)@M for a,M in zip(lean,pel)]);hd=np.stack([rx(.35*a)@M for a,M in zip(lean,hd)])
    pel=rv(mix(one(S['B_Pelvis']),pel,w),sm);che=rv(mix(one(S['B_Spine2']),che,w),sm);hd=rv(mix(one(S['B_Head']),hd,w),sm)
    R['B_Pelvis']=pel;R['B_Spine2']=che;R['B_Head']=hd;a=lambda x:np.full(n,x)
    R['B_Spine']=mix(pel,che,a(.37));R['B_Spine1']=mix(pel,che,a(.75));R['B_Neck']=mix(che,hd,a(.42))
    c=PchipInterpolator(*np.array(cock,float).T)(np.arange(n))
    for s,k in (('R','r'),('L','l')):
        up=unit(T[k+'e']-T[k+'s']);fo=unit(T[k+'w']-T[k+'e'])
        roll=np.repeat([[0,-.35,-1.]],n,0)   # what the thumb side looks at; it has to swing with the arm, else the forearm rolls over when it hangs
        if tweak:up,fo,*x=tweak(s,up,fo);roll=x[0] if x else roll
        F=fore(fo,roll);U=upper(up,fo);C=S['B_'+s+'_UpperArm'];FF=S['B_'+s+'_Forearm']
        R[f'B_{s}_Clavicle']=che;R[f'B_{s}_UpperArm']=rv(mix(one(C),U,w),sm);R[f'B_{s}_Forearm']=F=rv(mix(one(FF),F,w),sm);H=one(FF.T@S['B_'+s+'_Hand']);H=F@H
        if s=='R':H=np.stack([h@rx(-x) for h,x in zip(H,c)])
        R[f'B_{s}_ForearmTwist']=F;R[f'B_{s}_Hand']=H
    if to is not None:   # run into a finished pose (joint matrices, pelvis position) with the weights e
        E,pe,e=to;pos=pos+(pe-rest[0]-pos)*e[:,None];R={k:mix(M,one(E[ix(k)]),e if to_arms is None or not k.startswith(('B_R_','B_L_','B_Head','B_Neck')) or 'Clav' in k else to_arms) for k,M in R.items()};pel,che,hd=R['B_Pelvis'],R['B_Spine2'],R['B_Head']
    return dict(pos=pos,pel=pel,che=che,head=hd,R=R)
def write(actions,out,src='work/claude/anim.glb'):
    """replace whole clips of a GLB: new time, rotation and translation tracks, channels only where a joint moves; all other clips, meshes and joints stay byte for byte"""
    import struct
    from donor import P
    raw=(P/src).read_bytes();nj=int.from_bytes(raw[12:16],'little');j=json.loads(raw[20:20+nj]);blob=bytearray(raw[20+nj+8:]);C=np.array([[1,0,0],[0,0,1],[0,-1,0.]]);piv=rest.copy();off={'B_Neck':[0,-.071,0],'B_Head':[0,-.072,-.018]}
    for k,o in off.items():piv[ix(k)]+=o
    def acc(x,typ,**k):
        blob.extend(bytes(-len(blob)%4));j['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=x.size*4));blob.extend(x.astype('<f4').tobytes());j['accessors'].append(dict(type=typ,componentType=5126,bufferView=len(j['bufferViews'])-1,count=len(x),**k));return len(j['accessors'])-1
    for clip,(t,r,v) in actions.items():
        v=v.copy()
        for k,o in off.items():v[:,ix(k)]+=r[:,ix(k)]@np.array(o)
        a=next(x for x in j['animations'] if x['name']==clip);a['channels']=[];a['samplers']=[];ti=acc(t,'SCALAR',min=[float(np.float32(t[0]))],max=[float(np.float32(t[-1]))])
        for i,k in enumerate(names):
            assert j['nodes'][i]['name']==k;p=clips.parent[i];B=r[:,p].transpose(0,2,1) if p>=0 else np.eye(3)[None]
            x=Rotation.from_matrix(C@B@r[:,i]@C.T).as_quat();x[1:]*=np.cumprod(np.where((x[1:]*x[:-1]).sum(1)<0,-1,1))[:,None];y=np.einsum('fij,fj->fi',C@B,v[:,i]-(v[:,p] if p>=0 else 0))
            for path,q,still in (('rotation',x,abs(x[:,:3]).max()<1e-6),('translation',y,abs(y-j['nodes'][i]['translation']).max()<1e-6)):
                if not still:a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=i,path=path)));a['samplers'].append(dict(input=ti,output=acc(q,'VEC4' if path=='rotation' else 'VEC3')))
    blob.extend(bytes(-len(blob)%4));j['buffers'][0]['byteLength']=len(blob);js=json.dumps(j,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    (P/out).write_bytes(struct.pack('<III',0x46546C67,2,28+len(js)+len(blob))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob),0x004E4942)+blob)
