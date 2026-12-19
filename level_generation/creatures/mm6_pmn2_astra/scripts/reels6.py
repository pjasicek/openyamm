"""Front and right profile at five metres. Rasterize the actual LOD0 preview and both predecessors."""
from transfer6 import *
from clay import clay
import io,subprocess
from PIL import ImageFilter
current=P/'work/s6a/stage5'
old=P/'work/before_install'
titles=['OLD INSTALL','CURRENT','ROUND 6A']
class Player:
    def __init__(self,path,prop=None,scale=1.,mesh=0):
        source=Glb(path)
        if mesh:
            # The pose reader filters higher detail indices. Select a single mesh in memory.
            node,=[n for n in source.json['nodes'] if 'mesh' in n]
            node['mesh']=mesh
            source.json['meshes'][mesh]['name']=node['name']
        self.body=Model(source)
        self.actor=[self.body]
        self.scale=scale
        if prop:
            self.actor.append(Model(Glb(prop)))
            self.slot=next(i for i,n in enumerate(self.body.glb.json['nodes']) if n.get('name')=='Staff')
        uv=[];tri=[];atlas=[];count=0
        for model in self.actor:
            g=model.glb
            doc=g.json
            for entry in model.primitives:
                node=doc['nodes'][entry['node']]
                mesh=doc['meshes'][node['mesh']]
                primitive=next(a for a in mesh['primitives'] if g.accessor(a['attributes']['POSITION']).shape==entry['positions'].shape)
                mat=doc['materials'][primitive['material']]['pbrMetallicRoughness']
                image=doc['textures'][mat['baseColorTexture']['index']]['source']
                view=doc['bufferViews'][doc['images'][image]['bufferView']]
                start=view.get('byteOffset',0)
                color=Image.open(io.BytesIO(g.bin[start:start+view['byteLength']])).convert('RGB')
                uv.append(np.clip(g.accessor(primitive['attributes']['TEXCOORD_0']),0,1)*1023+[0,len(atlas)*1024])
                atlas.append(np.array(color.resize((1024,1024),Image.Resampling.LANCZOS)))
                tri.append(entry['triangles']+count)
                count+=len(uv[-1])
        self.tri=np.vstack(tri)
        self.atlas=np.vstack(atlas)
        self.uv=np.vstack(uv)[self.tri]
    def pose(self,role,t):
        m=self.body
        world=m.world(m.sample(role,min(t,m.clip_times(role)[-1])))
        pos=[v for v,tr in m.skinned_positions(world)]
        if len(self.actor)>1:
            slot=world[self.slot]
            for p in self.actor[1].primitives:
                pos.append(p['positions']@slot[:3,:3].T+slot[:3,3])
        return np.vstack(pos)@C.T*self.scale
    def render(self,v,angle,camera,size,ss=1,distance=5):
        W,H=size
        width,height=W*ss,H*ss
        cx,cy,cz,span=camera
        center=np.array([cx,cy,cz])
        a=np.radians(angle)
        eye=np.array([distance*np.sin(a),-distance*np.cos(a),1.761])
        f=unit(eye-center)
        u=unit(np.cross([0,0,1],f))
        z=np.cross(f,u)
        def project(p):
            x,y,d=((p-eye)@np.array([u,z,-f]).T).T
            s=height*length(eye-center)/span/d
            return np.array([width/2+x*s,height/2-y*s,d]).T
        Q=project(v)
        tri=self.tri
        p1,p2,p3=v[tri].transpose(1,0,2)
        n=np.cross(p2-p1,p3-p1)
        N=np.zeros_like(v)
        for k in range(3):np.add.at(N,tri[:,k],n)
        N/=np.maximum(length(N)[:,None],1e-10)
        lambert=np.maximum(0,N@unit(.67*f-.56*u+.76*z))
        rim=np.maximum(0,N@unit(-.66*f+.75*u+.5*z))
        lum=(.63+.56*lambert+.46*rim**2+.13*np.maximum(0,N@f))[tri]
        data=np.ascontiguousarray(np.dstack((Q[tri],lum)),np.float32)
        depth=np.empty((height,width),np.float32)
        def paint():
            depth.fill(20.)
            field=np.empty_like(depth)
            clay(width,height,field.ctypes.data,depth.ctypes.data,len(data),data.ctypes.data)
            return field[depth<19]
        light=paint()
        data[:,:,3]=self.uv[:,:,0]
        x=paint().round().astype(int)
        data[:,:,3]=self.uv[:,:,1]
        y=paint().round().astype(int)
        mask=depth<19
        ground=project(v*[1,1,0])[:,:2]
        shadow=Image.new('L',(width,height))
        d=ImageDraw.Draw(shadow)
        for pt in ground[v[:,2]<.16][::5]:
            px,py=pt
            rad=height/span*.052
            d.ellipse((px-rad,py-rad*.33,px+rad,py+rad*.33),fill=26)
        pixels=np.empty((height,width,3),np.uint8)
        pixels[:]=[35,43,54]+np.linspace(0,27,height)[:,None,None]
        pixels-=np.asarray(shadow.filter(ImageFilter.GaussianBlur(radius=height*.013)))[:,:,None]
        pixels[mask]=np.minimum(self.atlas[y,x]*light[:,None]+4,255).astype('u1')
        pic=Image.fromarray(pixels)
        return pic.resize(size,Image.Resampling.LANCZOS) if ss>1 else pic
