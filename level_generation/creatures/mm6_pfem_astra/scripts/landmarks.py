"""Bust cameras and anatomical picks on the native 1254 px references, in image coordinates."""
from math import sin, cos, radians

# Yaw, crown-to-chin scale, crown row, image column at world origin.
cameras={6:(0,1045,20,640),7:(42,966,28,611),8:(90,948,30,650),9:(180,968,27,628)}

def project(i,point):
    angle,height,top,axis=cameras[i]
    x,y,z=point
    t=radians(angle)
    return (axis+(cos(t)*x+sin(t)*y)*height/232, top+(1660-z)*height/232)

# Left is her left. Omit occluded features, e.g. the far nostril in 07 and the jaw-neck junction in 06.
points={
 6:dict(inner=(710,624),outer=(843,608),lid_top=(778,585),lid_low=(778,629),eye=(779,604),
        crease=(778,573),brow_inner=(696,561),brow=(821,525),brow_end=(889,550),bridge=(678,613),
        inner_R=(567,624),outer_R=(433,608),lid_top_R=(499,585),lid_low_R=(499,630),eye_R=(500,605),
        crease_R=(499,573),brow_inner_R=(581,557),brow_R=(456,525),brow_end_R=(389,550),bridge_R=(601,613),
        nose=(641,764),alar=(717,779),alar_R=(564,779),nostril=(682,792),nostril_R=(600,792),
        columella=(641,809),philtrum=(641,838),lip_top=(641,866),cupid=(667,859),cupid_R=(615,859),
        seam=(642,895),lip_bottom=(642,940),corner=(751,887),corner_R=(531,889),
        cheek=(838,712),cheek_R=(440,712),jaw=(890,924),jaw_R=(391,924),chin=(641,1065),
        ear_top=(973,658),ear_bottom=(936,802),ear_top_R=(304,656),ear_bottom_R=(343,804)),
 7:dict(inner=(419,591),outer=(530,579),lid_top=(462,553),lid_low=(461,597),eye=(461,573),
        crease=(460,544),brow_inner=(366,534),brow=(483,502),brow_end=(584,538),
        inner_R=(318,590),outer_R=(246,567),lid_top_R=(278,559),lid_low_R=(278,599),eye_R=(277,578),
        brow_R=(240,505),brow_inner_R=(302,539),bridge=(364,579),root=(321,577),
        nose=(264,714),alar=(394,725),nostril=(337,739),columella=(306,756),philtrum=(304,779),
        lip_top=(320,803),cupid=(340,798),upper=(290,815),seam=(317,833),corner=(452,825),
        lip_bottom=(328,874),cheek=(511,656),jaw=(738,852),chin=(375,994),chin_tip=(308,950),
        jaw_neck=(444,990),ear_top=(869,631),ear_bottom=(816,761),helix=(900,694)),
 8:dict(inner=(293,579),outer=(361,565),lid_top=(308,544),lid_low=(308,583),eye=(307,562),
        crease=(312,535),brow_inner=(237,514),brow=(311,490),brow_end=(406,516),
        browbone=(196,498),radix=(216,531),root=(227,564),bridge=(262,570),
        dorsum=(189,631),supratip=(154,692),nose=(152,701),wing=(216,696),
        alar=(266,711),nostril=(210,722),columella=(201,744),philtrum=(204,770),
        lip_top=(198,790),cupid=(214,784),upper=(195,797),lower=(208,841),
        seam=(217,817),corner=(309,811),lip_bottom=(225,859),sulcus=(232,885),
        cheek=(333,650),jaw=(615,837),chin_tip=(230,934),chin=(286,978),
        jaw_neck=(423,963),ear_top=(710,628),ear_bottom=(686,746),helix=(766,685))
}
