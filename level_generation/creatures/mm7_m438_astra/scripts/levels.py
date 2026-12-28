"""Close each component independently. Transfer the source skin and painted materials at its nearest point."""
from bake import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import map_coordinates
from bvh import vnorm
for lib in ['meshlab','xatlas']:
    sys.path.extend(map(str,(P.parent/'claude_shared'/(lib+'_venv')/'lib').glob('python*/site-packages')))
import pymeshlab as ml,xatlas
tex=P/'textures'
def components(f,n):
    i,j=f[:,[0,1,2]].ravel(),f[:,[1,2,0]].ravel()
    return connected_components(coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)),directed=False)[1]
def reduce(v,f,target,quality):
    if target>=len(f):return v,f
    ms=ml.MeshSet()
    ms.add_mesh(ml.Mesh(v*1000.,f,v_scalar_array=quality.astype(float)))
    ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(target),qualitythr=.35,preservenormal=True,
          preservetopology=True,optimalplacement=True,planarquadric=True,planarweight=.002,qualityweight=bool(np.ptp(quality)>0))
    m=ms.current_mesh()
    return m.vertex_matrix()/1000,m.face_matrix().astype('i')
def charts(v,f,size):
    atlas=xatlas.Atlas()
    atlas.add_mesh(v.astype('f'),f.astype('uint32'))
    packing=xatlas.PackOptions()
    packing.resolution=size;packing.padding=3;packing.rotate_charts=True
    atlas.generate(pack_options=packing)
    vi,ix,uv=atlas[0]
    assert np.array_equal(vi[ix],f)
    return uv[ix]
def low_tube(k,v):
    # The last level needs a full cross-section, even where an edge collapse would flatten the cord.
    ring=k==31
    if ring:
        t=np.arange(12)*np.pi/6
        r=np.c_[np.sin(t),-np.cos(t),np.zeros(len(t))]
        p=r*[.159,.118,0]
        p[:,2]=1.023-.023*np.maximum(0,np.cos(t))**8+.004*np.sin(3*t)
        a=np.arange(3)*2*np.pi/3
        pts=p[:,None]+.012*(r[:,None]*np.cos(a)[None,:,None]+np.sin(a)[None,:,None]*[0,0,1])
    else:
        pts=v.reshape(10,5,3)[[0,5,9]][:,[0,2,3]]
    m=len(pts)
    def ix(j,i):return j%m*3+i%3
    faces=[]
    for j in range(m if ring else m-1):
        for i in range(3):
            a,b,c,d=ix(j,i),ix(j,i+1),ix(j+1,i+1),ix(j+1,i)
            faces.extend([[a,b,c],[a,c,d]])
    if not ring:faces.extend([[0,2,1],[6,7,8]])
    f=np.array(faces,'i');v=pts.reshape(-1,3)
    if np.linalg.det(v[f]).sum()<0:f=f[:,::-1].copy()
    return v,f
def limits(k,arm,n,shadow):
    if arm:return [0,[0,88,44,22][n],[0,30,16,10][n],[0,30,16,10][n]][k]
    if shadow:
        n=[0,2,2,3,4][n-3]
        if k not in [1,2,3,19,20,21,30,43,44,45]:return 0
    def budget(*choices):return choices[n-1]
    if k in (1,2):return budget(104,48,20,14)
    if k==3:return budget(630,296,154,80)
    if 4<=k<=8:return budget(30,12,6,0)
    if k==9:return budget(96,48,44,0)
    if k==10:return budget(32,12,10,0)
    if 11<=k<=18:return budget(8,0,0,0)
    if 19<=k<=20:return budget(30,16,10,8)
    if k in (21,30,43):return budget(56,24,16,10)
    if 22<=k<=29:return budget(14,6,6,0)
    if k==31:return budget(136,66,50,0)
    if k in (32,36):return budget(36,12,6,0)
    if 40<=k<=42:return budget(12,0,0,0)
    if k in (44,45):return budget(24,12,8,6)
    return 0
def retexture(base,name,src,comp,g,owner,size):
    f,v,uv=g['f'],g['v'],g['uv']
    y,x,idx,w=lookup(uv,size)
    p=(v[f[idx]]*w[:,:,None]).sum(1)
    orig=np.empty((len(src['f']),3,2))
    names=['Arm'] if base=='club' else ['Body','Head']
    mat=np.full(len(orig),-1)
    for k,key in enumerate(names):
        u=np.load(W/'frozen'/(key+'.npz'))
        orig[u['fid']]=u['uv'];mat[u['fid']]=k
    assert mat.min()>=0
    face=np.zeros(len(y),int);coord=np.empty((len(y),2))
    for k in np.unique(owner):
        ix=owner[idx]==k
        srcids=np.flatnonzero(comp[src['f'][:,0]]==k)
        tree=Tree(src['v'],src['f'][srcids])
        d,i,_,bc,_=tree.near(p[ix])
        assert (i>=0).all()
        face[ix]=srcids[i]
        coord[ix]=(orig[face[ix]]*bc[:,:,None]).sum(1)
    pad=gutter(size,y,x)
    for key in (['Base'] if base=='club' or '--base-only' in sys.argv else ['Base','Mask']):
        img=np.zeros((size,size,3 if key=='Base' else 1),'u1')
        for k,m in enumerate(names):
            srcmap=np.asarray(Image.open(tex/(m+'_'+key+'.png')))
            ix=mat[face]==k
            xy=(coord[ix]*len(srcmap)-.5).T[::-1]
            for j in range(img.shape[2]):
                img[y[ix],x[ix],j]=map_coordinates(srcmap if key=='Mask' else srcmap[:,:,j],xy,order=1,mode='nearest')
        Image.fromarray(img[pad].squeeze()).save(tex/(name+'_'+key+'.png'),compress_level=3)
