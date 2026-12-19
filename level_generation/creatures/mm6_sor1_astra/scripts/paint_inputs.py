"""Neutral-pose GLBs for the two local paint requests, with regions as flat colour guides."""
from inputs import *
import io
sys.path.insert(0,str(P.parent/'claude_shared'))
import texture_quality as quality
from gutter_fill import pad
from PIL import ImageDraw
out=P/'review/s3'
d=np.load(work/'s2/rig.npz')
V,T,tag=d['v']*.001,d['tri'],d['tags']
s=json.loads((work/'sections.json').read_text())
N=np.load(work/'corners.npz')['normals']
skin='c18b72'
colors=dict(Robe='4e3364',Wing='4e3364',Sleeve='4e3364',Collar='4e3364',Lining='3b2b50',Hem='513a65',
            Brocade='83262b',Gold='be8c32',Binding='be8c32',Gem='a92524',Belt='642027',Insert='748498',
            Cuff='be8c32',Gather='4e3364',Trousers='312b36',Sole='261f1d',Shoe='453228',Wrist=skin,
            Face=skin,Ear=skin,Neck=skin,Hand=skin,Nail='d99e87',Hair='35231c',Beard='39251e',Lip='a06356',
            Eye='dfc8b3',Iris='6a4128',Brow='3c291f',Lash='39271d',Pupil='251916',Limbus='402a22')
def area(p):
    a,b,c=p.transpose(1,0,2)
    return np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
def open_sleeve(uv):
    # The rear cut starts at a single point on the right shoulder. PartUV
    # turned its two lips across each other for the first three spans.
    seam=[row[4]+(s['armEnd']-s['arms'])//2 for row in s['sleeve'][:4]]
    def corner(i,j):
        points=uv[(T==i)&np.any(T==j,1)[:,None]]
        return points[np.linalg.norm(points-last,axis=1).argmin()]
    last=uv[T==seam[0]][0]
    for i in seam[1:]:
        a,b=[corner(i,i+k) for k in (-1,1)]
        centre=(a+b)*.5
        along=centre-last
        last=centre
        if np.linalg.det([along,b-a])<=0:continue
        normal=np.array([-along[1],along[0]])/np.linalg.norm(along)
        for old,k in [(a,1),(b,-1)]:
            uv[(T==i)&np.all(uv==old,axis=2)]=centre+k*normal*3/2048
def strips(uv):
    # Lay the two skirt fronts, the returns, the narrow V and the inner collar on U.
    chest=T[(tag=='Brocade')&(T.max(1)<s['legStart'])]
    rails={}
    for i,side in enumerate(('L','R')):
        faces=chest.reshape(-1,2,2,3)[:,i]
        rails['chest_'+side]=np.stack([np.r_[faces[0,0,0],faces[:,0,1]],np.r_[faces[0,1,2],faces[:,0,2]]],1)
        rails['skirt_'+side]=np.array(s['bands'][i])
        ix=-i
        rails['return_'+side]=np.stack([np.array(s[a])[:,ix] for a in ('outer','inner')],1)
    rails['collar']=np.array(s['collar'][4:8]).T
    boxes=dict(skirt_L=(.003,.955,.408,.0145),skirt_R=(.003,.973,.408,.0145),
               return_L=(.003,.991,.408,.003),return_R=(.415,.991,.408,.003),
               chest_L=(.418,.955,.119,.009),chest_R=(.418,.968,.119,.009),
               collar=(.555,.955,.266,.032))
    for label,grid in rails.items():
        faces=(tag=='Brocade') & np.isin(T,grid).all(1)
        x,y,w,h=boxes[label]
        v=V[grid]
        def param(d):
            length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=d),axis=2).mean(1-d))]
            return length/length[-1]
        a,b=param(0),param(1)
        lookup=np.zeros((len(V),2))
        lookup[grid]=np.stack(np.broadcast_arrays(x+w*a[:,None],y+h*b),axis=2)
        q=lookup[T[faces]]
        if np.linalg.det(q[0,1:]-q[0,0])<0:q[:,:,1]=2*y+h-q[:,:,1]
        assert len(q)==2*(len(a)-1)*(len(b)-1) and np.all(np.linalg.det(q[:,1:]-q[:,:1])>0)
        uv[faces]=q
    (out/'brocade.json').write_text(json.dumps(boxes,indent=2))
