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

def land(T,Q,m,idx,ps,rest,fk,skin,phase):
    """Clear the supporting plane of the actual heels and head after fitting the MM7 cloth."""
    pr=m.primitives[0];names=[m.glb.json['nodes'][i]['name'] for i in m.joints]
    weights=np.zeros((len(pr['positions']),len(names)))
    for k in range(4):np.add.at(weights,(np.arange(len(weights)),pr['joints'][:,k]),pr['weights'][:,k])
    dom=np.array(names)[weights.argmax(1)]
    sup=np.isin(dom,['FHP Head','FHP Spine2','FHP Spine3','FHP Pelvis',*[f'FHP {s} Foot' for s in 'LR']])
    pp=skin(T,Q);bed=pp[:,sup,1].min(1)
    gain=smooth((phase-.35)/.28)
    for side in 'LR':
        shoulder=idx[f'FHP {side} UpperArm'];pa=ps[shoulder]
        arm=np.array([v.startswith(('FHP '+side+' ','Sleeve_'+side)) and not any(k in v for k in ('Foot','Toe','Thigh','Calf')) for v in dom])
        for repeat in range(3):
            pos,rot=fk(T,Q);pp=skin(T,Q)[:,arm];lowest=pp[np.arange(len(Q)),pp[:,:,1].argmin(1)]
            vec=lowest-pos[:,shoulder];length=np.linalg.norm(vec,axis=1)
            target=vec.copy();target[:,1]+=np.maximum(0,bed+.008-lowest[:,1])*gain
            target[:,1]=np.clip(target[:,1],-.996*length,.996*length)
            target[:,[0,2]]=unit(vec[:,[0,2]])*np.sqrt(np.maximum(0,length**2-target[:,1]**2))[:,None]
            rv=np.array([Rotation.from_matrix(swing(a,b)).as_rotvec() for a,b in zip(vec,target)])
            rv=gaussian_filter1d(rv,1.3,axis=0,mode='nearest')
            nr=Rotation.from_rotvec(rv).as_matrix()@rot[:,shoulder]
            Q[:,shoulder]=Rotation.from_matrix(rot[:,pa].transpose(0,2,1)@nr).as_quat()
    cloth=np.array([i for i,n in enumerate(names) if n.startswith(('xbk','xrt','xfr'))])
    field=weights[:,cloth];sel=field.sum(1)>.25;field=field[sel];surf=skin(T,Q)[:,sel,1]
    off=np.zeros((len(Q),len(cloth)))
    for t in range(len(Q)):
        for _ in range(18):
            err=(bed[t]+.003-surf[t])*gain[t]-field@off[t];j=int(err.argmax())
            if err[j]<.0004:break
            w=field[j];off[t]+=w*err[j]/max(.007,w@w)
    off=gaussian_filter1d(off,1,axis=0,mode='nearest')
    anchors=np.zeros((len(Q),len(names)));anchors[:,cloth]=off
    pos,rot=fk(T,Q)
    for j in cloth:
        pa=ps[j];T[:,j]+=rot[:,pa,1,:]*(anchors[:,j]-anchors[:,pa])[:,None]
