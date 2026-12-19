"""One-shot shoulder, collar and lower-garment fixtures, only in the reopened review scene."""
from study import *
from collections import Counter

sec=json.loads((work/'sections.json').read_text())
mesh=np.load(work/'surface.npz')
tri,tags=mesh['tri'],mesh['tags']
I=np.eye(3)
def rot(k,a):
    return np.array(Matrix.Rotation(radians(a),3,k))
def unit(v):
    return np.array(v)/np.linalg.norm(v)
def swing(a,b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())
def blend(a,b,t):
    return (1-t)*np.array(a)+t*np.array(b)

# Each moving section has one rigid control. Reshaping the slack cloth happens in its local frame.
class Test:
    def __init__(self):
        self.rest=rest.copy()
        self.v=rest.copy()
        self.controls={}
        self.gaps=[]
    def bone(self,name,ids,R,p,dst,points=None):
        ids=np.asarray(list(ids),int).ravel()
        t=dst-R@p
        if points is not None:self.rest[ids]=points
        self.v[ids]=self.rest[ids]@R.T+t
        self.controls[name]=(ids,R,t)
    def evaluate(self,name):
        arm=bpy.data.armatures.new(name)
        rig=bpy.data.objects.new(name,arm)
        sc.collection.objects.link(rig)
        bpy.context.view_layer.objects.active=rig
        rig.select_set(True)
        ob.vertex_groups.clear()
        ob.modifiers.clear()
        ob.data.vertices.foreach_set('co',(self.rest*.001).astype('f').ravel())
        ob.data.update()
        bpy.ops.object.mode_set(mode='EDIT')
        for label,(ids,_,_) in self.controls.items():
            b=arm.edit_bones.new(label)
            b.head=(0,0,0)
            b.tail=(0,.06,0)
            ob.vertex_groups.new(name=label).add(ids.tolist(),1.,'REPLACE')
        bpy.ops.object.mode_set(mode='OBJECT')
        for label,(_,R,t) in self.controls.items():
            m=Matrix(R).to_4x4()
            m.translation=Vector(t*.001)
            rig.pose.bones[label].matrix=m
        ob.modifiers.new(name,'ARMATURE').object=rig
        bpy.context.view_layer.update()
        me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        v=np.array([p.co*1000 for p in me.vertices])
        assert np.max(np.abs(v-self.v))<.002
        f=np.array([t.vertices[:] for t in me.loop_triangles])
        mats=[parts[t.polygon_index] for t in me.loop_triangles]
        tree=BVHTree.FromPolygons(v,f,all_triangles=True)
        cross=[(a,b) for a,b in tree.overlap(tree) if a<b and set(f[a]).isdisjoint(f[b])]
        hits=Counter('/'.join([mats[a],mats[b]]) for a,b in cross)
        staff=0
        if not pole.hide_render:
            pole_v=np.array([(pole.matrix_world@p.co)*1000 for p in pole.data.vertices])
            staff=len(tree.overlap(BVHTree.FromPolygons(pole_v,[tuple(x.vertices) for x in pole.data.loop_triangles],all_triangles=True)))
        print(name,len(cross),hits,'staff',staff,self.gaps,flush=True)
        if cross:
            examples={(mats[a],mats[b]):(a,b) for a,b in cross}
            for pair,(a,b) in list(examples.items())[:8]:
                print(*pair,*(v[f[i]].mean(0).round().astype(int) for i in [a,b]))
        return dict(body_hits=len(cross),pairs=hits,staff_hits=staff,wing_gap_mm=self.gaps)
    def wing(self,i,tilt,offset):
        sign=signs[i]
        wing=sec['wings'][1-i]
        r=rot('Y',-tilt*sign[0])
        pivot=sign*[145,0,1438]
        end=pivot+sign*offset
        w=tri[np.isin(tri[:,0],wing)]
        group=np.r_[sec['arms']:sec['armEnd'],sum(sec['armholes'],[])]
        cloth=tri[np.isin(tri,group).any(1)]
        tree=BVHTree.FromPolygons(self.v,cloth,all_triangles=True)
        shape=(rest[wing]-pivot)@r.T+end
        # Seat along the local shoulder normal. Check every triangle on the underside.
        axis=unit([(-.56 if tilt>30 else .20 if tilt else .42)*sign[0],.35 if tilt else 0,1])
        for shift in range(108,-90,-1):
            self.v[wing]=shape+axis*shift
            if tree.overlap(BVHTree.FromPolygons(self.v,w,all_triangles=True)):break
        self.bone('wing'+str(i),wing,r,pivot,end+axis*(shift+1.5))
        self.gaps.append(round(min(tree.find_nearest(self.v[k])[3] for k in wing),3))

