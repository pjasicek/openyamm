"""Fiducials on the HD masters in original pixels. Screen left in 06 is her right."""
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_gradient_magnitude
picks={
6:dict(brow_inner_R=(594,417),brow_R=(499,391),brow_end_R=(449,418),brow_inner=(684,418),
       brow=(775,390),brow_end=(822,417),eye_R=(532,458),eye=(741,458),inner_R=(586,469),
       inner=(690,469),outer_R=(482,460),outer=(793,459),lid_top_R=(532,444),lid_top=(741,444),
       lid_low_R=(532,476),lid_low=(741,475),crease_R=(533,432),crease=(741,432),
       nose=(641,568),nostril_R=(612,585),nostril=(665,585),alar_R=(587,583),alar=(693,583),
       columella=(640,603),lip_top=(640,647),cupid=(657,643),cupid_R=(621,643),seam=(638,672),
       corner=(719,676),corner_R=(559,676),lip_bottom=(638,709),chin=(638,814),ear=(848,630),
       ear_R=(408,629),part=(640,249),mouth_R=(591,673),mouth=(685,673)),
7:dict(brow_inner_R=(769,418),brow_R=(659,393),brow_end_R=(595,416),brow=(900,392),
       eye_R=(702,454),eye=(876,454),inner_R=(742,469),inner=(833,466),outer_R=(641,459),
       lid_top_R=(702,441),lid_top=(876,439),lid_low_R=(701,474),lid_low=(876,471),
       crease_R=(701,432),crease=(876,430),nose=(854,560),nostril_R=(803,581),nostril=(852,580),
       alar_R=(762,579),columella=(827,599),lip_top=(826,641),cupid=(843,635),cupid_R=(813,635),
       seam=(824,664),corner=(867,667),corner_R=(729,672),lip_bottom=(821,701),chin=(793,803),
       mouth_R=(772,667),mouth=(849,666),part=(790,250),lip_side_R=(770,650)),
8:dict(eye=(347,455),outer=(391,456),lid_top=(347,443),lid_low=(348,471),crease=(345,431),
       root=(288,450),radix=(274,412),dorsum=(258,499),supratip=(234,537),nose=(222,557),
       alar=(311,572),nostril=(266,578),columella=(263,596),philtrum=(263,610),lip_top=(256,631),
       upper=(258,642),lower=(260,676),lip_bottom=(272,689),seam=(270,655),corner=(332,662),
       mouth=(289,656),lip_side=(292,640),chin=(314,782),sulcus=(278,706),chin_tip=(270,748),
       jaw_neck=(417,778),ear=(606,614),tragus=(607,537),part=(323,251),brow_inner=(300,410)),
10:dict(eye_R=(915,440),outer_R=(865,442),lid_top_R=(914,430),lid_low_R=(914,457),crease_R=(917,417),
        root=(972,438),radix=(980,410),dorsum=(1012,500),supratip=(1038,535),nose=(1041,550),
        alar_R=(952,572),nostril_R=(999,570),columella=(1000,588),philtrum=(1002,610),lip_top=(1011,628),
        upper=(1007,644),lower=(1003,679),lip_bottom=(989,690),seam=(996,656),corner_R=(935,662),
        mouth_R=(977,655),lip_side_R=(972,641),chin=(936,794),sulcus=(984,715),chin_tip=(994,750),
        jaw_neck=(835,788),ear_R=(635,614),tragus_R=(648,546),brow_inner_R=(960,402),browbone=(980,379))}
def features(i,ref,pic,alpha,render,projected,height,out):
    data={}
    def point(k,a,b):
        err=float(np.linalg.norm(np.subtract(a,b)))
        data[k]=dict(hd=list(map(float,a)),mesh=np.round(b,3).tolist(),error_pct=round(100*err/height,4))
    if i==9:
        # Fixed rays from the centre of the occiput. Use the same angle and centre in both images.
        for theta in np.linspace(-126,126,37):
            a=np.radians(theta)
            points=np.rint([627,272]+np.arange(270)[:,None]*[np.sin(a),-np.cos(a)]).astype(int)
            x,y=points.T
            point('outline_%+03d'%theta,points[alpha[y,x]][-1],points[render[y,x]][-1])
    else:
        for k,r in picks[i].items():point(k,r,projected[k])
    peak=max(p['error_pct'] for p in data.values())
    print('landmarks',i,len(data),peak,[k for k,p in data.items() if p['error_pct']>2.5])
    grad=gaussian_gradient_magnitude(np.asarray(ref.convert('L'),dtype=float),2.1)
    edges=Image.fromarray(np.uint8(np.clip((grad-2)*18,0,180)))
    overlay=Image.composite(Image.new('RGB',pic.size,'#ffb757'),pic,edges)
    draw=ImageDraw.Draw(overlay)
    for p in data.values():
        u,v=p['hd']
        x,y=p['mesh']
        draw.line((u,v,x,y),'#183853',3)
        draw.ellipse((u-5,v-5,u+5,v+5),outline='#ff6638',width=3)
        draw.ellipse((x-3,y-3,x+3,y+3),'#00e7ff')
    overlay.save(out/('features_%02d.png'%i))
    return data
