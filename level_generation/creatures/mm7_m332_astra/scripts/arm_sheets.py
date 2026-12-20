"""Identical views of the archived Stage 2 skin and its revision."""
from motion import *
from sheets import grid,photo

old=work/'stage2_original'
def positions(folder,role,i):
    data=np.load(folder/'motion.npz')
    return dict(zip(data['names'].tolist(),data[role+'X'][i]*1000))
def frames(role,i):
    a=np.load(old/(role+'_actual.npy'),mmap_mode='r')
    b=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    return [('Stage 2',a[i]),('Revised',b[i])]

def standing():
    panels=[]
    for label,angle in [('Front',0),('Back',180),('Right',-90),('Left',90)]:
        for name,v in frames('Standing',0):
            pic=photo(v,angle,484,516,(0,0,1117),842)[0]
            panels.append((f'{label}   /   {name}',pic))
    grid('S2B_standing',4,panels)

def spread():
    panels=[]
    for role,i,angle,pitch in [('Hit',8,0,0),('Death',25,0,15),('Dead',0,0,89.999)]:
        for name,v in frames(role,i):
            c=positions(old,role,i)[full('Spine3')]
            if role=='Death':c=c+Z*163
            pic=photo(v,angle,960,433,c,860,pitch)[0]
            panels.append((f'{role}    /    frame {i/2:g}    /    {name}',pic))
    grid('S2B_spread',2,panels)

def closeups():
    panels=[]
    for role,i,a,angle,pitch,span,bone in [
            ('Standing',0,'R ',-166,0,610,'Forearm'),('Death',25,'L ',10,14,610,'UpperArm'),
            ('Jog',23,'R ',-126,10,358,'Hand'),('Jog',23,'L ',103,10,358,'Hand')]:
        for name,v in frames(role,i):
            x=positions(old if name=='Stage 2' else work,role,i)
            c=x[full(a+bone)]
            if bone=='Hand':c=mix(c,x[full(a+'Middle3')],.42)
            pic=photo(v,angle,446,475,c,span,pitch)[0]
            panels.append((f'{role}    /    {a.strip()}    /    {name}',pic))
    grid('S2B_detail',4,panels)

if __name__=='__main__':
    standing()
    spread()
    closeups()
