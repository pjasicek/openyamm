"""Calibrated albedo views and a 3 m, flat diffuse colour test on the final maps."""
from pigment import *
from texels import sample as atlas
from strips import pose,eye
import clay,colorsys
from scipy.ndimage import map_coordinates
from paint import img
from cameras import bust
review=P/'review/s3b'
def read(key):return np.array(Image.open(tex/f'pmn2{key}.png'))
def stats(rgb):
    lum=rgb@rv.LUMA
    h,s,_=colorsys.rgb_to_hsv(*(rgb.mean(0)/255))
    return np.round([lum.mean(),*np.percentile(lum,[10,90]),h*360,s*100],3)
def compare(ref,actual):
    a=stats(ref)
    b=stats(actual)
    return dict(reference=a.tolist(),paint=b.tolist(),n=[len(ref),len(actual)])
def flat(i):
    im=Image.open(next((P/'references_hd').glob(f'{i:02}*.png')))
    back=Image.new('RGB',im.size,(128,)*3)
    back.paste(im,mask=im.getchannel('A'))
    return np.array(back)
def erode(m):
    return nd.binary_erosion(m,structure=np.ones((3,3)))
def pixels(img,uv):
    ij=(uv*img.shape[1::-1]-.5)[:,::-1].T
    if img.ndim==2:return map_coordinates(img,ij,order=1,mode='nearest',output='f')
    return np.stack([pixels(x,uv) for x in img.transpose(2,0,1)],1)
def rasterize(projected,t,u,w,h,perspective):
    ids=np.broadcast_to(np.arange(1,len(t)+1)[:,None],t.shape)
    p=np.ascontiguousarray(np.dstack([projected,ids]),dtype='f')
    buf=np.zeros((h,w),'f')
    z=np.full_like(buf,20.)
    clay.clay(w,h,buf.ctypes.data,z.ctypes.data,len(t),p.ctypes.data)
    y,x=np.nonzero(buf)
    f=buf[y,x].astype(int)-1
    a,b,c=projected[f].transpose(1,0,2)
    dx,dy=(np.stack([x,y],1)+.5-a[:,:2]).T
    bx,by=(b-a)[:,:2].T
    cx,cy=(c-a)[:,:2].T
    det=bx*cy-cx*by
    r,s=(dx*cy-dy*cx)/det,(dy*bx-dx*by)/det
    weights=np.column_stack([1-r-s,r,s])
    if perspective:weights*=projected[f,:,2]
    weights/=weights.sum(1,keepdims=True)
    uv=np.einsum('ij,ijk->ik',weights,u[f])
    uv[:,1]=1-uv[:,1]
    return y,x,f,uv
def hair():
    head=read('_head_basecolor')
    select=data['head']
    t=tri[select]
    result={}
    for i,(angle,s,c,h,_) in bust.items():
        ref=flat(i)
        H,W=ref.shape[:2]
        theta=np.radians(angle)
        xx,yy,zz=v.T
        q=np.stack([c+s*(cos(theta)*xx+sin(theta)*(yy+27)),h+s*(1800-zz),
                    1+.001*(cos(theta)*(yy+27)-sin(theta)*xx)],1)
        y,x,f,uv=rasterize(q[t],t,data['uv'][select],W,H,False)
        rgb=np.full_like(ref,128)
        rgb[y,x]=np.rint(pixels(head,uv))
        def brown(im):
            return erode((im[:,:,0]<110)&(im[:,:,1]<80))
        m=np.zeros((H,W),bool)
        m[y,x]=np.isin(parts[select][f],['Hair','Brow','Beard','Lash'])
        a=compare(ref[brown(ref)],rgb[brown(rgb)&m])
        print(i,a,flush=True)
        result[i]=a
        Image.fromarray(rgb).resize((540,540),Image.Resampling.LANCZOS).save(scratch/f'bust{i}.png')
    return result

