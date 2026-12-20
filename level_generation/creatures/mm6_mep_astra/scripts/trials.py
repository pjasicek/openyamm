"""Disposable section controls. Positions in mm. Only the neutral surface is saved to Blender."""
from gate import *
from scipy.spatial.transform import Rotation
sys.path.append(str(P.parent/'mm6_pmn2_astra/scripts'))
from grip import targets
rest=v*1000
half=(len(v)-sec['arms'])//2
basis=np.array(sec['basis'])
wrist=np.array(sec['wrist'])
paths=json.loads((work/'rings.json').read_text())
staff=np.load(work/'mep_staff.npz')
right=np.array([-1,1,1])
def grip():
    local=(rest*right-wrist)@basis
    p=local.copy()
    radius=11.74
    for ring,c,dst,r in targets(local,paths[5:],radius):
        p[ring]=(local[ring]-c)@r.T+dst
    web=np.unique(np.array([r[0] for r in paths[6:]]))
    p[web,2]-=6
    p[web,1]+=.22
    for j,row in enumerate(paths[5]):p[row,1]+=2.05*(j/9)**2
    palm=np.arange(sec['hand']+half,len(v))
    digit=np.array([k for path in paths[5:] for row in path for k in row])
    palm=palm[~np.isin(palm,digit)]
    p[palm,1]-=.32*np.clip((p[palm,2]-40)/40,0,1)
    centre=[0,-radius-15.06,94]
    # The right-hand frame is reflected, so this maps local +Z along the index end of the shaft.
    wood=staff['v'][:,[2,1,0]]*[-1000,1000,-1000]+centre
    return (p@basis.T+wrist)*right,(wood@basis.T+wrist)*right

def shoulders(raised):
    p=rest.copy()
    pivot=np.array([165,0,1336])
    rot=Rotation.from_rotvec(np.radians([-60,-86,-14] if raised else [0,25,0]))
    def pose(q,f):
        r=Rotation.from_rotvec(f*rot.as_rotvec())
        return r.apply(q-pivot)+pivot+np.array([55,-4,20] if raised else [49,1,0])*f
    for side in range(2):
        s=right if side else np.ones(3)
        idx=sec['arms']+side*half+np.arange(half)
        p[idx]=pose(rest[idx]*s,1)*s
        for j,row in enumerate(sec['loops'][:4]):
            k=np.array(row)+side*half
            p[k]=pose(rest[k]*s,[.23,.54,.79,.96][j])*s
    return p

def look(yaw,pitch):
    p=rest.copy()
    pivot=np.array([0,-13,1493])
    def move(q,f):
        rot=Rotation.from_euler('ZX',[yaw*f,pitch*f],degrees=True)
        return rot.apply(q-pivot)+pivot+[0,0,(.72*abs(pitch)+abs(yaw)*.12)*f]
    p[:sec['head']]=move(p[:sec['head']],1.)
    # Secondary drape tests. Return hanging fabric and locks toward gravity below their roots.
    turn=Rotation.from_euler('Z',yaw,degrees=True)
    for part,root,sign in [('Beard',1491,-1),('Tail',1554,1)]:

        idx=np.unique(t[tags==part])
        idx=idx[rest[idx,2]<root]
        d=root-rest[idx,2]
        c=np.array([0,sign*83,root])
        r=Rotation.from_euler('x',pitch,degrees=True)
        a=rest[idx]-c
        w=np.clip(d/(65 if sign<0 else 41),0,1)
        offset=a-r.apply(a)
        offset*=w[:,None]
        if sign==-1:
            theta=-17-abs(yaw)*.26-max(pitch,0)*.30
            arc=Rotation.from_euler('x',theta,degrees=True)
            offset=(arc.apply(a)-r.apply(a))*np.clip(d/48,0,1)[:,None]
        else:
            if pitch>0:
                offset*=np.clip((d-55)/39,0,1)[:,None]
                offset[:,1]+=np.clip((d-45)/35,0,1)*51
                offset[:,2]-=np.clip((d-50)/82,0,1)*26
            else:
                offset[:,1]+=np.clip(d/60,0,1)*(13-pitch)
                offset[:,2]+=np.clip((d-84)/54,0,1)*abs(yaw)*.24
        p[idx]+=turn.apply(offset)
    for j,row in enumerate(sec['neck'][:3]):
        p[row]=move(rest[row],[.935,.63,.32][j])
    return p

def tests():
    q,wood=grip()
    shapes={'grip':q,'down':shoulders(False),'lift':shoulders(True)}
    for yaw in (-60,0,60):
        for pitch in (-35,0,35):
            if yaw or pitch:shapes[f'look{yaw}_{pitch}']=look(yaw,pitch)
    for i,angles in enumerate(stance):
        shapes[f'body{i}']=place(v,sec,angles)*1000
    np.savez(work/'trials.npz',staff=wood,**shapes)
    return shapes,wood
