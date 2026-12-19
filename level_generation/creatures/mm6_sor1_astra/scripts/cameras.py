# angle, pixels per mm, horizontal principal point at y=-12, crown row, cut below crown in mm
bust={6:(0,3.41,622,31,243),7:(54,3.34,640,38,240),8:(90,3.33,642,27,238),
      9:(180,3.72,625,41,194),10:(-90,3.29,622,28,238)}

from math import cos,sin,radians

height={6:809,7:786,8:786,9:625,10:780}
points={
6:dict(inner=(681,412),outer=(766,405),lid_top=(724,386),lid_low=(724,416),eye=(723,401),
       crease=(725,381),brow_inner=(663,377),brow=(765,332),brow_end=(805,370),
       inner_R=(571,412),outer_R=(485,405),lid_top_R=(526,386),lid_low_R=(526,416),eye_R=(526,401),
       crease_R=(526,380),brow_inner_R=(590,377),brow_R=(487,332),brow_end_R=(444,370),
       nose=(624,527),alar=(682,531),alar_R=(567,531),nostril=(657,539),nostril_R=(592,539),
       columella=(624,555),lip_top=(625,608),cupid=(646,605),cupid_R=(606,605),
       seam=(624,624),lip_bottom=(624,646),corner=(701,626),corner_R=(546,626),
       chin=(625,840),ear_bottom=(850,572),ear_bottom_R=(394,572),
       widow=(626,246),recession=(748,172),recession_R=(503,170)),
7:dict(inner=(433,415),outer=(495,405),lid_top=(453,389),lid_low=(453,419),eye=(452,405),
       crease=(457,381),brow_inner=(375,378),brow=(485,327),brow_end=(546,367),
       eye_R=(340,408),brow_inner_R=(349,392),nose=(285,521),alar=(400,528),nostril=(349,535),
       columella=(322,555),lip_top=(339,609),seam=(342,625),corner=(426,629),
       lip_bottom=(345,644),chin=(367,831),ear_bottom=(728,568),helix=(838,424),widow=(390,245),
       recession=(589,160),mouth=(400,625),lip_side=(397,616),ear_top=(790,378),
       tragus=(732,463),concha=(768,476),chin_tip=(314,742),beard_chin=(327,790)),
8:dict(outer=(395,389),lid_top=(357,372),lid_low=(357,401),eye=(354,388),
       crease=(354,364),brow_inner=(294,359),brow=(350,315),brow_end=(433,360),
       browbone=(270,354),radix=(279,384),root=(278,396),
       dorsum=(239,453),supratip=(216,491),nose=(208,511),wing=(308,497),
       alar=(320,519),nostril=(268,522),columella=(249,540),
       lip_top=(268,593),upper=(259,599),lower=(265,619),
       seam=(271,610),corner=(335,611),lip_bottom=(270,629),sulcus=(272,636),
       chin_tip=(244,735),chin=(294,811),ear_top=(692,359),ear_bottom=(642,553),
       helix=(740,406),tragus=(633,449),concha=(677,470),widow=(349,200)),
10:dict(outer=(868,390),lid_top=(905,374),lid_low=(906,400),eye=(906,389),
        crease=(909,364),brow_inner=(965,359),brow=(904,320),brow_end=(824,363),
        browbone=(988,355),radix=(975,382),root=(981,394),
        dorsum=(1017,452),supratip=(1045,484),nose=(1048,502),wing=(954,494),
        alar=(942,515),nostril=(992,516),columella=(1018,533),
        lip_top=(990,587),upper=(1000,591),lower=(996,617),
        seam=(987,604),corner=(931,604),lip_bottom=(988,627),sulcus=(983,634),
        chin_tip=(1022,729),chin=(973,807),ear_top=(568,364),ear_bottom=(619,552),
        helix=(525,411),tragus=(624,449),concha=(582,472),widow=(918,206))}
def projections(i,stats):
    angle,s,c,h,_=bust[i]
    t=radians(angle)
    return {name:(c+s*(cos(t)*x+sin(t)*(y+12)),h+s*(1695-z))
            for name,(x,y,z) in stats['landmarks_mm'].items()}
