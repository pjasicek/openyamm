"""LOD0 grading on the frozen layouts. Bind-space decoration and relief use millimetres."""
from palette import *
from regions import sample,regions,s
from scipy import ndimage as nd
from numpy import exp,sin,cos,pi
import hashlib
sys.path.insert(0,str(P.parents[2]/'tools'))
import normal_map_convention
out=P/'textures'
def img(a):
    assert np.isfinite(a).all()
    return Image.fromarray(np.uint8(np.clip(a+.5,0,255)))
def scale(im,size):
    return np.asarray(im.resize((size,size),Image.Resampling.LANCZOS),'f')
def sat(a):
    return a.clip(0,1)
def blend(a,b,t):
    return a+(b-a)*t[...,None]
def at(rgb,x,y):
    return np.stack([nd.map_coordinates(c,[y,x],order=1,mode='nearest') for c in rgb.transpose(2,0,1)],-1)
def verify():
    receipt=json.loads((P/'creature_3d_progress.json').read_text())['meshy']
    assert len(receipt['jobs'])==2 and sum(j['consumed_credits'] for j in receipt['jobs'].values())<=60
    for j in receipt['jobs'].values():
        assert j['status']=='SUCCEEDED'
        for file in j['downloads'].values():
            assert hashlib.sha256((P/file['path']).read_bytes()).hexdigest()==file['sha256']
    for line in (W/'uv.sha256').read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((W/name).read_bytes()).hexdigest()==sha

class Paint:
    def __init__(self,part):
        self.part=part
        size=self.size=2048 if part=='body' else 1024
        a=np.load(W/f'{part}_uv.npz')
        d=np.load(W/('bound_sword.npz' if part=='sword' else 'bound.npz'))
        self.tags=a['tags']
        self.v=d['v']*1000
        self.t=d['tri'][a['which']]
        self.f,self.p,self.inside=sample(part,size)
        self.zone=regions(part)[self.f]
        self.ao=scale(Image.open(W/f'{part}_ao.png').convert('L'),size)/255
        self.noise=np.random.default_rng(413).standard_normal(self.f.shape,dtype='f')
        if part!='sword':
            raw=scale(self.original('base_color').convert('RGB'),size)
            self.rgb=raw.copy()
            self.lum=raw@Y
        else:
            self.rgb=np.full(self.p.shape,150.,'f')
            self.lum=self.rgb[:,:,0].copy()
        self.relief=np.zeros_like(self.lum)
    def original(self,name):
        return Image.open(P/f'meshy/{self.part}_retexture/texture_urls_0_{name}.png')
    def mask(self,tags):
        return np.isin(self.tags,tags.split())[self.f]
    def cloth_noise(self,width):
        grain=nd.gaussian_filter(self.noise,(width*1.17,width*.32))
        grain-=nd.gaussian_filter(self.noise,width*2.7)
        return (grain/grain[self.inside].std()).clip(-2.6,2.6)
    def interpolate(self,m,values):
        # Sparse barycentrics only for a garment with a construction grid.
        t=self.t[self.f[m]]
        v=self.v[self.t]
        pinv=np.linalg.pinv(v[:,1:]-v[:,:1]).astype('f')
        local=self.p[m]-self.v[t[:,0]]
        ab=np.einsum('ij,ijk->ik',local,pinv[self.f[m]])
        bary=np.column_stack([1-ab.sum(1),ab])
        return np.einsum('ij,ijk->ik',bary,values[t]).T
    def grade(self,m,colour,gain=.75,lo=.68,hi=1.23,tint=.15):
        # Keep the original value distribution and some local chroma, reject adjacent materials.
        v=self.lum[m]
        med=np.median(v)
        l=(1+gain*(v/med-1)).clip(lo,hi)
        p=self.rgb[m]/np.maximum(v,16)[:,None]
        chroma=(p-np.median(p,axis=0)).clip(-.32,.32)
        self.rgb[m]=colour*l[:,None]*(1+tint*chroma)
    def finish(self):
        part=self.part
        factor=.27 if part=='body' else .23
        self.rgb*=1-factor*(1-self.ao.clip(0,1))[...,None]
        assert self.rgb.max()<500
        # The nearest covered pixel owns the gutter. RGBA masks remain linear even where A=0.
        iy,ix=nd.distance_transform_edt(~self.inside,return_distances=False,return_indices=True)
        img(self.rgb[iy,ix]).save(out/f'{part}_basecolor.png')
        small,xyz,inside=sample(part,1024)
        spec,rough,metal,gain=np.tile(np.array([.055,.79,0,.24],dtype='f')[:,None,None],(1,1024,1024))
        for keys,settings in [('Cape Mantle Lining Tunic Panel Sash Cord Trousers Stock Sleeve Grip',(.022,.91,0,.19)),
                ('Face Brow Lip Neck Lash',(.034,.78,0,.068)),('Hair Moustache',(.073,.77,0,.049)),
                ('Eye Iris Pupil Gem',(.28,.29,0,0)),('Gold',(.21,.56,0,.05)),
                ('Steel Sword',(.34,.55,.13,.06)),('Cuff Hand Shoe Boot Belt Scabbard',(.085,.72,0,.23))]:
            chosen=np.isin(self.tags,keys.split())[small]
            spec[chosen],rough[chosen],metal[chosen],gain[chosen]=settings
        if part=='body':
            cuff=(self.tags=='Gold')[small]&(abs(xyz[:,:,0])>220)&(xyz[:,:,2]>965)
            spec[cuff],rough[cuff]=.085,.72
        if part!='sword':
            rough+=.12*(scale(self.original('roughness').convert('L'),1024)/255-.65)
            raw=self.original('normal').convert('RGB')
            corr=normal_map_convention.measure(np.array(raw.resize((2048,2048))))
            assert abs(corr)>.15,corr
            n=scale(raw,1024)/127.5-1
            if corr<0:n[:,:,1]*=-1
            n[:,:,:2]*=gain[:,:,None]
        else:
            n=np.zeros((1024,1024,3),'f')
            n[:,:,2]=1
        height=scale(Image.fromarray(self.relief[iy,ix]),1024)
        dy,dx=np.gradient(height)
        n[:,:,0]-=dx
        n[:,:,1]+=dy
        n[:,:,2]=np.maximum(n[:,:,2],.65)
        normal=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
        normal.save(out/f'{part}_normal.png')
        print(part,'normal correlation',normal_map_convention.measure(np.array(normal)),flush=True)
        img(np.stack([spec,rough,metal],2)*255).save(out/f'{part}_orm.png')

