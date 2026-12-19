"""Restore variation from the draw and intact sections of masters 01 and 02 at 4K."""
from paint_detail import *

face,pos,inside=sample('body',4096)
raw=np.asarray(load('base_color').convert('RGB'),'f')
lum=raw@Y
base=Image.open(w/'s3_body/textures/dru1_basecolor.png').convert('RGB')
rgb=np.array(base.resize((4096,4096),Image.Resampling.BICUBIC),'f')

def group(*keys):return np.isin(tags,keys)[face]
def zone(*keys):return np.isin(regions,keys)[face]

def ranks():
    m=zone('scales')
    x,y,z=pos[m].T
    # One projection on both sides of the hip/panel joint, including the leather return.
    a=np.arctan2(x,-y)
    u=x/16.8
    u+=smooth((abs(a)-.86)/.65)*(21*a/np.pi-u)
    v=(1000-z)/27.5
    i,j=np.rint(u),np.floor(v+.59)
    col=(i.astype(int)+1)%4
    row=j.astype(int)%2
    sx=np.array([[489,502.5,516.5,531],[488,502,516,531]],'f')[row,col]
    sy=625.5+26*row
    art=sample_art(1,sx+(u-i)*14.4,sy+(v-j)*25.8)
    l=art@Y
    # Keep the intact lip, shadow and bright copper pin together in the same patch.
    shade=nd.gaussian_filter(np.clip(lum,12,56),17)[m]
    value=np.maximum(2,l-14)*(1+.0012*(shade-32))
    # The loose panel casts an angular shadow across the continuous hip pattern.
    # Roll its value off by complete cells along the top row and the two edges.
    panel=tags[face[m]]=='Panel'
    edge=np.interp(z,[883,941,982,1030],[59,75,94,100])-abs(x)
    top=996+abs(x)*.33-z
    fade=smooth((31-np.minimum(edge,top))/32)
    value*=1-.27*panel*fade
    copper=smooth((l-99)/92)
    c=blend(art,art*[1.04,.99,.97],copper)
    leather=art*.28+(art@Y)[:,None]*[1.13,.613,.424]
    rgb[m]=tone(blend(leather,c,copper),value)
    residual=rgb[m]-nd.gaussian_filter(rgb,(1.13,1.13,0))[m]
    rgb[m]=np.clip(rgb[m]+.72*residual,2,255)
    rgb[m]*=42/(rgb[inside&m]@Y).mean()

def flesh():
    m=zone('skin')
    x,y,z=pos[m].T
    tag=tags[face[m]]
    r,g,b=raw[m].T
    good=smooth((r-197)/23)*smooth((b-111)/17)*smooth((g-b-12)/12)
    l=lum[m]
    c=rgb[m]
    c=tone(c,np.clip(c@Y,161,175))
    delta=np.zeros_like(l)
    warmth=np.zeros_like(l)
    for k,mid in [('Arm',185),('Skin',185),('Leg',186),('Hand',178),('Nail',172)]:
        pick=tag==k
        delta[pick]=good[pick]*np.clip((l[pick]-mid)*1.44,-9,7)
    leg=tag=='Leg'
    # Sample the lit thigh and knee from 01, extending its side tones around the calf.
    sx=abs(x[leg])-102
    sy=np.interp(z[leg],[400,508,680,944],[1030,957,838,688])
    photo=np.asarray(Image.open(next((P/'references_hd').glob('01*'))).convert('RGB'),'f')@Y
    center=np.interp(sy,[688,870,945,1030],[407,422,431,419])
    width=np.interp(sy,[688,810,905,953,1030],[35,34,25,20,19])
    px=center-width*np.tanh(sx*1.12/width)
    patch=nd.map_coordinates(nd.gaussian_filter(photo,2.4),[sy,px],order=1)
    # Keep pores in scale when the projected sides turn away from the camera.
    uv=[775+mirror(sy-783+.15*sx,89),427+mirror(.91*sx+.15*y[leg],24)]
    detail=nd.map_coordinates(photo-nd.gaussian_filter(photo,4),uv,order=1)
    front=smooth((-y[leg]+14)/57)*smooth((z[leg]-535)/155)
    # A frontal reference exaggerates side and knee contrast under a second light.
    delta[leg]+=(.48+.65*front)*np.clip(patch-191,-21,18)
    delta[leg]+=(.54+.83*front)*np.clip(detail,-9,9)
    knee=np.exp(-((z-520)/52)**2)*smooth((-y+18)/53)
    elbow=np.exp(-((z-1106)/44)**2)*(tag=='Arm')
    warmth+=.85*knee+.78*elbow
    chest=(tag=='Skin')&(y<0)
    sx=np.clip(x[chest]*.87,-41,41)
    sy=1432-.84*z[chest]
    width=np.interp(sy,[273,307,365,426,464],[23,31,20,10,3])
    patch=sample_art(1,512+np.clip(sx,-width,width),np.clip(sy,282,464))@Y
    delta[chest]+=.63*smooth((-y[chest]-15)/64)*np.clip(patch-201,-22,13)
    # The previous palm grade contains the joint creases. Fade the two ends of each arc.
    hand=tag=='Hand'
    c[hand]=blend(c[hand],tone(raw[m][hand],np.full(hand.sum(),169)),.5*good[hand])
    c[hand]=tone(c[hand],.5*(rgb[m][hand]@Y)+84.5)
    nails=tag=='Nail'
    c[nails]=np.median(c[hand],axis=0)
    delta[nails]*=.24
    for ids in components('Nail'):
        pick=np.isin(T[body['which'][face[m]],0],ids)&nails
        p=V[ids]*1000
        axes=np.linalg.svd(p-p.mean(0),full_matrices=False)[2][:2].T
        a=p@axes
        local=pos[m][pick]@axes-(a.max(0)+a.min(0))/2
        radius=np.linalg.norm(local/(np.ptp(a,axis=0)*[.43,.41]),axis=1)
        fill=smooth((1-radius)*6)
        c[pick]+=fill[:,None]*[13,2,16]-np.exp(-((radius-.95)/.095)**2)[:,None]*[25,29,25]
    delta*=1-.88*np.exp(-((z-940)/21)**2)*(abs(x)>290)
    c=tone(c,c@Y+delta)
    c+=warmth[:,None]*[6,-5,-4]
    wrist=np.exp(-((z-940)/25)**2)*(abs(x)>299)
    rgb[m]=blend(c,np.array([221,158,116]),wrist)
    for k in ('Leg','Arm','Skin','Hand'):
        pick=group(k)
        rgb[pick]*=(169 if k=='Leg' else 168.5)/(rgb[pick&inside]@Y).mean(0)

