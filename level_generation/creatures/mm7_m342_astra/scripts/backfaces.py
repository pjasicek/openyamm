"""Show any nearest back-facing sample in red at the five master views and the shared look camera."""
from aim import *
from clay import clay,photo,Image
from poses import grid
target=out/('s6' if s6 else 's2c')
edges={}
for i,row in enumerate(T):
    for a,b in zip(row,np.roll(row,1)):
        assert (a,b) not in edges
        edges[a,b]=tags[i]
assert all((b,a) in edges for a,b in edges)
hairline=[(a,b) for (a,b),tag in edges.items() if tag=='Hair' and edges[b,a]=='Face']
assert len(hairline)>0 and np.all(W[np.unique(hairline),keys.index('Head')]==1)
def view(v,angle,center,span,elevation=0,distance=0):
    n=366
    image,project,_=photo(v,angle,n,n,center,span,elevation,distance,mesh=T if s6 else None)
    xyz=project(v)
    depth=xyz[:,2]-3000
    xyz[:,2]=depth if not distance else depth/(distance+depth)
    xyz[:,:2]*=2
    # Cull in both directions into a common depth buffer. Inverse camera depth interpolates linearly.
    buf=np.zeros((n*2,n*2),'f')
    z=np.full_like(buf,1e5)
    for faces,sign in [(T,1),(T[:,::-1],-1)]:
        p=np.ascontiguousarray(np.dstack((xyz[faces],np.full(T.shape,sign))),'f')
        clay(n*2,n*2,buf.ctypes.data,z.ctypes.data,len(T),p.ctypes.data)
    back=(buf<0).reshape(n,2,n,2).any((1,3))
    rgb=np.array(image)
    rgb[back]=[255,0,0]
    return Image.fromarray(rgb),int(back.sum())
samples={}
def tile(label,*args):
    im,n=view(*args)
    samples[label]=n
    return im,f'{label}     /     red pixels {n}'
grid([tile(f'{j:02}    {a}°',V,a,[0,0,1530],386) for j,a in enumerate((0,35,90,180,-90),6)],
     5,target/'backfaces_head.png')
d=np.load(work/'Standing_poses.npz')
x,r=d['X'][0]*1000,d['R'][0]
neck,head=x[[keys.index('Neck'),keys.index('Head')]]
poses=turns(x,r)
tiles=[]
for yaw,pitch in [(0,0),(45,0),(-45,0),(30,0),(45,-20),(-45,-20),(45,20),(-45,20),(0,20),(0,-20),(30,-15),(-30,15)]:
    k=angles.index((yaw,pitch))
    center=neck+halves[k]@(head-neck)+[0,0,50]
    dist=np.hypot(1150,20)
    tiles.append(tile(f'yaw {yaw}°   pitch {pitch}°',poses[k],yaw,center,2*dist*np.tan(np.radians(12)),
                      np.degrees(np.arctan2(20,1150)),dist))
grid(tiles,4,target/'backfaces_look.png')
print(len(hairline),'shared edges',samples)
(target/'backfaces.json').write_text(json.dumps(dict(hairline_edges=len(hairline),back_pixels=samples),indent=2))
assert max(samples.values())==0
