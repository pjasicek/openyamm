"""Front-side key and sky fill, sampled after the runtime ramp lookup."""
from swatches import *
def layers(source=None):
    if source is None:
        config()
        source=maps
    cfg=json.loads((source/'ramps.json').read_text())
    def img(part,kind):
        return np.array(Image.open(source/f'{part}_{kind}.png'))
    return [(img(part,'basecolor'),img(part,'mask'),mat['ramps']) for part,mat in zip(('body','head'),cfg['materials'])]
def preview():
    for part,(rgb,mask,ramps) in zip(('body','head'),images):
        aa=np.empty_like(rgb)
        for start in range(0,len(rgb),128):
            row=slice(start,start+128)
            value=apply(rgb[row]/255,mask[row]/255,ramps[looks[0]])
            aa[row]=(value*255+.5).clip(0,255)
        Image.fromarray(aa).save(work/f'{part}_aa.png')


def standing():
    m=np.load(work/'motion.npz')
    pose=np.load(work/'Standing_actual.npy',mmap_mode='r')[0]
    normals=np.einsum('tijk,tik->tij',np.einsum('ij,jkl->ikl',m['weights'],m['StandingR'][0])[tri],data['normals'])
    return (pose,tri,unit(normals),mesh[3],mesh[4])

def tiers():
    pose=standing()
    source=Image.open(folder/'inputs/native_tiers.png').convert('RGB')
    cards=[]
    assert source.size==(6972,2364)
    for j,look in enumerate(looks):
        x=j%3*2324
        y=j//3*788
        page=Image.new('RGB',(3*2*169,365),(51,59,68))
        for i,(angle,cx) in enumerate([(0,385),(89,1140),(180,1930)]):
            native=source.crop((x+cx-143,y+181,x+cx+143,y+788))
            page.paste(native.resize((169,359),Image.Resampling.NEAREST),(i*338,6))
            frame=render(pose,images,angle,[0,0,862],1790,169,365,look,ss=3)
            page.paste(frame,(i*338+169,0))
        cards.append((f'{look}    /    ACT {363+j}       front · left · back      /      native and painted',page))
    grid('looks_body',3,cards)

def heads():
    from review import bust
    from cameras import height
    w,h=96,82
    span=(1700-1483.58)*h/70
    native=Image.new('RGB',(w*4,h*9),(51,59,68))
    sheet=Image.new('RGB',(w*4+38+w*4*3+80,h*3*9+40),(32,36,41))
    pen=ImageDraw.Draw(sheet)
    for j,look in enumerate(looks):
        for i,angle in [(6,0),(7,-31)]:
            _,scale,cx,top,*_=bust[i]
            im=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
            ref=Image.new('RGB',im.size,(51,59,68))
            ref.paste(im,mask=im.getchannel('A'))
            px=height[i]/70
            cx=634 if i==6 else 677
            ref=ref.crop((cx-w*.5*px,top-6*px,cx+w*.5*px,top+76*px)).resize((w,h),Image.Resampling.LANCZOS)
            frame=render(mesh,images,angle,[0,-49,1591.79],span,w,h,look,ss=5,sun=True)
            offset=w*2*(i-6)
            native.paste(ref,(offset,j*h))
            native.paste(frame,(offset+w,j*h))
        y=36+j*h*3
        strip=native.crop((0,j*h,4*w,j*h+h))
        sheet.paste(strip,(68,y+h))
        sheet.paste(strip.resize((12*w,3*h),Image.Resampling.NEAREST),(480,y))
        pen.text((16,y+h+28),look[-2:],(240,240,240),font)
    for x,label in [(68,'06    /    70 px           07    /    70 px'),(480,'Master 06'),(768,'Paint · 3×'),(1056,'Master 07'),(1344,'Paint · 3×')]:
        pen.text((x,9),label,(240,240,240),font)
    sheet.save(folder/'looks_70px.png')

def details():
    shots=[('Face',0,[0,-50,1574],295,0),('Temple',-36,[0,-50,1574],295,0),
           ('Profile',90,[0,-50,1574],295,0),('Sweep',-12,[0,-40,1586],294,35),
           ('Nape',178,[0,5,1570],290,0),('Collar',168,[0,5,1419],284,7),
           ('Roll',36,[193,2,1364],288,16),('Laces',-10,[0,-93,1288],339,1),
           ('Hilt',68,[192,-89,1035],275,13),('Cuff and hand',33,[394,4,914],277,-7),
           ('Boot',-61,[-154,-42,278],602,10),('Hem returns',-39,[0,4,943],359,-17)]
    cards=[]
    for j,(label,angle,center,span,pitch) in enumerate(shots):
        look=looks[[0,2,3,7,1,6,0,8,2,3,5,4][j]]
        cards.append((f'{look}    /    {label}',render(mesh,images,angle,center,span,423,376,look,tilt=pitch)))
    grid('paint_details',3,cards)

if __name__=='__main__':
    from sheets import font
    mesh=model()
    images=layers()
    for task in sys.argv[1:] or ('heads','tiers','details','preview'):
        {'heads':heads,'tiers':tiers,'details':details,'preview':preview}[task]()
