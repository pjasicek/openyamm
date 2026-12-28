"""Fit the MakeHuman cage in millimetres. Keep its continuous face, neck, axilla and finger webs."""
import bpy,bmesh,numpy as np
from pathlib import Path
from math import pi
P=Path(__file__).resolve().parents[1]
W=P/'work'
mh=np.load(W/'base.npz')
V=np.array
X,Y,Z=np.eye(3)
def smooth(t,a,b):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)
def g(t,c,r):return np.exp(-((t-c)/r)**2)
def unit(v):return v/np.linalg.norm(v)
def mix(a,b,x):return a+(b-a)*x[:,None]
def rot(angle):
    c=np.cos(np.radians(angle));s=np.sin(np.radians(angle))
    return V([[c,0,s],[0,1,0],[-s,0,c]])
def armframe(d):
    z=-unit(d);x=unit(np.cross(Y,z))
    return np.stack((x,np.cross(z,x),z),axis=1)
def unbind(v,s):
    p=[174*s,0,1423]
    return (v-p)@rot(-s*29)+p
def bind(v,s):
    p=[174*s,0,1423]
    return (v-p)@rot(-s*29).T+p
def fit():
    names=mh['bn'].tolist()
    J=dict(zip(names,mh['head']*1000))
    K=dict(zip(names,mh['tail']*1000))
    v=mh['co']*1000
    tn=mh['tn'].tolist()
    T=mh['T']
    for name,q in [('cheek-volume-decr',.8),('cheek-bones-incr',.6),('cheek-inner-decr',.36),
            ('mouth-upperlip-volume-decr',.9),('mouth-lowerlip-volume-decr',.72),
            ('eye-bag-incr',.55),('mouth-scale-horiz-incr',.4),('mouth-laugh-lines-in',.8)]:
        for k in ([name] if name in tn else ['l-'+name,'r-'+name]):
            v+=1000*q*T[tn.index(k)]
    M=mh['W']
    M/=np.maximum(M.sum(1,keepdims=True),1e-8)
    def grp(*prefix):return M[:,[i for i,n in enumerate(names) if n.startswith(prefix)]].sum(1)
    x,y,z=v.T
    zfit=np.interp(z,[0,920,1000,1130,1270,1394,1450,1510,1739],[0,927,1002,1150,1328,1423,1468,1518,1745])
    # The upper lip stays attached to the maxilla while the mandible drops.
    jaw=grp('jaw','oris02','oris01','oris06','oris07','tongue')
    j=smooth(z,1560,1554)*smooth(y,-50,-115)
    j=np.maximum(j,jaw*smooth(z,1565,1557))*smooth(z,1450,1515)
    u=abs(x)
    body=np.c_[x*np.interp(z,[930,1050,1200,1290,1400,1470,1510,1555,1595,1650,1720],
                [.905,.92,.99,.97,.94,1,.95,.94,1.08,1.09,1.12]),
        y+np.interp(z,[900,1000,1090,1200,1320,1430,1490,1550,1740],[14,27,34,25,17,12,23,36,36])+j*4,zfit-j*12]
    arm=grp('upperarm','lowerarm','wrist','metacarpal','finger')
    arm=np.maximum(arm,smooth(u,146,238)*smooth(z,1160,1260))
    lower=grp('lowerarm','wrist','metacarpal','finger')
    palm=grp('wrist','metacarpal','finger')
    fingers=np.stack([grp('finger'+str(i)) for i in range(1,6)],axis=1)
    out=body.copy()
    for side,s in [('L',1),('R',-1)]:
        a,b,c=[J[k+'.'+side] for k in ('upperarm01','lowerarm01','wrist')]
        upper=(v-a)@armframe(b-a)
        upper[:,2]*=294/np.linalg.norm(b-a)
        upper+=V([s*174,0,1423])
        fore=(v-b)@armframe(c-b)
        fore[:,2]*=250/np.linalg.norm(c-b)
        fore+=V([s*174,0,1129])
        straight=mix(upper,fore,lower)
        if s==1:
            # Frame the finger rays from the wrist across the back of the hand.
            kn=[J[f'finger{i}-1.L'] for i in range(2,6)]
            up=unit(c-np.mean(kn,0))
            across=unit(kn[-1]-kn[0])
            outward=unit(np.cross(across,up))
            axis=np.cross(up,outward)
            base=(v-c)@np.stack([outward,axis,up],axis=1)
            h=np.clip(-base[:,2]/92,0,1)
            fitted=base*[.94,.97,.76]+[174,0,879]
            fitted[:,0]+=17*h
            for i in range(5):
                keys=[f'finger{i+1}-{k}.L' for k in (1,2,3)]
                pts=V([J[k] for k in keys]+[K[keys[-1]]])
                # Curl each phalanx with the skin it owns. Thumb wraps from the radial side.
                ray=np.zeros_like(v)
                for k,key in enumerate(keys):
                    a0=pts[k]; d=pts[k+1]-a0
                    dz=unit(d)
                    if i:
                        dy=unit(axis-dz*(axis@dz));dx=unit(np.cross(dz,dy))
                        along,lat,depth=((v-a0)@np.stack([dz,dy,dx],axis=1)).T
                        angle=np.radians(np.array([2,69,133,197])*(.91 if i==4 else 1))
                        th=angle[k]+(angle[k+1]-angle[k])*along/np.linalg.norm(d)
                        r=32+depth*.98
                        pos=np.c_[155+r*np.cos(th),[-32,-11,11,32][i-1]+lat*1.03,806-r*np.sin(th)]
                    else:
                        chain=V([[185,-23,852],[154,-36,841],[121,-36,828],[113,-18,798]])
                        f0=armframe(d)
                        f1=armframe(chain[k+1]-chain[k])
                        local=(v-a0)@f0
                        local[:,2]*=np.linalg.norm(chain[k+1]-chain[k])/np.linalg.norm(d)
                        pos=local@f1.T+chain[k]
                    ray+=M[:,names.index(key),None]*pos
                if i==0:plain=fitted.copy()
                fitted+=ray-fingers[:,i,None]*plain
            straight=mix(straight,fitted,palm)
        loc=bind(straight,s)
        aweight=smooth(arm,0,.98)*(s*x>0)
        out=mix(out,loc,aweight)
    return out, np.c_[arm,lower,palm,fingers],v
