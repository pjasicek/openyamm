"""Ortho and depth pairs for projecting the material paint onto frozen triangles."""
from view import *
from PIL import Image
folder=P/'work/paint'
m=Model(P/'work/a4')
parts=np.load(P/'work/M440.npz')['parts'][np.load(P/'work/a4/M440_order.npy')]
front=np.arange(len(m.v))<m.count
parts=np.r_[parts,np.repeat('Club',len(m.v)-m.count)]
head=np.isin(parts,['Face','Eyes','Tusk','Horn','Helmet','Crest','Crest stud','Mouth'])
head|=(parts=='Nape')&(m.v[:,2]>.14)&(m.v[:,1]>1.24)
skirt=np.isin(parts,['Mail','Apron','Belt','Buckle'])
hands=[np.char.startswith(parts,'Digit'+s)|(parts=='Palm'+s) for s in 'RL']
original=m.f
def render(name,masks,angles=(0,90,180,270),side=576):
    n=len(masks)
    im=Image.new('RGB',(side*(2 if n==1 else 4),side*2))
    cameras=[];depths=[]
    for row,use in enumerate(masks):
        m.f=original[use[original].sum(1)>=2]
        matrix=np.eye(3) if name!='club' else np.array([[1,0,0],[0,0,-1],[0,1,0]])
        v,norm=m.v@matrix,m.n@matrix
        m.pose=lambda *args:(v,norm)
        a=v[np.unique(m.f)]
        center=(a.max(0)+a.min(0))/2
        width=np.ptp(a,0).max()*1.095
        for j,az in enumerate(angles):
            el=0
            if isinstance(az,tuple):az,el=az
            h=np.radians(az)
            basis=np.array([[np.cos(h),0,-np.sin(h)],[0,1,0],[np.sin(h),0,np.cos(h)]])
            e=np.radians(el)
            basis=basis@np.array([[1,0,0],[0,np.cos(e),np.sin(e)],[0,-np.sin(e),np.cos(e)]])
            tile,d=m.draw('',0,az,(side,side),width,center,paint=True,elev=el)
            im.paste(tile,(side*(j%2 if n==1 else j),side*(j//2 if n==1 else row)))
            cams=np.vstack([matrix,-center])@basis
            cams[:,:2]*=[side/width,-side/width]
            cams[-1,:2]+=side/2
            cameras.append(cams)
            depths.append(d)
    im.save(folder/(name+'_guide.png'))
    np.savez(folder/(name+'.npz'),camera=cameras,depth=depths)
hat=np.isin(parts,['Helmet','Horn','Crest','Crest stud'])
render('helmet',[hat],angles=(180,(0,87),(125,30),(-125,30)),side=472)
render('head',[head],angles=(0,90,25,270))
render('body',[front&~head&~skirt])
render('gear',[skirt,front&(np.char.startswith(parts,'Wrap')|np.isin(parts,['Cord','Cuff','Cuff stud']))&(m.v[:,0]>.25)],side=384)
render('hands',hands,side=384)
render('club',[~front],side=640)
