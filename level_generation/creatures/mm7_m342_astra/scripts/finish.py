from mesh import *

def finish(me,work,all_skin=False,check=False):
    import subprocess,fairing
    smooth={'Hair','Arm','Stocking','Skin','Neck','Bodice','Face','Brow','Hand','Nail','Sleeve','Band','Skirt','Petticoat','Chemise'}
    def snapshot():
        ts=[]
        tags=[]
        for t in me.loop_triangles:
            name=parts[t.polygon_index]
            if name not in smooth: continue
            x,y,z=t.center*1000
            d=1702-z
            # Eyelid, nostril, lip borders and the small folds inside the finger webs.
            if not all_skin and name=='Face' and y<-65 and (114<d<156 and 8<abs(x)<52 or 157<d<214 and abs(x)<25):continue
            if name=='Bodice' and abs(x)<55 and z<1290:continue
            if not all_skin and name in ('Hand','Nail') and max(t.vertices) in fingers:continue
            ts.append(list(t.vertices))
            tags.append('Skin' if name in ('Face','Neck','Brow','Arm','Leg','Hand','Nail') else name)
        return np.array([v.co[:] for v in me.vertices])*1000,np.array(ts),np.array(tags)
    fingers={i+off for off in (0,sections['arm_size']) for i in range(sections['palm']+63,sections['arms']+sections['arm_size'])}
    def relax(v,t,tags):
        free=sorted(set(t.flat)-set(sections['folds'][-1])-set(sections['earline']))
        np.savez(work/'form.npz',v=v,tri=t,tags=tags,sharp=sorted(creases),free=free,)
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
        for k,pos in zip(free,np.load(work/'form.npy')[free]):
            me.vertices[int(k)].co=Vector(pos)/1000
        me.update()
        me.calc_loop_triangles()
    for repeat in range(8):
        v,t,tags=snapshot()
        groups=fairing.pairs(v,t,tags,creases)
        stats=fairing.angles(v,t,groups)
        if check or all(g['maximum_deg']<34.99 for g in stats.values()) or repeat==7:break
        relax(v,t,tags)
    return stats

def roll_roots(me):
    # Let the rolls rise along the forehead before they turn back over the
    # crown. A hollow directly above the brow casts a hard slit in raking light.
    for a in me.vertices:
        x,y,z=a.co*1000
        if y>=-32 or z<=1604:continue
        blend=np.interp(z,[1604,1618,1654,1677],[0,1,1,0])*np.clip((-y-32)/40,0,1)
        front=-108+.006*x*x+2.7*exp(-(x/9)**2)+.004*max(0,z-1640)**2
        a.co.y+=blend*(front-y)/1000
    me.update()

