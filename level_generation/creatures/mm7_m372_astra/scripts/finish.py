"""Fitted collar settings and soft portrait normals after cloth fairing."""
from mesh import *
from mathutils.bvhtree import BVHTree

def fit(v,t,g):
    # Carry the width of the cheek toward the mouth, tapering away before the lips and temples.
    head=v[:sections['head']]
    x,y,z=head.T
    dz=H-z-152
    f=np.exp(-((dz-26)/28)**2-((abs(x)-45)/18)**2-((y+64)/32)**2)*np.clip((59-abs(x))/10,0,1)
    # Blend back into the turn under the jaw and bring the hairline skin up to meet the locks.
    f*=.78+.22*np.clip((z-1494)/18,0,1)
    x+=np.sign(x)*5.75*f
    y-=3.9*f
    y-=.40*np.exp(-(x/9)**2-((z-1580)/11)**2)
    # Keep the frontal projection. Blend the tip into a straight bridge and taper under the chin.
    mid=np.array([34,40,47,55,70,85,101])
    forward=np.interp(z,z[mid[::-1]],(-y[mid[0]]+(z[mid[0]]-z[mid])*
        (-y[101]+1.5+y[mid[0]])/(z[mid[0]]-z[101])+y[mid])[::-1])
    y-=forward*np.exp(-(x/7.8)**2)*np.clip((z-1536)/9,0,1)*np.clip((-y-80)/13,0,1)
    y-=np.exp(-(x/19)**2)*np.clip((-y-67)/14,0,1)*np.clip((1514-z)/20,0,1)*np.clip((z-1474)/8,0,1)
    # Turn the bias cut to the front of the forearm. Reverse the ring parameter with the depth
    # reflection to preserve winding and keep the lining inside the bell.
    mirror=dict(zip(sections['arm'],sections['mirror']))
    for sign in [1,-1]:
        def side(row):return np.array(row if sign==1 else [mirror[i] for i in row])
        for j,row in enumerate(sections['bell'][1:9],1):
            ids=side(row)
            xx,yy,zz=v[ids[(-np.arange(len(ids)))%len(ids)]].T
            u=(.34,.69,1,1,1,1,1,.5,0)[j-1]
            pivot=243+68*u
            angle=radians(42)*u
            q=sign*xx-pivot
            h=16-yy
            v[ids,0]=sign*(pivot+q*cos(angle)-h*sin(angle)+36*u)
            v[ids,1]=16+q*sin(angle)+h*cos(angle)+14*u+q*.49*u+(.13*u)*(q*sin(angle)+h*cos(angle)+q*.49)
            v[ids,2]=zz
        ids=side(list(range(sections['forearm'],sections['arm'][-1]+1)))
        v[ids,1]+=100*np.clip((1140-v[ids,2])/105,0,1)
        # Re-seat the lining around the turned forearm.
        fore=sections['forearm']
        for j,row in enumerate([sections['bell'][9]]+[range(i,i+14) for i in range(fore,fore+42,14)]):
            a=np.arange(len(row))*2*pi/len(row)
            rr=[45,32,29,25][j]
            v[side(list(row))]=np.column_stack((sign*([250,256,269,290][j]+rr*np.cos(a)),
                [21,26,38,53][j]+rr*np.sin(a),[1147,1134,1090,1040][j]+9*np.cos(a)+7*np.sin(a)))
    # Re-fair only the turned sleeves, arm returns and the softened edges of the bridge.
    from smooth import groups
    import subprocess
    free=np.unique(t[np.isin(g,['Arm','Lining','Sleeve'])])
    bridge=np.where((abs(x)<23)&(y<-76)&(z>1536)&(z<1607)&(np.arange(len(x))!=101))[0]
    bridge=np.setdiff1d(np.intersect1d(bridge,t[g=='Face']),[281,311,34])
    free=np.setdiff1d(free,np.unique(t[g=='Hand']))
    np.savez(work/'bias.npz',v=v,tri=t,tags=groups(g),sharp=np.array(sorted(creases)),free=np.r_[free,bridge],depth_only=bridge)
    subprocess.run(['python3',str(P/'scripts/fairing.py'),work/'bias.npz',work/'biased.npy'],check=True,timeout=140)
    fair=np.load(work/'biased.npy')
    v[free]=fair[free]
    v[bridge,1]=fair[bridge,1]
    # Close the cuff towards the floor, retaining the existing rings and frozen triangle corners.
    from bell import cut
    shape,coords,basis,shift=cut(v,sections)
    ids=sum(sections['bell'][1:9],[])
    v[ids]=shape
    v[[mirror[i] for i in ids]]=shape*[-1,1,1]
    np.savez(work/'cuffs.npz',coords=coords,basis=basis,shift=shift)
    rails=np.array([ids,[mirror[i] for i in ids]]).ravel()
    np.savez(work/'cuff_cut.npz',v=v,tri=t,tags=groups(g),sharp=np.array(sorted(creases)),free=rails)
    subprocess.run(['python3',str(P/'scripts/fairing.py'),work/'cuff_cut.npz',work/'cuff_fair.npy'],check=True,timeout=140)
    v[rails]=np.load(work/'cuff_fair.npy')[rails]
    # Seat the lowest beads just above the rolled edge and keep the gold spacers centred.
    for j in range(10,17):
        shift=np.array([0,-1.5,4.7])*((4-abs(j-13))/4)
        v[sections['jewels'][j+1]]+=shift
        if j%2==0:v[sections['face_wire'][j//2]]+=shift
        marks[f'bead{j}']=v[sections['jewels'][j+1]].mean(0).tolist()
    # Ease the return under the middle fold towards the chest centre.
    r=sections['hood'][12]
    v[r,1]-=1.2*np.exp(-(v[r,0]/56)**2)*np.clip(-v[r,1]/70,0,1)
    body=BVHTree.FromPolygons(v,t[np.isin(g,['Skin','Bodice'])],all_triangles=True)
    wire=sections['collar_wire']
    for j,gem in enumerate(sections['collar_gems']):
        c=v[gem].mean(0)
        axis=Vector((.85*c[0],c[1],max(10,c[2]-1330))).normalized()
        p,n,_,_=body.ray_cast(Vector(c)+axis*45,-axis,90)
        assert p is not None
        c1=np.array(p+axis*6.6)
        v[gem]+=c1-c
        if j%2==0:
            rail=wire[j//2]
            v[rail]+=c1-v[rail].mean(0)
    for rails,path in zip(sections['seam_rails'],sections['seam_paths']):
        for rail,i in zip(rails,path):
            v[rail]+=v[i]-v[rail].mean(0)+[0,-.52,0]
    for key in ('nostril','nostril_R'):
        v[marks[key]]+=[0,1.35,1.45]
    return v

def polish(me):
    xyz=np.array([p.co[:] for p in me.vertices])*1000
    normals=[n.vector.copy() for n in me.corner_normals]
    adj=[[] for p in me.vertices]
    for e in me.edges:
        i,j=e.vertices
        adj[i].append(j)
        adj[j].append(i)
    soft=[v.normal.copy() for v in me.vertices]
    for _ in range(3):
        soft=[(sum((soft[i] for i in links),Vector())/len(links)+n).normalized() for links,n in zip(adj,soft)]
    radial={}
    for gem in sections['jewels']:
        c=xyz[gem].mean(0)
        for k in gem:radial[k]=Vector(xyz[k]-c).normalized()
    for f in me.polygons:
        tag=parts[f.index]
        for j,k in zip(f.loop_indices,f.vertices):
            x,y,z=xyz[k]
            d=H-z
            n=normals[j]
            if k in radial:n=radial[k]
            if tag in ('Face','Brow','Neck'):
                w=.98 if abs(x)>29 and d>129 or d<102 or y>-59 else .44
                if d>196:w=.95
                n=n.lerp(soft[k],w)
            if tag in ('Skin','Arm','Hand','Bodice','Sleeve','Lining'):n=n.lerp(soft[k],.38)
            if tag=='Hair':
                n=n.lerp(soft[k],.73)
            if tag=='Skirt':n=n.lerp(soft[k],.16)
            if abs(x)<.001 and z>1380 and k not in radial and tag not in ("Roll","Veil"):n.x=0
            normals[j]=n.normalized()
    me.normals_split_custom_set(normals)
    me.update()
