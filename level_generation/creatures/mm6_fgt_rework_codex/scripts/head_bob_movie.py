"""Compose the captured side views at Thug gait rates, with a fixed crown reference in each panel."""
import json
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import ROOT

frames = ROOT/'work/head_bob_frames'
out = ROOT/'review/head_bob'
metrics = json.loads((out/'metrics.json').read_text())
font_file = '/usr/share/fonts/truetype/dejavu/DejaVuSans'
normal = ImageFont.truetype(font_file+'.ttf',17)
bold = ImageFont.truetype(font_file+'-Bold.ttf',19)
size=(960,612)
fps=48
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','960x612',
     '-r',str(fps),'-i','-','-an','-vcodec','libx264','-threads','3','-preset','veryfast','-crf','19',
     '-pix_fmt','yuv420p','-movflags','+faststart',str(out/'walk-run.mp4')]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for gait,title in [('Walking','Standard wander'),('Walking','Standard chase (Walking)'),('Sprint','MAW chase (Sprint)'),('Running','Running (unbound)')]:
    raw=[Image.open(fn).convert('RGB') for fn in sorted(frames.glob(gait+'-*.png'))]
    assert len(raw)>=16 and raw[0].size==(960,520)
    # The uppermost occupied row in the central hair crop excludes the floor, labels and mace.
    levels=[]
    for img in raw:
        pix=np.asarray(img).astype(int)
        ys=[]
        for x in (0,480):
            crop=pix[:240,x+140:x+340]
            bg=pix[0,x+60]
            mask=np.max(abs(crop-bg),axis=2)>20
            rows=np.nonzero(mask.sum(axis=1)>4)[0]
            assert len(rows)
            ys.append(rows[0])
        levels.append(ys)
    refs=np.median(levels,axis=0).astype(int)
    canvas=[]
    rate=metrics['candidate'][gait]['rates']['standard/A/chase' if title.startswith('Standard chase') else 'standard/A/wander' if gait=='Walking' else 'maw/A/chase' if gait=='Sprint' else 'authored']['rate']
    for img in raw:
        base=Image.new('RGB',size,'#172026')
        base.paste(img,(0,62))
        d=ImageDraw.Draw(base)
        d.text((16,8),title,font=bold,fill='#ffffff')
        d.text((16,36),'Installed Thug',font=normal,fill='#cbd9df')
        d.text((496,36),'Highwayman candidate',font=normal,fill='#cbd9df')
        for col,key in enumerate(('installed','candidate')):
            meta=metrics[key][gait]
            xx=col*480
            y=int(refs[col])+62
            for x in range(xx+70,xx+412,13):
                d.line((x,y,min(x+7,xx+412),y),fill='#73cbd4',width=1)
            d.text((xx+16,584),f'Crown travel  {100*meta["crown_m"]:.1f} cm',font=normal,fill='#ffffff')
        d.text((948,10),f'Phase locked    {rate:.2f}× clip rate',anchor='ra',font=normal,fill='#a9ced1')
        canvas.append(base.tobytes())
    for i in range(4*fps):
        phase=(i/fps*rate/meta['duration']) % 1
        proc.stdin.write(canvas[int(phase*len(canvas))])
    if gait=='Sprint': Image.frombytes('RGB',size,canvas[len(canvas)//2]).save(out/'sprint.png')
proc.stdin.close()
if proc.wait(): raise SystemExit('ffmpeg failed')
