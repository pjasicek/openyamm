"""Blender background. Dimensions in millimetres. Bind with elbows bent and forearms forward."""
import bpy, bmesh, sys
from pathlib import Path
import numpy as np
from math import sin,cos,pi,exp
P=Path(__file__).resolve().parents[1]
A=np.array
X,Y,Z=np.eye(3)
def unit(x):return x/np.linalg.norm(x)
def angles(n):return np.arange(n)*2*pi/n
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
bones={}
def bone(k,p,v):
    bones[k]=(p,A(v,float))
    return k
pel=bone('B_Pelvis',None,[0,0,1040])
sp=bone('B_Spine',pel,[0,0,1100])
mid=bone('B_Spine1',sp,[0,0,1220])
ch=bone('B_Spine2',mid,[0,0,1330])
nk=bone('B_Neck',ch,[0,0,1460])
hd=bone('B_Head',nk,[0,-65,1554])
crown=bone('LockCrown',hd,[0,35,1650])
lock=bone('Lock',ch,[0,139,1450])
nape=bone('LockNape',ch,[0,17,1565])
drape=bone('LockCollar',ch,[0,91,1510])
cord=[bone('FrontCord'+k,pel,[0,-139,1040]) for k in ('R','L')]
heights=[0,180,405,670,900,1040]
for j,z in enumerate(heights[:-1]):
    for i in range(2):bone('Skirt%d%d'%(j,i),pel,[0,0,z])
def mix(a,b,t):
    t=float(np.clip(t,0,1))
    return {a:1-t,b:t}
def along(keys,z):
    for (a,u),(b,v) in zip(keys,keys[1:]):
        if z<=v:return mix(a,b,(z-u)/(v-u))
    return {keys[-1][0]:1}
def skirt(v):
    x,y,z=v
    # Extra fullness along the shins when the flat rails come together.
    hollow=sin(pi*min(z/1040,1))**2*max(0,min(1,-y/110))
    lift=34*exp(-((abs(x)-78)/46)**2)*hollow
    t=np.clip(.5+(y+lift)/980,0,1)
    w={}
    for i,h in enumerate((1-t,t)):
        for k,r in along([('Skirt%d%d'%(j,i),a) for j,a in enumerate(heights[:-1])]+[(pel,1040)],z).items():
            w[k]=w.get(k,0)+h*r
    return w
def chest(v):return along([(pel,1050),(sp,1120),(mid,1230),(ch,1360)],v[2])
def throat(v):return along([(ch,1440),(nk,1482),(hd,1544)],v[2])
parts=[]
def add(name,b,v,f):
    verts=A(v,float).reshape(-1,3)
    weights=[b(x) if callable(b) else {b:1.} for x in verts]
    parts.append((name,verts,weights,A(f,int)))
def loft(name,b,rings,omit=(),caps=True):
    v=A(rings);m,n=v.shape[:2];f=[]
    for i in range(m-1):
        for j in range(n):
            if (i,j) in omit:continue
            a=i*n+j;l=i*n+(j+1)%n
            d=v[i,j]-v[i+1,(j+1)%n];e=v[i,(j+1)%n]-v[i+1,j]
            f.extend([(a,l,l+n),(a,l+n,a+n)] if d@d<e@e else [(a,l,a+n),(l,l+n,a+n)])
    if caps:
        for i in (0,(m-1)*n):
            lo,hi=i,i+n-1
            while hi-lo>1:
                f.append((lo,lo+1,hi));lo+=1
                if hi-lo>1:f.append((lo,hi-1,hi));hi-=1
    add(name,b,v,f)
def tube(name,b,path,r,n=7,u=X,thin=1,inside=None):
    p=A(path,float);rings=[]
    for c,t,s,d in zip(p,np.gradient(p,axis=0),np.broadcast_to(r,len(p)),np.broadcast_to(inside if inside is not None else thin,len(p))):
        w=unit(np.cross(unit(t),u));u=unit(np.cross(w,t))
        rings.append([c+s*(cos(a)*u+(d if sin(a)>0 else thin)*sin(a)*w) for a in angles(n)])
    loft(name,b,rings)
