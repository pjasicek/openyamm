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

def actor(path):
    m=Model(Glb(path))
    xyz,faces=[],[]
    for vertices,indices in m.skinned_positions(m.world(m.sample('Standing',0))):
        faces.extend(indices+len(xyz))
        xyz.extend(vertices)
    return np.array(xyz)[:,[0,2,1]]*[1000,-1000,1000],np.array(faces)


def lineup():
    base=P.parents[2]/'assets_source/worlds'
    data={}
    for name,file in [('MM6 man','mm6_pman_v2'),('MM6 woman','mm6_pfem'),('MM7 m352','mm7_m352'),
                      ('Previous m332','mm7_m332')]:
        data[name]=actor(base/file[:3]/'models'/(file+'.glb'))
    data['Elf']=poses['stand'],tri
    panels=[]
    for name,(pos,t) in data.items():
        h=np.ptp(pos[:,2])
        pos=pos-[0,0,pos[:,2].min()]
        panels.append((f'{name}   /   {h/1000:.3f} m',photo(pos,0,350,792,(0,0,927),1912,mesh=t)[0]))
    grid('lineup',5,panels)
    panels=[]
    for angle in (0,-34,-82):
        for name in ['MM6 man','Elf','MM6 woman','MM7 m352']:
            pos,t=data[name]
            z=pos[:,2].max()-121
            near=(abs(pos[:,2]-z+31)<21)&(abs(pos[:,0])<43)
            y=pos[near,1].min()+35
            y+=abs(angle)*.99
            pic=photo(pos,angle,418,423,(0,y,z),363,distance=1000,mesh=t,normals=normals if name=='Elf' else None)[0]
            panels.append((f'{name}    /    1 m    /    {angle}°',pic))
    grid('one_metre',4,panels)
    return data['Previous m332']

def details():
    panels=[]
    for side,name in [(1,'Left'),(-1,'Right')]:
        mask=np.isin(tags,['Hand','Nail','Arm','Wrap','Trim','Band','Brass'])&(v[tri[:,0],0]*side>290)
        for label,angle in [('Back',53),('Palm',-127),('Side',-37)]:
            p=photo(v,angle*side,451,576,(445*side,-64,865),255,mask=mask,normals=normals)[0]
            panels.append((name+'   /   '+label,p))
    grid('hands',3,panels)
    panels=[]
    for label,angle,center,span,pitch in [
        ('Front    /    leather and chest',-12,(0,-70,1249),558,7),
        ('Back    /    yoke and seam',153,(0,73,1259),555,6),
        ('Right hip    /    belt and frog',-38,(-135,-90,989),431,3),
        ('Right hip    /    profile',-75,(-175,-42,989),431,-6),
        ('Right ankle    /    shoe and strap',-51,(-219,-37,89),314,23),
        ('Heel and forefoot',162,(216,-14,54),321,-24)]:
        mask=None
        if angle==-75:
            import json
            start=json.loads((work/'sections.json').read_text())['arms'][1][0]
            mask=tri.max(1)<start
            label+='    /    arm hidden'
        pic=photo(v,angle,705,509,center,span,pitch,normals=normals,mask=mask)[0]
        panels.append((label,pic))
    grid('details',2,panels)
    panels=[]
    for angle,pitch in [(-43,27),(87,12),(181,21),(-80,-10),(0,-12),(142,3)]:
        pic=photo(v,angle,518,532,(0,0,1599),391,pitch,normals=normals)[0]
        panels.append((f'{angle}°    /    {pitch}°',pic))
    grid('portrait',3,panels)
    panels=[]
    for angle in (-40,0,40):
        panel=Image.new('RGB',(373,202),dark)
        for x,size in [(10,70),(90,175)]:
            frame=photo(v,angle,round(size*1.25),round(size*1.14),(0,0,1630),265,normals=normals)[0]
            panel.paste(frame,(x,(202-frame.height)//2))
        panels.append((f'{angle}°    /    70 and 175 px heads',panel))
    grid('expression',3,panels)

def motion():
    panels=[]
    for name,label,z,span in [('hang','Arms down',1218,1120),('level','Spread',1337,1280),
                              ('raised','Raised',1476,1174)]:
        for view,a in [('front',0),('side',-86),('back',180)]:
            pic=photo(poses[name],a,584,421,(0,0,z),span)[0]
            panels.append((label+'   /   '+view,pic))
    grid('arms',3,panels)
    for yaw in (60,-60):
        panels=[]
        for pitch,how in [(0,'level'),(-35,'up 35°'),(35,'down 35°')]:
            for a,view in [(0,'front'),(np.sign(yaw)*105,'side'),(180,'nape')]:
                pic=photo(poses[f'look_{yaw}_{pitch}'],a,462,427,(0,0,1500),610)[0]
                panels.append((f'{yaw}°   /   {how}   /   {view}',pic))
        grid(f'turn_{yaw}',3,panels)
    panels=[]
    for n,angle in [(0,0),(2,-90)]:
        art=Image.open(P.parent/f'mm7_m332/native/m332sa{n}.png').convert('RGBA')
        art=art.crop(art.getchannel('A').getbbox())
        art=art.resize((round(art.width*759/art.height),759),Image.Resampling.NEAREST)
        frame=Image.new('RGB',(412,828),(47,53,60))
        frame.paste(art,((frame.width-art.width)//2,34),art)
        panels.append((f'm332sa{n}',frame))
        panels.append(('Elf   /   static fit',photo(poses['stand'],angle,412,828,(0,0,875),1910)[0]))
    grid('native_fit',4,panels)