def hands(shapes,wood):
    rows=[]
    for side in range(2):
        s=right if side else np.ones(3)
        mask=np.isin(tags,['Hand','Nail','Arm'])&(v[t[:,0],0]*s[0]>0)
        x,y,z=basis.T*s
        at=(wrist+basis[:,2]*79)*s
        imgs=[]
        for d in [-y,y,-x+.22*y]:
            cam=camera(312,465,at*.001,.238,direction=d,up=-z)
            imgs.append(bg(picture((312,465),cam,sel=mask)))
        rows.append((('Right' if side else 'Left')+'     /     palm, back, thumb side',imgs))
    plate(rows,out/'hands.png')
    q=np.vstack((shapes['grip'],wood))*.001
    tri=np.vstack((t[mask],staff['tri']+len(v)))
    grip_at=(wrist+basis@[0,-26.8,94])*right
    imgs=[]
    for d in [-y,-y+.91*z,-x-.26*y+.18*z,y]:
        cam=camera(340,380,grip_at*.001,.198,direction=d,up=-z)
        imgs.append(bg(render(q,tri,(340,380),cam,np.r_[tone[mask],np.full(len(staff['tri']),.60)])))
    plate([('Right fist    /    palm, over fingers, down shaft, back    /    mm6_mep_staff at source scale',imgs)],out/'grip.png')
    imgs=[]
    for yaw,pitch in [(0,18),(105,14),(180,6)]:
        cam=camera(414,308,(.164,-.064,.086),.275,yaw,pitch)
        imgs.append(bg(picture((414,308),cam)))
    plate([('Toe pads, instep straps and rear heel',imgs)],out/'sandals.png')
def movement(shapes):
    rows=[]
    for pose in ['down','lift']:
        imgs=[]
        for yaw in [0,180,73]:
            lift=pose=='lift'
            at=(0,-.116,1.426) if lift else (0,-.025,1.21)
            cam=camera(450,564,at,1.52 if lift else 1.14,yaw,5)
            imgs.append(bg(picture((450,564),cam,shapes[pose]/1000)))
        rows.append(('Shoulders    /    '+pose+'    /    front, back and profile',imgs))
    plate(rows,out/'shoulders.png')
    for yaw in [10,188]:
        rows=[]
        for pitch in [-35,0,35]:
            imgs=[]
            for angle in [-60,0,60]:
                key=f'look{angle}_{pitch}'
                q=shapes[key] if key in shapes else rest
                cam=camera(380,376,(0,0,1.521),.569,yaw,4)
                imgs.append(bg(picture((380,376),cam,q/1000)))
            rows.append((f'Pitch {pitch:+d}°    /    yaw −60°, 0°, +60°',imgs))
        plate(rows,out/('neck_front.png' if yaw==10 else 'neck_back.png'))
def comparisons():
    bodies=[]
    for name in ['pman','mep','pmn2']:
        if name=='mep':
            bodies.append((v,t,clay_tone,n,[0,-.092,1.574]))
            continue
        data=np.load(work/(name+'.npz'))
        q,tri=data['v'],data['tri']
        # The installed sources split vertices at UV cuts. Share normals across coincident positions for clay.
        _,ix,remap=np.unique(np.round(q,6),axis=0,return_index=True,return_inverse=True)
        q=q[ix]
        tri=remap.ravel()[tri]
        centre=[-.008,-.078,1.471] if name=='pman' else [.01,-.143,1.682]
        bodies.append((q,tri,1.,None,centre))
    scales=[]
    for i,(q,tri,col,no,centre) in enumerate(bodies):
        w=[370,635,551][i]
        cam=camera(w,936,([0,0,.92] if i!=2 else [-.08,0,.92]),1.935)
        scales.append(bg(render(q,tri,(w,936),cam,col,no)))
    plate([('MM6     /     Pman standing                     Mep A-pose                                      Pmn2 standing     /     483.72 pixels per metre',scales)],out/'lineup.png')
    for dist,pitch,label in [(2,0,'2m'),(1,0,'1m'),(1,35,'35deg')]:
        rows=[]
        for yaw in ([0,27] if not pitch else [0,-25]):
            imgs=[]
            for q,tri,col,no,centre in bodies:
                cam=camera(438,498,np.array(centre)-[0,0,.046],.44,yaw,pitch,dist)
                imgs.append(bg(render(q,tri,(438,498),cam,col,no)))
            rows.append((f'Pman     /     Mep     /     Pmn2           {dist} m perspective     ·     pitch {pitch}°     ·     yaw {yaw}°     ·     same scale',imgs))
        plate(rows,out/f'heads_{label}.png')
if __name__=='__main__':
    shapes,wood=tests()
    if 'detail' not in sys.argv:
        hands(shapes,wood)
        movement(shapes)
        comparisons()
