from common import *
import yaml
D=P/'review/viewer'
rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
tiers=[]
for row,name in zip(rows,['Shade','Specter','Ghost']):
    side=dict(scale=row['scale'],skin=row['skin'],yaw=row['yaw_offset'],clips=row['clips']|{'run':'Walking','cast':'Attack'})
    tiers.append(dict(descriptor=row['descriptor']+' · '+name,before=side,after=side))
(D/'manifest.json').write_text(json.dumps(dict(models=[dict(name='MM7 Ghost',stem='mm7_m242',worlds=['mm7'],
    streams=['rebuild'],before='../../work/before_rework/mm7_m242.glb',after='../../export/mm7_m242.glb',
    tiers=tiers,notes=[dict(stream='rebuild',status='A16 pilot',text='MM9 GHOST joint frames, MM7 skeletal claws and native robe collapse.')])]),indent=2))
html=(C/'audit_mm678_20261111/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
html=html.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Left shows the December 2 source. Right shows the A16 candidate.').replace('After (installed)','A16 candidate')
html=html.replace('const size = box.getSize','box.min.set(-.82,0,-1.05); box.max.set(.82,1.94,1.49);\n  const size = box.getSize')
html=html.replace('  let target = centre.clone()', """  const activeClip = sides.after.action?.getClip()?.name || '';
  if (['Walking','Death','Dead'].includes(activeClip)) centre.z=-.29;
  if (activeClip === 'Dead') centre.y=.48;
  let target = centre.clone()""")
html=html.replace('dist = h * 2.2','dist = h * 3.1')
# Both panels share one camera. Centre detail shots between the two animated heads or wrists.
html=html.replace('<option>head close-up</option>','<option>head close-up</option><option>claws</option>')
a=html.index("    case 'head close-up'");b=html.index('    default:',a)
html=html[:a]+"""    case 'head close-up':
    case 'claws': {
      dir = new THREE.Vector3(.24,.10,1);
      const points = Object.values(sides).map(s => s.root.getObjectByName(view === 'claws' ? 'B_R_Finger2' : 'B_Head')
          .getWorldPosition(new THREE.Vector3()));
      target.copy(points[0]).lerp(points[1],.5);
      target.y += view === 'claws' ? -.025 : .05;
      dist = view === 'claws' ? 1.9 : 1.24;
      break;
    }
"""+html[b:]
html=html.replace("const loader = new GLTFLoader();", """const loader = new GLTFLoader();
const lod = Number(new URLSearchParams(location.search).get('lod') || 0);
if(lod > 0 && lod < 4) loader.register(parser => ({
  name: 'mm7_ghost_lod_review',
  beforeRoot() {
    for(const n of parser.json.nodes) if(n.mesh !== undefined) {
      const levels=parser.json.meshes[n.mesh].extras?.openyamm_lods;
      if(levels) {
        n.mesh=levels[lod-1];
        parser.json.meshes[n.mesh].isSkinnedMesh=n.skin !== undefined;
      }
    }
  }
}));""")
html=html.replace("if (o.isMesh && /shadow|lod[1-3]/i.test(o.name))", "if (o.isMesh && /shadow/i.test(o.name))")
html=html.replace('  side.gltf = gltf;', '''  side.gltf = gltf;
  let skinned = 0;
  gltf.scene.traverse(o => { if(o.isSkinnedMesh && !/shadow/i.test(o.name)) skinned++; });
  if(!skinned) throw Error('Review mesh has no active skin');
  document.body.dataset[key+'Skinned'] = String(skinned);''')
html=html.replace('if (!b.isEmpty() && isFinite(b.min.x)) box.union(b);', '''if (!b.isEmpty() && isFinite(b.min.x)) {
        box.union(b);
        if(o.isSkinnedMesh) document.body.dataset[key+'Height'] = String(b.max.y-b.min.y);
      }''')
(D/'index.html').write_text(html)
