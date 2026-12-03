"""Write the nine binding rows with the measured contact strides and check their actual floor/gait contracts."""
import copy,json,re,sys
from pathlib import Path
import numpy as np
import yaml
P=Path(__file__).resolve().parents[1]
C=P.parent
sys.path[:0]=[str(C/'claude_shared/floor'),str(C/'claude_shared/postprocess')]
import floor_audit,gait_audit
src=P/'work/before_rework'
rows=yaml.safe_load((src/'actors_entries.yml').read_text())
measured={}
for line in (P/'review/stride.txt').read_text().splitlines():
    role,_,l,r=re.match(r'(\w+)\s+T ([\d.]+)\s+L ([\d.]+) \(\d+\)\s+R ([\d.]+) \(\d+\)',line).groups()
    measured[role]=round((float(l)+float(r))/2,4)
for a in rows:
    a['animation'].update(stride_length=measured['Walking'],run_stride_length=measured['Jog'])
    assert a['clips']['attack_melee']==a['animation']['cast']==a['clips']['attack_ranged']=='Standing'
assert len(rows)==len(set(a['skin'] for a in rows))==9
(P/'export/actors.fragment.yml').write_text('# MM7 descriptors 322–330. Measured planted-sole strides.\n'+yaml.safe_dump(rows,sort_keys=False))
for version,path,source in [('before',src/'mm7_m302.glb',yaml.safe_load((src/'actors_entries.yml').read_text())),
                            ('after',P/'export/mm7_m302.glb',copy.deepcopy(rows))]:
    for a in source: a['model']=str(path)
    floors=floor_audit.audit('mm7',None,2.5,.01,source)
    gait={k:gait_audit.audit('mm7',None,source,k) for k in ('standard','maw')}
    (P/f'review/{version}_floor_gait.json').write_text(json.dumps({'floor':floors,'gait':gait},indent=1))
    print(version,floors[0],gait['standard'][0],flush=True)
