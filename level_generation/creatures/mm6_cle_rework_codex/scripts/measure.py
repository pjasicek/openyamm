"""Report the same LOD0 motion score used by the batch and audit all three candidate bindings."""
from pathlib import Path
import json
import sys
import yaml
from rig import *
sys.path.insert(0,str(CROOT/'claude_shared/postprocess'))
import floor_audit,gait_audit,stride_audit
from importlib.util import spec_from_file_location,module_from_spec
check=P/'work/checks'
entries=yaml.safe_load((P/'export/actors.yml').read_text())['actors']
for a in entries:a['model']=str(P/'export/mm6_cle.glb')
for name,result in [('floor',floor_audit.audit('mm6','Cleric ?',2.5,.01,entries)),
                    ('stride',stride_audit.audit('mm6','Cleric ?',.1,entries)),
                    ('gait',gait_audit.audit('mm6','Cleric ?',entries))]:
    (check/(name+'.json')).write_text(json.dumps(result,indent=2,default=lambda v:v.item() if hasattr(v,'item') else str(v)))
audit=CROOT/'audit_mm678_20261111'
spec=spec_from_file_location('aggregate',audit/'aggregate.py');aggreg=module_from_spec(spec);spec.loader.exec_module(aggreg)
ref=json.loads((audit/'scores.json').read_text())['mm9_attack_reference']['biped']
data=json.loads((check/'motion_final/mm6_cle.json').read_text())
roles=entries[0]['clips']|{k:entries[0]['animation'][k] for k in ('run','cast')}
stand=data['clips']['Standing']['deform']
region=max((round(data['clips'][roles[r]]['deform'][a]['bad_pct']-stand[a]['bad_pct'],1),a,roles[r])
           for r in aggreg.DEFORM_ROLES if r in roles for a in stand if a in aggreg.LIVE_REGIONS)
c=data['clips']['Attack']; score=sum(c[key]/ref[key] for key in ('amp_p90','body_share','peak_speed'))/3
tex=json.loads((check/'texture.json').read_text())[0]['materials'][0]
summary={'candidate':str(P/'export/mm6_cle.glb'),'sha256':gates.Glb(P/'export/mm6_cle.glb').sha256,'attack_ratio':round(score,3),
         'attack_metrics':{k:c[k] for k in ('amp_p90','body_share','peak_speed')},'mm9_biped_reference':ref,
         'region_excess':region,'atlas_pct':tex['atlas_pct'],'fragments_pct':tex['fragment_surface_pct'],
         'lod_triangles':data['mesh']['triangles']}
(check/'summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))

