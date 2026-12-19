"""Surface construction in millimetres. Vertical stations are measured down from the crown."""
from math import sin, cos, pi, tau, exp, sqrt, radians
from collections import Counter
import numpy as np
from mathutils import Vector
import bpy
import bmesh

V, F, parts, creases = [], [], [], set()
marks = {}
def pt(x,y,d):
    V.append(Vector((x,y,1686-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1686-loc[2])

def face(name,*indices):
    ids=tuple(dict.fromkeys(indices))
    if len(ids)>2:
        assert len(ids)<=4
        F.append(ids)
        parts.append(name)

def sharp(ids,closed=False):
    for a,b in zip(ids,ids[1:]+ids[:int(closed)]):
        creases.add(tuple(sorted((a,b))))

def join(a,b,name,closed=False):
    """Connect two rails, preserving edge flow at transitions in density."""
    if closed:
        a=a+a[:1]
        b=b+b[:1]
    i=j=0
    m,n=len(a)-1,len(b)-1
    while i<m or j<n:
        u=(i+1)/m if i<m else 2
        v=(j+1)/n if j<n else 2
        if abs(u-v)<0.51/max(n,m):
            face(name,a[i],a[i+1],b[j+1],b[j])
            i+=1
            j+=1
        elif u<v:
            face(name,a[i],a[i+1],b[j])
            i+=1
        else:
            face(name,a[i],b[j+1],b[j])
            j+=1

def cap(a,name):
    n=len(a)
    for i in range((n-1)//2):
        face(name,a[i],a[i+1],a[n-2-i],a[n-1-i])

def ring(n,func):
    return [xyz(func(tau*i/n)) for i in range(n)]

def mirror(start,first,ids=None):
    if ids is None: ids={}
    for i in range(start,len(V)):
        v=V[i]
        ids[i]=xyz(Vector((-v.x,v.y,v.z))) if abs(v.x)>0.0001 else i
    for name,f in zip(parts[first:], F[first:]):
        face(name,*(ids.get(i,i) for i in reversed(f)))
    for a,b in list(creases):
        if a in ids and b in ids:
            sharp([ids[a],ids[b]])
    return ids

def fair(ids,weight,steps=1):
    links={i:set() for i in ids}
    for f in F:
        for i,j in zip(f,f[1:]+f[:1]):
            if i in links: links[i].add(j)
            if j in links: links[j].add(i)
    for _ in range(steps):
        new={i:V[i].lerp(sum((V[j] for j in adj),Vector())/len(adj),weight)
             for i,adj in links.items() if adj}
        for i,v in new.items(): V[i]=v

def build():
    me=bpy.data.meshes.new("Druidess | A pose")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("Druidess",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.076,'Brow':.13,'Lip':.218,'Pupil':.003,'Iris':.064,'Limbus':.015,
              'Lash':.039,'Eye':.60,'Nail':.54,'Leather edge':.14,'Bodice':.105,'Panel':.105,'Panel back':.085,
              'Cloak':.242,'Lining':.168,'Hood':.242,'Hood lining':.106,'Roll':.26,'Rim':.224,
              'Belt':.15,'Boot':.147,'Cuff':.186,'Bracer':.15,'Sole':.066,'Heel':.082,
              'Gold':.56,'Stud':.48,'Scroll':.66,'Armlet':.32}.get(name,.43)
        m.diffuse_color=(tone,)*3+(1,)
        m.roughness=.21 if name in ('Eye','Limbus','Iris','Pupil') else .74
        m.use_nodes=True
        bsdf=m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value=m.diffuse_color
        bsdf.inputs['Roughness'].default_value=m.roughness
        me.materials.append(m)
    for f,name in zip(me.polygons,parts):
        f.use_smooth=True
        f.material_index=me.materials.find(name)
    for e in me.edges:
        e.use_edge_sharp=e.key in creases
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # Recalc on a thin, concave hood can choose the lining as its outside.
    bm.normal_update()
    unseen=set(bm.faces)
    while unseen:
        stack=[unseen.pop()]
        group=[]
        while stack:
            f=stack.pop()
            group.append(f)
            for e in f.edges:
                for other in e.link_faces:
                    if other in unseen:
                        unseen.remove(other)
                        stack.append(other)
        if sum(f.normal.dot(f.calc_center_median())*f.calc_area() for f in group)<0:
            bmesh.ops.reverse_faces(bm,faces=group)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj



sections={}
def chain(rows,tags,edges=()):
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        join(a,b,tags[j],True)
    for j in edges: sharp(rows[j],True)

def finish(me,work,edged=False):
    import subprocess,fairing
    smooth={'Hair','Hood','Hood lining','Cloak','Lining','Panel','Panel back','Arm','Leg','Skin','Neck','Bodice','Face','Brow','Hand'}
    def snapshot(factor=1.):
        ts=[]
        tags=[]
        for t in me.loop_triangles:
            name=parts[t.polygon_index]
            if name not in smooth: continue
            x,y,z=t.center*(1000/factor)
            d=1686-z
            # Eyelid, nostril, lip borders and the small folds inside the finger webs.
            if name=='Face' and y<-65 and (114<d<156 and 8<abs(x)<52 or 157<d<214 and abs(x)<25):continue
            if name=='Hand' and (edged or max(t.vertices) in fingers):continue
            ts.append(list(t.vertices))
            tags.append('Skin' if name in ('Face','Neck','Brow','Arm','Leg','Hand') else name)
        return np.array([v.co[:] for v in me.vertices])*1000,np.array(ts),np.array(tags)
    fingers=set(sections['fingers'])
    def relax(v,t,tags):
        free=sorted(set(t.flat))
        np.savez(work/'form.npz',v=v,tri=t,tags=tags,sharp=sorted(creases),free=free,seams=sections.get("edging",[]))
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
        for k,pos in zip(free,np.load(work/'form.npy')[free]):
            me.vertices[int(k)].co=Vector(pos)/1000
        me.update()
        me.calc_loop_triangles()
    for repeat in range(4):
        v,t,tags=snapshot()
        groups=fairing.pairs(v,t,tags,creases)
        stats=fairing.angles(v,t,groups)
        if all(g['over_35']==0 for g in stats.values()) or repeat==3:break
        relax(v,t,tags)
    # Seat the finished flap against the front plane of the thighs, spanning the stance.
    for layer in ([] if edged else sections['Panel']):
        for row in layer:
            for k in row:me.vertices[k].co.y+=.0045
    peak=max(a.co.z for a in me.vertices)
    for a in me.vertices:
        a.co.z+=(1.686-peak)*np.clip((a.co.z-1.6)/(peak-1.6),0,1)
    me.update()
    me.calc_loop_triangles()
    ratio=1.0
    for k,a in enumerate(me.vertices):
        a.co*=ratio
        V[k]=a.co*1000
    me.update()
    v,t,tags=snapshot(ratio)
    return fairing.angles(v,t,fairing.pairs(v,t,tags,creases))

def polish(me):
    normals=[n.vector.copy() for n in me.corner_normals]
    adj=[[] for v in V]
    for e in me.edges:
        a,b=e.vertices
        adj[a].append(b)
        adj[b].append(a)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(3):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() for links,n in zip(adj,soft)]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1686-z
            n=normals[j]
            if tag in ('Face','Brow','Neck'):
                w=.85 if abs(x)>24 and d>153 or d<123 or y>-60 else .35
                if abs(x)<20 and d>208:w=.71
                n=n.lerp(soft[k],w)
            if tag in ('Skin','Arm','Leg','Hand'):n=n.lerp(soft[k],.38)
            if tag=='Hair':
                phase=.204*abs(x)+2.3*sin(.049*d+abs(x)*.012+.25*np.sign(x))+.34*sin(.073*d)+.05*y
                n=n.lerp(soft[k],.56)
                n+=Vector((np.sign(x),0,-.78*cos(.057*d+abs(x)*.009)))*(1.34*sin(phase)*max(0,-n.y))
            if tag=='Hood':
                seam=(d-257+abs(x)*.20)/17
                n.z+=.77*exp(-seam**2)*max(0,n.y)-.54*exp(-(seam-1.42)**2)*max(0,n.y)
            if tag=='Cloak':
                n.x+=.43*sin(x*.097+.006*z)*max(0,n.y)
            if tag=='Hood lining':
                # Carry the roll's forward normal partway round the lip above the parting.
                n=n.lerp(Vector((0,-1,0)),.08+.68*exp(-(x/54)**2-((y+93)/64)**2-(d/54)**2))
            if abs(x)<.001 and z>1380:n.x=0
            normals[j]=n.normalized()
    me.normals_split_custom_set(normals)
    me.update()
