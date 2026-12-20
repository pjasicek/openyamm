"""Visual and numeric checks of the dyed maps at the requested camera distances."""
from swatches import *
from ramps import maps,looks
import colorsys
out=folder/'s3'
cfg=json.loads((maps/'ramps.json').read_text())
def images():
    def read(name):return np.array(Image.open(maps/name))
    return [(read(p+'_basecolor.png'),read(p+'_mask.png'),cfg['materials'][i]['ramps'])
             for i,p in enumerate(['body','head'])]
def seam(mesh,sets):
    # Project the actual shared ring in the same perspective camera and measure on either side.
    v,t,n,uv,head=mesh
    ids=np.intersect1d(t[head==1],t[head==0])
    x,y,z=v[ids].T
    w,h,span,dist=600,600,490,1500
    im=render(mesh,sets,0,[0,0,1450],span,w,h,look=looks[0],distance=dist)
    im.save(out/'seam.png')
    x=w/2+x*h/span*dist/(dist+y)
    yy=h/2-(z-1450)*h/span*dist/(dist+y)
    k=np.argsort(x[y<0])
    col=np.arange(w//2-43,w//2+44)
    row=np.interp(col,x[y<0][k],yy[y<0][k]).round().astype(int)
    rgb=np.array(im,dtype=float)
    a,b=[rgb[row+s,col] for s in (-1,0)]
    def hue(p):return np.array([colorsys.rgb_to_hsv(*c)[0]*360 for c in p])
    lum=abs((a-b)@[.2126,.7152,.0722])
    hue_diff=abs(hue(a)-hue(b))
    result=dict(columns=len(col),luma=[float(lum.mean()),float(lum.max())],hue=[float(hue_diff.mean()),float(hue_diff.max())])
    print(result,flush=True)
    (out/'seam.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    sets=images()
    mesh=model()
    seam(mesh,sets)
    body=tuple(a[~mesh[-1]] if i else a for i,a in enumerate(mesh))
    grid([(render(body,sets,a,[0,0,1130],700,520,710,looks[0],unlit=True),f'{a}°   /   unlit') for a in (0,35,180)],3,out/'bodice.png')
    grid([(render(mesh,sets,0,[0,0,1490],475,350,460,k,distance=1500),k) for k in looks],3,out/'faces.png')
    grid([(render(mesh,sets,12,[0,0,850],1770,340,603,k),k) for k in looks],3,out/'looks.png')
    ref=Image.open(P/'references_hd/06_head_front.png').convert('RGB').crop((382,250,912,780)).resize((92,92))
    tiles=[]
    for k in looks:
        page=Image.new('RGB',(188,92))
        page.paste(ref)
        page.paste(render(mesh,sets,0,[0,0,1550],210,92,92,k,distance=1500),(96,0))
        tiles.append((page,k))
    grid(tiles,3,out/'faces70.png')
