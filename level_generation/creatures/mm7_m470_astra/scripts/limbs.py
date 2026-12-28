"""Limb thickness against the sprite at equal height: diameter of the largest circle inside the silhouette near a landmark (independent of the limb's slope), front, 45 degrees, side and back.
Writes limbs.tsv and limbs.png (circles drawn on both pictures). Seeds are pixels in 374 x 720 cards; both figures are 680 px high."""
from boards import *
from scipy.ndimage import distance_transform_edt as edt
t,w=g.world('Standing'); x=skin(w,0); h=x[:,1].max()
def cards(i,ang):
    src=Image.open(C/f'mm7_m470/native/m470sa{i}.png').convert('RGBA'); src=src.crop(src.getbbox()); src=src.resize((round(680*src.width/src.height),680),Image.Resampling.NEAREST)
    card=Image.new('RGBA',(374,720),(0,0,0,0)); card.paste(src,((374-src.width)//2,20)); a=A(card)[:,:,3]>0; rgb_=Image.new('RGB',(374,720),bg); rgb_.paste(card,(0,0),card)
    im=draw(x,ang,0,[0,h/2,0],h*720/680,720).crop((173,0,547,720)); q=A(im).astype(int); return rgb_,a,im,abs(q-q[2,2]).sum(2)>6
def ball(mask,seed,r=9):
    d=edt(mask); u,v=seed; best=None
    for _ in range(6):        # climb to the middle of the limb, a few pixels at a time
        a,b=max(0,v-r//2),max(0,u-r); win=d[a:v+r//2+1,b:u+r+1]; k=np.unravel_index(win.argmax(),win.shape); n=(b+k[1],a+k[0])
        if n==(u,v): break
        if abs(n[1]-seed[1])>10: break
        u,v=n
    return u,v,2*d[v,u]
def run(mask,y,xc):
    row=mask[y]; a=b=xc
    while row[a-1]: a-=1
    while row[b+1]: b+=1
    return a,b
SEEDS={0:(0,dict(upper_arm=[(92,184),(80,190)],elbow=[(64,214),(57,228)],cuff_mid=[(52,262),(48,288)],wrist=[(46,304),(43,330)],thigh=[(152,416),(148,416)],knee=[(140,506),(127,506)],calf=[(130,556),(122,566)],ankle=[(114,650),(119,645)]),dict(waist=(268,270),hips=(330,330))),
       1:(-45,dict(upper_arm=[(108,170),(82,190)],cuff_mid=[(54,270),(445-374,294)],thigh=[(152,420),(530-374-6,420)],calf=[(878-748,590),(1262-1122,590)],ankle=[(875-748,665),(1258-1122,650)]),dict(waist=(262,262))),
       2:(-90,dict(neck=[(182,120),(560-374+8,128)],cuff_mid=[(104,275),(168,306)]),dict(chest=(215,215),waist=(275,275),hips=(330,330))),
       4:(180,dict(upper_arm=[(92,184),(80,190)],elbow=[(64,214),(57,228)],cuff_mid=[(52,262),(48,288)],thigh=[(152,416),(148,416)],calf=[(130,556),(122,566)],ankle=[(114,650),(119,645)]),dict(waist=(268,270)))}
out=[]; sums={}
for i,(ang,balls,runs) in SEEDS.items():
    a,am,b,bm=cards(i,ang); da,db=ImageDraw.Draw(a),ImageDraw.Draw(b); vals=[]
    def add(k,p,q): vals.append((k,p,q)); sums.setdefault(k,[]).append((p,q))
    for k,(p,q) in balls.items():
        mm=[]
        for mask,seed,d in ((am,p,da),(bm,q,db)):
            u,v,s=ball(mask,seed); d.ellipse((u-s/2,v-s/2,u+s/2,v+s/2),outline=(90,255,120),width=2); mm.append(s)
        add(k,*mm)
    for k,(p,q) in runs.items():
        mm=[]
        for mask,y,d in ((am,p,da),(bm,q,db)): u,v=run(mask,y,187 if i!=2 else int(np.flatnonzero(mask[y]).mean())); d.line((u,y,v,y),fill=(255,220,60),width=2); mm.append(v-u+1)
        add(k,*mm)
    out+=[(a,f'sprite {i}'),(b,f'model {ang}')]
board('limbs',out,4)
with (OUT/'limbs.tsv').open('w') as f:
    print('part views sprite_px model_px difference_percent',file=f)
    for k,v in sums.items(): p,q=np.mean(v,0); print(k,len(v),round(p,1),round(q,1),round((q/p-1)*100,1),' '.join(f'{a:.0f}/{b:.0f}' for a,b in v),file=f)
print((OUT/'limbs.tsv').read_text())