def ellipse(x,y,z,rx,ry,n):return [[x+rx*sin(a),y-ry*cos(a),z] for a in angles(n)]
def bell():
    rng=np.random.default_rng(430)
    n=64
    tip=A([52,0,9,47,100,81,12,105,66,4,0,13,31,86,0,55,18,0,66,80,40,7,0,48,
           97,62,7,89,101,0,37,48,0,0,12,103,54,10,5,0,19,64,100,35,51,3,78,0,
           20,46,0,11,15,20,81,53,0,13,44,0,69,101,25,9])
    tip=tip*.28
    tip[[3,4,5,21,22,32,33,45,46,57]]=[42,91,36,55,33,34,72,48,70,49]
    folds=[]
    for z,rx,ry,dep in [(0,472,393,40),(159,335,279,35),(221,290,242,31),(279,262,219,28),(350,243,202,26),(420,231,184,23),(590,210,166,19),(795,191,154,17),(937,183,146,14),(1037,152,128,9),(1070,141,111,4)]:
        row=[]
        for i,a in enumerate(angles(n)):
            t=z/1040
            phase=12*a+.65*sin(4*a+2*t)+1.4*t*sin(2*a)+.3*cos(7*a)
            wave=dep*(.75*cos(phase)+.31*sin(6*a-3*t)+.21*cos(18*a+2*t))
            h=tip[i] if z==0 else z+min(18,(1070-z)*.2)*sin(3*a+5*t)+rng.uniform(-5,5)
            drag=(tip[i]*1.06+37+41*sin(5*a+2)+22*cos(9*a)) if z==0 else 0
            if not z:
                drag+=42
                if i in (10,47,29):drag-=95
            a+=.035*sin(5*a+3*t)+(.016*sin(18*a) if z<280 else 0)
            row.append([(rx+wave-drag)*sin(a),-(ry+wave-drag*.78)*cos(a),h])
        folds.append(row)
    holes=set()
    # Six-sided openings narrow towards the two ends of the tear.
    for i,j,height in [(2,2,47),(4,7,30),(2,17,27),(3,24,43),(1,29,25),
                       (4,33,48),(3,37,29),(2,41,20),(4,46,33),(1,50,45),(3,56,28),(2,60,37),(4,63,41)]:
        holes.update([(i,j),(i,(j+1)%n)])
        tilt=rng.uniform(-12,12)
        for k,r in enumerate([.43,1,.27]):
            a,b=[folds[i+l][(j+k)%n] for l in range(2)]
            z=(a[2]+b[2])*.5+(k-1)*tilt+rng.uniform(-6,6)
            a[2]=z-height*r*.47
            b[2]=z+height*r*.53
    loft('Skirt',skirt,folds,holes,False)
    # Return the hem and each torn edge into a dark, continuous inner shroud.
    inner=A(folds) * [.94,.94,1];inner[0,:,2]+=4
    _,v,w,f=parts.pop()
    edges=set()
    for face in f:
        for a,b in zip(face,np.roll(face,1)):
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    ix=sorted({i for e in edges for i in e})
    rev={i:j for j,i in enumerate(ix)};m=len(ix)
    back=inner.reshape(-1,3)[ix].copy()
    patches=[]
    for a,b in edges:
        a,b=rev[a],rev[b];patches.extend([(a,b,b+m),(a,b+m,a+m)])
    # Keep one connected outside so the turned edges share the fold weights.
    ext={j:i for i,j in rev.items()}
    tab=A([ext[i] for i in range(m)]+list(range(len(v),len(v)+m)))
    inside=back[:n]*[.63,.63,.35]+[0,0,133]
    rim=[]
    for i in range(n):
        a,b=i+len(v),(i+1)%n+len(v)
        rim.extend([(a,b,b+m),(a,b+m,a+m)])
    add(['Skirt']*(len(f)+len(patches))+['Lining']*len(rim),skirt,
        np.vstack([v,back,inside]),np.vstack([f,tab[patches],rim]))
