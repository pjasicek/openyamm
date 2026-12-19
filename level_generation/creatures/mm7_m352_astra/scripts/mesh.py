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
    V.append(Vector((x,y,1800-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1800-loc[2])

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
    me=bpy.data.meshes.new("MM7 | Townsman")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag in ('Hair','Beard') for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    from locks import creases_lock
    creases.update(creases_lock)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("M352",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.106,'Forelock':.106,'Turn':.21,'Beard':.086,'Steel':.51,'Strap':.15,'Brow':.152,'Lip':.335,'Tunic':.285,'Collar':.32,'Skirt':.285,
              'Lining':.235,'Binding':.245,'Sleeve':.285,'Cuff':.30,'Belt':.15,'Brass':.53,
              'Trousers':.39,'Shoe':.17,'Sole':.09,'Pupil':.006,'Iris':.066,'Limbus':.035,
              'Lash':.17,'Eye':.41,'Nail':.475}.get(name,.43)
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
    import subprocess,fairing
    smooth={'Hair','Beard','Neck','Trousers','Tunic','Arm','Sleeve','Shoe','Skirt','Cuff','Collar'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t in ("Hair","Beard") for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Face' and (z>=1555 or z<=1440 or (abs(x)>30 and z<1508))):
            smooth_polygons.add(f.index)
        elif tag=='Face' and len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    for repeat in range(7):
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
        a.co.z+=(1.65-target)*max(0,(a.co.z-1.56)/(target-1.56))
        V[k]=a.co*1000
    me.update()
    me.calc_loop_triangles()
    v,t,tags=snapshot()
    stats=fairing.angles(v,t,fairing.pairs(v,t,tags,creases))
    print('angles',stats)
    return stats

def flow(x,y,d):
    # Twelve broad paths across the crown, curving towards the nape.
    a=abs(x)
    theta=np.arctan2(a,max(6,104-d))
    sweep=theta*19+.031*y+.64*sin(.073*y+.01*a)
    side=.189*d-.091*y+.69*sin(.064*y+.04*d)
    f=np.clip((d-39)/42,0,1)*np.clip((a-47)/34,0,1)
    back=np.clip((y-12)/32,0,1)*np.clip((d-38)/36,0,1)
    lock=.232*x+.018*d+.89*sin(.052*d+.026*x)
    v=Vector((np.sign(x)*cos(theta),.19,-sin(theta)))*sin(sweep)
    w=Vector((0,-.52,-1))*sin(side)
    return ((1-f)*cos(sweep)+f*cos(side))*(1-back)+back*cos(lock),v.lerp(w,f).lerp(Vector((1,0,-.16))*sin(lock),back)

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
    for _ in range(5):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1280 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1650-z
            y+=20
            n=normals[j]
            if tag in ('Hair','Beard'):
                if tag=='Beard':
                    # Smooth the line from sideburn to moustache and the lips' outer corners.
                    normal=soft[k]
                    if abs(x)>17 and y<5:
                        plane=Vector((x/65,(y+1)/86,.14*np.clip((z-1494)/30,-1,1))).normalized()
                        normal=normal.lerp(plane,.93*np.clip((z-1441)/28,0,1)*np.clip((-y+12)/12,0,1))
                    n=n.lerp(normal,.95).normalized()
                    delta=Vector((.075*sin(.247*x+.42*sin(.096*d+.032*x)),0,0))*np.clip((27-abs(x))/14,0,1)
                else:
                    # Comb a wave down each lock. The roots are nearly smooth.
                    a=np.arctan2(x,y-20)
                    sweep=.174*x+.87*sin(.043*d+.029*x)+.13*sin(.095*d-.032*x)
                    arc=16.8*a+1.46+1.16*sin(.036*d+1.9*a)+.66*cos(3*a-.019*d)
                    w=np.clip((y-28)/50,0,1)
                    guide=Vector((sin(a),cos(a),np.clip((145-d)/91,-.21,1.3))).normalized()
                    if y>28 and n.dot(guide)>.02:
                        n=n.lerp(guide,.62*w*np.clip((338-d)/58,0,1)).normalized()
                    n=n.lerp(soft[k],.43-.26*np.clip((d-145)/140,0,1)).normalized()
                    back=Vector((cos(a),-sin(a),-.13*cos(.035*d+1.9*a)))*sin(arc)
                    front=Vector((sin(sweep),0,-.08*cos(sweep)))
                    wave=front.lerp(back,w)
                    strength=np.interp(d,[0,45,95,156,194,260,350],[.08,.24,.53,.78,.85,.77,.45])
                    delta=wave*strength
                    if y<-36:
                        # Turn the unparted forelock up and back as one roll in the middle.
                        guide=Vector((x*.009,-1,(z-1593)/24)).normalized()
                        n=n.lerp(guide,.79*np.clip((-y-36)/27,0,1)*np.clip((z-1587)/10,0,1)).normalized()
                        delta*=np.clip((abs(x)-5)/14,0,1)
            elif tag in ('Brow','Face','Neck','Forelock'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if tag=='Neck':zone=1
                if d>105 and abs(x)>20 and d<160:
                    zone=max(zone,np.clip((d-121)/10,0,1))
                if tag=='Face' and y<-38 and 15<abs(x)<49 and 1459<z<1492:
                    plane=Vector((x/65,(y+1)/86,-.03)).normalized()
                    n=n.lerp(plane,.82*exp(-((z-1477)/10)**2-((abs(x)-29)/12)**2)).normalized()
                    normals[j]=n
                if zone>0:
                    normals[j]=n.lerp(soft[k],min(.97,.92*zone)).normalized()
                if tag in ('Face','Forelock') and y<-2 and 1452<z<1524 and abs(x)>23:
                    fade=min(1,(z-1452)/22,(1524-z)/12,(abs(x)-23)/9)
                    plane=Vector((x/65,(y+1)/86,.14*np.clip((z-1494)/30,-1,1))).normalized()
                    normals[j]=normals[j].lerp(plane,.89*fade).normalized()
                continue
            elif tag=='Brass':
                normals[j]=n.lerp(me.vertices[k].normal,.54).normalized()
                continue
            elif tag=='Sleeve':
                normals[j]=n.lerp(soft[k],.46).normalized()
                continue
            elif tag=='Trousers':
                phase=.112*z-.046*abs(x)+.026*y+.9*np.sign(x)
                delta=Vector((0,0,.24*sin(phase)*(exp(-((z-504)/65)**2)+exp(-((z-160)/60)**2))))
            elif tag=='Skirt':
                a=np.arctan2(x,-y)
                delta=Vector((cos(a),sin(a),-.09))*.24*cos(7*a+.0024*z+.31*cos(3*a))*np.clip((z-730)/130,0,1)
            elif tag=='Tunic':
                t=.095*abs(x)+.034*z
                delta=Vector((.19*sin(t)*np.sign(x),0,.33*cos(.111*z+t*.55)))*exp(-((z-1070)/71)**2)
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    # Blend the skin and locks at shared vertices. Keep the nose, mouth and lids crisp.
    channels={'Face','Hair','Beard','Neck'}
    boundaries={}
    for f,tag in zip(me.polygons,parts):
        if tag in channels:
            for k,j in zip(f.vertices,f.loop_indices):boundaries.setdefault(k,[]).append((tag,j))
    for loops in boundaries.values():
        tags={tag for tag,j in loops}
        if len(tags)>1 and tags.intersection({'Hair','Beard'}):
            shared=sum((normals[j] for _,j in loops),Vector()).normalized()
            for _,j in loops:normals[j]=shared
    me.normals_split_custom_set(normals)
    me.update()