def arm(test,i,mode):
    sign=signs[i]
    S=np.diag(sign)
    offset=(sec['armEnd']-sec['arms'])//2
    rings=[np.array(r)+i*offset for r in sec['sleeve']]
    wrist=np.array([277,-60,915])
    elbow=np.array([236,12,1133])
    frame=swing(h,wrist-elbow)@basis
    raised=mode in ('cast','high')
    if mode=='carry':
        elbow=np.array([250,8,1122])
        direction=unit([.19,-1,0])
        down=np.array([0,0,-1])
        frame=np.array([down,np.cross(direction,down),direction]).T
        grip=np.array([309,-313,1050])
        wrist=grip-frame@np.array([0,-13.8-15.06*scale,94*scale])
        pole.location=Vector(grip*sign/1000)
        pole.rotation_mode='XYZ'
        pole.rotation_euler=(0,0,0)
        pole.hide_render=False
    elif raised:
        elbow,wrist=map(np.array,([(363,-114,1448),(303,-232,1637)] if mode=='cast'
                                  else [(318,-112,1526),(252,-213,1733)]))
        forward=unit(wrist-elbow)
        across=unit(np.cross([0,1,0],forward))
        frame=np.array([across,np.cross(forward,across),forward]).T
    # Shape the bag between the armhole and the top lip of the bracer.
    if raised:
        for j,k in enumerate(sec["armholes"][i]):
            rise=np.interp(j,[0,3,5,7,9,11,13],[25,29,46,53,46,29,25])
            test.bone(f"{i}_yoke{j}",[k],I,rest[k],rest[k]+sign*[5,-3,rise])
    cuff=wrist-frame[:,2]*99
    if raised:
        guide=[[181,0,1350],[207,-3,1355],[236,-16,1373],[268,-39,1397]]
        if mode=='high':
            guide=[[181,0,1350],[207,-3,1355],[236,-16,1373],[268,-39,1418]]
        mid=blend(guide[-1],elbow,.54)
    else:
        guide=[[178,1,1355],[194,3,1333],[209,7,1300],[224,11,1254]]
        mid=blend(guide[-1],elbow,.58)
    guide=np.array(guide+[mid,elbow,blend(elbow,cuff,.33),blend(elbow,cuff,.63),blend(elbow,cuff,.84),cuff])
    for j,row in enumerate(rings[:9]):
        v=rest[row]*sign
        center=v.mean(0)
        # Plane of the ring and major axes. The bag can rotate independently of palm roll.
        ax=unit(v[0]-v[8])
        ay=unit(v[4]-v[12])
        along=unit(np.cross(ay,ax))
        old=np.array([np.cross(ax,along),ax,along]).T
        if j<3 and not raised:direction=along
        elif j==0:direction=unit([1,0,.05] if raised else [1,0,-.8])
        else:direction=unit(guide[j+1]-guide[j-1])
        if j>=3 and j<8:direction=unit(guide[j+2]-guide[j-2])
        tangent=unit(np.cross(direction,[0,1,0]))
        if mode=='carry':tangent=unit(blend(tangent,[1,0,0],np.clip((j-2)/4,0,1)))
        tangent=unit(tangent-direction*np.dot(direction,tangent))
        axis=np.cross(tangent,direction)
        skin=np.array([axis,tangent,direction]).T
        delta=Matrix(skin.T@frame).to_quaternion()
        twist=2*np.arctan2(delta.z,delta.w)
        if twist>pi:twist-=tau
        if twist<-pi:twist+=tau
        skin=skin@rot('Z',np.degrees(twist)*np.clip((j-3)/5,0,1))
        if j==8:skin=frame
        R=skin@old.T
        shrink=([1,.96,.96,.94,.9,.82,.87,.94,.87] if not raised else
                [.91,.88,.86,.89,.86,.81,.82,.87,.81])[j]
        shape=center+(v-center)*shrink
        test.bone(f'{i}_bag{j}',row,S@R@S,center*sign,guide[j]*sign,shape*sign)
    ids=np.arange(rings[9][0],sec['arms']+(i+1)*offset)
    points=np.load(work/'closed.npy')[ids] if mode=='carry' else rest[ids]
    test.bone(f'{i}_cuff',ids,S@frame@basis.T@S,np.array(base)*sign,wrist*sign,points)
    test.wing(i,{'hang':0,'carry':0,'cast':22,'high':40}[mode],[19 if mode=="cast" else 0,10 if raised else 0,0])

def neck(test,yaw,pitch):
    lean=max(0,-pitch/35)
    pivot=np.array([0,-21+lean*19,1537])
    rise=abs(pitch)*(.85-.42*lean)+abs(yaw)*(.22+.39*max(0,1-abs(pitch)/30))
    def move(name,ids,t):
        test.bone(name,ids,rot('Z',t*yaw)@rot('X',t*pitch),pivot,pivot+t*(rot('Z',lean*t*yaw)@[0,-.72*abs(pitch),rise]))
    move('head',range(sec['head']),1.)
    for j,row in enumerate(sec['neck']):
        move(f'neck{j}',row,(2-j)/3)
    # The collar is anchored at the necklace. Only the neck moves above this line.