def textiles(a):
    from fabric import body
    body(a)
def portrait(a):
    from silver import head
    head(a)
def blade(a):
    x,y,z=a.p.transpose(2,0,1)
    w=np.interp(y,[62,115,190,540,625,690,758,785],[24,32,21,17.5,21,35,22,.03])
    r=abs(x)/w
    wave=sin(y*.036+x*.052)
    edge=sat((r-.80)/.18)
    line=exp(-((abs(x)-w*.118)/.77)**4)*(y<759)
    m=np.load(W/'bound_sword.npz')['tri'].max(1)[a.f]<86
    gold=np.array([205,175,72])
    steel=1.+.32*edge-.18*exp(-((r-.79)/.09)**2)+.07*wave+.09*np.sign(x*z)
    a.rgb[m]=blend(steel[m,None]*[149,156,163],gold*1.08,line[m])
    a.relief[m]=.22*line[m]+.26*edge[m]
    m=a.mask('Gold')&~m
    sheen=(1+.145*cos(x*.021+y*.04)+.09*sin(z*.057))
    a.rgb[m]=gold*sheen[m,None]
    a.rgb[a.mask('Recess')]=[69,43,20]
    a.rgb[a.mask('Recess')&(y<-120)]=[194,165,68]
    m=a.mask('Grip')
    rib=cos(2*pi*y/9+np.arctan2(z,x))
    a.rgb[m]=[72,70,78]*(1+.23*rib[m,None]-.26*(rib[m,None]<-.8))
    a.relief[m]=.56*rib[m]
    a.rgb*=1+.009*a.noise[:,:,None]
    a.relief+=.019*a.noise
if __name__=='__main__':
    verify()
    for part in sys.argv[1:] or ['body','head','sword']:
        a=Paint(part)
        dict(head=portrait,body=textiles,sword=blade)[part](a)
        a.finish()
        del a
