"""Trial on the elf's rig, nothing written to the project: donor 2HandSpearAttackN mirrored -> clips.retarget -> legs planted -> both hands thumb to blade on the donor's hand line."""
import sys, json
S='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m218_opus/scripts'; sys.path.insert(0,S); sys.dont_write_bytecode=True
import numpy as np
import gl
import clips as C, legs as LG, solve as SO
from motion import *
from scipy.spatial.transform import Rotation as Ro
HS='/home/pjasicek/github/OpenYAMM/anim_library/humanoid_set/'; NM=['Pelvis','Spine','Spine1','Spine2','Neck','Head']+[f'{s} {x}' for s in 'LR' for x in ('Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0')]
Q=np.array([[-1.,0,0],[0,0,1],[0,1,0]])      # glTF of the set (looks along -z) -> metres, looks along -y, his left +x
_rig={}
def setclip(key):
    f,c=key[4:].split('/'); r=_rig.setdefault(f,gl.Rig(HS+f+'.glb')); t,W=r.clip(c); s=r.j['skins'][0]; B=np.linalg.inv(gl.acc(r.j,r.b,s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)); nm=[r.N[j]['name'] for j in s['joints']]
    un=lambda M:M/np.linalg.norm(M,axis=-2,keepdims=True); b=['B_'+n.replace(' ','_') for n in NM]; R=np.stack([Q@un(W[n][:,:3,:3]) for n in b],1); p=np.stack([W[n][:,:3,3]@Q.T for n in b],1); bi=[B[nm.index(n)] for n in b]
    return dict(names=np.array(['Bip01 '+n for n in NM]),p=p,R=R,t=t,p0=np.array([x[:3,3] for x in bi])@Q.T,R0=np.array([Q@un(x[:3,:3]) for x in bi]))
_o=C.donor
def donor(key,mir):
    if not key.startswith('set/'): return _o(key,mir)
    d=setclip(key); p,R,t,p0,R0=(d[k] for k in ('p','R','t','p0','R0')); nm=[n.replace('Bip01 ','').replace(' ','_') for n in d['names']]
    if mir: M=np.diag([-1.,1,1]); sw=[nm.index(('R'+n[1:]) if n[:2]=='L_' else ('L'+n[1:]) if n[:2]=='R_' else n) for n in nm]; p,p0,R,R0=(p@M)[:,sw],(p0@M)[sw],(M@R@M)[:,sw],(M@R0@M)[sw]
    return nm,p,R,t,p0,R0
C.donor=donor; C.REF['set/2Hand Spear']='set/Relax/RelaxIdle'
def base(clip): t,W,X,k=C.retarget(clip,True); W,X,_=C.calibrate(clip,True,W,X); return t,W,X
def legs(clip,T,warp,a,b,plan,sig=.6):
    t,W,X=base(clip); LG.B.update({'attack|t':t,'attack|R':W,'attack|p':X}); n=round(T*30)+1; LG.one('attack',T,n,a,b,plan,warp=warp,sig=sig); return LG.OUT['attack|t'],LG.OUT['attack|R'].copy(),LG.OUT['attack|p'][:,0].copy()
palm=lambda s,R,X:X[:,I(s+'_Hand')]+np.einsum('nij,j->ni',R[:,I(s+'_Hand')],SD[s]['C']-SD[s]['w'])
I=lambda n:IX['B_'+n]
def show(t,G,D,X,al,ar):
    tip=G+D*1.105 if False else G+D*1.005; v=np.gradient(tip,t,axis=0); o=np.degrees(np.arccos(np.clip(-D[:,1],-1,1))); s=np.degrees(np.arctan2(D[:,0],-D[:,1])); e=np.degrees(np.arcsin(D[:,2]))
    for f in range(0,len(t)): print(f"{f:2d} {t[f]:.2f} off {o[f]:4.0f} side {s[f]:4.0f} el {e[f]:4.0f} tip {tip[f,0]:5.2f} {-tip[f,1]:5.2f} {tip[f,2]:5.2f} fwd {-v[f,1]:5.1f} | wrist L {np.degrees(al['dev'][f]):4.0f} {np.degrees(al['flex'][f]):4.0f} R {np.degrees(ar['dev'][f]):4.0f} {np.degrees(ar['flex'][f]):4.0f} short mm {1000*max(al['short'][f],0):3.0f} {1000*max(ar['short'][f],0):3.0f} | pel {X[f,0,0]:5.2f} {-X[f,0,1]:5.2f} {X[f,0,2]:5.2f} head {-X[f,I('Head'),1]:5.2f} {X[f,I('Head'),2]:5.2f} LF {-X[f,I('L_Foot'),1]:5.2f} {X[f,I('L_Foot'),2]:5.2f} RF {-X[f,I('R_Foot'),1]:5.2f} {X[f,I('R_Foot'),2]:5.2f}")
if __name__=='__main__':
    for n in sys.argv[1:]:
        t,W,X=base(f'set/2Hand Spear/2HandSpearAttack{n}'); a,b=palm('L',W,X),palm('R',W,X); d=nrm(b-a); o=np.degrees(np.arccos(np.clip(-d[:,1],-1,1)))
        thumb=lambda s:-(SD[s]['m']@g_['d'])@np.eye(3); L=np.einsum('nij,j->ni',W[:,I('L_Hand')],-SD['L']['d']); Rr=np.einsum('nij,j->ni',W[:,I('R_Hand')],-SD['R']['d'])
        print('Attack',n,'on the elf: hands apart',np.linalg.norm(b-a,axis=1)[::4],'\n off',o[::4].round(),'\n rear hand fwd',-a[::4,1],'z',a[::4,2],'\n cos thumb side/shaft L',(L*d).sum(1)[::4],'R',(Rr*d).sum(1)[::4],'\n pel z',X[::4,0,2],'pelvis fwd',-X[::4,0,1])
