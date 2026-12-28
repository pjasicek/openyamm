from stage import *
s=Stage()
def angle(a,b):return np.rad2deg(np.arccos(np.clip(un(a)@un(b),-1,1)))
with (A/'timing.txt').open('w') as f:
    def note(*a):print(*a,file=f)
    s.load('Attack')
    v=s.props['ForearmBlade'][0]
    tip,butt=v[v[:,1].argmin()],v[v[:,1].argmax()]
    for t in sorted([*s.t,.543]):
        def blade(t):
            M=sample(s,t)('ForearmBlade')
            return ((np.array([tip,butt])@M[:3,:3].T)+M[:3,3])@C.T
        a,b=blade(t);vel=(blade(t+.003)[0]-blade(t-.003)[0])/.006
        edge=-C@sample(s,t)('ForearmBlade')[:3,0]
        note(f'{t:.5f} tip X/Fwd/Z',np.round(a*[1,-1,1],4),'off',round(angle(a-b,[0,-1,0]),2),'edge to velocity',round(angle(vel,edge),2) if np.linalg.norm(vel)>1e-9 else 'still','speed',round(np.linalg.norm(vel),3))
    for k in ['B_Pelvis','B_Spine1','B_R_UpperArm','ForearmBlade']:
        M=Rotation.from_matrix(s.B[k][:,:3,:3])
        speed=np.degrees((M[:-1].inv()*M[1:]).magnitude())/np.diff(s.t)
        j=speed.argmax()+1
        note(k,'peak',round(float(speed.max()),3),'frame',j,'at',round(float(s.t[j]),5))
    face=s.own=='B_Head'
    for k in ['Attack','Cast']:
        s.load(k)
        across=un(s.B['B_L_UpperArm'][:,:3,3]-s.B['B_R_UpperArm'][:,:3,3])
        for side,sign in [('R',-1),('L',1)]:
            axis=s.B['B_'+side+'_Forearm'][:,:3,3]-s.B['B_'+side+'_UpperArm'][:,:3,3]
            margin=sign*(axis*across).sum(1)*1000
            note(k,side,'elbow outward relative to shoulder line mm',round(float(margin.min()),2),'frame',margin.argmin())
        M=sample(s,.543 if k=='Attack' else .43)
        note(k,'joint positions at event')
        for n in ('B_R_Hand','B_L_Hand','B_R_Forearm','B_L_Forearm','B_R_UpperArm','B_L_UpperArm','B_Head'):
            note(n,np.round(C@M(n)[:3,3],4))
    stand=s.load('Standing').pose(0)
    v=s.prop('LeafShield',0)
    _,faces,_,labels=s.props['LeafShield']
    grip=Tree(v,faces[(labels[faces]=='Grip').all(1)])
    for label in ['Hand']+['Finger'+str(j) for j in range(1,6)]:
        hand=stand[np.char.startswith(s.own,'B_L_'+label)]
        gap=grip.signed(hand)*1000
        note(label,'left min signed vertex to grip mm',round(float(gap.min()),2))
    for k in s.clips:
        s.load(k)
        first,last=s.pose(0),s.pose(-1)
        if k=='Death':corpse=last
        note(k,'seam mm',round(np.linalg.norm(first-last,axis=1).max()*1000,3),'vs stand mm',round(np.linalg.norm(first-stand,axis=1).max()*1000,3),round(np.linalg.norm(last-stand,axis=1).max()*1000,3))
        for side in 'LR':
            hand=s.B['B_'+side+'_Hand']
            fore=s.B['B_'+side+'_Forearm']
            limb=hand[:,:3,3]-fore[:,:3,3]
            direction=-hand[:,:3,0]
            m=max(angle(x,y) for x,y in zip(limb,direction))
            rot=Rotation.from_matrix(hand[:,:3,:3])
            note(side,'wrist bend',round(m,3),'hand step deg',round(np.degrees((rot[:-1].inv()*rot[1:]).magnitude()).max(),3))
        if k=='Death':
            for n in np.unique(s.labels):
                note(n,'end floor mm',round(last[s.labels==n,2].min()*1000,2))
    note('Death to Dead seam mm',np.linalg.norm(s.load('Dead').pose(0)-corpse,axis=1).max()*1000)
