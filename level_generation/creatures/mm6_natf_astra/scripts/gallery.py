"""Paired crops from HUD-free game captures. No relighting. Coordinates refer to 1600 x 900."""
from review import fill,pair,sprite_head,board,Image,P
from PIL import ImageStat
D=P/'review/stop_b'
W=P/'work/film'
def raw(name):
    pic=Image.open(W/(name+'.png')).convert('RGB')
    assert pic.size==(1600,900)
    return pic
def crop(name,box):
    return raw(name).crop(box)
def sheet(name,pics,cols,labels):
    assert len(pics)==len(labels) and all(im.size==pics[0].size for im in pics)
    board(pics,cols,D/f'game_{name}.png',labels)
def align(name,x,top,base,h,w,pad,below):
    k=(base-top)/h
    box=x-w*k/2,top-pad*k,x+w*k/2,base+below*k
    return raw(name).resize((w,h+pad+below),Image.Resampling.LANCZOS,box=box)
tiers=[]
tags=[]
for i in range(3):
    for version,role in [('old','Installed'),('new','Astra')]:
        base=770 if version=='new' else [775,775,774][i]
        tiers.append(align(f'0{i+1}-{version}_{604+i}',800,[197,197,195][i],base,540,500,18,18))
        tags.append(f'{role}    {604+i}')
    s=Image.open(P.parent/f'mm6_natf/native_variants/natfsta0_{795+i}.png').convert('RGBA')
    s=s.crop(s.getbbox())
    tiers.append(fill(s.resize((round(s.width*540/s.height),540),Image.Resampling.NEAREST),576,500))
    tags.append(f'natfsta0    {795+i}')
    a=[(806,225,582),(804,231,574),(806,223,532)][i]
    b=[(805,228,634),(823,236,615),(830,218,565)][i]
    below=190 if i==2 else 120
    face=[align(f'0{4+i}-{v}_face{i}',*c,700,940,30,below) for v,c in [('old',a),('new',b)]]
    sheet(f'face{i}',face+[fill(sprite_head(i,700),730+below,940)],3,['Installed 605','Astra 605',f'natfsta{i}'])
sheet('tiers',tiers,3,tags)
crop('07-new_family',(170,130,1456,825)).save(D/'game_family.png')
male=crop('08-new_male',(494,180,1106,810))
soldier=Image.open(P.parent/'mm7_m406_astra/review/final/tiers_ingame_2x.png').crop((0,0,680,700)).resize(male.size,Image.Resampling.LANCZOS)
sheet('materials',[crop('02-new_605',(494,180,1106,810)),male,soldier],3,['605','617','mm7_m406    reference crop from a different scene'])
with (D/'skin.txt').open('w') as f:
    for name,file,box in [('forehead under band','04-new_face0',(792,448,817,452)),('lit cheek','04-new_face0',(715,502,746,540)),('male forehead','08-new_male',(786,224,798,238))]:
        print(name,file,box,ImageStat.Stat(crop(file,box)).median,file=f)
crops=[crop(f'0{i+1}-shade_{i}',(484,264,1144,900)) for i in range(3)]
crops.append(crop('01-dusk_shade',(484,264,1144,900)))
sheet('gold',crops,2,['Day','Side','Back','Before sunrise'])
for kind in ['day','dark']:
    def frame(name,x,top):
        return crop(name,(x,top,x+650,top+730))
    fight=[frame(f'0{i}-{kind}_{name}',x,y) for i,name,x,y in [(1,'raise_arm',445,138),(2,'slash',460,124),(3,'cast',465,121),(4,'hit',470,155),(7,'walk',451,156),(8,'run',451,156)]]
    sheet(kind,fight,3,['Attack 0.400','Attack ~0.533  (hit 0.543)','Cast ~0.433  (release 0.430)','Hit ~0.233','Walk2 ~0.200','Sprint ~0.430'])
    sheet(kind+'_fall',[frame(file,394,148) for file in ['01-fall_'+kind+'_early','05-'+kind+'_fall','06-'+kind+'_corpse']],3,['Death 0.500','Death 0.800','Dead'])
for i in [2,3]:
    pics=[]
    for version in ['old','new']:
        a=crop(f'01-{version}{i}_range',(415,325,1185,595))
        b=crop(f'02-{version}{i}_detail',(135,204,1540,750))
        pics.append(pair(fill(a,546,770),b))
    sheet(f'lod{i}',pics,1,[f'{name}   LOD{i}    606 / 605 / 604    range and forced close' for name in ['Installed','Astra']])
