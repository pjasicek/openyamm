"""Hand picks on the supplied 1254 px studies and skin-only cheek sections."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
points={
6:dict(brow_inner=(663,433),brow=(732,404),brow_mid=(693,430),
       brow_inner_R=(600,433),brow_R=(523,406),brow_mid_R=(570,431),
       eye=(707,452),eye_R=(551,453),inner=(669,461),inner_R=(589,462),
       outer=(746,453),outer_R=(510,454),lid_top=(705,441),lid_top_R=(552,441),
       lid_low=(707,467),lid_low_R=(551,467),crease=(704,433),crease_R=(551,433),
       tear=(679,464),tear_R=(580,465),nose=(630,542),alar=(669,552),alar_R=(590,552),
       nostril=(652,555),nostril_R=(609,555),columella=(629,565),philtrum=(630,584),
       lip_top=(630,598),cupid=(646,593),cupid_R=(615,594),corner=(689,614),corner_R=(569,615),
       seam=(629,613),lip_bottom=(628,638),mouth=(666,613),mouth_R=(594,613),part=(637,325),chin=(629,707)),
7:dict(brow_inner=(520,440),brow=(610,410),brow_mid=(551,439),
       brow_inner_R=(460,439),brow_R=(405,416),eye=(574,461),eye_R=(435,464),
       inner=(546,471),inner_R=(469,473),outer=(620,461),outer_R=(404,460),
       lid_top=(574,448),lid_top_R=(435,452),lid_low=(573,475),lid_low_R=(436,477),
       crease=(575,439),crease_R=(438,442),tear=(556,472),tear_R=(460,476),
       nose=(482,554),alar=(532,565),nostril=(507,567),columella=(484,579),
       philtrum=(489,598),lip_top=(491,612),cupid=(504,608),cupid_R=(480,607),
       corner=(560,633),seam=(494,631),lip_bottom=(493,656),mouth=(533,632),
       part=(492,332),chin_tip=(489,701),chin=(505,728)),
8:dict(brow_inner=(342,403),brow=(391,376),brow_mid=(363,401),
       eye=(384,432),inner=(384,446),outer=(424,432),lid_top=(388,422),lid_low=(382,445),crease=(386,410),
       tear=(390,444),nose=(272,526),root=(320,449),radix=(318,425),dorsum=(294,482),
       supratip=(275,512),alar=(351,542),nostril=(316,537),columella=(305,553),
       wing=(321,521),philtrum=(305,577),lip_top=(301,585),cupid=(315,583),
       upper=(302,592),lower=(308,619),corner=(370,610),mouth=(338,606),seam=(314,605),
       lip_bottom=(320,632),sulcus=(324,649),chin_tip=(321,681),chin=(360,712),jaw_neck=(444,699)),
10:dict(brow_inner_R=(917,423),brow_R=(870,397),brow_mid_R=(898,422),
       eye_R=(872,452),inner_R=(885,461),outer_R=(838,451),lid_top_R=(868,438),
       lid_low_R=(873,464),crease_R=(868,429),tear_R=(878,463),
       nose=(979,540),root=(932,459),radix=(942,431),dorsum=(963,503),
       supratip=(973,528),alar_R=(902,557),nostril_R=(935,556),columella=(944,571),
       wing_R=(941,546),philtrum=(944,592),lip_top=(951,602),cupid_R=(940,601),
       upper=(948,612),lower=(940,641),corner_R=(874,632),mouth_R=(909,630),seam=(937,627),
       lip_bottom=(928,652),sulcus=(920,674),chin_tip=(924,702),chin=(891,731),jaw_neck=(799,715))}
heights={6:627,7:669,8:645,10:687}
def sections(tri,z):
    a=tri
    b=np.roll(tri,1,1)
    m=(a[:,:,2]<z)!=(b[:,:,2]<z)
    x,y=a[m],b[m]
    return (x+(y-x)*((z-x[:,2])/(y[:,2]-x[:,2]))[:,None]).reshape(-1,2,3)
def widths(tri,z):
    seg=sections(tri,z)
    q=seg.reshape(-1,3)
    front=q[:,1].min()
    vals=[]
    for d in [40,55,70]:
        a,b=seg.transpose(1,0,2)
        m=(a[:,1]<front+d)!=(b[:,1]<front+d)
        x,y=a[m],b[m]
        vals.append(max(abs(x[:,0]+(y[:,0]-x[:,0])*(front+d-x[:,1])/(y[:,1]-x[:,1])),default=0))
    return np.array([front,*vals,*q[q[:,0].argmax(),:2]])

def panel(V,T,G,stats,groups):
    # The lower point spans the space between the legs. Its offset is from their front plane.
    body=V[T[np.isin(G,['Belt','Gold','Leg','Bodice'])]]*1000
    body=body[(abs(body[:,:,0])<146).all(1)]
    flap=V[np.array(groups['Panel'])]*1000
    stats['panel_center_thickness_mm']=np.linalg.norm(flap[0,:,2]-flap[1,:,2],axis=1).astype(float).round(2).tolist()
    stats['panel_center_offset_mm']=[round(float(sections(body,z)[:,:,1].min()-y),2) for x,y,z in flap[1,:,2]]

def jaw(V,T,G,stats):
    face=V[T[np.isin(G,['Face','Lip'])]]*1000
    z=stats['landmarks_mm']['nose'][2]
    print('depth 40 55 70 | max')
    result={}
    for dz in [0,10,20,30,40,45,50,55,60]:
        values=widths(face,z-dz)
        result[dz]=values[1:5].astype(float).round(2).tolist()
        print(dz,result[dz])
    stats['jaw_halfwidth_mm']=result

def check(i,q,stats,im,art,occ,out):
    evidence={}
    pic=im.copy()
    lines=art.convert('L').filter(ImageFilter.GaussianBlur(2)).filter(ImageFilter.FIND_EDGES)
    pic.paste((255,193,78),(0,0,*pic.size),lines.point(lambda n:min(n*17,212)))
    pen=ImageDraw.Draw(pic)
    if i==9:
        # Fixed-height silhouette stations for the featureless back.
        for j,(l,r) in enumerate([(490,764),(434,819),(396,857),(364,890),(334,919),
                (308,945),(284,969),(261,993),(238,1016),(214,1040),(189,1065),
                (163,1090),(139,1114),(124,1130),(127,1125),(156,1095),(199,1053)]):
            y=150+50*j
            col=np.where(occ[y])[0]
            for k,x,xx in [('L',l,col.min()),('R',r,col.max())]:
                evidence[k+str(y)]=([x,y],[int(xx),y])
    else:
        for name,xy in points[i].items():
            v=stats['landmark_vertices'][name]
            evidence[name]=(xy,q[v].round(2).tolist())
    errors={}
    for key,((x,y),(u,v)) in evidence.items():
        pen.line((x-6,y,x+6,y),fill='salmon',width=3)
        pen.line((x,y-6,x,y+6),fill='salmon',width=3)
        pen.ellipse((u-5,v-5,u+5,v+5),outline='aquamarine',width=3)
        errors[key]=round(100*np.hypot(u-x,v-y)/heights.get(i,980),4)
    print(i,len(errors),max(errors.values()),{k:v for k,v in errors.items() if v>2.5})
    stats.setdefault('features',{})[i]=dict(picks=evidence,error_percent=errors,count=len(errors),max_percent=max(errors.values()))
    if out:
        pic.resize((670,670),Image.Resampling.LANCZOS).save(out/f'features_{i:02}.png')
