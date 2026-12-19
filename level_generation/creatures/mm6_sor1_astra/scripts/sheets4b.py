"""Game comparisons without colour conversion, plus portraits from the current exports."""
from review4 import *
page.review=P/'review/s4b'
game=P/'review/ingame'
def open_run(name,shot='01-close'):
    im=Image.open(game/name/(shot+'.png')).convert('RGB')
    assert im.size==(1600,900)
    return im

def near():
    runs=['before','after','after2']
    imgs=[open_run(k) for k in runs]
    for tier,centres in {
        'A':[(1260,462),(1356,637),(1273,581),(1196,419)],
        'B':[(802,462),(882,637),(801,581),(675,419)],
        'C':[(346,447),(417,622),(337,565),(156,401)]}.items():
        board=Image.new('RGB',(3*560+8,56+sum(4*k+8 for k in (122,108,52,102))),page.bg)
        pen=ImageDraw.Draw(board)
        for j,(im,label) in enumerate(zip(imgs,runs)):
            left=8+560*j
            pen.text((left+5,12),f'{tier}     /     {label}      ·      4×',font=font(24,True),fill=page.cream)
            y=56
            for (u,v),h in zip(centres,(122,108,52,102)):
                cut=im.crop((u-69,v-h//2,u+69,v+h//2))
                board.paste(cut.resize((552,4*h),Image.Resampling.NEAREST),(left,y))
                y+=4*h+8
        board.save(page.review/f'game_{tier}.png')

def far():
    cells=[]
    for run in ['after2','lod2b','lod3b']:
        im=open_run(run)
        for tier,x in zip('ABC',[1265,790,304]):
            cells.append((f'{tier}    /    {run}',im.crop((x-171,350,x+171,900))))
    page.board('far','NEW SORPIGAL     /     Same camera    ·    forced levels 2 and 3 below',cells,3)
    cells=[]
    for name in ['look_01','look_02','look_03','look_04']:
        im=open_run('after2_look',name)
        for tier,x in zip('CBA',[446,800,1125]):
            cells.append((f'{tier}    /    {name}',im.crop((x-113,388,x+113,638)).resize((452,500),Image.Resampling.NEAREST)))
    page.board('look','HEAD TURN     /     In game    ·    2×',cells,3)

def heads():
    world=m.world(m.sample('Standing',0))
    for j,angle in enumerate(page.angles,6):
        pic=render3(posed4(world,0),angle,(1560,1704),322,page.head,ss=1)
        pic.save(page.review/f'head_{j:02}.png')
        print(j,flush=True)

def corners():
    cells=[]
    for role,(_,frames) in clips.items():
        key=frames
        g=load_clip(role)[key][index['Spine3']]
        world=m.world(m.sample(role,m.clip_times(role)[key]))
        for lv in range(4):
            posed=posed4(world,lv)
            local=(((v-g[:3,3])@g[:3,:3],n@g[:3,:3],uv,ids,tex) for v,n,uv,ids,tex in posed)
            im=render3(local,0,(300,135),95,(0,-80,1422),ss=2)
            cells.append((f'{role}    /    LOD{lv}    ·    {key}/60 s',im))
    page.board('corners','COLLAR     /     Front view relative to the chest    ·    midpoint of each clip',cells,4)

for step in sys.argv[1:]:
    {'near':near,'far':far,'heads':heads,'corners':corners}[step]()