def torso():
    # The armholes share their loops with the sleeves, under a rolled collar.
    n=28
    rows=[]
    for z,rx,ry,dip in [(1033,146,113,0),(1070,166,138,4),(1110,184,147,16),
            (1148,179,143,32),(1188,179,142,39),(1228,182,144,45),(1265,186,148,51),
            (1300,195,152,55),(1344,198,154,65),(1391,203,149,70),(1430,190,147,74),
            (1461,161,142,78),(1490,136,135,105),(1513,112,123,136),(1516,99,109,153),
            (1502,85,91,161),(1455,74,68,145)]:
        row=[]
        for a in angles(n):
            front=max(cos(a),0)
            h=z-dip*front**2*(1-.82*abs(sin(a)))
            h+=sin(2*a+z*.017)*min(dip*.19,12)
            # Keep the inner turn under a rotated jaw, leave the outer roll high.
            h-=min(1,max(0,(z-1440)/61))*(12+6*max(-cos(a),0))
            q=h-abs(sin(a))*141
            flow=(4*sin(7*a+.01*z)+5*sin(4*a-.014*z))
            fold=16*exp(-((q-1165)/22)**2)+11*exp(-((q-1256)/24)**2)-7*exp(-((q-1204)/28)**2)
            r=(flow+((.62+abs(sin(a)))*fold+8*cos(10*a+.007*z)*exp(-((z-1085)/60)**2))*front**2)*min(1,(z-1033)/65)
            if z>=1461:
                r=flow+6*sin((h-1033)*.056-2*a+sin(a*4))+9*front**2*cos((h-abs(sin(a))*92)*.060)
                if z in (1516,1502,1513):h+=max(0,-cos(a)*1.48)**.6*{1516:23,1502:29,1513:13}[z]
            row.append([(rx+r)*sin(a),-(ry+r)*cos(a)-max(z-1430,0)*.33,h])
        rows.append(row)
    rows.append(ellipse(0,0,1270,79,64,n))
    holes={(i,j) for i in range(6,11) for c in (7,21) for j in range(c-2,c+2)}
    loft('Wrap',chest,rows,holes)
    _,v,w,f=parts.pop()
    mat=['Wrap']*len(f);v=list(v);f=list(f)
    seam=[]
    for side,s in [('R',-1),('L',1)]:
        ua='B_'+side+'_UpperArm'
        c=7 if s>0 else 21
        ring=[6*n+c]+[6*n+c+s*j for j in (1,2)]+[n*i+c+2*s for i in range(7,12)]
        ring+=[11*n+c+s*j for j in (1,0,-1,-2)]+[i*n+c-2*s for i in range(10,5,-1)]+[6*n+c-s]
        # Fit the seam as a rounded armhole, turn the weft over the arm.
        for j,k in enumerate(ring):
            a=j*2*pi/18
            h=1351-99*cos(a)
            v[k]=A([s*(153+22*cos(a)-12*sin(a)**2),83*sin(a),h])
            w[k]=mix(ch,ua,.16-.06*cos(a))
        seam.extend(ring)
        for l,r,weight in [(21,77,.53),(62,79,.74),(105,82,.93),(149,79,1),(168,80,1)]:
            nxt=[]
            for j,a in enumerate(angles(18)):
                t=max(0,1-l/156)
                # The inside seam is lower than the shoulder cap in the bind pose.
                z=1390-l-t*69*cos(a)
                rad=r+(4*sin(4*a+l*.019)+5*cos(3*a-l*.03))*(1-t)
                x=171-rad*cos(a)*(1-.15*t)
                if l<135:seam.append(len(v))
                nxt.append(len(v));v.append([s*x,rad*sin(a),z])
                w.append(mix(ch,ua,weight))
            for j,k in enumerate(nxt):
                f.extend([(ring[j-1],ring[j],k),(k,nxt[j-1],ring[j-1])])
                mat.extend([side+'Sleeve']*2)
            ring=nxt
        # Follow a rounded elbow into the flare, then turn the lip inward.
        # All rows share vertices, including the borders between materials.
        elbow=A([171*s,0,1093])
        def course(row,weight,material):
            nonlocal ring
            nxt=list(range(len(v),len(v)+18))
            v.extend(row);w.extend(weight)
            for j,k in enumerate(nxt):
                f.extend([(ring[j-1],ring[j],k),(k,nxt[j-1],ring[j-1])])
                mat.extend([side+material]*2)
            ring=nxt
        for j in range(1,6):
            t=j/5
            z=pi*t*.5
            row=[]
            for a in angles(18):
                outer=sin(a)
                radius=80+6*t+(4+3*t)*sin(4*a-4*t)+3*cos(5*a+3*t)
                radius-=13*max(0,-outer)*sin(pi*t)**2
                y=-132*t*t+radius*outer*cos(z)
                h=129*(1-t)**2-radius*outer*sin(z)-17*t*t*(1+outer)
                row.append(elbow+[-s*radius*cos(a),y,h])
            course(row,[{'Bend'+side+str(j):1.}]*18,'Sleeve')
        for j,(l,r,drop) in enumerate([(152,93,36),(174,97,54),(190,101,72),(205,102,85),
                                        (201,90,81),(182,79,61),(153,56,35),(118,36,3)]):
            row=[];wt=[]
            for a in angles(18):
                outer=sin(a)
                width=r+5*sin(4*a-4+.045*(l-132))+4*cos(5*a+3)
                lower=[124,121,130,148,164,168,158,124][j]
                length=l+3*cos(3*a)-max(0,outer)**2*(l-lower)
                row.append(elbow+[-s*width*cos(a),-length,-width*outer-drop*(1+outer)-21*max(0,outer)**4])
                wt.append(mix('Cuff'+side,'Low'+side,(1093-row[-1][2]-134)/165))
            course(row,wt,'Cuff' if j<4 else 'Inside')
        for j in range(1,len(ring)-1):
            f.append((ring[0],ring[j],ring[j+1]));mat.append(side+'Inside')
    # Fair the shared rings into the shoulder cap in the raised bind silhouette.
    v=A(v)
    links=[set() for x in v]
    for i,j,k in f:
        links[i].update([j,k]);links[j].update([i,k]);links[k].update([i,j])
    for step in range(4):
        v[seam]=.35*v[seam]+.65*A([np.mean(v[list(links[j])],0) for j in seam])
    arm=np.unique(A(f)[np.char.endswith(A(mat),'Sleeve')])
    x,y,z=v[arm].T
    v[arm,0]+=np.sign(x)*np.clip((152-abs(x))/35,0,1)*37*np.exp(-((z-1244)/94)**2-(y/67)**2)
    # Drop unused vertices inside the two openings.
    ids,inv=np.unique(A(f).ravel(),return_inverse=True)
    parts.append((mat,A(v)[ids],[w[i] for i in ids],inv.reshape(-1,3)))
    loft('Belt',pel,[[[(157+6*cos(t))*sin(a),-(133+6*cos(t))*cos(a),1042+6*sin(t)+6*sin(a)] for a in angles(20)] for t in np.linspace(0,2*pi,6)],caps=False)
    for s in (-1,1):
        tube('Ends',cord[int(s>0)],[(12,-141,1044),(12+s*9,-156,1010),(16+s*15,-168,946),(15+s*22,-177,866+s*24),(12+s*22,-179,845+s*24),(10+s*23,-179,837+s*24)],[5,5,5,4.6,6,3],6)
    tube('Knot',pel,[(0,-135,1043),(3,-145,1033),(24,-151,1036),(29,-143,1047),(11,-142,1050),
                     (6,-154,1048),(18,-156,1032),(19,-140,1030)],6,6)
