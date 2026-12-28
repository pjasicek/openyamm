"""Claude round: the two claw blows from whole donor clips (trunk, both arms, wrists), not from drawn curves. The feet and the lunge stay ours.
A recipe is (rig, clip, hand that strikes in it, second of its contact, seconds of wind-up played at natural speed before the contact). Right blow lands on f19, left blow on LAND_L."""
from audition import *
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.interpolate import PchipInterpolator
RECIPES={k:tuple(v) for k,v in json.loads((W/'claws.json').read_text()).items()} if (W/'claws.json').exists() else {}
LAND_R,LAND_L,END=19,25,43
AFTER=json.loads((W/'after_hit.json').read_text()) if (W/'after_hit.json').exists() else None
SLOW=1.35        # the donor is half the size of a frame of our blow: his swing at 1:1 crosses 1.4 m in three frames
def curve(f,*k): return PchipInterpolator(*zip(*k))(np.clip(f,k[0][0],k[-1][0]))
def ramp(a,b,t):
    q=np.clip((np.asarray(t,float)-a)/(b-a),0,1); return q*q*(3-2*q)
def donor(rig,clip,sec,mirror):
    """Joint points of the donor at the given seconds as directions and frames, seen from the front, optionally mirrored."""
    g=G('',ROOT/f'anim_library/rigs/{rig}.glb'); a=next(a for a in g.j['animations'] if a['name'].lower()==clip.lower()); at=g.acc(a['samplers'][0]['input'])[:,0]
    sec=np.r_[0,sec]; m={k[6:].replace(' ','_'):v for k,v in channels(g,clip,np.clip((sec-at[0])/(at[-1]-at[0]),0,1)).items() if k and k[:6] in ('Bip01 ','Bip02 ')}
    p={k:v[:,:3,3]*1000 for k,v in m.items()}; skull=m['Head'][:,:3,:3]
    if mirror:
        p={(('R_' if k[:2]=='L_' else 'L_')+k[2:] if k[:2] in ('L_','R_') else k):v*[-1,1,1] for k,v in p.items()}; q=np.diag([-1.,1,1]); skull=q@skull@q
    face=unit((p['L_Thigh']-p['R_Thigh'])[0]*[1,0,1]); yaw=np.arctan2(face[2],face[0]); un=Ro.from_rotvec([0,yaw,0]).as_matrix()       # the stand of some rigs is turned: face straight ahead
    p={k:v@un.T for k,v in p.items()}; skull=un@skull
    hips=frame(p['L_Thigh']-p['R_Thigh'],p['Spine']-p['Pelvis']); chest=frame(p['L_UpperArm']-p['R_UpperArm'],p['Neck']-p['Spine1'])
    turn=lambda r: Ro.from_matrix(r[1:]@r[0].T)
    out=dict(hips=turn(hips),chest=turn(chest),head=turn(skull),pelvis=(p['Pelvis'][1:]-p['Pelvis'][0]))
    for s in 'RL':
        n=[k for k in (f'{s}_Finger{i}' for i in range(1,5)) if k in p]; along=unit(np.mean([p[k] for k in n],0)-p[s+'_Hand']); side=(p[n[0]]-p[n[-1]]) if len(n)>1 else p[s+'_Finger0']-p[s+'_Hand']
        out[s]=(unit(p[s+'_Forearm']-p[s+'_UpperArm'])[1:],unit(p[s+'_Hand']-p[s+'_Forearm'])[1:],frame(along,side)[1:])
    return out
def own_hand(joints,s):
    k=f'B_{s}_Finger'; return frame(unit(np.mean([joints[k+str(i)] for i in range(1,5)],0)-joints[f'B_{s}_Hand']),joints[k+'1']-joints[k+'4'])
LEAD=dict(hips=2.,chest=1.1,head=0.)      # frames by which hips and chest run ahead of the arm: the blow starts from below
def blow(recipe,side,land,fr):
    rig,clip,hand,contact,quick,*rest=recipe; tail=rest[0] if rest else .75; q=SLOW*quick*30
    sec=lambda f: curve(f,(0,0),(land-q,contact-quick),(land,contact),(land+1.5,contact+.05),(land+5,contact+.13),(END,contact+tail))
    out=donor(rig,clip,sec(fr),hand!=side)
    for k,d in LEAD.items(): out[k]=donor(rig,clip,sec(np.clip(fr+d,0,END)),hand!=side)[k]
    return out
def slerp(a,b,w):
    d=(a.inv()*b).as_rotvec(); return a*Ro.from_rotvec(d*np.asarray(w)[:,None])
