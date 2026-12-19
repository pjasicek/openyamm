"""Calibrated orthographic cameras. Master 08 faces right and 10 faces left."""
from math import sin,cos,radians

# azimuth, pixels/mm, column of the head axis, crown row, studio cut from crown (mm)
bust={6:(0,4.16,637,61,258),7:(27,4.295,646,63,259.5),
      8:(-90,4.14,565,69.70,259),9:(180,4.23,628,52,259),10:(90,4.09,725.5,81,259)}

def projections(i,stats):
    angle,s,c,h,_=bust[i]
    t=radians(angle)
    return {name:(c+s*(cos(t)*x+sin(t)*(y+18)),h+s*(1750-z))
            for name,(x,y,z) in stats['landmarks_mm'].items()}

# Manual observations on the supplied 1254 px portraits. Crown to chin, excluding neck.
height={6:966,7:1008,8:961,10:946}
points={
6:dict(inner=(710,594),outer=(828,585),lid_top=(769,560),lid_low=(768,598),eye=(769,578),
       crease=(766,550),brow_inner=(693,551),brow=(827,515),brow_end=(869,540),bridge=(679,585),
       inner_R=(575,594),outer_R=(453,585),lid_top_R=(515,560),lid_low_R=(515,598),eye_R=(515,578),
       crease_R=(515,550),brow_inner_R=(594,551),brow_R=(456,517),brow_end_R=(413,540),bridge_R=(604,585),
       nose=(642,717),alar=(714,733),alar_R=(569,733),nostril=(685,741),nostril_R=(600,741),
       columella=(642,759),philtrum=(641,793),lip_top=(641,816),cupid=(670,809),cupid_R=(613,809),
       seam=(641,837),lip_bottom=(641,873),corner=(749,833),corner_R=(532,833),
       cheek=(823,684),cheek_R=(461,684),jaw=(873,880),jaw_R=(397,880),chin=(640,1027),
       ear_top=(962,538),ear_bottom=(913,762),ear_top_R=(293,537),ear_bottom_R=(335,760),
       widow=(642,344),recession=(805,316),recession_R=(469,320)),
7:dict(inner=(537,615),outer=(654,601),lid_top=(587,579),lid_low=(589,620),eye=(584,599),
       crease=(590,571),brow_inner=(504,568),brow=(642,530),brow_end=(712,558),
       inner_R=(414,614),outer_R=(319,600),lid_top_R=(355,581),lid_low_R=(354,620),eye_R=(354,599),
       brow_R=(303,542),brow_inner_R=(402,567),bridge=(497,604),root=(442,599),
       nose=(382,744),alar=(524,748),nostril=(464,765),columella=(429,782),philtrum=(443,817),
       lip_top=(436,843),cupid=(466,834),upper=(429,851),seam=(439,863),corner=(567,858),
       lip_bottom=(448,899),malar=(689,699),jaw_angle=(802,895),chin=(450,1056),chin_arc_R=(372,996),
       ear_top=(939,555),ear_bottom=(884,784),helix=(988,635),widow=(458,353)),
8:dict(outer=(874,593),lid_top=(927,570),lid_low=(926,603),eye=(927,586),
       crease=(927,561),brow_inner=(993,542),brow=(923,520),brow_end=(842,548),
       browbone=(1028,532),radix=(1010,570),root=(1012,594),
       dorsum=(1054,652),supratip=(1093,703),nose=(1096,718),wing=(1012,715),
       alar=(968,737),nostril=(1030,742),columella=(1047,762),philtrum=(1037,790),
       lip_top=(1040,815),upper=(1041,821),lower=(1030,863),
       seam=(1026,842),corner=(938,844),lip_bottom=(1014,881),sulcus=(1006,902),
       jaw=(655,904),chin_tip=(1024,964),chin=(946,1031),jaw_neck=(832,1026),
       ear_top=(539,546),ear_bottom=(583,776),helix=(479,634),tragus=(595,654),burn=(664,671)),
10:dict(outer=(426,598),lid_top=(376,577),lid_low=(377,612),eye=(377,597),
        crease=(375,568),brow_inner=(309,556),brow=(384,527),brow_end=(465,556),
        browbone=(274,550),radix=(292,581),root=(295,598),
        dorsum=(254,659),supratip=(211,712),nose=(205,727),wing=(293,722),
        alar=(334,740),nostril=(270,749),columella=(256,768),philtrum=(259,791),
        lip_top=(255,815),upper=(251,826),lower=(253,866),
        seam=(267,845),corner=(355,843),lip_bottom=(268,882),sulcus=(280,907),
        jaw=(650,903),chin_tip=(263,967),chin=(333,1026),jaw_neck=(450,1025),
        ear_top=(754,558),ear_bottom=(699,779),helix=(807,640),tragus=(693,665),burn=(607,679))
}
