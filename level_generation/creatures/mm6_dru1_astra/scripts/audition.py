"""Sample MM9 body mechanics, solve planted boots, fit the open palms and bake six takes."""
from review import P,out
from skeleton import *
from scipy.spatial.transform import Rotation
from numpy.linalg import norm
from sheets import Model,Glb
base=P.parents[2]/'assets_source/worlds'
def source(name):
    world='mm6' if name=='dru1' else 'mm9'
    return Model(Glb(base/world/'models'/f'{world}_{name}.glb'))

# Last frame, impact frame, source release time, leading hand(s).
takes={
    'Attack_evilsorcerer':('AttackRanged',42,21,.713,'LR'),
    'Attack_ebora':('AttackRanged',40,19,.625,'LR'),
    'Attack_lich':('AttackMelee',39,22,.369,'LR'),
    'Cast_evilsorcerer':('AttackRanged2',43,25,1.176,'L'),
    'Cast_lich':('AttackRanged',39,18,.526,'L'),
    'Cast_monk':('AttackRanged2',38,21,.508,'R')
}
folder=out/'audition'
I=np.eye(3)
X,Y,Z=I
def rot(axis,angle):return Rotation.from_rotvec(axis*angle).as_matrix()
def mix(a,b,t):return a+(b-a)*t
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def slerp(a,b,t):return Rotation.from_rotvec(Rotation.from_matrix(b@a.T).as_rotvec()*t).as_matrix()@a
def aim(a,b):
    a,b=unit(a),unit(b)
    v=np.cross(a,b)
    return rot(unit(v),np.arctan2(norm(v),a@b))
def basis(a,b):
    x=unit(a)
    z=unit(np.cross(x,b))
    return np.column_stack((x,np.cross(z,x),z))
def length(a,b):return norm(heads[a]-heads[b])
def axis(d,key):return d['L '+key]-d['R '+key]
def torso(d):return basis(axis(d,'UpperArm'),d['Neck']-d['Spine2'])[:,[0,2,1]]*[1,-1,1]
def yaw(x):return rot(Z,np.arctan2(x[1],x[0]))
def sample(m,clip,t):
    q=m.world(m.sample(clip,t))[:,[0,2,1],3]*[1,-1,1]
    d={n['name'].removeprefix('Bip01 '):q[i] for i,n in enumerate(m.glb.json['nodes'])}
    if 'L Thigh' not in d:
        # The monk's calf bones hang directly from the spine.
        for l,s,_ in hands:d[l+' Thigh']=d['Scene Root']+X*s*.092
    d['hip']=(d['L Thigh']+d['R Thigh'])/2
    if 'Spine1' not in d:d['Spine1']=(d['Spine']+d['Spine2'])/2
    return d

idle=sample(source('evilsorcerer'),'Standing',0)
def timings(key):
    clip,last,impact,release,_=takes[key]
    m=source(key.split('_')[1])
    end=m.clip_times(clip)[-1]
    times=np.interp(np.arange(last+1),[0,impact,last],[0,release,end])
    if key=='Cast_evilsorcerer':
        # Leave before the floor pose. Bridge into the donor's rising recovery.
        times[impact+1:]=np.interp(np.arange(impact+1,last+1),[impact+1,impact+6,last],[1.18,1.67,end])
    return m,clip,times

