"""Observations in the full-size HD portraits. 08 is a reflection of 10."""
import numpy as np
height={6:762,7:721,8:764,10:764}
points={
6:dict(inner=(684,444),outer=(780,438),lid_top=(731,419),lid_low=(731,448),eye=(731,434),
       crease=(731,413),brow_inner=(676,406),brow=(765,378),brow_end=(811,404),
       inner_R=(590,444),outer_R=(493,437),lid_top_R=(539,417),lid_low_R=(540,447),eye_R=(540,432),
       crease_R=(540,411),brow_inner_R=(602,405),brow_R=(504,375),brow_end_R=(456,405),
       nose=(639,538),alar=(692,558),alar_R=(583,557),nostril=(668,558),nostril_R=(611,556),
       columella=(637,572),lip_top=(636,622),seam=(636,639),lip_bottom=(636,667),
       corner=(711,642),corner_R=(557,642),ear_bottom=(840,593),ear_bottom_R=(401,592),
       widow=(643,262),recession=(754,245),recession_R=(508,243),chin=(635,795)),
7:dict(inner_R=(755,423),outer_R=(674,416),lid_top_R=(720,398),lid_low_R=(720,425),eye_R=(720,411),
       crease_R=(719,391),brow_inner_R=(799,387),brow_R=(681,357),brow_end_R=(621,391),
       inner=(841,422),outer=(899,419),lid_top=(871,407),lid_low=(871,433),eye=(871,421),
       crease=(868,401),brow_inner=(841,398),brow=(891,369),
       nose=(875,507),alar_R=(770,525),nostril_R=(811,526),columella=(845,542),
       lip_top=(823,590),seam=(822,607),lip_bottom=(817,634),corner_R=(737,608),
       ear_bottom_R=(467,565),tragus_R=(481,504),helix_R=(397,479),
       widow=(817,261),recession_R=(697,235),chin=(794,757),cupid_R=(805,583)),
10:dict(outer=(825,437),lid_top=(867,419),lid_low=(867,450),eye=(866,436),crease=(864,410),
       brow_inner=(938,407),brow=(858,375),brow_end=(786,411),browbone=(958,398),
       radix=(941,418),root=(940,431),dorsum=(980,486),supratip=(1006,523),nose=(1009,539),
       wing=(919,537),alar=(907,558),nostril=(956,555),columella=(959,572),philtrum=(955,601),
       upper=(966,627),lower=(956,654),lip_bottom=(954,670),corner=(886,643),sulcus=(936,698),
       chin_tip=(951,747),chin=(890,795),ear_bottom=(582,584),helix=(507,492),
       concha=(566,507),tragus=(597,516),antihelix=(531,498),burn=(652,510),widow=(911,269))}
points[8]={k:(1253-x,y) for k,(x,y) in points[10].items()}
def landmarks(i,project,stats):
    result={}
    for name,(x,y) in points[i].items():
        key=name+'_R' if i==10 and name+'_R' in stats['landmarks_mm'] else name
        px,py,_=project(stats['landmarks_mm'][key])
        result[key]=dict(reference=[x,y],projection=[round(px,2),round(py,2)],
                         error_pct=round(float(np.hypot(x-px,y-py)*100/height[i]),4))
    return result
