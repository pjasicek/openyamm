from surface import *
import json
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb as PoseGlb
out={}
for name,file in [('previous',P/'work/mm6_pfem_before.glb'),('candidate',P/('work/near.glb' if '--near' in sys.argv else 'export/mm6_pfem.glb'))]:
    m=Model(PoseGlb(file));r={}
    for clip in m.clips:
        duration=float(max(m.clip_times(clip)))
        low, high=[],[]
        for sec in np.linspace(0,duration,max(2,round(duration*30)+1)):
            poses=m.skinned_positions(m.world(m.sample(clip,float(sec))))
            yy=np.concatenate([q[:,1] for q,_ in poses])
            low.append(float(yy.min()));high.append(float(yy.max()))
        r[clip]=dict(floor_min_mm=round(min(low)*1000,1),floor_max_mm=round(max(low)*1000,1),top_max_mm=round(max(high)*1000,1))
    out[name]=r
(P/'review/floor.json').write_text(json.dumps(out,indent=2)+'\n')
