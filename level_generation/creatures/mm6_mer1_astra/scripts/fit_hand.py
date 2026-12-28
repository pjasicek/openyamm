"""Fit MPFB knuckles to the open-hand cage. Use a weighted frame for each phalanx to carry the webbing with it."""
import numpy as np
def unit(u):return u/np.linalg.norm(u)
def hands(p,h,t,names,weights,out,store):
    for side,s in [('R',-1),('L',1)]:
        def idx(key):return names.index(key+'.'+side)
        def head(key):return h[idx(key)]
        b=side+'_'
        wrist=np.array([391*s,-93,884])
        base=head('wrist')
        knuckles=np.stack([head(f'finger{k}-1') for k in range(2,6)])
        axis=unit(base-knuckles.mean(0))
        sidevec=knuckles[-1]-knuckles[0]
        along=unit(sidevec-axis*(sidevec@axis))
        plane=np.array([np.cross(along,axis),along,axis]).T
        local=(p-base) @ plane
        # The forearm under the cuff continues the same skin, with the cap hidden up the sleeve.
        pick=(local[:,2]<166)&(abs(local[:,1])<96)&(abs(local[:,0])<78)&(local[:,2]>-280)
        hand=local.copy()
        kn=(knuckles-base) @ plane
        hand*=np.array([1.34,68/np.ptp(kn[:,1]),-78/kn[:,2].mean()])
        hand[:,1]-=np.mean(kn[:,1])*np.clip(-hand[:,2]/68,0,1)
        hand[:,0]-=np.mean(kn[:,0])*np.clip(-hand[:,2]/68,0,1)
        hand[:,0]-=s*6*np.exp(-((hand[:,2]+39)/30)**2-((hand[:,1]+21)/24)**2)
        # Align the MPFB forearm with the bind elbow, retaining the wrist bones' outline.
        depth=np.maximum(0,local[:,2])
        up=unit(np.array([-20*s,75,205]))
        across=unit(np.cross([0,1,0],up))
        oriented=np.stack([across,np.cross(up,across),up])
        proximal=np.c_[(local[:,0]+s*depth*.073)*.90,local[:,1]*.91,local[:,2]*.96]@oriented
        blend=np.clip((local[:,2]+17)/35,0,1)
        hand+=(proximal-hand)*blend[:,None]
        hand[:,0]+=s*5*np.exp(-((hand[:,2]+49)/32)**2)*np.clip(s*hand[:,0]/12,0,1)
        rem=np.ones(len(p))
        shaped=np.zeros_like(hand)
        groups={}
        for k in range(1,6):
            thumb=k==1
            label=b+('Thumb' if thumb else 'Finger'+str(k-2))
            kp=np.array([head(f'finger{k}-{j}') for j in range(1,4)]+[t[idx(f'finger{k}-3')]])
            pivot=np.array([-5*s,-31,-23] if thumb else [0,[-34,-11,12,34][k-2],[-78,-81,-79,-72][k-2]])
            lengths=np.array([33,31,30]) if thumb else np.array([33,25,24])*[1,1.04,.98,.85][k-2]
            size=1.32 if thumb else 1.29
            d=np.r_[0,np.cumsum(lengths)]
            for j in range(3):
                key=label+str(j)
                pt=pivot-[0,0,d[j]]
                out['bones'][key]=[(wrist+pt).tolist(),label+str(j-1) if j else b+'Hand']
                bone=kp[j+1]-kp[j]
                u=-unit(bone)
                y=unit(along-u*(along@u))
                T=np.stack([np.cross(y,u),y,u]).T
                delta=(p-kp[j])@T
                delta*=np.array([size*(1-.05*j),size*(.92-.04*j),lengths[j]/np.linalg.norm(bone)])
                ws=weights[:,idx(f'finger{k}-{j+1}')]
                shaped+=ws[:,None]*(delta+pt)
                rem-=ws
                groups[key]=ws
        twist=np.clip((local[:,2]+21)/46,0,1)
        # Continue the sleeve's roll gradient under the cuff, including at the closed end.
        along_arm=hand@up/np.linalg.norm([-20,75,205])
        middle=np.clip((along_arm-.20)/.29,0,1)
        forearm=np.clip((along_arm-.49)/.28,0,1)
        groups[b+'ForearmTwist']=rem*twist*(1-middle)
        groups[b+'ForearmMid']=rem*twist*(middle-forearm)
        groups[b+'ForearmRoll']=rem*twist*forearm
        groups[b+'Hand']=rem*(1-twist)
        shaped+=rem[:,None]*hand
        store(b+'Palm',wrist+shaped,pick,groups)
