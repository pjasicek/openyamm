"""Motion review from the actual evaluated mesh. Rows use the same metre scale."""
import subprocess,json
import numpy as np
from review import Image,ImageDraw,ImageFont,bg,view,w
from poses import *
from review import normals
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
    m,clip,times=sampling(key)
    title,donor=key,roles[key][0]
    last=len(times)-1
    impact={'Attack':42,'Cast':50}.get(key,-1)
    frames=np.rint(np.linspace(0,last,12)).astype(int)
    if impact>=0:frames[np.abs(frames-impact).argmin()]=impact
    assert (np.diff(frames)>0).all()
    # Full installed clip in normalized time, donor synchronized to the cut.
    end=installed.clip_times(title)[-1]
    poses=[[actor(m,clip,times[i]) for i in frames],
           [dict(v=meshes[i],n=None,colors=colors,grey=np.full(len(G),.42)) for i in frames],
           [actor(installed,title,end*i/last) for i in frames]]
    for row in poses:
        for d in row:d['n']=normals(d['v'],d.get('t',T),d.get('g',G))
    a=np.concatenate([d['v'] for row in poses for d in row])
    low,high=a.min(0),a.max(0)
    width,height=108,154
    span=max(high[2]-low[2]+.086,(high[:2]-low[:2]).max()*height/width+.06)
    center=(high+low)*.5
    header,left=60,106
    angles=[0,90,180] if key in ['Standing','Walking','Jog','Dead'] else [0,90]
    canvas=Image.new('RGB',(left+12*width,3*len(angles)*height+header+10*(len(angles)-1)),(25,31,37))
    draw=ImageDraw.Draw(canvas)
    accent=(248,195,112)
    draw.text((18,10),f'{title.upper()}    /    {donor}    ·    {clip}       /       {last/60:.2f} s',font=font(24),fill='white')
    draw.text((12,36),'Astra time',font=font(16),fill=accent)
    for col,f in enumerate(frames):
        draw.text((left+width*col+width/2,44),f'{f/60:.2f}',anchor='mm',font=font(16),fill=accent if f==impact else 'white')
    for j,ang in enumerate(angles):
        for row,label in enumerate([donor,'Astra','Installed']):
            y=header+height*(3*j+row)+j*10
            draw.text((6,y+54),['FRONT','PROFILE','BACK'][j],fill=(148,172,184),font=font(14))
            draw.text((6,y+75),label,fill=accent if row==1 else 'white',font=font(13))
            for col,data in enumerate(poses[row]):
                x=left+width*col
                image=view(ang,center,span,(width,height),aa=2,**data)
                canvas.paste(image,(x,y))
                if frames[col]==impact and row==1:
                    draw.rectangle((x,y,x+width-1,y+height-1),outline=accent,width=2)
            draw.line((left,y,canvas.width,y),fill=(34,39,45))
    canvas.save(folder/(key+'.png'))

def player(v,a=0,d=5.,c=(0,0,.92),span=2.34,size=(640,512),eye=1.6):
    delta=np.array([np.sin(np.radians(a))*d,-np.cos(np.radians(a))*d,eye])-c
    return pose(v,delta,c,span,size,norm(delta),aa=1)

def film(key,meshes):
    width,height=640,512
    frames=[]
    held=None
    for i,mesh in enumerate(meshes):
        a=360*i/len(meshes) if key=='Turntable' else 0
        center=(0,0,.21) if key=='Dead' else (0,0,.90)
        im=held.copy() if held else player(mesh,a,c=center,span=1.91 if key=='Dead' else 2.52)
        if key=='Dead' and held is None:held=im.copy()
        mask=(np.array(im)!=bg).any(2)
        assert not mask[:1].any() and not mask[-1:].any(),(key,i)
        draw=ImageDraw.Draw(im)
        draw.text((16,12),key.upper(),fill='white',font=font(17))
        draw.text((16,37),'5 m    ·    1.6 m eye',fill=(185,195,209),font=font(13))
        draw.text((width-16,16),f'{i/60:.2f} s',anchor='rm',fill='white',font=font(15))
        draw.rectangle((0,height-3,width*i/(len(meshes)-1),height-1),fill=(248,195,112))
        frames.append(im.tobytes())
    path=folder/(key+'.mp4')
    subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-s',f'{width}x{height}',
        '-framerate','60','-i','-','-c:v','libx264','-threads','3','-crf','15','-pix_fmt','yuv420p',
        '-movflags','+faststart',path],input=b''.join(frames),check=True,timeout=90)
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path],timeout=10))['streams'][0]
    assert meta['avg_frame_rate']=='60/1' and int(meta['nb_frames'])==len(meshes)


def details():
    still=readclip('Standing')[0]
    dead=readclip('Dead')[0]
    mosaic([player(dead,a,d,(0,.02,.16),1.48,(474,288)) for d in (3,4,5) for a in (0,123,246)],
           3,'s2b/Dead_views',[f'{d} m    {a}°' for d in (3,4,5) for a in (0,123,246)])
    # Each row follows the fall into the final pose at a different distance.
    fall=readclip('Death')
    mosaic([player(fall[f],a,d,(0,.02,.50),2.02,(474,288)) for d,a in [(3,0),(4,123),(5,246)] for f in [39,49,54]],
           3,'s2b/Death_views',[f'{d} m    {a}°   {f/60:.2f} s' for d,a in [(3,0),(4,123),(5,246)] for f in [39,49,54]])
    mosaic([player(still,a,c=(0,0,.24),span=.61,size=(352,412)) for a in (0,55,90,152)],4,'s2b/boots_5m')
    photos=[]
    labels=[]
    data=np.load(w/'motion.npz')
    for k,f in [('Attack',24),('Attack',42),('Cast',34),('Cast',50)]:
        for i,(l,s,_) in enumerate(hands):
            tile=readclip(k)[f]
            j=data[k+'X'][f]
            c=j[[idx('B_'+l+'_'+joint) for joint in ('UpperArm','Forearm')]].mean(0)
            for a in [s*35,s*117]:
                photos.append(pose(tile,a,c,.577,(382,330),aa=2))
                labels.append(f'{k}   {l}   {f/60:.2f} s')
    mosaic(photos,4,'s2b/arms',labels)
    shots=[]
    for k in roles:
        for a in (0,90,180):
            v=readclip(k)[{'Walking':18,'Jog':25,'Attack':42,'Cast':50,'Fidget':52,'Hit':8,'Death':44}.get(k,0)]
            shots.append(player(v,a,5,(0,0,.8),2.35,(235,218),eye=.02))
    mosaic(shots,9,'s2b/coverage')
    film('Turntable',[still]*180)
if __name__=='__main__':
    import sys
    installed=source('dru1')
    for key in sys.argv[1:] or [*roles,'details']:
        print(key,flush=True)
        if key=='details':details()
        else:
            strip(key,readclip(key),installed)
            film(key,readclip(key)[:-1])
