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
    me=bpy.data.meshes.new("Baa | Cleric")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new("Cleric",me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    for name in dict.fromkeys(parts):
        m=bpy.data.materials.new(name)
        tone={'Hair':.14,'Seam':.184,'Brow':.152,'Lip':.335,'Tunic':.285,'Collar':.32,'Skirt':.285,
              'Lining':.119,'Binding':.245,'Sleeve':.285,'Cuff':.54,'Cloak':.4,'Piping':.115,'Ankh':.102,'Inner':.18,'Tongue':.21,'Belt':.15,'Brass':.53,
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
    smooth={'Hair','Neck','Trousers','Sleeve','Arm','Shoe','Tunic','Skirt','Cuff','Belt','Cloak','Inner','Collar','Lining'}
    smooth_polygons=set()
    roots={i for f,t in zip(F,parts) if t=="Hair" for i in f}
    for f in me.polygons:
        tag=parts[f.index]
        x,y,z=f.center*1000
        # The brow, lids, nose, mouth and ear need tight creases. Keep the broad facial planes smooth.
        if tag in smooth or (tag=='Face' and (z>=1648 or z<=1540 or (abs(x)>30 and z<1604))):
            smooth_polygons.add(f.index)
        elif len(roots.intersection(f.vertices))>=2:
            smooth_polygons.add(f.index)
    def snapshot():
        ts=[t for t in me.loop_triangles if t.polygon_index in smooth_polygons]
        return (np.array([list(v.co*1000) for v in me.vertices]),np.array([list(t.vertices) for t in ts]),
                np.array([parts[t.polygon_index] for t in ts]))
    from cloth import pairs
    cloth=np.array(list(pairs.items()))
    for step,portrait in enumerate((True,True,False)):
        if step==1:
            # Skin rises into a narrow part. Flatten the center and sweep the wing roots out.
            from outline import hair_edge
            edge=hair_edge(F,parts,V)
            hairset={k for f,name in zip(F,parts) if name=='Hair' for k in f}
            for k in hairset:
                a=me.vertices[k]
                x,y,z=a.co*1000
                t=abs(x)
                if z>1660 and y<-75:
                    w=np.clip((-y-75)/25,0,1)*np.clip((z-1660)/30,0,1)
                    part=exp(-(x/11)**2)
                    a.co.y+=.001*w*(part*(.72*max(0,-y-114)+3.6)+1.2*sin(.33*(1750-z-.89*t))*(1-part))
                    a.co.z+=.001*w*(4.4*exp(-((t-16)/13)**2)+part*max(0,-y-113)*.41)
                if z>1706:a.co.z-=.0038*exp(-(x/8.2)**2)*np.clip((35-y)/55,0,1)*np.clip((z-1706)/13,0,1)
            for sign in (-1,1):
                for i in range(29,35):
                    me.vertices[edge[sign*i]].co.z-=.0028*sin((i-28)*pi/7)
            for a in me.vertices:
                x,y,z=a.co*1000
                f=exp(-(x/22)**2-((z-1705)/24)**2)*np.clip((-y-70)/36,0,1)
                a.co.z+=f*.00047*max(0,-y-114)
                a.co.y+=f*(.0023+.00052*max(0,-y-115))
            # The first rings lie along the forehead in the part, then rise into two fans.
            center=sorted(k for k in hairset if abs(me.vertices[k].co.x)<.0001 and me.vertices[k].co.y<-.100)
            profile=[(-114,1705.9),(-113.6,1707.7),(-113,1709.2),(-112.1,1710.7),
                     (-111,1712),(-109.6,1713),(-108.2,1714),(-106.6,1715),(-104,1716.6)]
            for k,(y,z) in zip(center,profile):
                dv=Vector((0,y,z))*.001-me.vertices[k].co
                me.vertices[k].co+=dv
                for i in range(k+1,k+4):
                    a=me.vertices[i]
                    other=Vector((-a.co.x,a.co.y,a.co.z))
                    j=min(hairset,key=lambda j:(me.vertices[j].co-other).length)
                    move=dv*exp(-(a.co.x/.009)**2)
                    a.co+=move
                    me.vertices[j].co+=move
            for k in hairset:
                a=me.vertices[k]
                x,y,z=a.co*1000
                t=abs(x)
                a.co.y+=.0026*exp(-((y+52)/16)**2-((z-1599)/15)**2)
                if z>1650 and y<-65:
                    lock=sin(.29*(t+.43*(1704-z))+.35)
                    w=exp(-((t-36)/22)**2-((z-1681)/34)**2)
                    a.co.z+=.0023*w*lock
                    a.co.y+=.0018*w*lock
                if y>3 and z<1580:
                    a.co.z+=.0026*sin(.249*x+.4+.23*sin(.16*x))*np.clip((1574-z)/37,0,1)
            me.update()
            me.calc_loop_triangles()
        for repeat in range(8):
            v,t,tags=snapshot()
            use=np.isin(tags,['Face','Hair','Ear','Neck'])==portrait
            t,tags=t[use],tags[use]
            groups=fairing.pairs(v,t,tags,creases)
            if repeat:
                stats=fairing.angles(v,t,groups)
                if all(g['over_35']==0 for g in stats.values()):break
            paired=cloth[:0] if portrait else cloth
            free=sorted(set(t.flat)|set(paired.flat))
            from outline import hair_edge
            from cloth import cape,hem
            rim=hair_edge(F,parts,V) if portrait else []
            bottom=[] if portrait else cape[-1]+hem[29:29+len(cape[-1])]
            np.savez(work/'form.npz',rim=rim,bottom=bottom,v=v,tri=t,tags=tags,sharp=sorted(creases),free=free,cloth=paired)
            subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=80)
            for k,pos in zip(free,np.load(work/'form.npy')[free]):
                V[k]=Vector(pos)
                me.vertices[k].co=V[k]/1000
            me.update()
            me.calc_loop_triangles()
    # Round the inner helix into the temple after the adjoining hair roots have settled.
    for side in ('','_R'):
        j=marks['ear_top'+side]-30
        for k in (0,11,12,13,14,15):
            for m in (2,):
                me.vertices[j+16*m+k].co=me.vertices[j+16+k].co.lerp(me.vertices[j+48+k].co,.52)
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
    # The two wings run from the centre part over the temples to the nape.
    u=abs(x)
    front=np.clip((-y-38)/43,0,1)
    back=np.clip((y-29)/42,0,1)
    a=.149*(d-.46*u)-.015*y
    b=.149*(d+.31*y+.004*y*y)-.035*u
    c=.168*x+1.21*sin(.047*d+.2)+.012*d
    side=Vector((.12*np.sign(x),.46,-1))*sin(b)
    fore=Vector((-.9*np.sign(x),.16,-.95))*sin(a)
    rear=Vector((1,0,-.43*cos(.063*d+.014*x)))*sin(c)
    return (front*cos(a)+back*cos(c)+(1-front-back)*cos(b),
            side.lerp(fore,front).lerp(rear,back))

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
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1422 or (V[k].x<-230 and V[k].z<1000) else n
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
                delta=grad*.31
                wave=.168*x+1.21*sin(.047*d+.2)+.012*d
                wavefront=.165*(abs(x)-.54*d)+.017*y
                swept=Vector((np.sign(x),-.45,-.08))*sin(wavefront)
                part=np.clip((52-d)/30,0,1)
                trend=np.clip((-y-28)/56,0,1)
                delta+=.40*(swept*trend+Vector((1,0,-.2))*sin(wave)*(1-trend))
                delta.x-=.55*np.sign(x)*exp(-(x/12)**2)*np.clip((68-y)/41,0,1)*part
                n=n.lerp(soft[k],.24).normalized()
                phase=.25*(d-.86*abs(x))-.024*y
                delta=delta*(1-.63*trend)+float(trend)*Vector((-.9*np.sign(x),0,-1))*sin(phase)*.32
                delta.x-=.4*np.sign(x)*exp(-(x/8)**2)*part
                delta+=Vector((-.9*np.sign(x),0,-.52))*sin(.29*(abs(x)+.43*(d-46))+.35)*.33*trend
            elif tag in ('Cloak','Inner','Skirt','Lining'):
                # Smooth relief follows the diagonal pull from each shoulder or the belt.
                if tag in ('Cloak','Inner'):
                    a=.043*x+.007*z+.64*sin(.017*z+.012*x)
                    strength=.34*np.clip((1440-z)/265,0,1)
                else:
                    a=.077*x+.015*z+.75*sin(.029*z+.03*x)
                    strength=.54
                delta=Vector((1,.24*np.sign(x),.18))*strength*sin(a)
                if tag in ('Lining','Inner'):delta.negate()
            elif tag=='Sleeve':
                a=np.arctan2(y-18,abs(x)-257)
                f=.31*exp(-((z-1140)/89)**2)+.46*exp(-((z-1010)/52)**2)
                delta=Vector((-.5*sin(a)*np.sign(x),.5*cos(a),1))*f*sin(3*a+.084*z)
            elif tag=='Hand':
                from arms import across,normal,h,base
                u=Vector((abs(x),y-18,z))-base
                a,b,t=u.dot(across),u.dot(normal),u.dot(h)
                if t>114 or t<12:continue
                if b>0:
                    ridge=.23*sin(.278*a+.16)*exp(-((t-76)/38)**2)
                    w=.26*sin(.139*(t-93))*exp(-((t-93)/19)**2)
                else:
                    ridge=.29*sin(.144*a-.2)*exp(-((t-53)/39)**2)
                    w=.18*sin(.124*t-.027*a)*exp(-((t-58)/35)**2)
                delta=across*ridge+h*w
                delta.x*=np.sign(x)
                if x<0:
                    weight=np.clip((105-t)/36,0,1)
                    n=n.lerp(soft[k],.83*weight).normalized()
                    delta*=1-.76*weight
            elif tag=='Shoe':
                delta=Vector((0,0,.38*sin(.14*z+.03*y+.041*x)*exp(-((z-94)/54)**2)))
            elif tag in ('Brow','Face','Neck'):
                # Keep the transition at the temple free from the outer corner's tension.
                zone=max(min(1,(abs(x)-36)/16)*np.clip((127-d)/10,0,1),np.clip((120-d)/9,0,1)*min(1,(23-abs(x))/7))
                zone=max(zone,min(1,(abs(x)-27)/17)*np.clip((d-134)/12,0,1))
                if d>190:zone=max(zone,np.clip((abs(x)-19)/18,0,1))
                if tag=='Neck' or d>235:
                    radial=Vector((x,y-6,0)).normalized()
                    normals[j]=soft[k].lerp(radial,.78*np.clip((d-213)/19,0,1)).normalized()
                    continue
                if zone>0:
                    normals[j]=n.lerp(soft[k],.78*zone).normalized()
                continue
            elif tag=='Trousers':
                phase=.10*z-.037*abs(x)+.011*y
                delta=Vector((0,0,.24*sin(phase)*(exp(-((z-480)/65)**2)+exp(-((z-160)/60)**2))))
            elif tag=='Tunic':
                t=.095*abs(x)+.018*z
                delta=Vector((.32*sin(t)*np.sign(x),0,.18*cos(1.6*t)))*exp(-((z-1166)/71)**2)
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    me.normals_split_custom_set(normals)
    me.update()
    assert me.has_custom_normals
