"""Direct colour and mask transfer from LOD0, with a planar portrait to keep both eyes together."""
from paint_view import *
from bind import stage5
from texels import sample
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from gutter_fill import pad
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from transfer_textures import rasterize,frame
s4=work/'s4'
labels=np.load(s4/'parts.npy')
labels[tags=='Lining']='lining'
labels[tags=='Necklace']='collar'
labels[tags=='Underskirt']='inside'
labels[tags=='Stocking']='leg'
labels[np.isin(tags,['Sole','Shoe'])]='shoe'
labels[tags=='Veil inside']='hoodinner'
labels[tags=='Roll']='roll'

def source(part):
    def image(kind):return np.asarray(Image.open(tex/f'm372_{part}_{kind}.png'))
    color=image('base_color')
    mask=image('region_mask')
    rough=image('roughness')
    metal=image('metallic')
    orm=np.stack([np.full_like(rough,255),rough,metal],2)
    return np.dstack([color,mask,orm,image('normal')])

def average(values,index,count):
    total=np.bincount(index,minlength=count)
    summed=np.stack([np.bincount(index,weights=c,minlength=count) for c in values.T],1)
    return byte(summed/np.maximum(total,1)[:,None]),total

def basis(t,st,n):
    a,b,c=V[t].transpose(1,0,2)
    u,v,w=st.transpose(1,0,2)
    return np.stack(frame(b-a,c-a,v-u,w-u,unit(n.mean(1))),axis=1)

def orient(samples,original,new):
    tilt=samples[:,10:12].astype('f')-127.5
    delta=np.einsum('ij,ijk->ik',tilt,original)
    plane=np.einsum('ik,ijk->ij',delta,new)
    samples[:,10:13]=byte(127.5*(1+unit(np.c_[plane,np.full(len(plane),127.5)])))

