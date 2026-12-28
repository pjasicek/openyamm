"""Front to rear. Use the same height and registration as the gold line."""
from review import *
from scipy.ndimage import distance_transform_edt
v=frames('Standing')[0][0]
for i in range(5):
    image=Image.open(P.parent/f'mm7_m214/native/m214sa{i}.png').convert('RGBA')
    def silhouette(k):
        return np.asarray(render(v,-45*i,480,512,[0,0,.864],1.832,ss=2,visible=k,black=True))<128
    whole=silhouette(active)
    legs=silhouette(mask('Leg.L','Leg.R','Pocket.L','Pocket.R','Pouch','Tooth','Tab'))
    a,b=np.where(whole)[0][[0,-1]]
    h=b-a+1
    spr=image.crop(image.getbbox())
    spr=spr.resize((round(spr.width*h/spr.height),h),Image.Resampling.NEAREST)
    alpha=np.zeros(whole.shape,bool)
    col=(480-spr.width)//2
    alpha[a:b+1,col:col+spr.width]=np.asarray(spr)[:,:,3]>127
    shift=max(range(-85,86),key=lambda j:(np.roll(alpha[80:413],j,axis=1)&whole[80:413]).sum())
    alpha=np.roll(alpha,shift,axis=1)
    distance=distance_transform_edt(~alpha)
    print('sa',i,'height',h,'shift',shift,'tolerance',.02*h)
    for name,l,r in [('hip',.435,.535),('thigh',.535,.645),('knee',.645,.747),('calf',.747,.84)]:
        row=np.arange(len(legs))[:,None]
        area=legs&(row>=a+l*h)&(row<a+r*h)
        err=np.where(area,distance,0)
        q=np.unravel_index(err.argmax(),err.shape)
        print(name,'outermost excess at y,x',*q,'px',round(err.max(),2),'%',round(100*err.max()/h,2))
    if i in (0,4):
        for height in (.57,.62,.68):
            y=round(a+h*height)
            print('row',y,'leg runs',np.flatnonzero(np.diff(legs[y])),'native',np.flatnonzero(np.diff(alpha[y])))