def guide(name,uv,tags,size):
    im=Image.new('RGB',(size,size))
    pen=ImageDraw.Draw(im)
    for face,mat in zip(uv,tags):
        pen.polygon((face*size).ravel().tolist(),'#'+colors[mat])
    if name=='head':
        from texels import sample,shoulder
        face,xyz,inside=sample(name,size)
        mask=(tags[face]=='Neck')&inside
        a=np.array(im)
        a[mask]=np.where(shoulder(xyz[mask])[:,None],[78,51,100],[193,139,114])
        im=Image.fromarray(a)
    im.save(out/(name+'_regions.png'))
    colors0=np.asarray(im)
    filled=Image.fromarray(pad(colors0,colors0.any(2)))
    image=io.BytesIO()
    filled.save(image,format='PNG')
    return image.getvalue()
def glb(name,sel,uv,png):
    # Share vertices wherever position, normal and UV agree exactly.
    data=np.concatenate((V[T[sel]],N[sel],uv),axis=2).astype('f')
    p,indices=np.unique(data.reshape(-1,8),axis=0,return_inverse=True)
    b=Glb.__new__(Glb)
    b.bin=bytearray()
    b.json=j=dict(asset=dict(version='2.0'),buffers=[{}],scenes=[dict(nodes=[0])],scene=0,
        nodes=[dict(name=name,mesh=0)],materials=[dict(name=name,pbrMetallicRoughness=dict(
        metallicFactor=0,roughnessFactor=.74,baseColorTexture=dict(index=0)))],textures=[dict(source=0)])
    a=dict(POSITION=b.append_accessor(p[:,[0,2,1]]*[1,1,-1],'VEC3'),
           NORMAL=b.append_accessor(p[:,[3,5,4]]*[1,1,-1],'VEC3'),
           TEXCOORD_0=b.append_accessor(p[:,6:],'VEC2'))
    def buffer(data):
        b.bin+=bytes(-len(b.bin)%4)
        j['bufferViews'].append(dict(buffer=0,byteOffset=len(b.bin),byteLength=len(data)))
        b.bin+=data
        j['buffers'][0]['byteLength']=len(b.bin)
        return len(j['bufferViews'])-1
    j['accessors'].append(dict(bufferView=buffer(indices.astype('<u2').tobytes()),componentType=5123,
                               count=int(indices.size),type='SCALAR'))
    j['meshes']=[dict(name=name,primitives=[dict(attributes=a,indices=len(j['accessors'])-1,material=0)])]
    j['images']=[dict(bufferView=buffer(png),mimeType='image/png',name='Regions')]
    file=work/(name+'.glb')
    b.write(file)
    read=Glb(file)
    prim=read.json['meshes'][0]['primitives'][0]
    rows=read.accessor(prim['indices']).astype(int).reshape(-1,3)
    for k,j in a.items():
        ref=dict(POSITION=data[:,:,[0,2,1]]*[1,1,-1],NORMAL=data[:,:,[3,5,4]]*[1,1,-1],TEXCOORD_0=uv)[k]
        assert np.max(abs(read.accessor(j)[rows]-ref))<1e-6
    m,=quality.measure(file,str(out/name))['materials']
    m['zero_area']=int((np.linalg.det(uv[:,1:]-uv[:,:1])==0).sum())
    d0=np.sqrt(np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))*.5/area(V[T[sel]]))
    hand=np.isin(tag[sel],['Hand','Nail'])
    if hand.any():
        w=area(V[T[sel]])
        def density(mask):return np.sqrt(np.average(d0[mask]**2,weights=w[mask]))
        m['hand_density_factor']=round(float(density(hand)/density(~hand&(tag[sel]!='Brocade'))),4)
    print(m,flush=True)
    (out/(name+'_quality.json')).write_text(json.dumps(m,indent=2))
def generate(name):
    packed=np.load(work/(name+'_packed.npz'))
    uv=np.full((len(T),3,2),np.nan)
    uv[packed['which']]=packed['uv']
    if name=='body':
        open_sleeve(uv)
        strips(uv)
    sel=np.flatnonzero(np.isfinite(uv[:,0,0]))
    assert np.array_equal(sel,np.flatnonzero(((T.max(1)<=s['neck'][-1][-1]) | (tag=='Neck'))==(name=='head')))
    uv=uv[sel].astype('f')
    assert np.all(np.isfinite(uv)) and uv.min()>=0 and uv.max()<=1
    np.savez(work/(name+'_uv.npz'),uv=uv,which=sel)
    gltf=uv*[1,-1]+[0,1]
    glb(name,sel,gltf,guide(name,gltf,tag[sel],2048 if name=='body' else 1024))
if __name__=='__main__':
    for name in sys.argv[1:] or ['body','head']:generate(name)
