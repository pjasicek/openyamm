"""Transfer near paint onto reduced surfaces in rest space and attach all eight meshes."""
from export import *
from geo import Tree,un,vnorm
from bake import tri_raster
from PIL import Image
from scipy.ndimage import distance_transform_edt
import sys
maps=W/'maps'
def tex(im,uv):
    u,v=np.clip(uv*np.array(im.shape[1::-1]),0,np.array(im.shape[1::-1])-1).astype(int).T
    return im[v,u]
def family(name):
    if name in ['Skin','Head','Back','Armour','Lining']:return 'Skin'
    if name.startswith(('Eye','Pupil','Iris')):return 'Orb'
    if name in ['Green','Tan','Hide']:return 'Leaf'
    return name
def close_lookup(model):
    src={}
    for name in (['Body','Head'] if model=='body' else ['Gear']):
        q=dict(np.load(D/f'geo_{name}.npz'))
        tags=np.array([label.removeprefix(model+'.') for label in q['lab']])
        groups=np.array([family(x) for x in tags])
        images=[np.asarray(Image.open(maps/f'natf_{name.lower()}_{m}.png')) for m in ['basecolor','orm','mask']]
        for key in np.unique(groups):
            if '.' in key and model!='body':continue
            local=groups==key
            if key=='Skin' and name=='Head':key='Face'
            if key=='Leaf':
                # The hide backing shares contact faces with both outer halves.
                for side in ['Hide','Tan','Green']:
                    idx=tags==side
                    src[side]=Tree(q['v'],q['f'][idx]),q['uv'][idx],images
            src[key]=Tree(q['v'],q['f'][local]),q['uv'][local],images
    return src
