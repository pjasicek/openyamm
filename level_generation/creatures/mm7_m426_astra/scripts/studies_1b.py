"""Additional shape review at fixed physical scales."""
from studies import *

def hair():
    pictures=[]
    captions=[]
    for i,angle in [(3,90),(4,-90),(8,90),(9,180),(10,-90),(2,180),('sa2',-90),('sa3',-135),('sa4',180)]:
        sprite=isinstance(i,str)
        if sprite:
            im=Image.open(P.parent/f'mm7_m426/native/m426{i}.png').convert('RGBA')
            m=np.asarray(im)[:,:,3]>0
            ref=Image.new('RGB',im.size,(114,114,114))
            ref.paste(im,mask=im.getchannel('A'))
        else:ref,m=reference(i)
        if i in (8,9,10):
            x,y,scale={8:(607,28,3.10),9:(627,23,2.24),10:(646,15,3.18)}[i]
        else:
            a,b=np.where(m)
            y=a.min()
            scale=(np.ptp(a)+1)/1770
            band=b[a<y+scale*180]
            x=(band.min()+band.max()+1)/2
        span=410 if i in (8,10) else 670
        h,w=580,440
        frame=(x-w*span/h*scale/2,y-22*scale,x+w*span/h*scale/2,y+(span-22)*scale)
        pad=Image.new('RGB',(ref.width+1024,ref.height+1024),(120,120,120))
        pad.paste(ref,(512,512))
        hd=pad.crop(tuple(round(a+512) for a in frame)).resize((w,h),Image.Resampling.NEAREST if sprite else Image.Resampling.LANCZOS)
        clay=shot('carry' if sprite else None,angle,[0,-22,1792-span/2],span,w,h,show=False)
        pictures.extend([hd,clay])
        captions.extend([('m426'+i if sprite else 'HD %02d'%i),'M426'])
    sheet('s1b/hair',pictures,6,captions)

def costume():
    panels=[]
    names=[]
    def add(title,angle,centre,span,name=None,pitch=0,mask=None):
        panels.append(shot(name,angle,centre,span,560,560,pitch,mask=mask))
        names.append(title)
    add('Bow and piping',0,[0,-115,1320],262)
    add('Bodice',-38,[0,-67,1310],397)
    add('Collar',0,[0,0,1406],426)
    add('Roll under hair',157,[0,0,1410],470,mask=np.isin(tags,['Cloak','Border','Binding']))
    for name in ('hang','carry','overhead','wide'):
        add('Shoulder / '+name,57,[142,-19,1350],356,name)
    left=np.isin(tags,['Leg','Foot'])&(V[T[:,0],0]>0)
    for a,b in [(0,29),(-87,4),(92,5),(152,9)]:
        add('Foot / %d°'%a,a,[183,-76,83],326,pitch=b,mask=left)
    R=np.array(cases['carry']['hand_frame'])
    for d in ([0,-1,0],[-1,-.32,.2]):
        a=unit(R@d)
        u=unit(np.cross(-R[:,2],a))
        panels.append(shot('carry',0,cases['carry']['hand_base']+R@[0,-24,71],174,560,560,
              axes=np.array([u,np.cross(a,u),a]),mask=np.isin(tags,['Hand','Cuff','Gold'])&(V[T[:,0],0]>350)))
        names.append('Wand grip')
    for a in (28,77):
        panels.append(draw(staff['v'],staff['tri'],staff['normals'],staff['tone'],camera(a,10),[0,0,319],560,560,3.08)[0])
        names.append('Wings / %d°'%a)
    sheet('s1b/costume',panels,4,names)
if __name__=='__main__':
    hair()
    costume()