def mesh(name,v,ids,attrs=None):
    f=mh['faces'];f=f[np.isin(f,ids).all(1)]
    idx,f=np.unique(f,return_inverse=True)
    data=bpy.data.meshes.new(name)
    data.from_pydata(v[idx].tolist(),[],[list(dict.fromkeys(row)) for row in f.reshape(-1,4).tolist()])
    if attrs is not None:
        for k,q in enumerate(attrs.T):
            attr=data.attributes.new(f'p{k}','FLOAT','POINT')
            attr.data.foreach_set('value',np.ascontiguousarray(q[idx],'f'))
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    return ob
def coords(ob):
    v=np.empty(3*len(ob.data.vertices),'f')
    ob.data.vertices.foreach_get('co',v)
    return v.reshape(-1,3).astype(float)
def update(ob,v):
    ob.data.vertices.foreach_set('co',np.ascontiguousarray(v,'f').ravel())
    ob.data.update()
def attr(ob,k):
    v=np.empty(len(ob.data.vertices),'f')
    ob.data.attributes[k].data.foreach_get('value',v)
    return v
def modify(ob,typ,**kwargs):
    modifier=ob.modifiers.new(typ,typ)
    for k,v in kwargs.items():setattr(modifier,k,v)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.object.modifier_apply(modifier=modifier.name)
def cut(ob,remove,fill=True):
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if remove[v.index]],context='VERTS')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.delete(bm,geom=[e for e in bm.edges if not e.link_faces],context='EDGES')
    if fill:
        bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
        assert all(e.is_manifold for e in bm.edges),ob.name
    bm.to_mesh(ob.data);bm.free()
def finish(ob,label,goal):
    # The high resolution skin remains available for baking and the grey comparison.
    modify(ob,'TRIANGULATE',quad_method='BEAUTY')
    mesh=ob.data
    v=coords(ob)
    f=np.empty(len(mesh.polygons)*3,'i')
    mesh.polygons.foreach_get('vertices',f)
    nor=np.empty(v.size,'f')
    mesh.vertices.foreach_get('normal',nor)
    np.savez(W/(label+'_high.npz'),v=v*.001,f=f.reshape(-1,3),n=nor.reshape(-1,3))
    print(label,len(v),'fine points',len(f)//3,'triangles',flush=True)
    modify(ob,'DECIMATE',ratio=goal/len(mesh.polygons),use_collapse_triangulate=True)
    bm=bmesh.new();bm.from_mesh(ob.data)
    assert all(e.is_manifold for e in bm.edges),label
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data);bm.free()
    print('game',len(ob.data.polygons))