def hides():
    for part in ('Boot','Cuff','Belt','Bracer'):
        m=group(part)
        x,y,z=pos[m].T
        if part=='Boot':
            sx=400+mirror((116-abs(x))*.63,21)
            sy=np.clip(1459-.925*z,1158,1440)
            patch=sample_art(1,sx,sy)@Y
            mid=sample_art(1,np.full_like(sx,395),sy)@Y
            # Preserve the diagonal ankle wrinkles while darkening the bright central seam.
            relief=(patch-68)*.48-.09*(mid-68)
            relief-=smooth((2.3-abs(sx-399))/.85)*13
            relief-=smooth((41-z)/19)*15
        elif part=='Belt':
            patch=sample_art(1,476+mirror(92*np.arctan2(x,-y),6.5),529+mirror(.78*(1072-z),22))@Y
            relief=1.14*(patch-np.mean(patch))
        else:
            patch=sample_art(1,413+mirror(.85*x+.59*y,10),1218+mirror(z*.87,61))@Y
            relief=.68*(patch-np.mean(patch))
        valid=smooth((raw[m,0]-70)/20)*smooth((63-lum[m])/12)
        detail=np.clip(lum[m]-45,-7,14)*valid
        # The draw lights the stitching from below. Keep its relief as an incision.
        detail=np.where(detail>4,4-1.6*(detail-4),detail)
        l=56+np.clip(relief,-23,27)+detail
        c=blend(np.broadcast_to(np.array([101,43,30]),(len(x),3)),raw[m]+[-4,8,24],valid*.58)
        if part=='Boot':c[:,2]+=2
        rgb[m]=tone(c,l)
        rgb[m]*=(55 if part=='Belt' else 56)/(rgb[inside&m]@Y).mean()
    m=zone('sole')
    rgb[m]=tone(raw[m],np.clip(lum[m]-4,12,26))

