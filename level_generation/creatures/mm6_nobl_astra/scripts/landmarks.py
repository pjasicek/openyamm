"""Hand observations in original 1254 px coordinates. Profile rows sample both silhouettes."""
import numpy as np
from photos import stats,bust,reference
points={
6:dict(inner=(670,411),outer=(750,405),lid_top=(710,391),lid_low=(711,415),eye=(711,401),
       crease=(712,384),brow_inner=(668,376),brow=(751,360),brow_end=(775,375),
       inner_R=(590,409),outer_R=(511,405),lid_top_R=(552,392),lid_low_R=(552,415),eye_R=(552,401),
       crease_R=(552,384),brow_inner_R=(593,376),brow_R=(510,360),brow_end_R=(486,375),
       nose=(631,517),alar=(677,520),alar_R=(586,521),nostril=(656,525),nostril_R=(605,525),
       columella=(631,539),seam=(630,599),lip_bottom=(630,621),chin=(629,718),part=(626,216),
       whisker_top=(673,546),whisker_top_R=(586,546),whisker_edge=(740,624),whisker_edge_R=(520,624),
       whisker_tip=(728,656),whisker_tip_R=(535,656),split=(631,578)),
7:dict(eye_R=(718,398),inner_R=(748,408),outer_R=(664,401),lid_top_R=(716,388),lid_low_R=(714,411),
       brow_inner_R=(764,375),brow_R=(670,355),brow_end_R=(627,375),crease_R=(712,384),
       eye=(839,396),lid_top=(839,386),lid_low=(838,407),outer=(855,394),inner=(809,403),
       brow_inner=(815,375),brow=(857,357),nose=(833,503),alar_R=(757,512),nostril_R=(793,515),
       columella=(807,529),part=(777,220),whisker_tip_R=(682,648),whisker_edge_R=(670,603),
       whisker_bottom_R=(765,591),radix=(795,372),seam=(798,589),lip_bottom=(798,608),
       chin=(771,702),chin_tip=(803,672),temple_line_R=(700,232),whisker_top_R=(768,537)),
8:dict(eye=(374,377),outer=(409,381),lid_top=(377,368),lid_low=(377,390),crease=(381,363),
       brow_inner=(336,353),brow=(393,335),brow_end=(443,356),browbone=(322,342),
       root=(327,377),radix=(323,365),nose=(270,479),wing=(340,480),alar=(353,489),
       nostril=(318,491),columella=(309,504),whisker_tip=(405,625),whisker_edge=(410,592),
       whisker_front=(289,538),whisker_top=(321,508),lower=(313,578),sulcus=(323,610),chin_tip=(315,649),
       chin=(356,685)),
10:dict(eye=(863,387),outer=(823,394),lid_top=(863,379),lid_low=(861,400),crease=(859,372),
       brow_inner=(902,354),brow=(845,342),brow_end=(802,364),browbone=(918,354),
       root=(911,386),radix=(915,372),nose=(967,492),wing=(901,491),alar=(887,502),
       nostril=(923,505),columella=(930,517),whisker_tip=(830,640),whisker_edge=(830,608),
       whisker_front=(950,551),whisker_top=(919,521),lower=(931,590),sulcus=(921,624),chin_tip=(929,663),
       chin=(892,697))}
height={6:663,7:652,8:636,10:648}
def landmarks(i,b,pr):
    p={}
    def point(name,ref,q):
        p[name]=dict(reference=ref,projection=np.round(q,2).tolist(),error_pct=round(float(np.linalg.norm(q-ref))*100/height[i],3))
    for k,target in points[i].items():
        name=k+'_R' if i==10 and k+'_R' in stats['landmarks'] else k
        point(k,target,pr(stats['landmarks'][name])[:2])
    if i in (8,10):
        a=reference(i)[1]
        for j in (187,220,262,345,435,532,595):
            edge=0 if i==10 else -1
            point('occiput_'+str(j),[int(np.flatnonzero(a[j])[edge]),j],np.array([np.flatnonzero(b[j])[edge],j]))
    return p
if __name__=='__main__':
    from photos import capture
    for i in points:
        _,_,pr,_,a,b=capture(i)
        m=landmarks(i,b,pr)
        s=slice(0,bust[i][3]+height[i])
        print(i,'head IoU',(a&b)[s].sum()/(a|b)[s].sum())
        print(' '.join('%s:%d/%d'%(k,*np.round(np.subtract(v['projection'],v['reference']))) for k,v in m.items() if v['error_pct']>1.8))
