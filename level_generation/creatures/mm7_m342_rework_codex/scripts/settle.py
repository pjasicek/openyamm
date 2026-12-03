"""Conform the long skirt to a floor under the falling figure, with the back and the heels settling together."""
from common import *
from scipy.ndimage import gaussian_filter1d
def settle(T,Q,m,idx,ps,rest,fk,skin,phase):
    names=[m.glb.json['nodes'][i]['name'] for i in m.joints]
    pr=m.primitives[0];dom=pr['joints'][np.arange(len(pr['weights'])),pr['weights'].argmax(1)]
    parts=np.array(names)[dom];pel=idx['FHP Pelvis']
    core=(np.char.find(parts,'Head')>=0)|(np.char.find(parts,'Spine')>=0)|(np.char.find(parts,'Pelvis')>=0)
    # As the body turns horizontal, lower both heels onto the plane under the back.
    pp=skin(T,Q);pos,rot=fk(T,Q)
    bed=np.clip(pp[:,core,1].min(1),-.10,.12)
    turn=rot[:,pel]@rest[pel,:3,:3].T;fall=smooth((.65-turn[:,1,1])/.52)*smooth((phase-.30)/.26)
    for s in 'LR':
        pre='FHP '+s+' ';kn=idx[pre+'Calf'];ft=idx[pre+'Foot'];hi=idx[pre+'Thigh'];pa=ps[kn]
        sole=np.isin(parts,[pre+'Foot',pre+'Toe0'])
        # Keep the swing, then bend from the donor's knee side onto a heel-supported landing.
        dy=(bed+.005-pp[:,sole,1].min(1))*fall
        for t in range(len(T)):
            if fall[t]<.001:continue
            H=pos[t,hi];K=pos[t,kn];A=pos[t,ft];v=A+np.array([0.,dy[t],0.])-H;axis=unit(v)
            l1=np.linalg.norm(rest[kn,:3,3]-rest[hi,:3,3]);l2=np.linalg.norm(rest[ft,:3,3]-rest[kn,:3,3])
            reach=np.clip(np.linalg.norm(v),abs(l1-l2)+.001,l1+l2-.001)
            along=(l1*l1-l2*l2+reach*reach)/(2*reach)
            bend=K-H-axis*((K-H)@axis);Knew=H+axis*along+unit(bend)*np.sqrt(max(0,l1*l1-along*along))
            Anew=H+axis*reach;Rk=swing(A-K,Anew-Knew)@rot[t,kn]
            T[t,kn]=rot[t,pa].T@(Knew-pos[t,pa]);Q[t,kn]=Rotation.from_matrix(rot[t,pa].T@Rk).as_quat()
            Q[t,ft]=Rotation.from_matrix(Rk.T@rot[t,ft]).as_quat()
    # Displace each dress link normal to the floor without pitching the torso off the hem.
    pos,rot=fk(T,Q);pp=skin(T,Q);off=np.zeros_like(pos)
    cloth=np.array([b.startswith(('xfr','xbk','xrt')) for b in names])
    for j in np.flatnonzero(cloth):
        sel=dom==j
        if not sel.any():
            sel=np.linalg.norm(pr['positions']-rest[j,:3,3],axis=1)<.12
        if not sel.any():continue
        y=pp[:,sel,1];low=y.min(1);high=y.max(1)
        h=np.clip((1.02-rest[j,1,3])/.92,0,1)
        above=.25-.085*h
        offset=np.maximum(bed+.012-low,0)*smooth((phase-.25)/.20)
        offset-=np.maximum(high+offset-bed-above,0)*fall*h
        # The back half must remain above ground even as the front cloth drapes over the legs.
        off[:,j,1]=np.maximum(offset,(bed+.008-low)*smooth((phase-.25)/.20))
    off=gaussian_filter1d(off,1.2,axis=0,mode='nearest')
    for j in np.flatnonzero(cloth):
        a=ps[j];T[:,j]+=np.einsum('tji,tj->ti',rot[:,a],off[:,j]-off[:,a])
