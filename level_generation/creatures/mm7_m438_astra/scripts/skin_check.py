"""Audit B3 against the SHA-checked B2 inputs and measure the same texels and camera crops."""
from bake import *
from boards import save
from scipy.ndimage import map_coordinates
import view,hashlib,io

work=W/'tmp/grade5'
assert D.name=='stopB3'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
prior=[]
with (D/'changes.txt').open('w') as stream:
    def note(*args):print(*args,file=stream)
    for name,current,sha in [('mm7_m438.glb',g,'9339ebc78ac2ba0689a9f46a7d0cc9d4ab0f8a38f37e3d1e104d8e52230c1a53'),
                      ('mm7_m438_forearm_astra.glb',prop,'5cbc4904ad6d97f1e60cad0d40a357b9176160aea783b79935c1ae22e3543862')]:
        assert digest(work/name)==sha
        old=G('',work/name)
        prior.append(old)
        note(name,'B2',sha,'B3',digest(E/name))
        def metadata(model):
            return {k:v for k,v in model.j.items() if k not in ('buffers','bufferViews')}
        assert metadata(current)==metadata(old)
        assert len(current.j['buffers'])==len(old.j['buffers'])==1
        for doc in (old.j,current.j):assert set(doc['buffers'][0])=={'byteLength'}
        images={im['bufferView']:im['name'] for im in old.j['images']}
        changed=[]
        # PNG lengths move later buffer offsets. Compare the payload of every view.
        for i,(before,after) in enumerate(zip(old.j['bufferViews'],current.j['bufferViews'],strict=True)):
            def payload(model,record):
                record=record.copy()
                o=record.pop('byteOffset',0)
                n=record.pop('byteLength')
                return record,model.b[o:o+n]
            m,u=payload(old,before)
            n,v=payload(current,after)
            assert m==n
            if i in images:assert v==(P/'textures'/(images[i]+'.png')).read_bytes()
            if u!=v:
                assert i in images and images[i].endswith('_Base')
                one,two=[np.asarray(Image.open(io.BytesIO(s))) for s in (u,v)]
                assert one.shape==two.shape
                count=np.any(one!=two,axis=2).sum()
                assert count>0
                note('  ',images[i],one.shape[:2],count,'pixels changed including padding')
                changed.append(images[i])
        assert len(changed)==(5 if current==g else 4)
        for i in range(len(old.j['accessors'])):
            assert old.acc(i).tobytes()==current.acc(i).tobytes()
        note('  ',len(old.j['accessors']),'accessors,',len(old.j.get('animations',[])),'clips,',len(old.j['meshes']),'meshes unchanged')
        note('   All non-base views and all metadata except binary packing identical. Unchanged images:',
             ', '.join(n for n in images.values() if n not in changed))
    assert digest(P/'ready/actors_rows.patch')=='e81bb4cd03bd2101886f236fc97754986014a67539d85ba9ec41905c0d4d2351'
    note('Actors patch unchanged. No geometry, UV, rig, animation, shadow, tier or material change.')
    note((D/'selection.txt').read_text())

grey=np.array([.27,.63,.1])
def summary(name,rgb):
    L=rgb@grey
    print(name,len(rgb),'mean RGB',rgb.mean(0).round(2),'median Y',round(np.median(L),2),'mean Y',round(L.mean(),2))
for version in ('stopB2','stopB3'):
    native=np.asarray(Image.open(P/'review'/version/'native.jpg'),float)
    print(version,'native.jpg, half-open pixel bounds')
    for key,box in [('face',(456,65,496,104)),('back',(1127,689,1199,798)),('upper arm',(531,145,551,170))]:
        l,t,r,bottom=box
        summary(key+' '+str(box),native[t:bottom,l:r].reshape(-1,3))

