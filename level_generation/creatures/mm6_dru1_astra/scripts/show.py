"""Motion review from the actual evaluated mesh. Rows use the same metre scale."""
import subprocess,json
import numpy as np
from review import Image,ImageDraw,ImageFont,bg,view,w
from audition import takes,timings,source,folder
from PIL import ImageFilter
def actor(m,clip,t):
    world=m.world(m.sample(clip,t))
    vs,ts=[],[]
    count=0
    for v,t in m.skinned_positions(world):
        vs.append(v[:,[0,2,1]]*[1,-1,1])
        ts.append(t+count)
        count+=len(v)
    t=np.concatenate(ts)
    return dict(v=np.concatenate(vs),t=t,g=np.zeros(len(t)),n=None,grey=np.full(len(t),.4))

def font(size):return ImageFont.truetype('DejaVuSans.ttf',size)
def strip(key,meshes,installed):
    m,clip,times=timings(key)
    title,donor=key.split('_')
    last=len(times)-1
    impact=takes[key][2]
    frames=np.rint(np.linspace(0,last,12)).astype(int)
    frames[np.abs(frames-impact).argmin()]=impact
    assert (np.diff(frames)>0).all()
    # Full installed clip in normalized time, donor synchronized to the cut.
    end=installed.clip_times(title)[-1]
    poses=[[actor(m,clip,times[i]) for i in frames],
           [dict(v=meshes[i],n=None) for i in frames],
           [actor(installed,title,end*i/last) for i in frames]]
    a=np.concatenate([d['v'] for row in poses for d in row])
    low,high=a.min(0),a.max(0)
    width,height=190,230
    span=max(high[2]-low[2]+.086,(high[:2]-low[:2]).max()*height/width+.06)
    center=(high+low)*.5
    header,left=74,164
    canvas=Image.new('RGB',(left+12*width,6*height+header+10),(25,31,37))
    draw=ImageDraw.Draw(canvas)
    accent=(248,195,112)
    draw.text((18,10),f'{title.upper()}    /    {donor}    ·    {clip}       /       release {impact}/30 s     ·     {last/30:.2f} s',font=font(24),fill='white')
    draw.text((18,46),'Astra time',font=font(16),fill=accent)
    for col,f in enumerate(frames):
        draw.text((left+width*col+width/2,54),f'{f/30:.2f}',anchor='mm',font=font(16),fill=accent if f==impact else 'white')
    for j,ang in enumerate([0,90]):
        for row,label in enumerate([donor,'Astra','Installed']):
            y=header+height*(3*j+row)+j*10
            draw.text((14,y+88),'FRONT' if not j else 'PROFILE',fill=(148,172,184),font=font(14))
            draw.text((14,y+110),label,fill=accent if row==1 else 'white',font=font(19))
            for col,data in enumerate(poses[row]):
                x=left+width*col
                image=view(ang,center,span,(width,height),aa=2,**data)
                canvas.paste(image,(x,y))
                if frames[col]==impact and row==1:
                    draw.rectangle((x,y,x+width-1,y+height-1),outline=accent,width=2)
            draw.line((left,y,canvas.width,y),fill=(34,39,45))
    canvas.save(folder/(key+'.png'))

def film(key,meshes):
    # 176 game units at 110.4 units/m, 5 m horizontal distance, slight downward pitch.
    eye=176/110.4
    c=np.array([0,0,1.005])
    delta=np.array([0,-5,eye])-c
    distance=np.linalg.norm(delta)
    width,height=960,720
    frames=[]
    for i,mesh in enumerate(meshes):
        im=view(delta,c,2.38,(width,height),v=mesh,dist=distance,n=None,aa=1)
        px=np.array(im)
        mask=(px!=bg).any(2)
        assert not mask[:2].any() and not mask[-2:].any()
        base=Image.new('RGB',im.size,bg)
        shade=Image.new('L',im.size,0)
        draw=ImageDraw.Draw(shade)
        for cx in [449,512]:
            draw.ellipse((cx-48,652,cx+48,674),fill=134)
        base.paste((13,16,19),(0,0,width,height),shade.filter(ImageFilter.GaussianBlur(10)))
        base.paste(im,mask=Image.fromarray(mask))
        draw=ImageDraw.Draw(base)
        title,name=key.split('_')
        draw.text((26,22),title.upper()+'   /   '+name,fill='white',font=font(21))
        draw.text((26,54),'5 m      30 fps      1×',fill=(185,195,209),font=font(16))
        draw.text((width-28,32),f'{i/30:.2f} s',anchor='rm',fill='white',font=font(18))
        draw.rectangle((0,height-5,width*i/(len(meshes)-1),height-1),fill=(248,195,112))
        frames.append(base.tobytes())
    path=folder/(key+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-s',f'{width}x{height}',
        '-framerate','30','-i','-','-c:v','libx264','-threads','3','-crf','15','-pix_fmt','yuv420p',
        '-movflags','+faststart',path],input=b''.join(frames),check=True,timeout=90)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path],timeout=10))['streams'][0]
    assert meta['avg_frame_rate']=='30/1' and int(meta['nb_frames'])==len(meshes)

if __name__=='__main__':
    installed=source('dru1')
    for key in takes:
        v=np.load(w/(key+'.npz'))['v']
        strip(key,v,installed)
        film(key,v)
        print(key,flush=True)
