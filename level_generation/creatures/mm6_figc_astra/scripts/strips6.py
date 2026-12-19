"""Front and weapon-side strips in the same metric studio for the three performances."""
from PIL import Image,ImageFont,ImageDraw
from multiprocessing import get_context
import clay as draw
from fit_check import lab,ts,out,prior,P,np
from capture import clips,donor,sample_time,C
beats=dict(Attack=[0,19,32,41,46,49,51,53,56,63,74,90],Hit=[0,3,5,8,10,12,15,17,20,23,26,30],
           Death=[0,13,20,26,30,34,39,44,51,60,82,218])
def geometry(t,labels):
    draw.tri=t
    _,indices=np.unique(labels,return_inverse=True)
    _,inv=np.unique(t+indices[:,None]*100000,return_inverse=True)
    draw.corners=inv.reshape(t.shape)
    draw.tone=np.array([draw.shades.get(k,.42) for k in labels])
def draw_strip(task):
    k,side=task
    D=k=='Death'
    frames=beats[k]
    w,h=(424 if D and side=='side' else 312 if D else 356),312
    title=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
    small=ImageFont.truetype('DejaVuSans.ttf',16)
    sheet=Image.new('RGB',(12*(w+3)+13,3*(h+64)+10),(21,26,32))
    pen=ImageDraw.Draw(sheet)
    for row,text in enumerate(['Clan soldier    /    '+clips[k],'Stage 5b    /    '+k,'Stage 6    /    '+k]):
        y=5+row*(h+64)
        color=['#a2cedb','#c1c6ce','#f4c27b'][row]
        pen.text((10,y+6),text+'    ·    '+side.capitalize(),font=title,fill=color)
        if row:
            a=np.load((prior if row==1 else out)/f'{k}_skin.npy',mmap_mode='r')
            geometry(ts,lab)
        for col,i in enumerate(frames):
            t=i/60
            if row:v=a[i]/1000
            else:
                t=sample_time(k,t)
                pose=donor.skinned_positions(donor.world(donor.sample(clips[k],t)))
                v=np.vstack([q for q,f in pose])@C.T
                if not col:
                    offsets=np.cumsum([0]+[len(q) for q,f in pose])
                    tri=np.vstack([f.astype(int)+j for j,(q,f) in zip(offsets,pose)])
                    geometry(tri,np.repeat('Clay',len(tri)))
            az=0 if side=='front' else -90
            mid=(0,(.35 if side=='side' else .04) if D else -.32 if k=='Attack' else -.08,.94 if D else 1.16)
            tile,project=draw.render(v,az,w,h,mid,3.44 if D else 2.83,eye=2.8 if D else 1.65,distance=9 if D else 6)
            uv=project(v)[:,:2]
            assert uv.min()>0 and (uv<[w,h]).all(), (task,row,col,uv.min(0),uv.max(0))
            x=8+col*(w+3)
            sheet.paste(tile,(x,y+34))
            pen.text((x+5,y+h+37),f'{t:.3f} s',font=small,fill=color)
    sheet.save(P/f'review/s6/{k.lower()}_{side}.png')
if __name__=='__main__':
    with get_context('fork').Pool(3) as pool:
        pool.map(draw_strip,[(k,s) for k in beats for s in ('front','side')])
