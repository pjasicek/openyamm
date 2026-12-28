"""Compare cached, retargeted library takes on the new body. No donor wrists."""
from motion import *
from render import render, sheet, OUT, active
import json
gp=json.loads((P/'scripts/grip.json').read_text())
THUMB['L']=np.array(gp['base'])
for name,opts in dict(base=['w_stand','b_stand','c_stand','h_idle','w_walk','b_walk','c_walk','w_run','b_run','g_run'],
                      action=['c_w1','w_w2','h_hit','c_d2','w_d1','h_die','w_f1','c_f2','m_draw','m_rec']).items():
    imgs=[]; ids=[]
    for src in opts:
        c=load(src,not src.startswith('m_'))
        R,root=sample(c,np.linspace(0,c['t'][-1],6))
        for s in 'LR':
            h=ix[f'B_{s}_Hand']
            R[:,h]=R[:,par[h]]@BR[par[h]].T@BR[h]
            fingers(R,s,np.array(gp['hinge'])[None] if s=='L' else np.zeros((1,5,3)))
        for k in ['Bow','BowNock','BowTop','BowBottom']: R[:,ix[k]]=R[:,ix['B_L_Hand']]@BR[ix['B_L_Hand']].T@BR[ix[k]]
        rolls(R)
        v=skin(R,fk(R,root))
        for j,q in enumerate(v):
            imgs.append(render(q,-30,182,188,(*root[j,:2],.91+max(0,q[:,2].max()-1.98)),2.27,visible=active))
            ids.append(src if not j else '')
    sheet(imgs,6,ids).save(OUT/f'audition_{name}.png')
