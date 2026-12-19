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

def hair():
    shots=[]
    for a in range(0,360,45):
        pic=photo(v,a,700,700,[0,0,1460],427,normals=normals)[0]
        shots.append((f'{a}°',pic))
    grid('hair',4,shots)

def pairs():
    panels=[]
    for i in range(6,11):
        art=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
        master=Image.new('RGB',art.size,(47,53,60))
        master.paste(art.convert('L').convert('RGB'),mask=art.getchannel('A'))
        for label,pic in [('Master',master),('M352',Image.open(folder/f'clay_{i:02}.png'))]:
            panels.append((f'{i:02}    {label}',pic.resize((512,512),Image.Resampling.LANCZOS)))
    grid('head_pairs',2,panels)

def details():
    panels=[]
    for side,name in [(1,'Left'),(-1,'Right')]:
        mask=np.isin(tags,['Hand','Nail','Arm'])&(v[tri[:,0],0]*side>0)
        for label,angle in [('Back',66),('Palm',-114),('Side',-24)]:
            p=photo(v,angle*side,374,516,(375*side,-34,827),240,mask=mask,normals=normals)[0]
            panels.append((name+'   /   '+label,p))
    grid('hands',3,panels)
    panels=[]
    for label,angle,center,span,pitch in [
        ('Ankle and sole',50,(147,-42,79),242,14),
        ('Buckle and folded strap',26,(60,-116,917),315,5),
        ('Cuff and sleeve return',48,(300,14,1000),259,-37),
        ('Tabs and lining',8,(0,-36,738),274,-16)]:
        pic=photo(v,angle,716,524,center,span,pitch,normals=normals)[0]
        panels.append((label,pic))
    grid('details',2,panels)

def motion():
    panels=[]
    for name,label,y,z,span in [('hang','Arms down',0,1200,1080),('forward','Forward 60°',-193,1230,1000),
                                ('level','Level',0,1320,1255),('overhead','Overhead',0,1450,1160)]:
        for view,a in [('front',0),('side',86),('back',180)]:
            pic=photo(poses[name],a,554,416,(0,y,z),span)[0]
            panels.append((label+'   /   '+view,pic))
    grid('arms',3,panels)
    panels=[]
    for name,label,a,center,span,pitch in [
            ('reach','Right hand to left cuff',0,(0,-150,1140),728,0),
            ('reach','Under the shoulder',-66,(0,-138,1140),720,-8),
            ('reach','Contact',15,(77,-355,958),360,32),
            ('flex','Elbows 110°',0,(0,-112,1170),830,0),
            ('flex','Sleeve bend',95,(0,-140,1150),632,-3),
            ('flex','Knee 100°',81,(109,183,563),760,0)]:
        pic=photo(poses[name],a,492,498,center,span,pitch)[0]
        panels.append((label,pic))
    grid('bends',3,panels)
    panels=[]
    for yaw in (60,-60):
        for pitch,how in [(0,'level'),(-35,'up 35°'),(35,'down 35°')]:
            for a,view in [(0,'front'),(np.sign(yaw)*105,'side'),(180,'nape')]:
                pic=photo(poses[f'look_{yaw}_{pitch}'],a,385,357,(0,0,1490),492)[0]
                panels.append((f'{yaw}°   /   {how}   /   {view}',pic))
    grid('turns',3,panels)
    panels=[]
    for n,angle in [(0,0),(2,-90)]:
        art=Image.open(P.parent/f'mm7_m352/native/m352sa{n}.png').convert('RGBA')
        art=art.crop(art.getchannel('A').getbbox())
        art=art.resize((round(art.width*759/art.height),759),Image.Resampling.NEAREST)
        frame=Image.new('RGB',(412,828),(47,53,60))
        frame.paste(art,((frame.width-art.width)//2,34),art)
        panels.append((f'm352sa{n}',frame))
        panels.append(('M352   /   static fit',photo(poses['stand'],angle,412,828,(0,0,825),1800)[0]))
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
    for name,scale in [('pman',101.19956),('pfem',106.6034),('guard',107.27),
                       ('cleric',110.),('installed',105.74),('M352',105.74)]:
        if name=='M352':
            pos,t=poses['stand'],tri
        elif name=='installed':
            pos,t=actor(work/'before_install/mm7_m352.glb')
        else:
            stem={'guard':'gua','cleric':'cle','pman':'pman_v2'}.get(name,name)
            pos,t=actor(models/f'mm6_{stem}.glb')
        scene[name]=(pos,t)
        q=pos*scale/1000
        print(name,q.min(0).round(2),q.max(0).round(2),flush=True)
        panels.append((f'{name}    {np.ptp(q[:,2]):.1f} units',photo(q,0,344,680,(11 if name=="cleric" else 0,0,104),222,mesh=t)[0]))
    grid('lineup',6,panels)
    panels=[]
    for distance in (1000,1500):
        for angle in (0,-25,25):
            for name in ('pman','M352','cleric'):
                pos,t=scene[name]
                # Aim at the eye plane, using the nose-to-eye offset on the comparison meshes.
                z=1539 if name=='M352' else pos[:,2].max()-(125 if name=="pman" else 115)
                y=-85.7 if name=='M352' else pos[(np.abs(pos[:,2]-z+31)<21)&(abs(pos[:,0])<35),1].min()+35
                pic=photo(pos,angle,414,398,(0,y,z),.376*distance,distance=distance,mesh=t,normals=normals if name=="M352" else None)[0]
                panels.append((f'{name}    /    {distance/1000:.1f} m    /    {angle}°',pic))
    grid('close',3,panels)

def sheets():
    hair()
    pairs()
    details()
    motion()
    compare()

if __name__=='__main__':sheets()
