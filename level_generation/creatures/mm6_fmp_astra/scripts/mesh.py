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
    V.append(Vector((x,y,1649.7-d)))
    return len(V)-1

def xyz(loc):
    return pt(*loc[:2],1649.7-loc[2])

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
    me=bpy.data.meshes.new("New Sorpigal | Peasant")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("PeasantF2",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.092,'Ponytail':.092,'Tie':.057,'Brow':.285,'Lip':.305,'Blouse':.33,'Collar':.32,
              'Bodice':.166,'Skirt':.166,'Lining':.092,'Sleeve':.33,'Cuff':.30,'Apron':.52,'Band':.50,
              'Shoe':.17,'Tail end':.092,'Sole':.09,'Pupil':.006,'Iris':.055,'Limbus':.032,
              'Lash':.143,'Eye':.49,'Nail':.605}.get(name,.43)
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
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def finish(me,work):
    # Limit the bend of adjacent triangles while retaining the editable quad loops.
    import subprocess,sys,fairing
    smooth={'Hair','Ponytail','Cap','Band','Crown','Sleeve','Blouse','Skirt','Bodice','Cuff',
            'Collar','Apron','Apron back','Sash','Tails','Bow loop'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t=="Hair" for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth:
            smooth_polygons.add(f.index)
        elif tag in ('Face','Ear','Neck') and len(roots.intersection(f.vertices))>=2:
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
    # Copy the final rim displacement to the inside of the hem.
    from dress import sections
    for k,i in zip(sections['skirt'][-1],sections['hem']):
        me.vertices[i].co=me.vertices[k].co*Vector((.981,.981,1))+Vector((0,0,.002))
    target=max(a.co.z for a in me.vertices)
    for k,a in enumerate(me.vertices):
        a.co.z+=(1.6497-target)*max(0,(a.co.z-1.59)/(target-1.59))
        V[k]=a.co*1000
    me.update()
    me.calc_loop_triangles()
    v,t,tags=snapshot()
    stats=fairing.angles(v,t,fairing.pairs(v,t,tags,creases))
    print('angles',stats)
    return stats

def flow(x,y,d):
    # Sweep from the part past the temples, converging above the tie.
    u=sqrt(x*x+9)
    # Polar angle from the nape, unrolled along the side of the skull.
    a=np.arctan2(u,y)
    back=105*a
    f=1-exp(-(back/96)**2)
    phase=.084*back+.106*(d-84)*f
    g=105*(.084+.106*(d-84)*2*back/96**2*(1-f))/(u*u+y*y)
    grad=Vector((g*y*x/u,-g*u,-.106*f)).normalized()
    return cos(phase),grad*sin(phase)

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
    for _ in range(4):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1410 or abs(V[k].x)>417 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    # Even spacing in mm instead of edge counts across the dense nose rows.
    cheeks=[i for i,v in enumerate(V) if 1425<v.z<1516 and abs(v.x)>13 and v.y<-19]
    xyz_=np.array([V[k] for k in cheeks])
    average=np.array([soft[k] for k in cheeks])
    for i,k in enumerate(cheeks):
        x,y,z=V[k]
        a=np.exp(-np.sum((xyz_-xyz_[i])**2,1)/(2*12**2))
        w=min(1,max(0,(abs(x)-16)/10),max(0,(z-1433)/20),max(0,(1511-z)/11))
        soft[k]=soft[k].lerp(Vector(a@average).normalized(),w).normalized()
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1649.7-z

            n=normals[j]
            if tag=='Hair':
                _,grad=flow(x,y,d)
                delta=grad*.41
                n=n.lerp(soft[k],.95).normalized()
                if y<68 and abs(x)>64:
                    sweep=Vector((x, .72*(y+9), (z-1527)*.8)).normalized()
                    blend=min(1,(abs(x)-64)/26,(68-y)/52)
                    n=n.lerp(sweep,.79*blend).normalized()
                    delta*=1-.8*blend
            elif tag=='Hand':
                normals[j]=n.lerp(soft[k],.54).normalized()
                continue
            elif tag in ('Brow','Face','Neck','Ear'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if d>190:zone*=1-.94*np.clip((d-190)/12,0,1)
                if abs(x)<20 and d<135:zone=max(zone,np.clip((20-abs(x))/6,0,1))
                if d>187 and d<203 and abs(x)>17:zone=max(zone,.85)
                if 185<d<235 and y<-22 and y>-115 and abs(x)>18:
                    # Roll the cheek under the jaw towards the shorter inner neck ring.
                    depth=np.interp(y+18,[-100,-75,-50,-30,-16,0],[232,227,220,212,204,186])
                    jaw=exp(-((d-depth)/7)**2)*min(1,(abs(x)-18)/12)
                    n=n.lerp(soft[k],.38).normalized()
                    n.z-=jaw*.34
                    n.normalize()
                    zone*=.27
                if y<-42 and d<118 and abs(x)>39:zone=max(zone,.92)
                if d>135 and abs(x)>22:zone=max(zone,.85)
                if 134<d<182 and 20<abs(x)<45: zone=max(zone,.95)
                if tag=='Ear' and y>-21:continue
                if tag=='Neck':zone=.89
                if 136<d<228 and y>-56:zone=1
                if 1375<z<1512 and abs(x)>32 and -74<y<12:
                    w=min(1,(abs(x)-32)/10,(12-y)/18,(y+74)/13,(1512-z)/7)
                    radial=Vector((x,y+20,-.22*max(0,1448-z))).normalized()
                    normal=soft[k].lerp(radial,np.clip((1459-z)/27,0,1)).normalized()
                    normals[j]=n.lerp(normal,w).normalized()
                    continue
                if zone>0:
                    smooth=.94 if 137<d<201 and abs(x)>22 and y<-20 else .78
                    normals[j]=n.lerp(soft[k],smooth*zone).normalized()
                continue
            elif tag in ('Band','Crown'):
                a=np.arctan2(x,-y)
                t=.51*d+2.25*sin(2*a)+.98*sin(3*a)
                delta=Vector((.12*sin(5*a+.11*d),.14*cos(4*a-.07*d),.22*sin(t)))*min(1,d/17)
                if tag=='Crown':delta+=Vector((.14*sin(3*a+d*.06),.16*cos(3*a-.11*d),0))*min(1,d/12)
            elif tag in ('Apron','Skirt'):
                r=np.arctan2(x,-y)
                phase=11*r+sin(.007*z+r)
                delta=Vector((cos(r),sin(r),0))*.145*sin(phase)
            elif tag=='Sleeve':
                wave=.109*z+.069*abs(x)-.042*y
                delta=Vector((.17*sin(wave)*np.sign(x),-.15*sin(wave),.26*cos(wave)))*exp(-((z-1110)/64)**2)
                underarm=exp(-((z-1214)/48)**2-((abs(x)-174)/48)**2)
                delta.z+=.28*sin(.082*z-.056*abs(x))*underarm
            elif tag=='Ponytail':
                a=np.arctan2(x+9,y-76)
                delta=Vector((cos(a),-sin(a),0))*(-.79*cos(5*a+.018*d))
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    for l,n in zip(me.loops,normals):
        v=V[l.vertex_index]
        if v.x==0 and v.z>1350 and v.y<65:
            n.x=0
            n.normalize()
    me.normals_split_custom_set(normals)
    me.update()