with (A/'revision.txt').open('w') as f:
    s.load('Standing')
    H=stand[:,2].max()
    w=stand[s.labels=='Waist',2]
    note('waist centre and top, %',np.round([w.mean()/H*100,w.max()/H*100],3))
    note('knees, %',*[round(s.point('B_'+side+'_Calf',0)[2]/H*100,3) for side in 'LR'])
    from scipy.spatial.distance import pdist
    for name in ['Standing','Walk2','Attack','Death']:
        s.load(name)
        v=s.props['LeafShield'][0]
        M=np.stack([s.prop('LeafShield',i) for i in range(len(s.t))])
        z=M[:,:,2]
        if name=='Standing':
            span=pdist(np.unique(M[0],axis=0)).max()
            note('span m and %',span,100*span/H)
            note('standing top and bottom xyz',M[0,z[0].argmax()].round(4),M[0,z[0].argmin()].round(4))
        note(name,'base min and max, top min and max',np.round([z.min(),z.min(1).max(),z.max(1).min(),z.max()],4))
    s.load('Standing')
    for j in [0,6,12,45,78,84,90]:
        hand=s.point('B_R_Hand',j)
        elbow=s.point('B_R_Forearm',j)
        tip=s.point('BladeTip',j)
        point=tip-elbow
        front=np.degrees(np.arctan2(-point[0],-point[2]))
        note('Standing',j,'elbow to blade angle front / 3D',round(front,2),round(angle(point,[0,0,-1]),2),
             'tip mm',(tip*1000).round(2),'knee mm',(s.point('B_R_Calf',j)*1000).round(2))
    s.load('Attack')
    soles={}
    for side in 'RL':
        mask=np.isin(s.own,['B_'+side+'_Foot','B_'+side+'_Toe0'])
        soles[side]=np.stack([s.pose(i)[mask] for i in range(len(s.t))])*1000
    for i in range(19,29):
        note('Attack',i,'lowest R and L mm',*[round(sole[i,:,2].min(),3) for sole in soles.values()])
    for side,first,last in [('R',14,22),('L',22,28)]:
        row=soles[side][first:last+1]
        assert np.all((row[:,:,2].min(1) >= 0) & (row[:,:,2].min(1) < 1)), (side, first, last)
        note(side,'plant',first,last,'sole height mm',row[:,:,2].min(1).round(3),
             'travel of lowest vertex mm',np.ptp(row[:,row[0,:,2].argmin()],axis=0).round(3))
    # Include the transfer between the authored keys using the GLB's local interpolation.
    feet=[np.isin(s.own,['B_'+k+'_Foot','B_'+k+'_Toe0']) for k in 'RL']
    joints=np.unique(s.j[feet[0]|feet[1]])
    heights=[]
    for t in np.linspace(s.t[21],s.t[25],33):
        at=sample(s,t)
        matrices=s.M[21].copy()
        for j in joints:
            matrices[j]=at(s.names[j])@s.ib[j]
        body=s.pose(21,matrices)
        heights.append(min(body[foot,2].min() for foot in feet)*1000)
    note('Attack f21-25 lowest foot, 240 Hz, mm',np.round([min(heights),max(heights)],4))
    assert np.isfinite(heights).all()
    ref=np.loadtxt(P/'scripts/strike.txt')
    v=s.props['ForearmBlade'][0]
    end=v[np.isclose(v[:,1],v[:,1].min())]
    point=end[end[:,0].argmax()].copy()
    point[0]=0
    tip=np.stack([C@(m[:3,:3]@point+m[:3,3]) for m in s.B['ForearmBlade']])
    error=1000*np.linalg.norm(tip-ref,axis=1)
    note('tip centre deviation at 30 Hz, mm',error.max(),'frame',error.argmax())
    assert len(error)==29 and error.max()<.01
    for side in 'LR':
        leg=np.char.startswith(s.own,'B_'+side+'_Calf')|np.char.startswith(s.own,'B_'+side+'_Thigh')
        knee=s.point('B_'+side+'_Calf',19)
        note(side,'knee joint f19 mm',np.round(knee*1000,3),'lowest thigh/shin mm',round(s.pose(19)[leg,2].min()*1000,3))
    s.load('Death')
    from contact import gap,topo
    v,floor_faces,_=s.scene(39,keep=['LeafShield'])
    panel=topo(floor_faces,np.r_[s.labels=='Loin',np.zeros(len(v)-len(s.labels),bool)])
    leaf=topo(floor_faces,np.arange(len(v))>=len(s.labels))
    distance,crossings=gap(v,panel,leaf,{})
    note('Death end cloth to shield mm',round(float(distance),3),'crossings',crossings)
    assert not crossings
    for k,i in [('Fidget',42),('Hit',7),('Death',39)]:
        s.load(k)
        for n in ('B_Pelvis','B_R_Foot','B_Head','B_R_Finger32'):
            j=s.names.index(n)
            m=s.B[n]
            par=s.B['B_R_Finger31'] if n=='B_R_Finger32' else None
            if par is not None:m=np.linalg.inv(par)@m
            delta=Rotation.from_matrix(m[i,:3,:3]@m[0,:3,:3].T)
            note(k,n,'displacement mm',np.round((s.point(n,i)-s.point(n,0))*1000,1),'rotation deg',round(np.degrees(delta.magnitude()),2))
