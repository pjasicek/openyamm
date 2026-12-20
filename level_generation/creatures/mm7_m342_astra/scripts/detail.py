"""Resample along the hand guides, retaining their centre lines and vertex budget."""
from mesh import *
from arms import paths,thumbRims,digits,h,across,normal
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
        side=np.array([1 if j<5 else -1,1,1])
        down,span,back=np.array([h,across,normal])*side
        def unit(a):return a/np.linalg.norm(a)
        if thumb:
            stations=[0,.21,.435,.71,.917,1]
            sizes=[10,10,10,10,10,8]
            radii=[14.3,12.5,10.8,9.7,8.2,5.2]
            # Opposition. Turn the terminal pad toward the index.
            axes=[unit(down+t*span+s*back) for t,s in [(-.69,-.74),(-.17,-.55),(.23,-.33)]]
        else:
            stations=[.157,.43,.715,.922,1]
            sizes=[10,11,10,9,6]
            radii=np.array([1.01,1.16,.90,.725,.46])*[0,8.7,8.95,8.5,7.8][digit]
            bends=np.cumsum([[15.4,17.4,18,17][digit-1],[20.7,27,31,37][digit-1],[11,12,14,12][digit-1]])
            splay=[0,-.074,-.028,.018,.1][digit]
            axes=[unit(down*cos(a)-back*sin(a)+span*splay) for a in np.radians(bends)]
        def center(f):
            cuts=[0,.43,.715,1]
            length=[61.8,68,75,70.6,57.6][digit]
            return centers[0]-(6*span+4*back if thumb else 0)+length*sum(d*np.clip(f-a,0,b-a) for a,b,d in zip(cuts,cuts[1:],axes))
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
            c=center(f)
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
    v=np.array([p.co[:] for p in me.vertices])*1000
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
    relax(face,['Eye','Hair','Skin','Ear'])
    for k,p in enumerate(v):V[k]=Vector(p)

    # Nail beds occupy the dorsal arc of each distal phalanx.
    nails=set()
    for j,path in enumerate(paths):
        tip=set(sum(path[-3:],[]))
        axis=np.array((.425,-.15,-.893))
        dorsal=np.cross(axis,(.56,.82,.22))
        if j%5==0:dorsal=dorsal*.86+np.cross(dorsal,axis)*-.45
        if j>=5:dorsal[0]*=-1
        distal=v[path[-1]].mean(0)-v[path[-3]].mean(0)
        distal/=np.linalg.norm(distal)
        dorsal-=distal*(distal@dorsal)
        dorsal/=np.linalg.norm(dorsal)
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
