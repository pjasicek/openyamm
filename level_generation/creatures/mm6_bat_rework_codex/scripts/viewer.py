"""Build the shared comparison viewer against this project's two pairs of GLBs."""
from pathlib import Path
import json
import yaml
P=Path(__file__).resolve().parents[1]
src=P.parent/'audit_mm678_20261111/compare_viewer'
out=P/'review/viewer'
page=(src/'index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Left shows the approved MM6 bat. Right shows the LoMM BAT pilot.').replace('After (installed)','Candidate')
page=page.replace('let target = centre.clone(), dist = h * 2.2, dir;', 'let target = new THREE.Vector3(0,0.35,0), dist = 2.85, dir;')
page=page.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;",
  "target.copy(sides.before.root.getObjectByName('Head').getWorldPosition(new THREE.Vector3())).lerp(sides.after.root.getObjectByName('Head').getWorldPosition(new THREE.Vector3()),0.5); dist = 0.58;")
page=page.replace("case 'back':", "case 'underside': dir = new THREE.Vector3(0.35,-0.95,0.4); break;\n    case 'back':")
page=page.replace('<option>back</option>', '<option>back</option><option>underside</option>')
page=page.replace('if (qt !== null && !playing) { fraction = Number(qt); setFraction(); }','if (qt !== null && !playing) { fraction = Number(qt); setFraction(); frameCamera($(\'view\').value); }')
page=page.replace("<option>back</option>", "<option>back</option><option>opposite side</option><option>wing claw</option>")
page=page.replace("case 'side':", """case 'opposite side': dir=new THREE.Vector3(-1,.08,0);break;
    case 'wing claw': target.copy(sides.after.root.getObjectByName('Finger1a_L').getWorldPosition(new THREE.Vector3()));dist=.86;dir=new THREE.Vector3(.2,.8,1);break;
    case 'side':""")
page=page.replace('<title>', '<link rel="icon" href="data:,"><title>')
page=page.replace("['dying', 'Death'],", "['dying', 'Death'], ['dead','Dead'],")
page=page.replace("scale / (t.before.scale || 1)", "scale / 155")
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
(out/'index.html').write_text(page)
models=[]
for stem,world in [('mm6_bat','mm6')]:
    rows=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text())
    tiers=[]
    for row in rows:
        binding=dict(skin=row['skin'],scale=row['scale']*{'bat_a':1,'bat_b':.799988/.699997,'bat_c':.849991/.699997}[row['skin']],yaw=row['yaw_offset'],attachments=[],
                     clips={**row['clips'],**{k:row['animation'][k] for k in ('cast','run')}})
        tiers.append(dict(descriptor=row['descriptor'],before=binding,after=binding))
    models.append(dict(stem=stem,worlds=[world],name=rows[0]['descriptor'][:-2],streams=['rebuild'],
        before=f'../../work/before_rework/{stem}.glb',after=f'../../export/{stem}.glb',tiers=tiers,
        notes=[dict(stream='rebuild',status='LoMM BAT',text='The bite lands at 0.393 s. Fly serves standing and travel.')]))
(out/'manifest.json').write_text(json.dumps({'models':models},indent=2))

