"""Silhouette registration and depth-gated reprojection adapted from m422."""
from views import *
import raster
from scipy import ndimage as nd
from scipy.optimize import minimize
from scipy.spatial import cKDTree
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def fit(im,sil):
    a=A(im,dtype='f4')
    bg=np.median(np.vstack([a[:5].reshape(-1,3),a[-5:].reshape(-1,3)]),axis=0)
    fg=nd.binary_fill_holes(nd.binary_opening(abs(a-bg).max(2)>17,iterations=2))
    down=lambda a:nd.gaussian_filter(a.astype('f4'),2)[::5,::5]
    src,dst=down(fg),down(sil)
    def warp(p):
        shift,scale=p[:2],p[2:]
        M=np.diag(scale)
        return M,(1-scale)*np.array(src.shape)/2+shift
    def cost(p):
        m,t=warp(p)
        return np.mean((nd.affine_transform(src,m,t,order=1)-dst)**2)
    start=np.array([0.,0.,1.,1.])
    opt=minimize(cost,start,method='Nelder-Mead',bounds=[(-24,24),(-24,24),(.84,1.16),(.84,1.16)],
        options=dict(initial_simplex=np.vstack([start,start+np.diag([2,2,.03,.03])]),maxiter=170))
    m,t=warp(opt.x)
    align=lambda a:nd.affine_transform(a,m,t*5,order=1,mode='nearest')
    fg=align(fg*1.)>.5
    iou=(fg&sil).sum()/(fg|sil).sum()
    assert iou>.30,(iou,opt.x)
    img=np.stack([align(c) for c in a.transpose(2,0,1)],-1)
    ids=nd.distance_transform_edt(~nd.binary_erosion(fg,iterations=3),return_distances=False,return_indices=True)
    return img[tuple(ids)],iou
def project(which,N):
    r=raster.load(which,N)
    own=r['part']>=0
    x=r['pos'][own]; normals=r['nor'][own]; fid=r['part'][own]
    total=np.zeros(len(fid),'f4')
    tex=np.zeros((len(fid),3),'f4')
    detail=np.zeros_like(total)
    for name in (['head','mane'] if which=='Head' else ['body','gear','hands','thumbs','feet']):
        w,h,n=layout(name)
        im=Image.open(R/('body_b2.png' if name=='body' else name+'.png')).convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
        for i,(mask,a,e,p,diam,res,width) in enumerate(studies[name]):
            left=sum(k[-1] for k in studies[name][:i%n])
            top=i//n*res
            panel=im.crop((left,top,left+width,top+res))
            right,up,d=fast.view_axes(a,e)
            px=lambda q: (q-p)@np.column_stack([right,-up])*res/diam+[width*.5,res*.5]
            z=np.full((res,width),-9.,'f4')
            T=pos[tri[mask]]
            front=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])@d>0
            dep=(T[front]-p)@d
            for j,y,x0,b in raster.tri_raster(px(T[front]),res,width,0):
                z[y,x0]=np.maximum(z[y,x0],b@dep[j])
            z=nd.grey_closing(z,(3,3))
            sil=z>-5
            arr,iou=fit(panel,sil)
            Image.fromarray(arr.astype('u1')).save(O/f'al_{name}{i}.png')
            ids=np.flatnonzero(mask[fid])
            xy=px(x[ids])
            co=[xy[:,1]-.5,xy[:,0]-.5]
            sample=lambda m:nd.map_coordinates(m,co,order=1,mode='nearest')
            vis=abs((x[ids]-p)@d-sample(z))<diam*.006
            edge=nd.maximum_filter(z,3)-nd.minimum_filter(z,3)
            safe=nd.distance_transform_edt((edge<diam*.025)&sil)
            wt=vis*ss(.15,.80,normals[ids]@d)*ss(.6,4,sample(safe))
            if name in ('hands','feet','mane'):wt*=3
            # The side studies crop through the thumb. Keep the thumb paint around the web.
            across=abs(x[ids,0])
            thumb=ss(.348,.315,across)*ss(.820,.865,x[ids,2])
            if name=='thumbs':wt*=6*thumb
            if name in ('body','hands'):
                wt*=1-thumb*thumbs[fid[ids]]
            val=np.stack([sample(c) for c in arr.transpose(2,0,1)],1)
            grey=arr.mean(2)
            detail[ids]+=wt*sample(grey-nd.gaussian_filter(grey,6))
            tex[ids]+=wt[:,None]*val
            total[ids]+=wt
            print(name,i,'silhouette IoU',round(float(iou),4),'texels',sum(wt>.1),flush=True)
    tex/=np.maximum(.001,total[:,None])
    detail/=np.maximum(.001,total)
    used=total>.12
    painted=used.copy()
    # Fill blind areas from nearby paint on the same material.
    for m in np.unique(mats):
        k=mats[fid]==m
        source=np.flatnonzero(k&used)
        ix=np.flatnonzero(k&~used)
        if not len(ix):continue
        if not len(source):
            tex[ix]=(np.array(palette[m])**.455)*255
            continue
        tree=cKDTree(x[source])
        dist,j=tree.query(x[ix],workers=4)
        tex[ix]=tex[source[j]]
        detail[ix]=detail[source[j]]
        painted[ix]=dist<.012
    print(which,'visible',round(100*used.mean(),2),'within 12mm',round(100*painted.mean(),2))
    for label,field in [('cover',np.minimum(1,total)*255),('paint',tex)]:
        img=np.zeros(own.shape+field.shape[1:],'u1')
        img[own]=np.clip(field,0,255)
        Image.fromarray(img).save(OUT/(which+'_'+label+'.png'))
    np.savez(O/(which+'.npz'),tex=tex,detail=detail,used=used)
if __name__=='__main__':
    project('Head',1024)
    project('Body',2048)