def spots(pos,value):
    # Difference of Gaussians centred around 25 mm wavelength in bind space.
    q=pos.T*500
    q-=q.min(1,keepdims=True)
    index=tuple(np.rint(q).astype(int))
    def field(weight):
        grid=np.zeros(np.ceil(q.max(1)).astype(int)+1)
        np.add.at(grid,index,weight)
        return grid
    a,b=field(value),field(1.)
    def blur(sigma):
        def sample(grid):return map_coordinates(gaussian_filter(grid,sigma),q,order=1,mode='nearest')
        return sample(a)/sample(b)
    return (blur(1.35)-blur(4.25)).std()

for name,current,previous,index in [('Head',g,prior[0],0),('Body',g,prior[0],3),('Arm',prop,prior[1],0)]:
    size,y,x,p,N,col,label,uv,fm,idx=pixels(name)
    ao=np.load(W/(name+'_bake.npz'))['ao']
    X,Y,Z=p.T
    r,h,b0=col.T
    eligible=np.load(work/(name+'.npz'))
    dry=np.zeros((size,size),bool)
    dry[eligible['y'],eligible['x']]=True
    dry=dry[y,x]
    skin=np.isin(label,['Skull','Torso','L arm','R arm','L foot','R foot','L heel','R heel','Club'])&(ao>.6)&(r-h<9)&(h>105)
    regions={'skin':skin}
    if name=='Arm':regions['forearm']=dry&skin&(Y<.074)
    if name=='Body':
        torso=skin&(label=='Torso')&(Z<1.46)
        regions.update(torso=torso,back=torso&dry&(Y>.043)&(Z>1.13),arms=skin&np.isin(label,['L arm','R arm']),
                       shoulders=skin&dry&(abs(X)>.12)&(Z>1.34),upperarms=skin&dry&(abs(X)>.19)&(Z>1.16)&(Z<1.34),
                       forearm=skin&dry&(X>.21)&(Z>1.0)&(Z<1.135),low_back=dry&(Y>.05)&(Z>1.04)&(Z<1.12),feet=skin&dry&(Z<.12))
    images=[]
    for version,model in [('B2',previous),('B3',current)]:
        view.g=model if name!='Arm' else g
        tex=texture(model,index,0)
        rgb=255*tex**(1/2.2)
        lum=rgb@grey
        pixels_rgb=rgb[y,x]
        images.append(pixels_rgb)
        detail=abs(lum[y,x]-gaussian_filter(lum,2)[y,x])
        print(name,version)
        for region,area in regions.items():
            summary(region,pixels_rgb[area])
            print('  fine MAD',round(detail[area].mean(),3),end='')
            if region in ('back','shoulders','upperarms'):
                print('  spot SD',round(spots(p[area],lum[y[area],x[area]]),3),end='')
            if region in ('feet','low_back','forearm') or name=='Arm':
                q=pixels_rgb[area&dry]
                print('  mean chroma (RGB range)',round(np.ptp(q,axis=1).mean(),2),end='')
            print()
        texture.cache_clear()
    assert np.array_equal(images[0][~dry],images[1][~dry])
    print(name,'protected texels checked on GLB',(~dry).sum(),'differences 0')
view.g=g
m=pose('Standing',0)
skin=Image.new('RGB',(2*928,3*765),bg)
for az,dist,w,row,offset in [(0,1,928,0,0),(178,1,928,1,0),(0,3,464,2,0),(180,3,464,2,464)]:
    for side,(actor,weapon) in enumerate([prior,(g,prop)]):
        x=side*928+offset
        view.g,view.prop=actor,weapon
        center=(0,0,1.402 if dist==1 else .882)
        pic=render(m,az,center=center,dist=dist,span=.765*dist,size=730,w=w,aa=2)
        skin.paste(pic,(x,row*765+31))
        draw(skin,x+21,row*765+6,['STOP B2','STOP B3'][side]+f'     /     {dist} m     /     '+('Front' if not az else 'Back'),17,gold)
save(skin,'skin')
