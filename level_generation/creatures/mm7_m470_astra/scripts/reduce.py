"""Piecewise collapses. Preserve one watertight skin and transfer the four strongest influences."""
import bpy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from shape import *
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
ld=W/'lod'
ld.mkdir(exist_ok=True)
tag=A(labels)[tri[:,0]]
mane_ids=np.flatnonzero(A(labels)=='Mane')
skin_faces=tri.max(1)<len(v)+len(split)
def reduce(name,mask,goal):
    idx,fi=np.unique(tri[mask],return_inverse=True)
    me=bpy.data.meshes.new(name)
    p=verts[idx]*.001
    # Allocate more of the last level's error budget to the palms and long fingers.
    focus=name=='Skin' and goal<600 and goal>500
    if focus:
        p[:,1]-=np.maximum(0,.92-p[:,1])*(abs(p[:,0])>.27)*.62
    me.from_pydata(p.tolist(),[],fi.reshape(-1,3).tolist())
    me.update()
    o=bpy.data.objects.new(name,me)
    sc.collection.objects.link(o)
    for k,bone in enumerate(names):
        group=o.vertex_groups.new(name=bone)
        for i in np.flatnonzero(skin[idx,k]):
            group.add([int(i)],float(skin[idx[i],k]),'REPLACE')
    mod=o.modifiers.new('Collapse','DECIMATE')
    if name=='Skin':
        # Leave the ear tips and lower rim out of the collapse set even on the last shadow.
        free=o.vertex_groups.new(name='Reducible')
        pin=set()
        for side in (-1,1):
            ear=(A(labels)[idx]=='Ear')&(side*p[:,0]>.09)
            pin.add(int(np.argmax(np.where(ear,side*p[:,0],0))))
            pin.add(int(np.argmin(np.where(ear,np.linalg.norm(p-[side*.1215,1.584,-.004],axis=1),9))))
            if goal<501:
                # A hip-to-knee diagonal can fold through the thigh in Sprint.
                pin.add(int(np.linalg.norm(p-[side*.121,.768,-.066],axis=1).argmin()))
        assert len(pin)==(6 if goal<501 else 4)
        free.add(sorted(set(range(len(p)))-pin),1.,'REPLACE')
        mod.vertex_group=free.name
        mod.vertex_group_factor=1.
    mod.use_collapse_triangulate=True
    mod.ratio=min(1.,goal/len(me.polygons))
    live=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    xyz=A([v.co[:] for v in live.vertices])
    if focus:
        xyz[:,1]+=np.maximum(0,.92-xyz[:,1])*(abs(xyz[:,0])>.27)*(.62/1.62)
    n=A([v.normal[:] for v in live.vertices])
    faces=A([t.vertices[:] for t in live.polygons])
    weights=np.zeros((len(xyz),len(names)))
    for u in live.vertices:
        for b in u.groups:
            if b.group<len(names):weights[u.index,b.group]=b.weight
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(me)
    used,fi=np.unique(faces,return_inverse=True)
    faces=fi.reshape(-1,3)
    weights,n,xyz=weights[used],n[used],xyz[used]
    if name=='Skin':
        q=xyz[(xyz[:,1]>1.50)&(xyz[:,1]<1.68)]
        print('ears',goal,q[q[:,0].argmin()]*1000,q[q[:,0].argmax()]*1000,flush=True)
    if name=='Hair' and goal<180:
        # Keep deformation smooth across the few rows left at the nape.
        e=np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)])
        mean=np.zeros_like(weights)
        np.add.at(mean,e[:,0],weights[e[:,1]])
        blend=.34
        weights=(1-blend)*weights+blend*mean/np.bincount(e[:,0])[:,None]
        # The coarse shoulder blades fill the hollow between the locks on the base.
        if goal in (144,96,80,34):
            xyz[:,2]-=np.interp(xyz[:,1],[1.30,1.38,1.49,1.56],
                                [.023,.021,.015,0] if goal==34 else [.015,.014,0,0])
        if goal!=56:
            # Decimation can drop HairPress as the fifth influence. Reserve its
            # slot, with a shallower gradient than LOD0 on the coarser rows.
            k=names.index('HairPress')
            low=xyz[:,1]<1.45
            depth=-xyz[low,2]
            press=np.clip((depth-.084)*4.65,0,.39)
            anchor=weights[low].copy()
            anchor[:,k]=0
            keep=np.argsort(-anchor,axis=1)[:,:3]
            base=np.zeros_like(anchor)
            np.put_along_axis(base,keep,np.take_along_axis(anchor,keep,axis=1),axis=1)
            base*=((1-press)/base.sum(1))[:,None]
            base[:,k]=press
            weights[low]=base
    if name=='Skin' and goal<501:
        # Keep adjacent digit bases from folding through each other on the last two shadows.
        e=np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)])
        own=(abs(xyz[:,0])>.27)&(xyz[:,1]<.918)
        amt=np.interp(xyz[:,1],[.71,.78,.85,.918],[.06,.34,.49,0])*own
        def relax(field,strength):
            mean=np.zeros_like(field)
            np.add.at(mean,e[:,0],field[e[:,1]])
            field+=strength[:,None]*(mean/np.bincount(e[:,0])[:,None]-field)
        for _ in range(2):relax(xyz,amt)
        for _ in range(3):relax(weights,amt*1.25)
    assert weights.sum(1).min()>.001
    assert min(np.linalg.norm(n,axis=1))>.9
    return xyz,faces,top4(weights),n