def build(base,level,target):
    shadow=level>3
    arm=base=='club'
    name=('Arm' if arm else 'Body')+str(level)
    src=dict(np.load(W/(base+'.npz')))
    v,f=src['v'],src['f']
    comp=components(f,len(v));assert comp.max()==(3 if arm else 45)
    vv=[];ff=[];own=[];weights=[];labels=[];normals=[]
    for k in list(range(1,comp.max()+1))+[0]:
        want=limits(k,arm,level,shadow) if k else target-sum(map(len,ff))
        if not want:continue
        ix,sub=np.unique(f[comp[f[:,0]]==k],return_inverse=True)
        sub=sub.reshape(-1,3)
        vv0=v[ix]
        quality=np.ones(len(ix))
        if k==0:
            if arm:quality+=1.3*(np.abs(vv0[:,1])<.055)
            else:quality+=(vv0[:,2]>1.515)*1.5+(abs(vv0[:,0])>.405)*.65
        if level==3 and not arm and (4<=k<=8 or k==31):
            pts,faces=low_tube(k,vv0)
        else:pts,faces=reduce(vv0,sub,want,quality)
        if k in (3,9,31):
            assert np.ptp(pts,axis=0)[1]>.8*np.ptp(vv0,axis=0)[1]
        if (level==3 and k==0 and not arm) or (arm and level==2 and k==1):
            # Relax creases that folded inward at the thumb web or torn elbow after simplification.
            hands=np.ones(len(pts),bool) if arm else pts[:,0]>.397
            edges=faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
            for _ in range(1 if arm else 2):
                avg=np.zeros_like(pts)
                np.add.at(avg,edges[:,0],pts[edges[:,1]])
                avg/=np.bincount(edges[:,0])[:,None]
                pts[hands]=.68*pts[hands]+.32*avg[hands]
        edges=np.sort(faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1)
        assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2),(k,want,len(faces))
        d,i,_,w,_=Tree(vv0,sub).near(pts)
        old=ix[sub[i]]
        assert (i>=0).all()
        weight=np.zeros((len(pts),len(bone)))
        np.add.at(weight,(np.arange(len(pts))[:,None,None],src['j'][old]),w[:,:,None]*src['w'][old])
        weights.append(weight)
        labels.extend(src['part'][old[np.arange(len(pts)),w.argmax(1)]])
        nn=unit((src['n'][old]*w[:,:,None]).sum(1))
        normals.append(unit(nn*.69+vnorm(pts,faces)*.31))
        ff.append(faces+sum(map(len,vv)));vv.append(pts);own.extend([k]*len(faces))
    weights=np.vstack(weights)
    joints=(-weights).argsort(1)[:,:4]
    weights=np.take_along_axis(weights,joints,axis=1)
    if not arm:weights/=weights.sum(1,keepdims=True)
    g=dict(v=np.vstack(vv),f=np.vstack(ff),j=joints,w=weights,part=labels,n=np.vstack(normals))
    assert np.isfinite(weights).all()
    if not shadow:
        size=([0,512,256,128] if arm else [0,1024,512,256])[level]
        g['uv']=charts(g['v'],g['f'],size)
        retexture(base,name,src,comp,g,np.array(own),size)
    print(name,target,len(g['f']),flush=True)
    np.savez(W/(name+'.npz'),**g)
if __name__=='__main__':
    if '--paint-only' in sys.argv or '--base-only' in sys.argv:
        # The frozen meshes store components in source order 1..n, then the main surface 0.
        for base,key,sizes in [('body','Body',[1024,512,256]),('club','Arm',[512,256,128])]:
            src=dict(np.load(W/(base+'.npz')))
            comp=components(src['f'],len(src['v']))
            for level,size in enumerate(sizes,1):
                name=key+str(level)
                g=dict(np.load(W/(name+'.npz')))
                ids=components(g['f'],len(g['v']))
                order=[k for k in range(1,comp.max()+1) if limits(k,base=='club',level,False)]+[0]
                assert ids.max()+1==len(order),(name,ids.max(),len(order))
                owner=np.array(order)[ids[g['f'][:,0]]]
                retexture(base,name,src,comp,g,owner,size)
                print(name,len(owner),'frozen triangles')
        sys.exit(0)
    if '--far' in sys.argv:
        build('body',3,900)
        build('club',2,284)
        sys.exit(0)
    for l,t in [(3,900),(2,1350),(1,3400)]:build('body',l,t)
    for l,t in enumerate([570,284,136],1):build('club',l,t)
    for l,t in enumerate([1200,1000,600,350],4):build('body',l,t)
