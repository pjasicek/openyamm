from studio import *
from PIL import ImageOps
def frame(model,angle,w,h,c,span,txt,**opts):
    return label(background(view(model,angle,w,h,c,span,**opts)),txt)

def tiers():
    for k in range(3):
        frames=[]
        standing=scene(tier=k)
        for j,yaw in [(0,0),(1,-45),(4,180)]:
            file=P.parent/f'mm6_nobl/native_variants/noblsta{j}_{777+k}.png'
            im=Image.open(file).convert('RGBA')
            sprite=ImageOps.contain(im.crop(im.getbbox()),(360,574),Image.Resampling.NEAREST)
            canvas=Image.new('RGBA',(376,610))
            canvas.paste(sprite,((376-sprite.width)//2,(610-sprite.height)//2))
            frames.append(label(background(canvas),file.stem))
            frames.append(frame(standing,yaw,376,610,(0,0,850),1810,f'Standing     /     {"ABC"[k]}     /     {yaw}°'))
        sheet(frames,2).save(R/f'tier_{"ABC"[k]}.png')
    group=[]
    for i in [2,1,0]:
        for p,f,n,uv,key in scene(tier=i):
            group.append((p+[(1-i)*1260,0,0],f,n,uv,key))
    frame(group,0,1440,737,(0,0,825),2110,'Master   /   Expert   /   Swordsman      ·      4.0 m    |    Studio light',distance=4000).save(R/'tiers_4m.png')

def portraits():
    frames=[]
    for name in ['pmn2','candidate','cle']:
        c={'pmn2':(10,-98,1680),'candidate':(0,-17,1583),'cle':(0,-61,1477)}[name]
        model=scene(name)
        for dist in [1000,1500]:
            for a in [-33,0,33]:
                frames.append(frame(model,a,302,302,c,dist*.329,
                    f'{dict(pmn2="Mage",candidate="Swordsman",cle="Cleric")[name]}    /    {dist/1000:.1f} m    /    {a}°',distance=dist))
    sheet(frames[:3]+frames[6:9]+frames[12:15]+frames[3:6]+frames[9:12]+frames[15:],3).save(R/'close.png')
    head=scene(clip=None)
    pair=[]
    for i,yaw in [(6,0),(7,-37.5),(8,89),(9,180),(10,-89)]:
        ref,_,name=reference(i)
        pair.append(label(background(ref.resize((396,396),Image.Resampling.LANCZOS)),name))
        pair.append(frame(head,yaw,396,396,(0,38,1511),425,f'Bind    /    {yaw}°'))
    sheet(pair,2).save(R/'head_pairs.png')
    sheet([frame(head,a,398,368,(0,9,1580),295,f'Roots     /     {a}°     /     elevation +35°',elevation=35) for a in [-35,0,35]],3).save(R/'above_colour.png')

def equipment():
    m=scene()
    bind=scene(clip=None)
    shot=[]
    for k,c in enumerate([(-333,0,890),(300,-128,866)]):
        for a,e in ([(-67,9),(-19,-24),(-131,5)] if k==0 else [(70,3),(18,6),(137,0)]):
            shot.append(frame(m,a,372,414,c,289,f'{"Left hand" if k else "Grip"}   /   {a}°',elevation=e))
    sheet(shot,3).save(R/'hands.png')
    sheet([frame(m,a,492,410,c,span,txt,elevation=e) for a,e,c,span,txt in
           [(0,1,(0,-70,1350),261,'Clasp, chain and pendant'),(-54,8,(0,-60,1402),229,'Embroidery'),
            (0,-6,(-192,-51,1245),206,'Cord  /  front'),(147,8,(182,108,1272),224,'Cord  /  reverse')]],2).save(R/'clasp.png')
    p,f,n,uv,key=bind[0]
    from regions import s
    tri=np.load(W/'bound.npz')['tri'][np.load(W/'body_uv.npz')['which']]
    hide=(tri.max(1)>=s['arms'])|((tri.min(1)>=s['back'][0])&(tri.max(1)<s['shoulders'][1]))
    cut=(p,f[~hide],n,uv,key)
    sheet([frame(obj,a,390,540,c,span,txt,elevation=e) for obj,a,e,c,span,txt in [
            (m,5,0,(8,-60,1028),405,'Belts'),(bind,45,30,(170,4,974),324,'Buckle and throat'),
            ([cut],111,0,(185,39,716),808,'Scabbard   /   cutaway')]],3).save(R/'belts.png')
    sheet([frame(m,a,370,545,(170,-38,262),590,txt,elevation=4) for a,txt in
        [(6,'Greave'),(59,'Inlay and instep'),(104,'Boot and heel')]],3).save(R/'greaves.png')
    frame(m,180,827,961,(0,161,908),1385,'A   /   Cape and mantle').save(R/'cape.png')
    sword=[]
    for i in range(3):
        for yaw,c,span in [(0,(0,0,329),974),(29,(0,0,127),645)]:
            sword.append(frame(scene('candidate_sword',i),yaw,302,751,c,span,f'Sword    /    {"ABC"[i]}    /    {yaw}°'))
    sheet(sword[::2]+sword[1::2],3).save(R/'sword.png')
    frames=[]
    for t in [.45,.60]:
        obj=scene(clip='Attack',time=t)
        for a in (-47,42):
            p=np.vstack([q[0] for q in obj])
            x=p[:,:2]@[cos(np.deg2rad(a)),sin(np.deg2rad(a))]
            dx=(x.max()+x.min())*.5
            c=(dx*cos(np.deg2rad(a)),dx*sin(np.deg2rad(a)),796)
            frames.append(frame(obj,a,624,571,c,max(1830,1.05*np.ptp(x)),f'Attack     /     {t:.2f} s     /     {a}°',elevation=9))
    sheet(frames,2).save(R/'attack_colour.png')

def lineup():
    row=[]
    for k,name,scale in [('gua','Guard',107.27),('pmn2','Mage',99.944016),('cle','Cleric',110.),
            ('figc','Fighter',126.027899),('pman_v2','Peasant',101.19956),('nobl','Installed',109.874099),
            ('candidate','Astra',109.874099)]:
        if '--export' in sys.argv:
            name={'nobl':'Stage 4','candidate':'Stage 4b'}.get(k,name)
        row.append(frame(scene(k),0,244,426,(0,0,112000/scale),236000/scale,name))
    sheet(row,len(row)).save(R/'lineup.png')
    pair=[]
    take='after' if '--export' in sys.argv else 'before'
    im=Image.open(R/f'ingame/{take}/01-close.png').convert('RGB')
    for center,angle,t in [(346,30,2),(800,0,1),(1257,-30,0)]:
        pair.append(label(im.crop((center-155,371,center+155,900)),f'Before   /   {"ABC"[t]}   /   game'))
        pair.append(frame(scene(tier=t),angle,310,529,(0,0,850),1820,f'Astra   /   {"ABC"[t]}   /   studio'))
    sheet(pair,6).save(R/'before_vs_studio.png')

def compare():
    panels=[]
    for title,yaw,c,span in [('Face',0,(0,-15,1573),292),('Temple',-63,(0,10,1578),296),
                             ('Clasp and cord',-18,(0,-60,1316),405),('Hilt',11,(0,0,-12),294),
                             ('Greaves',6,(1,-56,282),593),('Wool',159,(0,143,1220),551)]:
        models=['nobl_sword','candidate_sword'] if title=='Hilt' else ['nobl','candidate']
        for name,version in zip(models,['4','4b']):
            panels.append(frame(scene(name)[:2],yaw,410,420,c,span,f'{title}   /   Stage {version}   /   studio'))
    sheet(panels,4).save(R/'s4b/comparison.png')

def maps_sheet():
    row=[]
    for part in ['body','head','sword']:
        for kind in ['basecolor','normal','orm','regions']:
            if kind=='regions' and part=='head':
                im=Image.new('RGB',(430,430),(51,56,62))
                ImageDraw.Draw(im).multiline_text((31,138),'Head     /     Fixed in every tier\n\nBlue     Cape and mantle\nOchre   Tunic and panels\nLilac     Sword belt and grip\nMint     Gems\nGrey     Fixed',fill='white',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16))
            else:
                path=R/f's3/{part}_regions.png' if kind=='regions' else P/f'textures/{part}_{kind}.png'
                im=Image.open(path).convert('RGB').resize((430,430),Image.Resampling.LANCZOS)
            row.append(label(im,part+'    /    '+kind))
    sheet(row,4).save(R/'maps.png')
if __name__=='__main__':
    jobs=[tiers,portraits,equipment,lineup,maps_sheet]
    if '--export' in sys.argv: jobs.append(compare)
    selected=set(sys.argv[1:])-{'--export'}
    for job in jobs:
        if not selected or job.__name__ in selected:
            job()
            print(job.__name__,flush=True)
