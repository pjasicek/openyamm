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

def build(obj=None):
    if obj:
        me=obj.data
        me.clear_geometry()
    else:me=bpy.data.meshes.new("Nighon | Warlock")
    for v in V:
        if abs(v.x)<.0001: v.x=0
    rim=Counter(tuple(sorted((a,b))) for tag,f in zip(parts,F) if tag=='Hair' for a,b in zip(f,f[1:]+f[:1]))
    creases.difference_update(e for e,n in rim.items() if n==2)
    me.from_pydata([v/1000 for v in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    if not obj:
        obj=bpy.data.objects.new("M426",me)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
    for name in dict.fromkeys(parts):
        if name in me.materials:continue
        m=bpy.data.materials.new(name)
        tone={'Hair':.092,'Cloak':.125,'Border':.36,'Earring':.58,'Chain':.53,'Belt':.5,'Gold':.56,'Cuff':.49,'Inlay':.23,'Brow':.285,'Lip':.305,'Bodice':.105,'Skirt':.235,'Lining':.195,'Pupil':.006,'Iris':.055,'Limbus':.032,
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

def lock_phase(x,y,z):
    # A continuous sweep over the crown that turns into a long S down the back.
    width=np.interp(z,[1210,1320,1500,1680],[46,97,88,100])
    h=np.clip((z-1545)/95,0,1)
    bend=.88*sin((z-1410)*.031+x*.012)+.42*sin((z-1560)*.049)
    return 23*x/width+bend+h*np.tanh(x/18)*(.125*(z-1600)-.025*y+1.1*sin(.074*y))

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
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() if V[k].z>1220 or abs(V[k].x)>417 or V[k].z<110 else n
              for k,(links,n) in enumerate(zip(adj,soft))]
    # Even spacing in mm instead of edge counts across the dense nose rows.
    cheeks=[i for i,v in enumerate(V) if 1524<v.z<1620 and abs(v.x)>13 and v.y<-19]
    xyz_=np.array([V[k] for k in cheeks])
    average=np.array([soft[k] for k in cheeks])
    for i,k in enumerate(cheeks):
        x,y,z=V[k]
        a=np.exp(-np.sum((xyz_-xyz_[i])**2,1)/(2*12**2))
        w=min(1,max(0,(abs(x)-16)/10),max(0,(z-1526)/20),max(0,(1614-z)/11))
        soft[k]=soft[k].lerp(Vector(a@average).normalized(),w).normalized()
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            y+=22
            d=(1770-z)/1.055
            z=1649.7-d

            n=normals[j]
            if tag=='Hair':
                q=V[k]
                phase=lock_phase(*q)
                grad=Vector([lock_phase(*(q+v))-phase for v in (Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))])
                # Fade the wave normal across the more widely spaced vertices on the crown.
                amp=np.interp(q.z,[1240,1480,1550,1600,1745],[.37,.43,.33,.23,.28])
                delta=grad.normalized()*(amp*sin(phase)*min(1,max(0,d/20)))
                n=n.lerp(soft[k],.75).normalized()
                if q.y>0 and q.z<1630:
                    u=abs(x)/max(1,np.interp(q.z,[1210,1250,1310,1390,1480,1580],[13,62,93,99,93,81]))
                    edge=Vector((.78*np.sign(x)*u,(q.y-np.interp(q.z,[1220,1360,1460,1580],[136,157,72,49]))/59,
                                 -.52*max(0,(1310-q.z)/80))).normalized()
                    n=n.lerp(edge,.7*min(1,(1630-q.z)/70)).normalized()
            elif tag in ('Cloak','Border','Binding') and V[k].z>1390:
                # The narrow turned edge shares the direction of the padded roll.
                normals[j]=n.lerp(soft[k],.76 if tag!='Binding' else .64).normalized()
                continue
            elif tag=='Gold' and abs(x)<123 and 1228<V[k].z<1380:
                normals[j]=n.lerp(soft[k],.64).normalized()
                continue
            elif tag in ('Skirt','Cloak'):
                # Keep the direction of the sculpted folds through the long low-density panels.
                depth=V[k].z
                if tag=='Skirt':
                    a=np.arctan2(x,V[k].y*-1-29)
                    h=np.clip((1000-depth)/850,0,1)
                    phase=10*a+.71*sin(3*a+1.4*h)+.47*sin(a*5+2)+3.8*exp(-((h-.05)/.32)**2)*cos(3*a+.3)
                    slope=-sin(phase)+.27*cos(7*a-1.6*h)
                    tangent=Vector((cos(a),sin(a),0))
                    delta=-tangent*slope*.56*min(1,h*4)*(.72+.28*sin(3*a+7*h))
                else:
                    width=np.interp(depth,[130,315,530,774,981,1160,1324],[460,413,348,283,239,210,201])
                    u=np.arcsin(np.clip(x/width,-1,1))/np.interp(depth,[130,774,981,1160],[2.21,1.69,1.49,1.27])
                    phase=7.8*pi*u+.51*sin(8*u+.0009*depth)+.61*np.clip((1400-depth)/1200,0,1)
                    delta=Vector((1,0,0))*.65*sin(phase)*min(1,abs(n.y)*2)*np.clip((1400-depth)/400,0,1)
            elif tag in ('Hand','Foot','Leg'):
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
                    n.z-=jaw*.025
                    n.normalize()
                    zone*=.83
                if y<-42 and d<118 and abs(x)>39:zone=max(zone,.92)
                if d>135 and abs(x)>22:zone=max(zone,.85)
                if 134<d<182 and 20<abs(x)<45: zone=max(zone,.95)
                if tag=='Ear' and y>-21:continue
                if tag=='Neck':zone=.89
                if abs(x)<20 and 136<d<173:zone=.83
                if 8<abs(x)<26 and 100<d<122:zone=.96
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
            else:continue
            normals[j]=(n+delta-n.dot(delta)*n).normalized()
    for l,n in zip(me.loops,normals):
        v=V[l.vertex_index]
        if v.x==0 and v.z>1350 and v.y<65:
            n.x=0
            n.normalize()
    me.normals_split_custom_set(normals)
    me.update()

def finish(me,work,final=False):
    import fairing,subprocess
    # Compare both sides of the cloth across borders. Deliberate sharp edges are listed in creases.
    smooth={'Hair','Skin','Arm','Neck','Leg','Skirt','Bodice','Cloak','Border','Lining','Cuff','Inlay'}
    roots={i for f,t in zip(F,parts) if t=='Hair' for i in f}
    groups={'Skin':'Arm','Border':'Cloak'}
    which={j:groups.get(t,t) for j,(f,t) in enumerate(zip(F,parts))
           if t in smooth or t=='Face' and len(roots.intersection(f))>=2}
    from body import sections
    def rim(name):
        a=np.array(sections[name])
        return np.r_[a[0],a[-1],a[1:-1,0],a[1:-1,-1]]
    selvage=np.stack((rim('cloak'),rim('lining')),axis=1)
    for loop in range(8 if final else 0,12):
        if final and loop==8 and not me.get('angles'):
            # Continue the curl behind the lobe around the full width of the nape.
            for row in sections['fall'][:4]:
                for k in row:
                    x,y,z=V[k]
                    if y<40:
                        V[k].y-=5.4*exp(-((abs(x)-78)/17)**2-((z-1480)/16)**2)*min(1,(40-y)/18)
                        me.vertices[k].co=V[k]/1000
            me.update()
        if final and loop==9:
            # Allow for the final easing under the arm.
            for rail in (sections['cloak'][5],sections['cloak'][5][::-1]):
                a,b=rail[:2]
                V[b]=V[a]+(V[b]-V[a]).normalized()*35.55
                me.vertices[b].co=V[b]/1000
            me.update()
        if loop==2:
            # Wrap the side locks forward, keeping the undercut above the roll.
            for row in sections['fall'][:7]:
                for k in row:
                    x,y,z=V[k]
                    if y>92:continue
                    a=abs(x)
                    side=exp(-((a-71)/18)**2)
                    f=exp(-((z-1496)/29)**2)*np.clip((92-y)/53,0,1)
                    V[k].y-=f*(5+35*side)
                    V[k].x+=np.sign(x)*f*side*5
                    V[k].y+=17*exp(-((z-1446)/18)**2-((a-62)/24)**2)-6*exp(-((z-1477)/12)**2-(a/26)**2)
                    V[k].y+=7*exp(-((z-1418)/14)**2-((a-40)/18)**2)
            for k,p in enumerate(V):me.vertices[k].co=p/1000
            me.update()
        if loop==4:
            # Redistribute the short edges across the turn into the nape.
            fair(sections['neck'][1][7:18],.32,2)
            for k in (marks['helix'],marks['helix_R']):
                # Seat the upper helix inside the arch where the hairline ends.
                for j in range(1,6):
                    base=V[k+j-16]
                    inner=V[k+j+16]
                    V[k+j]=base.lerp(inner,.67)
                    V[k+j].x+=np.sign(base.x)*1.75
                    V[k+j].z-=max(0,2.4-1.6*abs(3-j))
                    V[k+j+16].z-=max(0,3.8-1.45*abs(3.35-j))
                    if j==3:
                        V[k+j].y=base.y-1
                        V[k+j+16].y-=1.9
                    if j>=4:
                        V[k+j].z-=1.95
                        V[k+j+16].z-=1.55
            for k in roots:
                x,y,z=V[k]
                if z>1650 and y>24:V[k].y-=5*exp(-((z-1705)/28)**2)*min(1,(y-24)/38)
                if z<1380 and y<138:V[k].y-=1.4*exp(-((z-1359)/14)**2-(x/30)**2)
            for k,p in enumerate(V):me.vertices[k].co=p/1000
            me.update()
        if loop==5:
            # Continue the hairline from the ear to the neck without a sawtooth at the jaw.
            for j,f in enumerate(F):
                if parts[j]=='Face' and any(set(r).issubset(f) for r in sections['lobe']):
                    parts[j]=which[j]='Hair'
                elif parts[j]=='Neck':
                    for side,rail in zip((1,-1),sections['nape']):
                        region=rail+[r[side*i] for r in sections['neck'] for i in range(6,12)]
                        if set(f).issubset(region):parts[j]=which[j]='Hair'
                else:continue
                me.polygons[j].material_index=me.materials.find(parts[j])
            # Drop the front return onto the shoulder. Keep the chain endpoints and outer seam.
            for layer in ('cloak','lining'):
                for j,row in enumerate(sections[layer][:4]):
                    for i,k in enumerate(row):
                        u=abs(i-13)
                        x,y,z=V[k]
                        w=np.interp(abs(x),[56,77,105,135,175],[0,.38,1,1,.48])
                        V[k].z-=w*[8,10,9,6][j]*min(1,(13-u)*.6+.1)
                        V[k].y+=w*max(0,-y-40)*.035
            # The lining ends seat on the ends of the collarbone chain.
            for layer in ('cloak','lining'):
                row=sections[layer][0]
                for index in (0,-1):
                    q=V[row[index]]
                    q.x=np.sign(q.x)*(68.5 if layer=='lining' else 69.1)
                    q.y=-96.35 if layer=='lining' else -106.4
                    q.z=1406.6 if layer=='lining' else 1411.5
            for k in roots:
                x,y,z=V[k]
                if -115<y<-90 and 1660<z<1705:
                    V[k].z-=9*exp(-((abs(x)-41)/9)**2-((z-1697)/7)**2)
                    V[k].x+=np.sign(x)*2.5*exp(-((abs(x)-51)/6)**2-((z-1666)/8)**2)
            for k,p in enumerate(V):me.vertices[k].co=p/1000
            me.update()
        if loop==6:
            # Redistribute both layers along the section to leave a uniform band below the roll.
            for layer in ('cloak','lining'):
                for j,row in enumerate(sections[layer]):
                    if j<5:continue
                    for rail in (row[:7],row[:-8:-1]):
                        p=np.array([V[k] for k in rail])
                        d=np.linalg.norm(p-p[0],axis=1)
                        width=39.6 if j==5 else 37.6
                        for i,k in enumerate(rail[1:-1],1):
                            offset=width+(d[-1]-width)*(i-1)/5 if j<=7 else d[i] if i>1 else width
                            V[k]=Vector([np.interp(offset,d,col) for col in p.T])
                            me.vertices[k].co=V[k]/1000
            me.update()
        if loop==7:
            # Ease the crown and the last outward turn above the roll in both profiles.
            for k in roots:
                x,y,z=V[k]
                if z>1720:V[k].y+=5*exp(-((z-1770)/18)**2)
                if 1310<z<1540 and y>68:
                    # Spread the change in slope over the shoulder, preserving the inner contact surface.
                    width=np.interp(z,[1310,1360,1400,1440,1540],[146,140,111,85,78])
                    ease=np.interp(z,[1310,1358,1396,1416,1442,1458,1478,1497,1516,1540],
                                     [0,3.4,6.2,2.4,2.95,.4,3.55,4.2,2.8,0])
                    V[k].y-=ease*np.clip((y-width)/31,0,1)
                me.vertices[k].co=V[k]/1000
            for rail in sections['cloak'][1:4]:
                for k in rail:
                    x,y,z=V[k]
                    if z>1450:
                        V[k].z-=2.3*exp(-((z-1482)/10)**2)
                        me.vertices[k].co=V[k]/1000
            for rail in (sections['lining'][5],sections['lining'][5][::-1]):
                V[rail[1]]=V[rail[1]].lerp(V[rail[0]],.018)
                me.vertices[rail[1]].co=V[rail[1]]/1000
            me.update()
        me.calc_loop_triangles()
        ts=[t for t in me.loop_triangles if t.polygon_index in which]
        v=np.array([list(u.co) for u in me.vertices])*1000
        tri=np.array([list(t.vertices) for t in ts])
        tags=np.array([which[t.polygon_index] for t in ts])
        pairs=fairing.pairs(v,tri,tags,creases)
        stats=fairing.angles(v,tri,pairs)
        print('smooth',loop,{k:(d['maximum_deg'],d['over_35']) for k,d in stats.items() if d['over_35']},flush=True)
        if all(not d['over_35'] for d in stats.values()):
            if loop>=(9 if final else 7):break
            continue
        if loop==11:break
        if loop:
            # Only solve connected regions that still exceed the dihedral bound.
            active={k for k,d in stats.items() if d['over_35']}
            if active&{'Hair','Hairline','Neck','Face','Arm'}:active.update({'Hair','Neck','Face','Arm'})
            mask=np.isin(tags,list(active))
            tri,tags=tri[mask],tags[mask]
        np.savez(work/'form.npz',v=v,tri=tri,tags=tags,sharp=sorted(creases),free=np.setdiff1d(np.unique(tri),[sections["lining"][0][i] for i in (0,-1)]) if loop>=5 else np.unique(tri),neck=sections['neck'],fall=np.concatenate(sections['fall']),polish=loop>=4,fit=2<=loop<=3,selvage=selvage)
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=120)
        q=np.load(work/'form.npy')
        q[:,2]+=(1770-q[:,2].max())*np.clip((q[:,2]-1710)/55,0,1)
        for k,pos in enumerate(q):
            V[k]=Vector(pos)
            me.vertices[k].co=V[k]/1000
        me.update()
    return stats