def locks():
    for j in range(-5,6):
        s=j/5
        end=1287+abs(j)*23+16*sin(j*2.7+.3)+(34 if j in (-3,1) else 0)
        width=[11,13,12,16,15,12,15,13,16,12,11][j+5]
        path=[(s*50,-47,1751-21*s*s),(s*59,-8-18*s*s,1752-16*s*s+2*sin(j*4)),
              (s*71,37-35*s*s,1714),(s*83,49-40*s*s,1665),(s*83,36-44*s*s,1619),
              (s*80,27-39*s*s,1590),(s*78,47-23*s*s,1556-16*s*s),
              (s*77,82-13*s*s,1538-16*s*s),(s*76,113-8*s*s,1511-12*s*s),
              (s*77+4*sin(j),132-6*s*s,1466),(s*72+6*sin(j*3),148-14*s*s,.5*end+725),
              (s*59+8*sin(j*4),159-21*s*s+2*cos(j*4),end)]
        tube('Hair',lambda v:along([(lock,1457),(drape,1505),(nape,1560),(crown,1610)],v[2]),path,
             width*A([.15,.85,1.02,1.08,1.03,1.02,1.09,1.17,1.09,1,.8,.22]),6,X,.78,
             [.78,.78,.78,.78,.88,1.14,31/width,18/width,1.1,1,.78,.78])