def skin_test(reader=read):
    means={}
    for name in ['head','body']:
        size=1024 if name=='head' else 2048
        f,xyz,inside=atlas(name,size)
        tags=parts[np.load(work/f'{name}_uv.npz')['which']]
        pic=reader('_head_basecolor' if name=='head' else '_basecolor')
        for tag in (['Face','Neck'] if name=='head' else ['Collar','Arm','Hand']):
            ok=inside&(tags==tag)[f]
            x,y,z=xyz[ok].T
            if tag in ('Neck','Collar'):
                m=distance('neck',x,y,z,4)<2
                edge=pic[ok][m].astype(float)
                means[tag]=edge.mean(0)
                print(tag,edge.min(0),edge.max(0))
            else:
                m=(abs(z-1651)<8)&(abs(abs(x)-38)<10)&(y<-99) if tag=='Face' else np.ones(len(x),bool)
                for side in (-1,1):
                    means[tag+str(side)]=pic[ok][m&(side*x>0)].mean(0)
    print(means)
    return {k:x.round(3).tolist() for k,x in means.items()}

def source():
    rgb=np.stack([np.asarray(Image.open(P.parent/f'mm6_pmn2/native_variants/pmn2sta0_{i}.png')) for i in (801,802,803)])
    mask=(rgb[0,:,:,3]>127)&(rgb[0,:,:,:3]!=rgb[1,:,:,:3]).any(-1)
    y,x=np.indices(mask.shape)
    return [rgb[:,erode(mask&m),:3].astype(float) for m in ((y>=51)&(y<=101),(y>=175)&(y<219))]
def lit_median(samples):
    y=samples@rv.LUMA
    return float(np.median(y[y>np.percentile(y,40)]))

def cloth_test():
    q=pose('Standing',0)
    h,w=1160,840
    centre=np.array([0,0,.91])
    d=np.array([0,-3,eye-centre[2]])
    front=clay.unit(d)
    x,y,z=((q-centre-d)@np.array([[1,0,0],np.cross(front,[1,0,0]),-front]).T).T
    scale=h/(2*np.tan(np.deg2rad(26))*z)
    t=clay.tri
    projected=np.stack((w/2+x*scale,h/2-y*scale,-1/z),1)[t]
    u=np.concatenate([data['uv'],np.load(work/'staff_uv.npz')['uv']])
    y,x,f,uv=rasterize(projected,t,u,w,h,True)
    lin=rv.srgb_to_linear(pixels(read('_basecolor'),uv)/255)
    mask=pixels(read('_region_mask')[:,:,0],uv)/255
    tags=np.concatenate((parts,np.repeat('Staff',len(t)-len(tri))))
    tests=[]
    for group in [['Mantle','Hem','Collar'],['Trousers']]:
        ok=np.zeros((h,w),bool)
        ok[y,x]=np.isin(tags[f],group)
        selected=erode(ok)[y,x]
        tests.append(selected)
        print(group,selected.sum(),np.percentile(lin[selected]@rv.LUMA,[0,5,10,25,50,75,90,95,100]))
    a,b=source()
    for r in (a,b):print([stats(c).round(2).tolist() for c in r])
    np.savez(scratch/'meter.npz',lin=lin,mask=mask,tests=tests,x=x,y=y)
    result={}
    for i,(name,ramps) in enumerate(json.loads((tex/'pmn2_ramps.json').read_text())['materials'][0]['ramps'].items()):
        lo,hi=ramps[0]['range']
        indices=clip((lin@rv.LUMA-lo)/(hi-lo),0,1)*15
        rgb=np.stack([np.interp(indices,np.arange(16),v) for v in np.array(ramps[0]['colors']).T],1)
        c=.85*clip(lin+mask[:,None]*(rgb-lin),0,1)
        rgb=np.where(c<.0031308,12.92*c,1.055*c**(1/2.4)-.055)*255
        if i<3:
            result[name]=[compare(r[i],rgb[t]) for r,t in zip((a,b),tests)]
            for row,ref in zip(result[name],(a,b)):row['lit_median']=lit_median(ref[i])
            print(name,[item['paint'] for item in result[name]])
    return result
if __name__=='__main__':
    result={}
    for key,fn in [('cloth',cloth_test),('skin',skin_test),('hair',hair)]:
        if len(sys.argv)==1 or key in sys.argv:
            result=fn()
            (review/f'{key}.json').write_text(json.dumps(result,indent=2))
