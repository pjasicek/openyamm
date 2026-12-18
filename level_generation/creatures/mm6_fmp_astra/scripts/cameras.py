import math
# Orthographic yaw, px/mm, axis column and crown row.
bust={6:(-3,3.35,629,43),7:(-27.55,3.33,623,28),8:(90,3.35,621,30),
      9:(180,3.35,626,29),10:(-90,3.38,598,30)}
roll={7:2}
height={6:781,7:780,8:784,10:790}
def projections(i,stats):
    angle,s,c,h=bust[i]
    a=math.radians(angle)
    r=math.radians(roll.get(i,0))
    result={}
    for name,(x,y,z) in stats['landmarks_mm'].items():
        u=c+s*(math.cos(a)*x+math.sin(a)*(y+18))-627
        v=h+s*(1649.7-z)-627
        result[name]=(627+u*math.cos(r)-v*math.sin(r),627+u*math.sin(r)+v*math.cos(r))
    return result

# Independent picks on the supplied 1254 px masters. Suffix R denotes her right.
points={
 6:dict(inner=(697,480),outer=(803,470),lid_top=(750,449),lid_low=(751,486),eye=(750,467),
        crease=(750,441),brow_inner=(691,430),brow=(785,393),brow_end=(835,416),bridge=(675,474),
        inner_R=(597,481),outer_R=(489,473),lid_top_R=(544,448),lid_low_R=(542,486),eye_R=(542,467),
        crease_R=(543,440),brow_inner_R=(611,428),brow_R=(507,396),brow_end_R=(464,415),bridge_R=(618,475),
        nose=(648,570),alar=(701,592),alar_R=(596,591),nostril=(677,593),nostril_R=(621,592),
        columella=(648,609),philtrum=(647,639),lip_top=(647,653),cupid=(668,647),cupid_R=(628,648),
        seam=(646,679),lip_bottom=(646,714),corner=(721,681),corner_R=(569,682),
        cheek=(811,536),cheek_R=(477,537),chin=(641,824),ear_bottom=(859,616),ear_bottom_R=(399,616),
        brim=(704,252),brim_side=(896,223),brim_side_R=(354,224)),
 7:dict(inner=(811,468),outer=(891,454),lid_top=(855,439),lid_low=(855,473),eye=(854,457),
        crease=(854,430),brow_inner=(817,419),brow=(884,384),brow_end=(911,399),
        inner_R=(720,468),outer_R=(627,455),lid_top_R=(674,436),lid_low_R=(678,473),eye_R=(679,453),
        crease_R=(675,428),brow_inner_R=(755,415),brow_R=(651,386),
        nose=(806,555),alar=(832,572),alar_R=(733,571),nostril_R=(770,577),columella=(794,595),
        philtrum=(792,620),lip_top=(789,637),cupid_R=(773,630),seam=(786,661),lip_bottom=(778,698),
        corner=(829,666),corner_R=(697,664),chin=(749,809),
        ear_bottom_R=(426,598),brim=(819,244)),
 8:dict(inner=(338,473),outer=(375,461),lid_top=(327,445),lid_low=(334,478),eye=(327,457),
        crease=(329,433),brow_inner=(284,414),brow=(335,383),brow_end=(399,409),
        nose=(209,566),root=(281,452),radix=(272,419),dorsum=(244,509),supratip=(217,544),
        alar=(298,587),nostril=(251,581),columella=(245,601),philtrum=(251,622),lip_top=(244,642),
        upper=(247,651),seam=(257,667),lower=(249,684),lip_bottom=(265,704),corner=(312,670),
        sulcus=(271,720),chin_tip=(261,766),chin=(318,810),jaw_neck=(423,810),
        ear_bottom=(623,625),ear_top=(666,509),helix=(691,570),brim=(307,251),brim_side=(618,203),
        brim_back=(962,240),tie_back=(915,748),tie_front=(827,797)),
 10:dict(inner=(884,472),outer=(854,461),lid_top=(894,446),lid_low=(890,477),eye=(895,457),
         crease=(891,432),brow_inner=(941,411),brow=(887,384),brow_end=(822,411),
         nose=(1015,564),root=(935,452),radix=(947,418),dorsum=(976,507),supratip=(1006,544),
         alar=(924,587),nostril=(970,581),columella=(978,604),philtrum=(971,620),lip_top=(980,643),
         upper=(978,652),seam=(963,666),lower=(973,687),lip_bottom=(960,705),corner=(913,674),
         sulcus=(952,724),chin_tip=(957,768),chin=(907,817),jaw_neck=(799,812),
         ear_bottom=(602,628),ear_top=(550,515),helix=(530,568),brim=(920,248),brim_side=(602,206),
         brim_back=(276,241),tie_back=(322,749),tie_front=(411,796))
}
