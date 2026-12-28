"""Plain grey high and game forms. Transfer the standing transform of each low polygon to its high surface."""
from boards import *
from near import Tree
data=np.load(P/'work/sculpt.npz')
m=matrices('Standing')[0]
posed=scene(m)
base=np.vstack([v,B])
labels=np.r_[lab,np.repeat('Club',len(B))]
labels[np.char.endswith(labels,'Sleeve')]='Doublet'
vs=[];fs=[];lst=[]
with open(A/'sculpt.tsv','w') as stream:
    print('part','vertices','triangles',sep='\t',file=stream)
    for k in dict.fromkeys(labels):
        surf=data[k+'_v']
        tri=data[k+'_f']
        lo=allfaces[(labels[allfaces[:,0]]==k)]
        mesh=Tree(.001*base,lo)
        # Interpolate displacements only, retaining the fine surface on top.
        _,ix,_,w,_=mesh.near(.001*surf)
        high=surf+((posed-base)[lo[ix]]*w[...,None]).sum(1)
        if k.endswith('Palm'):
            # Independent digits can be closer than the webbing on the other side of a crease.
            # Subdivide MPFB weights with the surface at these joints.
            mat=posemat(m)[data[k+'_bones'],:3,:]
            T=np.einsum('nk,kij->nij',data[k+'_weights'],mat)
            high=np.einsum('nij,nj->ni',T,np.c_[surf,np.ones(len(surf))])
        fs.append(tri+sum(map(len,vs)))
        vs.append(high)
        lst.extend([k]*len(high))
        print(k,len(surf),len(tri),sep='\t',file=stream)
    points,tris=np.vstack(vs),np.vstack(fs)
    print('Total',len(points),len(tris),sep='\t',file=stream)
def pair(x,f,az,center,extent,sz,persp,sel=None):
    if sel is not None:
        f=f[sel[f].any(1)]
        keep,ix=np.unique(f,return_inverse=True)
        x=x[keep]
        f=ix.reshape(-1,3)
    gray=[.715,.715,.715]
    return pic(rast.view(x*.001,f,gray,az=az,res=sz,ss=1,at=center,size=extent,persp=persp,
                         light=(.77,.68,.62),bg=(.17,.18,.20)))
# Aligned at the crown. Native and both meshes use the same height per standing figure.
cell=520
canvas=Image.new('RGB',(3*cell,4*(cell+35)),(24,26,30))
pen=ImageDraw.Draw(canvas)
for row,(i,angle) in enumerate([(0,0),(1,-45),(2,-90),(4,180)]):
    src,_=native(i)
    scale=cell*1.744/(.424*src.height)
    sw=round(src.width*scale)
    src=src.resize((sw,round(src.height*scale)),Image.Resampling.NEAREST)
    # Centre on the head, not on the club.
    top=np.where(np.any(np.array(src)[:130]!=BG,axis=2))
    cx=int((top[1].min()+top[1].max())/2)
    tile=Image.new('RGB',(cell,cell),BG)
    tile.paste(src,(cell//2-cx,19))
    at=(0,-.021,1.548)
    game=pic(draw(posed,angle,res=cell,ss=2,at=at,size=.424,light=(.26,.84,.42)))
    high=pair(points,tris,angle,at,.424,cell,0,points[:,2]>1260)
    y=row*(cell+35)
    for col,(caption,tile) in enumerate([('MM6',tile),('GLB',game),('Sculpt',high)]):
        pen.text((col*cell+9,y+3),f'{caption}    {abs(angle)}°',font=font(20),fill=(234,207,145))
        canvas.paste(tile,(col*cell,y+35))
canvas.save(A/'a4_head.png')
canvas.thumbnail((1180,1630))
canvas.save(P/'work/tmp/detail.jpg',quality=95)
