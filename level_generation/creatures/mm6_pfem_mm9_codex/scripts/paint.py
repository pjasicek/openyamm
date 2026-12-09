"""Finish the two painted UV sets, project the selected face and restore the thin native circlet."""
from surface import *
from PIL import Image,ImageFilter
from scipy import ndimage
from scipy.interpolate import RBFInterpolator
import json
sys.path.insert(0,str(P.parent/'claude_shared'))
from gutter_fill import pad

a=np.load(P/'work/assembled.npz');v,t=a['v'],a['t']
uv=np.load(P/'work/assembled-layout.npz')['uv'];head=a['head']
out=P/'work/textures';out.mkdir(exist_ok=True)
def raster(faces,size):
    pos=np.zeros((size,size,3),'f4')
    cov=np.zeros((size,size),bool)
    for k in faces:
        tri=uv[k]*size
        lo=np.maximum(np.floor(tri.min(0)).astype(int),0);hi=np.minimum(np.ceil(tri.max(0)).astype(int)+1,size)
        if np.any(hi<=lo):continue
        xa,ya=lo;xb,yb=hi
        yy,xx=np.mgrid[ya:yb,xa:xb]+.5
        a1,b1,c1=tri;ab=b1-a1;ac=c1-a1;den=ab[0]*ac[1]-ab[1]*ac[0]
        if abs(den)<1e-8:continue
        x=xx-a1[0];y=yy-a1[1]
        b=(x*ac[1]-y*ac[0])/den; c=(ab[0]*y-ab[1]*x)/den
        inside=(b>=0)&(c>=0)&(b+c<=1)
        w=np.stack((1-b[inside]-c[inside],b[inside],c[inside]),axis=1)
        pos[ya:yb,xa:xb][inside]=w@v[t[k]]
        cov[ya:yb,xa:xb]|=inside
    return pos,cov

def smooth(a,b,x):
    w=np.clip((x-a)/(b-a),0,1);return w*w*(3-2*w)

def photograph(col,pos,cov):
    # Corresponding frontal landmarks of the actual sculpt and the generated portrait.
    anchors=np.array([
      [-.042,.427,.195,.37],[.034,.427,.825,.37],[-.038,.445,.25,.223],[.031,.445,.80,.223],
      [-.030,.424,.343,.369],[-.021,.424,.405,.369],[-.014,.423,.466,.371],
      [.003,.423,.575,.371],[.0105,.424,.644,.368],[.0165,.424,.69,.367],
      [-.021,.433,.405,.321],[.011,.433,.65,.32],[-.005,.420,.523,.392],
      [-.012,.404,.463,.472],[-.005,.404,.523,.467],[.001,.404,.58,.47],
      [-.017,.3918,.415,.532],[-.005,.391,.526,.537],[.007,.392,.631,.533],
      [-.005,.373,.52,.65],[-.031,.390,.28,.539],[.023,.390,.751,.539],
      [-.040,.405,.225,.462],[.032,.405,.805,.462],[-.005,.447,.524,.23]])
    x,y,z=pos.transpose(2,0,1)
    mid=x+.005
    alpha=smooth(.008,.028,z)*smooth(.369,.384,y)*(1-smooth(.437,.451,y))*(1-smooth(.029,.044,abs(mid)))
    mask=cov&(alpha>.002)
    src=RBFInterpolator(anchors[:,:2],anchors[:,2:],smoothing=2e-7)(pos[mask,:2])
    ref=np.asarray(Image.open(P/'references_hd/paint-face.png').convert('RGB')).astype('f4')
    xy=np.array([src[:,1]*(ref.shape[0]-1),src[:,0]*(ref.shape[1]-1)])
    rgb=np.column_stack([ndimage.map_coordinates(ref[:,:,k],xy,order=1,mode='nearest') for k in range(3)])
    # Keep a trace of the underlying paint where the forehead turns around the temple.
    w=(alpha[mask]*.95)[:,None]; col[mask]=(1-w)*col[mask]+w*rgb
    # The frontal portrait's hair falls behind the jaw. Side-facing cheek texels need side skin, not that hair.
    cheek=smooth(.012,.021,abs(mid))*smooth(.370,.385,y)*(1-smooth(.411,.426,y))*smooth(-.004,.012,z)*cov
    side=cheek>.001
    sx=.685+.038*np.clip((abs(mid[side])-.014)/.027,0,1)
    sy=np.clip(.54-(y[side]-.39)*4.0,.427,.582)
    cxy=np.array([sy*(ref.shape[0]-1),sx*(ref.shape[1]-1)])
    crgb=np.column_stack([ndimage.map_coordinates(ref[:,:,k],cxy,order=1,mode='nearest') for k in range(3)])
    cw=cheek[side,None]
    col[side]=col[side]*(1-cw)+crgb*cw
    # Carry the narrow linen circlet continuously around the hair and over the forehead.
    h=.4455+.075*z
    delta=np.abs(y-h)
    band=(1-smooth(.00115,.0019,delta))*cov
    stripe=np.exp(-((y-h-.00045)/.00055)**2)
    shade=np.clip(col.mean(2)/128,.70,1.10)
    ochre=np.stack((176+35*stripe,136+32*stripe,68+21*stripe),axis=-1)*shade[:,:,None]
    col[:]=col*(1-band[:,:,None])+ochre*band[:,:,None]
    return col