def attack(name,joints,fr):
    """hips, chest, head (Rotation against the stand), arms[s]=(upper, fore, hand matrix), weight of the clip against the stand."""
    r=RECIPES[name]; a=blow(r,'R',LAND_R,fr); b=blow(r,'L',LAND_L,fr)
    w=ramp(LAND_R+1,LAND_L-1,fr); out={k:slerp(a[k],b[k],w) for k in ('hips','chest','head')}
    for s,own,other,at in (('R',a,b,None),('L',b,a,(8,15))):
        mixw=np.zeros(len(fr)) if at is None else 1-ramp(*at,fr); u,v,h=own[s]; U,V,H=other[s]; rest=own_hand(joints,s)
        out[s]=(unit(u+(U-u)*mixw[:,None]),unit(v+(V-v)*mixw[:,None]),slerp(Ro.from_matrix(h@rest.T),Ro.from_matrix(H@rest.T),mixw))
    push=lambda s,x,y,z,k: (A([s*x,y,z])*np.asarray(k)[:,None])      # keep the claws off the lifted knee, the own chest and the own arm
    u,v,h=out['L']; k=ramp(1,5,fr)*(1-ramp(11,15,fr)); out['L']=(unit(u+push(1,.30,0,-.1,k)),unit(v+push(1,.55,.25,0,k)),h)
    from scipy.ndimage import gaussian_filter1d as gf
    for s in 'RL':        # the donor has one key per 1/30 s and drops the hand in one of them: share that step out over its neighbours
        u,v,h=out[s]; m=np.array([gf(h.as_matrix()[:,i],.8,axis=0,mode='nearest') for i in range(3)]).transpose(1,0,2); out[s]=(unit(gf(u,.8,axis=0,mode='nearest')),unit(gf(v,.8,axis=0,mode='nearest')),Ro.from_matrix(m))
    u,v,h=out['L']; k=ramp(27,31,fr)*(1-ramp(39,43,fr)); out['L']=(unit(u+push(1,.28,0,0,k)),unit(v+push(1,.34,-.40,.1,k)),h)
    u,v,h=out['R']; k=ramp(20,24,fr)*(1-ramp(38,43,fr)); out['R']=(unit(u+push(-1,.28,0,0,k)+push(-1,.60,-.16,0,ramp(20,23,fr)*(1-ramp(26,33,fr)))),unit(v+push(-1,.34,-.25,.1,k)),h)
    # STOP C1: the raised hand goes above the crown, as on the sprite, before each blow: upper arm out and up, forearm upright.
    for s,x,up0,h in (('R',-1,8,LAND_R),('L',1,14.5,LAND_L)):        # then one even swing down to the hit, the forearm a little behind the upper arm
        u,v,m=out[s]; k=ramp(up0,h-4.6,fr)[:,None]; new=[]
        for d,top,e in ((u,unit(A([x*.80,.44,-.26])),((0,0),(1,.16),(2,.46),(3,.755),(4,1))),(v,unit(A([x*.12,.95,-.24])),((0,0),(1,.10),(2,.37),(3,.695),(4,1)))):
            q=unit(d+(top-d)*k); hit=d[h]; w_=np.arccos(np.clip(top@hit,-1,1)); late=AFTER.get('late'+s,0.) if AFTER else 0.; e=[(q_,p_*(1-late*(0,.35,.7,1,0)[q_])) for q_,p_ in e]; g=curve(fr-(h-4),*e); arc=(np.sin((1-g)*w_)[:,None]*top+np.sin(g*w_)[:,None]*hit)/np.sin(w_); new.append(np.where(((fr>=h-4)&(fr<=h))[:,None],arc,np.where((fr>h)[:,None],d,q)))
        out[s]=(*new,m)
    # Final review: the claw does not stop at the hit. It rakes down past the outside of the thigh to behind the hip, then the arm comes back from there. The left blow lands lower and wider.
    keys=lambda *k: unit(np.stack([curve(fr_[0],*[(f_,q[c]) for f_,q in k]) for c in range(3)],1))
    whole=fr; fr_=[fr]
    for s,x,h in (('R',-1,LAND_R),('L',1,LAND_L)):
        u,v,m=out[s]; fr=np.interp(whole,range(END+1),AFTER[s]) if AFTER else whole; fr_[0]=fr        # second review: same path, but the hand runs out evenly (after_hit.py)
        if s=='L': k=ramp(h-6,h-1,fr)[:,None]; u,v=unit(u+k*[.10,-.13,0]),unit(v+k*[.10,-.13,0])
        e=min(h+13,END-4); U=keys((h,[x*.30,-.12,.95]),(h+1.7,[x*(.42 if s=='R' else .60),-.52,.74]),(h+4,[x*(.57 if s=='R' else .98),-.86,.10]),(h+6,[x*(.50 if s=='R' else .84),-.72,-.48 if s=='R' else -.66]),(h+8,[x*(.52 if s=='R' else .82),-.66,-.54 if s=='R' else -.72]),(e,[x*.62,-.54,-.57]),(END+1,[x*.66,-.49,-.57]))
        V_=keys((h,[x*.02,-.10,1.]),(h+1.7,[x*.10,-.64,.76]),(h+4,[x*(.27 if s=='R' else .46),-.95,.10]),(h+6,[x*(.18 if s=='R' else .34),-.80,-.57 if s=='R' else -.80]),(h+8,[x*.16,-.84,-.52 if s=='R' else -.66]),(e,[x*.12,-.98,.02]),(END+1,[x*.10,-.93,.36]))
        k=ramp(h-.4,h+2.6,fr)[:,None]; rt=lambda q: np.stack([np.interp(fr,whole,q[:,c]) for c in range(3)],1); u,v=(np.where((whole>h)[:,None],rt(q),q) for q in (u,v)); out[s]=(unit(gf(u+(U-u)*k,.6,axis=0,mode='nearest')),unit(gf(v+(V_-v)*k,.6,axis=0,mode='nearest')),m)
    fr=whole
    out['w']=ramp(0,8,fr)*(1-ramp(35,END,fr)); return out