def level(prefix,level,goal,detail,budget):
    vs=[]; fs=[]; ws=[]; ns=[]; ids=[]
    def add(name,mask,target):
        if not target:return
        x,f,w,n=reduce(name,mask,target)
        fs.append(f+sum(map(len,vs)))
        vs.append(x); ws.append(w); ns.append(n)
        ids.extend([name]*len(f))
    hair,cuff,claws,strap,teeth,toes=budget
    # The long central swept lock stays even on the last shadow.
    add('Hair',(tag=='Mane')&(tri.max(1)<mane_ids[0]+(244 if detail else 144)),hair)
    add('Cuff',np.char.endswith(tag,'Cuff'),cuff)
    add('Claws',np.char.endswith(tag,'Claws'),claws)
    add('Bib',tag=='Bib',strap)
    add('Teeth',tag=='Teeth',teeth)
    add('Toes',np.char.endswith(tag,'Toenails'),toes)
    # A thin closed dental arch survives when individual teeth fall below a pixel.
    if prefix=='lod' and level>=2:
        first=len(vertices)
        start=len(faces)
        rings=[]
        for t in np.linspace(-1.06,1.06,6):
            p=A([56*sin(t),1508+9*t*t,90+53*cos(t)])
            outward=A([sin(t),0,cos(t)])
            rings.append([p+Y*h+outward*d for h,d in [(18,-11),(-18,-11),(-15,3),(15,3)]])
        loft('Arch','Ivory',rings,H)
        x=A(vertices[first:])*.001
        ff=A(faces[start:])-first
        n=unit(x-A([0,1.51,.086]))
        w=np.zeros((len(x),len(names)))
        w[:,names.index(H)]=1
        fs.append(ff+sum(map(len,vs)))
        vs.append(x);ws.append(w);ns.append(n)
        ids.extend(['Teeth']*len(ff))
    add('Skin',skin_faces,goal-len(ids))
    f=np.vstack(fs)
    assert len(f)<=goal+2,(len(f),goal)
    e=np.vstack([f[:,[k,(k+1)%3]] for k in range(3)])
    _,n=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    print(prefix,level,len(f),'unpaired',sum(n!=2),Counter(ids),flush=True)
    assert (n==2).all() and len(np.unique(e,axis=0))==len(e)
    np.savez(ld/(prefix+str(level)+'.npz'),v=np.vstack(vs),f=f,w=np.vstack(ws),n=np.vstack(ns),ids=ids)
for l,goal,b in [(3,898,(112,52,48,88,0,0)),(2,1480,(144,74,80,92,0,0)),(1,3450,(290,104,144,128,152,88))]:
    level('lod',l,goal,l==1,b)
for l,goal,b in [(0,1200,(96,64,88,0,0,0)),(1,1000,(80,56,60,0,0,0)),(2,600,(56,36,44,0,0,0)),(3,350,(34,24,0,0,0,0))]:
    level('shadow',l,goal,False,b)
