import sys,re; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/scripts')
from fk import *
C='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'; A='/home/pjasicek/github/OpenYAMM/assets_source/worlds/'
def rot(W,k):
    M=W[k][:,:3,:3]; return M/np.linalg.norm(M,axis=1,keepdims=True)
def yaw(W,k):
    M=rot(W,k); D=M@M[0].T; return np.degrees(np.unwrap(np.arctan2(D[:,0,2]-D[:,2,0],D[:,0,0]+D[:,2,2])))
rows=[('ratman NEW',C+'mm8_ratman_opus/ready/mm8_ratman.glb'),('ratman old',A+'mm8/models/mm8_ratman.glb'),('ether NEW',C+'mm8_m604_opus/review/panel2/candidate/mm8_m604.glb'),('ether old',A+'mm8/models/mm8_m604.glb'),('golem NEW',C+'mm7_m254_opus/ready/mm7_m254.glb'),('gog NEW',C+'mm8_m612_opus/ready/mm8_m612.glb'),('gog old',A+'mm8/models/mm8_m612.glb'),('cyclops NEW',C+'mm8_m520_opus/review/panel2/candidate/mm8_m520.glb')]
rows+=[('ok '+m,A+w+'/models/'+m+'.glb') for w,m in (('mm8','mm8_m456'),('mm6','mm6_dwa1'),('mm6','mm6_natm'),('mm6','mm6_mfp'),('mm7','mm7_m222'),('mm6','mm6_gob'),('mm7','mm7_m174'))]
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
