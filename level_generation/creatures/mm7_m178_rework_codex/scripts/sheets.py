from common import *
from PIL import Image,ImageDraw,ImageFont
import subprocess
rev=ROOT/'review'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def sheet(out,rows):
    w=1152;h=240;im=Image.new('RGB',(w,h*len(rows)),'#20272d');d=ImageDraw.Draw(im)
    for i,(tag,files) in enumerate(rows):
        cw=w//len(files)
        for j,f in enumerate(files):
            a=Image.open(f).convert('RGB');a.thumbnail((cw-4,h-29),Image.Resampling.LANCZOS)
            im.paste(a,(j*cw+(cw-a.width)//2,i*h+23));d.text((j*cw+7,i*h+1),tag if len(files)==1 else f'{tag} · '+('installed','candidate')[j],font=font,fill='white')
    im.save(rev/out,quality=91)
rows=[]
for place in ('out','in'):
    for clip in ('standing','walk2','jog','attack','hit','death','dead'):
        rows.append((('Emerald Island' if place=='out' else 'Temple')+' / '+clip,[rev/'game'/s/place/(clip+'.png') for s in ('before','after')]))
sheet('game.jpg',rows)
files=sorted((rev/'shots').glob('*.png'))
def evidence(prefix):return next(f for f in files if f.name.startswith(prefix))
sheet('details.jpg',[(k,[evidence(s)]) for k,s in [('Worker face','m178_a_standing_head'),('Warrior knees','m178_b_walking_knees'),('Captain striking claw at 0.886 s','m178_c_attack_melee_claws_0.409'),('Worker tail','m178_a_standing_tail'),('Captain corpse','m178_c_dying_side'),('Right claw and leading foot · 0.997 s','m178_c_attack_melee_claws_0.460')]])
# Equal projected sizes for both sides. Trim the canvas's two caption bands before isolating silhouettes.
source=Image.new('RGB',(1550,3*485),'#24292c');d=ImageDraw.Draw(source)
for j,tier in enumerate('abc'):
    for s in range(2):
        x=s*775
        for off,px,lod in [(0,450,0),(440,180,1),(650,72,2)]:
            name=f'm178_{tier}_standing_three-quarter_0.100'+(f'_lod{lod}' if lod else '')+'.png'
            shot=Image.open(rev/'shots'/name).convert('RGB')
            half=shot.crop((shot.width*s//2+2,38,shot.width*(s+1)//2-2,shot.height-36))
            a=np.asarray(half).astype(int);chroma=a.max(2)-a.min(2)
            # The grey grid has small channel differences. The skin, armour, eyes and ivory are colored.
            v=np.where(((a[:,:,0]-a[:,:,2]>11)|(a[:,:,1]-a[:,:,2]>7))&(chroma>13))
            if len(v[0]):half=half.crop((v[1].min(),v[0].min(),v[1].max()+1,v[0].max()+1))
            pic=half.resize((round(half.width*px/half.height),px),Image.Resampling.LANCZOS)
            source.paste(pic,(x+off,j*485+470-px))
        d.text((x+4,j*485+2),('Worker','Warrior','Captain')[j]+' · '+('archived parent','revision')[s],font=font,fill='white')
source.save(rev/'sizes.jpg',quality=91)
sheet('fire.jpg',[(name,[rev/'game'/s/'combat'/f'combat{n:02}.png' for s in ('before','after')]) for name,n in [('Emerald Island · spell/glow',3),('Emerald Island · strike arc',5),('Emerald Island · ranged fire',7),('Emerald Island · release',9)]])
sheet('palms.jpg',[(f'Right-hand charge · {tm:.3f} clip seconds',[rev/'game'/s/'charge'/f'palm{n}.png' for s in ('before','after')]) for n,tm in enumerate((.35,.49,.63,.77,.886,1.02,1.18))])
parts=[]
for clip in ('Walk2','Jog','Attack'):
    f=rev/'playback'/(clip+'-1.webm');out=ROOT/'work'/(clip+'-video.mp4')
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f,'-vf','fps=30,scale=960:-2,setsar=1','-an','-c:v','libx264','-threads','2','-pix_fmt','yuv420p',out],check=True)
    parts.append("file '"+str(out)+"'")
lst=ROOT/'work/movie-list.txt';lst.write_text('\n'.join(parts)+'\n')
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',lst,'-c','copy','-movflags','+faststart',rev/'motion.mp4'],check=True)

# All three actual actors in one repeatable, forced engine LOD view.
c=Image.new('RGB',(960,296),'#303438');d=ImageDraw.Draw(c)
for i in range(4):
    for n,side in enumerate(('before','after')):
        im=Image.open(rev/'game'/side/'out'/f'lod{i}.png');w,h=im.size
        im=im.crop((int(w*.11),int(h*.25),int(w*.90),int(h*.80)));im.thumbnail((235,125))
        c.paste(im,(240*i,148*n+16));d.text((240*i+3,148*n+1),f'{side} · engine LOD{i}',fill='white')
c.save(rev/'engine-lods.jpg',quality=92)
