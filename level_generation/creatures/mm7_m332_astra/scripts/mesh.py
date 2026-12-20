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
    V.append(Vector((x,y,1750-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1750-loc[2])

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
    me=bpy.data.meshes.new("Harmondale | Elven villager")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("Elf",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.14,'Seam':.184,'Brow':.152,'Lip':.335,'Vest':.24,'Trim':.16,'Tie':.07,'Tail':.14,
              'Wrap':.19,'Band':.17,'Sheath':.08,'Grip':.125,'Lace':.09,'Belt':.15,'Brass':.53,
              'Trousers':.39,'Shoe':.17,'Sole':.09,'Pupil':.006,'Iris':.126,'Limbus':.035,
              'Lash':.17,'Eye':.56,'Nail':.475}.get(name,.43)
        m.diffuse_color=(tone,)*3+(1,)
        m.roughness=.21 if name in ('Eye','Limbus','Iris','Pupil') else .34 if name=='Brass' else .74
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


def finish(me,work):
    # Limit the bend of adjacent triangles while retaining the editable quad loops.
    import subprocess,sys,fairing
    smooth={'Hair','Neck','Trousers','Arm','Chest','Tail'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t=="Hair" for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Face' and (z>=1648 or z<=1540 or (abs(x)>30 and z<1607))):
            smooth_polygons.add(f.index)
        elif len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    for repeat in range(9):
        v,t,tags=snapshot()
        groups=fairing.pairs(v,t,tags,creases)
        if repeat:
            stats=fairing.angles(v,t,groups)
            if all(g['over_35']==0 for g in stats.values()):break
        free=sorted(set(t.flat))
        np.savez(work/'form.npz',v=v,tri=t,tags=tags,sharp=sorted(creases),free=free)
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=60)
        for k,pos in zip(free,np.load(work/'form.npy')[free]):
            V[k]=Vector(pos)
            me.vertices[k].co=V[k]/1000
        me.update()
        me.calc_loop_triangles()
    target=max(a.co.z for a in me.vertices)
    for k,a in enumerate(me.vertices):
        a.co.z+=(1.75-target)*max(0,(a.co.z-1.66)/(target-1.66))
        V[k]=a.co*1000
    me.update()
    me.calc_loop_triangles()
    v,t,tags=snapshot()
    stats=fairing.angles(v,t,fairing.pairs(v,t,tags,creases))
    print('angles',stats)
    return stats

def flow(x,y,d):
    # Curved furrows converge on the tie. Avoid radial ridges from the crown.
    u=x/(1+max(0,y-18)*.004)
    a=.154*u+1.11*sin(y*.027+u*.021)+.4*sin(u*.072-y*.014)
    b=.147*(d-105)-.052*y+1.55*sin(.021*y+.013*x)
    w=min(1.,max(0.,(d-39)/60))*min(1.,max(0.,(abs(x)-19)/42))
    g=np.clip((y-28)/48,0,1)
    c=10*np.arctan2(x,156-d)+1.62*sin(.031*d+.012*x)+.7
    v=Vector((.85,.21,.03))*sin(a)*(1-w)+Vector((0,-.31,-.85))*sin(b)*w
    t=Vector((156-d,0,-x)).normalized()*sin(c)
    return (cos(a)*(1-w)+cos(b)*w)*(1-g)+cos(c)*g,v.lerp(t,g)

def comb(me):
    # Follow the same wave field as the sculpt, with a tighter curl on the temple.
    normals=[n.vector.copy() for n in me.corner_normals]
    # Average the large facial planes across changes of edge density, avoiding the lids and lip rim.
    adj=[[] for v in me.vertices]
    for e in me.edges:
        a,b=e.vertices
        adj[a].append(b)
        adj[b].append(a)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(3):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1500 or 735<V[k].z<965 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1750-z
            y+=18
            n=normals[j]
            if tag=='Hair':
                _,grad=flow(x,y,d)
                n=n.lerp(soft[k],.39).normalized()
                delta=grad*.305
            elif tag in ('Brow','Face','Neck'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                zone=max(zone,np.clip((111-d)/10,0,1))
                if d>190:zone*=1-.94*np.clip((d-190)/12,0,1)
                if zone>0:
                    normals[j]=n.lerp(soft[k],.86*zone).normalized()
                continue
            elif tag=='Trousers':
                if 767<z<932:
                    normals[j]=n.lerp(soft[k],.52*exp(-((z-848)/57)**2)).normalized()
                    continue
                phase=.10*z-.037*abs(x)+.011*y
                delta=Vector((0,0,.24*sin(phase)*(exp(-((z-480)/65)**2)+exp(-((z-160)/60)**2))))
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    me.normals_split_custom_set(normals)
    me.update()