def arms(side,s):
    b='B_'+side+'_'
    cl=bone(b+'Clavicle',ch,[s*60,0,1420])
    shoulder=A([s*171,0,1390]);elbow=shoulder-Z*297
    ua=bone(b+'UpperArm',cl,shoulder)
    fa=bone(b+'Forearm',ua,elbow)
    tw=bone(b+'ForearmTwist',fa,elbow-Y*138)
    wrist=elbow-253*Y
    hand=bone(b+'Hand',tw,wrist)
    for j in range(1,6):bone('Bend'+side+str(j),fa,elbow)
    bone('Cuff'+side,fa,elbow)
    bone('Low'+side,fa,elbow)
    flap=bone('Shreds'+side,fa,elbow+[s*6,-151,-261])
    for j,(x,y,width,h) in enumerate([(6,143,40,522),(55,155,27,421),(-47,153,21,393)]):
        h+=16*sin(7*j+s)
        rows=[]
        for i,(drop,factor) in enumerate([(228,.54),(257,.88),(284,1),(315,.9),(.45*h+161,.67),(h-29,.48),(h,.26)]):
            t=(drop-228)/(h-228)
            center=elbow+[s*(x+18*t+5*sin(t*5+j)),-y+46*t+5*sin(6*t+j),-drop+22*(j>0)*(1-t)]
            row=[]
            for l,thickness in [(-1,0),(-.39,-1),(1,-.38),(1,.65),(-.27,1),(-1,.54)]:
                dx=width*l*factor
                row.append(center+[s*dx,thickness*(12 if i==0 else 9 if i==1 else min(7,width*.23)*factor)+dx*(.33*sin(j*4+t*4)),
                                   (8*sin(i*3+l*2)*factor if i>1 else 0)+(16*sin(4*l+j) if i==6 else 0)])
            rows.append(row)
        loft(side+'Tails',flap,rows)
        # Match the rim blend at the roots and let only the free ends swing.
        for i,k in enumerate([0,.01,.09,.46,.74,.92,1]):
            for n in range(6):
                blend=parts[-1][2][6*i+n]
                blend.clear()
                low=np.clip((1093-rows[i][n][2]-134)/165,0,1)
                blend.update({'Low'+side:low*(1-k),'Cuff'+side:(1-low)*(1-k),flap:k})
    for name,p,v in [('Thigh',pel,[s*74,0,960]),('Calf',b+'Thigh',[s*74,-20,500]),('Foot',b+'Calf',[s*74,0,67])]:bone(b+name,p,v)
    if s<0:bone('Dagger',hand,wrist-86*Y)
