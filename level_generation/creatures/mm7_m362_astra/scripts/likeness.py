"""Front dimensions use 06. Profile measurements use 10 at the same plate scale."""
import numpy as np
from PIL import Image,ImageDraw

# Caliper stations traced at 1254 px. Jaw and chin widths at gonion and the turn onto the chin pad.
# The hidden upper helix is inferred by continuing the exposed arc up under the temple.
master={'Hairline to chin':795-262,'Cheekbones':837-410,'Jaw':809-430,'Chin':712-554,
        'Nose length':572-418,'Nose width':692-583,'Mouth':711-557,
        'Brow to lid':419-390,'Lid aperture':448-419,'Ear':593-438,
        'Tip beyond root':1009-940,'Chin minus lower lip':951-957,
        'Angle behind chin':890-644,'Angle above chin':795-687}
# Trace the visible mass. Omit wisps reaching over the brow and neck.
inner=[(946,349),(934,313),(924,282),(908,263),(876,249),(834,243),(808,256),
       (786,288),(770,328),(744,364),(708,395),(681,456),(671,503),(644,516),(630,478),
       (625,456),(597,457),(548,470),(517,482),(502,512),(507,540),(523,581),
       (547,624),(534,670),(505,713),(468,755),(433,756),(404,781),(389,794)]
def hair_mask():
    # The upper and outer bounds come from the master's alpha.
    im=Image.new('1',(1254,1254))
    ImageDraw.Draw(im).polygon([(0,0),(1254,0),(1254,353),*inner,(330,805),(0,805)],1)
    return np.array(im)

def calipers(stats,v,neck):
    p={k:np.array(q) for k,q in stats['landmarks_mm'].items()}
    unit=2*p['eye'][0]
    def height(a,b):return p[a][2]-p[b][2]
    measurements=[height('widow','chin'),2*p['zygoma'][0],2*p['jaw_angle'][0],2*p['mandible5'][0],
        height('radix','columella'),2*p['alar'][0],2*p['corner'][0],
        height('brow','lid_top')-.5*height('brow','brow_base'),height('lid_top','lid_low'),
        height('ear_bottom','ear_top')*-1,p['root'][1]-p['nose'][1],p['lower'][1]-p['chin_tip'][1],
        p['jaw_angle'][1]-p['chin'][1],height('jaw_angle','chin')]
    stats['calipers']={}
    for (name,px),value in zip(master.items(),measurements):
        stats['calipers'][name]=np.round([px/191,value/unit,100*abs(value/unit*191/px-1)],4).tolist()
    a,b=p['chin']-p['jaw_neck'],v[neck[0][0]]-p['jaw_neck']
    stats['throat_angle']=round(float(np.degrees(np.arccos(a@b/np.linalg.norm(a)/np.linalg.norm(b)))),3)
    print(stats['calipers'],stats['throat_angle'])
