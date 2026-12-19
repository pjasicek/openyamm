"""Visible material tests from the same z buffer and cameras as the likeness comparisons."""
from review import *
from PIL import ImageDraw

def rays(p,size):
    data=np.ascontiguousarray(np.dstack((p[T],np.broadcast_to(np.arange(1,len(T)+1)[:,None],T.shape))),np.float32)
    pixels=np.zeros(size[::-1],np.float32)
    depth=np.full_like(pixels,20)
    draw(*size,pixels.ctypes.data,depth.ctypes.data,len(T),data.ctypes.data)
    idx=pixels.round().astype(int)-1
    tag=G[idx].astype('U16')
    tag[idx<0]=''
    tag[(T[idx].min(-1)>=hood_first)&(T[idx].max(-1)<=hood_last)]='Hood'
    return tag

def hair_master(ref):
    # Trace the two visible boundaries and the arched parting of 06. The hood is green.
    m=Image.new("1",ref.size)
    ImageDraw.Draw(m).polygon([(270,1154),(283,967),(279,790),(307,634),(328,535),
        (406,401),(492,274),(560,196),(628,170),(700,191),(754,260),(835,397),
        (904,498),(945,630),(955,780),(936,916),(992,1060),(974,1154),
        (726,1154),(735,1041),(725,902),(724,762),(760,609),(793,507),
        (753,421),(729,308),(693,291),(637,326),(585,292),(549,308),
        (537,373),(498,447),(460,505),(480,605),(507,731),(517,832),
        (493,949),(526,1060),(526,1154)],1)
    return np.asarray(m)

def measure(i,ref,p,stats):
    if i not in (2,3,6,8,10):return
    tag=rays(p,ref.size)
    mask=np.array(ref)[:,:,3]>127
    if i in (2,3):
        model=tag!=''
        yy,xx=np.where(mask)
        # Compare the exposed shoulder contour as it turns into the upper arm.
        # Only the exposed shoulder. The higher contour belongs to the hood and the
        # lower one to the bare arm. In profile the shoulder is on the rear edge.
        from scipy.ndimage import distance_transform_edt,binary_erosion
        contours=[m^binary_erosion(m) for m in (model,mask)]
        yy,xx=np.indices(mask.shape)
        crop=((yy>=284)&(yy<318)) if i==2 else ((yy>=320)&(yy<=380)&(xx>530))
        err=[distance_transform_edt(~edge)[crop&other].max() for edge,other in (contours,contours[::-1])]
        stats.setdefault('shoulder_px',{})[i]=round(float(max(err)),3)
        print('shoulder',i,max(err))
        return
    hair=tag=='Hair'
    if i==6:
        ref_hair=hair_master(ref)
        hair[1154:]=False
        hair[:89]=False
        area=hair.sum()/ref_hair.sum()
        stats['hair_area_ratio']=float(area)
        print('hair ratio',area)
    errors=np.zeros(tag.shape,bool)
    torc=T[(G=='Gold')&(V[T,2].mean(1)>1.30)&(abs(V[T,0].mean(1))<.12)]
    limit=int(p[torc,1].min())
    print('torc',i,limit)
    throat=0
    for y in range(315,limit):
        for side in (-1,1) if i==6 else (1 if i==8 else -1,):
            row=tag[y,::side]
            if i==6:
                start=np.where(row=='Face')[0]
                if not start.size:continue
                lo=start[-1]
                end=np.where(row[lo:]=='Hair')[0]
                if not end.size:continue
                hi=lo+end[0]
                gaps=np.isin(row,['Neck','Hood','Lining','Skin'])
                # The throat within 35 mm of centre is visible under the chin in 06.
                # Retain this count separately and test the cheeks all the way to the torc.
                centre=(abs(np.arange(len(row))-len(row)/2)<35*2.67)&(row=='Neck')&(y>=670)
                throat+=int(centre[lo:hi].sum())
                gaps[centre]=False
            else:
                h=np.where(row=='Hair')[0]
                edge=np.where(row=='Hood')[0]
                if not len(h) or not len(edge):continue
                hi=edge[-1]
                if not np.any(h<hi):continue
                lo=h[h<hi][-1]
                gaps=np.isin(row,['Neck','Lining','Skin',''])
            errors[y,::side][lo:hi]=gaps[lo:hi]
    if i==6:stats['visible_throat_below_chin_px']=throat
    print('ray',i,errors.sum(),'central throat',throat)
    stats.setdefault('ray_leak_pixels',{})[i]=int(errors.sum())
    diag=np.zeros((*mask.shape,3),np.uint8)
    diag[tag!='']=[150,143,122]
    diag[tag=='Hood']=[33,83,56]
    diag[hair]=[94,59,46]
    if i==6:diag[ref_hair^hair]=[210,156,62]
    diag[errors]=[255,22,22]
    Image.fromarray(diag).resize((540,540)).save(w/f'ray{i}.png')