def body(key):
    m,clip,times=timings(key)
    _,last,impact,_,leaders=takes[key]
    samples=[sample(m,clip,t) for t in times]
    special=key=='Cast_evilsorcerer'
    if special:
        for i in range(1,6):
            samples[impact+i]={k:mix(v,samples[impact+6][k],smooth(i/6)) for k,v in samples[impact].items()}
    d0=samples[0]
    scale=(length('B_L_Thigh','B_L_Calf')+length('B_L_Calf','B_L_Foot'))/(
        norm(d0['L Thigh']-d0['L Calf'])+norm(d0['L Calf']-d0['L Foot']))
    coords=[]
    turns=[]
    for f,d in enumerate(samples):
        effect=smooth(min(f/5,(last-f)/6))
        release=smooth(1-abs(f-impact)/(6 if f<=impact else 8))
        Xp={}
        Rp={}
        def put(k,q,pos=None):
            p=parents[k]
            Xp[k]=pos if pos is not None else Xp[p]+Rp[p]@(heads[k]-heads[p])
            Rp[k]=q
        def at(k,point):return Xp[k]+Rp[k]@(point-heads[k])
        def relative(k):return (d[k]-d0[k])*scale
        D={k:mix(idle[k],d[k],effect) for k in idle.keys()&d.keys()}
        P0=yaw(axis(D,'Thigh'))
        rp=relative('hip')
        rc=relative('Spine2')
        if special:
            # Convert the downward impulse after the coil into a forward lunge.
            drop=max(0,-rc[2]-.083)
            rp+=np.array([0,-drop*.76,drop*.66])
            rc+=np.array([0,-drop*1.03,drop*.52])
        hip0=np.array([0.,.01,.922])
        hip=hip0+effect*rp
        chest=hip0+(heads[ch]-heads[pel])+effect*rc
        # The shorter leg determines how far the pelvis can rise between the planted feet.
        footpos={}
        for l,s,_ in hands:
            k='B_'+l+'_'
            footpos[l]=foot=np.array([s*.104,.021-s*.075,.129])
            offset=hip+P0@(heads[k+'Thigh']-heads[pel])-foot
            reach=length(k+'Thigh',k+'Calf')+length(k+'Calf',k+'Foot')-.003
            hip[2]=min(hip[2],foot[2]+np.sqrt(reach**2-offset[:2]@offset[:2]))
        put(pel,P0,hip)
        chest=hip+unit(chest-hip)*length(pel,ch)
        turn=torso(D)
        if special:turn=rot(X,-.24*release)@turn
        for b,joint in [(sp,'Spine'),(mid,'Spine1')]:
            t=(heads[b][2]-heads[pel][2])/length(pel,ch)
            bend=(d[joint]-mix(d['hip'],d['Spine2'],t))-(d0[joint]-mix(d0['hip'],d0['Spine2'],t))
            put(b,slerp(P0,turn,t),mix(hip,chest,t)+effect*scale*bend)
        put(ch,turn,chest)
        face=aim(Z,unit(D['Head']-D['Neck']))
        face=slerp(I,face,.50)@slerp(I,yaw(axis(D,'UpperArm')),.31)
        put(neck,slerp(turn,face,.51))
        put(head,face)
        panel_angle=0
        for i,(l,s,side) in enumerate(hands):
            k='B_'+l+'_'
            a,b,c=[k+x for x in ('Thigh','Calf','Foot')]
            ankle=footpos[l]
            hipjoint=at(pel,heads[a])
            v=ankle-hipjoint
            u=unit(v)
            pole=D[l+' Calf']-(D[l+' Thigh']+D[l+' Foot'])/2
            pole=unit(pole+np.array([s*.036,-.16,0]))
            pole=unit(pole-u*(pole@u))
            t=(length(a,b)**2-length(b,c)**2+v@v)/(2*norm(v))
            knee=hipjoint+u*t+pole*np.sqrt(max(0,length(a,b)**2-t*t))
            assert abs(norm(ankle-knee)-length(b,c))<1e-6
            put(a,aim(heads[b]-heads[a],knee-hipjoint))
            put(b,aim(heads[c]-heads[b],ankle-knee),knee)
            put(c,I,ankle)
            put(k+'Toe0',I)
            panel_angle=max(panel_angle,np.arctan2(hipjoint[1]-knee[1],hipjoint[2]-knee[2]))
            a,b,c=[k+x for x in ('UpperArm','Forearm','Hand')]
            A,E,B=[D[l+' '+x] for x in ('UpperArm','Forearm','Hand')]
            upper,lower=unit(E-A),unit(B-E)
            drive=release
            # Open out a close guard and keep rising elbows outside the hood.
            upper=unit(upper+X*s*(.095+max(0,upper[2])*.17))
            lower=unit(lower+X*s*.065)
            if l in leaders:
                target=unit(np.array([s*.10,-1.,.28 if special or key.startswith('Attack') else .09]))
                upper=unit(mix(upper,target,drive*(.9 if special else .60)))
                lower=unit(mix(lower,target,drive*(.95 if special else .69)))
            lift=np.clip((upper[2]+.82)/1.77,0,1)
            clav=k+'Clavicle'
            # Preserve the measured shoulder line, including its roll on the coiled side.
            height=((A-D[l+' Clavicle'])@turn[:,2]+.06)*.23
            rise=.048*lift+effect*height
            cl=turn@rot(Y,-s*lift*.48)
            put(clav,cl)
            shoulder=at(ch,heads[a])+turn@np.array([s*(.014+.021*lift),-.036*max(0,-upper[1]),rise])
            ra=aim(heads[b]-heads[a],upper)
            rb=aim(heads[c]-heads[b],lower)
            put(a,ra,shoulder)
            put(b,rb)
            h,n=palm(s)
            wrist=aim(rb@h,lower)@rb
            # Palm normal points at the player's chest. The fingers extend up and fan outward.
            openhand=basis(np.array([s*.24,-.19,1]),-Y)@basis(h,n).T
            hand=slerp(wrist,openhand,release if l in leaders else smooth(release)*.88)
            put(c,hand)
            put(a+'Twist',ra)
            twist=aim(hand@h,lower)@hand
            put(b+'Twist',slerp(rb,twist,.72))
            put('Socket_Palm_'+side,hand)
            for j,name in enumerate(digits):
                for phalanx in (1,2,3):
                    spread=[-.115,-.09,-.02,.04,.12][j]*release
                    q=rot(n,s*spread)@rot(unit(np.cross(h,n)),-release*(.10*phalanx if j else .045))
                    put(k+name+str(phalanx),hand@q)
            for j,factor in enumerate([.33,.79,1.]):
                hair=k+'Hair'+str(j)
                put(hair,slerp(face,turn,factor),mix(at(head,heads[hair]),at(ch,heads[hair]),factor))
        for j in range(4):
            q=rot(X,-panel_angle*(.97+.019*j))@P0
            put(f'B_Panel_{j}',q)
        coords.append(Xp)
        turns.append(Rp)
    # Carry roll between consecutive directions, distributing residual roll over the
    # whole arc. Direct rest-to-frame alignment flips near a vertical arm.
    for l,s,side in hands:
        k='B_'+l+'_'
        a,b,c=[k+x for x in ('UpperArm','Forearm','Hand')]
        h,n=palm(s)
        for start,end in [(a,b),(b,c)]:
            dirs=[unit(p[end]-p[start]) for p in coords]
            track=[turns[0][start]]
            for u,v in zip(dirs,dirs[1:]):track.append(aim(u,v)@track[-1])
            roll=Rotation.from_matrix(track[0]@track[-1].T).as_rotvec()@dirs[-1]
            for f,r in enumerate(turns):
                r[start]=rot(dirs[f],roll*smooth(f/last))@track[f]
        target=turns[impact][c]
        wrist=aim(h,heads[c]-heads[b])
        contact=turns[impact][b].T@target
        follow=aim(contact@h,unit(heads[c]-heads[b]))@contact
        for f,(r,p) in enumerate(zip(turns,coords)):
            alpha=smooth(1-abs(f-impact)/(7 if f<=impact else 9))
            hand=r[b]@slerp(wrist,contact,alpha)
            # The distal upper arm rolls into the plane of the elbow.
            axis_arm=unit(p[b]-p[a])
            bend=unit(p[c]-p[b])
            bend_plane=np.cross(axis_arm,bend)
            roll=(r[a]@X)@bend_plane
            r[a+'Twist']=rot(axis_arm,.24*roll)@r[a]
            r[b+'Twist']=r[b]@slerp(I,follow,alpha*.67)
            shift=hand@r[c].T
            for key in ['Socket_Palm_'+side]+[k+digit+str(j) for digit in digits for j in (1,2,3)]:
                p[key]=p[c]+shift@(p[key]-p[c])
                r[key]=shift@r[key]
            r[c]=hand
    # A lagged, gravity-biased chain. Shoulder roots follow the chest while the hem trails the hips.
    for f,(xp,rp) in enumerate(zip(coords,turns)):
        envelope=smooth(min(f,last-f)/6)
        for n,col in enumerate(columns):
            for j in range(4):
                layer=f'B_Cloak_{n}_{j}'
                lag=max(0,f-1-j)
                R=slerp(rp[ch],rp[pel],[0,.54,1.,1.][j])
                A=slerp(turns[lag][ch],turns[lag][pel],[0,.54,1.,1.][j])
                R=slerp(R,A,envelope*.46)
                rp[layer]=slerp(R,yaw(R[:,0]),[.42,.84,1.,1.][j])
                low=coords[lag][pel]+turns[lag][pel]@(heads[layer]-heads[pel])
                low=mix(xp[pel]+rp[pel]@(heads[layer]-heads[pel]),low,envelope)
                high=xp[ch]+rp[ch]@(heads[layer]-heads[ch])
                point=mix(high,low,[0,.49,1.,1.][j])
                point+=Y*[0,.026,.046,.069][j]
                crouch=max(0,.92-xp[pel][2])
                if j>=2:
                    point[2]=mix(point[2],heads[layer][2],.18 if j==2 else .96)
                    point[1]+=max(0,.006-xp[pel][1])*(.62 if j==2 else 1.)
                    point[1]+=crouch*(.06 if j==2 else .51)
                    if j==3:
                        rp[layer]=rot(X,.26*crouch)@slerp(rp[layer],I,.65)
                        point[0]=mix(point[0],heads[layer][0],.65)
                xp[layer]=point
    positions=np.array([[p[k] for k in names] for p in coords])
    rotations=np.array([[r[k] for k in names] for r in turns])
    assert np.allclose(positions[0],positions[-1]) and np.allclose(rotations[0],rotations[-1])
    for l,s,side in hands:
        assert np.ptp(positions[:,names.index('B_'+l+'_Foot')],axis=0).max()<1e-8
        assert (turns[impact]['B_'+l+'_Hand']@palm(s)[1])@(-Y)>.85
    return positions,rotations,scale

if __name__=='__main__':
    folder.mkdir(exist_ok=True)
    data=dict(names=names,H=H,parents=par,weights=W)
    for key in takes:
        x,r,scale=body(key)
        data[key+'X']=x
        data[key+'R']=r
        data[key+'Scale']=scale
        sh=x[:,names.index('B_L_UpperArm')]-x[:,names.index('B_R_UpperArm')]
        print(key,round(scale,3),'chest',np.round(np.ptp(x[:,3],0)*100,1),'twist',round(np.degrees(np.ptp(np.unwrap(np.arctan2(sh[:,1],sh[:,0])))),1))
        assert np.allclose(data['Attack_evilsorcererX'][0],x[0]) and np.allclose(data['Attack_evilsorcererR'][0],r[0])
    np.savez(w/'actions.npz',**data)
