from cut4 import *
from PIL import Image
import io,json,colorsys
Y=np.array([.2126,.7152,.0722],np.float32)
def linear(a):
    t=np.asarray(a,dtype='f')/255
    return np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4)
def srgb(a):
    return 255*np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def hsv(rgb):
    return np.array(colorsys.rgb_to_hsv(*(rgb/255)))*[360,100,100]
def get_image(g,texture):
    record=g.json['images'][g.json['textures'][texture['index']]['source']]
    b=g.json['bufferViews'][record['bufferView']]
    j=b.get('byteOffset',0)
    return Image.open(io.BytesIO(g.bin[j:j+b['byteLength']]))
def apply_ramp(rgb,ramp):
    lo,hi=ramp['range']
    v=((linear(rgb)@Y-lo)/(hi-lo)).clip(0,1)*15
    values=np.asarray(ramp['colors'],'f')
    j=np.minimum(v.astype(int),14)
    return srgb(values[j]+(values[j+1]-values[j])*(v-j)[...,None])

base=Glb(D/'near.glb')
work=D
t=T
tex=P/'textures/s4'
norm=bd['normals']@C
uv=np.zeros((*t.shape,2))
for i,pr in enumerate(base.json['meshes'][0]['primitives']):
    k=base.accessor(pr['indices']).astype(int).reshape(-1,3)
    uv[head==i]=base.accessor(pr['attributes']['TEXCOORD_0'])[k]
    assert np.max(abs(v[t[head==i]]-base.accessor(pr['attributes']['POSITION'])[k]@C.T*1000))<.001

blade=Glb(W/'before_install/mm7_m406_sword.glb')
def grip(level,f):
    if level<3:return v
    # The last sword has a triangular handle. Let out only the leather that meets its corners.
    body=f[f[:,0]>=0]
    pr=blade.json['meshes'][level]['primitives'][0]
    B=blade.accessor(pr['indices']).astype(int).reshape(-1,3)
    verts=blade.accessor(pr['attributes']['POSITION'])*1000
    tri=np.vstack((body,B+len(v)))
    local=(v-heads[-1])@axes[-1]
    p=local.copy()
    for _ in range(20):
        h=hits(np.vstack((p,verts)),tri)
        moving=np.unique(body[h[(h[:,0]<len(body))&(h[:,1]>=len(body)),0]])
        if not len(moving):break
        assert np.isin(moving,s['hands'][1]).all()
        d=p[moving]*[1,0,1]
        p[moving]+=.5*d/np.linalg.norm(d,axis=1,keepdims=True)
    else:raise ValueError('Sword does not clear fingers')
    return v+(p-local)@axes[-1].T

def combine():
    for l,counts in targets.items():
        cuts=np.load(D/('portrait.npy' if l==1 else 'cuts.npy'),mmap_mode='r')
        alive=cuts[:,:,0]>=0
        hc=alive[:,head].sum(1)
        bc=alive[:,~head].sum(1)
        for count in counts:
            # Keep the 648-triangle portrait while testing the shorter yoke through Death.
            goal=648 if count==2016 else int(count*{1:.28,2:.295,3:.285}[l])
            hi=np.argmin(abs(hc-goal))
            bi=np.argmin(abs(bc-(count-hc[hi])))
            f=np.where(head[:,None],cuts[hi],cuts[bi])
            active=f[:,0]>=0
            edges=np.stack([f[active],np.roll(f[active],1,1)],2).reshape(-1,2)
            assert np.all(np.unique(np.sort(edges,1),axis=0,return_counts=True)[1]==2)
            print(count,active.sum(),hc[hi],(active&face).sum(),flush=True)
            np.save(D/f'faces{count}.npy',f)

def maps(source=tex, destination=D, only=None):
    # In linear light, filter out subpixel mail before taking the two far mip levels.
    from texels import sample
    for part,stem in [('body','m406'),('head','m406_head')]:
        for kind in ['basecolor','region_mask','normal','orm']:
            name=f'{stem}_{kind}.png'
            if only and name not in only:continue
            a=np.array(Image.open(source/name))
            f,_,valid=sample(part,len(a))
            tri_tags=np.load(W/f'{part}_uv.npz')['tags']
            mail=np.isin(tri_tags,['Mail','Coif'])[f]
            if kind=='basecolor':
                rgb=linear(a)
                rgb[mail]=rgb[mail&valid].mean(0)
            elif kind=='normal':
                a[mail]=[128,128,255]
            elif kind=='orm':
                a[mail]=a[mail&valid].mean(0)
            for l,n in [(2,512 if part=='body' else 256),(3,256 if part=='body' else 128)]:
                folder=destination/f'lod{l}'
                folder.mkdir(exist_ok=True)
                def area(q):return q.reshape(n,len(q)//n,n,len(q)//n,3).mean((1,3))
                result=srgb(area(rgb)) if kind=='basecolor' else area(a)
                Image.fromarray(np.uint8(result.clip(0,255)+.5)).save(folder/name)
if __name__=='__main__':
    combine()
    if 'cuts' not in sys.argv:maps()