# Slice the animated skin at the elbow and along the forearm. The elbow plane bisects the bend.
def widths(v, joints, arm_edges):
    shoulder, elbow, hand = joints
    lower = un(hand - elbow)
    hinge = un(lower + un(elbow - shoulder))
    values = []
    a, b = v[arm_edges].transpose(1, 0, 2)
    for t in (0, .15, .30, .45, .60, .75, .90):
        centre = elbow + t * (hand - elbow)
        normal = hinge if t == 0 else lower
        x = (a - centre) @ normal
        y = (b - centre) @ normal
        hit = (x > 0) != (y > 0)
        ring = a[hit] + (b[hit] - a[hit]) * (x[hit] / (x[hit] - y[hit]))[:,None] - centre
        ring = ring[np.linalg.norm(ring, axis=1) < .078]
        assert len(ring) >= 5
        u = un(np.cross(normal, np.eye(3)[np.argmin(abs(normal))]))
        q = np.arange(180) * np.pi / 180
        across = u[:,None] * np.cos(q) + np.cross(normal, u)[:,None] * np.sin(q)
        values.append(np.ptp(ring @ across, axis=0).min())
    return np.array(values)

with (A/'widths.txt').open('w') as f:
    note('Minimum skin width relative to bind, 1 degree calipers. Sections at 0/15/30/45/60/75/90% elbow to wrist.')
    for side in 'LR':
        prefix = 'B_' + side + '_'
        joints = [prefix + n for n in ('UpperArm','Forearm','Hand')]
        skin = (s.labels == 'Skin') & np.char.startswith(s.own, prefix)
        arm_edges = edges(s.f[skin[s.f].all(1)])
        rest = widths(s.v[:,:3] @ C.T, [C @ np.linalg.inv(s.ib[s.names.index(n)])[:3,3] for n in joints], arm_edges)
        note(side, 'bind mm', (1000*rest).round(2))
        for clip in s.clips:
            s.load(clip)
            ratios = np.array([widths(s.pose(i), [s.point(n,i) for n in joints], arm_edges) for i in range(len(s.t))]) / rest
            note(side,clip,'min %', (100*ratios.min(0)).round(2), 'at frames',ratios.argmin(0))
            assert ratios.min() >= .80, (side, clip, ratios.min())
