"""Audit the colour that wins the depth test before any resampling or anti-aliasing."""
from pixels4c import *
import zipfile,io

def inspect(pic,tags):
    y,x=np.nonzero(tags)
    box=np.s_[y.min()-2:y.max()+3,x.min()-2:x.max()+3]
    rgb=pic[box]
    cloth=tags[box]>0
    mag=(rgb[:,:,0]==255)&(rgb[:,:,1]==0)&(rgb[:,:,2]==255)
    lum=rgb@[.2126,.7152,.0722]
    ring=np.ones((3,3),bool)
    ring[1,1]=False
    visible=cloth&~mag
    enclosed=nd.convolve(visible.astype('uint8'),ring)==8
    holes=mag&enclosed
    dark=((rgb.max(2)<=25)|(lum<20))&visible
    r,c=np.nonzero(dark)
    neighbours=lum[r[:,None]+np.nonzero(ring)[0]-1,c[:,None]+np.nonzero(ring)[1]-1]
    nearblack=np.zeros_like(dark)
    nearblack[r,c]=(lum[r,c]<.55*np.median(neighbours,1))&(neighbours.min(1)>lum[r,c]*1.2)
    def points(m):
        yy,xx=np.where(m)
        return np.c_[xx+box[1].start,yy+box[0].start,tags[box][m]].tolist()
    return dict(covered=np.bincount(tags[box][visible],minlength=7)[1:].tolist(),
                min_y=float(lum[visible].min()),magenta=points(holes),dark=points(nearblack&enclosed),back=int((mag&cloth).sum()),
                dark_boundary=points(nearblack&~enclosed))

def matrix(key_path='new',folder=proof,tier=0,exposure=1.):
    results={}
    with zipfile.ZipFile(folder/'pixels.zip','w') as archive:
        for l in range(4):
            s=Scene(key_path,l,tier)
            for name,frame in [('Standing',0),('Walking',14),('Attack',42)]:
                s.pose(name,frame)
                batch=[]
                for d in (2,3,5):
                    for a in (-50,-25,0,25,50):
                        pic,tags=s.render(d,a,exposure=exposure)
                        key=f'LOD{l}/{name}_{frame:03d}_{d}m_{a:+d}.png'
                        r=results[key]=inspect(pic,tags)
                        batch.append([len(r[k]) for k in ('magenta','dark','dark_boundary')])
                        buf=io.BytesIO()
                        Image.fromarray(pic).save(buf,format='PNG',compress_level=2)
                        archive.writestr(key,buf.getvalue())
                print(l,name,np.sum(batch,0),flush=True)
    (folder/'pixels.json').write_text(json.dumps(results,indent=2)+'\n')
    assert len(results)==180 and all(not (r['magenta'] or r['dark'] or r['back']) for r in results.values())

if __name__=='__main__':matrix()
