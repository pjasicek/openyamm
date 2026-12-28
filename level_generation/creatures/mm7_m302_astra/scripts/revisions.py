from review import *
before='before' in sys.argv
s=frame('Standing',0)
a=frame('Attack',20/45)
d=frame('Death',26/36)
w=s[2]['B_L_Hand']
sub=['Lpalm','Lbrace']+['Ldigit'+str(i) for i in range(5)]
photos=[
shot(a,-44,8,H=.57,target=a[2]['B_R_Forearm'][:3,3],size=(396,368),ss=2),
shot(s,12,9,H=.31,target=[0,1.005,.217],size=(396,368),ss=2),
shot(s,-149,2,H=.36,target=[0,1.148,-.045],size=(396,368),ss=2),
shot(s,155,0,H=.49,target=[-.13,.853,0],size=(396,368),ss=2),
shot(((s[0]-w[:3,3])@w[:3,:3],s[1]@w[:3,:3],None),-25,-8,H=.235,target=[-.03,-.08,.014],only=sub,size=(396,368),ss=2),
shot(d,0,6,H=.47,target=d[2]['B_Pelvis'][:3,3]+[0,.045,0],size=(396,368),ss=2),
shot(frame('Hit',.46/.625),-60,4,H=1.5,target=[0,.68,.08],size=(396,368),ss=2)]
detail=Image.open(P/'review/stop_a/relief.jpg')
for x,y in [(0,515),(1100,0),(0,0)]:
    photos.append(detail.crop((x,y,x+550,y+515)).resize((396,368),Image.Resampling.LANCZOS))
photos+=[shot(s,0,0,H=.054,target=[.041,1.115,.15],size=(396,368),ss=2),
         shot(s,-30,3,H=.1,target=[-.085,.578,.105],size=(396,368),ss=2)]
old=W/'a2.png'
if before:grid(photos,4).save(old)
else:
    prior=Image.open(old)
    imgs=[]
    for i,(k,im) in enumerate(zip(['1 elbow','2 beard','3 cap','4 wool','5 hand','6 death','7 hit','8 knee','8 vest','8 brow','9 eye','9 belt'],photos)):
        x=i%4*396;y=i//4*368
        imgs.extend([caption(prior.crop((x,y,x+396,y+368)),k+' / A2'),caption(im,'revised')])
    grid(imgs[:12],4,'revision1')
    grid(imgs[12:],4,'revision2')
