"""Calibrated rear hair-only contour and comparisons from the five body cameras."""
from review import *
from sheets import grid,hair
from scipy.ndimage import binary_closing,binary_opening

def rear(project):
    a=np.array(Image.open(P/'references_hd/02_back.png').convert('RGBA'),float)[:400]
    # The green channel separates the tunic from the dark hair. Remove stray wisps.
    mask=(a[:,:,1]-a[:,:,0]<6)&(a[:,:,3]>128)
    mask=binary_opening(binary_closing(mask,iterations=2),iterations=3)
    b=Image.new('L',(1024,400))
    d=ImageDraw.Draw(b)
    uv=project(v)[:,:2]
    for t in tri[tags=='Hair']:d.polygon([tuple(pt) for pt in uv[t]],fill=255)
    collar=256
    def edge(mask):
        x=np.where(mask[collar:].any(0))[0]
        return np.c_[x,len(mask)-1-mask[::-1,x].argmax(0)]
    def width(mask):
        return np.ptp(np.where(mask[collar])[0])+1
    s=np.linalg.norm(np.diff(project([[0,0,0],[1,0,0]])[:,:2],axis=0))
    x,y=edge(mask),edge(np.array(b))
    dist=max(cKDTree(w).query(u)[0].max()/s for u,w in [(x,y),(y,x)])
    ratio=width(np.array(b))/width(mask)
    pic=Image.fromarray(a.astype('uint8')).convert('RGB')
    for line,col in [(x,(0,255,255)),(y,(255,90,35))]:
        for pt in line:pic.putpixel(tuple(pt),col)
    pic.crop((380,215,647,365)).resize((801,450)).save(folder/'hair_edge.png')
    result=dict(row=collar,master_px=int(width(mask)),model_px=int(width(np.array(b))),
                width_delta_pct=round(100*(ratio-1),3),hausdorff_mm=round(dist,3))
    print(result)
    (folder/'hair_edge.json').write_text(json.dumps(result,indent=2))
    assert abs(ratio-1)<=.05 and dist<=15

if __name__=='__main__':
    hair()
    panels=[]
    for i in range(5):
        cx=body[i][-1]
        master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
        src=Image.new('RGB',master.size,(47,53,60))
        src.paste(master,(0,0),master.getchannel('A'))
        # Match the body camera, rendering the close-up at the target resolution.
        angle,pitch,_=body[i]
        p=np.radians(pitch)
        y,x=np.nonzero(np.array(master)[:,:,3]>127)
        z=v[:,2]*np.cos(p)+np.sin(p)*(v[:,1]*np.cos(np.radians(angle))-v[:,0]*np.sin(np.radians(angle)))
        s=(np.ptp(y)+1)/np.ptp(z)
        center_z=(z.max()+(y.min()-210)/s)/np.cos(p)
        if i==2:
            rear(photo(v,angle,1024,420,[0,0,center_z],420/s,pitch,normals=normals)[1])
        pic=photo(v,angle,700,700,[0,0,center_z],420/s,pitch,normals=normals,roll=-1.54 if i==4 else 0)[0]
        panels.extend([(f'{i:02}   Master',src.crop((cx-210,0,cx+210,420)).resize((700,700),Image.Resampling.LANCZOS)),
                       (f'{i:02}   M352',pic)])
    grid('hair_masters',2,panels)
