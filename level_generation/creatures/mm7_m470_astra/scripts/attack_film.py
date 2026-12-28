"""attack_old_new.mp4: Astra's drawn swing beside the donor blow; player's eye, three-quarter, side; first at normal speed twice, then at one fifth. attack_strip.png: the blow frame by frame."""
from claw_audition import *
import subprocess
CAM=(('eye',lambda x:pic(x,0,0,(0,1.2,.3),1.9,360,2.15)),('3/4',lambda x:pic(x,-50,8,(0,1.0,.3),2.2,360)),('side',lambda x:pic(x,-90,2,(0,1.0,.35),2.3,360)))
frames=[]; both=[]
for n,name in (('before',''),('after','lich')):
    R,pos,t=motion.make('Attack',name); both.append([[fn(pose_all(R,pos,i)) for _,fn in CAM] for i in range(len(t))])
for i in range(len(t)):
    im=Image.new('RGB',(1080,720)); d=ImageDraw.Draw(im)
    for r in (0,1):
        for c in range(3): im.paste(both[r][i][c],(360*c,360*r))
        d.text((6,360*r+4),('BEFORE' if r==0 else 'AFTER')+f'  f{i}  {t[i]:.2f} s'+('   HIT' if i==19 else ''),'white')
    frames.append(im)
p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x720','-r','30','-i','-','-vcodec','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p',str(OUT/'attack_old_new.mp4')],stdin=subprocess.PIPE)
for i in list(range(44))*2+[i for i in range(44) for _ in range(5)]: p.stdin.write(frames[i].tobytes())
p.stdin.close(); assert p.wait()==0
fr=[11,13,15,16,17,18,19,20,22,23,24,25]
board('attack_strip',[(both[r][i][c].resize((240,240)),f'{"BEFORE" if r==0 else "AFTER"} f{i}{" HIT" if i==19 else ""}') for c in (0,1,2) for r in (0,1) for i in fr],len(fr))
