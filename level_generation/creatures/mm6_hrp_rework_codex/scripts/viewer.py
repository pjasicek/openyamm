from pathlib import Path
import json,yaml
P=Path(__file__).resolve().parents[1]
src=P.parent/'audit_mm678_20261111/compare_viewer'
out=P/'review/viewer';(P/'review/shots').mkdir(exist_ok=True)
page=(src/'index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','MM6 Harpy • December baseline and LoMM flight pilot').replace('After (installed)','Candidate')
page=page.replace('let target = centre.clone(), dist = h * 2.2, dir;', 'let target = new THREE.Vector3(0,0.94,0), dist = Math.max(4.8, 5.55 / Math.max(camera.aspect,.4)), dir;')
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;", "target.copy(sides.after.root.getObjectByName('Head').getWorldPosition(new THREE.Vector3())); target.y+=.08; dist=.66;")
for view,bone,distance in [('wing','LWing1',1.4),('palm','Socket_Palm_Right',.53),('talons','LFoot',1.55)]:
    page=page.replace("case 'back':",f"case '{view}': target.copy(sides.after.root.getObjectByName('{bone}').getWorldPosition(new THREE.Vector3())); dir=new THREE.Vector3(.16,.06,1); dist={distance}; break;\n    case 'back':")
    page=page.replace('<option>back</option>',f'<option>back</option><option>{view}</option>')
page=page.replace("if (qt !== null && !playing) { fraction = Number(qt); setFraction(); }","if (qt !== null && !playing) { fraction = Number(qt); setFraction(); frameCamera($('view').value); }")
for view,side,palm in [('palm','R','Right'),('left palm','L','Left')]:
    source=f"case '{view}':"
    if view!='palm':
        page=page.replace("case 'back':",source+" break;\n    case 'back':")
        page=page.replace('<option>back</option>',f'<option>back</option><option>{view}</option>')
    import re
    camera=f"""case '{view}': {{
      const node = s => sides.after.root.getObjectByName(s).getWorldPosition(new THREE.Vector3());
      const a=node('{side}Finger1a'), b=node('{side}Finger4a'), tip=node('{side}Finger1b');
      dir=a.clone().sub(b).cross(tip.clone().sub(a)).normalize().multiplyScalar({1 if side=='R' else -1});
      dir.y+=0.18; target.copy(a).lerp(b,.5).lerp(tip,.3); dist=.62; break;
    }}"""
    page=re.sub(r"case '"+view+r"':[^\n]*?break;",lambda _:camera,page)
page=page.replace("case 'back':","case 'corpse': target.set(0,.27,0); dir=new THREE.Vector3(.55,.65,1); dist=Math.max(3.55,4.35/Math.max(.4,camera.aspect)); break;\n    case 'back':")
page=page.replace('<option>back</option>','<option>back</option><option>corpse</option>')
links=[('Flight at 1×','../playback/Walking-1.webm'),('Kick at 1×','../playback/Attack-1.webm'),
       ('All three tiers','../sheets/tiers.jpg'),('Close-ups','../sheets/details.jpg'),('In game','../sheets/game.jpg'),
       ('Distance levels','../sheets/far.jpg'),('Donor phases','../motion/donor_shapes.jpg'),('Measurements','../metrics.json')]
nav='<nav aria-label="Review evidence">'+''.join(f'<a href="{url}">{name}</a>' for name,url in links)+'</nav>'
page=page.replace('<div id="notes"></div>','<div id="notes"></div>'+nav).replace('</style>',
    '#foot nav { display:flex; flex-wrap:wrap; gap:1em; } #foot nav a { color:var(--accent); } </style>')
(out/'index.html').write_text(page)
rows=yaml.safe_load((P/'integration/mm6_actors.yml').read_text())
tiers=[]
for row in rows:
    a=row['animation'];b=dict(yaw=row['yaw_offset'],skin=row['skin'],scale=row['scale'],attachments=[],clips=dict(row['clips'],cast=a['cast'],run=a['run']))
    tiers.append(dict(descriptor=row['descriptor'],before=b,after=b))
(out/'manifest.json').write_text(json.dumps(dict(models=[dict(stem='mm6_hrp',worlds=['mm6'],name='Harpy',streams=['rebuild'],tiers=tiers,before='../../work/before_rework/mm6_hrp.glb',after='../../export/mm6_hrp.glb',notes=[dict(stream='rebuild',status='A10',text='LoMM flight and fall. Both talons strike together at 1.181 s. Both palms release at 1.09 s.')])]),indent=2))
