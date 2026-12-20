"""Mask comparisons. All points from a single A-pose, one camera per master."""
from clay import *
from scipy.ndimage import maximum_filter,minimum_filter

def score(a,b):
    return float((a&b).sum()/(a|b).sum())

def box(mask):
    y,x=np.nonzero(mask)
    return np.array([x.min(),y.min()]),np.array([x.max()+1,y.max()+1])

def full(param,box2):
    az,el,inv,r=param
    c,s=np.cos(np.radians(r)),np.sin(np.radians(r))
    b=np.array([[c,-s,0],[s,c,0],[0,0,1]])@basis(az,el)
    q=project(V,b,[0,0,875],1000/inv if inv else 0)
    xy=q[:,:2]
    low,high=box2
    scale=(high-low)[1]/np.ptp(xy[:,1])
    xy[:]=(xy-.5*(xy.min(0)+xy.max(0)))*scale+(low+high)*.5
    return q,b,scale



def overlay(source,img,red,green):
    background=Image.new('RGB',img.size,(43,51,61))
    background.paste(source,mask=source.getchannel('A'))
    comp=np.array(Image.blend(img,background,.49))
    for mask,color in [(red,(255,126,77)),(green,(69,225,222))]:
        comp[maximum_filter(mask,3)^minimum_filter(mask,3)]=color
    return Image.fromarray(comp)

# The head references are cropped busts. Make a geometric bust cut below the collar.
def crop(i,w,h):
    y,x=np.mgrid[:h,:w]
    if i==7: return (y<1224-.00037*(x-627)**2)&(abs(x-627)<480)
    if i==9: return ((y<1133-.00041*(x-627)**2)|(y<1245-.0016*(x-627)**2-.000000026*(x-627)**4))&(abs(x-627)<523)
    if i==10: return y<1224
    return y<h

if __name__=='__main__':
    quick='quick' in sys.argv
    res={}
    for i in (0,1,2,3,4,6,7,9,10):
        source=master(i)
        mask=np.asarray(source)[:,:,3]>127
        w,h=source.size
        if i<5:
            params=[(-33.75,-2.0183,.20063,-.0438),(-.856,2.536,.01072,-.0533),
                    (180.3191,3.605,.05923,-.098),(79.707,-2.755,.24954,-.2793),
                    (-78.524,7.868,.01728,-.3255)][i]
            q,b,scale=full(params,box(mask))
            settings=dict(view=list(params),scale=float(scale))
        else:
            q,b=bust(i)
            settings=dict(view=cams[i])
        if quick: img,z=render(q,b,w,h,ss=1)
        else: img,z=render(q,b,w,h)
        silhouette=np.asarray(Image.fromarray(z<1e5).resize((w,h)))&crop(i,w,h)
        img.paste((43,51,61),(0,0,w,h),Image.fromarray(~crop(i,w,h)))
        settings['iou']=score(mask,silhouette)
        if i>=6:
            y={6:850,7:746,9:658,10:775}[i]
            settings['above_chin']=score(mask[:y],silhouette[:y])
        print(i,settings,flush=True)
        res[i]=settings
        pair=overlay(source,img,mask,silhouette)
        if quick:
            pair.resize((w//2,h//2)).save(W/f'overlay{i}.png')
            img.resize((w//2,h//2)).save(W/f'clay{i}.png')
        else:
            pair.save(out/f'overlay_{i:02d}.png')
            img.save(out/f'clay_{i:02d}.png')
    (W/'views.json').write_text(json.dumps(res,indent=2))
