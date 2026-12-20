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
    V.append(Vector((x,y,1718-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1718-loc[2])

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

colors=dict(Dome='acb1bc',Band='828589',Lip='ac6455',Eye='d9cebb',Pupil='170f0b',Limbus='301812',
    Iris='734125',Lash='613e2d',Brow='492f20',Nostril='542819',Lid='c28261',Face='cb916e',Arm='cc9471',Beard='493023',Rivet='de9d42',
    Coif='686973',Mail='55535b',KneeMail='97979a',Binding='65442e',Belt='473128',Gold='de9e37',Gusset='322c2e',Glove='473632',
    Tabard='e8ded3',Panel='e8ded3',Dye='3858a0',Blue='3858a0',Lining='544545',Sole='48332b',Strap='634333')
metal={'Steel','Dome','Band','Crest','Rim','Gold','Rivet','Lames','Plate','Buckle','Blade','Knuckle'}

def build():
    me=bpy.data.meshes.new("Harmondale | Swordsman")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("M406",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        m.diffuse_color=tuple((c/255)**2.2 for c in bytes.fromhex(colors.get(name,'a8abb0')))+(1,)
        m.roughness=.35 if name in metal else .78
        me.materials.append(m)
    for f,name in zip(me.polygons,parts):
        f.use_smooth=True
        f.material_index=me.materials.find(name)
    for e in me.edges:
        e.use_edge_sharp=e.key in creases
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def finish(me,work,lower):
    # Limit the bend of adjacent triangles while retaining the editable quad loops.
    import subprocess,fairing
    smooth={'Dome','Coif','Arm','Tabard','Panel','Blue','Dye','Mail','Face','Beard','Brow'}
    def snapshot():
        ts=[t for t in me.loop_triangles if parts[t.polygon_index] in smooth]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([{'Beard':'Face','Brow':'Face','Blue':'Panel','Dye':'Tabard'}.get(parts[t.polygon_index],parts[t.polygon_index]) for t in ts]))
    for repeat in range(5):
        v,t,tags=snapshot()
        groups=fairing.pairs(v,t,tags,creases)
        if repeat:
            stats=fairing.angles(v,t,groups)
            if all(g['over_35']==0 for g in stats.values()):break
        free=sorted(set(t.flat)-{k for f,n in zip(F,parts) if n in {"Pupil","Iris","Eye","Lash","Lid","Limbus","Lip"} for k in f})
        free=[i for i in free if i in lower]
        np.savez(work/'form.npz',v=v,tri=t,tags=tags,sharp=sorted(creases),free=free)
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=60)
        for k,pos in zip(free,np.load(work/'form.npy')[free]):
            V[k]=Vector(pos)
            me.vertices[k].co=V[k]/1000
        me.update()
        me.calc_loop_triangles()
    v,t,tags=snapshot()
    stats=fairing.angles(v,t,fairing.pairs(v,t,tags,creases))
    print('angles',stats)
    return stats


def stud(index,radius,tag='Rivet',name=None):
    """Replace a quadrilateral by a domed rivet and the surrounding metal."""
    f=F[index]
    p,q,r,s=[V[k] for k in f]
    u=((q-p)+(r-s)).normalized()
    n=(r-p).cross(s-q).normalized()
    c=(p+q+r+s)*.25
    if n.dot(c-Vector((0,-13,1510)))<0:n=-n
    v=(((s-p)+(r-q))*.5)
    v=(v-u*v.dot(u)).normalized()
    edge=ring(6,lambda a:c+radius*(u*cos(a-2.6)+v*sin(a-2.6)))
    top=xyz(c+n*.74*radius)
    if name:marks[name]=top
    sharp(edge,True)
    base=parts[index]
    F[index]=(f[0],edge[0],edge[1],f[1])
    face(base,f[1],edge[1],edge[2])
    face(base,f[1],edge[2],edge[3],f[2])
    face(base,f[2],edge[3],edge[4],f[3])
    face(base,f[3],edge[4],edge[5])
    face(base,f[3],edge[5],edge[0],f[0])
    for i,k in enumerate(edge):face(tag,top,edge[i-1],k)