def paint(co,col,tone,strength):
    return mix(co,np.broadcast_to(col[tone],co.shape),np.clip(strength,0,1))

def face(v,col,colors):
    x,y,z=v.T.copy();u=abs(x)
    front=smooth(y,-36,-78)
    orbit=g(u,32,21)*g(z,1631,13)*front
    hollow=g(u,52,16)*g(z,1583,22)*front
    temple=g(u,70,20)*g(z,1641,32)*g(y,-58,30)
    ridge=g(u,30,27)*g(z,1650-.12*u,7)*front
    v[:,0]-=np.sign(x)*(7*hollow+5*temple)
    v[:,1]+=10*hollow+6*temple-7*ridge-4*g(u,52,13)*g(z,1608,9)*front
    v[:,1]+=orbit*np.where(x<0,19,2)
    v[:,2]-=-.6*g(z,1637,4)*g(x,32,14)*front
    # Lower the alae into the nasal cavity, leave only the upper bridge.
    hole=np.hypot(x/(13-.24*np.clip(z-1597,-16,16)),(z-1596)/19)+.075*np.sin(x*.48+z*.29)
    nose=smooth(y,-89,-111)*smooth(hole,1.58,.65)
    v[:,1]+=nose*(np.maximum(-103-y,0)*.92+15*smooth(hole,1.1,.60))
    col=paint(col,colors,3,smooth(hole,1.25,.78)*front)
    col=paint(col,colors,4,smooth(hole,.96,.58)*front)
    col=paint(col,colors,12,orbit*.85)
    col=paint(col,colors,7,smooth(orbit,.18,.60)*(x<0))
    # Slack, partly retracted upper lip. Expose chipped incisors under the edge.
    lip=g(u,0,29)*g(z,1562,7)*front
    v[:,2]+=3.7*lip*(1+.58*np.sin(.22*x))
    v[:,1]+=1.7*lip
    inner=smooth(y,-115,-105)*smooth(y,-50,-67)*smooth(u,34,21)*smooth(z,1519,1547)*smooth(z,1587,1567)
    opening=smooth(u,26,16)*smooth(z,1542,1552)*smooth(z,1565,1559)*front
    v[:,1]+=10*opening
    col=paint(col,colors,7,np.maximum(opening,inner))
    col=paint(col,colors,9,.62*lip)
    # Tear across the cheek and a larger split in the scalp. Move skin inward along its radial direction.
    for cx,cy,cz,rx,ry,rz in [(-52,-91,1600,17,25,15),(-57,-64,1698,32,45,33)]:
        rr=np.sqrt(((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2)
        rr+=.104*np.sin(.11*y+.09*z)+.053*np.cos(.27*x-.26*z)+.023*np.cos(.41*y-.17*x)
        d=5*smooth(rr,1.07,.75)-1.4*g(rr,1.07,.12)
        v[:,0]+=.78*d;v[:,1]+=.59*d
        v[:,2]-=d*(cz>1650)*.46
        col=paint(col,colors,11,smooth(rr,1.16,.83))
        col=paint(col,colors,2,smooth(rr,.97,.72))
    # Fine mouth folds, crows' feet and forehead striae.
    v[:,1]+=front*(2.2*g(u,18+.42*(1587-z),2.6)*g(z,1571,24)
          +1.4*g(z,1616+.18*(u-31),2.1)*g(u,35,18)
          +.72*np.sin((z+.004*x*x)*.88)*g(z,1659,12)*g(u,0,47))
    return col
def torso(v,co,colors,aw):
    x,y,z=v.T.copy();u=abs(x)
    tr=(1-smooth(aw,.07,.6))*smooth(z,970,1040)
    front=smooth(y,-5,-63)*tr
    back=smooth(y,15,75)*tr
    # Heavy pectorals, with the bottom edge hanging under the sternum.
    floor=1287+.0032*(u-76)**2+3*np.sin(x*.025)
    plate=(abs((u-80)/75)**3+abs((z-floor-51)/60)**3)**(1/3)
    v[:,1]+=front*(-9*smooth(plate,1.33,.68)+8*g(z,floor,10)*g(u,72,65)
             +8*g(x,0,9)*g(z,1353,84)-8*g(z,1420+.21*u,9)*g(u,85,77))
    # Dry breastplate under a continuous clavicle, flattened toward the outer edge.
    depth=-119+.00094*(u-55)**2+.13*(z-1336)
    v[:,1]+=front*.72*smooth(plate,1.28,.72)*(depth-v[:,1])
    for j,h in enumerate([1245,1182,1122]):
        d=(abs((u-37)/(36-j*1.6))**3+abs((z-h+.11*u-.03*x)/31)**3)**(1/3)
        v[:,1]-=front*(14-j)*smooth(d,1.26,.33)
    v[:,1]+=front*(6*g(u,74,8)*g(z,1170,108)+5*g(u,0,6)*g(z,1175,116)
              +7*g(u,0,11)*g(z,1073,10)-6*g(u,35+.36*(z-1480),7)*g(z,1486,81))
    for j in range(4):
        v[:,1]-=front*5*g(z,1237+.57*(u-98)-j*29,10)*g(u,103,23)
    v[:,1]+=back*(8*g(u,94,58)*g(z,1340,94)+8*g(u,38,19)*g(z,1167,123)
            -14*g(u,0,11)*g(z,1270,217)+2*g(z,1370+.26*(u-80),23)*g(u,100,60))
    v[:,1]+=back*(-10*g(z,1395,44)*g(u,78,56)+7*g(z,1283,85)*g(u,67,61))
    v[:,1]+=back*1.6*g(u,0,12)*np.sin(.12*z)
    sore=0
    for s in [-1,1]:
        sore+=g(x,78*s,29)*g(z,1331-s*12,18)*front+g(x,99*s,28)*g(z,1360+s*14,19)*back
    sore*=1+.16*np.sin(.21*x+.11*z)+.10*np.cos(.27*z)
    v[:,1]-=np.sign(y)*sore*4.5
    co=paint(co,colors,3,np.minimum(1,sore*1.7))
    # The cavity follows the rib cage, tucked under a ragged lip.
    theta=np.arctan2(-y/105,-x/148)
    rr=np.hypot(theta/.94,(z-1180+39*theta)/116)+.057*np.sin(.075*z+theta*6)+.02*np.sin(.19*z+13*theta)+.053*np.cos(17*theta+.064*z)
    open_=smooth(rr,1.06,.79)*tr
    v[:,0]+=59*open_-3.8*g(rr,1.06,.11)*tr
    v[:,1]+=np.sin(theta)*open_*34
    co=paint(co,colors,3,smooth(rr,1.15,.85)*tr)
    co=paint(co,colors,4,open_*.84)
    v[:,0]+=open_*2*np.sin(z*.28+theta*6)
    # Drag fine dry folds across the oblique muscles and gather the base of the neck.
    v[:,1]+=front*(1.55*np.sin(.47*z+.10*u)*g(z,1069,33)*g(u,85,25)
                    +1.25*np.sin(.45*z-.06*u)*g(z,1486,28)*g(u,0,34))
    return co
def arm(v,co,colors,aw):
    for s in [1,-1]:
        mask=(s*v[:,0]>0)&(aw>.04)
        p=unbind(v[mask],s)
        x,y,z=p.T.copy();u=s*x-174
        front=smooth(y,5,-36)
        p[:,:2]+=np.c_[u,y]*(.15*g(z,1210,213)+.24*g(z,993,123))[:,None]
        biceps=g(z,1250,71)*g(u,0,35)
        tri=g(z,1283,99)*g(u,10,37)
        p[:,1]+=(-9*biceps*front+8*tri*smooth(y,0,41))*aw[mask]
        p[:,0]+=s*(7*g(z,1370,74)*smooth(u,26,54)-4*g(z,1280,17)*smooth(u,25,54))
        p[:,1]-=g(z,1013,95)*front*(4*np.sin(.145*u+.016*z)+2)
        p[:,1]+=front*1.6*g(z,1118-.12*u,18)*np.sin(.41*z+.13*u)
        # Paired muscle bellies separated by a shallow groove, ridges of the olecranon
        # and two narrow winding veins above the long flexors.
        outer=smooth(u,12,43)
        p[:,0]+=s*outer*(8*g(z,1352,58)-6*g(z,1283,18)+5*g(z,1227,48)-5*g(z,1140,27)
            -5*g(y,-5+.17*(z-1250),8)*g(z,1248,82))
        p[:,1]+=smooth(y,2,33)*(6*g(z,1127,14)*g(u,3,16)+5*g(z,1308,60)-4*g(z,1182,32))
        p[:,1]-=front*(6*g(z,1223,56)*g(u,0,23)-5*g(z,1146,17)+4*g(z,1081,43)*g(u,-7,29))
        for k in (-1,1):
            p[:,1]-=front*(3*g(z,983,74)*g(u,k*12-.06*(z-960),3)
                  +2*g(z,1195,140)*g(u,k*(16+5*np.sin(.044*z))-.08*(z-1240),3))
        if s==1:
            edge=959+18*np.sin(u*.11)+16*np.cos(y*.18)+34*g(u,11,8)
            blood=smooth(z,edge+14,edge-12)*smooth(z,827,887)
            co[mask]=paint(co[mask],colors,11,blood)
        else:
            p[:,2]-=smooth(z,1093,1044)*(10*np.sin(.2*u)+11*np.sin(.15*y)+15*np.sin(.1*u+.09*y))
            co[mask]=paint(co[mask],colors,3,smooth(z,1098+15*np.sin(.12*u),1050))
        v[mask]=mix(v[mask],bind(p,s),smooth(aw[mask],.035,.74))
    return co
def make_skin(colors):
    p,atts,raw=fit()
    ids=mh['g_body']
    ob=mesh('Skin',p,ids,atts)
    a=attr(ob,'p0')
    v=coords(ob)
    cut(ob,((a<.2)&(v[:,2]<970))|((v[:,0]<0)&(a>.2)&(unbind(v,-1)[:,2]<1024)))
    modify(ob,'SUBSURF',levels=2)
    v=coords(ob)
    assert len(v)>50000
    a=attr(ob,'p0')
    co=np.tile(colors[0],(len(v),1))
    v[:,:2]*=(1-.10*smooth(v[:,2],1040,977)*(a<.01))[:,None]
    co=face(v,co,colors)
    co=torso(v,co,colors,a)
    co=arm(v,co,colors,a)
    # Relax the shoulder shelf along the original quad rings before reduction.
    edges=np.empty(len(ob.data.edges)*2,'i')
    ob.data.edges.foreach_get('vertices',edges)
    e=edges.reshape(-1,2)
    i,j=np.vstack([e,e[:,::-1]]).T
    jx=np.bincount(i)
    for _ in range(13):
        x,y,z=v.T
        weight=smooth(z,1235,1320)*smooth(z,1510,1450)*smooth(abs(x),24,80)*smooth(abs(x),260,168)
        avg=np.column_stack([np.bincount(i,c[j])/jx for c in v.T])
        v+=.67*(avg-v)*weight[:,None]
    update(ob,v)
    color(ob,co)
    finish(ob,'skin',6700)
    return ob,raw
def color(ob,co):
    c=ob.data.color_attributes.new(name='Clay',type='FLOAT_COLOR',domain='POINT')
    c.data.foreach_set('color',np.ascontiguousarray(np.c_[co,np.ones(len(co))],'f').ravel())
def feet(v,colors):
    out=[]
    for s,k in [(1,'L'),(-1,'R')]:
        ids=mh['g_body']
        q=v.copy()
        q[:,0]=s*88+(q[:,0]-s*189.9)*.96
        q[:,1]+=12.2
        q[:,2]*=1.04
        x,y,z=q.T
        q[:,0]+=s*6*g(z,78,14)*g(y,0,18)*np.sign(x-s*88)
        q[:,2]+=2*g(z,38,12)*g(y,-94,50)*np.sin(x*.29)
        q[:,2]=np.maximum(z-2,0)
        ob=mesh(k+' foot',q,ids[(v[ids,0]*s>0)&(v[ids,2]<(131 if s<0 else 179))])
        cut(ob,np.zeros(len(ob.data.vertices),bool))
        modify(ob,'SUBSURF',levels=1)
        p=coords(ob)
        x,y,z=p.T
        toes=mh['tail'][[i for i,n in enumerate(mh['bn']) if n.startswith('toe') and n.endswith(k) and n[5]==('2' if n[3]=='1' else '3')]]*1000
        nails=sum(g(x,s*88+.96*(a-s*189.9),8 if i==0 else 6)*g(y,b+20,8) for i,(a,b,c) in enumerate(toes))*smooth(z,12,22)
        p[:,2]+=2.5*nails
        color(ob,paint(np.tile(colors[0],(len(x),1)),colors,2,nails*.84))
        update(ob,p)
        finish(ob,'foot'+k,424)
        out.append(ob)
    return out
def trousers(v,colors):
    ids=mh['g_helper-tights']
    ob=mesh('Trousers',v,ids[(v[ids,2]<1100)&(abs(v[ids,0])<245)&(v[ids,2]>66)])
    modify(ob,'SUBSURF',levels=3)
    q=coords(ob)
    x,y,z=q.T.copy()
    side=np.sign(x)
    # Centre the cloth on the bind legs, following the original seat and crotch across the middle.
    t=smooth(z,919,766)
    cx=np.interp(z,[80,190,360,530,700,780,860],[193,191,173,146,114,106,100])
    cy=np.interp(z,[80,210,355,522,700,820,910,980,1040],[-13,-8,0,-29,-42,-37,-20,-29,-32])
    x=abs(x)-(cx-88)*t
    y-=cy
    r=np.hypot(x-88,y)
    a=np.arctan2(y,x-88)
    length=np.interp(z,[68,192,365,520,760,820],[58,59,68,71,79,85])
    z+=np.minimum(0,z-95)*.1
    folds=4*np.sin(a*5+z*.007)+2.5*np.cos(a*8-.012*z)
    folds+=g(z,500,91)*(8*np.sin(.087*z+np.sin(2*a)*2)+4*np.cos(.15*z+3*a))*(.66+.36*np.sin(a))
    folds+=g(z,129,46)*6*np.sin(.11*z+2*np.sin(a))
    folds+=g(a,.06,.044)*3+g(a,-.08,.04)*1.8
    rr=.22*r+.78*length+folds
    x+=np.cos(a)*(rr-r)*t
    y+=np.sin(a)*(rr-r)*t
    tight=smooth(z,882,1016)
    x*=1-.045*tight
    y*=1+.04*smooth(z,790,876)
    y+=12*g(x,0,22)*g(z,899,52)*smooth(y,-50,-87)
    y-=g(z,876+.43*x,47)*smooth(y,-40,-105)*(8*np.sin(.114*z-.052*x)+5*np.sin(.06*x))
    y+=np.sign(y)*g(z,848,80)*g(x,86,69)*5*np.cos(.096*z+.036*x)
    y+=4*g(z,845+.62*x,16)*smooth(y,-40,-105)
    y-=g(x,0,22)*g(z,883,64)*smooth(y,54,104)*10
    # Let the waistband draw in under the braid.
    line=(x/156)**2+(y/113)**2
    gather=1+smooth(z,940,992)*(np.sqrt(1/np.maximum(line,.12))-1)*.86
    q=np.c_[x*side*gather,y*gather,z]
    # Cut the hems and the holes in the cloth. Each tear returns inward to the exposed surface.
    bottom=np.where(side>0,100+6*np.sin(4*a),493+38*np.cos(a)+18*np.sin(5*a)+29*np.cos(8*a)+18*np.sin(13*a))
    tears=np.minimum.reduce([np.hypot((x-114)/16,(z-557)/57)+2*(y>0)+2*(side<0),
        np.hypot((x-96)/10,(z-302)/39)+2*(y>0)+2*(side<0),
        np.hypot((x-120)/14,(z-367)/45)+2*(y<0)+2*(side<0),
        np.hypot((x-104)/21,(z-815)/15)+2*(y>0)+2*(side>0),
        np.hypot(y/17,(z-701)/41)+2*(x<126)+2*(side>0)])
    tears+=.16*np.sin(.11*z+.09*x)+.14*np.cos(.17*x+.11*y)+.06*np.cos(.37*z+.19*x)
    update(ob,q)
    cut(ob,(z<bottom)|(z>1046)|(tears<1),False)
    bm=bmesh.new();bm.from_mesh(ob.data)
    edge=[e for e in bm.edges if e.is_boundary]
    rim={p for e in edge for p in e.verts}
    for p in rim:
        x,y,z=p.co
        if z>1010:p.co.z=1040+3*np.cos(.05*x)
        elif z<150:p.co.z=92+4*np.sin(.07*y)
        else:
            p.co.z+=float(3*np.sin(.17*x+.09*z)-13*g(np.cos(.14*y-.07*x+.21*z),1,.04))
    new=bmesh.ops.extrude_edge_only(bm,edges=edge)['geom']
    for p in new:
        if not isinstance(p,bmesh.types.BMVert):continue
        x,y,z=p.co;axis=88*np.sign(x) if z<820 else 0
        p.co.x=axis+(x-axis)*.81;p.co.y*=.82
    # Seal the skin visible down the returns. It remains inset at the openings.
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    bm.verts.index_update()
    co=np.tile(colors[1],(len(bm.verts),1))
    for p in rim:
        if 160<p.co.z<968:co[p.index]=colors[10]
    for p in new:
        if isinstance(p,bmesh.types.BMVert) and 160<p.co.z<968:co[p.index]=colors[3]
    bm.to_mesh(ob.data);bm.free()
    color(ob,co)
    finish(ob,'pants',1650)
    return ob
