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
    me=bpy.data.meshes.new("New Sorpigal | Mage")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag in ('Hair','Beard') for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("Mage",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.092,'Beard':.086,'Mantle':.31,'Jerkin':.21,'Pouch':.32,'Rope':.39,'Boot':.135,'Staff':.25,'StaffEnd':.16,'Brow':.152,'Lip':.335,'Tunic':.285,'Collar':.32,'Skirt':.21,
              'Lining':.235,'Binding':.245,'Sleeve':.285,'Cuff':.147,'Belt':.15,'Brass':.53,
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


def finish(me,work,settle=False):
    # Limit the bend of adjacent triangles while retaining the editable quad loops.
    import subprocess,sys,fairing
    smooth={'Hair','Beard','Neck','Trousers','Mantle','Arm','Boot','Jerkin','Skirt','Cuff','Pouch','Staff'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t in ("Hair","Beard") for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Face' and (z>=1698 or z<=1590 or (abs(x)>30 and z<1654))):
            smooth_polygons.add(f.index)
        elif tag=='Face' and len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    # Settle the nape, the lip corners and chin after the first fairing of the cheek planes.
    for repeat in range(7):
        if repeat==1 and settle:
            offset=Vector((0,62,1540))-V[marks['nape']]
            mouth=V[marks['corner']].copy()
            brows={i for t,f in zip(parts,F) if t=='Brow' for i in f}
            hair={i for t,f in zip(parts,F) if t=='Hair' for i in f}
            beard={i for t,f in zip(parts,F) if t=='Beard' for i in f}
            for k,v in enumerate(V):
                x,y,z=v
                if y>27 and z>1510:
                    v+=offset*exp(-(x/40)**4-((y-68)/29)**4-((z-1537)/30)**4)
                if z>1500 and y<-80:
                    v+=Vector((np.sign(x)*.64,1.9,-1.45))*exp(-((abs(x)-mouth.x)/10)**2-((z-mouth.z)/8)**2)
                if z>1710 and y<-65:
                    v.z+=1.3*exp(-(x/28)**2-((z-1735)/15)**2)
                if k in brows:v.z-=max(.35,(1699-z)*.34)
                if z>1580 and y<-110:
                    v.z-=4.2*exp(-((abs(x)-24)/11)**2-((z-1615)/13)**2)
                if k in hair and y>35:
                    # Roll six waves over the occiput and tuck their ends inward.
                    t=np.clip((y-35)/34,0,1)*np.clip((1760-z)/100,0,1)
                    curl=.176*x+.82*sin(.038*z+.025*x)+.38
                    tips=exp(-((z-1549)/26)**2)
                    v.y+=t*(6.9*cos(curl)+3.6-7*tips)
                    v.z+=t*tips*(5.2*sin(curl+.8)+3.5*sin(.082*x))-6*exp(-(x/22)**2-((z-1541)/17)**2)
                    v.x-=.113*x*exp(-((z-1555)/43)**2)*min(1,(y-35)/25)
                if k in beard and y<-25:
                    v.z+=(2.9*sin(.165*x+.4)-.95*exp(-((y+111)/20)**2))*exp(-((z-1549)/25)**2)
                me.vertices[k].co=v/1000
            me.update()
            me.calc_loop_triangles()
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
        if me.name!='Staff':a.co.z+=(1.80-target)*max(0,(a.co.z-1.66)/(target-1.66))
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
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1500 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1800-z
            y+=20
            n=normals[j]
            if tag in ('Hair','Beard'):
                _,grad=flow(x,y,d)
                if tag=='Beard':
                    grad=Vector((.93,0,.24*cos(x*.021)))*sin(.247*x*(1+.0018*(d-195))+.42*sin(.096*d+.032*x))
                n=n.lerp(soft[k],.54).normalized()
                delta=grad*(.54 if tag=='Beard' else .65)
            elif tag in ('Brow','Face','Neck'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if d>190:zone*=1-.94*np.clip((d-190)/12,0,1)
                if zone>0:
                    normals[j]=n.lerp(soft[k],.78*zone).normalized()
                continue
            elif tag=='Trousers':
                phase=.10*z-.037*abs(x)+.011*y
                delta=Vector((0,0,.24*sin(phase)*(exp(-((z-525)/65)**2)+exp(-((z-160)/60)**2))))
            elif tag=='Mantle':
                t=np.arctan2(x,-y*1.6)
                wave=sin(6*t+.6*sin(4*t)+.014*z)
                delta=Vector((cos(t),sin(t),.1))*wave*.16
                delta.z+=.14*sin(.051*z+.013*x)
            elif tag=='Jerkin':
                t=.095*abs(x)+.034*z
                delta=Vector((.19*sin(t)*np.sign(x),0,.33*cos(.111*z+t*.55)))*exp(-((z-1166)/71)**2)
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
