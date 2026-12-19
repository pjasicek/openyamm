"""Resample along the hand guides, retaining their centre lines and vertex budget."""
from mesh import *
from arms import paths,thumbRims,digits,measure
import fairing
import subprocess

def connect(v,a,b,tri):
    i=j=0
    while i<len(a) or j<len(b):
        p,q=a[i%len(a)],b[j%len(b)]
        u,t=a[(i+1)%len(a)],b[(j+1)%len(b)]
        if j==len(b) or (i<len(a) and np.linalg.norm(v[u]-v[q])<np.linalg.norm(v[p]-v[t])):
            tri.append([p,u,q])
            i+=1
        else:
            tri.append([p,t,q])
            j+=1

def resample(v,triangles,labels):
    source=v.copy()
    new=[]
    allocated=[]
    for j,rows in enumerate(paths):
        digit=j%5
        thumb=digit==0
        start=len(new)
        first=0 if thumb else 1
        ids=sum(rows[first:],[])
        allocated.extend(ids)
        centers=np.array([v[row].mean(0) for row in rows])
        lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centers,axis=0),axis=1))]
        lengths/=lengths[-1]
        def center(f):return np.array([np.interp(f,lengths,y) for y in centers.T])
        if thumb:
            stations=[.01,.18,.33,.51,.685,.81,.928,1]
            sizes=[10,10,10,10,10,8,7,7]
            radii=[14.5,12.1,10.8,9.9,9.1,8.6,8.1,5.25]
        else:
            stations=[.114,.256,.452,.66,.828,.94,1]
            sizes=[10,10,10,10,10,8,8]
            radii=np.array([1.05,1.07,.90,.835,.8,.785,.54])*[0,8.7,8.9,8.42,7.7][digit]
        assert sum(sizes)==len(ids)
        base=source[rows[4][1]]-centers[4]
        boundary=thumbRims[j//5] if thumb else rows[0]
        prev=boundary
        path=[] if thumb else [boundary]
        for k,(f,n,r) in enumerate(zip(stations,sizes,radii)):
            row,ids=ids[:n],ids[n:]
            path.append(row)
            axis=center(f+.14)-center(f-.14)
            axis/=np.linalg.norm(axis)
            b0=base-axis*np.dot(axis,base)
            b0/=np.linalg.norm(b0)
            b1=np.cross(b0,axis)
            if b1@(source[rows[4][2]]-centers[4])<0:b1*=-1
            # A half-step stagger gives a rounded section without long axial ridges.
            theta=(np.arange(n)-n*.125+.5*(k%2))*np.pi*2/n
            c=center(f)+axis*[0,0,2.85,1.3,-1.7][digit]*f
            v[row]=c+r*(np.cos(theta)[:,None]*b0+np.sin(theta)[:,None]*b1)
            connect(v,prev,row,new)
            prev=row
        for k in range(1,len(prev)-1):
            new.append([prev[0],prev[k],prev[k+1]])
        # Match the existing winding on the web.
        edge=np.isin(triangles,boundary[:2]).sum(1)==2
        old=triangles[edge&np.isin(triangles,rows[first]).any(1)][0].tolist()
        if old[(old.index(boundary[0])+1)%3]!=boundary[1]:
            new[start:]=[t[::-1] for t in new[start:]]
        paths[j]=path
        digits[j]=(path[1],path[-1])
    sections['fingers']=allocated
    palm=triangles[(labels=='Hand')&~np.isin(triangles,allocated).any(1)]
    return np.vstack((new,palm))

def refine(me,work):
    # Fix the diagonals through the curved areas so Blender and the solver see the same triangles.
    v=np.array(V)/1000*1000
    t=np.array([tuple(f.vertices) for f in me.loop_triangles])
    g=np.array([parts[f.polygon_index] for f in me.loop_triangles])
    hands=resample(v,t,g)
    # Reuse the same stagger and diagonal on both hands.
    from mathutils.kdtree import KDTree
    kd=KDTree(len(v))
    for k,x in enumerate(v):kd.insert(x,k)
    kd.balance()
    left=hands[v[hands,0].mean(1)>0]
    reflection=np.arange(len(v))
    for i in np.unique(left):
        reflection[i]=kd.find(v[i]*[-1,1,1])[1]
    if len(set(reflection[np.unique(left)]))==len(np.unique(left)):
        hands=np.vstack((left,reflection[left[:,::-1]]))
        v[reflection[np.unique(left)]]=v[np.unique(left)]*[-1,1,1]
    face=t[np.isin(g,['Face','Brow','Neck'])]
    def relax(tri,fixed):
        free=np.setdiff1d(tri,t[np.isin(g,fixed)])
        np.savez(work/'form.npz',v=v,tri=tri,tags=np.full(len(tri),'Skin'),sharp=sorted(creases),free=free,**({'digits':True} if tri is hands else {}))
        subprocess.run(['python3',fairing.__file__,work/'form.npz',work/'form.npy'],check=True,timeout=100)
        v[free]=np.load(work/'form.npy')[free]
    for _ in range(3):
        relax(hands,['Arm'])
        groups=fairing.pairs(v,hands,np.full(len(hands),'Hand'),creases)
        if fairing.angles(v,hands,groups)['Hand']['maximum_deg']<=34.9:break
    relax(face,['Eye','Hair','Skin'])
    for k,p in enumerate(v):V[k]=Vector(p)
    for path in paths[:5]:measure(path)
    # Nail beds occupy the dorsal arc of each distal phalanx.
    nails=set()
    for j,path in enumerate(paths):
        tip=set(sum(path[-3:],[]))
        axis=np.array((.394,-.22,-.90))
        dorsal=np.cross(axis,(.33,.92,.06))
        if j%5==0:dorsal=dorsal*.86+np.cross(dorsal,axis)*-.45
        if j>=5:dorsal[0]*=-1
        relevant=np.isin(hands,list(tip)).all(1)
        n=fairing.normals(v,hands[relevant])
        nails.update(tuple(tri) for tri in hands[relevant][n@dorsal>.58])
    detailed={'Face','Brow','Neck','Lip','Lash','Hand','Nail'}
    polygons=[(parts[f.index],tuple(f.vertices)) for f in me.polygons if parts[f.index] not in detailed]
    polygons.extend((label,tuple(row)) for label,row in zip(g,t) if label in detailed-{'Hand','Nail'})
    polygons.extend(('Nail' if tuple(row) in nails else 'Hand',tuple(row)) for row in hands)
    parts[:],F[:]=map(list,zip(*polygons))
    me.clear_geometry()
    me.from_pydata([p/1000 for p in V],[],F)
    me.update()
    assert not me.validate(verbose=True)
    for f,tag in zip(me.polygons,parts):
        f.use_smooth=True
        f.material_index=me.materials.find(tag)
    for e in me.edges:e.use_edge_sharp=e.key in creases
    me.update()
    t=np.array([tuple(f.vertices) for f in me.loop_triangles])
    g=np.array([parts[f.polygon_index] for f in me.loop_triangles])
    g[np.isin(g,['Skin','Neck','Face','Brow','Arm','Hand','Nail','Leg'])]='Skin'
    smooth=np.isin(g,['Skin','Hair','Cloak','Hood','Hood lining','Lining','Bodice','Panel','Panel back'])
    return fairing.angles(v,t[smooth],fairing.pairs(v,t[smooth],g[smooth],creases))
