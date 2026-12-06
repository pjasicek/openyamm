"""Make readable tier/contact sheets and paired crops from the actual engine tours and three.js captures."""
from common import *
from PIL import Image,ImageDraw,ImageOps,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
out=ROOT/'review'
native=ROOT.parent/'mm8_m404'
actions=json.loads((native/'animations.json').read_text())['animations']['4']['actions']
roles=[('standing','standing',.2,1),('walk','walk',.33,2),('jog','walk',.27,2),('sprint','walk',.42,1),
       ('strike','attack',.718/(38/30),1),('ranged','attack2',.718/(38/30),2),('hit','hit',.46,0),
       ('left_release','death',.16,1),('drop','death',.39,1),('corpse','corpse',.3,0),
       ('head','standing',.2,1),('grip','attack',.718/(38/30),1),('fidget','fidget',.53,1),('feet','walk',.7,1)]
roles.extend((f'lod{i}','standing',.2,1) for i in range(4))
for j,d in enumerate('ABC'):
    im=Image.new('RGB',(1805,len(roles)*342+46),'#20292e');draw=ImageDraw.Draw(im)
    for x,label in [(10,'Native MM8 · '+str(405+j)),(240,'Installed'),(764,'Previous fit'),(1289,'Revised fit')]:draw.text((x,8),label,font=font,fill='white')
    for i,(tag,role,phase,view) in enumerate(roles):
        y=46+i*342;frames=actions[role]['views'][str(view)];ts=np.cumsum([f['duration_ms'] for f in frames])
        fr=frames[min(len(frames)-1,np.searchsorted(ts,phase*ts[-1],side='right'))]
        spr=Image.open(native/'native_variants'/(fr['native_texture']+'_'+str(405+j)+'.png')).convert('RGBA')
        spr=spr.crop(spr.getbbox());mag=min(205/spr.width,257/spr.height)
        spr=spr.resize((round(spr.width*mag),round(spr.height*mag)),Image.Resampling.NEAREST);im.paste(spr,(int((225-spr.width)/2),y+int((296-spr.height)/2)),spr)
        frame=Image.open(out/f'matched/mm8-{d}_{tag}.png').convert('RGB');w,h=frame.size
        original=Image.open(ROOT/f'work/review1_before/review/matched/mm8-{d}_{tag}.png').convert('RGB')
        assert original.size==frame.size
        for k,(source,half) in enumerate(((original,0),(frame,0),(frame,1))):
            tile=source.crop((half*w//2,0,(half+1)*w//2,h));tile.thumbnail((511,310),Image.Resampling.LANCZOS)
            im.paste(tile,(230+525*k+(512-tile.width)//2,y))
        label=tag.replace('_',' ')+'   ·   '+str(round(phase*100))+'%'
        if tag in ('jog','sprint'):label+='   ·   native Walk'
        draw.text((10,y+314),label,font=font,fill='#dce6e6')
    im.save(out/f'tier-{d}.jpg',quality=93)
im=Image.new('RGB',(1440,9*435+45),'#222b32');draw=ImageDraw.Draw(im)
for j,title in enumerate(['Installed','LoMM fit']):draw.text((j*720+15,12),title,font=font,fill='white')
for j,side in enumerate(['before','candidate']):
    for i,(place,capture) in enumerate([('out','standing'),('in','standing'),('out','walking'),('in','attack'),('in','attack2'),('out','sprint'),('in','dead'),('out','lod/lod3'),('out','lod/distance_1550')]):
        q=Image.open(out/f'game/{side}/{place}/{capture}.png');w,h=q.size
        frame=ImageOps.contain(q,(710,395),Image.Resampling.LANCZOS)
        x=j*720;y=45+i*435;im.paste(frame,(x,y));draw.text((x+8,y+398),place+'   '+capture,font=font,fill='#dce6e6')
im.save(out/'game.jpg',quality=92)

native_arr=[]
for place in ('out','in'):
    for side in ('native','before','candidate'):
        native_arr.append((place,side,Image.open(out/f'game/{side}/{place}/standing.png').convert('RGB')))
trip=Image.new('RGB',(1920,784),'#20292e');dd=ImageDraw.Draw(trip)
for i,(place,side,fr) in enumerate(native_arr):
    fr.thumbnail((636,361),Image.Resampling.LANCZOS);x=i%3*640;y=i//3*392
    trip.paste(fr,(x,y+27));dd.text((x+10,y+3),place+'   '+side,font=font,fill='white')
trip.save(out/'native-game.jpg',quality=93)
shadow=Image.new('RGB',(1280,393),'#20292e');dd=ImageDraw.Draw(shadow)
for i,q in enumerate((1,3)):
    fr=Image.open(out/f'game/candidate/out_shadow{q}/standing.png');fr.thumbnail((636,361),Image.Resampling.LANCZOS)
    shadow.paste(fr,(i*640,30));dd.text((i*640+8,6),f'Runtime model shadow quality {q}',font=font,fill='white')
shadow.save(out/'shadow-game.jpg',quality=93)

# These isolates use actual runtime camera pixels and show the blade clear of the fallen hands.
corpses=Image.new('RGB',(1740,660),'#20292e');d=ImageDraw.Draw(corpses)
for j,place in enumerate(('out','in')):
    for i,rank in enumerate((4,5,6)):
        shot=Image.open(out/f'game/candidate/{place}/corpse_{rank}.png').convert('RGB')
        detail=shot.crop((320,390,1250,890));detail.thumbnail((573,300),Image.Resampling.LANCZOS)
        x=i*580;y=j*330;corpses.paste(detail,(x,y+27))
        d.text((x+10,y+3),('New Sorpigal' if place=='out' else "Agar's Laboratory")+' · '+('Soldier','Sergeant','Captain')[i],font=font,fill='white')
corpses.save(out/'correction1/corpse-game.jpg',quality=94)