def project(src,q,prefix,level):
    size=int(q['size'])
    fid=np.full((size,size),-1,'i4')
    grid=np.empty((size,size,3),'f4')
    for i,r,c,b in tri_raster(q['uv']*size,size,size,grow=.00001):
        fid[r,c]=i
        grid[r,c]=b
    mask=fid>=0
    f=fid[mask]
    lab=q['lab'][f].astype('U24')
    bary=grid[mask]
    p=q['v'][q['f']]
    normal=un(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]))
    X=np.einsum('ijk,ij->ik',p[f],bary)
    N=normal[f]
    lab[(lab=='Skin') & (X[:,2]>1.425)&(abs(X[:,0])<.115)]='Face'
    lab[(lab=='Loin') & (N[:,1]>.3)]='LoinInside'
    leaf=lab=='Leaf'
    lab[leaf]=np.where(N[leaf,2]<0,'Hide',np.where(X[leaf,0]<.108-.049*(X[leaf,1]+.198)/.735,'Green','Tan'))
    img=np.zeros((len(f),3,3),'u1')
    high=np.zeros_like(X)
    def sample(k,base,points):
        tree,uv,images=src[base]
        distance,j,hit,b,n=tree.near(points)
        pos=np.einsum('ijk,ij->ik',uv[j],b)*[1,-1]+[0,1]
        high[k]=un(n)
        for a,pic in enumerate(images):img[k,a]=tex(pic,pos)
        return distance
    for name in np.unique(lab):
        ix=np.flatnonzero(lab==name)
        for k in np.array_split(ix,len(ix)//120000+1):
            sample(k,name,X[k])
            # Transfer surface detail that is below the silhouette budget of the new level.
            decals={'Skin':['Necklace','Legging.L','Legging.R','Plate.Back'],
                    'Plate':['Rim'],'Panel.L':['Edging.L'],'Cap.Down':['Cap'],
                    'Cuff.Down.R':['Cuff.R'],'HipFur.Under':['HipFur'],'Hide':['Tab','Stitch']}
            # At a coarse angle the body can cross a collapsed edge of the garment.
            # Continue the colour across the buried skin, including the hem of the hide.
            decals['Face']=['Band']
            decals['Skin']+=['Plate','Rim']
            if level>=2:decals['Skin']+=['HipFur','Waist','HipCord.R']
            if level==3:decals['Skin']+=['Collar']
            for extra in decals.get(name,[]):
                tree=src[extra][0]
                reach=.065 if name.endswith(('Down','Under','Down.R')) else .05
                # Cast from outside, keeping the outermost of the overlapping vanes.
                direction=N[k]
                if extra in ('Plate','Rim','Band'):
                    direction=np.broadcast_to([0.,-1.,0.],direction.shape)
                d,hit,_=tree.ray(X[k]+reach*direction,-direction,reach+.009)
                ok=hit>=0
                if name=='Skin' and extra=='HipFur':
                    ok&=X[k,2]>.779
                if ok.any():
                    ki=k[ok]
                    sample(ki,extra,X[ki]+(reach-d[ok,None])*direction[ok])
    # Bake normals into each reduced triangle's own tangent space.
    d=q['uv'][:,1:]-q['uv'][:,:1]
    deriv=np.linalg.pinv(d)@(p[:,1:]-p[:,:1])
    n=un(np.einsum('ijk,ij->ik',q['n'][f],bary))
    t=un(deriv[f,0]-n*(deriv[f,0]*n).sum(1,keepdims=True))
    b=np.cross(n,t)
    b*=np.sign((b*deriv[f,1]).sum(1,keepdims=True))
    diff=high-n
    nt=un(np.c_[.59*(diff*t).sum(1),.59*(diff*b).sum(1),np.ones(len(t))])
    nearest=distance_transform_edt(~mask,return_distances=False,return_indices=True)
    for name,v in zip(['basecolor','orm','mask','normal'],[img[:,0],img[:,1],img[:,2],nt*127.5+127.5]):
        if name=='mask' and 'blade' in prefix:continue
        output=np.zeros((size,size,3),'u1')
        output[mask]=np.rint(v)
        output[~mask]=output[tuple(nearest[:,~mask])]
        image=Image.fromarray(output)
        if name!='basecolor' and size>512:image=image.resize((size//2,size//2),Image.Resampling.LANCZOS)
        image.save(maps/f'{prefix}_{name}.png',compress_level=3)
def build_far(model):
    g=Glb(L/f'{model}.glb')
    sk=model=='body'
    src=close_lookup(model)
    if sk:weights=np.load(D/'rig.npz')['w']
    base=g.d['meshes'][0]
    base['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    for i in range(1,8):
        q=dict(np.load(L/f'{model}_{i}.npz'))
        x,f=q['v'],q['f']
        vi=f.ravel()
        normals=vnorm(x,f)[f]
        fn=un(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]))
        q['n']=np.where((normals*fn[:,None]).sum(2,keepdims=True)>.19,normals,fn[:,None])
        assert np.min(np.linalg.norm(q['n'],axis=2))>.99
        if i<=3:
            stem=f'natf_{model}_lod{i}'
            if '--reuse' not in sys.argv:project(src,q,stem,i)
            mat=materials(g,stem,sk,model!='blade')
            uv=q['uv'].reshape(-1,2)
        else:
            mat=dict(material=0)
            uv=np.zeros((len(vi),2))
        n=q['n'].reshape(-1,3)
        _,k,indices=np.unique(np.c_[vi,n.round(5),uv],axis=0,return_index=True,return_inverse=True)
        v=x[vi[k]]*K
        j=w=None
        if sk:
            n=n@C.T
            v=v@C.T
            a=weights[vi[k]]
            j=np.argsort(-a,axis=1)[:,:4]
            w=np.take_along_axis(a,j,axis=1)
            w/=w.sum(1,keepdims=True)
            j[w==0]=0
        prim=primitive(g,v,indices,n[k],uv[k],j,w)
        prim.update(mat)
        l=i%4
        name=base['name'].removesuffix('_LOD0')+(f'_LOD{l}' if l else '')+('_Shadow' if i>3 else '')
        g.d['meshes'].append(dict(name=name,primitives=[prim]))
        print(name,len(f),len(k),flush=True)
    g.write(P/f'ready/{names[model]}.glb')
if __name__=='__main__':
    for model in names:
        if len(sys.argv)==1 or model in sys.argv or '--reuse' in sys.argv:build_far(model)
