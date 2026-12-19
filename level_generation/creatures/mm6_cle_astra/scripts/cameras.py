"""Portrait views calibrated to the supplied square busts."""
from math import sin,cos,radians

bust={6:(0,3.64,622,116,273),7:(28.78,3.869,606.3,101.86,266.13),
      8:(80,3.71,666,97,277),9:(180,3.76,627,110,271),10:(-81,3.69,617,104,269)}
def projections(i,stats):
    angle,s,c,h,_=bust[i]
    t=radians(angle)
    return {name:(c+s*(cos(t)*x+sin(t)*(y+18)),h+s*(1750-z))
            for name,(x,y,z) in stats['landmarks_mm'].items()}

# Manual observations on the supplied 1254 px portraits. Crown to chin, excluding neck.

height={6:844,7:899,8:862,10:856}
points={
6:dict(inner=(681,551),outer=(783,548),lid_top=(733,520),lid_low=(733,556),eye=(733,537),
       crease=(734,513),brow_inner=(667,501),brow=(768,474),brow_end=(821,505),
       inner_R=(566,551),outer_R=(466,548),lid_top_R=(516,521),lid_low_R=(516,556),
       eye_R=(516,538),crease_R=(516,514),brow_inner_R=(579,501),brow_R=(480,477),brow_end_R=(429,507),
       radix=(621,523),bridge=(649,547),bridge_R=(592,547),nose=(617,669),alar=(682,687),
       alar_R=(557,687),nostril=(651,690),nostril_R=(586,690),columella=(619,706),philtrum=(619,744),
       cupid=(644,762),cupid_R=(596,762),lip_top=(619,768),seam=(619,785),lip_bottom=(618,817),
       corner=(703,791),corner_R=(532,791),sulcus=(619,844),chin=(618,962),widow=(625,287),
       ear_bottom=(879,731),ear_bottom_R=(374,733)),
7:dict(inner=(492,561),outer=(589,553),lid_top=(535,527),lid_low=(534,568),eye=(534,548),
       crease=(532,518),brow_inner=(454,506),brow=(580,478),brow_end=(657,517),
       inner_R=(394,560),outer_R=(309,552),lid_top_R=(345,531),lid_low_R=(345,567),eye_R=(344,548),
       nose=(368,687),nostril=(421,705),alar=(473,704),columella=(388,724),philtrum=(396,762),
       seam=(404,807),lip_top=(403,789),lip_bottom=(405,840),corner=(501,814),corner_R=(346,813),
       cupid=(428,782),cupid_R=(379,782),chin=(428,992),sulcus=(398,875),chin_tip=(389,942),
       ear_bottom=(804,748),burn=(758,674),widow=(437,290)),
8:dict(outer=(420,528),lid_top=(366,506),lid_low=(367,541),eye=(364,523),crease=(365,493),
       brow_inner=(288,482),brow=(365,452),brow_end=(453,486),browbone=(252,481),
       radix=(275,513),root=(268,531),dorsum=(225,599),supratip=(196,650),nose=(193,666),
       wing=(294,664),alar=(320,680),nostril=(252,678),columella=(245,703),philtrum=(245,736),
       lip_top=(240,758),upper=(240,766),lower=(244,806),seam=(254,782),corner=(336,789),
       lip_bottom=(250,817),sulcus=(262,850),chin_tip=(244,915),chin=(315,965),jaw_neck=(427,963),
       ear_bottom=(674,722),burn=(597,649),tragus=(654,636),concha=(684,647)),
10:dict(outer=(869,541),lid_top=(932,517),lid_low=(931,551),eye=(935,535),crease=(931,508),
        brow_inner=(1001,489),brow=(928,464),brow_end=(849,503),browbone=(1035,484),
        radix=(1012,516),root=(1019,534),dorsum=(1054,597),supratip=(1087,651),nose=(1091,666),
        wing=(991,659),alar=(970,682),nostril=(1030,681),columella=(1037,702),philtrum=(1037,738),
        lip_top=(1040,759),upper=(1040,767),lower=(1029,807),seam=(1020,783),corner=(949,792),
        lip_bottom=(1023,819),sulcus=(1010,853),chin_tip=(1025,917),chin=(962,963),jaw_neck=(844,964),
        ear_bottom=(607,729),burn=(682,667),tragus=(618,641),concha=(591,650))
}