def camera(role):
    if role=='Dead':return (-.08,.32,.28,2.52)
    if role=='Death':return (-.08,.27,.87,2.82)
    if role in ('Attack','Cast'):return (-.13,-.11,1.03,2.79)
    if role=='Hit':return (-.09,0,1,2.63)
    return (-.09,0,.92,2.46)
def strip(role):
    width,height=324,298
    frames=np.linspace(0,roles[role]/60,12)
    head=104;col=151
    pic=Image.new('RGB',(col+12*width,head+6*height),'#141d27')
    d=ImageDraw.Draw(pic)
    d.text((20,13),role.upper()+'    /    FREE HAVEN     •     5 m     /     Same clock across all three versions',font=font(31,True))
    for j,t in enumerate(frames):
        d.text((col+width*(j+.5),79),f'{t:.3f} s',font=font(22),anchor='mm',fill='#bccee0')
    for row,player in enumerate(players):
        for j,t in enumerate(frames):
            v=player.pose(role,t)
            for view,angle in enumerate([0,-90]):
                y=head+(row*2+view)*height
                if j==0:
                    d.rectangle((0,y,col-4,y+height-4),fill='#215957' if row==2 else '#24303d')
                    d.text((11,y+height/2-21),titles[row],font=font(17,True))
                    d.text((11,y+height/2+9),['Front','Right'][view],font=font(18),fill='#cae3e4')
                tile=player.render(v,angle,camera(role),(width-2,height-3),2)
                pic.paste(tile,(col+j*width,y))
    pic.save(out/(role+'.png'))
def movie(role):
    player=players[-1]
    count=roles[role]
    rgb=w/(role+'.rgb')
    with rgb.open('wb') as stream:
        for i in range(count):
            v=player.pose(role,i/60)
            pair=Image.new('RGB',(1280,640),'#141d27')
            for j,angle in enumerate([0,-90]):
                view=player.render(v,angle,camera(role),(639,592))
                pair.paste(view,(640*j,48))
            d=ImageDraw.Draw(pair)
            d.text((20,12),role+'   /   FRONT',font=font(21,True))
            d.text((660,12),'RIGHT   /   5 m',font=font(21,True))
            d.text((1250,23),f'{i/60:5.3f} s',font=font(20),fill='#8ee2d8',anchor='rm')
            d.rectangle((0,46,1279*(i+1)/count,48),fill='#57b9ab')
            stream.write(pair.tobytes())
    assert rgb.stat().st_size==1280*640*3*count
    subprocess.run(['ffmpeg','-v','error','-y','-stream_loop','2','-f','rawvideo','-pix_fmt','rgb24','-s','1280x640','-r','60','-i',str(rgb),'-threads','4','-c:v','libx264','-preset','fast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(role+'.mp4'))],check=True,timeout=100)
    rgb.unlink()
def lying():
    for role,t in [('Death',.85),('Dead',0.)]:
        v=players[-1].pose(role,t)
        for dist in [3,4,5]:
            pic=Image.new('RGB',(1728,1170),'#141d27')
            for j in range(9):
                tile=players[-1].render(v,j*40,(-.12,.28,.23,2.38),(574,388),2,dist)
                ImageDraw.Draw(tile).text((13,13),f'{role}   /   {dist} m    •    {40*j}°',font=font(17,True))
                pic.paste(tile,(j%3*576,j//3*390))
            pic.save(out/f'{role}{dist}.png')
if __name__=='__main__':
    players=[Player(old/'mm6_pmn2.glb',old/'mm6_pmn2_staff.glb',105.8/99.944016),
             Player(current/'pmn2_a_lod0.glb',current/'ash_lod0.glb'),Player(out/'preview.glb')]
    for role in sys.argv[1:] or [*chosen,'Dead']:
        print(role,flush=True)
        strip(role)
        movie(role)
        if role=='Dead':lying()
