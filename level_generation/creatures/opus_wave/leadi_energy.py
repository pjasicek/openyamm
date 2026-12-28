"""leadi_energy.py [label=file.glb ...]: speed and weight of the attack clip (copy of leadh_energy.py; without arguments the installed models of lead I)."""
import sys,re; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/scripts')
from fk import *
C='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'; A='/home/pjasicek/github/OpenYAMM/assets_source/worlds/'
def rot(W,k):
    M=W[k][:,:3,:3]; return M/np.linalg.norm(M,axis=1,keepdims=True)
def yaw(W,k):
    M=rot(W,k); D=M@M[0].T; return np.degrees(np.unwrap(np.arctan2(D[:,0,2]-D[:,2,0],D[:,0,0]+D[:,2,2])))
import os
rows=[(p.split('=')[0],p.split('=')[1]) for p in sys.argv[1:]] or [(m+' old',A+w+'/models/'+m+'.glb') for w,m in (('mm6','mm6_ogr'),('mm8','mm8_m540'),('mm8','mm8_m480'),('mm7','mm7_m461'),('mm8','mm8_m476'),('mm8','mm8_m440'),('mm8','mm8_m456'))]
for lab,p in rows:
    try:
        g=G('x',p); names=[a.get('name') for a in g.j['animations']] if hasattr(g,'j') else []
        c=next((n for n in names if n and n.lower().startswith('attack')),'Attack') if names else 'Attack'
        t,W=g.world(c); ks=[k for k in W if k]
        f=lambda *r: next((k for x in r for k in ks if re.fullmatch(x,k,re.I)),None)
        pel=f('B_Pelvis','.*pelvis','Hips','.*hips?'); ch=f('B_Chest','B_Spine2','.*chest.*','.*spine_?0?[23]','B_Spine1','.*spine.*'); hd=f('B_Head','.*head')
        hs={}
        H=W[hd][0,1,3]
        for s in 'RL':
            h=f(f'B_{s}_Hand',f'.*{s}[_.]?hand','.*hand[_.]'+s,('.*right.?hand' if s=='R' else '.*left.?hand'))
            if h: v=np.linalg.norm(np.diff(W[h][:,:3,3],axis=0),axis=1)/np.diff(t)/H; hs[s]=(v.max(),t[v.argmax()+1])
        sw=f('Sword','Axe','Weapon.*','.*socket.*tip')
        P=W[pel][:,:3,3]
        print(f"{lab:16}{c} {t[-1]:.2f}s hand R {hs.get('R',(0,0))[0]:.1f}@{hs.get('R',(0,0))[1]:.2f} L {hs.get('L',(0,0))[0]:.1f}@{hs.get('L',(0,0))[1]:.2f} heads/s | pelvis fwd {np.ptp(P[:,2])/H*100:.0f}% all {np.linalg.norm(np.ptp(P[:,[0,2]],axis=0))/H*100:.0f}% drop {np.ptp(P[:,1])/H*100:.0f}% | hips turn {np.ptp(yaw(W,pel)):.0f} chest {np.ptp(yaw(W,ch)):.0f} | head travel {np.linalg.norm(np.ptp(W[hd][:,:3,3],axis=0))/H*100:.0f}%")
    except Exception as e: print(lab,'ERR',repr(e)[:200])
