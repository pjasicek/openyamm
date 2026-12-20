"""Observations in reference pixels. Cross sections in mm."""
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage
# Named vertices marked during construction, in addition to the contour sections below.
observations={
6:dict(peak=(634,39),eye_R=(577,496),eye=(770,497),lid_top_R=(577,479),lid_top=(770,480),
       lid_low_R=(577,514),lid_low=(770,515),inner_R=(624,506),inner=(727,505),outer_R=(537,500),
       outer=(808,500),brow_inner_R=(645,458),brow_inner=(710,459),brow_base_R=(532,448),brow_base=(810,445),
       brow_mid_R=(579,444),brow_mid=(769,445),root=(677,500),nose=(677,623),alar_R=(617,626),
       alar=(734,625),nostril_R=(642,640),nostril=(713,639),wing_R=(617,613),wing=(728,614),
       columella=(678,660),seam=(675,729),corner_R=(597,732),corner=(751,732),lip_bottom=(675,759),
       upper=(676,718),lower=(675,744),mouth_R=(627,730),mouth=(726,730),
       ear_bottom_R=(415,666),ear_bottom=(875,655),wrap0_0=(678,402)),
7:dict(peak=(668,34),eye_R=(747,515),eye=(910,517),lid_top_R=(747,500),lid_top=(910,500),
       lid_low_R=(747,532),lid_low=(910,533),inner_R=(785,525),inner=(875,527),outer_R=(691,516),
       outer=(934,518),brow_inner_R=(824,475),brow_inner=(881,483),brow_base_R=(709,461),brow_base=(936,466),
       brow_mid_R=(767,463),brow_mid=(914,469),root=(853,524),nose=(877,642),alar_R=(789,651),
       nostril_R=(827,657),wing_R=(796,634),columella=(862,678),seam=(836,744),corner_R=(764,746),
       corner=(890,747),upper=(838,735),lower=(837,761),mouth_R=(795,745),mouth=(872,745),
       ear_bottom_R=(474,675),helix_R=(380,551),wrap0_0=(876,426),wrap0_25=(666,399)),
8:dict(peak=(641,36),eye=(402,486),lid_top=(416,471),lid_low=(416,507),outer=(454,487),
       brow_base=(411,426),brow_end=(471,438),brow_lower=(342,457),root=(340,490),
       nose=(277,620),alar=(370,622),nostril=(332,637),wing=(352,605),columella=(318,659),
       seam=(341,721),upper=(327,715),lower=(340,742),corner=(392,722),lip_bottom=(343,756),
       ear_bottom=(683,641),helix=(785,505),antihelix=(750,516),tragus=(667,541),
       concha=(698,547),wrap0_4=(466,374),wrap0_7=(700,419),wrap0_10=(921,452)),
9:dict(peak=(621,28),helix=(330,538),helix_R=(921,538),ear_bottom=(402,648),ear_bottom_R=(849,645),
       wrap0_11=(429,490),wrap0_14=(622,493),wrap0_17=(812,480),wrap4_11=(411,389),
       wrap4_14=(622,394),wrap4_17=(836,382),wrap10_11=(442,220),wrap10_14=(624,235),
       wrap10_17=(808,217),wrap16_10=(625,111),wrap19_7=(622,67))}
# Horizontal sections through homologous outline features. Both sides unless specified.
levels={6:[68,205,270,352,418,563,628,739],7:[59,185,276,368,411,551,595,734],
        8:[84,160,214,278,326,380,421,690,720,780],
        9:[60,115,180,216,268,320,368,409,445,526,560,606,655,686,720]}
body_levels=dict(wrap=70,ear=150,shoulder=275,sleeve=325,elbow=420,cuff=480,forearm=555,
                 wrist=606,palm=651,coat=747,thigh=858,knee=1000,calf=1130,shin=1260,ankle=1380)
# Knot, eye, nose and beard observations on the body masters. Only visible features.
face_body=[dict(eye_R=(507,122),eye=(550,122),nose=(538,151),seam=(532,178),beardTip=(543,317)),
           dict(eye_R=(486,121),eye=(532,121),nose=(508,153),seam=(508,177),beardTip=(507,315)),{},
           dict(eye=(442,124),nose=(400,154),seam=(415,176),beardTip=(423,318)),
           dict(eye_R=(564,116),nose=(606,149),seam=(594,175),beardTip=(596,320))]