def comb(me):
    for k in sections['pinna']:
        a=me.vertices[k]
        a.co.y-=.0055*np.clip((a.co.y-.012)/.009,0,1)
        high=np.clip((a.co.z-1.534)/.021,0,1)
        a.co.y-=.002*high
        a.co.z-=.0038*high
    peak=max(a.co.z for a in me.vertices)
    for k,a in enumerate(me.vertices):
        a.co.z+=(1.702316-peak)*np.clip((a.co.z-1.6)/(peak-1.6),0,1)
        V[k]=a.co*1000
    me.update()
    me.calc_loop_triangles()
    # Relax shading across changes in sampling density. Preserve lid, lip and garment edges.
    normals=[n.vector.copy() for n in me.corner_normals]
    adj=[[] for v in V]
    for e in me.edges:
        a,b=e.vertices
        adj[a].append(b)
        adj[b].append(a)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(5):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized()
              for links,n in zip(adj,soft)]
    fall={}
    for j,row in enumerate(sections['waves']):
        for i,k in enumerate(row):
            fall[k]=(j,i)
            fall[sections['waves_R'][j][i]]=(j,i)
    for f,tag in zip(me.polygons,parts):
        for k,j in zip(f.vertices,f.loop_indices):
            x,y,z=V[k]
            d=1702-z
            a=abs(x)
            n=normals[j]
            if tag in ('Face','Neck','Skin','Brow'):
                factor=.89
                if tag in ('Face','Brow') and y<-52:
                    factor=.92-.70*max(exp(-((a-31)/19)**6-((d-130)/11)**4),
                            exp(-(a/19)**4-((d-164)/12)**4),exp(-(a/26)**4-((d-191)/12)**4))
                n=n.lerp(soft[k],factor)
                if tag=='Skin' and y<-29 and 1330<z<1425 and a<100:
                    # Ease the shadow beneath the collarbone into the chest.
                    ridge=exp(-((a-53)/37)**2)
                    n.z+=ridge*(.2*exp(-((z-1405)/12)**2)-.38*exp(-((z-1375)/14)**2))
                if tag=='Face' and 141<d<220 and 23<a<62 and y<-16:
                    plane=Vector((x/65,y/94,(178-d)/125)).normalized()
                    n=n.lerp(plane,.68*sin(pi*(d-141)/79)*sin(pi*(a-23)/39))
            elif tag=='Hair':
                n=n.lerp(soft[k],.84).normalized()
                # Follow the same seven crests around the occiput and down the mantle.
                back=np.clip((y-53)/64,0,1)*np.clip((d-43)/110,0,1)
                wave=Vector((np.sign(x),-.4,-.5))*sin(.119*a+.031*y+.012*d)
                if a>62 and y<61 and d<162:
                    sweep=Vector((np.sign(x),y/108,(104-d)/126)).normalized()
                    n=n.lerp(sweep,.63*np.clip((a-62)/18,0,1)*np.clip((d-43)/54,0,1))
                    wave=Vector((0,.33,-.74))*sin(.12*d-.055*y)
                if y>40 and d<245:
                    # Flow down from the part in the same grooves as the longer locks.
                    flow=np.clip((y-40)/40,0,1)*np.clip((245-d)/60,0,1)
                    sweep=Vector((x/110,(y-4)/139,max(.28,(121-d)/115))).normalized()
                    n=n.lerp(sweep,.8*flow)
                    wave=wave.lerp(Vector((1.,-.32*x/100,.34*cos(.056*d)))*sin(.157*x+sin(.056*d)),flow)
                if k in fall:
                    row,i=fall[k]
                    wave=wave.lerp(Vector((np.sign(x),-.4*x/140,.48*np.cos(tau*(d-98)/118)))*sin(tau*i/3),min(1,row/3))
                    back*=min(1,.89+row/3)
                n+=float(.26+.19*back)*(wave-n*wave.dot(n))
                n.x+=.23*np.sign(x)*exp(-((a-29)/21)**2-((d-55)/41)**2)
                if d<125:
                    sweep=Vector((x/99,(y-6)/120,(107-d)/101)).normalized()
                    # Broad arcs run outwards from the part and sweep towards the nape.
                    across=Vector((-.5*x/80,1.,.15))
                    arc=.105*(y-.005*x*x)+.007*d
                    sweep+=.105*sin(arc)*(across-sweep*across.dot(sweep))
                    sweep.x-=.27*np.sign(x)*exp(-(a/12)**2)
                    n=n.lerp(sweep,.93*np.clip((125-d)/47,0,1))
            elif tag=='Ruffle':
                theta=np.arctan2(x,34-y)
                n+=Vector((cos(theta),sin(theta),0))*(.49*sin(12*theta+.43*sin(4*theta)))
            elif tag=='Nail':
                n=n.lerp(soft[k],.18)
            elif tag=='Shoe':
                n=n.lerp(soft[k],.37)
            elif tag in ('Sleeve','Frill','Skirt','Petticoat','Band','Hand','Bodice'):
                n=n.lerp(soft[k],.29)
                if tag=='Sleeve':
                    theta=np.arctan2(y-9,(a-258)*.89+(z-1137)*.456)
                    n+=Vector((-.9*np.sign(x)*sin(theta),cos(theta),-.45*sin(theta)))*(.55*sin(5*theta+2.35+.3*sin(2*theta)))
                if tag=='Frill' and a>200:
                    theta=np.arctan2(y-2,(a-304)*.89+(z-1010)*.456)
                    n+=Vector((-.9*np.sign(x)*sin(theta),cos(theta),-.45*sin(theta)))*(.4*sin(5*theta+2.8))
            if abs(x)<.01 and z>1380:n.x=0
            normals[j]=n.normalized()
    me.normals_split_custom_set(normals)
    me.update()
