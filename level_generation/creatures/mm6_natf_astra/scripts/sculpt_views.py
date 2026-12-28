"""Compare the detailed source and LOD0 on the same standing transforms."""
from stage import *
from detail import islands
from review import head_sheet,character,pair
D=P/'work'
s=Stage().load('Standing')
K=(177.1/107.88625268173915)/float(np.load(D/'height.npy'))
parts=Mesh()
names=['Skin','Band','Hair','Collar','Necklace','Plate','Rim','Plate.Back','Cap','Cap.Down']
names+=[n+'.'+side for n in ('Eye','Iris','Pupil') for side in 'LR']
m=Mesh.load(D/'detail_low.npz',names)
for n,(v,f,c) in m.p.items():
    select=[n]
    if n=='Skin': select+=['Armour','Back','Lining']
    mask=np.isin(s.labels,select)
    idx=s.f[mask[s.f].all(1)]
    if n=='Cap':
        # Use one set of bone weights per vane even where neighbours overlap.
        count,group=islands(v,f)
        indices=np.flatnonzero(mask)
        _,first=np.unique(group,return_index=True)
        assert first.max()<len(indices)
        ref=indices[first]
        transform=np.einsum('vjab,vj->vab',s.M[12][s.j[ref]],s.w[ref])[group]
        x=(np.einsum('vab,vb->va',transform[:,:3,:3],v@C*K)+transform[:,:3,3])@C.T
        parts.add(n,x,f,c)
        continue
    tree=Tree(s.v[:,:3],idx)
    # Sample only weights from the low mesh. Preserve all rest-space surface offsets.
    v=v@C*K
    out=[]
    for a in range(0,len(v),30000):
        p=v[a:a+30000]
        _,i,_,w,_=tree.near(p)
        b=idx[i]
        transforms=np.einsum('vkjab,vkj,vk->vab',s.M[12][s.j[b]],s.w[b],w)
        out.append((np.einsum('vab,vb->va',transforms[:,:3,:3],p)+transforms[:,:3,3])@C.T)
    x=np.vstack(out)
    parts.add(n,x,f,c)
del m
V,F,colours=parts.tris()
del parts
N=vnorm(V,F)
cells=[]
def draw(az,el,centre,size,res,wh=1):
    d=np.deg2rad(az)
    up=np.deg2rad(el)
    normal=np.array([np.sin(d)*np.cos(up),-np.cos(d)*np.cos(up),np.sin(up)])
    u=np.array([np.cos(d),np.sin(d),0])
    t=np.cross(normal,u)
    for v,f,n,c in [(V,F,N,colours)]:
        area=(np.abs((v-centre)@u)<size*wh*.57)&(np.abs((v-centre)@t)<size*.57)
        region=area[f].any(1)
        cells.append(view(v,f[region],c[region],az=az,el=el,at=centre,res=res,size=size,n=n,wh=wh,ss=2))
for a in [0,-43,-90,180]:
    draw(a,0,[0,-.025 if a==-90 else -.045,1.496],.31,700)
head_sheet(cells,'18_sculpt_face.png')
# Standing details in the last cell, both meshes with the same crop.
crop=Image.new('RGB',(764,536))
for i,(centre,angle,span) in enumerate([([0,-.14,1.175],0,.28),([-.206,-.02,1.246],-38,.32)]):
    cells=[]
    draw(angle,0,centre,span,268,382/268)
    low=s.pic(12,angle,at=centre,size=span,res=268,wh=382/268,ss=2,keep=[])
    crop.paste(pair(photo(low),photo(cells[0])),(0,i*268))
character(crop)
