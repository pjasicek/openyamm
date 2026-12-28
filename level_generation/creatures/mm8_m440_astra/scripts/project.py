"""Register each paintover tile to the guide and project through its depth buffer."""
from view import *
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import minimize
import sys
work=P/'work'
folder=work/'paint'
def align(tile,depth):
    side=len(depth)
    bg=np.median(tile[:6].reshape(-1,3),0)
    mask=nd.binary_closing(np.max(abs(tile-bg),2)>22,iterations=2)
    sil=depth>-1
    def down(x):return nd.gaussian_filter(x.astype('f'),2.6)[::4,::4]
    a,b=down(mask),down(sil)
    def warp(params,img,step):
        sy,sx,y,x=params
        return nd.affine_transform(img,np.diag([sy,sx]),offset=np.array([y,x])/step,order=1)
    def error(q):return np.mean((warp(q,a,4)-b)**2)
    guess=np.array([1.,1.,0.,0.])
    opt=minimize(error,guess,method='Nelder-Mead',options=dict(initial_simplex=np.vstack([guess,guess+np.diag([.035,.035,9,9])]),maxiter=160))
    alpha=warp(opt.x,mask.astype('f'),1)>.55
    score=(sil&alpha).sum()/(sil|alpha).sum()
    print(round(score,3),end=' ',flush=True)
    assert score>.64
    edge=nd.distance_transform_edt(alpha)
    return np.stack([warp(opt.x,x,1) for x in tile.transpose(2,0,1)]+[edge],2).astype('f')
def project(target):
    a=dict(np.load(work/(target+'_samples.npz')))
    face=a['face']
    part=a['part']
    xyz=a['xyz']*.001
    n=a['n']
    color=np.zeros_like(n)
    weight=np.zeros(len(n),'f')
    def sheet(name,select):
        views=dict(np.load(folder/(name+'.npz')))
        depth=views['depth']
        width=depth.shape[-1]
        cols=len(depth)//2
        im=np.asarray(Image.open(folder/(name+'.png')).convert('RGB').resize((width*cols,width*2),Image.Resampling.LANCZOS),'f')
        print(name,end=' ',flush=True)
        for j,(cam,d) in enumerate(zip(views['camera'],depth)):
            x=j%cols*width;y=j//cols*width
            image=align(im[y:y+width,x:x+width],d)
            d=nd.grey_closing(d,size=4)
            ids=np.flatnonzero(select[j//4][face])
            cam=cam.astype('f')
            for offset in range(0,len(ids),160000):
                idx=ids[offset:offset+160000]
                point=xyz[idx].copy()
                normal=n[idx].copy()
                if name=='gear' and j>=4:
                    normal[point[:,0]<0,0]*=-1
                    point[:,0]=abs(point[:,0])
                u,v,z=(point@cam[:3]+cam[3]).T
                co=[v,u]
                near=nd.map_coordinates(d,co,order=1,cval=-99)
                limit=(.013 if target=='body' else .006)+a['level'][face[idx]]*.006
                dot=normal@cam[:3,2]
                angle=np.clip((dot-.08)/.85,0,1)**2
                dist=np.clip(1-abs(z-near)/limit,0,1)
                r,g,b,edge=[nd.map_coordinates(ch,co,order=1) for ch in image.transpose(2,0,1)]
                w=angle*dist*np.clip((edge-.75)/3,0,1)
                w*=np.where((r+g+b)>580,.08,1)
                if name=='hands' or (name=='gear' and j>=4):w*=2
                color[idx]+=np.c_[r,g,b]*w[:,None]
                weight[idx]+=w
        print()
    allparts=np.ones(len(part),bool)
    if target=='body':
        dress=np.isin(part,['Mail','Apron','Belt','Buckle'])
        sheet('body',[~dress])
        sheet('hands',[(np.char.startswith(part,'Digit'+s)|(part=='Palm'+s)) for s in 'RL'])
        sheet('gear',[dress,np.isin(part,['WrapR','WrapL','Cuff','Cord','Cuff stud'])])
    else:sheet(target,[allparts])
    if target=='head':sheet('helmet',[np.isin(part,['Helmet','Horn','Crest','Crest stud'])])
    color/=np.maximum(weight[:,None],1e-8)
    print(target,'direct samples',np.mean(weight>.05),'strong',np.mean(weight>.45))
    assert np.mean(weight>.05)>.40 and np.isfinite(color).all()
    np.savez(work/(target+'_proj.npz'),color=color,weight=weight)
for name in sys.argv[1:]:project(name)
