"""Single swept crown and gathered plait. Millimetres."""
from mesh import *
hair={'Braid','Hair','Band','Tie'}
tips=set()
def braid(prev):
    # Follow the outer envelope of three interlaced strands. Alternate the raised
    # shoulder and run the crossing on a diagonal through each successive ring.
    for j,d in enumerate([250,263,275,288,301,314,327,340,353,366,379,392,405,412,425,431,451,473,490]):
        t=(d-250)/155
        w=1-.50*t
        def point(a):
            if d>405:
                rw,ry={412:(21,16),425:(21,16),431:(17,14),451:(23,18),473:(19,15),490:(4,4)}[d]
                return (rw*sin(a),113-ry*cos(a),1660-d)
            # Cross in pairs over the narrower central strand.
            phase=tau*(d-265)/52
            wave=sin(a)*cos(phase)+.50*sin(phase)*cos(a*2)
            ridge=1+.154*wave+.076*cos(3*a+phase)
            return (14*exp(-((d-298)/42)**2)+(38+8*min(1,t*5))*w*ridge*sin(a),
                    100+13*min(1,3*t)+4*exp(-((d-379)/29)**2)-30*w*ridge*cos(a),
                    1660-d-6*sin(a)*sin(phase)*w)
        row=ring(12,point)
        if 250<=d<=405:
            for i,k in enumerate(row):
                a=tau*i/12
                side=sin(a)
                phase=tau*(d-265-15*side)/52
                n=Vector((.78*side,-cos(a),.39*cos(phase)-.06))
                n.x-=.31*cos(phase)
                strand_normals[k]=n.normalized()
        join(prev,row,'Tie' if 412<=d<=431 else 'Braid',True)
        prev=row
    tips.update(prev)
    cap(prev,'Braid')

def finish_hair(neck):
    pinned={i for name,f in zip(parts,F) if name!='Hair' for i in f}|set(neck)|set(marks.values())
    free=set(range(len(V)))-pinned
    # Relax the underlying volume before combing the ridges.
    fair(free,.46,4)
    for i in free:
        p=V[i]
        x,y,d=abs(p.x),p.y,1660-p.z
        if d<97:
            p.z+=4.5*exp(-((d-14)/27)**2)
            p.x*=1+.105*exp(-((d-24)/35)**2)
            p.y+=4*exp(-((d-25)/35)**2)
            # From the part toward the nape, the crests sweep back as they descend.
            normal=Vector((1.3*p.x,y,108-d)).normalized()
            phase=tau*(y-.005*x*x-.38*d)/61
            depth=2.72*cos(phase)
            tangent=Vector((-.01*p.x,1,.38))
            strand_normals[i]=(normal+.35*sin(phase)*(tangent-normal*normal.dot(tangent))).normalized()
            p+=normal*depth*min(1,x/20)*min(1,max(0,(86-d)/22))
            p.z-=3.5*exp(-(x/7)**2)
        else:
            p.x*=1+.101*exp(-((d-148)/41)**2)
            p.y+=9*exp(-((x-55)/32)**2)*min(1,max(0,y/50))
            normal=Vector((1.23*p.x,y,125-d)).normalized()
            phase=tau*(d+.48*x-.31*y)/52
            tangent=Vector((.48*np.sign(p.x),-.31,-1))
            p+=normal*2.57*cos(phase)*min(1,max(0,(d-103)/25))
            strand_normals[i]=(normal+.30*sin(phase)*(tangent-normal*normal.dot(tangent))).normalized()
    band={i for name,f in zip(parts,F) if name=='Band' for i in f}
    # Fit the wrap continuously, preserving its rounded 2.7 mm central bead.
    for i in band:
        p=V[i]
        if p.y<-89 and abs(p.x)<22:
            p.y=-107.5+.009*p.x*p.x-.65*exp(-((p.z-1576)/2.4)**2)
        if p.y>0: p.y+=4*exp(-((abs(p.x)-57)/29)**2)
    return neck

def smooth_hair(me):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    import subprocess
    import fairing
    # Keep the exact diagonals used by the curvature solve through skinning and UVs.
    tris=[]
    labels=[]
    for p in me.polygons:
        name=parts[p.index]
        v=list(p.vertices)
        if name in hair and len(v)==4:
            if (V[v[0]]-V[v[2]]).length>(V[v[1]]-V[v[3]]).length: v=v[1:]+v[:1]
            tris.extend([v[:3],[v[0],v[2],v[3]]])
            labels.extend([name,name])
        else:
            tris.append(v)
            labels.append(name)
    fixed={k for name,f in zip(labels,tris) if name not in hair for k in f}
    fixed.update(marks.values())
    free=sorted(set(range(len(V)))-fixed)
    faces=np.array([v for v,name in zip(tris,labels) if name in hair])
    tags=np.array([name for name in labels if name in hair])
    script=Path(__file__).with_name('fairing.py')
    work=script.parents[1]/'work'
    if (work/'head_uv.npz').exists():
        # Replay the frozen sculpt. Reindexing neighbours changes float sums during smoothing.
        points=np.load(work/'sculpt_mm.npy').astype(float)
        idx=sorted(fixed)
        assert np.max(np.abs(points[idx]-np.array(V)[idx]))<.001
    else:
        with TemporaryDirectory(dir=work) as tmp:
            path=Path(tmp)/'input.npz'
            result=Path(tmp)/'v.npy'
            np.savez(path,v=np.array(V,dtype=float),tri=faces,tags=tags,free=free,tips=list(tips))
            subprocess.run(['python3',str(script),str(path),str(result)],check=True,timeout=40)
            points=np.load(result)
        np.save(work/'sculpt_mm.npy',points.astype('f'))
    V[:]=list(map(Vector,points))
    parts[:]=labels
    F[:]=list(map(tuple,tris))
    me.clear_geometry()
    me.from_pydata([v/1000 for v in V],[],F)
    for p,name in zip(me.polygons,parts):
        p.material_index=me.materials.find(name)
        p.use_smooth=True
    for e in me.edges: e.use_edge_sharp=e.key in creases and any(V[i].x for i in e.vertices)
    me.update()
    assert not me.validate(verbose=True)
    stats=fairing.angles(points,faces,fairing.pairs(points,faces,tags,tips))
    print('ANGLES',stats)
    import json
    me['angles']=json.dumps(stats)
