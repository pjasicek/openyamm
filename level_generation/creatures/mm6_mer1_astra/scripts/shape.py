"""Blender construction in millimetres. Each profile is a closed skin and a weight field."""
import bpy, bmesh, sys, json
from pathlib import Path
import numpy as np
from math import sin,cos,pi,exp,sqrt

P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
parts=[]
cages={}
bones={}
def bone(k,p,b=None):
    bones[k]=(list(map(float,p)),b)
def mix(a,b,f):
    f=np.clip(f,0,1)
    return {a:1-f,b:f}
def ring(n,z,rx,ry,y=0,x=0):
    return np.array([[x+rx*sin(a),y-ry*cos(a),z] for a in 2*pi*np.arange(n)/n])
def oval(n,rows,x=0):
    return [ring(n,*row,x=x) for row in rows]
panels={}
def loft(name,col,rings,w,paint=None):
    v=np.array(rings,dtype=float)
    m,n=v.shape[:2]
    faces=[]; colors=[]
    for i in range(m-1):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n
            faces.append([a,b,b+n,a+n])
            colors.append(paint.get(j if name=="Mouth" else i,col) if paint else col)
    if name=='Doublet' or name.endswith('Sleeve'):
        panels[name]=(v,w)
        return
    cages[name]=(v.reshape(-1,3).tolist(),faces+[list(range(n)),list(range((m-1)*n,m*n))])
    for off in [0,(m-1)*n]:
        a=0;b=n-1
        while b-a>=2:
            faces.append([off+a,off+a+1,off+b]);colors.append(col)
            a+=1
            if b-a>=2:
                faces.append([off+a,off+b-1,off+b]); colors.append(col)
                b-=1
    if name in ('Purse','Latch','Stud','Flap','Tab-1','Tab1'):w='Satchel'
    if name in ('Buckle','Tail'):w='BeltEnd'
    surface(name,v,faces,colors,n,w)
