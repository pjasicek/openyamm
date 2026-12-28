"""Does the skin of the arm come out through the wall of the bracer? How far below its rim the two cut each other (mm, along the forearm), every key of every clip. The lining always lies in the wall down to 14 mm; more than 18 mm buries the rim.
sleeve_gate.py [clips.npz] [weights.npy]  -> review/claude/$STOP/sleeve.tsv"""
import sys; P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra'; sys.path.insert(0,P+'/scripts'); CL=sys.argv[1] if len(sys.argv)>1 else None; WG=sys.argv[2] if len(sys.argv)>2 else None; sys.argv=['x']
from elbow_gate import *
def sleeve(side):
    E_,H_=joints['B_'+side+'_Forearm'],joints['B_'+side+'_Hand']; ax=unit(H_-E_); u=unit(np.cross(ax,[0,0,1.])); w=np.cross(ax,u); fc=tri[(A(labels)[tri]==side+'Cuff').all(1)]; use=np.unique(fc); q=verts[use]-E_; t=q@ax; an=np.arctan2(q@w,q@u)
    g_=(np.arange(36)+.5)/36*2*np.pi-np.pi; rim=A([t[abs((an-a+np.pi)%(2*np.pi)-np.pi)<.35].min() for a in g_]); ec=np.unique(np.sort(np.vstack([fc[:,[0,1]],fc[:,[1,2]],fc[:,[2,0]]]),1),axis=0)
    f1,e=bare(side); k=np.unique(np.r_[np.unique(f1),use]); m=lambda v: np.searchsorted(k,v); return dict(E=E_,ax=ax,u=u,w=w,g=g_,rim=rim,k=k,fc=m(fc),ec=m(ec),fs=m(f1),es=m(e))
SL={s:sleeve(s) for s in 'RL'}
def buried(R_,pos,side,w,frames):
    s=SL[side]; k=s['k']; j=names.index('B_'+side+'_Forearm'); o=[]
    for i in frames:
        x=pose(R_[i],pos[i],w[k],verts[k]); c=np.vstack([crossings(x,s['fc'],s['es']),crossings(x,s['fs'],s['ec'])]); q=(c-pos[i,j])@R_[i,j]
        if not len(q): o.append(0.); continue
        t=q@s['ax']; a=np.arctan2(q@s['w'],q@s['u']); r=np.interp(a,np.r_[s['g'][-1]-2*np.pi,s['g'],s['g'][0]+2*np.pi],np.r_[s['rim'][-1],s['rim'],s['rim'][0]]); d=t-r; o.append(float(max(0,d[t<.7*np.linalg.norm(joints['B_'+side+'_Hand']-s['E'])].max(initial=0))))
    return A(o)
if __name__=='__main__':
    z=np.load(CL or W/'clips.npz'); w=np.load(WG) if WG else skin
    lines=['Clip\tside\tdeepest mm\tframes over 18 mm']; bad=0
    for clip in dict.fromkeys(k.split('|')[0] for k in z.files):
        for side in 'RL': p=buried(z[clip+'|R'],z[clip+'|p'],side,w,range(len(z[clip+'|R']))); bad+=(p>18).sum(); lines.append(f'{clip}\t{side}\t{p.max():.1f}\t{runs(p>18)}')
    if not WG: OUT.mkdir(parents=True,exist_ok=True); (OUT/'sleeve.tsv').write_text('\n'.join(lines)+'\n')
    print('\n'.join(lines).expandtabs(12)); print('SLEEVE GATE','PASSED' if not bad else f'FAILED: {bad} frames')
