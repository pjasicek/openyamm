"""Silhouette of the actual reduced mesh, seam and native fabric swatches."""
import json
from clay import surface,tri,clay,np,P,Image
out={}
for i,angle in enumerate([0,180,90,-90],1):
    ref=next((P/'references_hd').glob(f'{i:02}_*.png'))
    mask=Image.open(ref).getchannel('A').point(lambda k:255*(k>127))
    l,t,r,b=mask.getbbox()
    w,h=mask.size
    a=np.deg2rad(angle)
    out[ref.stem]={}
    for key in ['uploaded','v']:
        x,y,z=surface[key].T
        u=x*np.cos(a)+y*np.sin(a)
        scale=(b-t)/np.ptp(z)
        q=np.stack(((l+r)/2+scale*(u-(u.max()+u.min())/2),b-scale*(z-z.min()),np.ones_like(u),np.ones_like(u)),1)
        buf=np.zeros((h,w),'f')
        depth=np.full_like(buf,20)
        p=np.ascontiguousarray(q[tri],np.float32)
        clay(w,h,buf.ctypes.data,depth.ctypes.data,len(tri),p.ctypes.data)
        A=np.asarray(mask)>0
        B=buf>0
        score=float((A&B).sum()/(A|B).sum())
        assert score>=.90
        out[ref.stem][key]=round(score,6)
        if i==1:
            row=int(b-scale*1.401)
            out[ref.stem]['neck_mm_'+key]=round(float(np.ptp(x[np.unique(tri[surface['tag']=='Neck'])][
                np.abs(z[np.unique(tri[surface['tag']=='Neck'])]-1.393)<.006])*1000),2)
            out[ref.stem]['neck_with_braid_mm_'+key]=[round(float(1000*m[row].sum()/scale),2) for m in (A,B)]
for part,tag in [('body','Neck'),('head','Face')]:
    a=np.load(P/f'work/{part}_uv.npz')
    x,y,z=(a['positions'].mean(1)*1000).T
    m=(a['tags']==tag)&(abs(x)<44)&(y<0)&(z>1422)&(z<1442)
    stem='pfem_head' if part=='head' else 'pfem'
    img=np.asarray(Image.open(P/f'textures/{stem}_basecolor.png'))
    u,v=(a['uv'][m].mean(1)*len(img)).astype(int).T
    out[tag]=np.median(img[len(img)-1-v,u],0).tolist()
print(out)
assert np.max(abs(np.subtract(out['Face'],out['Neck'])))<=5
(P/'review/tailoring.json').write_text(json.dumps(out,indent=2))
