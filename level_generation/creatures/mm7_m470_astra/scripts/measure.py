"""Verify the GLB by sampling its 30 Hz channels, including stance and both rakes."""
from check import *
from scipy.spatial import cKDTree
from motion import clips,gaits

def yaw(x):
    return np.degrees(np.arctan2(x[...,0],x[...,2]))
def tip_index(s):
    ix=np.flatnonzero(dom=='B_'+s+'_Finger22')
    return ix[V[ix,1].argmin()]
def track(t,w,s):
    j='B_'+s+'_'
    hand=w[j+'Hand'][:,:3,3]
    mats=w[j+'Finger22']
    tip=(mats@IB[names.index(j+'Finger22')]@H[tip_index(s)])[:,:3]
    return hand,tip

def motion():
    _,p=g.world('Standing')
    base=skin(p,0)
    _,fall=g.world('Death')
    dead=skin(fall,-1)
    with (OUT/'motion.tsv').open('w') as log,(OUT/'knees.tsv').open('w') as klog:
        print('clip n sec seam_mm R_knee_err L_knee_err R_drift_mm L_drift_mm R_wrist L_wrist R_finger_mindeg L_finger_mindeg',file=log)
        print('clip side frame planted foot_deg knee_deg offset_deg',file=klog)
        for c in roles:
            t,w=g.world(c)
            rate=4 if c in ("Sprint","Running") else 1
            assert np.allclose(t,np.arange(len(t))/(30*rate))
            assert len(t)==(clips[c][1] if c!='Dead' else 30)*rate+1
            start=skin(w,0)
            end=skin(w,-1)
            seam=norm(end-(start if c in gaits else dead if c in ('Dead','Death') else base),axis=1).max()
            if c not in gaits:
                seam=max(seam,norm(start-(dead if c=='Dead' else base),axis=1).max())
            assert seam<.00001,(c,seam)
            err=[]; drift=[]; wrist=[]; fingers=[]
            for s,sign in SIDES:
                prefix='B_'+s+'_'
                def mat(k): return w[prefix+k][:,:3,:3]
                def xyz(k): return w[prefix+k][:,:3,3]
                ha=xyz('Hand')
                axis=unit(ha-xyz('Forearm'))
                wrist.append(np.max(np.degrees(np.arccos(np.clip((-mat('Hand')[:,:,1]*axis).sum(1),-1,1)))))
                travel=[]
                for name in names:
                    if not name.startswith(prefix+'Finger'): continue
                    rot=w[name][:,:3,:3]
                    pr=w[names[shape.parent[names.index(name)]]][:,:3,:3]
                    local=pr.transpose(0,2,1)@rot
                    angle=Rotation.from_matrix(local@local[0].T).magnitude()
                    travel.append(np.degrees(angle.max()))
                fingers.append(min(travel))
                foot=xyz('Foot')
                y=yaw(mat('Foot')[:,:,2])
                axis=unit(foot-xyz('Thigh'))
                knee=xyz('Calf')-xyz('Thigh')
                heading=yaw(knee-axis*(axis*knee).sum(1)[:,None])
                diff=(heading-y+180)%360-180
                f=np.arange(len(t))
                stance=np.ones(len(t),bool)
                anchor=foot.copy()
                if c in gaits:
                    stride,duty,phase,_,_=gaits[c]
                    phase=(f/f[-1]-phase-(.5 if s=='R' else 0))%1
                    stance=phase<duty
                    anchor[:,2]+=phase*stride*.001
                elif c=='Attack' and s=='L':
                    stance=(f==0)|((f>=18)&(f<=29))|(f>=39)
                elif c in ('Death','Dead'): stance[:]=False
                for z in f:
                    print(c,s,z,int(stance[z]),*(round(a[z],2) for a in (y,heading,diff)),file=klog)
                err.append(abs(diff[stance]).max(initial=0))
                step=norm(np.diff(anchor,axis=0),axis=1)*1000
                drift.append(step[stance[:-1]&stance[1:]].max(initial=0))
            print(c,len(t),round(float(t[-1]),5),*(round(float(x),5) for x in [1000*seam,*err,*drift,*wrist,*fingers]),file=log)
def strike():
    t,w=g.world('Attack')
    with (OUT/'tips.tsv').open('w') as log:
        print('hand frame tip_x tip_fwd tip_h ahead_m axis_deg tip_mps fwd_mps hip_dps chest_dps upper_dps fore_dps claw_dps clearance_cm elbow_out_mm',file=log)
        for s,sign in SIDES:
            hand,tip=track(t,w,s)
            d=np.diff(tip,axis=0,prepend=tip[:1])*30
            speed=[]
            j='B_'+s+'_'
            for k in ('B_Pelvis','B_Spine2',j+'UpperArm',j+'Forearm',j+'Finger22'):
                r=w[k][:,:3,:3]
                speed.append(np.r_[0,np.degrees(Rotation.from_matrix(r[1:]@r[:-1].transpose(0,2,1)).magnitude())*30])
            for i in range(len(t)):
                x=skin(w,i)
                assert norm(tip[i]-x[tip_index(s)])<.0001
                mask=hands[s]|select(s+'Cuff',s+'CuffRings')|(dom==j+'Forearm')
                clr=cKDTree(x[head]).query(x[mask])[0].min()*100
                arm=sign*(w[j+'Forearm'][i,0,3]-w[j+'UpperArm'][i,0,3])*1000
                vals=[*tip[i,[0,2,1]],tip[i,2]-w['B_Spine2'][i,2,3],np.degrees(np.arccos(unit(tip[i]-hand[i])[2])),
                      norm(d[i]),d[i,2],*(v[i] for v in speed),clr,arm]
                print(s,i,*(round(float(v),3) for v in vals),file=log)
if __name__=='__main__':
    motion()
    strike()
