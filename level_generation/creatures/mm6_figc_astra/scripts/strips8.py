"""Front and weapon-side strips in the same metric studio for the three performances."""
from PIL import Image,ImageFont,ImageDraw
from multiprocessing import get_context
import clay as draw
from fit_check import lab,ts,out,prior,P,np
from capture import clips,donor,sample_time,C
from motion import timekeys
beats={'Attack':[0,19,32,41,46,48,51,54,58,63,72,90]}
def geometry(t,labels):
    draw.tri=t
    _,indices=np.unique(labels,return_inverse=True)
    _,inv=np.unique(t+indices[:,None]*100000,return_inverse=True)
    draw.corners=inv.reshape(t.shape)
    draw.tone=np.array([draw.shades.get(k,.42) for k in labels])
def draw_strip(task):
    k,side=task
    frames=beats[k]
    w,h=356,312
    title=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
    small=ImageFont.truetype('DejaVuSans.ttf',16)
    sheet=Image.new('RGB',(12*(w+3)+13,4*(h+64)+10),(21,26,32))
    pen=ImageDraw.Draw(sheet)
    pen.text((10,11),'MM6    /    Native front    ·    All six source frames in order',font=title,fill='#dce6c2')
    for col,name in enumerate('abcdef'):
        tile=Image.open(P.parent/f'mm6_figc/native/figcat{name}0.png').convert('RGBA')
        x=8+(2*col+1)*(w+3)-tile.width//2
        sheet.paste(tile,(x,39+h-tile.height),tile)
        pen.text((x+tile.width//2,49+h),name.upper(),anchor='mt',font=small,fill='#dce6c2')
    for row,text in enumerate(['MM9 dwarf    /    '+clips[k],'Installed Stage 7    /    '+k,'Stage 8    /    '+k]):
        y=5+(row+1)*(h+64)
        color=['#a2cedb','#c1c6ce','#f4c27b'][row]
        pen.text((10,y+6),text+'    ·    '+side.capitalize(),font=title,fill=color)
        if row:
            a=np.load((prior if row==1 else out)/f'{k}_skin.npy',mmap_mode='r')
            geometry(ts,lab)
        for col,i in enumerate(frames):
            t=timekeys(k)[i]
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
            mid=(0,-.32 if k=='Attack' else -.08,1.16 if k=='Attack' else 1.03)
            tile,project=draw.render(v,az,w,h,mid,2.83 if k=='Attack' else 2.5,eye=1.65,distance=6)
            uv=project(v)[:,:2]
            assert uv.min()>0 and (uv<[w,h]).all(), (task,row,col,uv.min(0),uv.max(0))
            x=8+col*(w+3)
            sheet.paste(tile,(x,y+34))
            pen.text((x+5,y+h+37),f'{t:.3f} s',font=small,fill=color)
    sheet.save(P/f'review/s8/{k.lower()}_{side}.png')
if __name__=='__main__':
    with get_context('fork').Pool(3) as pool:
        pool.map(draw_strip,[(k,s) for k in beats for s in ('front','side')])
