"""Pair real game frames by submitted animation phase and compile exact local contact neighbourhoods."""
from revision_common import *
from PIL import Image,ImageDraw,ImageFont
import io,csv,subprocess
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
def frame(file,t):
    b=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','2','-ss',str(t),'-i',str(file),'-frames:v','1','-f','image2pipe','-c:v','png','-threads','1','-'])
    return Image.open(io.BytesIO(b)).convert('RGB')
rows=json.loads((V/'engine-ground.json').read_text());sheet=Image.new('RGB',(1800,12*188),'#22282c');d=ImageDraw.Draw(sheet);data=[]
for i,(rule,tier,clip) in enumerate([(r,t,c) for r in ('standard','maw') for t in 'ABC' for c in ('Walk2','Jog')]):
    for offset,lab in ((0,'Archived parent'),(900,'Revision')):
        d.text((offset+4,i*188+2),f'{rule} / {tier} / {clip}     {lab}     ¼, ½, ¾ cycle',fill='white',font=font)
    for col,label in enumerate(('parent','revision')):
        r=next(k for k in rows if [k['label'],k['rule'],k['tier'],k['clip']]==[label,rule,tier,clip]);folder=ROOT/r['trace']
        raw=list(csv.DictReader((folder/'engine-poses.csv').open()));secs=np.cumsum([float(x['dt']) for x in raw]);ph=np.array([float(x['clip_s'])/(1 if clip=='Walk2' else .68) for x in raw]);good=np.flatnonzero((secs>.4)&(secs<1.6))
        for j,target in enumerate((.25,.5,.75)):
            ix=good[np.argmin(abs((ph[good]-target+.5)%1-.5))];im=frame(folder/'pass.mp4',secs[ix])
            im.thumbnail((300,169),Image.Resampling.LANCZOS);sheet.paste(im,((col*3+j)*300,i*188+18))
            data.append(dict(label=label,tier=tier,rule=rule,clip=clip,requested=target,phase=ph[ix],game_s=secs[ix],actor_x=float(raw[ix]['x'])))
sheet.save(V/'game-phases.jpg',quality=92);save(V/'game-phases.json',data)
spec=[('Attack','attack_melee','claws',.9966667032,65/30),('Hit','hit','claws',.855,26/30),('Jog','run','knees',.1156,.68),('Running','Running','knees',.0417,26/30)]
sheet=Image.new('RGB',(1500,len(spec)*200),'#22282c');d=ImageDraw.Draw(sheet)
for i,(clip,role,view,t,duration) in enumerate(spec):
    for j,off in enumerate((-1/48,0,1/48)):
        frac=np.clip((t+off)/duration,0,1)
        file=ROOT/'review/shots'/f'm178_c_{role}_{view}_{frac:.3f}.png';im=Image.open(file).convert('RGB')
        im.thumbnail((498,173),Image.Resampling.LANCZOS);sheet.paste(im,(500*j,i*200+20))
        d.text((500*j+2,i*200+2),f'{clip}   {frac*duration:.4f} s   parent | revision',font=font,fill='white')
sheet.save(V/'contact-neighbours.jpg',quality=94)
# Fresh native indoor cast and outdoor range images for both candidate generations.
sheet=Image.new('RGB',(1280,5*193),'#22282c');d=ImageDraw.Draw(sheet)
for i,(place,name) in enumerate([('in','standing'),('out','standing'),('charge','palm3'),('combat','combat03'),('combat','combat07')]):
    for j,(label,folder) in enumerate([('Archived parent',V/'parent-game'),('Revision',ROOT/'review/game/after')]):
        im=Image.open(folder/place/(name+'.png')).convert('RGB');w,h=im.size
        im=im.crop((int(.12*w),int(.20*h),int(.90*w),int(.75*h)));im.thumbnail((636,170),Image.Resampling.LANCZOS)
        sheet.paste(im,(j*640+(640-im.width)//2,i*193+20));d.text((j*640+4,i*193+2),f'{label}   {place} / {name}',font=font,fill='white')
sheet.save(V/'matched-game.jpg',quality=93)
