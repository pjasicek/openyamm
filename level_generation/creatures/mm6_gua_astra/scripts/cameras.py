from math import sin,cos,radians
# azimuth, pixels/mm, centre X, crown Y, horizontal bust cut depth from crown
bust={6:(-1.52,2.8411,628.27,191.05,307.59),7:(-35.67,3.1193,629.28,185.15,284.83),
      8:(85.77,3.17,647.26,178.52,290.22),9:(180,2.88,626,177,315),10:(-89.806,2.70367,611.70,198.44,306.50)}
def project(i,point):
    a,s,c,h,_=bust[i]
    x,y,z=point
    return (c+s*(x*cos(radians(a))+(y+9)*sin(radians(a))),h+s*(1870-z))


# Picks on the supplied 1254 px portraits. L/R after a bar name denote the model's
# -X/+X. The R suffix on mirrored face features indicates the guard's right eye.
points={
 6:dict(top=(625,187),stud1_0=(632,225),stud3_0=(636,273),stud5_0=(638,346),
        stud6_0=(640,414),stud7_0=(640,477),nose_pin=(638,558),
        rimTL=(332,531),rimTR=(917,530),rimBL=(334,605),rimBR=(917,604),
        bar1L=(601,702),bar1R=(671,702),tip=(636,798),
        inner=(693,636),outer=(773,630),upper=(733,614),lower=(733,643),brow=(747,592),
        innerR=(582,637),outerR=(498,630),upperR=(540,614),lowerR=(540,643),browR=(523,592),
        pupil=(734,626),pupilR=(539,625),temple=(831,640),templeR=(439,641),
        windowL=(730,705),windowLR=(542,705),cheek=(781,690),cheekR=(486,689),
        hemL=(348,1077),hemR=(905,1077),hemCentre=(625,1078)),
 7:dict(top=(636,171),stud3_0=(756,277),stud5_0=(793,361),stud6_0=(813,436),
        stud7_0=(822,508),nose_pin=(827,599),
        rimTL=(299,568),rimTR=(958,564),rimBL=(300,655),rimBR=(958,647),
        bar1L=(791,754),bar1R=(859,754),tip=(825,871),
        innerR=(736,686),outerR=(646,677),upperR=(695,659),lowerR=(695,694),browR=(684,634),
        pupilR=(695,673),pupil=(871,676),upper=(872,660),lower=(872,694),outer=(892,673),
        cheekR=(632,745),windowLR=(713,761),windowL=(884,757),
        hemL=(306,1072),hemR=(940,1072),hemCentre=(626,1077)),
 8:dict(top=(638,162),stud1_1=(649,209),stud3_1=(650,274),stud5_1=(650,365),
        rimTL=(290,567),rimTR=(989,571),rimBL=(290,643),rimBR=(990,655),
        bar1L=(282,753),back1R=(314,753),tip=(293,870),
        inner=(399,682),outer=(452,683),upper=(413,667),lower=(413,701),
        pupil=(407,684),brow=(408,640),bridge=(341,680),bridgeLow=(322,735),
        temple=(541,693),windowCorner=(509,716),cheek=(425,755),windowL=(358,777),
        hemL=(381,1093),hemR=(961,1093),hemCentre=(655,1095)),
 10:dict(top=(602,183),stud1_3=(619,214),stud3_0=(809,297),stud3_3=(627,263),
         rimTL=(326,526),rimTR=(912,518),rimBL=(326,600),rimBR=(911,587),
         bar1R=(916,692),back1L=(895,692),tip=(908,792),
         innerR=(824,620),outerR=(779,623),upperR=(807,609),lowerR=(810,634),
         pupilR=(811,620),browR=(814,586),bridgeR=(874,620),bridgeLowR=(891,673),
         templeR=(728,643),windowCornerR=(746,658),cheekR=(798,687),windowLR=(854,697),
         hemL=(349,1037),hemR=(829,1037),hemCentre=(608,1040))
}


def projections(i,stats):
    import numpy as np
    raw=stats['landmarks_mm']
    out={k:project(i,v) for k,v in raw.items()}
    for side in ('','R'):
        out['pupil'+side]=np.mean([out['upper'+side],out['lower'+side]],axis=0)
    out['tip']=np.mean([out['bar4R'],out['bar4L']],axis=0)
    for r,key in [(0,'T'),(3,'B')]:
        pts=[out[f'rim{r}_{j}'] for j in range(40)]
        out['rim'+key+'L']=min(pts)
        out['rim'+key+'R']=max(pts)
    return out

def cut(i,mesh):
    import numpy as np
    a,s,c,h,d=bust[i]
    v=mesh['v']
    t=mesh['tri'][mesh['tags']=='Coif']
    p,q=v[t].reshape(-1,3),v[np.roll(t,1,1)].reshape(-1,3)
    level=1870-d
    hit=(p[:,2]>level)!=(q[:,2]>level)
    p,q=p[hit],q[hit]
    section=p+(q-p)*((level-p[:,2])/(q[:,2]-p[:,2]))[:,None]
    pts=[project(i,pt) for pt in section]
    return dict(hemL=min(pts),hemR=max(pts),hemCentre=(c,h+d*s))
