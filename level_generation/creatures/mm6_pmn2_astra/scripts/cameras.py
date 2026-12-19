from math import sin,cos,radians
bust={6:(0,3.84,630,33,302.4),7:(24.75,3.72,647,44,307.9),
      8:(90,3.86,697,53.35,296),9:(180,3.735,627,35,308.4),10:(-91,3.82,548,43,301.5)}
def projections(i,stats):
    angle,s,c,h,_=bust[i]
    t=radians(angle)
    return {name:(c+s*(cos(t)*x+sin(t)*(y+27)),h+s*(1800-z))
            for name,(x,y,z) in stats['landmarks_mm'].items()}
height={6:1038,7:1016,8:1045,10:1044}
points={
6:dict(inner=(695,501),outer=(820,495),lid_top=(752,470),lid_low=(753,504),eye=(753,486),
       crease=(753,463),brow_inner=(674,441),brow=(806,409),brow_end=(860,455),
       inner_R=(569,501),outer_R=(444,495),lid_top_R=(507,470),lid_low_R=(503,504),eye_R=(507,486),
       crease_R=(507,463),brow_inner_R=(586,441),brow_R=(449,409),brow_end_R=(399,455),
       nose=(631,614),alar=(707,635),alar_R=(555,635),nostril=(677,638),nostril_R=(592,638),
       columella=(633,662),lip_top=(633,710),cupid=(656,715),cupid_R=(606,715),
       seam=(632,742),lip_bottom=(631,773),corner=(738,753),corner_R=(529,753),
       chin=(632,1079),ear_bottom=(913,726),ear_bottom_R=(345,726),
       widow=(630,265),recession=(789,244),recession_R=(469,248)),
7:dict(inner=(549,501),outer=(667,494),lid_top=(593,469),lid_low=(595,505),eye=(594,489),
       crease=(595,462),brow_inner=(510,440),brow=(652,410),brow_end=(719,457),
       inner_R=(440,502),outer_R=(344,497),lid_top_R=(382,475),lid_low_R=(382,503),eye_R=(382,488),
       brow_R=(343,422),brow_inner_R=(440,444),nose=(439,615),alar=(542,636),nostril=(497,635),
       columella=(462,658),lip_top=(452,706),seam=(456,739),corner=(586,749),
       lip_bottom=(456,769),chin=(504,1053),ear_bottom=(859,701),helix=(936,578),widow=(494,264),
       recession=(644,244),recession_R=(355,263),mouth=(525,741),brow_base=(655,441),
       brow_mid=(579,453),lip_side=(521,722),alar_R=(398,636)),
8:dict(outer=(380,516),lid_top=(323,499),lid_low=(323,537),eye=(325,518),
       crease=(327,487),brow_inner=(251,472),brow=(338,437),brow_end=(429,479),
       browbone=(226,469),radix=(238,495),root=(249,510),
       dorsum=(193,578),supratip=(166,631),nose=(162,650),wing=(266,640),
       alar=(291,661),nostril=(223,664),columella=(213,688),
       lip_top=(208,743),upper=(210,755),lower=(211,783),
       seam=(218,768),corner=(303,776),lip_bottom=(214,797),sulcus=(211,819),
       chin_tip=(169,944),chin=(292,1090),jaw_neck=(407,1060),beard_chin=(232,1079),
       ear_top=(716,516),ear_bottom=(678,733),helix=(781,571),tragus=(679,610),
       widow=(287,301),nape=(1001,1045)),
10:dict(outer=(863,492),lid_top=(924,477),lid_low=(924,511),eye=(924,495),
        crease=(926,461),brow_inner=(992,449),brow=(906,411),brow_end=(837,462),
        browbone=(1012,449),radix=(997,474),root=(988,490),
        dorsum=(1046,564),supratip=(1078,615),nose=(1079,632),wing=(974,617),
        alar=(954,648),nostril=(1016,644),columella=(1023,667),
        lip_top=(1038,734),upper=(1033,740),lower=(1037,771),
        seam=(1032,750),corner=(950,755),lip_bottom=(1030,782),sulcus=(1039,799),
        chin_tip=(1076,940),chin=(954,1074),jaw_neck=(806,1036),beard_chin=(1015,1063),
        ear_top=(544,493),ear_bottom=(588,720),helix=(475,556),tragus=(584,596),
        widow=(947,289),nape=(260,1047))
}