def surface(name,v,faces,colors,n,w):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata((v.reshape(-1,3)*.001).tolist(),[],faces)
    palette=list(dict.fromkeys(colors))
    for k in palette: mesh.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
    for face,cl in zip(mesh.polygons,colors): face.material_index=palette.index(cl)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='SHORT_EDGE')
    bm.to_mesh(mesh);bm.free()
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    weights=[]
    for a,p in enumerate(v.reshape(-1,3)):
        d=w(a//n,a%n,p) if callable(w) else w
        if isinstance(d,str): d={d:1}
        d={k:float(q) for k,q in d.items() if q>1e-6}
        assert len(d)<=4 and abs(sum(d.values())-1)<.0001,d
        weights.append(d)
        for k,q in d.items():
            (obj.vertex_groups.get(k) or obj.vertex_groups.new(name=k)).add([a],q,'REPLACE')
    for f in mesh.polygons: f.use_smooth=True
    parts.append((name,v.reshape(-1,3).tolist(),[list(f.vertices) for f in mesh.polygons],
                  [palette[f.material_index] for f in mesh.polygons],weights))
def coat():
    # Rectangular openings in the bodice, with each 14-edge boundary re-cut to the armscye.
    r,torso=panels['Doublet']
    rim=[(12,0),(12,1),(12,2),(11,2),(10,2),(9,2),(9,1),(9,0),(9,-1),
         (9,-2),(10,-2),(11,-2),(12,-2),(12,-1)]
    faces=[];colors=[]
    for i in range(15):
        for j in range(28):
            if 9<=i<12 and 5<=j%14<9:continue
            a=i*28+j;b=i*28+(j+1)%28
            faces.append([a,b,b+28,a+28]);colors.append('Tunic')
    caps=[list(range(28)),list(range(420,448))]
    for s,c,b in [(-1,21,'R_'),(1,7,'L_')]:
        for k,(i,j) in enumerate(rim):
            co=cos(k*pi/7);si=sin(k*pi/7)
            r[i,c+j]=(s*(204+13*co+29*co**2),-17+s*122*si,1306+100*co)
    v=[];weights=[]
    for i,row in enumerate(r):
        for j,p in enumerate(row):
            if 9<i<12 and 5<j%14<9:continue
            v.append(p)
            wt=torso(i,j,p)
            if 9<=i<=13 and 5<=j%14<=9:
                wt=mix('Spine2',('R_' if j>14 else 'L_')+'Clavicle',.34 if i==13 else .72)
            weights.append(wt)
    used=np.unique(np.concatenate(faces))
    assert len(used)==len(v)
    def remap(a):return np.searchsorted(used,a).tolist()
    faces=remap(faces)
    caps=remap(caps)
    for s,c,b in [(-1,21,'R_'),(1,7,'L_')]:
        edge=remap([28*i+c+j for i,j in rim])
        sleeve,sw=panels[b+'Sleeve']
        for i in range(1,len(sleeve)):
            cur=list(range(len(v),len(v)+14))
            for k in range(14):
                j=(k+(3 if s>0 else 10))%14
                t=k*pi/7;co=cos(t);si=sin(t)
                if i<=5:
                    # Raised binding rolls over the ridge and narrows in the armpit.
                    x,depth,z,h=[(210,123,1303,101),(214,128,1302,105),(232,126,1297,99),
                                  (249,120,1289,93),(251,111,1284,89)][i-1]
                    p=[s*(x+(12+4*i)*co+(27-i*2)*co**2),-17+s*depth*si,z+h*co]
                    # Give the binding one transform across the roll. Bend in the first two wool rows.
                    wt={'Spine2':.22,b+'Clavicle':.64,b+'UpperArm':.14}
                    weights[edge[k]]=wt
                else:
                    p=sleeve[i,j];wt=sw(i,j,p)
                v.append(p);weights.append(wt)
                q=(k+1)%14
                faces.append([edge[k],edge[q],cur[q],cur[k]])
                colors.append('Gold' if i in (2,3,4,5,18,19,20,21) else 'Tunic')
            edge=cur
        caps.append(edge)
    cages['Doublet']=(np.array(v).tolist(),faces+caps)
    surface('Doublet',np.asarray(v),faces+caps,colors+['Tunic']*4,1,lambda i,j,p:weights[i])
def blob(name,col,xyz,r,w,n=10):
    loft(name,col,[ring(n,xyz[2]+r[2]*sin(a),r[0]*cos(a),r[1]*cos(a),xyz[1],xyz[0])
                   for a in (-1.38,-.72,0,.72,1.38)],w)
def strap(name,col,pts,w,angle=0):
    sections=[]
    for x,y,z,a,b in pts:
        r=ring(8,z,a,b)
        r[:,:2]=r[:,:2]@np.array([[cos(angle),sin(angle)],[-sin(angle),cos(angle)]])+[x,y]
        sections.append(r)
    loft(name,col,sections,w)
def body():
    bone('Pelvis',[0,0,902])
    for n,z,b in [('Spine',981,'Pelvis'),('Spine1',1110,'Spine'),('Spine2',1260,'Spine1'),
                  ('Neck',1440,'Spine2'),('Head',1518,'Neck'),('Belly',1030,'Spine')]:
        bone(n,[0,-32 if n=='Head' else 0,z],b)
    bone('Cheeks',[0,-89,1540],'Head')
    bone('Club',[-279,11,858],'Pelvis')
    bone('Satchel',[-153,-190,886],'Pelvis')
    bone('BeltEnd',[0,-215,897],'Pelvis')
    # Low, undercut belly, slightly squared across its bottom and softer under the arms.
    rows=[(869,196,146,-27),(893,213,167,-37),(912,236,199,-56),(936,252,223,-66),
          (970,266,244,-69),(1008,272,250,-67),(1056,269,246,-65),(1112,260,232,-60),
          (1187,246,213,-45),(1245,238,200,-28),(1289,240,184,-15),(1330,235,168,-9),
          (1374,219,159,-6),(1419,189,136,-8),(1435,141,118,-13),(1443,96,80,-12)]
    def torso(i,j,p):
        if i<=1:return 'Pelvis'
        factor=max(.16,min(1,(120-p[1])/210))
        other='Pelvis' if i<=5 else 'Spine1'
        if i<9:return mix(other,'Belly',factor*min(1,(i-1)/2,(9-i)/3))
        return mix('Spine1','Spine2',(i-9)/2)
    r=oval(28,rows)
    for i,rr in enumerate(r):
        for j,p in enumerate(rr):
            a=j*pi/14
            p[2]+=min(1,max(0,(8-i)/4))*39*(1-cos(a))
            if i>=13:p[2]-=6*max(0,-cos(a))**4+34*max(0,1-abs(j-14)/5)
            if i>=12:p[2]-=[13,32,48,57][i-12]*max(0,cos(a))**4
            delta=sin(5*a+.28*i)*2+sin(11*a-.5*i)*1.6
            delta+=max(0,-cos(a))*[0,-6,8,21,24,7,-4,0,0,0,0,0,0,0,0,0][i]
            # Pinch four broad flutes under the shoulder bands, relaxing over the belly.
            u=abs((a+pi)%(2*pi)-pi)
            gather=[0,0,0,0,.03,.17,.48,.8,1,1,.96,.8,.42,0,0,0][i]
            delta+=gather*exp(-((u-.69)/.58)**4)*21*cos(8.4*u-.63*i+.45*sin(a))
            delta+=exp(-((u-.61)/.40)**2)*[0,0,0,0,0,2,6,-6,9,-9,4,0,0,0,0,0][i]
            delta+=exp(-((u-1.42)/.51)**2)*[0,-3,0,8,7,-9,3,2,0,0,0,0,0,0,0,0][i]
            p[:2]+=np.array([sin(a),-cos(a)])*delta
    loft('Doublet','Tunic',r,torso)
    for name,color,prof in [
        ('Collar','Blue',[(1410,109,97),(1445,116,100),(1464,116,100),(1464,85,91)]),
        ('Binding','Gold',[(1417,131,112),(1442,141,121),(1454,109,102),(1411,103,92)])]:
        r=oval(24,prof)
        for rr in r:
            for j,p in enumerate(rr):
                v=max(0,cos(j*pi/12))**(6 if name=='Collar' else 3)
                p[1]-=13+(31 if name=='Collar' else 16)*v*(p[1]<0)
                p[2]-=v*(59 if name=='Collar' else 27)
                back=max(0,1-abs(j-12)/4)
                p[2]-=back*(34 if name=='Collar' else 28)
                if name=='Collar':
                    p[1]+=v*43+max(0,-cos(j*pi/12))**2*5
                    p[2]-=min(13,max(0,abs(p[1])-74)*.30)*(1-v)
        loft(name,color,r,'Spine2')
    r=oval(28,[(904,225,182,-27),(911,238,191,-27),(976,237,192,-28),(981,225,180,-28)])
    for rr in r:rr[:,2]+=(rr[:,1]-155)*.116
    for i,row in enumerate(r):
        row[21,0]-=[45,62,62,45][i]
        row[20,0]-=16
        row[22,0]-=16
    loft('Belt','Belt',r,'Pelvis')
    strap('Tail','Belt',[(48,-246,767,22,6),(44,-249,785,23,7),(30,-233,858,23,9),(20,-217,897,24,8)],'Pelvis')
    strap('Buckle','Tin',[(3,-224,856,46,9),(3,-227,865,48,9),(3,-227,911,48,9),(3,-224,918,46,8)],'Pelvis')
    for i in [-1,1]:
        x=-149+i*44;y=-194-i*34
        strap('Tab'+str(i),'Leather',[(x,y-12,771,15,7),(x,y-5,835,22,8),(x,y+34,893,21,6)],'Pelvis',-.64)
    def bag(rings):
        for rr in rings:
            rr[:,:2]=rr[:,:2]@np.array([[.80,-.60],[.60,.80]])+[-166,-221]
        return rings
    loft('Purse','Purse',bag(oval(14,[(712,47,19),(723,81,39),(749,100,52),(792,98,51),
                                     (813,81,31),(819,71,22)])),'Pelvis')
    loft('Flap','Leather',bag(oval(14,[(777,54,10,-49),(791,91,16,-39),(817,98,28,-14),
                                      (825,87,28,-6)])),'Pelvis')
    strap('Latch','Boot',[(-201,-267,741,11,4),(-201,-267,755,19,7),(-200,-266,799,15,5)],'Pelvis',-.64)
    blob('Stud','Gold',[-204,-274,765],[11,10,11],'Pelvis',6)

def skirt():
    for k in range(12):
        for l,z in enumerate([714,530,311]):
            bone(f'Skirt{k}_{l}',[242*sin(k*pi/6),-198*cos(k*pi/6)-24,z],
                 f'Skirt{k}_{l-1}' if l else 'Pelvis')
    r=oval(36,[(912,219,171,-28),(858,230,182,-26),(779,237,187,-25),(698,239,189,-23),
               (598,240,191,-22),(505,243,193,-21),(407,247,195,-22),(378,250,197,-23),
               (355,250,198,-23),(298,251,198,-24),(287,251,198,-24),(284,243,191,-24),
               (303,230,184,-23),(326,217,167,-22),(345,192,144,-21)])
    for i,rr in enumerate(r):
        for j,p in enumerate(rr):
            a=j*pi/18
            f=min(i/6,1)
            fold=(17*sin(4*a+.58*sin(2*a)-.7*f)+8*sin(8*a-.9*f)+3*cos(5*a))*f
            p[:2]+=np.array([sin(a),-cos(a)])*fold
            p[2]+=max(0,1-i*.25)*(1-cos(a))*27+max(0,min(1,(i-4)/4))*(12*sin(4*a-.48)+7*cos(7*a)+5*sin(13*a)+4*(-1)**j)
    def dress(i,j,p):
        v=[-1,-1,-.4,0,.6,1,1.56,1.65,1.8,1.96,2,2,1.96,1.93,1.89][i]
        weights={}
        for k,f in [(j//3,1-j%3/3),((j//3+1)%12,j%3/3)]:
            for l in [-1,0,1,2]:
                b='Pelvis' if l<0 else f'Skirt{k}_{l}'
                weights[b]=weights.get(b,0)+f*max(0,1-abs(l-v))
        return weights
    loft('Robe','Lining',r,dress,{i:'Tunic' if i<7 else 'Gold' for i in range(12)})
def limb(s,side):
    b=side+'_'
    sh=np.array([s*241,0,1325]); el=np.array([s*371,-18,1089]);wr=np.array([s*391,-93,884])
    for key,p,parent in [('Clavicle',[s*77,0,1360],'Spine2'),('UpperArm',sh,b+'Clavicle'),
                         ('Forearm',el,b+'UpperArm'),('ForearmTwist',(el+wr)/2,b+'Forearm'),
                         ('Hand',wr,b+'Forearm'),('Thigh',[s*124,0,902],'Pelvis'),
                         ('Calf',[s*132,-40,506],b+'Thigh'),('Foot',[s*133,0,105],b+'Calf'),
                         ('Toe0',[s*133,-152,42],b+'Foot')]:
        bone(b+key,p,parent)
    for k in ['UpperArmRoll','Elbow','ForearmRoll','ForearmMid']:
        bone(b+k,el,b+'Forearm')
    profile=[(-.2,49),(-.11,78),(0,89),(.08,92),(.165,96),(.208,91),(.4,85),(.6,81),
             (.78,73),(.86,76),(.93,69),(1,68),(1.08,69),(1.15,65),(1.3,68),(1.51,65),
             (1.72,54),(1.77,48),(1.80,49),(1.97,44),(1.99,39),(1.96,29)]
    r=[]
    for i,(t,rad) in enumerate(profile):
        center=sh+(el-sh)*min(t,1)+(wr-el)*max(t-1,0)
        a=np.interp(t,[0,.78,1.23,2],[.54,.54,.23,.23])
        tilt=np.interp(t,[0,.78,1.23,2],[.08,.08,.37,.37])
        rr=ring(14,0,rad,rad*1.09)
        for j,p in enumerate(rr):
            p[2]=s*p[0]*a-p[1]*tilt
            # Shape the underarm where the sleeve is compressed by the side seam.
            if s*p[0]>=0:p[0]*=np.interp(t,[0,.2,.6,1,1.8],[.87,.80,.85,.96,1])
            if s*p[0]<0:
                p[0]*=np.interp(t,[.16,.4,.6,.78,1],[1,.39,.61,.82,.96])
            p*=1+(max(0,-cos(j*pi/7))+.22)*[0,0,0,0,0,0,0,0,0,.07,-.04,-.20,.06,-.02,0,0,0,0,0,0,0,0][i]
            p*=1+.026*sin(3*j*pi/8+t*4)+.02*sin(5*j*pi/8-t*5)
        r.append(center+rr)
    def sleeve(i,j,p):
        t=profile[i][0]
        if t<.44:return mix(b+'Clavicle',b+'UpperArm',.56)
        rows=[(.59,'UpperArm'),(.85,'UpperArmRoll'),(1,'Elbow'),(1.23,'ForearmRoll'),
              (1.51,'ForearmMid'),(1.80,'ForearmTwist')]
        for (u,k),(v,h) in zip(rows,rows[1:]):
            if t<=v:return mix(b+k,b+h,(t-u)/(v-u))
        return b+'ForearmTwist'
    loft(b+'Sleeve','Tunic',r,sleeve,{i:'Gold' for i in [3,4,17,18,19,20]})
    # Seamed soft shaft drawn over a turned shoe.
    prof=[(0,56,131,-63),(8,62,143,-69),(23,63,146,-72),(39,64,143,-73),
          (55,65,136,-70),(72,62,114,-53),(85,58,87,-32),(105,55,66,-12),
          (128,46,49,-3),(145,56,58,-4),(157,43,45),(184,55,59),(201,48,50),
          (309,61,63),(374,63,67),(387,57,61),(434,58,57),(506,57,56),(569,51,52),(680,49,53)]
    r=oval(12,prof,x=s*133)
    for i,rr in enumerate(r):
        for j,p in enumerate(rr):
            if i<6:p[2]+=max(0,-p[1]-146)**2*.003
            if i>=8:p[2]+=4*sin(3*j*pi/6+i*1.3)+(.23*p[1] if i<=12 else 0)
            if i>=16:p[1]-=max(0,40-abs(506-p[2])*.23)
    def boot(i,j,p):
        if i>=16:return mix(b+'Calf',b+'Thigh',(p[2]-452)/118)
        return mix(b+'Foot',b+'Calf',(p[2]-83)/69)
    loft(b+'Boot','Boot',r,boot,{0:'Sole',1:'Sole',**{i:'Leg' for i in range(15,19)}})
    hand(s,b,wr)
def club():
    r=oval(12,[(-85,6,6),(-79,15,15),(-64,17,17),(-53,16.3,16.3),(65,16.3,16.3),(115,17,17),
               (160,18,18),(207,21,21),(249,27,26),(281,18,17),(300,20,19),(321,38,36),
               (344,40,37),(410,39,36),(430,33,32),(443,16,15)])
    for i,rr in enumerate(r[6:]):
        for j,p in enumerate(rr):
            p[:2]*=1+.11*sin(5*j+i*.16)+.07*cos(3*j+.08*i)
            p[0]+=sin(i*.89)*2.7
            p[2]+=5*sin(j*2.7+.6*i)
    # Plane the underside against the approved landing, leaving the grip alone.
    for plane in np.load(P/'work/ground.npy'):
        for rr in r[6:]:
            rr-=np.minimum(0,rr@plane[:3]+plane[3])[:,None]*plane[:3]
    loft('Club','Wood',r,'Club')

from portrait import make_head
from skin import hand
body()
skirt()
for s,side in [(-1,'R'),(1,'L')]:limb(s,side)
coat()
make_head()
club()
assert all(k in bones for _,_,_,_,weights in parts for d in weights for k in d)
for o in bpy.context.scene.objects:
    sub=o.modifiers.new('Sculpt preview','SUBSURF')
    sub.levels=2;sub.render_levels=2;sub.show_viewport=False
print('Triangles',sum(len(p[2]) for p in parts[:-1]),'club',len(parts[-1][2]))
(P/'work/cages.json').write_text(json.dumps(cages))
(P/'work/mesh.json').write_text(json.dumps([bones,parts]))
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/merchant.blend'),compress=True)
