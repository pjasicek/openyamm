"""Filter the mail in linear light. Exclude neighbouring materials and empty UV space."""
import json
import numpy as np
from PIL import Image
from paint import P,mail,sample,paint_tags
from tier_textures import srgb_to_linear,LUMA

def filtered_luma(base,coverage,step):
    y,x=np.nonzero(coverage)
    i=(y//step)*(base.shape[1]//step)+x//step
    n=np.bincount(i)
    total=np.bincount(i,weights=srgb_to_linear(base[y,x]/255)@LUMA)
    return total[n>0]/n[n>0],n[n>0]

if __name__=='__main__':
    base=np.asarray(Image.open(P/'textures/figc_basecolor.png'))
    face,_,inside=sample('body',len(base))
    tags=paint_tags(np.load(P/'work/body_uv.npz'))
    chain=inside&np.isin(tags,mail)[face]
    stats={}
    for step in (1,4,8):
        y,n=filtered_luma(base,chain,step)
        mean=np.average(y,weights=n)
        sd=np.sqrt(np.average((y-mean)**2,weights=n))
        assert n.sum()==chain.sum()>100000
        stats[step]=dict(mean=mean,stddev=sd)
        assert abs(mean-stats[1]['mean'])<1e-8
    assert stats[8]['stddev']<stats[4]['stddev']<stats[1]['stddev']
    print(stats)
    (P/'review/s4c/far_mail.json').write_text(json.dumps(stats,indent=2)+'\n')
