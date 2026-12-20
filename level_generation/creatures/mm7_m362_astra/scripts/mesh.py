"""Surface construction in millimetres. Vertical stations are measured down from the crown."""
from math import sin, cos, pi, tau, exp, sqrt, radians
from collections import Counter
import numpy as np
from mathutils import Vector
import bpy
import bmesh

V, F, parts, creases = [], [], [], set()
marks = {}
flow_lines = {}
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
    me=bpy.data.meshes.new("MM7 | Human II")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n>=1)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("M362",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        from tones import shades
        tone=shades.get(name,.42)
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
    smooth={'Hair','Neck','Trousers','Sleeve','Arm','Turn','Shoe','Tunic','Skirt','Cuff','Shirt','Facing','Roll','Stripe','Boot','Collar'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t=="Hair" for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Hand' and 910<z<962) or (tag=='Face' and (z>=1608 or z<=1507 or (abs(x)>26 and z<1564))):
            smooth_polygons.add(f.index)
        elif tag in ('Face','Ear') and len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    adjusted=False
    for repeat in range(12):
        v,t,tags=snapshot()
        groups=fairing.pairs(v,t,tags,creases)
        if repeat:
            stats=fairing.angles(v,t,groups)
            if all(g['over_35']==0 for g in stats.values()):
                if adjusted:break
                # With the root smoothed into the forehead, comb the temples back and
                # taper the rear ridges. Ease the shoulder crest onto the outer puff.
                for k,point in enumerate(V):
                    x,y,z=point
                    if k in roots and y<-90 and z>1625:
                        point.y+=6.8*exp(-((abs(x)-37)/15)**2)*np.clip((z-1640)/19,0,1)*np.clip((1690-z)/20,0,1)
                    if k in roots and y>24 and 1485<z<1570:
                        phase=x*.272+.72*sin(.062*z)+.38
                        w=exp(-((z-1512)/21)**2)*min(1,(y-24)/19)
                        point.y+=3.4*w*cos(phase)
                        point.z+=w*(3*sin(phase)-2*cos(phase))
                    if abs(x)>214 and z>1340:
                        point.x+=np.sign(x)*6*np.clip((abs(x)-214)/63,0,1)*np.clip((z-1340)/45,0,1)
                        point.z-=4.6*exp(-((abs(x)-234)/22)**2)*np.clip((z-1430)/28,0,1)
                    me.vertices[k].co=point/1000
                adjusted=True
                me.update()
                me.calc_loop_triangles()
                continue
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
        a.co.z+=(1.70-target)*max(0,(a.co.z-1.49)/(target-1.49))
        V[k]=a.co*1000
    me.update()
    me.calc_loop_triangles()
    v,t,tags=snapshot()
    stats=fairing.angles(v,t,fairing.pairs(v,t,tags,creases))
    print('angles',stats)
    return stats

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
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1460 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=(1700-z)*1.07
            y+=33
            n=normals[j]
            if tag=='Hair':
                if k not in flow_lines:
                    if d<153:continue
                    a=np.arctan2(x,y)
                    t=Vector((cos(a),-sin(a),-.21))
                    delta=t*.52*sin(13*a+.084*d)
                    normals[j]=(n+delta-n.dot(delta)*n).normalized()
                    continue
                a,b,value=flow_lines[k]
                n=n.lerp(soft[k],.49).normalized()
                delta=(V[b]-V[a]).normalized()*(value*.74*np.sign(x))
                # Continue the separate ridges down to their tapered roots above the collar.
                t=np.clip((d-110)/75,0,1)*np.clip((y-28)/34,0,1)
                phase=x*.272+.72*sin(.062*z)+.38
                delta=delta.lerp(Vector((.98*sin(phase),0,.46*cos(phase))),t)
            elif tag in ('Roll','Stripe'):
                t=Vector((0,1,0))
                t=(t-n*n.dot(t)).normalized()
                a=np.arctan2(y-45,(abs(x)-212)*.64+(z-1333)*.74)
                delta=t*.52*sin(6*a)
            elif tag in ('Brow','Face','Neck'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if d>190:zone*=1-.94*np.clip((d-190)/12,0,1)
                if zone>0:
                    normals[j]=n.lerp(soft[k],.96*zone).normalized()
                if tag=='Face' and 20<abs(x)<66 and 136<d<208 and y<-16:
                    plane=Vector((x/62,(y+8)/84,.14*np.clip((169-d)/30,-1,1))).normalized()
                    f=min(1,(abs(x)-20)/12,(d-136)/12,(208-d)/12)
                    normals[j]=normals[j].lerp(plane,.64*f).normalized()
                continue
            elif tag=='Sleeve':
                a=np.arctan2(y-62,.92*(abs(x)-293)+.39*(z-1113))
                delta=Vector((-.9*sin(a)*np.sign(x),cos(a),-.4*sin(a)))*(.70*cos(6*a+.009*z))
            elif tag=='Trousers':
                phase=.10*z-.037*abs(x)+.011*y
                delta=Vector((0,0, .43*sin(phase)*(exp(-((z-589)/65)**2)+exp(-((z-160)/60)**2))))
            elif tag=='Tunic':
                t=.095*abs(x)+.034*z
                delta=Vector((.19*sin(t)*np.sign(x),0,.14*cos(1.6*t)))*exp(-((z-1140)/71)**2)
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    me.normals_split_custom_set(normals)
    me.update()
