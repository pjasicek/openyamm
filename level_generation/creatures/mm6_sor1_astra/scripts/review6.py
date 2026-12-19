"""Compare the same party cameras and lights with the approved S5 body and the new under-robe."""
from panel6 import *
page.review=dest
current=Glb(run/'candidate.glb')
model=Model(current)

@functools.lru_cache(maxsize=3)
def cloth(glb):
    return read(glb,dict(index=0)),None,None,None

def posed(glb,role,tm,level=0,tier=2):
    world=model.world(model.sample(role,tm))
    palette=world[model.joints]@model.inverse_binds
    for g in [glb,staff4]:
        for part,(a,t,mats) in enumerate(meshes(g,level)):
            if g is glb:
                mat=np.einsum('nk,nkij->nij',a['WEIGHTS_0'],palette[a['JOINTS_0'].astype(int)])
                v=np.einsum('nij,nj->ni',mat[:,:3],np.c_[a['POSITION'],np.ones(len(mat))])
                n=np.einsum('nij,nj->ni',mat[:,:3,:3],a['NORMAL'])
            else:
                v=apply(world[pole],a['POSITION'])
                n=a['NORMAL']@world[pole,:3,:3].T
            panel6=g is glb and part==2
            tex=cloth(g) if panel6 else texture(g,mats[tier])
            for i in [1,-1] if panel6 else [1]:
                f=t[:,::i]
                yield v[f]@C.T*1000,i*n[f]@C.T,a['TEXCOORD_0'][f],np.full(len(t),part),tex

def camera(g,role='Standing',tm=0,d=1450,az=0,level=0,size=(420,595),crop=True,tier=2):
    center=np.array([0.,0.,660.])
    height=1330
    if role in ('Death','Dead') and (role=='Dead' or tm>1):
        center=np.array([-100.,-165.,170.])
        height=2400
    elif role in ('Walking','Jog'):
        center[1]=-280
        height=1560
    elif role in ('Cast','Hit','Strike','Attack'):center[1]=-100
    if not crop and role!='Dead':center[2]=855;height=1980
    dz=1500-center[2]
    tilt=np.rad2deg(np.arctan2(dz,d))
    data=list(posed(g,role,tm,level,tier))
    if role!='Standing' and role!='Dead' and (role!='Death' or tm<1):
        rotation=turn(Z,az)@turn(X,-tilt)@C
        local=(data[2][0].reshape(-1,3)-center)@rotation
        ratio=local[:,:2]/np.maximum(.05,1-local[:,2:]/np.hypot(d,dz))
        height=max(height,np.abs(ratio[:,1]).max()*2.22,np.abs(ratio[:,0]).max()*2.25*size[1]/size[0])
    if role=='Dead' or role=='Death' and tm>=1:height=3150
    im,code=render3(data,az,tuple(np.array(size)*2),height,center,np.hypot(d,dz),tilt,stats=True)
    im[code<0]=[47,146,91] if crop else [50,62,70]
    return image(im).resize(size,Image.Resampling.LANCZOS)
def compare():
    cells=[]
    for d in [1450,900,2600]:
        for g,tag in [(before,'Before'),(current,'Inner robe')]:
            cells.append((f'{d/1000:g} m   /   '+tag,camera(g,d=d)))
    page.board('slit','OPEN FRONT     /     Eye height 1.50 m    ·    green shows the ground',cells,2)
    for l,h in enumerate([450,180,72],1):
        cells=[]
        for r,tm,az in [('Standing',0,0),('Walking',.2,38),('Attack',.75,-20),('Dead',0,20)]:
            center=None
            for k in (l-1,l):
                data=list(posed(current,r,tm,k))
                if center is None:
                    v=np.vstack([q[0].reshape(-1,3) for q in data])
                    center=(v.min(0)+v.max(0))/2
                w,y=round(h*1.35),round(h*1.31)
                im=render3(data,az,(w,y),1700*y/h,center,tilt=31 if r=='Dead' else 0,ss=3)
                if h==72:im=ImageOps.expand(im,(38,0,38,0),fill=page.bg)
                cells.append((r+'  /  LOD '+str(k),im))
        page.board('switch_'+str(h),f'{h} px    /    LOD {l-1} → {l}',cells,2 if h==450 else 4)
def pictures():
    for name,group in [('walk',[('Walking',i*clips['Walking'][1]/120) for i in range(4)]),
                       ('jog',[('Jog',i*clips['Jog'][1]/120) for i in range(4)]),
                       ('combat',[('Standing',0),('Attack',35/60),('Cast',53/60),('Strike',20/60),('Hit',16/60)]),
                       ('fall',[('Death',16/60),('Death',32/60),('Death',65/60),('Dead',0)])]:
        cells=[]
        for role,tm in group:
            for az,d in [(0,2600),(-35,2600),(35,2600),(0,1200)]:
                im=camera(current,role,tm,d,az,size=(352,446))
                cells.append((f'{role} {tm:.2f} s   /   {az:+}°   ·   {d/1000:g} m',im))
        page.board(name,'UNDER-ROBE     /     Party height     ·     Warlock',cells,4)
if __name__=='__main__':
    if "poses" not in sys.argv:compare()
    pictures()
