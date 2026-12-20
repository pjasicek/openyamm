"""Surface construction in millimetres. Vertical stations are measured down from the crown."""
from math import sin, cos, pi, tau, exp, sqrt, radians
from collections import Counter
import numpy as np
from mathutils import Vector
import bpy
import bmesh

from pathlib import Path
import json
P=Path(__file__).resolve().parents[1]
work=P/'work'
H=1698.41
sections={}
V, F, parts, creases = [], [], [], set()
marks={}
def pt(x,y,d):
    V.append(Vector((x,y,H-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],H-loc[2])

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
    me=bpy.data.meshes.new("Veiled townswoman")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("M372",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.146,'Bodice':.23,'Sleeve':.23,'Skirt':.23,'Seam':.20,'Hem':.21,
              'Nostril':.064,'Pupil':.006,'Iris':.158,'Limbus':.026,'Lash':.045,'Brow':.139,'Lip':.23,'Nail':.54,
              'Bead':.045,'Necklace':.045,'Eye':.63,'Veil':.57,'Roll':.58,'Lining':.52,'Cord':.47,
              'Shoe':.20,'Sole':.12,'Stone':.077,'Gold':.56,'Stocking':.26,'Underskirt':.15}.get(name,.42)
        m.diffuse_color=(tone,)*3+(1,)
        m.roughness=.2 if name in ('Eye','Limbus','Iris','Pupil','Bead','Necklace') else .74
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
    # Blender may choose the lining as outside at a folded lip. Orient each closed volume independently.
    left=set(bm.faces)
    while left:
        shell=[left.pop()]
        for f in shell:
            for e in f.edges:
                for other in e.link_faces:
                    if other in left:
                        shell.append(other)
                        left.remove(other)
        if sum(f.calc_area()*f.normal.dot(f.calc_center_median()) for f in shell)<0:
            bmesh.ops.reverse_faces(bm,faces=shell)
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj

def row(points):
    return [xyz(p) for p in points]

def sweep(rows,name,closed=True):
    for a,b in zip(rows,rows[1:]):join(a,b,name,closed)

def tube(points,r,name='Gold',n=4,loop=False,twist=0):
    path=list(map(Vector,points))
    rails=[]
    u=Vector((0,0,1))
    for j,c in enumerate(path):
        axis=(path[(j+1)%len(path) if loop else min(j+1,len(path)-1)]-path[j-1 if loop or j else 0]).normalized()
        if abs(u.dot(axis))>.99:u=axis.orthogonal()
        v=axis.cross(u).normalized()
        u=v.cross(axis)
        rails.append(ring(n,lambda a:c+r*(cos(a+twist*j)*u+sin(a+twist*j)*v)))
    sweep(rails+rails[:int(loop)],name)
    if not loop:
        for a in (rails[0],rails[-1]):cap(a,name)
    return rails

def pearl(p,r,name):
    # Split the octahedron on the sphere. All three principal outlines are regular octagons.
    start=len(V)
    poles=[xyz(Vector(p)+r*Vector(d)) for d in np.vstack((np.eye(3),-np.eye(3)))]
    mid={}
    for i in [0,3]:
        for j in [1,4]:
            for k in [2,5]:
                tri=[]
                for a,b in [(i,j),(j,k),(k,i)]:
                    if (a,b) not in mid:
                        halfway=(V[poles[a]]+V[poles[b]])*.5-Vector(p)
                        mid[a,b]=xyz(Vector(p)+r*halfway.normalized())
                    tri.append(mid[a,b])
                if name=='Bead':
                    ray=sum((V[t]-Vector(p) for t in tri),Vector())
                    center=xyz(Vector(p)+r*ray.normalized())
                    for l in range(3):face(name,center,tri[l],tri[l-1])
                else:face(name,*tri)
                for l,node in enumerate((i,j,k)):face(name,poles[node],tri[l],tri[l-1])
    sections.setdefault('jewels',[]).append(list(range(start,len(V))))
    assert len(V)-start==(26 if name=='Bead' else 18)

def bead(p,r,name,axis=(0,0,1),n=5):
    c=Vector(p)
    w=Vector(axis).normalized()
    u=w.orthogonal().normalized()
    v=w.cross(u)
    rings=[ring(n,lambda a:c+r*(.39*s*w+.94*(cos(a+q)*u+sin(a+q)*v))) for s,q in [(-1,0),(1,pi/n)]]
    sweep(rings,name)
    for rail,s in zip(rings,(-1,1)):
        tip=xyz(c+s*r*w)
        for i,k in enumerate(rail):face(name,k,rail[(i+1)%n],tip)
    sections.setdefault('jewels',[]).append(list(range(rings[0][0],len(V))))
    return rings
