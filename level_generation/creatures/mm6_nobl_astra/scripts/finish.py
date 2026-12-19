"""Broad relief along the actual flow of the hair, glove pads and wool, retained in corner normals."""
from mesh import *
def shape_normals(me):
    links=[[] for p in V]
    for e in me.edges:
        a,b=e.vertices
        if not e.use_edge_sharp:
            links[a].append(b)
            links[b].append(a)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(3):
        soft=[(sum((soft[i] for i in adj),Vector())+len(adj)*n).normalized() if adj else n
              for adj,n in zip(links,soft)]
    ns=[n.vector.copy() for n in me.corner_normals]
    for f,tag in zip(me.polygons,parts):
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=V[k]
            d=1700-z
            u=abs(x)
            s=np.sign(x)
            y-=38
            n=ns[j]
            blend=0
            wave=Vector()
            if tag=='Hair':
                front=np.clip((-y-54)/36,0,1)
                back=np.clip((y-12)/64,0,1)
                # Two families of comb lines meet above the temples, then run down to the nape.
                t=np.clip((d-16)/65,0,1)
                a=np.arctan2(u,y)
                phase=15*a+.9*sin(a*2)+1.85*exp(-((d-60)/48)**2)
                flow=Vector((s*cos(a),-sin(a),.16))*sin(phase)
                crest=Vector((s*.44,1,.43))*sin(.196*y-.095*u)
                wave=crest.lerp(flow,t)*.43
                frontwave=Vector((s,.22,-.72))*sin(.14*u-.23*d-.08*y+1.9*sin(u*.068))
                wave=wave.lerp(frontwave*.32,front)
                # Fade comb relief into the scalp where the two wings leave the part.
                wave.x-=.15*s*exp(-(u/7)**2)*(1-t)
                blend=.77
                wave.z+=.17*front*sin(.225*(d+.023*(u-22)**2))
                if d<80 and y<-59:
                    wave*=np.clip((53+.011*u*u-d)/24,0,.60)
                    blend=.52
            elif tag=='Moustache':
                wave=Vector((s,0,-.42))*sin(.93*u-.32*d)*.63
                blend=.48
            elif tag in ('Face','Brow'):
                central=exp(-((d-155)/20)**2-(u/17)**2)
                blend=(.56+.31*exp(-((u-47)/17)**2-((d-166)/27)**2))*(1-central)
                wave.z+=.24*sin((d-125)*.44)*exp(-((d-128)/7)**2-((u-30)/13)**2)
                if 105<d<127 and 13<u<51:blend=.36
            elif tag=='Cord':
                blend=.10
                # Follow the longitudinal slopes on both sides of each spiral valley.
                t=Vector((y+10,-x,0)).normalized()
                wave=t*(.22*sin(39*np.arctan2(x,y)+2*f.normal.z))
            elif tag=='Stock':blend=.65
            elif tag in ('Hand','Sleeve','Trousers','Tunic','Shoe'):
                blend=.34
                if tag=='Hand':blend=.56
                if tag=='Sleeve':
                    wave.z=.33*sin(.116*z+.053*y+.035*u)*exp(-((z-1170)/55)**2)
                if tag=='Trousers':wave.z=.29*sin(.102*z+.038*x+.02*y)*exp(-((z-544)/68)**2)
                if tag=='Tunic':
                    a=np.arctan2(x,-y)
                    wave=Vector((.21*cos(a),.21*sin(a),.28))*sin(11*a+.047*z)*exp(-((z-1144)/48)**2)
            elif tag in ('Mantle','Panel'):
                wave.x=.095*sin(.06*x-.022*z)*min(1,u/96)
                blend=.46
            if blend:n=n.lerp(soft[k],blend).normalized()
            ns[j]=(n+wave-n.dot(wave)*n).normalized()
    me.normals_split_custom_set(ns)
    me.update()
