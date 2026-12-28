"""Front, side, rear and other side of the bind pose for projection painting."""
from layout import *
from draw import shot,grid,parts
import draw
views=[0,-90,180,90]
head='face ear nose nares brow burn nape beard hook cap pupil iris lid eye'.split()
groups={'portrait':(head,[0,1.005,.046],.674),
        'garments':(list(set(tags)-set(head)-{k for k in tags if k[1:].startswith(('digit','palm'))}),[0,.532,0],1.12)}
for s,name in zip('RL',['grip','free']):
    groups[name]=([s+'digit'+str(i) for i in range(5)]+[s+'palm'],[(-.165 if s=='R' else .169),(.480 if s=='R' else .453),.05],.181 if s=='R' else .228)
groups['overhead']=(groups['garments'][0],[0,.57,0],1.29)
def angles(name):
    if name=='overhead':return [(-38,49),(-127,49),(137,49),(42,49)]
    return [(az,0) for az in views]
art=P/'references_repaint'
if __name__=='__main__':
    art.mkdir(exist_ok=True)
    _,xyz,_,nor,*_=asset(model)
    for name,(labels,center,h) in groups.items():
        if len(draw.sys.argv)>1 and name not in draw.sys.argv[1:]:continue
        pics=[shot((xyz,nor,None),az,el,H=h,size=(768,768),target=center,only=labels,ss=1) for az,el in angles(name)]
        grid(pics,2).save(art/(name+'_guide.png'))
