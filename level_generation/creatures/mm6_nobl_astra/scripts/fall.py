"""Death2 drop, kneel and forward collapse. Floor constraints in world space."""
from actions import *
def fall(x,r,t,role):
    if role=='Dead':
        _,a,b=solve('Death')
        x[:],r[:]=a[-1],b[-1]
        return
    u=track(t,(0,0),(.39,.30),(.50,.45),(.66,1.08),(.81,1.40),(1.13,1.59),(1.65,2.1))
    d,g=sample('lichking','Death2',u)
    a,h=sample('lizardorc','Death',track(t,(0,0),(.48,.25),(.79,.39),(1.19,.75),(1.65,1.37)))
    k=ease((u-.04)/.36)
    q=ease((u-1.28)/.38)
    # The donor floats above the stage in the kneel. Constrain both knees to ground.
    P=d['Pelvis']
    drop=clamp((P[0,2]-P[:,2])/102)
    tilt=Rotation.from_matrix(g['Spine3']).as_euler('xyz',degrees=True)[:,0]
    f=clamp((700-P[:,2])/465)
    # Carry the fall through the knees. Filter out the lich's large second lift.
    falling=track(t,(0,0),(.49,.002),(.73,.031),(.87,.158),(1,.49),(1.10,1.),(1.17,.958),(1.27,1),(1.65,1))
    f=mix(falling,f,.09*ease((t-.8)/.26)*ease((1.38-t)/.17))
    f=np.where(t>=1.30,1.,f)
    z=909-412*(gaussian_filter1d(drop,1.3)*.18+k*.82)-f*326
    y=(P[:,1]-P[0,1])*.94
    y=mix(y,np.linspace(0,y[-1],len(y)),.29*ease((1.1-t)/.16))
    d['Pelvis']=srcX[ns.index('Pelvis')]+np.column_stack((P[:,0]-P[0,0],y,z-909))/1.04
    settle=ease((t-1.10)/.22)
    tilt=mix(tilt,tilt[-1],settle)
    for name in ('Pelvis','Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
        g[name]=blend(g[name],turn(0,90+np.clip((tilt-90)*.26,-5,2)),f*.90)
    g['Pelvis']=turn(0,90*f+17*ease(t/.51)*(1-f))
    for name in ('Spine','Spine1','Spine2','Spine3'):
        g[name]=blend(g[name],g['Pelvis'],.37*(1-f))
    _,bow=sample('nobleman','Hit2',track(t,(0,.38),(.26,.555),(.48,.62),(.72,.72),(1.65,.78)))
    fold=ease(t/.4)
    for name in ('Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle'):
        base='Spine3' if 'Clavicle' in name else name
        lean=Rotation.from_matrix(bow[base]).as_euler('xyz',degrees=True)[:,0]
        if base in ('Spine2','Spine3'):
            lean=np.minimum(lean,33)
        sag=turn(0,(lean+ease((t-.43)/.33)*(8 if base!='Spine3' else 6))*fold)
        g[name]=blend(blend(sag,turn(0,90),f),g[name][-1],settle)
    attach(x,r,d,g)
    # Reproduce the scored shoulder yaw after adapting the lich's asymmetric rest frame.
    delta=d['L UpperArm']-d['R UpperArm']
    delta=mix(delta,delta[-1],settle[:,None])
    probe=x[:,ids['L UpperArm']]-x[:,ids['R UpperArm']]
    correction=np.arctan2(delta[:,1],delta[:,0])*(1+.18*(1-settle))-np.arctan2(probe[:,1],probe[:,0])
    Y=turn(2,np.rad2deg(correction))
    for node in ('Spine','Spine1','Spine2','Spine3','Neck','Head','L Clavicle','R Clavicle','L UpperArm','R UpperArm'):
        n=ids[node]
        x[:,n]=x[:,0]+mv(Y,x[:,n]-x[:,0])
        r[:,n]=Y@r[:,n]
    c=r[:,ids['Spine3']]
    for p,sign,_ in sides:
        knee=d[p+'Calf']
        foot=d[p+'Foot']
        angle=np.rad2deg(np.arctan2(foot[:,1]-knee[:,1],knee[:,2]-foot[:,2]))
        pitch=mix(angle,113+f*10,k)
        Q=turn(0,pitch)
        # Keep the trailing toes low through the impact.
        target=np.column_stack((177*sign+np.clip(foot[:,0]-foot[0,0],-25,25),16+y+360*k+376*f,floor_z(p,Q)+4))
        leg(x,r,p,target,Q,np.array([sign*.38,-1,0]))
        b,e,w=[ids[p+n] for n in ('Thigh','Calf','Foot')]
        kneeZ=np.maximum(137*f+96*(1-f),z-403)
        kpos=np.column_stack((sign*(128.+knee[:,0]*sign*.08),
             x[:,b,1]+np.sqrt(np.maximum(0,405**2-(z-kneeZ)**2))*ease(f/.15),kneeZ))
        target[:,1]=kpos[:,1]+np.sqrt(np.maximum(0,361**2-(kpos[:,2]-target[:,2])**2))
        w0=ease(k/.66)
        x[:,e]=mix(x[:,e],kpos,w0[:,None])
        x[:,w]=mix(x[:,w],target,w0[:,None])
        # Blend directions without shortening the thigh through the transition to the knees.
        axis=x[:,e]-x[:,b]
        restore=np.maximum(0,length(heads[e]-heads[b])-length(axis))*np.sin(w0*np.pi)
        x[:,e]+=unit(axis)*restore[:,None]
        r[:,b]=swing(heads[e]-heads[b],x[:,e]-x[:,b])
        r[:,e]=swing(heads[w]-heads[e],x[:,w]-x[:,e])
        transform(x,r,p+'Toe0',p+'Foot')
        a1,b1,c1=[a[p+n] for n in ('UpperArm','Forearm','Hand')]
        U=unit(b1-a1)
        V1=unit(c1-b1)
        U[:,0]=sign*np.maximum(.60,sign*U[:,0])
        V1[:,0]=sign*np.maximum(.45,sign*V1[:,0])
        U[:,2]=mix(U[:,2],-.11,f)
        V1[:,2]=mix(V1[:,2],-.22,f)
        U[:,1]=mix(np.clip(U[:,1],-.34,.06),.29,f)
        if sign>0:
            V1[:,1]=np.minimum(-.38,V1[:,1])
            V1[:,2]*=.48
        else:
            V1[:,1]=np.maximum(V1[:,1],-.4)
            V1[:,0]=mix(-.03,V1[:,0],ease((u-.09)/.25))
        l,m,H=neutral[p]
        U=unit(mix(l,unit(U),(.4+.60*q)[:,None]))
        V1=elbow_limit(U,unit(mix(m,unit(V1),(.38+.62*q)[:,None])),19,88)
        # On contact, flex in the horizontal plane, not down into the floor.
        flat=unit(U*[1.,1.,0])
        U=unit(mix(U,unit(flat-[0,0,.135]),f[:,None]))
        lateral=unit(V1*[1.,1.,0])
        V1=unit(mix(V1,unit(lateral-[0,0,.255 if sign<0 else .095]),f[:,None]))
        if sign>0:
            V1=elbow_limit(U,V1,17,54)
        else:
            U=elbow_limit(V1,U,17,88)
        D=swing(m,V1)@H
        if sign<0:
            # Lay the blade on its flat. Keep the fist indexed to the quillons.
            edge=unit(V1*[1,1,0])
            axis=np.cross([0,0,1.],edge)
            A=basis(edge,axis)@socket.T
            aligned=swing(edge,V1)@A
            D=blend(D,aligned,ease((u-.29)/.96))
            D=rotvec(edge*(-.057*f[:,None]))@blend(D,A,f)
            # Keep the twist of the orc's grasp, damp its sideways weapon feints as he sinks.
            soften=ease(t/.32)*ease((1.12-t)/.18)
            D=blend(D,rotvec(gaussian_filter1d(log(D@H.T),2.65,axis=0))@H,soften)
            V1=unit(mix(V1,gaussian_filter1d(V1,2.25,axis=0),soften[:,None]))
            # Slide the tip along the floor through the kneel while the arm folds.
            elbow=x[:,ids[p+'UpperArm']]+U*length(where[p+'Forearm']-where[p+'UpperArm'])
            shaft=V1*length(where[p+'Hand']-where[p+'Forearm'])+mv(D,anchor-where[p+'Hand']+785*socket[:,1])
            low=np.arcsin(np.clip((elbow[:,2]-3)/length(shaft),-.99,.99))
            current=np.arcsin(-shaft[:,2]/length(shaft))
            pitch=(low-current)*ease((t-.09)/.43)*ease((1.14-t)/.10)
            roll=rotvec(unit(np.cross(shaft,[0,0,-1]))*pitch[:,None])
            D=roll@D
            V1=mv(roll,V1)
            U=elbow_limit(V1,U,17,100)
        setarm(x,r,p,U,V1,D)
        if sign<0:
            # The last wide section of the blade can touch before its centreline does.
            origin=x[:,ids[p+'UpperArm']]
            socket_pos=x[:,ids[p+'Hand']]+mv(D,anchor-where[p+'Hand'])
            corners=blade['v'][blade['v'][:,1]>710]
            cloud=socket_pos[:,None]+corners@trans(D@socket)
            lowest=cloud[np.arange(len(t)),cloud[:,:,2].argmin(1)]-origin
            pitch=np.arcsin(np.clip((origin[:,2]-1)/length(lowest),-.999,.999))+np.arcsin(lowest[:,2]/length(lowest))
            pitch*=ease((t-.35)/.145)*ease((1.13-t)/.10)
            pivot=rotvec(unit(np.cross(lowest,[0,0,-1]))*pitch[:,None])
            for name in ('UpperArm','Forearm','Hand','Cuff','Elbow'):
                j=ids[p+name]
                x[:,j]=origin+mv(pivot,x[:,j]-origin)
                r[:,j]=pivot@r[:,j]
    cloth(x,r,np.zeros(len(t)))
    transform(x,r,'Scabbard','Pelvis',mv(r[:,0],[10,0,0])+np.sin(np.pi*f)[:,None]*[0,0,12],r[:,0]@turn(1,-5-k*35+36*f)@turn(0,-f*15-20*ease(t/.22)*(1-f)))
    # Suspended from the shoulders. Gravity brings the skirt around the knees.
    hem=k
    for i in range(7):
        akey=ids[f'Cape_{i}_0']
        last=akey
        for j in range(1,4):
            b=ids[f'Cape_{i}_{j}']
            g0=turn(0,mix(hem*[0,16,35,63][j],88,f))
            r[:,b]=g0
            rel=heads[b]-heads[last]
            x[:,b]=x[:,last]+mv(g0,rel)+np.column_stack(((i-3)*hem*10,hem*(1-f)*85,-hem*f*[0,0,25,130][j]+(75*ease((u-1.11)/.25)*ease((1.60-u)/.15) if j==2 else 0)+hem*(1-f)*mix(34,-12,ease((u-.29)/.25))))
            last=b
    # Carry the wool over the back and let the unsupported hem sink around the boots.
    settle=ease((u-1.54)/.49)
    for i in range(7):
        for j in range(4):
            k0=ids[f'Cape_{i}_{j}']
            drop=[30,60,107,48][j] if i in (2,3,4) else ([17,46,54,39][j] if i in (1,5) else [10,82,103,23][j])
            x[:,k0,2]-=settle*drop
