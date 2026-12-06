"""Solve each ankle from the planted toe pad and the measured lengths of its own two leg segments."""
from revision_common import *
g=Glb(PARENT);m=Model(g);names={n['name']:i for i,n in enumerate(g.json['nodes'])}
# Recover the small load-bearing pad erased at reduced LODs, using each vertex's own blend matrix.
ref=m.world(m.sample('Standing',0));pal=ref[m.joints]@m.inverse_binds
for level,mesh in enumerate(g.json['meshes']):
    at=mesh['primitives'][0]['attributes'];vv=g.accessor(at['POSITION']);js=g.accessor(at['JOINTS_0']).astype(int);ws=g.accessor(at['WEIGHTS_0'])
    ws/=ws.sum(1,keepdims=True);skin=np.einsum('nk,nkij->nij',ws,pal[js])
    hh=np.einsum('nij,nj->ni',skin,np.column_stack([vv,np.ones(len(vv))]))[:,1]
    toes=np.isin(np.array(m.joints)[js[np.arange(len(vv)),ws.argmax(1)]],[names[f'B_{s}_{j}'] for s in 'LR' for j in ('Foot','Toe0')])
    # Keep the native spur/pad shape where it survived reduction. Restore lost sole height as a coherent patch.
    dominant=np.array(m.joints)[js[np.arange(len(vv)),ws.argmax(1)]]
    change=np.zeros(len(vv))
    for side in 'LR':
        mask=np.isin(dominant,[names[f'B_{side}_{j}'] for j in ('Toe0','Foot')])
        if level not in (3,5,6,7):continue
        lift=max(0,hh[mask].min()-.0008);k=np.clip((.095-hh)/.05,0,1)
        change+=mask*lift*k*k*(3-2*k)
        toe=mask&(vv[:,2]>np.quantile(vv[mask&(vv[:,1]<.12),2],.65))
        gap=max(0,(hh-change)[toe].min()-.008)
        z=vv[:,2];fade=np.clip((z-np.quantile(z[mask],.4))/.045,0,1)
        change+=mask*gap*fade*k
    vv-=np.linalg.solve(skin[:,:3,:3],(change[:,None]*[0,1,0])[:,:,None])[:,:,0]
    at['POSITION']=g.append_accessor(vv,'VEC3')