def dagger():
    rings=[]
    for h,w,d in [(64,17.4,17.4),(0,17.4,17.4),(-56,17.4,17.4),(-64,18,18)]:
        rings.append(ellipse(0,0,h,w,d,12))
    loft('Haft','Dagger',rings)
    loft('Pommel','Dagger',[ellipse(0,0,h,r,r,10) for h,r in [(61,16),(69,21),(83,19),(90,12)]])
    tube('Guard','Dagger',[[x,0,-68+abs(x)*.08] for x in [-53,-45,-21,0,21,45,53]],[5,9,8,13,8,9,5],7,Y)
    blade=[]
    for z,w,d in [(-74,29,8),(-89,32,9),(-239,29,7),(-283,26,7),(-430,18,5),(-535,1,1)]:
        blade.append([[x*w,y*d,z+(20*x+13*y if z==-283 else 0)] for x,y in [(1,0),(.72,.58),(0,1),(-.72,.58),(-1,0),(-.72,-.58),(0,-1),(.72,-.58)]])
    loft('Blade','Dagger',blade)
def build(label,things,targets):
    v=[];f=[];ids=[];ws=[];names=list(bones)
    for name,points,weights,faces in things:
        f.extend(faces+len(v));v.extend(points);ws.extend(weights);ids.extend(name if isinstance(name,list) else [name]*len(faces))
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(A(v)/1000,[],f)
    obj=bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(obj)
    for k in sorted(set(ids)):
        mesh.materials.append(bpy.data.materials.get(k) or bpy.data.materials.new(k))
    for poly,k in zip(mesh.polygons,ids):poly.material_index=mesh.materials.find(k);poly.use_smooth=True
    for name in names:obj.vertex_groups.new(name=name)
    for i,w in enumerate(ws):
        for k,r in w.items():
            if r>0:obj.vertex_groups[k].add([i],float(r),'REPLACE')
    bm=bmesh.new();bm.from_mesh(mesh)
    if label=='Wight':
        edges=[e for e in bm.edges if e.is_boundary and e.link_faces[0].material_index!=mesh.materials.find('Belt')]
        filled=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']
        for face in filled:face.material_index=mesh.materials.find('Lining')
        bmesh.ops.triangulate(bm,faces=filled)
        assert not any(e.is_boundary and e in edges for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh);bm.free();mesh.update()
    def save(geo,level):
        pos=A([v.co[:] for v in geo.vertices]);tri=A([p.vertices[:] for p in geo.polygons])
        w=np.zeros((len(pos),len(names)))
        for v in geo.vertices:
            for g in v.groups:w[v.index,g.group]=g.weight
        assert w.sum(1).min()>0
        mats=A([mesh.materials[p.material_index].name for p in geo.polygons])
        np.savez(P/f'work/{label}{level}.npz',v=pos,f=tri,w=w,m=mats)
        print(label,level,len(tri))
    save(mesh,0)
    if 'quick' not in sys.argv:
        mod=obj.modifiers.new('test collapse','DECIMATE');mod.use_collapse_triangulate=True
        for i,n in enumerate(targets,1):
            mod.ratio=n/len(mesh.polygons);dg=bpy.context.evaluated_depsgraph_get();bpy.context.view_layer.update()
            m=obj.evaluated_get(dg).data
            save(m,i)
        obj.modifiers.remove(mod)
sys.path.insert(0,str(P/'scripts'))
import anatomy
bell();torso();locks();arms('R',-1);arms('L',1)
anatomy.make(add,bone,throat,along,parts)
n=len(parts);dagger()
build('Wight',parts[:n],[3890,1410,725,1200,1000,600,350])
build('Knife',parts[n:],[177,88,42])
import json
(P/'work/bones.json').write_text(json.dumps({k:[p,(v/1000).tolist()] for k,(p,v) in bones.items()}))
assert len(bones)<=110
