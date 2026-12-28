"""Front/side films and review sheets drawn directly from the GLB pair."""
from play import *
from PIL import Image,ImageDraw,ImageFont
import sys
BG=(43,47,54)
def pic(im):
    return Image.fromarray((np.clip(im,0,1)*255).astype('uint8'))
def font(h):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',h)
def board(path,title,items,cols):
    w,h=items[0][1].size
    gap=4; cap=24
    width=(w+gap)*cols
    out=Image.new('RGB',(width,46+(h+cap+gap)*((len(items)+cols-1)//cols)),(25,28,34))
    pen=ImageDraw.Draw(out)
    pen.text((10,7),title,font=font(20),fill=(234,194,127))
    for k,(label,image) in enumerate(items):
        x=k%cols*(w+gap); y=45+k//cols*(h+cap+gap)
        out.paste(image,(x,y))
        pen.text((x+5,y+h+1),label,font=font(14),fill=(214,215,217))
    out.save(A/(path+'.jpg'),quality=94,subsampling=0)
def native(i):
    img=Image.open(P.parent/f'mm6_mer1/native/mer1sta{i}.png').convert('RGBA')
    arr=np.array(img)
    mask=(arr[:,:,3]>0)&~((arr[:,:,0]<10)&(arr[:,:,1]>210)&(arr[:,:,2]>210))
    rgb=(arr[:,:,:3]/255.)**(1/1.35)
    rgb[~mask]=np.array(BG)/255.
    bb=Image.fromarray(mask).getbbox()
    return pic(rgb).crop(bb),Image.fromarray(mask).crop(bb)
def fit(image,size,margin,method=Image.Resampling.LANCZOS):
    out=Image.new(image.mode,size,BG if image.mode=='RGB' else 0)
    h=size[1]-2*margin
    w=round(h*image.width/image.height)
    img=image.resize((w,h),method)
    out.paste(img,((size[0]-w)//2,margin))
    return out
def compare():
    m=matrices('Standing')[0]
    w=scene(m)
    items=[]; small=[]
    stats=[]
    for i,angle in enumerate([0,-45,-90,-135,180]):
        image,mask=native(i)
        rgb,idx,_,_=draw(w,angle,res=980,buffers=True,at=(0,0,.87),size=1.84)
        model=Image.fromarray(idx>=0)
        box=model.getbbox()
        cells=[];masks=[]
        for im,ma,label,method in [(image,mask,'MM6',Image.Resampling.NEAREST),
                                   (pic(rgb).crop(box),model.crop(box),'GLB',Image.Resampling.LANCZOS)]:
            items.append((f'{label}   {abs(angle)}°',fit(im,(338,601),13,method)))
            masks.append(np.asarray(fit(ma,(338,601),13,Image.Resampling.NEAREST)))
            for h in (96,200):
                sm=fit(im,(121,h),0,method)
                cells.append(sm)
            panel=Image.new('RGB',(121,312),BG)
            for sm,y in zip(cells[-2:],[0,105]):panel.paste(sm,(0,y))
            small.append((f'{label}  {abs(angle)}°',panel))
        a,b=masks
        widths=lambda m:np.ptp(np.where(m[151])[0])/575
        stats.append([angle,(a&b).sum()/(a|b).sum(),widths(a),widths(b)])
    board('compare','MM6 merchant    /    575 px crown to sole    /    orthographic    /    shared wool ramp   /   merchant A',items,10)
    board('scale','Play size    /    96 and 200 px',small,10)
    np.savetxt(A/'profile.tsv',stats,delimiter='\t',header='angle\tIoU\tnative_width_24%\tmodel_width_24%',fmt='%.4f')
    items=[]
    for a in [0,-40,-90,180,90,40]:
        im=draw(w,a,res=488,ss=2,at=(0,-.031,1.574),size=.416,persp=1)
        items.append((f'{a}°',pic(im)))
    board('head','Head    /    direct light    /    1 m',items,3)
    items=[]
    for side in ('R_','L_'):
        for az in (0,-73 if side=='R_' else 73,180):
            at=joint(m,side+'Hand')*.001+[0,-.016,-.081]
            items.append((f'{side[0]}    relaxed    {az}°',pic(draw(w,az,res=385,ss=2,at=at,size=.268))))
    m=matrices('Attack')[23];w=scene(m)
    h=m[ids.index('B_R_Hand')]
    local=(w-h[:3,3])@h[:3,:3]
    for az,el in [(-90,0),(90,-11),(43,26)]:
        items.append((f'R    frame 23    {az}°',pic(draw(local,az,res=385,ss=2,el=el,at=(.028,0,-.074),size=.246))))
    board('hands','Hands    /    open, then impact in wrist coordinates',items,3)
def film(role):
    M=matrices(role)
    items=[]
    for start in range(0,len(M),8):
        row=[]
        for i,m in enumerate(M[start:start+8],start):
            w=scene(m)
            z=2.24 if role in ('Attack','Death','Dead') else 1.94
            center=-.31 if role in ('Death','Dead') else -.13 if role=='Attack' else -.03
            row.append([(f'{i:02}   {i/30:.2f} s',pic(draw(w,az,res=332,at=(0,center,.876),size=z))) for az in [0,-90]])
        for side in [0,1]:
            items.extend([cell[side] for cell in row]+[('',Image.new('RGB',(332,332),(25,28,34)))]*(8-len(row)))
    board(role,f'{role}    /    30 fps    /    front and right profile    /    all exported frames',items,8)
if __name__=='__main__':
    for job in sys.argv[1:] or ['compare']+roles:
        if job=='compare':compare()
        else:film(job)
