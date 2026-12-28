"""Calibrate pose from the 4x standing plate. Coordinates in its enlarged px."""
from actor import *
from PIL import Image,ImageDraw,ImageFont
src=Image.open(P/'review/lead_native/stand.png').convert('RGB')
_,W=g.world('Standing')
V=vertices(W,0)
H=V[:,2].max()
joints=('Foot','Calf','Thigh','UpperArm')
names2=('Ankle','Knee','Hip','Shoulder')
# Ankle above heel, knee at patella, hip centre under belt, shoulder
# between binding and outer edge. L/R are anatomical. sa2 overlaps the hips.
marks=np.array([
    [[369,742],[348,582],[326,390],[366,191]],
    [[205,742],[219,586],[241,390],[203,191]]])
side=np.array([
    [[997,742],[1033,578],[967,391],[974,188]],
    [[906,742],[963,585],[967,391],[974,188]]])
# Screen positions at the other three angles, useful for the sign of the stride.
xcols=np.array([marks[:,:,0],[[694,699,644,691],[515,562,585,545]],side[:,:,0],
                [[1260,1302,1274,1247],[1340,1350,1336,1360]],[[1737,1760,1779,1739],[1901,1888,1862,1905]]])
centres=np.array([[center(W,0,'B_'+s+'_'+j) for j in joints] for s in 'LR'])
d=centres*772/H
out=Image.new('RGB',(1744,1024),'#212630')
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',19)
draw=ImageDraw.Draw(out)
def bend(a):
    p,q=a[1]-a[0],a[2]-a[1]
    return np.degrees(np.arccos(p@q/np.linalg.norm(p)/np.linalg.norm(q)))
native=np.stack([marks[:,:,0],-side[:,:,0],780-(marks[:,:,1]+side[:,:,1])/2],2)
with (O/'checks/stance.txt').open('w') as log:
    def report(*a):
        print(*a,file=log)
        print(*a)
    for i,angle in enumerate([0,-45,-90,-135,180]):
        x=d@fast.view_axes(angle,0)[0]
        report('sa'+str(i),'L minus R ankle knee hip shoulder, sprite then export in 4x px',
               xcols[i,0]-xcols[i,1],(x[0]-x[1]).round(1))
    for j in range(2):
        report('LR'[j],'knee flexion sprite estimate and export deg',round(bend(native[j]),1),round(bend(d[j]),1))
    report('sole span, foot length, centre of shoulders, mm',1000*np.ptp(V[tagsV=='Sole',0]),
           1000*np.ptp((body.V[tagsV=='Sole']@C.T)[:,1]),1000*centres[:,3].mean(0))
    for i,(l,h,points,angle) in enumerate([(0,472,marks,0),(868,1184,side,-90)]):
        col=i*1050
        origin=d[:,0].mean(0)
        right=fast.view_axes(angle,0)[0]
        screen=np.stack([d@right-origin@right,780-d[:,:,2]],2)
        pad=80 if i==0 else 0
        shift=points[:,0,0].mean()-l+pad
        screen[:,:,0]+=shift
        report(['front','side'][i],'export',screen.round(1)+[l-pad,0])
        im=src.crop((l,0,h,788))
        at=origin*H/772+right*(394-shift)*H/772+[0,0,H/2-centres[0,0,2]]
        render=drawing(W,0,angle,0,at,H*788/772,788)
        for k,img,pts in [(0,im,points-[l,0]),(1,Image.fromarray((255*render[:,:h-l+pad]).astype('uint8')),screen)]:
            x=col+k*(h-l)
            out.paste(img,(x,38))
            draw.text((x+12,8),['sa0','sa2'][i] if not k else 'Standing   0',font=bold,fill='white')
            for j,color in enumerate(['#ffcc42','#43edff']):
                a=pts[j]+[x,38]
                draw.line([tuple(p) for p in a],fill=color,width=2)
                for u,v in a:draw.ellipse((u-5,v-5,u+5,v+5),fill=color,outline='#16161d',width=2)
        draw.text((col+16,841),['FRONT    L minus R','PROFILE    L minus R'][i]+'     /     4x bitmap pixels',font=bold,fill='white')
        for j,label in enumerate(names2):
            left=points[0,j,0]-points[1,j,0]
            right=screen[0,j,0]-screen[1,j,0]
            draw.text((col+16,878+32*j),f'{label}    {left}  /  {right:.1f}',font=font,fill='white')
        for j,k in enumerate(['Left','Right']):
            draw.text((col+300,878+32*j),f'{k} knee bend    ≈ {bend(native[j]):.0f}°  /  {bend(d[j]):.0f}°',font=font,fill=['#ffcc42','#43edff'][j])
        draw.text((col+300,957),'Sprite estimate   /   exported pose',font=font,fill='white')
    for c in ('Standing','Attack','Fidget','Hit','Death'):
        t,w=g.world(c)
        error=np.max(abs(scene(w,0)[0]-scene(W,0)[0]))
        assert error<.0001
        report(c,'entry error m',error)
        for s in 'LR':
            n='B_'+s+'_'
            foot=w[n+'Foot']
            sel=(tagsV=='Sole')&ids(n)
            soles=np.stack([vertices(w,i)[sel] for i in range(len(t))])
            plant=soles[:,:,2].min(1)<.0001

            valid=plant[1:]&plant[:-1]
            # The toe lifts during the fall. Track the heel pivot while rolling.
            contact=soles
            if c=='Death':
                idx=np.argmax((body.V[sel]@C.T)[:,1]-.5*(body.V[sel]@C.T)[:,2])
                contact=soles[:,idx:idx+1]
            drift=1000*np.linalg.norm(np.diff(contact,axis=0)[valid,:,:2],axis=2).max()
            lengths=np.linalg.norm(w[n+'Calf'][:,:3,3]-foot[:,:3,3],axis=1)
            report(s,'planted intervals',sum(valid),'max xy mm',round(drift,5),'shin range',lengths.min().round(5),lengths.max().round(5))
            assert drift<.1
out.save(O/'stance.png')
