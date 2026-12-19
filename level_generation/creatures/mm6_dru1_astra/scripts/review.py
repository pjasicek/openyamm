"""Paired art and pose review. Millimetres in Blender, camera inputs in metres."""
import sys,json,ctypes as C
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
P=Path(__file__).resolve().parents[1]
w=P/'work'
out=P/'review'
s=np.load(w/'surface.npz')
V,T,G,N,tone=[s[k] for k in ('v','tri','tag','normals','tone')]
stats=json.loads((w/'mesh.json').read_text())
draw=C.CDLL(str(w/'clay.so')).drawClay
draw.argtypes=[C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
draw.restype=None
bg=(49,54,60)

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def normals(v,t,labels):
    a,b,c=v[t].transpose(1,0,2)
    raw=unit(np.cross(b-a,c-a))
    _,i=np.unique(labels,return_inverse=True)
    _,ix=np.unique(t+i.reshape(-1,1)*100000,return_inverse=True)
    n=np.zeros((ix.max()+1,3))
    np.add.at(n,ix.ravel(),np.repeat(raw,3,axis=0))
    return unit(n)[ix.reshape(t.shape)]
def camera(v,angle=0,center=(0,0,.843),up=(0,0,1),dist=None):
    if np.isscalar(angle):
        a=np.radians(angle)
        front=np.array([np.sin(a),-np.cos(a),0])
    else:front=unit(np.array(angle))
    right=unit(np.cross(up,front))
    basis=np.array([right,np.cross(front,right),front])
    q=(v-center)@basis.T
    if dist:q[:,:2]*=dist/(dist-q[:,2:])
    return q,basis
def paint(q,basis,scale,cx,cy,width,height,v=V,t=T,g=G,n=N,grey=tone,keep=None,aa=2,colors=None,checker=None):
    if n is None:n=normals(v,t,g)
    if keep is not None:t,n,grey=t[keep],n[keep],grey[keep]
    p=q.copy()
    p*=np.array([scale,-scale,-1])
    p+=[cx,cy,6]
    shade=n@basis.T
    key=np.maximum(0,shade@unit(np.array([-.52,.67,.67])))
    rim=np.maximum(0,shade@unit(np.array([.78,.44,-.62])))
    fill=np.maximum(0,shade[:,:,2])
    light=(52+126*key+64*rim**2+43*fill)*(grey[:,None]/.42)**.44
    data=np.ascontiguousarray(np.dstack((p[t]*[aa,aa,1],light)),np.float32)
    img=np.zeros((height*aa,width*aa),np.float32)
    z=np.full_like(img,20.)
    draw(width*aa,height*aa,img.ctypes.data,z.ctypes.data,len(t),data.ctypes.data)
    for size in (3,10,23):
        for d in (-size,size):
            for axis in (0,1):
                gap=z-np.roll(z,d,axis)
                img-=np.clip(gap*950,0,5)*(gap<.18)
    img=np.maximum(img,24)
    pix=np.where(z[:,:,None]<19,img[:,:,None]*np.float32([1,.986,.96]),np.float32(bg))
    if checker is not None:
        parity=np.zeros_like(img,dtype=np.int32)
        for channel in checker.transpose(2,0,1):
            data[:,:,3]=channel
            uv=np.zeros_like(img)
            depth=np.full_like(img,20.)
            draw(width*aa,height*aa,uv.ctypes.data,depth.ctypes.data,len(t),data.ctypes.data)
            parity+=np.floor(uv).astype(np.int32)
        tiles=np.array([[.25,.40,.48],[1.14,1.05,.87]],np.float32)
        pix=np.where(z[:,:,None]<19,img[:,:,None]*tiles[parity%2],np.float32(bg))
    if colors is not None:
        data[:,:,3]=np.arange(len(t))[:,None]
        ids=np.zeros_like(img)
        depth=np.full_like(img,20.)
        draw(width*aa,height*aa,ids.ctypes.data,depth.ctypes.data,len(t),data.ctypes.data)
        pix=np.where(z[:,:,None]<19,img[:,:,None]*colors[np.rint(ids).astype(int)]/205,np.float32(bg))
    im=Image.fromarray(np.uint8(np.clip(pix,0,255)))
    if aa>1:im=im.resize((width,height),Image.Resampling.LANCZOS)
    coverage=(z<19).reshape(height,aa,width,aa).sum(axis=(1,3))
    return im,coverage>=(aa*aa+1)//2,p
def mosaic(images,cols,name,labels=()):
    width,height=images[0].size
    im=Image.new('RGB',(width*cols,height*((len(images)+cols-1)//cols)),bg)
    for j,pic in enumerate(images):
        x,y=j%cols*width,j//cols*height
        im.paste(pic,(x,y))
        if labels:ImageDraw.Draw(im).text((x+10,y+8),labels[j],font=ImageFont.truetype('DejaVuSans.ttf',14),fill='white')
    im.save(out/(name+'.png'))
def view(a,c,span,size=(400,480),keep=None,v=V,up=(0,0,1),dist=None,**kw):
    q,b=camera(v,a,c,up,dist)
    return paint(q,b,size[1]/span,size[0]/2,size[1]/2,*size,keep=keep,v=v,**kw)[0]
bust={6:(0,2.67,628,89,1154),7:(24,2.82,607.8,42,1177),8:(80.04,2.792,608.45,66.45,1172),
      9:(180,2.954,627,116,1145),10:(-79.586,2.8369,658.33,52.82,1177)}
projections={}
hood_first=T[G=='Hood'].min()
hood_last=T[G=='Roll'].max()
def compare(draft):
    import features,fairing,tailoring
    detailed=fairing.pairs(V,T,G,set(map(tuple,s["sharp"])))
    stats["all_same_material_dihedrals"]=fairing.angles(V,T,detailed)
    features.panel(V,T,G,stats,json.loads((w/'sections.json').read_text()))
    features.jaw(V,T,G,stats)
    pairs=[]
    for f in sorted((P/'references_hd').glob('*.png')):
        i=int(f.name[:2])
        ref=Image.open(f).convert('RGBA')
        width,height=ref.size
        mask=np.asarray(ref)[:,:,3]>127
        art=Image.new('RGB',ref.size,bg)
        art.paste(ref,mask=ref.getchannel('A'))
        yy,xx=np.where(mask)
        keep=None
        if i<6:
            a=np.radians([-24,-.69,180,90,-92.5][i])
            el=np.radians([0,-7.42,-2.5,-4,5][i])
            q,b=camera(V,[np.sin(a)*np.cos(el),-np.cos(a)*np.cos(el),np.sin(el)],(0,0,.843),dist=[None,6.78,None,None,5][i])
            scale=(np.ptp(yy)-(7 if i==2 else 0))/np.ptp(q[:,1])
            cx=(xx.min()+xx.max()-scale*(q[:,0].min()+q[:,0].max()))/2
            cy=yy.min()+scale*q[:,1].max()
            if i==3:cx=511
            if i==2:cx,cy=cx+.5,cy-3
            limit=height
        else:
            a,scale,cx,cy,limit=bust[i]
            el=np.radians({7:7,8:-9.65,10:2.505}.get(i,0))
            a=np.radians(a)
            q,b=camera(V,[np.sin(a)*np.cos(el),-np.cos(a)*np.cos(el),np.sin(el)],(0,0,1.686),dist={8:36.5,10:4.765}.get(i))
            if i in (8,10):
                roll=np.radians(.345 if i==8 else -1.565)
                matrix=np.array([[np.cos(roll),np.sin(roll),0],[-np.sin(roll),np.cos(roll),0],[0,0,1]])
                q,b=q@matrix,matrix.T@b
            scale*=1000
            # The front busts stop at the hair curtains. The side and rear studies include cape.

        im,occ,p=paint(q,b,scale,cx,cy,width,height,keep=keep,aa=1 if draft else 2)
        tailoring.measure(i,ref,p,stats)
        if i>=6:
            full=occ.copy()
            full[limit:]=False
            stats.setdefault('with_shoulders_iou',{})[i]=float((mask&full).sum()/(mask|full).sum())
        if i in (1,2,3,4) and not draft:
            # Check sensitivity to rasterisation on the narrow arm / cloak gaps.
            _,center_mask,_=paint(q,b,scale,cx,cy,width,height,aa=1)
            stats.setdefault('pixel_center_iou',{})[i]=float((mask&center_mask).sum()/(mask|center_mask).sum())
        if i>=6 and not draft:
            im.resize((560,560),Image.Resampling.LANCZOS).save(w/f'full_{i}.png')
        if i in (6,7,9,10):
            # The portraits stop at a sloping bust cut below the hood.
            y0=round(cy+scale*(.272 if i in (7,10) else .235))
            l,r,end_l,end_r={6:(-90,90,-102,102),7:(-141,138,-137,134),
                              9:(-112,112,-158,158),10:(-104,102,-80,141)}[i]
            l0,r0,l1,r1=[round(cx+scale*u/1000) for u in (l,r,end_l,end_r)]
            crop=Image.new('1',im.size)
            pen=ImageDraw.Draw(crop)
            pen.polygon([(0,y0),(l0,y0),(l1,limit),(0,limit)],fill=1)
            pen.polygon([(width,y0),(r0,y0),(r1,limit),(width,limit)],fill=1)
            # Leave the hood and the rolled edge intact where they overhang the bust.
            hood=(T.min(1)>=hood_first)&(T.max(1)<=hood_last)
            head,shape,_=paint(q,b,scale,cx,cy,width,height,keep=hood|((G=='Hair')&(i!=7)),aa=1 if draft else 2)
            im.paste(head,(0,0),crop)
            mask_crop=np.asarray(crop)
            occ[mask_crop]=shape[mask_crop]
        im.paste(bg,(0,limit,width,height))
        occ[limit:]=False
        score=(mask&occ).sum()/(mask|occ).sum()
        print(i,round(score,5),round(cx,2),round(scale,3))
        stats.setdefault('iou',{})[i]=float(score)
        if i>=6:
            projections[i]=p[:,:2]
            features.check(i,p[:,:2],stats,im,art,occ,None if draft else out)
            pairs.extend(x.convert('L').convert('RGB').resize((464,464),Image.Resampling.LANCZOS) for x in (art,im))
        if draft:
            im.resize((width//2,height//2)).save(w/f'd{i}.png')
            diff=np.zeros((height,width,3),np.uint8)
            diff[mask]=[235,110,93]
            diff[occ]=[40,195,255]
            diff[mask&occ]=[94,94,94]
            Image.fromarray(diff).resize((width//3,height//3)).save(w/f'e{i}.png')
        else:
            im.resize((width//2,height//2),Image.Resampling.LANCZOS).save(out/f'clay_{i:02}.png')
            Image.blend(im,art,.5).resize((width//2,height//2),Image.Resampling.LANCZOS).save(out/f'overlay_{i:02}.png')
    (w/'points.json').write_text(json.dumps({i:{k:q[v].round(1).tolist() for k,v in stats['landmark_vertices'].items()} for i,q in projections.items()},indent=1))
    if not draft:
        mosaic(pairs,2,'head_pairs')
        stats['trials']=json.loads((w/'trials.json').read_text())
        (out/'gate.json').write_text(json.dumps(stats,indent=2,default=float))
if __name__=='__main__':compare('draft' in sys.argv)