for region,job,size,is_head in [('head','head-paint-v2',1024,True),('body','body-fitted',2048,False)]:
    folder=P/'meshy'/job
    pos,cov=raster(np.flatnonzero(head==is_head),size)
    col=np.array(Image.open(folder/'texture_urls_0_base_color.png').convert('RGB').resize((size,size),Image.Resampling.LANCZOS),dtype='f4')
    if is_head:
        col=photograph(col,pos,cov)
    else:
        hsv=np.asarray(Image.fromarray(col.astype('u1')).convert('HSV'),dtype='f4')
        x,y,z=pos.transpose(2,0,1)
        garment=((y<-.18)|((y>.16)&(y<.32)&(abs(x)<.096)))
        green=garment&cov&(hsv[:,:,0]>36)&(hsv[:,:,0]<108)&(hsv[:,:,1]>27)
        assert np.count_nonzero(green)>18000,'Missing the bodice or hem greens'
        mask=ndimage.gaussian_filter(pad(green.astype('f4'),cov),.65)
        Image.fromarray((mask*255).astype('u1')).resize((1024,1024),Image.Resampling.LANCZOS).convert('RGB').save(out/'garment-mask.png')
        vals=col[green]/255
        linear=np.where(vals<=.04045,vals/12.92,((vals+.055)/1.055)**2.4)
        rng=np.percentile(linear@[.2126,.7152,.0722],[2,98]).tolist()
        (out/'range.json').write_text(json.dumps(rng)+'\n')
    x,y,z=pos.transpose(2,0,1)
    # One skin tone across the neck seam, fading into the face and the open neckline.
    neck=smooth(.280,.335,y)*(1-smooth(.364,.384,y))*(1-smooth(.046,.070,abs(x+.004)))*smooth(-.052,-.030,z)
    # Remove the side-view hair projection below the ears, which looked like a square sideburn.
    jaw=smooth(.022,.038,abs(x+.004))*smooth(.366,.382,y)*(1-smooth(.398,.415,y))*smooth(-.035,-.012,z)
    weight=np.maximum(neck*.95,jaw*.90)*cov
    skin=np.array([185,137,109])[None,None,:]*(.985+.075*np.clip((z+.025)/.083,0,1))[:,:,None]
    col=col*(1-weight[:,:,None])+skin*weight[:,:,None]
    Image.fromarray(pad(np.clip(col,0,255).astype('u1'),cov)).save(out/(region+'.png'))
    cov1=np.asarray(Image.fromarray(cov).resize((1024,1024),Image.Resampling.NEAREST))
    def channel(name, mode):
        return np.asarray(Image.open(folder/f'texture_urls_0_{name}.png').convert(mode).resize((1024,1024),Image.Resampling.LANCZOS))
    rough=channel('roughness','L')
    orm=np.dstack((np.zeros_like(rough),np.maximum(rough,154),np.zeros_like(rough)))
    Image.fromarray(pad(orm,cov1)).save(out/(region+'-orm.png'))
    Image.fromarray(pad(channel('normal','RGB'),cov1)).save(out/(region+'-normal.png'))
    print(region, 'UV coverage',round(float(cov.mean()),3),flush=True)
