"""Review from the actual exported skins. Left and right in captions belong to the actor."""
from pose import *
import sys
import subprocess

bg='#1b222b'
gold='#ffcc77'
fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def cap(a,s,hot=False,h=None):
    h=h or max(22,a.width//14)
    b=Image.new('RGB',(a.width,a.height+h),bg)
    b.paste(a,(0,h))
    ImageDraw.Draw(b).text((7,h//2),s,anchor='lm',font=ImageFont.truetype(fontfile,int(.65*h)),fill=gold if hot else '#e4e6ed')
    if hot:ImageDraw.Draw(b).rectangle((1,h,a.width-2,b.height-2),outline=gold,width=2)
    return b
def fit(x,a,e,res,at,margin=1.09):
    r,u,d=fast.view_axes(a,e)
    extent=max(abs((x-at)@r).max(),abs((x-at)@u).max())
    return pic(x,a,e,at,extent*2*margin,res)
def full(x,a,h):
    r,u,d=fast.view_axes(a,0)
    z=x@u
    cx=np.mean([(x@r).min(),(x@r).max()])
    img=pic(x,a,0,(z.max()+z.min())*.5*u+cx*r,np.ptp(z),h,ss=3)
    return img
def sprite(i,h):
    a=Image.open(P.parent/f'mm7_m430/native/m430sa{i}.png').convert('RGBA')
    a=a.crop(a.getbbox())
    a=a.resize((round(a.width*h/a.height),h),Image.Resampling.NEAREST)
    b=Image.new('RGB',(a.width,h),(89,95,103))
    gamma=[round(255*(i/255)**(1/1.4)) for i in range(256)]
    b.paste(a.convert('RGB').point(gamma*3),mask=a.getchannel('A'))
    return b
def compare():
    t,p,q,w=motion('Standing')
    x=p(0)
    views=[0,-45,-90,-135,180]
    from live import standing
    live=standing()
    for h in (660,200,96):
        rows=[]
        for i,a in enumerate(views):
            model=full(x,a,h)
            native=sprite(i,h)
            crop=round(h*.328)
            pair=Image.new('RGB',(4*crop+8,h),'#595f67')
            pair.paste(native,(crop-native.width//2,0));pair.paste(model.crop((h//2-crop,0,h//2+crop,h)),(2*crop+8,0))
            label=['Front','Near','Profile','Far','Back'][i]
            rows.append(cap(pair,f'{label}   /   native + clay' if h>250 else label))
        if h>250:
            triplets=[]
            for a,k in zip(views,['Front','Near','Side','Far','Back']):
                old=live(a,h).crop((h//2-crop,0,h//2+crop,h))
                new=full(x,a,h).crop((h//2-crop,0,h//2+crop,h))
                native=sprite(views.index(a),h)
                pad=Image.new('RGB',old.size,'#595f67')
                pad.paste(native,(crop-native.width//2,0))
                triplets.append([cap(o,k+'   /   '+lab) for o,lab in zip([pad,old,new],['Native','Installed','A2'])])
            tile([triplets[0]+triplets[1],triplets[2]+triplets[3],triplets[4]],'comparison')
        else:tile([rows],f'play{h}')
    tile([[cap(pic(x,a,e,(0,-.055,1.544),.55,520),s) for a,e,s in row] for row in [
        [(0,0,'Front'),(-39,0,'Right'),(-90,0,'Profile'),(180,0,'Back')],
        [(37,-16,'Chin'),(85,10,'Left'),(145,27,'Crown'),(-12,12,'Collarbones')]]],'head')
    rows=[]
    for side,k,offset,sz,angs in [('Left   /   open','B_L_Hand',[.02,-.08,-.067],.33,[27,99,160,-5]),
                                    ('Right   /   reverse','Dagger',[0,0,0],.28,[0,-90,105,30])]:
        at=q[k][0]+offset
        rows.append([cap(pic(x,a,e,at,sz,440),f'{side}   {a}°   {e}°') for a,e in zip(angs,[0,-8,-49,55])])
    hd=Image.open(P/'review/lead_native/masters.png').convert('RGB')
    ref=[]
    for i,a in [(1,0),(0,38),(3,90),(4,-90),(2,180)]:
        m=hd.crop((i*413,0,i*413+413,620))
        r=pic(x,a,0,(0,-.045,.89),2.20,620).crop((103,0,516,620))
        pair=Image.new('RGB',(826,620))
        pair.paste(m);pair.paste(r,(413,0));ref.append(cap(pair,f'HD    /    Clay     {a}°'))
    tile([ref[:3],ref[3:]],'masters')
    t,p,q,w=motion('Attack')
    rows.append([cap(pic(p(i),a,e,q['Dagger'][i],.27,440),f'Attack   {i:02}   grip',i==18) for i,a,e in [(11,-17,0),(16,-58,17),(18,-77,14),(20,-146,3)]])
    tile(rows,'hands')
    tile([[cap(pic(x,a,0,(0,-.06,.89),1.90,680),str(a)+'°') for a in row] for row in [(0,-45,-90),(90,135,180)]],'turnaround')
    tile([[cap(pic(x,a,e,(0,0,z),s,445),lab) for a,e,z,s,lab in row] for row in [
        [(0,0,.26,.99,'Front'),(-92,0,.26,.99,'Side'),(163,0,.26,.99,'Rear')],
        [(0,-24,.10,1.1,'Low'),(0,-90,0,1.1,'Inner floor'),(35,42,.35,1.1,'High')]]],'hem')
    x=motion('Dead')[1](0)
    tile([[cap(fit(x,a,e,480,np.array([0,.36,.15])),f'Dead   {a}°   {e}°') for a,e in row] for row in [
        [(0,90),(0,28),(-35,14)],[(90,2),(-90,2),(180,11)],[(90,-16),(-20,-8),(0,-90)]]],'corpse')
def strip(clip):
    t,p,q,w=motion(clip)
    idx={'Dead':[0,len(t)-1],'Attack':[0,5,11,15,17,18,21,45],'Death':[0,8,15,23,29,34,38,44]}.get(clip,np.rint(np.linspace(0,len(t)-1,8)).astype(int))
    xs=[p(i) for i in idx]
    rows=[]
    for a,e,lab in [(0,0,'Front'),(-90,0,'Side'),(130,53,'High')]:
        r,u,d=fast.view_axes(a,e)
        # Use wider frames for the dive and the prone figure. Preserve vertical size.
        row=[]
        for i,x in zip(idx,xs):
            uv=x@np.stack([r,u],1)
            center=np.stack([r,u],1)@((uv.min(0)+uv.max(0))/2)
            width,height=np.ptp(uv,axis=0)
            n=max(368,2*int(np.ceil(184*width/height)))
            im=pic(x,a,e,center,n*height/344,n,ss=1 if n>1320 else 2)
            cut=(n-368)//2
            if row and sum(cell.width for cell in row)+n>3456:
                rows.append(row)
                row=[]
            row.append(cap(im.crop((0,cut,n,cut+368)),f'{clip}   {lab}   {i:02}',clip=='Attack' and i==18,26))
        rows.append(row)
    if clip not in ('Attack','Fidget','Hit','Death'):
        tile(rows,'clip_'+clip)
        return
    for k,side,lab in [('Dagger',-1,'R'),('Dagger',1,'R'),('B_L_Hand',1,'L'),('B_L_Hand',-1,'L')]:
        row=[]
        for i,x in zip(idx,xs):
            at=q[k][i] if k=='Dagger' else x[verts=='LDigit'].mean(0)
            eye=C@w['B_'+lab+'_Hand'][i,:3,:3]@np.array([side*.77,.18,.62])
            a=np.degrees(np.arctan2(eye[0],-eye[1]))
            e=np.degrees(np.arctan2(eye[2],np.linalg.norm(eye[:2])))
            view='outside' if (lab=='R')==(side<0) else 'inside'
            row.append(cap(pic(x,a,e,at,.39,368),f'{lab}   {view}    {t[i]:.3f} s',clip=='Attack' and i==18))
        rows.append(row)
    tile(rows,'clip_'+clip)
def turns():
    rows=[]
    for c,i in [('Standing',0),('Walking',8),('Jog',14),('Sprint',7),('Running',15),('Fidget',30),('Hit',7),('Attack',11),('Attack',16),('Attack',18)]:
        row=[]
        for a,b in [(-45,25),(-45,-25),(45,25),(45,-25)]:
            t,p,q,w=motion(c,(a,b))
            at=q['B_Head'][i]
            x=p(i);row.append(cap(pic(x,a,0,at,.57,320),f'{c} {i}    {a}° / {b}°'))
            row.append(cap(pic(x,180+a,8,at,.57,320),'Nape'))
        rows.append(row)
    tile(rows[:5],'look_gaits')
    tile(rows[5:],'look_actions')
def attack():
    t,p,q,w=motion('Attack')
    poses=[p(i) for i in range(len(t))]
    rows=[]
    for a in (0,-45,-90,45,90):
        rows.append([cap(pic(poses[i],a,0,q['B_Spine2'][i],1.29,336),f'{a}°    {i:02}',i==18) for i in (0,11,14,16,17,18,19,24)])
    tile(rows,'shoulders')
    ft,fp,fq,fw=motion('Fidget')
    top=int(fq['Dagger'][:,2].argmax())
    poses3=[(f'Attack   {i:02}',p(i),q['B_R_Forearm'][i]) for i in [0,8,12,16,18,22]]
    poses3.append((f'Fidget   {top}',fp(top),fq['B_R_Forearm'][top]))
    tile([[cap(pic(x,a,0,elbow,1.13,464),f'{a}°   /   {label}') for label,x,elbow in poses3]
          for a in [0,45,150,210]],'a3_sleeve')
    for board,size,cols,selection in [('head',520,4,[(0,0),(1,0),(2,0),(3,0)]),
                                      ('shoulders',336,8,[(0,0),(1,0),(4,1),(5,0),(1,2),(4,2),(1,4),(5,4)])]:
        before,after=[Image.open(P/f'review/{folder}/{board}.jpg') for folder in ('stopA2','stopB')]
        assert before.size==after.size and before.width==cols*size
        hh=size+size//14
        lines=[]
        for n in range(0,len(selection),4):
            for view,stage in [(before,'S2'),(after,'S3')]:
                line=[]
                for l,j in selection[n:n+4]:
                    area=view.crop((size*l,hh*j,size*(l+1),hh*(j+1)))
                    line.append(cap(area,stage))
                lines.append(line)
        tile(lines,board+'_before_after')
    tip=np.stack([x[verts=='Blood'][np.argmin(points[verts=='Blood',1])] for x in poses])
    dots=[]
    for a in (0,-90):
        r,u,d=fast.view_axes(a,0)
        at=(0,-.4,1.09)
        im=pic(p(18),a,0,at,2.50,930)
        pen=ImageDraw.Draw(im)
        for trail,c in [(tip,'#ff815e'),(q['B_R_Hand'],'#ffdd8c'),(q['B_Pelvis'],'#c5f3d9'),(q['B_L_Hand'],'#aacaff')]:
            path=465+(trail-at)@np.stack([r,-u],1)*930/2.5
            pen.line(list(map(tuple,path)),c,width=1)
            for i,(x,y) in enumerate(path):
                s=7 if i==18 else 3
                pen.ellipse((x-s,y-s,x+s,y+s),fill=c,outline='white' if i==18 else c,width=2)
        dots.append(cap(im,'Tip   /   R wrist   /   hips   /   L wrist'))
    tile([dots],'paths')
    gt=np.arange(43)/30
    t,p,q,w=motion('Attack',sample=np.minimum(gt,.5)*1.2+np.maximum(0,gt-.5))
    def frame(i):
        x=p(i)
        return cap(pic(x,0,0,(0,0,1.46),2.52,448,persp=2.06),f'{gt[i]:.3f} s'+('   CONTACT' if i==15 else ''),i==15)
    tile([[frame(i) for i in r] for r in ([0,6,9,11,12],[13,14,15,16,17],[18,21,24,29,42])],'victim')
    # No stills written to disk. Feed one full-speed pass to the encoder.
    cmd=['ffmpeg','-loglevel','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s','1344x480','-r','30','-i','-','-an','-vcodec','libx264','-threads','2','-pix_fmt','yuv420p','-crf','16',str(B/'attack.mp4')]
    movie=[]
    for i in range(len(t)):
        x=p(i)
        a=Image.new('RGB',(1344,480),bg)
        a.paste(frame(i))
        for j,az in enumerate([0,-90]):
            a.paste(cap(pic(x,az,0,(0,-.42,1.05),2.45,448),'Front' if not j else 'Side',i==15),(448*(1+j),0))
        movie.append(a.tobytes())
    subprocess.run(cmd,input=b''.join(movie),check=True,timeout=60)
if __name__=='__main__':
    compare()
    for c in clips:strip(c)
    turns()
    attack()