# Screen left and right cuff centre, wrist centre, trouser roll centre, ankle.
limbs=[
    [(236,475),(739,466),(141,593),(860,567),(385,1212),(618,1192),(382,1365),(631,1352)],
    [(239,478),(776,478),(132,603),(889,603),(383,1211),(639,1211),(378,1370),(649,1370)],
    [(240,467),(780,467),(137,597),(883,597),(384,1202),(643,1202),(374,1354),(652,1354)],
    [None,(680,472),(313,565),(726,586),(493,1172),(607,1210),(492,1310),(612,1370)],
    [(366,484),None,(337,612),(717,599),(443,1220),(573,1196),(442,1397),(571,1341)]]
def measure(i,m,a,project,vertices,marks,sec,rest):
    top=np.flatnonzero(m.any(1))[0]
    bottom=np.flatnonzero(m.any(1))[-1]
    if i>=6:bottom=[1253,1253,1204,1192][i-6]
    height=int(bottom-top+1)
    result={}
    def point(label,master,test):
        err=np.linalg.norm(np.subtract(master,test))
        result[label]=dict(master=list(map(int,master)),clay=np.round(test,3).tolist(),
                           error_px=round(float(err),3),percent=round(float(err)*100/height,4))
    if i>=6:
        for key,xy in observations[i].items():
            point(key,xy,project(vertices[marks[key]])[:2])
        rows={f'outline_{y}':y for y in levels[i]}
    else:
        def peak(q):
            y=int(np.flatnonzero(q.any(1))[0])
            return [int(np.nonzero(q[y:y+5])[1].mean()),y]
        point('knot',peak(m),peak(a))
        for key,xy in face_body[i].items():
            point(key,xy,project(vertices[marks[key]])[:2])
        for j,xy in enumerate(limbs[i]):
            if xy is None:continue
            side=(j%2)^(i==2)
            if j<4:
                row=np.array(sec['loops'][6 if j<2 else 18])
                if not side:row+=(len(rest)-sec['arms'])//2
            else:
                z=.3 if j<6 else .11
                row=(np.abs(rest[:,2]-z)<.022)&(rest[:,0]*(1 if side else -1)>0)
            point(['cuff','wrist','roll','ankle'][j//2]+('_R' if not side else '_L'),xy,
                  project(vertices[row].mean(0))[:2])
        rows=body_levels
    for name,y in rows.items():
        for label,j in [('left',0),('right',-1)]:
            def at(mask):return [int(np.flatnonzero(mask[y])[j]),y]
            point(f'{name}_{label}',at(m),at(a))
    return height,result
def features(image,clay,points):
    g=ndimage.gaussian_filter(np.asarray(image.convert('L'),float),1.85)
    dx,dy=np.gradient(g)
    edge=np.clip((np.hypot(dx,dy)-2.4)*.094,0,.83)[:,:,None]
    overlay=Image.fromarray(((1-edge)*np.asarray(clay)+edge*[255,175,48]).astype('uint8'))
    draw=ImageDraw.Draw(overlay)
    for p in points.values():
        u,v=p['master']
        x,y=p['clay']
        draw.line((u,v,x,y),fill='#273453',width=2)
        draw.ellipse((x-6,y-6,x+6,y+6),outline='#19ffd0',width=3)
        draw.line((u-6,v,u+6,v),fill='#f43e63',width=3)
        draw.line((u,v-6,u,v+6),fill='#f43e63',width=3)
    return overlay
def widths(work,stats):
    # Pre-beard half-surface only. No hidden or duplicate geometry in the final mesh.
    surface=np.load(work/'skin.npz')
    q=surface['v'].astype(float)
    q[:,1]=(q[:,1]+17)*.918-23
    q[:,2]+=175000/103.127492-1800
    tris=q[surface['tri']]
    def cut(tris,z):
        a,b=tris,np.roll(tris,1,axis=1)
        keep=(a[:,:,2]>=z)!=(b[:,:,2]>=z)
        a,b=a[keep],b[keep]
        return (a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]).reshape(-1,2,3)
    results={}
    for key,dz in [('cheek',-10),('mouth',28),('jaw',42),('jaw_low',50)]:
        z=stats['landmarks_mm']['nose'][2]-dz
        seg=cut(tris,z)
        front=seg[:,:,1].min()
        row=[]
        for depth in (40,55,70):
            y=front+depth
            a,b=seg.transpose(1,0,2)
            sel=(a[:,1]>=y)!=(b[:,1]>=y)
            a,b=a[sel],b[sel]
            x=a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])
            row.append(round(float(x.max()),3) if len(x) else None)
        results[key]=dict(z=round(z,3),front_y=round(float(front),3),half_width_mm=row)
    return results
