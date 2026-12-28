"""Layer the new support and counter-tilt over the approved movements, in world space."""
from motion import *
cache=P/'work'
c=dict(np.load(cache/'clips.npz'))
stand=c['Standing|p'][0].copy()
feet={'R':(-.122,.205,.080),'L':(.112,.021,.080)}
angles={'R':-16,'L':32}
for name in ('Standing','Fidget','Hit','Attack','Death'):
    R=c[name+'|R']
    pos=c[name+'|p']
    n=len(R)
    f=np.arange(n)
    w=np.ones(n)
    if name=='Attack':w=1-ss(0,9,f)+ss(40,52,f)
    if name=='Death':w=1-ss(0,8,f)
    inds=np.flatnonzero(w>0)
    A=R.copy()
    # The rear hip is high, spine inclines back towards centre, leading shoulder rises.
    root=pos[:,0]+np.outer(w,[-.061,.124,-.014])
    turn(A,'B_Pelvis',rv(np.outer(w,[0,.065,-.145])),False)
    turn(A,'B_Spine',rv(np.outer(w,[-.064,.131,.047])),False)
    turn(A,'B_Spine1',rv(np.outer(w,[-.035,-.069,.078])))
    turn(A,'B_Neck',rv(np.outer(w,[.070,.138,-.075])))
    # Ease the free hand outside the thigh. Carry its twists, palm and fingers with it.
    arm=w.copy()
    if name=='Fidget':arm*=1-ss(0,10,f)+ss(64,84,f)
    if name=='Attack':arm*=1-ss(0,5,f)+ss(45,53,f)
    if name=='Hit':arm*=1-ss(0,5,f)+ss(10,18,f)
    turn(A,'B_R_UpperArm',rv(np.outer(arm,[.024,.082,.084])))
    turn(A,'B_R_Forearm',rv(np.outer(arm,[-.096,.07,-.04])))
    turn(A,'B_R_Hand',rv(np.outer(arm,[-.045,.055,-.128])))
    rolls(A)
    p=fk(A,root)
    for side in 'LR':
        thigh,calf,foot,toe=[ix[f'B_{side}_{j}'] for j in ('Thigh','Calf','Foot','Toe0')]
        rotation=rv(Z*np.deg2rad(angles[side]))
        ankle=pos[:,foot]+np.outer(w,feet[side]-stand[foot])
        if name in ('Standing','Fidget','Hit'):
            ankle[:]=feet[side]
        if name=='Attack' and side=='R':
            ankle[:,1]=np.interp(f,[0,1,3,6,8,40,42,45,48,53],[.205,.205,.214,.267,.278,.278,.268,.218,.205,.205])
        fr=R[:,foot]@BR[foot].T
        rot=slerpR(fr,np.repeat(rotation[None],n,0),w)
        pole0=unit(pos[:,calf]-.5*(pos[:,thigh]+pos[:,foot]))
        pole=pole0*(1-w[:,None])+(rotation@-Y)*w[:,None]
        over=two(A,p,side,'leg',ankle,pole)
        A[:,foot]=rot@BR[foot]
        A[:,toe]=rot@fr.transpose(0,2,1)@R[:,toe]
        print(name,side,'max excess mm',round(float(over[inds].max()*1000),2))
    q=fk(A,root)
    # No release or live shaft changes. All altered keys have an undrawn bow.
    assert not c[name+'|s'][inds].any()
    fixed=[ix["Arrow"],ix["Socket_Arrow_Release"]]
    keepR=R[:,fixed].copy()
    keepP=pos[:,fixed].copy()
    R[inds,:]=A[inds]
    pos[inds]=q[inds]
    for i in [0] if name=='Death' else [0,-1]:
        R[i]=c['Standing|R'][0]
        pos[i]=c['Standing|p'][0]
    R[:,fixed]=keepR
    pos[:,fixed]=keepP
    if name=='Standing':
        for k in ('B_Pelvis','B_R_UpperArm','B_L_UpperArm','B_Head','B_R_Hand','B_L_Hand','B_L_Foot','B_R_Foot'):
            print(k,pos[0,ix[k]])
    print('min boot mm',np.round(1000*skin(R,pos,SOLE)[:,:,2].min(1),2))
np.savez_compressed(cache/'stance.npz',**c)
