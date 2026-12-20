"""Repeat the approved bell-area test on the exported levels at the same wrist extrema."""
from level_view import *
from bind import sides,side_ids,stage6

clips=json.loads((out/'s2/gates.json').read_text())
frames={'Standing':[0], **{k:list(map(int,clips[k]['swing_views'])) for k in ['Walk2','Jog']}}
record=[]
for l in range(4):
    if l:
        src=np.load(s4/f'body{l}_bake.npz')
        f=src['tri']
        lining=src['groups']=='lining'
        cloth=lining|(src['groups']=='bells')
    else:
        f=T[group==0]
        lining=tags[group==0]=='Lining'
        cloth=lining|(tags[group==0]=='Sleeve')
    bells={k:cloth&np.isin(f,side_ids(sum(sections['bell'][1:],[]),s)).any(1) for k,s in sides}
    for clip,keys in frames.items():
        for key in keys:
            g=geometry(l,clip,key/60)
            for angle in [0,180,90,-90]:
                ids=visible_triangles(g['pose'],angle,3000,3600,2,g['T'])
                pixels=np.bincount(ids.ravel(),minlength=len(f)+1)[1:len(f)+1]
                for side,mask in bells.items():
                    area=int(pixels[mask].sum())
                    if not area:continue
                    pale=int(pixels[mask&lining].sum())
                    record.append(dict(lod=l,clip=clip,frame=key/2,angle=angle,side=side,
                                       pixels=area,lining=pale,percent=round(100*pale/area,3)))
    print(l,[(k,max(a['percent'] for a in record if a['lod']==l and a['clip']==k)) for k in frames],flush=True)
(r4/'lining.json').write_text(json.dumps(record,indent=2)+'\n')
if stage6:
    assert all(100*a['lining']<=(45 if abs(a['angle'])==90 else 30)*a['pixels']
               for a in record if a['clip']=='Standing')
else:assert all(4*a['lining']<=a['pixels'] for a in record)
