"""One phase-locked walk, then independent native playback at Standard/MAW wander and flight speed."""
from PIL import Image,ImageDraw,ImageFont
from common import *
import subprocess,yaml,json
dest=P/'review/motion';dest.mkdir(exist_ok=True)
fnt=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
rows=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
scale=rows[0]['scale']
def tiles(d,which):
    arr=[]
    for i in range(48):
        with Image.open(P/f'work/{d}/{i:02}.png') as src:
            im=src.convert('RGB');w,h=im.size
            box=(which*w//2+2,0,(which+1)*w//2-2,h)
            t=im.crop(box);t.thumbnail((354,490),Image.Resampling.LANCZOS);arr.append(t)
    return arr
def frame(groups,indices,labels):
    width=360;out=Image.new('RGB',(width*len(groups),525),'#33383d');d=ImageDraw.Draw(out)
    for k,(g,idx,n) in enumerate(zip(groups,indices,labels)):
        im=g[idx%48];out.paste(im,(k*width+(width-im.width)//2,29+(490-im.height)//2));d.text((k*width+10,5),n,font=fnt)
    return out
def video(name,count,fps,make):
    sample=make(0)
    args=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{sample.width}x{sample.height}','-r',f'{fps:.8f}','-i','-','-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-threads','3','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(dest/name)]
    with subprocess.Popen(args,stdin=subprocess.PIPE) as proc:
        for i in range(count):proc.stdin.write(make(i).tobytes())
        proc.stdin.close()
        if proc.wait():raise ValueError(name)
for role in ('walk','jog'):
    walk=role=='walk';speed=(140 if walk else 280)/scale
    old_t=(1.89 if walk else 2.0639)/speed
    new_t=rows[0]['animation']['stride_length' if walk else 'run_stride_length']/speed
    donor_t=max(Model(Glb(DONOR)).clip_times('walk3' if walk else 'run'))
    old=tiles('cycle-'+role,0);new=tiles('cycle-'+role,1);donor=tiles('cycle-donor-'+role,0)
    labels=['Installed MM7','Mirrored MM9 donor','Staged MM7']
    if walk:
        measured=json.loads((P/'review/gates/dense.json').read_text())
        delta=np.array([measured['old']['Walking']['feet'][s]['stance_phase_center']-measured['candidate']['Walking']['feet'][s]['stance_phase_center'] for s in 'LR'])
        shift=round(48*np.angle(np.mean(np.exp(2j*np.pi*delta)))/(2*np.pi))%48
        (dest/'walk-clock.json').write_text(json.dumps(dict(old_phase_offset_48=shift,frames_per_cycle=48,seconds_per_cycle=new_t,cycles=4),indent=2))
        def locked(i):return frame([old,new],[i+shift,i],['Installed MM7 · matched phase','Staged MM7 · normal walking speed'])
        video('walk-phase-locked.mp4',192,48/new_t,locked)
        strip=Image.new('RGB',(4*405,2*309),'#34383d')
        for k in range(8):
            im=locked(k*6);im.thumbnail((405,285));x=k%4*405;y=k//4*309;strip.paste(im,(x,y+21))
            ImageDraw.Draw(strip).text((x+10,y+2),f'{k}/8   {k*new_t/8:.3f} s',font=fnt)
        strip.save(dest/'walk-eighths.jpg',quality=94)
    # Each control runs at its own clock. Native donor speed is one authored cycle per donor clip.
    groups=[old,donor,new];periods=[old_t,donor_t,new_t]
    video(role+'-real-speeds.mp4',240,48,lambda i:frame(groups,[round(i/t)%48 for t in periods],labels))
