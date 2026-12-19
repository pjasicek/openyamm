from plates3 import *
group=[]
for a in [90,-90,-34,34]:
    pos=np.array([0,0,1510.])+camera(a).T@[(-14 if a<0 else 14) if abs(a)<45 else 0,0,0]
    group.append((shot('neutral',0,a,520,432,220,pos,ss=2),f'Ear   {a}°'))
board('ears',group,2)
board('trim',[(shot(a=a,span=h,p=p,ss=2),label) for a,h,p,label in
        [(0,234,[15,-75,1050],'Plates and cords'),(85,228,[246,-120,1225],'Armband'),
         (0,375,[16,-46,1287],'Gold'),(-35,375,[16,-46,1287],'Gold')]],2)
