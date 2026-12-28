"""Before beside after, as a film: film_pair.py render <tag> (MODEL chosen by the environment) ... then film_pair.py join <name> <clip> <az> . Camera fixed on the place, the figure walks on the spot."""
import sys
q=sys.argv[1:]; sys.argv=sys.argv[:1]
import numpy as np
if q[0]=='render':
    from grey import *
    tag=q[1]
    for clip,azs in (('Walking',(-90,-45)),('Attack',(-90,-45)),('Hit',(-90,0)),('Running',(-90,180))):
        t,w=g.world(clip); step=4 if clip=='Running' else 1; out=[]
        for i in range(0,len(t),step): x=skin(w,i); out.append(np.concatenate([np.array(draw(x,a,3,(0,1.0,.25 if clip=='Attack' else 0),2.3,400)) for a in azs],1))
        np.save(W/f'film_{tag}_{clip}.npy',np.array(out,'u1'))
else:
    import subprocess
    from pathlib import Path
    from PIL import Image,ImageDraw
    W=Path(__file__).resolve().parents[1]/'work/claude'; OUT=W.parents[1]/'review/claude'/__import__('os').environ.get('STOP','stopC1'); frames=[]
    for clip,loops,slow in (('Walking',3,1),('Walking',1,3),('Running',4,1),('Attack',2,1),('Attack',1,4),('Hit',2,1),('Hit',1,4)):
        a,b=(np.load(W/f'film_{k}_{clip}.npy') for k in ('before','after')); n=len(b)-(clip in ('Walking','Running'))
        for _ in range(loops):
            for i in range(n):
                im=Image.fromarray(np.concatenate([a[min(i,len(a)-1)],b[i]],0)); d=ImageDraw.Draw(im); d.text((8,6),f'BEFORE   {clip}  f{i}'+(f'   1/{slow} speed' if slow>1 else ''),'white'); d.text((8,406),f'NOW   {clip}  f{i}','white'); frames+=[im.tobytes()]*slow
    p=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','800x800','-r','30','-i','-','-vcodec','libx264','-threads','3','-crf','18','-pix_fmt','yuv420p',str(OUT/'motion_before_now.mp4')],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f)
    p.stdin.close(); assert p.wait()==0; print(OUT/'motion_before_now.mp4',len(frames)/30,'s')
