"""Contact sheets of bind geometry, temporary deformations and read-only comparisons."""
import sys
from clay import *
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
poses=np.load(work/'poses.npz')
v=surface['v']
normals=surface['normals']
tags=surface['tags']
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
dark=(32,36,41)

def grid(name,cols,panels):
    w,h=panels[0][1].size
    assert len(panels)%cols==0
    out=Image.new('RGB',(cols*(w+3)-3,len(panels)//cols*(h+33)),dark)
    draw=ImageDraw.Draw(out)
    for i,(label,pic) in enumerate(panels):
        assert pic.size==(w,h)
        x,y=i%cols*(w+3),i//cols*(h+33)
        out.paste(pic,(x,y+30))
        draw.text((x+10,y+5),label,(225,226,223),font)
    out.save(folder/(name+'.png'))
    print(name,flush=True)

def pairs():
    panels=[]
    for i in range(6,11):
        art=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
        master=Image.new('RGB',art.size,(47,53,60))
        master.paste(art.convert('L').convert('RGB'),mask=art.getchannel('A'))
        for label,pic in [('Master',master),('M362',Image.open(folder/f'clay_{i:02}.png'))]:
            panels.append((f'{i:02}    {label}',pic.resize((512,512),Image.Resampling.LANCZOS)))
    grid('head_pairs',2,panels)

def shading():
    panels=[]
    for mode in ('matcap','side'):
        for angle,label in [(0,'Front'),(-32,'Three-quarter'),(-88,'Profile')]:
            pic=photo(v,angle,544,600,(0,-45,1555),348,distance=1000,normals=normals,study=mode)[0]
            panels.append((f'{label}   /   1 m   /   '+('Matcap' if mode=='matcap' else 'Hard side light'),pic))
    grid('head_shading',3,panels)

def details():
    panels=[]
    for side,name in [(1,'Left'),(-1,'Right')]:
        mask=np.isin(tags,['Hand','Nail','Binding','Cuff'])&(v[tri[:,0],0]*side>270)
        for label,angle in [('Back',30),('Palm',-150),('Side',-60)]:
            p=photo(v,angle*side,374,516,(397*side,-3,888),218,mask=mask,normals=normals)[0]
            panels.append((name+'   /   '+label,p))
    grid('hands',3,panels)
    panels=[]
    for label,angle,center,span,pitch in [
        ('Riding boot',66,(155,-42,278),665,10),
        ('Belt and hanger',44,(91,-84,1040),268,9),
        ('Cuff',60,(364,9,1012),210,-14),
        ('Split skirt',151,(5,2,934),352,-8),
        ('Shoulder roll',40,(204,3,1364),289,20),
        ('Hilt',68,(192,-89,1035),269,13),
        ('Lacing and facing',-9,(0,-99,1288),369,2),
        ('Side vent',-111,(-121,-5,947),258,-15)]:
        pic=photo(v,angle,605,470,center,span,pitch,normals=normals)[0]
        panels.append((label,pic))
    grid('details',2,panels)

def triangle_basis(vertices):
    a,b,c=vertices[tri].transpose(1,0,2)
    u=unit(b-a)
    w=unit(np.cross(u,c-a))
    return np.stack((u,np.cross(w,u),w),1)

def motion():
    # Carry the sculpted normals in the local triangle frames through each static trial.
    local=normals@triangle_basis(v).transpose(0,2,1)
    def study(name,*args):
        p=poses[name]
        posed=local@triangle_basis(p)
        # Keep normals shared across smooth surfaces when the surrounding triangles twist.
        smooth=np.isin(tags,['Neck','Tunic','Shirt','Sleeve','Stripe','Roll','Trousers','Skirt'])
        average=np.zeros_like(p)
        np.add.at(average,tri[smooth],posed[smooth])
        posed[smooth]=unit(average)[tri[smooth]]
        return photo(p,*args,normals=posed)[0]
    panels=[]
    for name,label,y,z,span in [('hang','Arms down',0,1200,1080),('forward','Forward 60°',-193,1230,1000),
                                ('level','Level',0,1350,1320),('overhead','Overhead',0,1580,1140)]:
        for view,a in [('front',0),('side',86),('back',180)]:
            pic=study(name,a,554,416,(0,y,z),span)
            panels.append((label+'   /   '+view,pic))
    grid('arms',3,panels)
    panels=[]
    for name,label,a,center,span,pitch in [
            ('reach','Left hand on hilt',0,(0,-58,1170),790,0),
            ('reach','From the left',79,(38,-31,1168),710,-8),
            ('reach','Contact',33,(205,-109,1051),331,26),
            ('flex','Elbows 110°',0,(0,-112,1227),915,0),
            ('flex','Sleeve bend',95,(0,-72,1250),711,-3),
            ('flex','Knee 100°',81,(109,183,563),760,0),
            ('stride','Stride',0,(0,0,863),1790,0),
            ('stride','Scabbard',90,(0,0,863),1790,0),
            ('stride','Behind',154,(0,0,863),1790,0)]:
        pic=study(name,a,492,498,center,span,pitch)
        panels.append((label,pic))
    grid('bends',3,panels)
    panels=[]
    for yaw in (60,-60):
        for pitch,how in [(0,'level'),(-35,'up 35°'),(35,'down 35°')]:
            for a,view in [(0,'front'),(np.sign(yaw)*105,'side'),(180,'nape')]:
                pic=study(f'look_{yaw}_{pitch}',a,385,357,(0,0,1530),530)
                panels.append((f'{yaw}°   /   {how}   /   {view}',pic))
    grid('turns',3,panels)
    panels=[]
    for n,angle in [(0,0),(2,-90)]:
        art=Image.open(P.parent/f'mm7_m362/native/m362sa{n}.png').convert('RGBA')
        art=art.crop(art.getchannel('A').getbbox())
        art=art.resize((round(art.width*759/art.height),759),Image.Resampling.NEAREST)
        frame=Image.new('RGB',(412,828),(47,53,60))
        frame.paste(art,((frame.width-art.width)//2,34),art)
        panels.append((f'm362sa{n}',frame))
        panels.append(('M362   /   static fit',study('stand',angle,412,828,(0,0,850),1855)))
    grid('standing',4,panels)

def actor(path):
    m=Model(Glb(path))
    xyz,faces=[],[]
    for vertices,indices in m.skinned_positions(m.world(m.sample('Standing',0))):
        faces.extend(indices+len(xyz))
        xyz.extend(vertices)
    return np.array(xyz)[:,[0,2,1]]*[1000,-1000,1000],np.array(faces)

def compare():
    models=P.parents[2]/'assets_source/worlds/mm6/models'
    scene={}
    panels=[]
    for name,scale in [('pman',101.19956),('pfem',106.6034),('guard',107.27),('nobleman',109.874099),
                       ('installed',105.62),('M362',105.62),('M352',105.74)]:
        if name=='M362':
            pos,t=poses['stand'],tri
        elif name=='installed':
            pos,t=actor(work/'before_install/mm7_m362.glb')
        elif name=='M352':
            pos,t=actor(P.parent/'mm7_m352_astra/export/mm7_m352_astra.glb')
        else:
            stem={'guard':'gua','nobleman':'nobl','pman':'pman_v2'}.get(name,name)
            pos,t=actor(models/f'mm6_{stem}.glb')
        scene[name]=(pos,t)
        q=pos*scale/1000
        print(name,q.min(0).round(2),q.max(0).round(2),flush=True)
        panels.append((f'{name}    {np.ptp(q[:,2]):.1f} units',photo(q,0,315,630,(0,0,100),224,mesh=t)[0]))
    grid('lineup',7,panels)
    panels=[]
    for distance in (1000,1500):
        for angle,pitch in [(0,0),(-25,0),(25,0),(0,35)]:
            for name in ('M352','M362','pman'):
                pos,t=scene[name]
                # Aim at the eye plane, using the nose-to-eye offset on the comparison meshes.
                z=1587 if name=='M362' else pos[:,2].max()-(125 if name=="pman" else 115)
                y=-121 if name=='M362' else pos[(np.abs(pos[:,2]-z+31)<21)&(abs(pos[:,0])<35),1].min()+35
                pic=photo(pos,angle,376,344,(0,y,z),.36*distance,pitch=pitch,distance=distance,mesh=t,normals=normals if name=="M362" else None)[0]
                panels.append((f"{name}    /    {distance/1000:.1f} m    /    {('35° above' if pitch else str(angle)+'°')}",pic))
    grid('close',3,panels)

def sheets():
    pairs()
    shading()
    details()
    motion()
    compare()

if __name__=='__main__':sheets()
