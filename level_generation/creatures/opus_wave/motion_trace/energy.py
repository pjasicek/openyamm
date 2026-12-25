import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from fk import *
import glob
np.set_printoptions(precision=2,suppress=True,linewidth=200)
A='/home/pjasicek/github/OpenYAMM/assets_source/worlds/'
def yaw(W,k,r):  # turn about the vertical against frame 0
    M=W[k][:,:3,:3]; M=M/np.linalg.norm(M,axis=1,keepdims=True); D=M@M[0].T; return np.degrees(np.unwrap(np.arctan2(D[:,0,2]-D[:,2,0],D[:,0,0]+D[:,2,2])))
def lean(W,k):
    M=W[k][:,:3,:3]; M=M/np.linalg.norm(M,axis=1,keepdims=True); D=M@M[0].T; return np.degrees(np.arccos(np.clip(D[:,1,1],-1,1)))
rows=[('bar1 NEW','mm6_bar1',None,'Attack','R'),('bar1 old','mm6_bar1',A+'mm6/models/mm6_bar1.glb','Attack','R'),('dwarf new','mm6_dwa1',None,'Attack','R'),('sari new','mm6_mfp',None,'Attack','R'),
 ('elf m218','x',A+'mm7/models/mm7_m218.glb','Attack','R'),('mercenary m656','x',A+'mm8/models/mm8_m656.glb','Attack','R'),('swordsman nobl','x',A+'mm6/models/mm6_nobl.glb','Attack','R'),('thief thf','x',A+'mm6/models/mm6_thf.glb','Attack','R'),
 ('bar1 NEW','mm6_bar1',None,'Cast','L'),('cleric m174 new','mm7_m174',None,'Cast','L'),('cleric m174 new','mm7_m174',None,'Cast','R'),('cleric m174 new','mm7_m174',None,'Attack','R'),('lich','x',A+'mm6/models/mm6_lch.glb','Cast','L'),('lich','x',A+'mm6/models/mm6_lch.glb','Cast','R')]
keep={}
for lab,m,p,c,s in rows:
    try:
        g=G(m,p); t,W=g.world(c)
        pel=next(k for k in W if k and k in('B_Pelvis','Hips','pelvis')); ch=next(k for k in('B_Chest','B_Spine2','B_Spine1','B_Spine') if k in W); h='B_%s_Hand'%s
        up=np.ptp(W['B_Head'][:,1,3]) ; H=W['B_Head'][0,1,3]
        ps=W[pel][:,:3,3]; hs=np.linalg.norm(np.diff(W[h][:,:3,3],axis=0),axis=1)/np.diff(t)/H; foot=max(np.linalg.norm(np.ptp(W['B_%s_Foot'%q][:,:3,3][:,[0,2]],axis=0)) for q in 'LR')
        print(f'{lab:16} {c} {s} {t[-1]:.2f}s | hand top speed {hs.max():.1f} heads/s at {t[hs.argmax()+1]:.2f} | pelvis travel fwd/side {np.linalg.norm(np.ptp(ps[:,[0,2]],axis=0))/H*100:.0f}% drop {np.ptp(ps[:,1])/H*100:.0f}% | pelvis turn {np.ptp(yaw(W,pel,0)):.0f} chest turn {np.ptp(yaw(W,ch,0)):.0f} chest lean {np.ptp(lean(W,ch)):.0f} | foot step {foot/H*100:.0f}% of height')
        if 'NEW' in lab: keep[c]=(t,W,ch,pel,h,H)
    except Exception as e: print(lab,c,'ERR',repr(e)[:150])
for c,(t,W,ch,pel,h,H) in keep.items():
    print('--',c,'t | hand speed | pelvis fwd pos, height | pelvis yaw | chest yaw, lean'); hs=np.r_[0,np.linalg.norm(np.diff(W[h][:,:3,3],axis=0),axis=1)/np.diff(t)]
    for i in range(0,len(t),2): print(f'{t[i]:.2f} {hs[i]:5.1f} | {W[pel][i,2,3]-W[pel][0,2,3]:.3f} {W[pel][i,0,3]-W[pel][0,0,3]:.3f} {W[pel][i,1,3]:.3f} | {yaw(W,pel,0)[i]:.0f} | {yaw(W,ch,0)[i]:.0f} {lean(W,ch)[i]:.0f}')
