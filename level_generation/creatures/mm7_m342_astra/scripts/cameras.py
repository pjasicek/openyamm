"""Hand picks on the supplied 1254 px portraits. 10 is the source of the mirrored 08."""
import numpy as np
height={6:631,7:632,8:591,10:591}
points={
6:dict(inner=(689,448),outer=(767,441),lid_top=(728,424),lid_low=(727,451),eye=(727,437),
       crease=(728,418),brow_inner=(678,414),brow=(751,385),brow_end=(790,404),
       inner_R=(607,448),outer_R=(529,442),lid_top_R=(569,424),lid_low_R=(569,451),eye_R=(568,437),
       crease_R=(569,417),brow_inner_R=(619,414),brow_R=(548,385),brow_end_R=(513,405),
       nose=(649,521),alar=(691,539),alar_R=(606,539),nostril=(670,537),nostril_R=(626,537),
       columella=(649,553),lip_top=(649,585),cupid=(664,579),cupid_R=(633,580),seam=(649,606),
       lip_bottom=(648,635),corner=(709,607),corner_R=(586,607),ear_bottom=(806,566),
       ear_bottom_R=(467,569),chin=(648,716),part=(650,290)),
7:dict(inner_R=(802,435),outer_R=(727,426),lid_top_R=(768,412),lid_low_R=(769,439),eye_R=(772,425),
       crease_R=(768,405),brow_inner_R=(831,401),brow_R=(751,371),brow_end_R=(707,388),
       inner=(865,438),outer=(914,434),lid_top=(894,417),lid_low=(892,444),eye=(895,430),
       crease=(892,410),brow_inner=(877,401),brow=(914,376),
       nose=(885,506),alar_R=(818,524),nostril_R=(847,525),columella=(877,540),
       lip_top=(863,573),cupid_R=(852,568),seam=(863,594),lip_bottom=(853,624),corner_R=(786,598),
       ear_bottom_R=(551,566),chin=(821,708),part=(855,281),lip_side_R=(819,578),
       mouth_R=(816,596),lower=(869,609)),
8:dict(outer=(416,402),lid_top=(383,391),lid_low=(385,413),eye=(383,402),crease=(383,384),
       brow_inner=(338,372),brow=(395,344),brow_end=(429,366),browbone=(313,352),
       radix=(323,383),root=(321,402),dorsum=(294,439),supratip=(278,467),nose=(277,477),
       wing=(322,481),alar=(353,496),nostril=(305,494),columella=(307,507),philtrum=(307,530),
       lip_top=(307,535),upper=(302,546),seam=(314,559),lower=(307,574),lip_bottom=(317,587),
       corner=(371,564),sulcus=(324,605),chin_tip=(320,637),chin=(363,668),ear_bottom=(603,531),
       lip_side=(334,545),mouth=(345,560),cupid=(311,534))}
points[10]={k:(1253-x,y) for k,(x,y) in points[8].items()}

def sample(i,marks):
    return {k+'_R' if i==10 and k+'_R' in marks else k:p for k,p in points[i].items()}

def axes(a,pitch,roll):
    a,p,r=np.radians([a,pitch,roll])
    u=np.array([np.cos(a),np.sin(a),0])
    z=np.array([-np.sin(a)*np.sin(p),np.cos(a)*np.sin(p),np.cos(p)])
    return np.array([u*np.cos(r)+z*np.sin(r),u*np.sin(r)-z*np.cos(r)]).T