def portrait(src,level,size):
    # Project actual foreground texels of the frozen bind into a 256 mm field.
    res=1024
    f=np.flatnonzero((labels=='head')|((labels=='band')&(level>1)))
    q=V[T[f]]*[4,1,-4]+[512,200,4*1700]
    q=q[:,:,[0,2,1]]
    img=np.zeros((res,res),np.float32)
    depth=np.full_like(img,400.)
    values=np.broadcast_to((f+1)[:,None],q.shape[:2])
    buf=np.ascontiguousarray(np.dstack((q,values)),np.float32)
    clay(res,res,img.ctypes.data,depth.ctypes.data,len(f),buf.ctypes.data)
    y,x=np.nonzero(img)
    face=np.rint(img[y,x]).astype(int)-1
    a,b,c=(V[T[face]][:,:,[0,2]]*[4,-4]+[512,4*1700]).transpose(1,0,2)
    b-=a
    c-=a
    u,v=(np.c_[x,y]+.5-a).T
    det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
    r=(u*c[:,1]-v*c[:,0])/det
    t=(v*b[:,0]-u*b[:,1])/det
    st=np.einsum('ij,ijk->ik',np.c_[1-r-t,r,t],uv[face])
    values=np.column_stack([map_coordinates(channel,st[:,::-1].T*1024-.5,order=1,mode='nearest')
                            for channel in src.transpose(2,0,1)])
    orient(values,basis(T,uv,N)[face],np.broadcast_to([[1,0,0],[0,0,-1]],(len(face),2,3)))
    pic,total=average(values,(y*size//res)*size+x*size//res,size**2)
    return pad(pic.reshape(size,size,-1),total.reshape(size,size)>0)

def source_pixels():
    result=[]
    for part,size in parts.items():
        local,xyz,inside=sample(part,size)
        t=layout(part)['which'][local[inside]]
        result.append((xyz[inside],t,source(part)[inside]))
    return tuple(np.concatenate(a) for a in zip(*result))

def far_labels(t,groups):
    names=groups.astype('U12')
    for key,subsets in [('bells',['lining']),('skirt',['inside','leg','shoe']),
                        ('veil',['hoodinner','roll']),('beads',['collar'])]:
        m=groups==key
        if not m.any():continue
        ix=np.flatnonzero(m)
        # Shared boundary vertices vote for both materials. Prefer the side with an interior vertex.
        votes=[]
        for item in [key]+subsets:
            verts=np.unique(T[labels==item])
            votes.append(np.isin(t[ix],verts).sum(1))
        names[ix]=np.array([key]+subsets)[np.argmax(votes,axis=0)]
    return names

def cut_normals(t):
    # Preserve the frozen split normals, choosing the matching side of the folded cloth.
    a,b,c=V[t].transpose(1,0,2)
    n=unit(np.cross(b-a,c-a))
    corners=[[] for v in V]
    for v,normal in zip(T.ravel(),N.reshape(-1,3)):corners[v].append(normal)
    choices=[np.array(c) for c in corners]
    ns=np.array([[choices[v][np.argmax(choices[v]@nn)] for v in tri] for tri,nn in zip(t,n)])
    return unit(ns)

def bake(part,l,points,faces,color):
    cut=np.load(s4/f'{part}{l}.npz')
    t,groups,st,size=[cut[k] for k in ('tri','groups','uv','size')]
    size=int(size)
    names=far_labels(t,groups)
    normal=cut_normals(t)
    ss=2 if l==1 else 4
    face,x,y,bary=rasterize(st,size*ss)
    xyz=np.einsum('ij,ijk->ik',bary,V[t[face]])
    samples=np.empty((len(x),color.shape[1]),'u1')
    original=basis(T,uv,N)
    dest=basis(t,st,normal)
    # Source texel centres retain the pattern from the original charts, never a previous reduction.
    where=labels[faces]
    for key in np.unique(names):
        ids=np.flatnonzero(names[face]==key)
        if not len(ids):continue
        valid=where==key
        if key=='head':
            # Hidden green spill behind the original bead wire can become exposed after a cut.
            valid&=(color[:,0]>color[:,1])|(color[:,5]>32)
        src=np.flatnonzero(valid)
        tree=cKDTree(points[src])
        nearest=tree.query(xyz[ids],workers=4)[1]
        srcfaces=faces[src[nearest]]
        pixels=color[src[nearest]]
        orient(pixels,original[srcfaces],dest[face[ids]])
        samples[ids]=pixels
    if l>1:
        # Project the two original rows onto the cloth beneath them, retaining the bead dye channel.
        for key,dst,limit in [('beads',['roll','veil','hoodinner'],19),('collar',['neck'],15)]:
            use=np.flatnonzero(np.isin(names[face],dst))
            src=np.flatnonzero((where==key)&(N[faces,0,1]<-.1))
            if not len(use):continue
            pos=points[src]
            dist,idx=cKDTree(pos[:,[0,2]]).query(xyz[use][:,[0,2]],workers=4)
            match=(dist<1.1)&(abs(pos[idx,1]-xyz[use,1])<limit+15)
            samples[use[match]]=color[src[idx[match]]]
    index=(y//ss)*size+x//ss
    pixels,total=average(samples,index,size**2)
    # Average within the bead footprint so bright adjoining fabric cannot tint its dark edges.
    if part=='body' and l>1:
        bead=samples[:,6]>128
        gems,coverage=average(samples[bead],index[bead],size**2)
        use=(coverage>0)&(2*coverage>=total)
        pixels[use]=gems[use]
        if stage5:
            # Compensate for subpixel bead coverage after this cut. LOD0 stays untouched.
            pixels[use,:3]=byte(pixels[use,:3]*(1.01 if l==2 else .99))
        pixels[use,6]=255
        pixels[use,10:]=[128,128,255]
    pic=pad(pixels.reshape(size,size,-1),total.reshape(size,size)>0)
    if part=='head':
        front=portrait(source('head'),l,size)
        a,b,c=V[t].transpose(1,0,2)
        use=(groups=='head')&(V[t,1].max(1)<-30)&(np.cross(b-a,c-a)[:,1]<0)
        st[use]=(V[t[use]][:,:,[0,2]]*[1,-1]+[128,1700])/256+[0,1]
        st[:,:,1]*=.5
        pic=np.vstack([pic,front])
    np.savez(s4/f'{part}{l}_bake.npz',tri=t,uv=st,n=normal,groups=names,
             base=pic[:,:,:3],mask=pic[:,:,3:7],orm=pic[:,:,7:10],normal=byte(127.5*(1+unit(pic[:,:,10:].astype('f')-127.5))))
    print(part,l,size,len(x),flush=True)

if __name__=='__main__':
    data=source_pixels()
    for part in ('head','body'):
        for level in sys.argv[1:] or [3,2,1]:bake(part,int(level),*data)
