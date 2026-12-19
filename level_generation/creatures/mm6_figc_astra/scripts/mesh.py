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
    V.append(Vector((x,y,1765-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1765-loc[2])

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
    me=bpy.data.meshes.new("Enroth | Chain fighter")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("FighterChain",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Dome':.335,'Cheek':.335,'Crest':.26,'Rivet':.29,'Rim':.32,'Nasal':.42,'Window':.09,
              'Mail':.22,'Lining':.075,'Collar':.22,'Sash':.365,'Binding':.195,'Trim':.135,
              'Sleeve':.215,'Belt':.122,'Brass':.51,'Tabard':.32,'Hem':.24,'Sole':.09,
              'Scabbard':.50,'Grip':.125,'Lip':.43,'Horn':.325,'Strap':.11,'Steel':.39,
                            'Pupil':.006,'Iris':.093,'Limbus':.032,'Lash':.09,'Brow':.18,'Eye':.56,'Nail':.475}.get(name,.43)
        m.diffuse_color=(tone,)*3+(1,)
        m.roughness=.2 if name in ('Eye','Limbus','Iris','Pupil') else .38 if name in ('Dome','Cheek','Rim','Crest','Nasal','Rivet','Brass','Steel') else .74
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
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def close(row,name='Lining'):
    sharp(row,True)
    if len(row)%2:
        face(name,*row[:3])
        row=row[2:]+row[:1]
    cap(row,name)

def strip(rows,tags,edges=()):
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        join(a,b,tags[j],True)
    for j in edges: sharp(rows[j],True)

def fastener(quad,radius=4.5,key=None,clasp=False,fraction=.5):
    """Raise the fastener on the surface of an existing panel. The four corners stay shared."""
    ix=next(i for i in reversed(range(len(F))) if set(F[i])==set(quad))
    tag=parts.pop(ix)
    F.pop(ix)
    a,b,c,d=[V[i] for i in quad]
    p=((a+b)*(1-fraction)+(c+d)*fraction)*.5
    u=(a-b-c+d).normalized()
    n=u.cross(a+b-c-d).normalized()
    if n.dot(Vector((p.x,p.y,0)))<0:n=-n
    v=n.cross(u)
    if v.dot(a+b-c-d)<0:v=-v
    if clasp:
        def rect(w,h,depth):
            return [xyz(p+n*depth+u*w*x+v*h*y) for x,y in [(1,1),(-1,1),(-1,-1),(1,-1)]]
        rim=rect(radius,9,3.8)
        hole=rect(radius-3,6,3.8)
        join(list(quad),rim,tag,True)
        join(rim,hole,'Brass',True)
        sharp(rim,True)
        sharp(hole,True)
        face(tag,*hole)
        return
    row=ring(6,lambda t:p+radius*(u*cos(t+pi/3)+v*sin(t+pi/3)))
    join(list(quad),row,tag,True)
    sharp(row,True)
    pin=xyz(p+n*radius*.58)
    if key:marks[key]=pin
    for i,k in enumerate(row):face('Rivet',row[i-1],k,pin)
