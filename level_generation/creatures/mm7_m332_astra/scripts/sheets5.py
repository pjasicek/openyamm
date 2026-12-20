"""Matched S4 and S5 cameras using the same mesh, lighting and engine dye function."""
from plates import *
import sheets
sheets.folder=P/'review/s5'
def near(folder):
    return [(np.array(Image.open(tex/folder/f'{part}_basecolor.png')),np.array(Image.open(tex/'final'/f'{part}_mask.png')),
            images[i][2]) for i,part in enumerate(('body','head'))]
sets=[near('final'),near('s5')]
def pairs(name,cols,shots,w,h,ss=2):
    panels=[]
    for label,m,a,c,span,idx,tilt in shots:
        for version,img in zip(['S4','S5'],sets):
            pic=render(m,img,a,c,span,w,h,looks[idx],tilt=tilt,ss=ss)
            panels.append((f'{version}   /   {340+idx}   /   {label}',pic))
    grid(name,cols,panels)
def close():
    pairs('skin',4,[('Face',mesh,0,[0,-6,1617],293,3,0),
          ('Cheek and ear',mesh,-39,[0,-18,1619],278,2,0),
          ('Throat and chest',mesh,-5,[0,-86,1434],322,3,0),
          ('Right arm',mesh,-24,[-200,0,1312],395,3,8)],409,440)
    pairs('hair',4,[('Temple',mesh,-80,[0,-12,1626],289,3,1),
          ('Knot',mesh,151,[0,20,1614],300,5,12),
          ('Crown',mesh,-16,[0,-20,1660],236,0,38),
          ('Ponytail',mesh,180,[0,81,1514],512,3,0)],382,414)
def hands():
    pairs('movement',4,[('Right hand',mesh,-51,[-425,-22,896],260,3,9),
        ('Left palm',mesh,-128,[435,-43,894],266,2,9),
        ('Raised arm',pose('Hit',8),-47,[-114,329,1328],428,3,9),
        ('Throat on recoil',pose('Death',25),-23,[-26,470,1345],477,5,60)],405,373)
def dyed():
    m=pose()
    panels=[]
    for i,look in enumerate(looks):
        angle=[-27,0,25][i%3]
        pics=[]
        for img in sets:
            pics.append(render(m,img,angle,[0,-15,1490],575,213,225,look,ss=3,sun=True))
        pics.append(render(m,sets[1],0,[0,0,876],1820,116,261,look,ss=3,sun=True))
        panels.append((f'{340+i}    /    S4                       S5                       S5',row(*pics)))
    grid('looks',3,panels)
def distance():
    from pack5 import source,export
    panels=[]
    v=np.load(work/'Standing_actual.npy',mmap_mode='r')[0]
    h=np.ptp(v[:,2])
    c=[0,0,v[:,2].min()+h/2]
    r=np.einsum('ij,jkl->ikl',motion['weights'],motion['StandingR'][0])
    for version,path in zip(['S4','S5'],[source,export]):
        g=Glb(path)
        doc=g.json
        def image(ref):
            img=doc['images'][doc['textures'][ref['index']]['source']]
            view=doc['bufferViews'][img['bufferView']]
            i=view.get('byteOffset',0)
            return np.array(Image.open(BytesIO(bytes(g.bin[i:i+view['byteLength']]))))
        for level,size in enumerate([450,450,180,72]):
            layers=[]
            pieces=[]
            for j,prim in enumerate(doc['meshes'][level]['primitives']):
                mat=doc['materials'][prim['material']]
                layers.append((image(mat['pbrMetallicRoughness']['baseColorTexture']),
                               image(mat['extras']['openyamm_region_mask']),sets[0][j][2]))
                t=g.accessor(prim['indices']).astype(int).reshape(-1,3)
                attr=prim['attributes']
                n=g.accessor(attr['NORMAL'])[:,[0,2,1]]*[1,-1,1]
                pieces.append((n[t],g.accessor(attr['TEXCOORD_0'])[t],np.full(len(t),j)))
            n,uv,j=map(np.concatenate,zip(*pieces))
            f=np.load(work/f's4/level{level}.npy') if level else tri[np.argsort(data['head'],kind='stable')]
            assert n.shape[:2]==f.shape
            m=v,f,unit(np.einsum('tijk,tik->tij',r[f],n)),uv,j
            def shot(a,center,span,w,h,ss=3):
                return render(m,layers,a,center,span,w,h,looks[3],sun=True,ss=ss)
            panel=Image.new('RGB',(427,466),dark)
            panel.paste(shot(-9,c,h*466/size,213,466,4),(0,0))
            panel.paste(shot(-26,[0,-6,1626],293,214,220),(213,0))
            panel.paste(shot(4,[0,-36,1299],596,214,246),(213,220))
            panels.append((f'{version}     /     LOD {level}     /     {size} px and detail',panel))
    grid('distance',4,panels)

def neck():
    from aim import angles
    frames=np.load(work/'Look_skin.npy',mmap_mode='r')
    shots=[]
    for yaw,pitch,a in [(-45,0,-12),(0,-25,0),(45,25,11),(-60,35,-48)]:
        v=frames[angles.index((yaw,pitch))]
        p,q,r=v[tri].transpose(1,0,2)
        n=np.zeros_like(v)
        np.add.at(n,tri,np.cross(q-p,r-p)[:,None])
        aimed=v,tri,unit(n[tri]),mesh[3],mesh[4]
        shots.append((f'Yaw {yaw}°   Pitch {pitch}°',aimed,a,[0,-31,1493],426,3,0))
    pairs('neck',4,shots,374,418)
def light():
    panels=[]
    for stage in [4,5]:
        src=Image.open(work/f's5/light{stage}.png').convert('RGBA')
        pic=Image.new('RGB',src.size,(51,59,68))
        pic.paste(src,mask=src)
        panels.append((f'S{stage}    /    343    /    Cycles',pic))
    grid('light',2,panels)
if __name__=='__main__':
    for name in sys.argv[1:] or ['close','hands','dyed','distance','neck','light']:
        globals()[name]()