def legs(test,name):
    pose={'lift':[(-45,-8),(0,0)],'stride':[(-29,-18),(23,34)],
          'kneel':[(-12,103),(-12,103)],'standing':[(0,0),(0,0)]}[name]
    ids=np.arange(sec['legStart']+3,sec['legEnd'])
    for side,(a,b) in enumerate(pose):
        sign=signs[side][0]
        limb=ids[rest[ids,0]*sign>0]
        hip=np.array([76*sign,0,894])
        knee=np.array([108*sign,0,483])
        A,B=rot('X',a),rot('X',b)
        joint=hip+A@(knee-hip)
        for k,r in enumerate([*sec['leg'],range(sec['leg'][-1][-1]+1,limb.size+sec['leg'][0][0])]):
            row=limb[np.array(list(r))-sec['leg'][0][0]]
            z=rest[row].mean(0)[2]
            t=np.clip((570-z)/160,0,1)
            roll=rot('X',a*(1-t)+b*t)
            dst=joint.copy()
            if name=='standing':dst[0]-=sign*61*np.clip((825-z)/662,0,1)
            bent=rest[row].copy()
            if name=='kneel' and 1<=k<=4:
                # The back of the knee bunches under compression. Route the rings around the patella.
                theta=[0,-6,25,62,95][k]
                roll=rot('X',theta)
                c=bent.mean(0)
                bent[:,1]=(bent[:,1]-c[1])*[0,.82,.69,.66,.74][k]
                bent[:,2]=(bent[:,2]-c[2])*.48
                knee_axis=np.array([knee[0],0,0])
                dst=joint+[0,*[(0,0),(-8,94),(-31,43),(-4,-5),(76,7)][k]]
                test.bone(f'{side}_leg{k}',row,roll,knee_axis,dst,bent)
            else:
                test.bone(f'{side}_leg{k}',row,roll,knee,dst)
    for k,(outer,inner) in enumerate(zip(sec['outer'],sec['inner'])):
        row=outer+inner+sec['bands'][0][k]+sec['bands'][1][k]
        x,y,z=rest[row].T
        u=np.clip((1128-z)/1050,0,1)
        if name=='standing':
            p=np.stack([x*(1-.226*u),y,z-17*u**2],1)
        elif name=='kneel':
            f=[0,0,28,90,90,70,50][k]
            b=[0,0,60,345,440,475,525][k]
            w=np.clip(y/230+.5,0,1)
            floor=402
            p=np.stack([x*(1+.07*u),y-f*(1-w)+b*w,
                        np.interp(z,[0,185,238,415,620,1130],[floor,floor+21,458,534,660,1130])],1)
        else:
            f=[0,0,155,314,346,367,399][k] if name=='lift' else [0,0,75,180,220,261,274][k]
            b=0 if name=='lift' else [0,0,80,182,242,325,368][k]
            w=np.clip(y/205+.5,0,1)
            # Tilt the slit onto the leading thigh, keeping each facing a single continuous strip.
            p=np.stack([x*(1-.08*u),y-f*(1-w)+b*w,z+f*.23*(1-w)*u],1)
        centre=rest[row].mean(0)
        dst=p.mean(0)
        test.bone('skirt'+str(k),row,I,centre,dst,p+centre-dst)

def trials():
    report={}
    angles=[0,180,90,35]
    def shot(name,a,centre,span,res,width):
        if 'check' not in args:view(name,a,centre,span,res//2 if preview else res,width//2 if preview else width)
    for name in ['hang','carry','cast','high']:
        if {'neck','legs'}&set(args) or 'check' in args and name!='high':continue
        pole.hide_render=True
        test=Test()
        arm(test,0,name if name in ('cast','high') else 'hang')
        arm(test,1,'hang' if name=='hang' else 'high' if name=='high' else 'carry')
        report[name]=test.evaluate(name)
        for j,a in enumerate(angles):
            shot(name+str(j),a,(0,-.045,1.31 if name!='high' else 1.476),1.22,684,684)
    pole.hide_render=True
    for yaw,pitch in [(-60,0),(60,0),(0,-35),(0,35),(60,-35),(60,35),(-60,-35),(-60,35)]:
        if {'arms','legs','check'}&set(args) and 'neck' not in args:continue
        test=Test()
        neck(test,yaw,pitch)
        name=f'n{yaw}_{pitch}'
        report[name]=test.evaluate(name)
        for j,a in enumerate([0,-90 if yaw<0 else 90]):
            shot(name+'_'+str(j),a,(0,0,1.545),.434,504,504)
    if not {'arms','neck'}&set(args):
        for name in ['lift','stride','kneel','standing']:
            if 'check' in args and name in ('standing','stride'):continue
            test=Test()
            legs(test,name)
            if name=='standing':
                arm(test,0,'hang')
                arm(test,1,'carry')
            report[name]=test.evaluate(name)
            if name=='standing':
                np.save(work/'standing.npy',test.v)
                for j,a in enumerate([0,-45,-90,-135,180]):
                    shot('standing'+str(j),a,(0,0,.9),1.90,828,540)
            else:
                floor=test.v[sec['legStart']:sec['legEnd'],2].min()
                report[name].update(foot_min_mm=round(float(floor),2))
                for j,a in enumerate([0,90,155,90]):
                    centre=(0,.212,.816) if name=='kneel' else (0,-.08 if name=='lift' else 0,.58)
                    shot(name+('_cut' if j==3 else str(j)),a,centre,1.42,640,640)
    (work/'trial.json').write_text(json.dumps(report,indent=2))
