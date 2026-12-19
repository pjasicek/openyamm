"""Source motion check in Blender coordinates. Stick figures at equal actor height."""
from inputs import *
from PIL import ImageDraw
sources=[
    ('installed mage',root/'assets_source/worlds/mm6/models/mm6_pmn2.glb',
     [4,48,34,33,32,77,76,75,4,3,2,9,8,7,74,72],None),
    ('fitted peasant',P.parent/'mm6_pman_astra/export/mm6_pman_astra.glb',
     [104,68,66,60,53,99,93,86,10,9,2,21,20,13],None),
    ('MM9 pmale',P.parent/'mm9_peasantm1d_claude/source/mm9_lib/pmale.glb',
     [1,6,17,18,19,9,10,11,28,29,30,24,25,26],
     ['stand1','walk3','run','run2','fidget1','fidget2','die1','wince1','wince2']),
    ('Relax',root/'anim_library/humanoid_set/Relax.glb',
     [51,0,38,37,36,19,18,17,49,48,47,45,44,43],
     ['RelaxIdle','RelaxWalkForward','RelaxRunForward','RelaxFall'])]
out=P/'review/s2'
out.mkdir(exist_ok=True)
data={}
for index,(label,file,ids,clips) in enumerate(sources):
    m=Model(Glb(file))
    clips=clips or list(m.clips)
    pic=Image.new('RGB',(1490,len(clips)*161),'#242932')
    draw=ImageDraw.Draw(pic)
    for j,k in enumerate(clips):
        end=m.clip_times(k)[-1]
        q=np.stack([m.world(m.sample(k,t))[ids,:3,3] for t in np.linspace(0,end,61)])[:,:,[0,2,1]]*[1,-1,1]
        q[:,0]=(q[:,8]+q[:,11])/2
        data[label+'/'+k]=q
        draw.text((10,j*161+55),f'{label}\n{k}\n{end:.3f}s',fill='white')
        for d,i in enumerate(range(0,61,10)):
            for mode in [0,1]:
                v=q[i]-q[i,0]
                s=66/max(np.linalg.norm(v[1]),np.linalg.norm(v[9]-v[8])+np.linalg.norm(v[10]-v[9]))
                pts=v[:,[mode,2]]*[s,-s]+[182+186*d+91*mode,161*j+76]
                for chain in ([0,1],[1,2,3,4],[1,5,6,7],[0,8,9,10],[0,11,12,13],[14,15]):
                    if max(chain)>=len(ids):continue
                    draw.line([tuple(pts[u]) for u in chain],fill='#ebb770' if min(chain)>=14 else '#8dceb9',width=2)
    pic.save(out/f'audition{index}.png')
np.savez(work/'audition.npz',**data)
