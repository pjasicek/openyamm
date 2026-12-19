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
    me=bpy.data.meshes.new("Sorcerer • A pose")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag in ('Hair','Beard') for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("Sorcerer",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
        tone={'Hair':.079,'Beard':.072,'Brow':.038,'Lip':.199,'Lash':.14,'Eye':.60,
              'Pupil':.006,'Iris':.088,'Limbus':.035,'Nail':.51,'Gusset':.11,'Trousers':.11,'Shoe':.17,'Sole':.09,
              'Collar':.24,'Brocade':.142,'Robe':.238,'Lining':.099,'Sleeve':.24,'Wing':.24,'Belt':.111,
              'Gold':.56,'Cuff':.46,'Gem':.145,'Staff':.25,'Wrap':.158,'Cap':.11}.get(name,.43)
        m.diffuse_color=(tone,)*3+(1,)
        m.roughness=.21 if name in ('Eye','Limbus','Iris','Pupil') else .34 if name in ('Gold','Cuff','Gem') else .74
        m.use_nodes=True
        bsdf=m.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Base Color'].default_value=m.diffuse_color
        bsdf.inputs['Roughness'].default_value=m.roughness
        me.materials.append(m)
    for f,name in zip(me.polygons,parts):
        f.use_smooth=True
        f.material_index=me.materials.find(name)
        assert me.materials[f.material_index].name==name
    for e in me.edges:
        e.use_edge_sharp=e.key in creases 
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    me.update()
    return obj


def finish(me,work,settle=False):
    # Limit the bend of adjacent triangles while retaining the editable quad loops.
    import subprocess,sys,fairing
    smooth={'Hair','Beard','Neck','Trousers','Wing','Robe','Sleeve','Shoe','Collar','Cuff','Lining','Staff'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t in ("Hair","Beard") for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Face' and (z>=1615 or z<=1501 or (abs(x)>35 and z<1565))):
            smooth_polygons.add(f.index)
        elif tag=='Face' and len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    if settle:
        top=max(a.co.z for a in me.vertices)
        for a in me.vertices:a.co.z+=(1.695-top)*max(0,(a.co.z-1.62)/(top-1.62))
        me.update()
        me.calc_loop_triangles()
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
        if me.name!='Staff':a.co.z+=(1.695-target)*max(0,(a.co.z-1.62)/(target-1.62))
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
    width=np.hypot(x,max(6,104-d))
    sweep=theta*23+.031*y+.64*sin(.073*y+.01*a)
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
    for _ in range(3):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1445 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=(1695-z)*1.12
            y-=6
            n=normals[j]
            if tag in ('Hair','Beard'):
                _,grad=flow(x,y,d)
                if tag=='Hair':
                    phi=np.arctan2(x,max(1,z-1580))
                    wave=phi*21+.015*y+.55*sin(.06*y+phi*2)
                    side=sin(.184*d-.077*y+.63*sin(.051*y+.03*d))
                    grad=Vector((cos(phi),.11,-sin(phi)))*sin(wave)
                    grad=grad.lerp(Vector((0,-.41,-1))*side,np.clip((d-74)/35,0,1))
                    grad=grad.lerp(Vector((1,0,0))*sin(.23*x+.7*cos(.046*d+.046*x)),np.clip((y-40)/30,0,1))
                if tag=='Beard':
                    grad=Vector((.93,0,.24*cos(x*.021)))*sin(.247*x*(1+.0018*(d-195))+.42*sin(.096*d+.032*x))
                n=n.lerp(soft[k],.54).normalized()
                delta=grad*(.4 if tag=='Beard' else .47)
            elif tag in ('Brow','Face','Neck'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if d>190:zone*=1-.94*np.clip((d-190)/12,0,1)
                if zone>0:
                    normals[j]=n.lerp(soft[k],.78*zone).normalized()
                continue
            elif tag=='Robe' and z<1130:
                t=(1128-z)/1052
                a=np.arctan2(x/(124+220*t),(18*t+14*t*t-y)/(112+120*t))
                wave=10*a+.42*sin(3*a+1.6*t)+.64*cos(2*a-2.4*t)+.93*t*sin(2*a+.41)
                delta=Vector((cos(a),sin(a),-.04))*sin(wave)*.36
            elif tag=='Robe':
                a=np.arctan2(x,-y)
                delta=Vector((cos(a),sin(a),.25))*.34*cos(9*a+.028*z)*exp(-((z-1170)/86)**2)
                delta.z+=.17*cos(.049*z+4*a)
            elif tag=='Sleeve':
                a=np.arctan2(y+20,(abs(x)-273)*.79+(z-1155)*.51)
                delta=Vector((np.sign(x)*.68,-.46,.65))*.27*sin(5*a+.061*z)
                delta.z+=.16*cos(3*a+.051*z)
            elif tag=='Trousers':
                phase=.10*z-.037*abs(x)+.011*y
                delta=Vector((0,0,.24*sin(phase)*(exp(-((z-525)/65)**2)+exp(-((z-160)/60)**2))))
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
