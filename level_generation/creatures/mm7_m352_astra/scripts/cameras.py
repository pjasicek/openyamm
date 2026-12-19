"""Observed portrait features in master pixels. 08 is a reflected 10."""
from math import sin,cos,radians
import numpy as np
height={6:770,7:785,8:807,10:807}
points={
6:dict(inner=(692,445),outer=(786,439),lid_top=(738,420),lid_low=(738,451),eye=(738,435),
       crease=(738,414),brow_inner=(684,404),brow=(779,383),brow_end=(811,403),
       inner_R=(595,445),outer_R=(498,439),lid_top_R=(544,420),lid_low_R=(544,451),eye_R=(544,435),
       crease_R=(544,414),brow_inner_R=(604,404),brow_R=(507,383),brow_end_R=(468,403),
       nose=(645,553),alar=(701,567),alar_R=(588,567),nostril=(679,565),nostril_R=(616,565),
       columella=(646,581),lip_top=(646,638),seam=(646,650),lip_bottom=(646,680),
       corner=(727,652),corner_R=(562,652),ear_bottom=(848,604),ear_bottom_R=(408,604),
       widow=(644,238),recession=(764,223),recession_R=(508,226),beard_chin=(644,819)),
7:dict(inner_R=(792,450),outer_R=(700,445),lid_top_R=(753,427),lid_low_R=(755,454),eye_R=(756,441),
       crease_R=(752,422),brow_inner_R=(822,403),brow_R=(725,387),brow_end_R=(671,410),
       inner=(880,449),outer=(946,441),lid_top=(917,426),lid_low=(915,453),eye=(917,440),
       crease=(918,420),brow_inner=(894,408),brow=(941,388),
       nose=(911,552),alar_R=(808,570),nostril_R=(841,573),columella=(882,590),
       lip_top=(868,647),seam=(866,658),lip_bottom=(856,689),corner_R=(777,664),
       ear_bottom_R=(489,614),tragus_R=(489,548),helix_R=(417,528),
       widow=(837,241),recession_R=(716,227),moustache=(876,624),mouth_R=(815,661)),
8:dict(outer=(352,453),lid_top=(307,433),lid_low=(310,464),eye=(309,449),crease=(305,423),
       brow_inner=(254,416),brow=(308,392),brow_end=(366,418),browbone=(230,401),
       radix=(240,432),root=(240,449),dorsum=(198,510),supratip=(178,546),nose=(174,560),
       wing=(266,557),alar=(279,575),nostril=(214,575),columella=(218,595),moustache=(192,639),
       upper=(230,660),lower=(229,681),lip_bottom=(236,693),corner=(300,669),sulcus=(226,724),
       beard_tip=(217,780),beard_chin=(277,850),ear_bottom=(591,608),helix=(671,528),
       concha=(601,543),tragus=(578,527),antihelix=(655,519),burn=(524,515),widow=(273,264))}
points[10]={k[:-2] if k.endswith('_R') else k:(1253-x,y) for k,(x,y) in points[8].items()}

def landmarks(i,project,stats):
    result={}
    for name,(x,y) in points[i].items():
        key=name+'_R' if i==10 and name+'_R' in stats['landmarks_mm'] else name
        px,py,_=project(stats['landmarks_mm'][key])
        result[key]=dict(reference=[x,y],projection=[round(px,2),round(py,2)],
                         error_pct=round(float(np.hypot(x-px,y-py)*100/height[i]),4))
    return result