m=Model(g)
prim=m.primitives[0];v=prim['positions'];dominant=np.array(m.joints)[prim['joints'][np.arange(len(v)),prim['weights'].argmax(1)]]
stand=m.world(m.sample('Standing',0));rest=m.skinned_positions(stand)[0][0]
rows={}
for clip,stride,middle,duty,lift,pitch in [('Walk2',2.1506,.49,.50,.105,0),('Walking',1.878,.48,.49,.075,0),('Jog',2.9536,.43,.225,.095,0),('Running',2.063,.55,.395,.115,0)]:
    a=next(a for a in g.json['animations'] if a['name']==clip)
    times=np.linspace(0,float(m.clip_times(clip)[-1]),241);phase=times/times[-1]
    src=np.array([m.world(m.sample(clip,t)) for t in times])
    ti=g.append_accessor(times,'SCALAR');rows[clip]={}
    for side in 'LR':
        if clip=='Running':duty=.35 if side=='L' else .43
        if clip=='Walk2':duty=.445 if side=='L' else .555
        thigh,calf,foot,toe=[names['B_'+side+'_'+n] for n in ('Thigh','Calf','Foot','Toe0')]
        sel=np.isin(dominant,[foot,toe])&(v[:,1]<.12)
        hip,knee,ankle=[src[:,j,:3,3] for j in (thigh,calf,foot)]
        ground=rest[sel]-stand[foot,:3,3]
        fwd=stand[toe,:3,3]-stand[foot,:3,3]
        turn=R.from_euler('y',-.85*np.arctan2(fwd[0],fwd[2])).as_matrix()
        center=(middle+(0 if side=='L' else .5))%1
        # The ankle travels with the ground through lift and touchdown. Reverse its travel after the pad lifts.
        delta=(phase-center+.5)%1-.5;ad=abs(delta);s=np.clip((ad-duty/2)/(.5-duty/2),0,1)
        rise=.019*(1-np.exp(-(s/.043)**2))+lift*np.sin(np.pi*.5*s)**2.7
        travel=stride*(duty/2*np.cos(s*np.pi/2)+(.5-duty/2)*s*np.exp(-(np.maximum(0,s-.052)/.064)**2))
        z=np.where(ad<=duty/2,-stride*delta,-np.sign(delta)*travel)
        pos=np.column_stack([np.full(len(times),np.mean(hip[:,0])+(.035 if side=='L' else -.035)),
                             rise,np.mean(hip[:,2])+z])
        fore=v[sel,2]>np.quantile(v[sel,2],.65)
        pivot=(ground@turn.T)[np.flatnonzero(fore)[np.argmin((ground@turn.T)[fore,1])]]
        channels={j:[] for j in (thigh,calf,foot,toe)};err=[]
        shapes=[]
        for i,w in enumerate(src):
            roll=np.clip((ad[i]-.16)/.085,0,1);roll=roll*roll*(3-2*roll)
            degrees=pitch+9*np.sin(np.pi*s[i])**3
            if clip in ('Walk2','Walking'):degrees+=23*roll*(1-s[i])
            rotate=R.from_euler('x',degrees,degrees=True).as_matrix();shape=rotate@turn
            pos[i,[0,2]]+=(pivot-rotate@pivot)[[0,2]]
            pos[i,1]+=.0007-(ground@shape.T)[:,1].min()
            shapes.append(shape)
        leglen=np.linalg.norm(knee-hip,axis=1)+np.linalg.norm(ankle-knee,axis=1)-.002
        avail=np.sqrt(np.maximum(0,leglen**2-np.sum((pos[:,:2]-hip[:,:2])**2,axis=1)))
        bounds=hip[:,2]-pos[:,2];loaded=s<.055
        lo=np.max((bounds-avail)[loaded]);hi=np.min((bounds+avail)[loaded])
        anchor_z=np.clip((lo+hi)*.5,-.22,.22)
        pos[:,2]+=anchor_z
        # A swinging ankle can turn forward sooner while preserving the original independent pelvis trajectory.
        pos[:,2]=hip[:,2]+np.clip(pos[:,2]-hip[:,2],-avail,avail)
        for i,w in enumerate(src):
            shape=shapes[i]
            A,B,D=hip[i],knee[i],ankle[i];vec=pos[i]-A;axis=unit(vec)
            l1=np.linalg.norm(B-A);l2=np.linalg.norm(D-B)
            length=np.clip(np.linalg.norm(vec),abs(l1-l2)+.002,l1+l2-.0015)
            err.append(np.linalg.norm(vec)-length)
            pole=np.array([.055 if side=='L' else -.055,0,1]);pole=unit(pole-axis*(pole@axis))
            along=(l1*l1-l2*l2+length*length)/(2*length)
            K=A+axis*along+pole*np.sqrt(max(0,l1*l1-along*along));T=A+axis*length
            upper=swing(B-A,K-A)@w[thigh,:3,:3];lower=swing(D-B,T-K)@w[calf,:3,:3]
            orient=shape@stand[foot,:3,:3]
            for j,mat in [(thigh,w[m.parent[thigh],:3,:3].T@upper),(calf,upper.T@lower),
                          (foot,lower.T@orient),(toe,stand[foot,:3,:3].T@stand[toe,:3,:3])]:
                channels[j].append(R.from_matrix(mat).as_quat())
        for j,q in channels.items():
            q[-1]=q[0];key(g,a,j,'rotation',ti,q)
        rows[clip][side]=dict(duty=duty,anchor=center,anchor_z=anchor_z,stance_z_feasibility_mm=(hi-lo)*1000,stance_reach_error_mm=1000*np.max(np.array(err)[ad<=duty/2]),max_reach_error_mm=1000*max(err))
write_glb(g,W/'gaits.glb');save(V/'leg-fit.json',rows)
