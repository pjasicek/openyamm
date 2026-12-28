import numpy as np; from PIL import Image
G='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/claude/stopC2/game/'; L=np.array([.2126,.7152,.0722])
R={'day':{'belly':((768,560,832,610),(768,555,832,605)),'thigh R':((762,650,785,720),(765,650,790,720)),'thigh L':((815,650,838,720),(812,650,835,720)),'shin R':((746,770,768,840),(752,770,772,840)),'chest skin':((783,480,818,510),(785,470,815,500)),'arm':((700,500,730,525),(710,495,735,520)),'face':((785,395,815,408),(785,400,815,412)),'hair B':((788,378,812,388),(788,380,812,392))},
 'dungeon':{'belly':((768,515,832,565),(768,515,832,565)),'thigh R':((762,605,785,680),(765,605,790,680)),'chest skin':((785,435,818,465),(785,430,815,460)),'face':((785,350,815,365),(785,357,815,370))}}
for run in R:
    a,b=[np.asarray(Image.open(G+f'{p}{run}/01-close.png').convert('RGB'),float) for p in ('','sprite_')]
    for n,(p,q) in R[run].items():
        u,v=[i[x[1]:x[3],x[0]:x[2]].reshape(-1,3) for i,x in ((a,p),(b,q))]; print(f'{run:8s}{n:11s} model rgb {u.mean(0).round().astype(int)} luma {(u@L).mean():5.1f} contrast {(u@L).std()/(u@L).mean():.2f} | sprite {v.mean(0).round().astype(int)} {(v@L).mean():5.1f} {(v@L).std()/(v@L).mean():.2f}')
a=[Image.open(G+f'{p}day/01-close.png').convert('RGB').crop((190,340,1420,900)) for p in ('sprite_','')]; im=Image.new('RGB',(1230,1120)); im.paste(a[0],(0,0)); im.paste(a[1],(0,560)); im.save(G+'../day_beside_sprite.png')
a=[Image.open(G+f'{p}dungeon/01-close.png').convert('RGB').crop((190,300,1420,900)) for p in ('sprite_','')]; im=Image.new('RGB',(1230,1200)); im.paste(a[0],(0,0)); im.paste(a[1],(0,600)); im.save(G+'../dungeon_beside_sprite.png')