def inlay():
    m=zone('gold','studs')
    x,y,z=pos[m].T
    ids=T[body['which'][face[m]],0]
    value=95+.37*np.clip(lum[m]-155,-112,82)
    value[tags[face[m]]=='Scroll']=158
    value[(tags[face[m]]=='Armlet')&(abs(x)<60)]=43
    value[(tags[face[m]]=='Armlet')&(abs(x)>130)]=32+.58*lum[m][(tags[face[m]]=='Armlet')&(abs(x)>130)]
    # Parameter across the trim, from the actual shared edge. Use it for both sides
    # of the dark hairline so the line stays straight through diagonal chart boundaries.
    field=np.zeros((len(V),2),'f')
    for island in components('Gold'):
        p=V[island]*1000
        center=p.mean(0)
        use=np.isin(ids,island)&(tags[face[m]]=='Gold')
        if len(island)==9:
            a,b,h=center
            lateral=(abs(x[use])-abs(a))*(-b)+(y[use]-b)*abs(a)
            sx=454+np.clip(lateral/np.hypot(a,b)*.88,-13,13)
            sy=528+np.clip((h-z[use])*1.04,-15,15)
            value[use]=np.clip(.93*(sample_art(1,sx,sy)@Y)-10,26,202)
        elif len(island)==56:
            radius=np.hypot(x[use],z[use]-1072)
            value[use]=np.interp(radius,[25,28,30,33,35],[44,104,161,123,55])+.72*(z[use]-1072)
        else:
            # The ring indices need not be contiguous. Locate shared boundaries by topology.
            if len(island)==60:
                rings=np.array(sections['belt'])
                field[np.intersect1d(island,rings[[2,4]]),0]=1
                field[np.intersect1d(island,rings[[1,5]]),1]=1
            elif len(island)==30:
                field[island]=0
                order=p[:,2]+np.sign(center[0])*np.where(center[2]>1130,.31,.61)*p[:,0]
                field[island,0]=1-(order-order.min())/np.ptp(order)
                field[island,1]=1-field[island,0]
            elif len(island)==48:
                field[island[:32],1]=1
                field[island[32:],0]=1
    a,b=interp(body,face,pos,m,field).T
    trim=(tags[face[m]]=='Gold')&((a+b)>.001)
    # Read a straight cross section from the centre of the torc. Follow the
    # curve of the master before sampling its chipped edges.
    offset=mirror(.72*x[trim]+.53*y[trim],15)
    height=np.where((z[trim]<1072)&(abs(x[trim])<131),1-a[trim],a[trim])
    patch=sample_art(1,512+offset,267.8+6.6*height-.0045*offset**2)@Y
    value[trim]=.65*patch+12+np.clip(lum[m][trim]-176,-40,40)*.075
    value[trim]*=1-.5*smooth((a[trim]-.84)/.14)
    value[tags[face[m]]=='Stud']=127
    # Isolate glints and pits on the scroll without another painted boss.
    wear=lum[m]-nd.gaussian_filter(lum,2.1)[m]
    value+=np.clip(.21*wear,-14,12)
    c=sample_art(1,np.full_like(x,513),np.interp(value,[30,60,112,168,218],[266,267,268,269,270]))
    c=blend(rgb[m],c,.32*np.ones_like(x))
    rgb[m]=tone(c,np.clip(value,28,188))
    rgb[m]*=103/(rgb[zone('gold')&inside]@Y).mean()
    contact=group('Skin','Belt','Arm','Bracer')
    edge=interp(body,face,pos,contact,field).max(1)
    rgb[contact]*=(1-.48*smooth((edge-.959)/.04))[:,None]

def wool():
    # Project the broad relief of actual cloth columns and add the nap of a clean area of 02.
    field=np.zeros((len(V),1),'f')
    for grid in np.array(sections['Cloak']):
        p=V[grid]*1000
        d=np.hypot(p[:,:,0],p[:,:,1])
        peaks=d-nd.gaussian_filter1d(d,1.3,axis=1)
        field[grid,0]=np.clip(peaks/11,-1,1)*smooth((1400-p[:,:,2])/260)
    art=np.asarray(Image.open(next((P/'references_hd').glob('02*'))).convert('RGB'),'f')@Y
    nap=art-nd.gaussian_filter(art,1.48)
    nap-=nd.gaussian_filter(nap,(12,1))
    clean=np.clip(lum,59,74)
    soft=nd.gaussian_filter(clean,12)
    high=clean-nd.gaussian_filter(clean,2)
    for k in ('cloak outside','hood','cloak lining'):
        m=zone(k)
        x,y,z=pos[m].T
        relief=interp(body,face,pos,m,field).ravel()
        grain=nd.map_coordinates(nap,[763+mirror(z*1.6+.38*x,330),510+mirror(1.63*x+.57*y-.33*z,96)],order=1)
        grain+=nd.map_coordinates(nap,[741+mirror(z*1.2-.84*x,294),511+mirror(1.11*x+.7*z,94)],order=1)*.52
        draw=np.clip((soft[m]-66)*.013,-.068,.068)
        if k=='cloak lining':draw*=.27
        value=1+relief*.148+draw+np.clip(high[m]*.009,-.034,.034)+np.clip(grain*.014,-.094,.094)
        value=np.clip(value/np.median(value),.712,1.17)
        value*=(62 if k=='cloak lining' else 88)/value.mean()
        c=np.median(raw[m&(raw[:,:,1]>raw[:,:,0]*2.2)],axis=0)
        rgb[m]=tone(c,value)

if __name__=='__main__':
    for op in [ranks,flesh,hides,inlay,wool]:
        op()
        print(op.__name__,flush=True)
    assert np.isfinite(rgb).all()
    pic=pixels(rgb).resize(base.size,Image.Resampling.BOX)
    # Retain exact material IDs in the one-pixel fringe at each island boundary.
    f,_,valid=sample('body',2048)
    outpix=np.array(pic)
    bad=np.any((cloth[face]!=cloth[f].repeat(2,0).repeat(2,1)).reshape(2048,2,2048,2),axis=(1,3))
    if bad.any():
        iy,ix=nd.distance_transform_edt(~(valid&~bad&cloth[f]),return_distances=False,return_indices=True)
        repair=bad&cloth[f]
        outpix[repair]=outpix[iy[repair],ix[repair]]
    image=w/'body_complete.png'
    Image.fromarray(gutter_fill.pad(outpix,valid)).save(image,compress_level=2)
    Image.open(image).verify()
    image.replace(tex/'dru1_basecolor.png')
    auxiliary()
