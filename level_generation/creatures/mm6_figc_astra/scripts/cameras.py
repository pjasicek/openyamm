"""One orthographic camera per source. Angles in degrees, scale in pixels per mm."""
import numpy as np
views={
 0:(-28.80,-1.89,.824,487.2,771.7,1505.2/1765),
 1:(-.58,1.96,.756,505.65,771.8,1490.73/1765),
 2:(174.4,7.665,-.052,511.6,757.18,1473.96/1765),
 3:(87.32,-1.599,.514,509.91,761.1,1444.9/1765),
 4:(-85.66,-3.995,1.1025,496.7,754.1,1437.06/1765),
 6:(-.26,1.716,.065,627.5,115.84,2.389),
 7:(-31.58,-3.3,-1.02,644,119.9,2.434),
 8:(90.757,-1.232,.187,589.9,123.4,2.36),
 9:(180.09,12,-.178,625.97,122.18,2.436),
 10:(-92.14,.216,-.057,670.3,116.96,2.305)
}
def camera(i):
    yaw,tilt,roll,x,y,s=views[i]
    a,t,r=np.radians([yaw,tilt,roll])
    u=np.array([np.cos(a),np.sin(a),0])
    up=np.array([-np.sin(t)*np.sin(a),np.sin(t)*np.cos(a),np.cos(t)])
    m=np.array([[np.cos(r),np.sin(r)],[np.sin(r),-np.cos(r)]])@np.array([u,up])
    return np.array([0,0,1765 if i>=6 else 882.5]),m,np.array([x,y]),s
def project(i,v):
    c,m,p,s=camera(i)
    return ((v-c)@m.T)*s+p
def projections(i,stats):
    raw=stats['landmarks_mm']
    out={k:project(i,v) for k,v in raw.items()}
    # The brow has no hair geometry. Pick the centre of its exposed soft ridge.
    for side in ('','R'):
        key='brow_mid'+side
        out[key]=(out['ridge_a'+side]+out['ridge_b'+side])/2
    out['crown']=(out['top']+out['topR'])/2
    return out

# Source pixels picked on the 1254 px portraits. R is the fighter's right.
points={
 6:dict(crown=(626,115),horn=(880,126),hornR=(372,126),h1top=(808,245),h1topR=(447,245),
        h1bottom=(840,390),h1bottomR=(413,390),h8bottom=(962,240),h8bottomR=(290,240),
        browCentre=(650,388),browCentreR=(607,388),browMid=(688,379),browMidR=(565,379),
        browCorner=(758,376),browCornerR=(497,376),edge0=(792,424),edge0R=(462,424),
        edge4=(732,495),edge4R=(524,495),edge7=(732,687),edge7R=(523,687),
        inner=(670,422),innerR=(587,422),outer=(739,419),outerR=(517,419),
        lid_top=(705,405),lid_topR=(550,405),lid_low=(705,426),lid_lowR=(550,426),
        eye=(704,414),eyeR=(550,414),brow_mid=(693,393),brow_midR=(562,393),
        bar=(650,468),barR=(611,468),nose_end=(650,510),nose_endR=(610,510),tip=(630,527),
        alar=(674,510),alarR=(582,510),nostril=(656,514),nostrilR=(601,514),
        corner=(689,579),cornerR=(566,579),seam=(628,575),lower=(628,592),chin=(627,695),
        crestPin0=(630,359)),
 7:dict(crown=(644,114),hornR=(420,120),horn=(871,145),browCentreR=(762,383),browCentre=(798,382),
        browCornerR=(632,371),browMidR=(716,374),edge0R=(586,421),edge4R=(663,488),
        edge7R=(660,677),edge7=(839,675),edge4=(838,486),edge0=(866,417),
        innerR=(723,418),outerR=(656,412),eyeR=(698,409),lid_topR=(698,399),lid_lowR=(698,420),
        brow_midR=(714,390),lid_top=(825,402),lid_low=(825,424),eye=(824,410),outer=(849,416),
        nose_end=(813,496),nose_endR=(782,497),tip=(800,512),nostrilR=(758,503),
        alarR=(731,501),cornerR=(713,567),corner=(814,566),seam=(777,563),lower=(779,578),
        chin=(755,681),crestPin0=(779,352)),
 8:dict(crown=(586,123),horn=(584,114),h1front=(511,313),h1back=(662,314),h1bottom=(585,390),
        h4front=(531,312),h4back=(644,312),h4bottom=(587,366),h8front=(549,249),h8back=(621,249),
        h10front=(561,190),h10back=(607,190),browMid=(351,387),browCorner=(388,373),
        edge4=(410,497),edge6=(409,645),edge7=(411,683),eye=(393,421),outer=(421,421),
        lid_top=(394,414),lid_low=(394,432),brow=(408,395),nose=(306,507),nostril=(338,512),
        alar=(371,512),barBack=(305,510),nose_end=(293,511),tip=(297,519),seam=(338,567),
        upper=(331,554),lower=(334,582),chin_tip=(330,647),skirt7_11=(823,581)),
 9:dict(crown=(627,115),horn=(375,125),hornR=(874,126),h8top=(357,245),h8topR=(894,245),
        h8bottom=(286,246),h8bottomR=(966,246),h1bottom=(415,401),h1bottomR=(840,401),
        h4bottom=(403,373),h4bottomR=(851,373),top=(605,118),topR=(648,118)),
 10:dict(crown=(676,119),hornR=(680,114),h1frontR=(754,306),h1backR=(602,307),h1bottomR=(678,387),
         h4frontR=(734,308),h4backR=(622,308),h4bottomR=(678,362),h8frontR=(717,242),h8backR=(643,242),
         h10frontR=(703,189),h10backR=(657,189),browMidR=(904,378),browCornerR=(868,367),
         edge4R=(843,484),edge6R=(844,630),edge7R=(842,669),eyeR=(860,405),outerR=(838,405),
         lid_topR=(858,398),lid_lowR=(858,416),browR=(850,382),nose=(939,486),nostrilR=(915,492),
         alarR=(883,491),barBackR=(940,492),nose_endR=(952,488),tip=(949,495),seam=(914,548),
         upper=(919,540),lower=(916,561),chin_tip=(914,626),skirt7_11R=(456,559))
}
# On the back there is no face to pick. Use the crest and both outlines of the crown,
# horn shoulders and flared neck guard at named heights.
cuts={'dome':206,'socket':344,'temple':432,'cheek':485,'nape':544,'flare':582}
