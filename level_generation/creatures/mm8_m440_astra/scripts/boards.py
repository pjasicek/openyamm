"""LOD0 only. Fixed cameras for motion. Match figure height only for the shape boards."""
from view import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys
models=[Model(old),Model(new)]
m=models[1]
clips=[a['name'] for a in m.g.j['animations']]
labels=['Installed','Astra']
native=P.parent/'mm8_m440/native_variants'
hd=P.parent/'mm8_m440_claude/references_hd'
bg=(29,36,45)
sand='#ffd48b'
white='#f3f5f9'
names=['Front','Right quarter','Right','Rear quarter','Back']
def text(im,x,y,s,size=18,color=white):
    draw=ImageDraw.Draw(im)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
    draw.text((x,y),s,font=font,fill=color)
def tile(im,img,x,y):
    im.paste(img,(x,y))
def board(w,h,title,sub):
    im=Image.new('RGB',(w,h+72),bg)
    text(im,14,6,title,26,sand)
    text(im,16,40,sub,17)
    return im
def save(im,path):
    im.save(OUT/(path+'.jpg'),quality=94,subsampling=0)
    print(path,flush=True)
def sorted_crop(path,w,h,native=False):
    im=Image.open(path).convert('RGBA')
    if native:im=im.crop(im.getbbox())
    fill=Image.new('RGB',(w,h),(171,184,197) if native else (245,245,245))
    f=min(w/im.width,h/im.height)
    im=im.resize((round(im.width*f),round(im.height*f)),Image.Resampling.NEAREST if native else Image.Resampling.LANCZOS)
    fill.paste(im,((w-im.width)//2,(h-im.height)//2),im)
    return fill
def figure(model,az,w,h,clay):
    v=model.pose('Standing',0)[0];body=v[:model.count]
    height=np.ptp(body[:,1]);mid=(body[:,1].min()+body[:,1].max())*.5
    fore=np.array([np.cos(np.radians(az)),0,np.sin(np.radians(az))])
    c=fore*((v@fore).max()+(v@fore).min())*.5
    c[1]=mid
    return model.draw('Standing',0,az,(w,h),height*w/(h-16),c,clay=clay)
def shape():
    w=366;h=430
    im=board(w*5,(h+34)*3,'440    /    Same standing height   ·   PAL441','Top to bottom    /    Native sprite   •   Installed   •   Astra   /   Orthographic, 414 px from crown to sole')
    for j in range(5):
        x=j*w
        text(im,x+10,76,names[j])
        tile(im,sorted_crop(native/f'm440sa{j}_441.png',w,h-16,True),x,112)
        for i,model in enumerate(models):
            tile(im,figure(model,j*45,w,h,False),x,104+(h+28)*(i+1))
    save(im,'shape')
    im=board(4*425,3*490,'440    /    Surface study','Existing masters above   •   Installed in clay   •   Astra in clay   /   Same standing height for both exports')
    for j,(a,name) in enumerate([(0,'01_front'),(45,'00_three_quarter'),(90,'04_right'),(180,'02_back')]):
        tile(im,sorted_crop(hd/(name+'.png'),423,482),425*j,72)
        for k,model in enumerate(models):
            tile(im,figure(model,a,423,482,True),425*j,72+490*(k+1))
    save(im,'clay')
    im=board(4*454,3*452,'440    /    Head   ·   cheek, tusks, helmet and nape','Master   •   Installed   •   Astra   /   Standing, 0.53 m field')
    for j,(a,name) in enumerate([(0,'front'),(45,'quarter'),(-90,'left'),(180,'back')]):
        tile(im,sorted_crop(hd/('head_'+name+'.png'),452,450),454*j,72)
        for k,model in enumerate(models):
            v=model.pose('Standing',0)[0][np.isin(model.owner,['B_Head','Jaw'])]
            c=(v.max(0)+v.min(0))/2
            tile(im,model.draw('Standing',0,a,(452,450),.53,c,exclude=True),454*j,72+452*(k+1))
    save(im,'head')
    im=board(4*434,4*417,'440    /    Hands','Rows    /    Left open in Hit   •   Left relaxed   •   Right closed, handle hidden   •   Right on club   /   Isolated from torso')
    for j,model in enumerate(models):
        for h,a in enumerate((65,-112)):
            x=(2*j+h)*434
            text(im,x+10,72,labels[j]+'    /    '+str(a)+'°')
            for k,side in enumerate('LLRR'):
                c='Hit' if not k else 'Standing'
                tile(im,hand(model,c,pose_idx(model,c,.4 if not k else 0),side,a,430,k==2),x,106+k*404)
    save(im,'hands')
@lru_cache(None)
def isolate(model,side,hide):
    mask=np.char.startswith(model.owner,'B_'+side+'_')
    mask&=np.array([any(s in q for s in ('Hand','Finger','Forearm')) for q in model.owner])
    if side=='R' and not hide:mask[model.count:]=True
    return mask,np.char.startswith(model.owner,'B_'+side+'_Finger')
def hand(model,clip,i,side,az,w,hide=False,clay=False):
    mask,digits=isolate(model,side,hide)
    v=model.pose(clip,i)[0]
    c=v[digits].mean(0)*.68+model.world(clip)[1]['B_'+side+'_Hand'][i,:3,3]*.32
    return model.draw(clip,i,az,(w,round(w*.923)),.409,c,elev=13,show=mask,clay=clay)
def pose_idx(model,c,u):
    t=model.world(c)[0]
    return int(np.abs(t-u*t[-1]).argmin())
def strips(c):
    dur=[model.world(c)[0][-1] for model in models]
    times=np.linspace(0,dur[1],16)
    if c=='Attack':times=np.array([0,.2,.42,.55,.69,.8,.86,.90,.933,.955,.983,1.03,1.067,1.2,1.4,1.6])
    # Compare identical seconds through the live hit, then align recovery by remaining phase.
    def sample(j,t):
        if c!='Attack':return t/dur[1]
        return np.interp(t,[0,.955,dur[1]],[0,.955/dur[j],1])
    blocks=len(times)//8
    # Derive a common film gate from both clips, including all the swept spikes.
    corners=[]
    for j,model in enumerate(models):
        for t in times:
            v=model.pose(c,pose_idx(model,c,sample(j,t)))[0]
            corners.extend((v.min(0),v.max(0)))
    center=(np.max(corners,0)+np.min(corners,0))*.5
    span=np.ptp(corners,0)
    for wrists in (False,True):
        w,h=(352,324) if wrists else (350,388)
        rows=[(j,a,side) for side in ('RL' if wrists else ' ') for a in ((65,-112) if wrists else (0,90)) for j in (0,1)]
        group=len(rows)*(h+5)+38
        name='hands at the wrist' if wrists else 'front and right'
        im=board(8*w+112,blocks*group,'440    /    '+c+'    ·    '+name,
                 f'Installed {dur[0]:.3f} s   /   Astra {dur[1]:.3f} s   /   Astra seconds, nearest key   /   Phase matched, attack aligned at .955')
        for k,t in enumerate(times):
            x=110+w*(k%8)
            start=group*(k//8)
            text(im,x+8,start+78,f'{t:.3f}',18,sand if abs(t-.955)<.001 else white)
            for r,(j,a,side) in enumerate(rows):
                y=start+106+(h+5)*r
                if k%8==0:
                    text(im,9,y+90,labels[j],17,sand if j else white)
                    text(im,9,y+122,side+'  '+str(a)+'°' if wrists else 'Front' if not a else 'Right',17)
                model=models[j]
                i=pose_idx(model,c,sample(j,t))
                if wrists:img=hand(model,c,i,side,a,w-2)
                else:
                    width=max(span[2 if a else 0],span[1]*(w-2)/h)*1.075
                    img=model.draw(c,i,a,(w-2,h),width,center)
                tile(im,img,x,y)
        save(im,('wrist_' if wrists else 'clip_')+c)

def scale():
    im=board(5*256,2*384,'440    /    Near and far silhouette','Installed then Astra    /    200 and 96 pixels tall, with the club')
    for k,model in enumerate(models):
        for j in range(5):
            x=256*j
            text(im,x+8,78+384*k,labels[k]+'    /    '+names[j],15)
            tile(im,figure(model,45*j,252,216,False),x,105+k*384)
            tile(im,figure(model,45*j,252,112,False),x,324+k*384)
    save(im,'scale')
    im=board(4*430,2*440,'440    /    One metre','Front and quarter   /   Installed and Astra beside two accepted faces    /    Same field of view')
    others=[Model(old.parent.parent/'mm7/models'/f'mm7_m{n}.glb') for n in (422,154)]
    for j,model in enumerate(models+others):
        c=next(x['name'] for x in model.g.j['animations'] if x['name'].lower().startswith('stand'))
        v=model.pose(c,0)[0][np.isin(model.owner,['B_Head','Jaw'])]
        center=(v.min(0)+v.max(0))/2
        text(im,j*430+10,76,(labels+['MM7   /   422','MM7   /   154'])[j])
        for k in range(2):
            tile(im,model.draw(c,0,45*k,(428,418),.565,center,persp=1,exclude=True),430*j,105+420*k)
    save(im,'one_metre')
def eyes():
    for part in range(2):
        im=board(4*362+112,8*326+35,'440    /    Full gaze limits    ·    '+str(part+1),'Rows paired    /    Installed then Astra    •    Yaw and pitch shared by neck and head')
        for j,turn in enumerate([(25,15),(-25,15),(25,-15),(-25,-15)]):
            x=112+j*362
            text(im,x+10,74,f'Yaw {turn[0]:+d}°   /   pitch {turn[1]:+d}°')
            for k,c in enumerate(clips[4*part:4*part+4]):
                u={'Standing':0,'Walking':.4,'Running':.25,'Jog':.6,'Sprint':.7,'Attack':.65,'Hit':.49,'Fidget':.35}[c]
                for r,model in enumerate(models):
                    y=106+326*(2*k+r)
                    i=pose_idx(model,c,u)
                    v=model.pose(c,i,turn)[0][np.isin(model.owner,['B_Head','Jaw'])]
                    text(im,8,y+96,c,18,sand)
                    text(im,8,y+124,labels[r],16)
                    text(im,8,y+149,f'{model.world(c)[0][i]:.3f} s',15)
                    tile(im,model.draw(c,i,-turn[0],(360,324),.86,(v.max(0)+v.min(0))/2-[0,.053,0],turn=turn),x,y)
        save(im,'gaze_'+str(part+1))
def times(models):
    # Exact live impact and 30 Hz game frames, inverse native action warp.
    clock=np.arange(51)/30
    exact=np.minimum(1.60,np.where(clock<=1,clock*.955,.955+clock-1))
    for model in models:
        model.grid={'Attack':np.minimum(exact,1.6 if model.new else 41/30)}
        model.world.cache_clear()
        model.pose.cache_clear()
    return exact
def player(model,i,size=(358,420)):
    return model.draw('Attack',i,0,size,3.94,[0,.83,0],persp=3.12)
def blow():
    exact=times(models)
    im=board(5*397,4*352+66,'440    /    Victim view   ·   straight ahead, at game speed','Installed then Astra    /    0.955 s at 1.000 game second    /    Side of the grid shows two frames before and after the strike')
    for r,indices in enumerate([[4,12,22,25,27],[28,29,30,31,32]]):
        for j,i in enumerate(indices):
            x=j*397
            y=72+737*r
            text(im,x+12,y+5,f'{i/30:.3f} game    /    {exact[i]:.3f} clip',18,sand if i==30 else white)
            for k,model in enumerate(models):tile(im,player(model,i,(395,350)),x,y+32+k*352)
    save(im,'victim')
    im=board(2*802,2*694+25,'440    /    Smash trajectory   ·   front and right','Red   tip     /     blue   club wrist     /     green   free wrist     /     circles   live impact     /     30 Hz, one dot per game frame')
    for k,model in enumerate(models):
        t,W,M=model.world('Attack')
        q=model.v[model.count:]
        tip=q[np.linalg.norm(q,axis=1).argmax()]
        pts=W['Club'][:,:3,3]+W['Club'][:,:3,:3]@tip
        print(labels[k],'local club limits',q.min(0),q.max(0),'tip',tip)
        for j,a in enumerate((0,90)):
            x=802*j;y=72+k*705
            center=np.array([0,1.22,.37])
            img=model.draw('Attack',30,a,(800,680),3.61,center)
            draw=ImageDraw.Draw(img)
            for V,col in [(pts,'#c32222'),(W['B_R_Hand'][:,:3,3],'#0348bd'),(W['B_L_Hand'][:,:3,3],'#007241')]:
                xy=(V-center)[:,[j*2,1]]*[800/3.61,-800/3.61]+[400,340]
                draw.line([tuple(pt) for pt in xy],fill=col,width=2)
                for i,(u,v) in enumerate(xy):
                    draw.ellipse((u-3,v-3,u+3,v+3),fill=col)
                    if i==30:draw.ellipse((u-10,v-10,u+10,v+10),outline=col,width=4)
            text(img,14,10,labels[k],21,bg)
            tile(im,img,x,y)
    save(im,'trajectory')
    for j,a in enumerate([0,45,-45,90,-90]):
        im=board(7*328,2*344+33,f'440    /    Shoulder sockets    ·    {a}°','Installed above Astra    /    30 Hz game samples   /   Centred on upper spine')
        for k,i in enumerate([1,12,20,26,28,30,32]):
            text(im,328*k+8,78,f'{exact[i]:.3f} s')
            for r,model in enumerate(models):
                center=model.world('Attack')[1]['B_Spine2'][i,:3,3]+[0,.13,.06]
                tile(im,model.draw('Attack',i,a,(326,342),1.31,center),328*k,104+344*r)
        save(im,'shoulder_'+str(j))
def cloth():
    cases=[('Standing',0),('Walking',.182),('Sprint',.4808),('Attack',.5),('Attack',1.),('Death',1.05)]
    for model in models:
        model.grid={}
        model.world.cache_clear()
        model.pose.cache_clear()
    im=board(6*313,8*326+28,'440    /    Skirt and belt through the extremes','Installed then Astra    /    Front, right, back and high left    /    Club hidden')
    for i,(c,t) in enumerate(cases):
        x=i*313
        text(im,x+10,73,f'{c}    /    {t:.3f} s',17)
        for r,(a,e) in enumerate([(0,0),(90,0),(180,0),(-60,33)]):
            for j,model in enumerate(models):
                k=pose_idx(model,c,t/model.world(c)[0][-1])
                p=model.world(c)[1]['B_Pelvis'][k,:3,3]
                tile(im,model.draw(c,k,a,(311,324),.91,p+[0,-.045,.03],elev=e,exclude=True),x,99+326*(2*r+j))
    save(im,'cloth')
def movie():
    import subprocess
    data=[]
    for i,sec in enumerate(times(models)):
        im=board(1280,716,'440    /    Installed and Astra    ·    one second to the blow',f'Game   {i/30:.3f} s     /     Clip   {sec:.3f} s     /     Victim, front and right')
        for k,model in enumerate(models):
            for j,a in enumerate((-1,0,90)):
                img=player(model,i,(424,350)) if j==0 else model.draw('Attack',i,a,(424,350),3.41,[0,1.22,.37])
                if j==0:text(img,8,7,labels[k],17,bg)
                tile(im,img,426*j,72+357*k)
        data.append(im.tobytes())
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x788','-r','30','-i','-',
        '-threads','4','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(OUT/'smash.mp4')],
        input=b''.join(data),timeout=90,check=True)
if __name__=='__main__':
    args=sys.argv[1:] or ['shape','eyes','strips','blow','movie','scale']
    if 'shape' in args:shape()
    if 'eyes' in args:eyes()
    for c in clips:
        if c in args or 'strips' in args:strips(c)
    if 'blow' in args:blow()
    if 'cloth' in args:cloth()
    if 'movie' in args:movie()
    if 'scale' in args:scale()
