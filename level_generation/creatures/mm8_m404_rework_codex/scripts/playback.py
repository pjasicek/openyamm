"""Decode the delivered 24 fps file on its authored time base and produce glanceable phase ribbons from that file."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import subprocess
from collections import defaultdict
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
segs=json.loads((ROOT/'work/movie/segments.json').read_text())
movie=ROOT/'review/motion.mp4'
vf='scale=306:178:force_original_aspect_ratio=decrease,pad=306:178:(ow-iw)/2:(oh-ih)/2,format=rgb24'
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-re','-i',str(movie),'-vf',vf,'-f','rawvideo','-threads','2','pipe:1'],stdout=subprocess.PIPE)
chosen=defaultdict(list)
for row,seg in enumerate(segs):
    for col,t in enumerate(np.linspace(seg['start'],seg['end'],7).astype(int)):chosen[t].append((row,col))
sheet=Image.new('RGB',(7*306,len(segs)*200),'#202a2d');draw=ImageDraw.Draw(sheet)
for i in range(segs[-1]['end']+1):
    raw=proc.stdout.read(306*178*3);assert len(raw)==306*178*3
    for y,x in chosen[i]:
        sheet.paste(Image.frombytes('RGB',(306,178),raw),(x*306,y*200+19))
        g=segs[y];draw.text((x*306+4,y*200+1),f"{g['view']} {g['clip']} {i/24:.2f} s",font=font,fill='white')
assert proc.wait()==0;sheet.save(ROOT/'review/motion-strip.jpg',quality=92)
