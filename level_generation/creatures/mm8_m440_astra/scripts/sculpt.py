"""Closed lofts in millimetres, +Y up, +Z forward. Run inside Blender."""
from pathlib import Path
import numpy as np
from math import sin,cos,pi
import bpy,json,sys
sys.path.insert(0,str(Path(__file__).parent))
from anatomy import refit,g,tuck_mouth
from leather import vest
P=Path(__file__).resolve().parents[1]
A=np.array
X,Y,Z=np.eye(3)
def norm(a):return a/np.linalg.norm(a)
def angles(n):return np.arange(n)*2*pi/n
import drape
rig=json.loads((P/'scripts/rig.json').read_text())
rig.update(drape.anchors())
B={k:(parent,A(v)*1000) for k,(parent,v) in rig.items()}
hip=B['B_Pelvis'][1]
head=B['B_Head'][1]
detail=[]
pieces=[]
def mix(a,b,x):return {a:1-x,b:x}
def loft(key,mat,rings,w,loop=False):
    v=np.asarray(rings,float)
    m,n=v.shape[:2]
    wt=[w(p) if callable(w) else {w:1} if isinstance(w,str) else w for p in v.reshape(-1,3)]
    # Mirror the diagonals on the lining at each rag fold.
    f=[]
    for i in range(m if loop else m-1):
        for j in range(n):
            a=i*n+j;b=i*n+(j+1)%n;c=(b+n)%(m*n);d=(a+n)%(m*n)
            f.extend([(a,b,c),(c,d,a)] if (i+j+(key in ('Apron','Mail','Edge') and j>=n//2))%2 else [(a,b,d),(b,c,d)])
    if not loop and key in ('Apron','Mail','Edge','Greave','Cuff'):
        for i in range(n//2-1):
            for tri in [(i,n-i-1,i+1),(i+1,n-i-1,n-i-2)]:
                f.extend([tri,tuple((m-1)*n+j for j in tri[::-1])])
    elif not loop:
        for i in range(1,n-1):
            f.extend([(0,i+1,i),((m-1)*n,(m-1)*n+i,(m-1)*n+i+1)])
    v=v.reshape(-1,3); f=A(f)
    a,b,c=v[f].transpose(1,0,2)
    if np.einsum('ij,ij',np.cross(a,b),c)<0:f=f[:,::-1]
    pieces.append((key,mat,v,f,wt))
def tube(key,mat,pts,r,w,n=7,u=X,loop=False):
    p=A(pts,float)
    rings=[]
    for i,o in enumerate(p):
        t=norm(p[(i+1)%len(p) if loop else min(i+1,len(p)-1)]-p[i-1 if loop or i else 0])
        if abs(t@u)>.98:u=Z if abs(t@Z)<.9 else Y
        u=norm(u-t*(t@u))
        a,b=np.broadcast_to(r[i],2)
        rings.append([o+a*u*cos(j)+b*np.cross(t,u)*sin(j) for j in angles(n)])
    loft(key,mat,rings,w,loop)
def shape(k,m,o,rows,w,n=12):
    loft(k,m,[[o+[x+rx*sin(t),y,z+rz*cos(t)] for t in angles(n)] for y,rx,rz,z,x in
              [list(q)+[0]*(5-len(q)) for q in rows]],w)
def dot(k,m,p,r,w,n=6):
    shape(k,m,A(p),[(r[1]*t,r[0]*b,r[2]*b) for t,b in [(-.91,.43),(0,1),(.91,.43)]],w,4 if k.endswith(('stud','Rivets','Warts')) or 'Nails' in k else n)
def spike(k,m,a,b,r,w,n=6):
    a,b=A(a),A(b)
    tube(k,m,[a,.84*a+.16*b,b],[r*.85,r,1.3],w,n)
def ring(k,m,p,rx,ry,r,w):
    tube(k,m,[p+[rx*sin(t),ry*cos(t),0] for t in angles(14)],[r]*14,w,4,Z,True)

def trunk(p):
    y=p[1]
    for i,(l,h) in enumerate([(863,957),(957,1065),(1065,1175)]):
        if y<h:return mix(['B_Pelvis','B_Spine','B_Spine1'][i],
                          ['B_Spine','B_Spine1','B_Spine2'][i],max(0,(y-l)/(h-l)))
    return {'B_Spine2':1}
from drape import mail,weight as skirt
def panel(key,mat,rows,w):
    # Sheet and lining turn together. Both sides of a fold share the same drape weights.
    n=len(rows[0])
    loft(key,mat,[row+[p-.95*norm(p*[1,0,1]) for p in row[::-1]] for row in rows],w)
    weights=pieces[-1][-1]
    for i in range(0,len(weights),2*n):
        if n==12:
            f=[0,.4,.90,1][i//(2*n)]
            for j in range(n):
                weights[i+j]={drape.name(a,j):float(t) for a,t in enumerate(
                    np.maximum(0,1-abs(drape.rows-f)/(.4 if f<.4 else .6))) if t>1e-6 and (a>0 or f<.4)}
        weights[i+n:i+2*n]=weights[i:i+n][::-1]
def skirtset(n):
    for k,m,steps,r in [('Mail','Mail',[0,.31,.66,1],0),('Edge','Leather',[.89,1.015],6)]:
        panel(k,m,[[mail(t,f,r) for t in np.linspace(0,1,n)] for f in steps],skirt)
skirtset(18)
def apron(x,f,layer=0):
    length=155-38*x-22*x*x+27*g(x+.44,.22)+10*sin(x*9)
    if layer:length=115+19*x-22*x*x+10*cos(8*x)
    y=882-f*(length+19)
    lateral=x*(52+101*min(1,f*2.7)+9*sin(f*pi)-29*f)-21*f+layer*7
    z=216-6*x*x+f*62+13*sin(f*pi)+f*14*sin(6*x+f)+5*cos(8*x)+layer*(12+12*f)
    z+=(11+48*abs(x)**1.35)*min(1,f*3.1)
    return A([lateral,y,z])
def flap(columns,rows):
    for layer in (0,1):
        rag=[]
        for f in rows:
            row=[apron(x,f,layer) for x in np.linspace(-1,1,columns)]
            rag.append(row+[p-.8*Z for p in row[::-1]])
        loft('Apron','Green',rag,lambda p:mix('B_Pelvis','Front',np.clip((882-p[1])/42,0,1)))
flap(17,[0,.23,.51,.79,.92,1])
# Belt sits under the paunch and bows down beneath its weight.
rings=[]
for f,r in [(0,-9),(.05,1),(.2,3),(.79,0),(.96,1),(1,-10)]:
    row=[]
    for a in angles(24):
        sag=10*sin(3*a+.9*f)-17*cos(a)**3+4*sin(5*a)
        row.append([(223-12*f+r)*sin(a),842+108*f+sag,12+(193+8*f+r)*cos(a)+13*cos(a)**3])
    rings.append(row)
loft('Belt','Leather',rings,'B_Pelvis')
ring('Buckle','Steel',hip+[0,62,233],64,32,12,'B_Pelvis')
for s in (-1,1):
    for x,y,z in [(106,883,208),(160,891,161)]:dot('Rivets','Brass',[x*s,y,z],[13]*3,'B_Pelvis',4)
# Studs and shoulder spike feet are seated on the fitted leather after reduction.
def badges(d):
    from mathutils.bvhtree import BVHTree
    pos=d['v']
    vest=d['f'][d['mat']=='Strap']
    tree=BVHTree.FromPolygons(pos.tolist(),vest.tolist(),all_triangles=True)
    for s in (-1,1):
        for x,y,z in [(62,990,240),(73,1100,310),(152,1080,330),(81,1105,-185),(124,1224,-178)]:
            p,n,i,dist=tree.find_nearest([x*s,y,z])
            if dist>95:continue
            u=vest[i][np.argmin(np.linalg.norm(pos[vest[i]]-A(p),axis=1))]
            weights={list(B)[j]:w for j,w in zip(d['j'][u],d['w'][u]) if w>0}
            dot('Rivets','Brass',A(p),[15,15,12],weights,4)
    for i,origin in enumerate([[158,1097,300],[194,1160,267]]):
        p=A(tree.find_nearest(origin)[0])
        a=norm(A([1.45,.52 if i else .30,.73]))
        tube('Sockets','Steel',[p-a*16,p+a*9,p+a*16],[25,28,21],'B_Spine2',7)
        spike('Spurs','Iron',p+a*11,p+a*(168 if i else 129),19,'B_Spine2')
def visage():
    start=len(pieces)
    h='B_Head'
    for s in (-1,1):
        p=A([s*49,1396,500])
        dot('Eyes','White',p,[18,10,14],h,9)
        dot('Iris','Amber',p+[-s*1,0,14],[8,8,3],h,7)
        dot('Pupil','Dark',p+[-s*1,0,16],[5,6,2],h,6)
        tube('Tusk','Horn',A([[s*43,1290,529],[s*46,1302,550],[s*48,1314,556],
             [s*46,1336+3*s,551],[s*41,1351+10*s,549]]),[10,14,11,6,1],'Jaw',8)
        dot('Nostril','Dark',[s*22,1337,537],[8,4,6],h)
    dot('Mouth','Dark',[0,1308,524],[53,12,21],h,9)
    for k,m,v,_,_ in pieces[start:]:
        if k=='Mouth':
            v[:,1]+=v[:,0]*.1-15*(v[:,0]/57)**2
        v+=head-[0,1400,381]
    shape('Helmet','Steel',head,[(46,142,163,-4),(59,147,167,-4),(94,140,159,-7),(132,121,139,-9),
          (164,88,102,-12),(185,45,57,-12),(189,15,22,-12)],h,20)
    shape('Rim','Iron',head,[(42,141,163,-3),(46,151,172,-3),(61,150,173,-3),(67,144,167,-3)],h,20)
    crest=[]
    for y,z in [(-20,166),(-8,169),(17,193),(37,188),(64,170),(107,154),(144,132),(168,103),(189,61),(197,0),
                (194,-52),(174,-111),(144,-145),(112,-163),(63,-179),(48,-177)]:
        normal=norm(A([0,max(0,y-62),z]))
        crest.append(head+[0,y,z]+A([X*x+normal*r for x,r in [(-18,-16),(-18,5),(-13,10),(13,10),(18,5),(18,-16)]]))
    loft('Crest','Iron',crest,h)
    for row in crest[1::2]:dot('Crest stud','Brass',row[2]+13*X,[9,10,10],h)
    for t in angles(16):
        dot('Rim stud','Brass',head+[151*sin(t),53,173*cos(t)-3],[6]*3,h)
    for s in [-1,1]:
        tube('Horn base','Iron',head+A([[101*s,107,26],[128*s,102,40],[134*s,98,46]]),[38,40,33],h,9,Y)
        tube('Horn','Horn',head+A([[s*x,y,z] for x,y,z in [(98,113,22),(130,103,42),(153,80,62),
             (167,46,74),(172,10,77),(168,-22,82),(158,-51,92),(147,-66,104)]]),
             [32,29,23,17,13,9,5,1.3],h,8,Y)
visage()

def fur(k,o,length,r,w):
    first=len(pieces)
    for i in range(2):
        rings=[]
        for f,a in [(0,.86),(.36,1.05),(.83,1.10),(1,1.04)]:
            row=[]
            for j,t in enumerate(angles(18)):
                h=i*.42+f*.55+.08*sin(t*3+i)+(.33+.13*sin(t*5) if j%2 else -.09)*f**4
                rad=(r-h*15)*a+sin(5*t+i*3)*6
                row.append(o+[rad*sin(t+.09*f),-h*length,rad*cos(t+.09*f)])
            rings.append(row)
        loft(k+' pelt','Hide' if i==0 else 'Fur',rings,w)
    # Short diagonal pieces trapped between the two leather windings.
    for j,t in enumerate([1.38,2.52]):
        t*=np.sign(o[0])
        v=X*sin(t)+Z*cos(t);q=np.cross(v,Y)
        center=o+v*(r*1.10-7)-Y*(length*(.31+.31*j))
        a=norm(q+Y*(.37 if j else -.72))
        tube(k+' bones','Bone',[center+a*x-v*(x*x/245) for x in [-50,-39,0,40,47]],[9,14,7,13,8],w,5)
    for f in [.22,.64]:
        tube(k+' tie','Leather',[o+(r*1.10+5-f*13)*A([sin(t),0,cos(t)])-Y*(f*length+14*sin(t*2+f*6))
             for t in angles(14)],[8]*14,w,4,Y,True)
    if k.startswith('Bicep'):
        for _,_,v,_,_ in pieces[first:]:
            a=(v[:,0]-o[0])*np.sign(o[0])
            v[:,0]-=np.minimum(a,0)*.32*np.sign(o[0])
def plate(k,o,h,r,w,s):
    rings=[]
    shin=k=='Greave'
    for f,width,lift in [(0,.037,1),(.13,.40,6),(.30,.60,8),(.46,.65,9),(.71,.52,11),(.91,.34,5),(1,.09,-6)]:
        row=[]
        for t in np.linspace(-1,1,7):
            a=width*t+(.27 if shin else .79)*s
            rr=r-(28 if shin else 43)*f+lift*(1 if shin else .56)+10*max(0,1-abs(t)*2)+4*(abs(t)==1)-2*cos(17*t+f*3)
            row.append(o+rr*A([sin(a),0,cos(a)])-Y*h*f)
        rings.append(row+[p-13*norm(p-o+Y*h*f) for p in row[::-1]])
    loft(k,'Steel',rings,w)
    for i in (2,4):
        for j in (1,5):dot(k+' stud','Brass',rings[i][j],[7]*3,w)
for s,side in [(-1,'R'),(1,'L')]:
    b='B_'+side+'_'
    U,C,E,F=[B[b+k][1] for k in ('UpperArm','Forearm','Calf','Foot')]
    w=b+'Calf'
    fur('Shin'+side,E-40*Y-30*Z,205,101,w)
    plate('Greave',E+27*Y-29*Z,305,114,w,s)
    for i,(x,y,z) in enumerate([(-58,31,238),(-11,31,238),(23,31,227),(54,31,208),(81,29,193)]):
        dot('Nails'+side,'Tooth',[s*(135+x),y,z],[17-i*2,6,14-i],b+'Toe0',6)
    fur('Bicep'+side,U-145*Y+7*Z,92,113,b+'UpperArm')
    w=b+'ForearmTwist'
    shape('Wrap'+side,'Green',C,[(-26,49,46),(-43,90,85),(-69,93,85),(-122,85,79),
        (-164,70,69),(-211,57,58),(-237,49,51),(-249,23,26)],w,14)
    for y,r in [(62,94),(194,63),(219,57)]:
        path=[C+A([r*sin(a),-y+7*sin(a),r*.96*cos(a)]) for a in angles(12)]
        tube('Cord','Leather',path,[6]*12,w,4,Y,True)
    plate('Cuff',C-37*Y,201,96,w,s)
def weapon():
    rings=[]
    for z,r in [(-175,35),(-151,34),(-112,28),(102,28),(181,38),(323,44),(442,57),(580,68),
                (711,79),(855,92),(928,96),(946,93)]:
        row=[]
        for t in angles(18):
            rough=(2.8*sin(7*t+z*.002)+2.4*sin(4*t)+1.4*cos(11*t)) if z>110 else 0
            row.append([(r+rough)*sin(t)+max(0,z-102)*.013,(r+rough)*cos(t),z+(5*sin(5*t) if z==946 else 0)])
        rings.append(row)
    loft('Club','Oak',rings,None)
    for z,r in [(-148,37),(483,68),(764,94),(912,104)]:
        tube('Band','Steel',[A([max(0,z-102)*.013,0,z+t]) for t in [-21,-16,16,21]],[r-5,r,r,r-5],None,14)
    for j in range(3):
        for t in angles(6)+j*.46:
            v=A([sin(t),cos(t),0])
            p=Z*(538+j*148)+v*(49+j*12)+X*7
            spike('Spike','Iron',p,p+v*(110+j*6)+Z*25,18,None,6)
    for t,z in [(1.2,395),(3.8,617),(4.4,282)]:
        v=A([sin(t),cos(t),0])
        tube('Knot','Oak',[v*d+Z*z for d in [z*.1,z*.1+18,z*.1+25]],[23,19,12],None,8,Z)
    spike('Cap','Iron',Z*931,Z*1022,21,None,8)
weapon()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
palette=dict(Loin='382422',Skin='ad7d5c',Lip='824e3f',Dark='251822',Steel='87939e',Iron='363743',Horn='dccaaa',Bone='ccb584',
             Brass='d6a559',Leather='613d2b',Green='689039',Mail='474856',Fur='835f41',Hide='513c33',
             Strap='39423c',Oak='614330',Ochre='bb873b',Tooth='eddbab',White='f9f0d7',Amber='aa8a46')
def geometry(items):
    v=[];f=[];wt=[];parts=[];mats=[]
    for k,m,vert,face,w in items:
        f.extend(face+len(v));v.extend(vert);wt.extend(w);parts.extend([k]*len(vert));mats.extend([m]*len(face))
    j=np.zeros((len(v),4),int); w=np.zeros_like(j,float)
    for i,rec in enumerate(wt):
        if rec is not None:
            for a,(name,val) in enumerate(rec.items()):
                j[i,a]=list(B).index(name);w[i,a]=val
    return dict(v=A(v),f=A(f),parts=A(parts),mat=A(mats,dtype='<U12'),j=j,w=w)
colors=list(palette)
def obj(label,data,retain=True):
    v,f=data['v']/1000,data['f']
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata((v[:,[0,2,1]]*[1,-1,1]).tolist(),[],f.tolist())
    ob=bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(ob)
    for name in colors:
        mat=bpy.data.materials.get(name) or bpy.data.materials.new(name)
        mat.diffuse_color=[(c/255)**2.2 for c in bytes.fromhex(palette[name])]+[1.]
        mesh.materials.append(mat)
    if 'mat' in data:mesh.polygons.foreach_set('material_index',A([colors.index(m) for m in data['mat']],np.int32))
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    mesh.update()
    assert not mesh.validate(),label
    if retain and label!='Club':
        groups=[ob.vertex_groups.new(name=n) for n in B]
        for i,(jj,ww) in enumerate(zip(data['j'],data['w'])):
            for k,val in zip(jj,ww):
                if val>0:groups[k].add([i],float(val),'REPLACE')
    return ob
def reduce(label,data,counts):
    ob=obj(label,data)
    tags,names=np.unique(data['parts'],return_inverse=True)
    # Decimation interpolates integer attributes. Find the original anatomical zone geometrically.
    from mathutils.kdtree import KDTree
    # Keep a limb away from the adjacent thigh during the nearest-point lookup.
    def lookup(v,j,w):
        if label!='Skin':return v
        off=A([(-1 if k.startswith('B_R_') else 1)*680 if any(s in k for s in ('Forearm','Hand','Finger')) else 0 for k in B])
        return v+np.sum(off[j]*w,1)[:,None]*X
    tree=KDTree(len(names))
    for k,v in enumerate(lookup(data['v'],data['j'],data['w'])):tree.insert(v,k)
    tree.balance()
    mod=ob.modifiers.new('Reduction','DECIMATE');mod.use_collapse_triangulate=True
    for target in counts:
        mod.ratio=min(.99999,target/(len(data['f'])*(data['f'].shape[1]-2)))
        deps=bpy.context.evaluated_depsgraph_get()
        evalob=ob.evaluated_get(deps)
        mesh=evalob.to_mesh(preserve_all_data_layers=True,depsgraph=deps)
        mesh.calc_loop_triangles()
        f=A([list(poly.vertices) for poly in mesh.loop_triangles])
        v=A([v.co for v in mesh.vertices])[:,[0,2,1]]*[1000,1000,-1000]
        j=np.zeros((len(v),4),int);w=np.zeros_like(j,float)
        if label!='Club':
            for i,vtx in enumerate(mesh.vertices):
                for a,g in enumerate(sorted(vtx.groups,key=lambda x:-x.weight)[:4]):
                    j[i,a]=g.group;w[i,a]=g.weight
            w/=w.sum(1,keepdims=True)
        zones=data['parts'][[tree.find(point)[1] for point in lookup(v,j,w)]]
        mat=A([colors[x.material_index] for x in mesh.loop_triangles])
        evalob.to_mesh_clear()
        # Discard whole vanishing components (opposed triangles). Never punch a face out of a surface.
        _,idx,cnt=np.unique(np.sort(f,axis=1),axis=0,return_counts=True,return_inverse=True)
        valid=cnt[idx.ravel()]==1
        f=f[valid];mat=mat[valid]
        used,f=np.unique(f.ravel(),return_inverse=True)
        yield dict(v=v[used],f=f.reshape(-1,3),j=j[used],w=w[used],parts=zones[used],mat=mat)
    bpy.data.objects.remove(ob,do_unlink=True)
def join(data):
    q={k:np.concatenate([d[k] for d in data]) for k in data[0]}
    n=i=0
    for d in data:
        q['f'][i:i+len(d['f'])]+=n
        n+=len(d['v']);i+=len(d['f'])
    return q
def shoulder(d):
    # Diffuse joint weights over short edges in the actual A pose. Keep its silhouette fixed.
    v,j,w,f=[d[k] for k in ('v','j','w','f')]
    weights=np.zeros((len(v),len(B)))
    np.add.at(weights,(np.arange(len(v))[:,None],j),w)
    for s,side in [(-1,'R'),(1,'L')]:
        pivot=B['B_'+side+'_UpperArm'][1]
        a=s*pi/5
        R=A([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])-np.eye(3)
        idx=[k for k,name in enumerate(B) if name.startswith('B_'+side+'_') and
             any(token in name for token in ('Arm','Forearm','Hand','Finger'))]
        u=weights[:,idx].sum(1)
        p=v+((v-pivot)@R.T)*u[:,None]
        i,h=f.ravel(),np.roll(f,1,1).ravel()
        mask=np.linalg.norm(p-pivot,axis=1)
        ok=(mask[i]<255)&(mask[h]<260)
        i,h=i[ok],h[ok]
        scale=1/np.maximum(np.linalg.norm(p[i]-p[h],axis=1),5)**1.5
        scale=scale/np.bincount(i,scale)[i]
        fade=.52*np.clip((255-mask)/90,0,1)
        for _ in range(10):
            delta=np.zeros_like(weights)
            np.add.at(delta,i,(weights[h]-weights[i])*scale[:,None])
            weights+=delta*fade[:,None]
        order=np.argsort(-weights,axis=1)[:,:4]
        j[:]=order
        w[:]=np.take_along_axis(weights,j,1)
        w/=w.sum(1,keepdims=True)
        weights.fill(0)
        np.add.at(weights,(np.arange(len(v))[:,None],j),w)
        M=np.eye(3)+weights[:,idx].sum(1)[:,None,None]*R
        v[:]=pivot+np.linalg.solve(M,(p-pivot)[:,:,None])[:,:,0]
    for part in ('PalmR',*['DigitR'+str(i) for i in range(5)]):
        a=d['parts']==part
        j[a,0]=list(B).index('B_R_Hand' if part=='PalmR' else 'B_R_Finger'+part[-1])
        w[a]=[1,0,0,0]
    # Spread the head turn over the throat. A few long, nearly coincident faces at the
    # crease below the ear can otherwise fold through one another during the downswing.
    x,y,z=v.T
    fade=.48*np.clip(1-((abs(x)-112)/75)**2-((y-1340)/70)**2-((z-285)/98)**2,0,1)
    i,h=f.ravel(),np.roll(f,1,1).ravel()
    for _ in range(5):
        mean=np.zeros_like(v)
        np.add.at(mean,i,v[h])
        v+=(mean/np.bincount(i)[:,None]-v)*fade[:,None]
def grip(d):
    # Project the inner pads onto the cylindrical grip after each collapse.
    v,f=d['v'],d['f']
    mask=np.char.startswith(d['parts'],('DigitR'))|(d['parts']=='PalmR')
    o=B['Club'][1][:2]
    q=v[:,:2]-o
    for _ in range(44):
        a=q[f];b=np.roll(a,1,1);u=b-a
        t=np.clip(-(a*u).sum(2)/np.maximum((u*u).sum(2),1e-10),0,1)
        dist=np.linalg.norm(a+t[:,:,None]*u,axis=2)
        bad=(dist<28.16)&mask[f].all(1)[:,None]
        if not bad.any():break
        ii=np.unique(f[bad.any(1)])
        radius=np.linalg.norm(q[ii],axis=1)
        q[ii]*=np.maximum(1+np.clip((48-radius)/80,0,.03),28.3/np.maximum(radius,1))[:,None]
    v[:,:2]=q+o
    print('grip',dist[mask[f].all(1)].min(),v[mask].min(0),v[mask].max(0))
def silhouette(d,horns):
    # Grow the tips out of existing faces. The strap and horn sockets disappear at distance.
    v,f=d['v'],d['f']
    centers=v[f].mean(1)
    faces=[];mats=[];used=[]
    def extend(base,points,radii,bone,material):
        a,b,c=v[f].transpose(1,0,2)
        direction=norm(A(points[0])-base)
        allowed=np.cross(b-a,c-a)@direction>0
        score=np.linalg.norm(centers-base,axis=1)+1000*~allowed
        score[used]=np.inf
        index=score.argmin()
        assert score[index]<130
        used.append(index)
        tri=f[index]
        start=len(d['v'])
        p=A(points)
        u=a[index]-centers[index]
        for i,r in enumerate(radii):
            axis=norm(p[i+1]-(p[i-1] if i else centers[index]))
            u=norm(u-axis*(axis@u))
            ring=A([p[i]+r*(u*cos(t)+np.cross(axis,u)*sin(t)) for t in angles(3)])
            nxt=len(d['v'])+np.arange(3)
            d['v']=np.vstack([d['v'],ring])
            for j in range(3):
                faces.extend([(tri[j-1],tri[j],nxt[j]),(nxt[j],nxt[j-1],tri[j-1])])
            tri=nxt
        faces.extend([(tri[j-1],tri[j],len(d['v'])) for j in range(3)])
        d['v']=np.vstack([d['v'],p[-1]])
        count=len(d['v'])-start
        d['j']=np.vstack([d['j'],np.tile([list(B).index(bone),0,0,0],(count,1))])
        d['w']=np.vstack([d['w'],np.tile([1.,0,0,0],(count,1))])
        d['parts']=np.append(d['parts'],np.repeat('Horn' if bone=='B_Head' else 'Spurs',count))
        mats.extend([material]*(len(faces)-len(mats)))
    extend([154,1180,308],[[220,1180,342],[324,1200,392]],[23],'B_Spine2','Iron')
    extend([194,1225,247],[[249,1235,300],[383,1285,364]],[24],'B_Spine2','Iron')
    if horns:
        for s in (-1,1):
            extend(head+[100*s,96,22],head+A([[142,105,40],[169,45,70],[150,-63,99]])*[s,1,1],
                   [34,24],'B_Head','Horn')
    d['f']=np.vstack([np.delete(f,used,axis=0),faces])
    d['mat']=np.append(np.delete(d['mat'],used),mats)
def distant(d,level):
    v,f,m=d['v'],d['f'],d['mat']
    # Share the limb surface with the pelt and the plate. Expand to their actual radii.
    for region,x,z,lo,hi,r0,r1,steel,cloth in [
            ('Leg',135,-17,175,450,86,111,.27,'Fur'),
            ('Arm',267,119,723,949,66,103,.79,'Green'),
            ('Arm',267,105,999,1166,104,116,None,'Hide')]:
        arm=np.char.startswith(d['parts'],region)
        a=arm&(v[:,1]>lo)&(v[:,1]<hi)
        p=v[a].copy()
        delta=np.c_[abs(p[:,0])-x,p[:,2]-z]
        radius=np.maximum(np.linalg.norm(delta,axis=1),1)
        rate=np.maximum(1,np.interp(p[:,1],[lo,hi],[r0,r1])/radius)
        if cloth=='Hide':
            # Avoid pulling the armpit out through the chest in the wind-up.
            rate=1+(rate-1)*np.clip((delta[:,0]+52)/88,0,1)
        p[:,[0,2]]+=(rate-1)[:,None]*delta*np.c_[np.sign(p[:,0]),np.ones(len(p))]
        v[a]=p
        u,h,w=v[f].mean(1).T
        use=(arm[f].sum(1)>=2)&(h>lo)&(h<hi)
        m[use]=cloth
        if steel is not None:
            angle=np.arctan2(w-z,abs(u)-x)
            plate=use&(np.cos(angle-(pi/2-steel))>(.89 if cloth=='Fur' else .79))
            m[plate]='Steel'
    if level<=2:return
    a=(d['parts']=='Face')&(v[:,1]>head[1]+35)
    v[a]=head+(v[a]-head)*[1.13,1.19,1.10]
    if level>=2:
        crown=a[f].sum(1)>=2
        m[crown]='Steel'
    if level<4:
        assert all(k in m for k in ('Steel','Strap','Fur','Green','Hide'))
    silhouette(d,horns=level>=3)
def save(label,suffix,d):
    v=d['v'];f=d['f']
    if label!='Club':
        if suffix=='_LOD3':tuck_mouth(d)
        if not suffix:grip(d)
        foot=np.char.startswith(d['parts'],'Foot')|np.char.startswith(d['parts'],'Toe')
        v[foot,1]=np.maximum(v[foot,1]-1,0)
        if 'Shadow' in suffix:d['mat'][:]='Iron'
    edges,counts=np.unique(np.sort(np.stack([f,np.roll(f,1,1)],2).reshape(-1,2),1),axis=0,return_counts=True)
    print(label,suffix,len(f),'unpaired edges',np.sum(counts!=2))
    assert np.all(counts==2),(label,suffix)
    if label!='Club':
        hand=np.char.startswith(d['parts'],'Palm')|np.char.startswith(d['parts'],'Digit')
        leg=np.char.startswith(d['parts'],'Leg')
        assert not np.any(hand[f].any(1)&leg[f].any(1)),suffix
    n=np.zeros_like(v)
    a,b,c=v[f].transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-10)
    for i in range(3):np.add.at(n,f[:,i],normals)
    n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-10)
    np.savez(P/f'work/{label}{suffix}.npz',v=v/1000,n=n,**{k:r for k,r in d.items() if k!='v'})
    if not suffix:
        ob=obj(label,d);ob.hide_set(label=='Club')
def helmet():
    # Keep the accepted near mesh, including the precise studs that meet the floor in Dead.
    from view import Model
    src=Model(P/'work/a2/mm8_m440.glb')
    assert list(src.names)==list(B)[:len(src.names)]
    pieces=[]
    a=0
    for primitive in src.g.j['meshes'][0]['primitives']:
        label=src.g.j['materials'][primitive['material']]['name']
        b=a+len(src.g.acc(primitive['attributes']['POSITION']))
        if label in ('Iron','Steel','Horn','Brass'):
            ids=np.arange(a,b)
            ids=ids[src.owner[ids]=='B_Head']
            faces=src.f[np.isin(src.f,ids).all(1)]
            if label in ('Iron','Brass'):
                # Keep whole connected components, excluding the previous crest and its studs.
                mark=set(ids[(abs(src.v[ids,0])>.032)])
                while True:
                    extended=set(faces[np.isin(faces,list(mark)).any(1)].ravel())
                    if extended==mark:break
                    mark=extended
                ids=np.array(sorted(mark))
                faces=faces[np.isin(faces,ids).all(1)]
            if len(faces):
                assert np.all(src.w[ids,0]==1)
                name={'Iron':'Crest','Steel':'Helmet','Horn':'Horn','Brass':'Crest stud'}[label]
                pieces.append(dict(v=src.v[ids].astype(float)*1000+head-[0,1400,381],
                    f=np.searchsorted(ids,faces),parts=np.repeat(name,len(ids)),mat=np.repeat(label,len(faces)),
                    j=src.j[ids],w=src.w[ids]))
        a=b
    d=join(pieces)
    assert len(d['f'])>400
    return d
def headkit(level):
    start=len(pieces)
    h='B_Head'
    if level==2:
        shape('Helmet','Steel',head,[(40,153,176,-3),(128,136,157,-6),(188,50,59,-12)],h,9)
    else:
        if level==0:
            crest=next(p for p in pieces if p[0]=='Crest')
            pieces.append(crest)
            for row in crest[2].reshape(-1,6,3)[1:10:3]:
                p=row[2]+13*X
                spike('Crest stud','Brass',p-Z*5,p+Z*8,9,h,4)
        else:
            shape('Helmet','Steel',head,[(42,152,174,-3),(80,149,171,-6),(152,111,126,-11),(189,46,54,-10)],h,12)
            crest=next(p for p in pieces if p[0]=='Crest')[2].reshape(-1,6,3)
            loft('Crest','Iron',crest[[0,2,4,7,9,11,13,15]][:,[0,2,3,5]],h)
    for s in [-1,1]:
        if level:
            tube('Horn','Horn',head+A([[112*s,107,30],[153*s,80,62],[169*s,24,76],[160*s,-33,86],[147*s,-66,104]]),
                 [32,26,17,10,2],h,6 if level==1 else 4,Y)
        tube('Tusk','Horn',head+A([[43*s,-110,150],[48*s,-85,174],[41*s,-49+10*s,168]]),
             [11,14,1.8],'Jaw',5 if level==0 else 4)
    d=geometry(pieces[start:])
    del pieces[start:]
    return d
def breech(d):
    # Raise the leather lip on the continuous crotch and seat.
    from leather import normals
    v,f=d['v'],d['f']
    x,y,z=v[f].mean(1).T
    cut=(y<883)&(y>683+np.clip(abs(x)-70,0,180)*.31)&(abs(x)<253)
    cut&=np.isin(d['parts'][f],['Barrel','LegR','LegL']).sum(1)>=2
    d['mat'][cut]='Loin'
    rim=np.intersect1d(f[cut],f[~cut])
    n=normals(v,f)
    v[rim]+=n[rim]*3.4
def eyes():
    # Keep the iris and pupil on the same closed eye. Reduction loses both small surfaces.
    pair=[]
    for s in (-1,1):
        p=head+[s*48,-4,119]
        rings=[[p+[a*cos(t),b*sin(t),z] for t in angles(6)]
               for a,b,z in [(18,10,0),(8.5,8,12),(4,5,16)]]
        loft('Eyes','White',rings,'B_Head')
        eye=geometry([pieces.pop()])
        z=eye['v'][eye['f'],2].min(1)-p[2]
        eye['mat'][z>=12]='Amber'
        eye['mat'][z>=16]='Dark'
        assert (eye['mat']=='Dark').sum()==4
        pair.append(eye)
    return join(pair)
def main():
    skin=dict(np.load(P/'work/skin.npz'))
    body=list(reduce('Skin',skin,[6550,2170,1056,664,1080,892,522,294]))
    for i,d in enumerate(body):
        shoulder(d)
        refit(d,B)
        d['mat']=np.full(len(d['f']),'Skin',dtype='<U12')
        if i<4:
            result=vest(d,i)
            breech(d)
            if i==1:distant(d,i)
            if not i:
                y=d['v'][d['f'],1].mean(1)
                fore=np.char.startswith(d['parts'],'Arm')[d['f']].all(1)&(y>750)&(y<930)
                d['mat'][fore]='Green'
            if i==0:
                ids,rim=result
                np.savez(P/'work/panels.npz',ids=ids,rim=rim)
    badges(body[0])
    club=geometry([p for p in pieces if p[4][0] is None])
    hat=join([helmet(),headkit(0)])
    open_gear=geometry([p for p in pieces if p[4][0] is not None and p[0] not in
                        ('Mail','Edge','Rivets','Apron','Eyes','Iris','Pupil','Helmet','Rim','Crest','Crest stud','Rim stud','Horn','Horn base','Tusk')])
    mediumGear=geometry([p for p in pieces if p[0].endswith(' pelt') or p[0] in
                        ('Belt','Buckle','Spurs','WrapL','WrapR','Greave','Cuff')])
    kit=[]
    for i,(columns,rows) in enumerate([(10,[0,.33,.68,1]),(6,[0,.55,1])]):
        flap(columns,rows)
        n=12 if i==0 else 9
        # Construct the lined panel directly at both resolutions, including the leather binding.
        panel('Mail','Mail',[[mail(t,f,0) for t in np.linspace(0,1,n)] for f in [0,.4,.90,1]],skirt)
        cloth=geometry([pieces.pop(),pieces.pop(),pieces.pop()])
        hem=(cloth['parts'][cloth['f']]=='Mail').all(1)&(cloth['f'].min(1)>=4*n)
        cloth['mat'][hem]='Leather'
        if i==0:
            studs=[]
            for key,mat,v,f,wt in pieces:
                if key!='Rivets':continue
                center=v.mean(0)
                offset=np.vstack([np.eye(3),-np.eye(3)])*[15,15,14]
                tri=A([[i,j,k] if sum(q>2 for q in (i,j,k))%2==0 else [i,k,j]
                       for i in [0,3] for j in [1,4] for k in [2,5]])
                studs.append((key,mat,center+offset,tri,[wt[0]]*6))
            cloth=join([cloth,hat,geometry(studs)])
        else:cloth=join([cloth,headkit(1)])
        cloth=join([cloth,eyes()])
        target=[11980,3996][i]-len(body[i]['f'])-len(cloth['f'])
        print('dressed',i,len(body[i]['f']),'kit allowance',target)
        reduced,=reduce('Kit',mediumGear if i else open_gear,[target])
        kit.append(join([reduced,cloth]))
    for i,d in enumerate(body[2:],2):
        distant(d,i)
        if i>=4:continue
        # The folded hem and the front remain closed under reduction, with the same joints.
        n=11 if i==2 else 8
        panel('Mail','Mail',[[mail(t,f,4) for t in np.linspace(0,1,n)] for f in [0,.49,1]],skirt)
        flap(6 if i==2 else 4,[0,.52,1])
        pieces.pop()
        cloth=geometry([pieces.pop(),pieces.pop()])
        if i==2:
            cloth=join([cloth,headkit(2)])
            medium=geometry([p for p in pieces if p[0] in ('Belt','Buckle')])
            remaining=1598-len(d['f'])-len(cloth['f'])
            coarse,=reduce('Kit',medium,[remaining])
            kit.append(join([cloth,coarse]))
        else:
            loft('Belt','Leather',[rings[1][::2],rings[-2][::2]],'B_Pelvis')
            kit.append(join([cloth,geometry([pieces.pop()])]))
    skinsets=[join([d,kit[i]]) if i<4 else d for i,d in enumerate(body)]
    for mesh,limit in zip(skinsets,[12000,4000,1600,900,1200,1000,600,350],strict=True):
        assert len(mesh['f'])<=limit,(len(mesh['f']),limit)
    suffixes=['','_LOD1','_LOD2','_LOD3']
    for suffix,d in zip(suffixes+['_Shadow'+x for x in suffixes],skinsets):save('M440',suffix,d)
    for suffix,d in zip(suffixes,[club,*reduce('Club',club,[len(club['f'])*a for a in [.50,.25,.12]])]):save('Club',suffix,d)
    (P/'work/rig.json').write_text(json.dumps(rig))
    (P/'work/colors.json').write_text(json.dumps(palette))
    bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/sculpt.blend'),compress=True)
if __name__=='__main__':main()
