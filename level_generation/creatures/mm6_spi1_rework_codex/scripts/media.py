from common import *
from PIL import Image,ImageOps,ImageDraw,ImageFont
import subprocess
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
def plate(rows,path,w,h):
    out=Image.new('RGB',(w*len(rows[0]),(h+26)*len(rows)),(37,39,42));d=ImageDraw.Draw(out)
    for y,row in enumerate(rows):
        for x,(f,label) in enumerate(row):
            im=Image.open(f).convert('RGB');im.thumbnail((w,h))
            out.paste(im,(x*w+(w-im.width)//2,y*(h+26)));d.text((x*w+8,y*(h+26)+h+2),label,font=font,fill='white')
    out.save(path,quality=91)
game=P/'review/game'
for name in ['wander','chase']:
    args=['ffmpeg','-hide_banner','-loglevel','error','-y']
    for side in ['before','after']:args+=['-i',str(game/side/(name+'.mp4'))]
    graph="[0:v]scale=640:360,drawtext=text='Approved':fontsize=19:fontcolor=white:box=1:boxcolor=black@0.6:x=10:y=10[a];[1:v]scale=640:360,drawtext=text='Pilot':fontsize=19:fontcolor=white:box=1:boxcolor=black@0.6:x=10:y=10[b];[a][b]hstack=shortest=1"
    subprocess.run(args+['-filter_complex_threads','2','-filter_complex',graph,'-c:v','libx264','-threads','2','-crf','19','-pix_fmt','yuv420p',str(game/(name+'.mp4'))],check=True)
(game/'segments.txt').write_text("file 'wander.mp4'\nfile 'chase.mp4'\n")
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(game/'segments.txt'),'-c','copy','-movflags','+faststart',str(game/'comparison.mp4')],check=True)
plate([[(game/side/(role+'.png'),side+' · '+role) for side in ['before','after']] for role in ['standing','attack','wander','chase','dead']],game/'temple.jpg',540,304)
shots=P/'review/shots'
plate([[(next(shots.glob(f'spi1_{s}_{role}_{view}_*.png')),title+' · '+role) for role,view in [('standing','three-quarter'),('walking','three-quarter'),('attack_melee','three-quarter'),('hit','three-quarter')]] for s,title in [('a','Spider'),('b','Giant Spider'),('c','Huge Spider')]],P/'review/matched.jpg',420,220)
rows=json.loads((P/'review/switches.json').read_text())
plate([[(P/'review/switches'/r['image'],f"{r['tier']} · L{r['level']-1}/L{r['level']} · {r['projected_px']} px") for r in sorted([a for a in rows if a.get('tier')==tier and a.get('view')=='quarter' and a['version']=='after' and a['clip']=='Attack' and a['phase_s']==.442 and a['transition']=='down'],key=lambda x:x['level'])] for tier in 'ABC'],P/'review/switch-pairs.jpg',360,190)
for side in ('before','after'):
    hi=game/side/'sun-shadow-3';lo=game/side/'sun-shadow-1'
    if (hi/'auto.png').exists() and (lo/'auto.png').exists():
        plate([[(lo/'auto.png','Low shadow quality'),(hi/'auto.png','High shadow quality')]] +
              [[(hi/f'px{px}_lod{level}.png',f'{px} px · L{level}'),
                (hi/f'px{px}_lod{level+1}.png',f'{px} px · L{level+1}')] for px,level in [(450,0),(180,1),(72,2)]],
              game/side/'game-switches.jpg',640,360)
