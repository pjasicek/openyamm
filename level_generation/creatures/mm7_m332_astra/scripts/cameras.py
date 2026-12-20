"""Hand observations in original master pixels. Crown-to-chin units for the four portraits."""
import numpy as np
height={6:495,7:542,9:519,10:585,8:585}
points={
6:dict(inner=(662,433),outer=(727,423),lid_top=(695,417),lid_low=(695,436),eye=(695,425),
       crease=(695,411),brow_inner=(651,416),brow=(726,391),brow_end=(748,397),
       inner_R=(595,433),outer_R=(529,424),lid_top_R=(564,418),lid_low_R=(564,436),eye_R=(564,426),
       crease_R=(564,412),brow_inner_R=(608,416),brow_R=(532,392),brow_end_R=(510,399),
       nose=(631,512),alar=(665,515),alar_R=(594,515),nostril=(648,520),nostril_R=(611,520),
       columella=(631,531),lip_top=(630,562),seam=(630,574),lip_bottom=(630,589),
       corner=(681,575),corner_R=(579,575),ear_bottom=(779,518),ear_bottom_R=(478,519),
       ear_top=(864,357),ear_top_R=(391,357),widow=(629,302),recession=(705,272),
       recession_R=(551,274),chin=(629,664),cupid=(642,558),cupid_R=(617,558)),
7:dict(inner_R=(787,401),outer_R=(719,390),lid_top_R=(756,380),lid_low_R=(757,403),eye_R=(757,392),
       crease_R=(752,375),brow_inner_R=(811,376),brow_R=(731,349),brow_end_R=(692,363),
       inner=(850,401),outer=(896,392),lid_top=(877,383),lid_low=(877,404),eye=(876,393),
       tear_R=(780,401),tear=(856,401),crease=(877,376),brow_inner=(851,378),brow=(903,349),
       brow_end=(920,352),brow_base_R=(732,362),brow_mid_R=(766,375),brow_start_R=(804,369),
       brow_base=(900,361),brow_mid=(877,371),brow_start=(855,371),wing_R=(791,480),lip_side_R=(784,535),
       corner=(857,548),radix=(860,386),root=(861,395),
       nose=(849,486),alar_R=(789,489),nostril_R=(816,491),columella=(840,502),
       lip_top=(823,535),seam=(822,547),lip_bottom=(816,566),corner_R=(765,550),
       ear_bottom_R=(576,496),ear_top_R=(455,318),widow=(833,253),recession_R=(731,219),
       mouth_R=(791,547),chin=(792,648),cupid_R=(806,531),philtrum=(830,519),
       rim_upper_R=(515,344),helix_R=(500,414),ear_out_R=(532,450)),
10:dict(outer_R=(834,389),lid_top_R=(868,377),lid_low_R=(868,400),eye_R=(867,388),crease_R=(864,372),
       brow_R=(855,345),brow_end_R=(812,355),browbone=(949,374),
       radix=(944,387),root=(935,395),dorsum=(959,444),supratip=(972,474),nose=(974,489),
       wing_R=(895,487),alar_R=(891,493),nostril_R=(930,497),columella=(941,510),
       upper=(937,548),lower=(930,570),lip_bottom=(919,581),corner_R=(874,563),sulcus=(913,600),
       chin_tip=(917,637),chin=(880,669),ear_bottom_R=(633,497),ear_top_R=(501,304),
       helix_R=(559,426),concha_R=(613,421),tragus_R=(635,422),antihelix_R=(590,408),
       widow=(916,246),rim_upper_R=(560,327),ear_mid_R=(537,391),ear_out_R=(581,455)),
9:dict(ear_top=(397,375),ear_top_R=(890,375),ear_bottom=(487,531),ear_bottom_R=(798,531),
       rim_upper=(441,397),rim_upper_R=(847,397),helix=(436,460),helix_R=(851,460))}
points[8]={k.replace('_R',''):(1253-x,y) for k,(x,y) in points[10].items()}

def orient(v,section,tri,tags,angles):
    # Compare different stances without changing limb lengths, girth or torso shape.
    from scipy.spatial.transform import Rotation
    p=v.copy()
    def rotate(indices,pivot,angles,blend=1):
        m=Rotation.from_euler('xyz',angles,degrees=True).as_matrix()
        p[indices]+=((p[indices]-pivot)@(m.T-np.eye(3)))*blend
    for side,(start,end,rows),angle in zip((1,-1),section['arms'],np.reshape(angles[:12],(2,6))):
        arm=np.arange(start,end)
        blend=np.clip((arm-start)/(rows[4][0]-start),0,1)
        wrist,elbow,twist=angles[12:15] if side==1 else angles[15:18]
        rotate(arm,(side*411,-41,960),[0,wrist,twist],np.clip((994-v[arm,2:])/60,0,1))
        rotate(arm,(side*309,23,1167),[0,elbow,0],np.clip((1220-v[arm,2:])/90,0,1))
        rotate(arm,(side*193,8,1374),[angle[0],angle[1],0],blend[:,None])
        mask=np.unique(tri[np.isin(tags,['Shoe','Trousers','Sole','Wrap','Trim'])])
        leg=mask[(v[mask,2]<950)&(side*v[mask,0]>0)&(abs(v[mask,0])<350)]
        rotate(leg,(side*198,40,100),[0,0,angle[5]],np.clip((275-v[leg,2:])/150,0,1))
        rotate(leg,(side*150,-1,542),[angle[4],0,0],np.clip((597-v[leg,2:])/120,0,1))
        rotate(leg,(side*104,0,897),[angle[2],angle[3],0],np.clip((950-v[leg,2:])/150,0,1))
    head=np.arange(section['head'])
    rotate(head,(0,-7,1549),[0,0,angles[18]])
    for i,row in enumerate(section['neck'][:3]):
        rotate(row,(0,-7,1549),[0,0,angles[18]*(.75-i*.25)])
    for i,row in enumerate(section['tail']):
        rotate(row,(0,-7,1549),[0,0,angles[18]*max(0,1-max(0,i-3)/5)])
        rotate(row,(0,88,1592),[0,angles[19],0],np.clip((i-3)/2,0,1))
    # The hips face nearer to the camera in the three-quarter study.
    hips=np.arange(section['arms'][0][0])
    hips=hips[v[hips,2]<1200]
    rotate(hips,(0,0,940),[0,0,angles[20]],np.clip((1113-v[hips,2:])/91,0,1))
    return p

# Body uses a pivot at mid-height, portrait at eye height. Last field is inverse distance in 10 m units.
body={
 0:(-29.577,2.767,535.77,.83050,29.96,-1.406,2.002),
 1:(.826,7.172,523.82,.81236,42.10,-.13,.08658),
 2:(178.401,6.814,511.43,.83083,19.71,.054,.93462),
 3:(79.682,8.488,510.15,.80548,18.23,-.392,.93116),
 4:(-77.884,5.367,512.02,.79558,34.48,-1.304,1.3176)}
bust={
 6:(-.644,1.485,626.44,2.11828,422.21,.264,1.375),
 7:(-37.314,2.758,664.315,2.28247,372.808,2.693,.00178),
 9:(180.209,.131,641.289,2.20919,429.152,-.085,0),
 10:(-84.83,-1.669,606.49,2.47915,389.625,.663,0)}
a,e,x,s,y,r,d=bust[10]
bust[8]=(-a,e,1254-x,s,y,-r,d)
stance=[-5.38,4.747,4.601,-2.263,4.732,7.687, -.07,4.296,3.982,.047,3.467,7.984,
        -4.988,-4.791,-19.145, -2.12,4.179,-11.92,12.689,15.726,-7.314]
