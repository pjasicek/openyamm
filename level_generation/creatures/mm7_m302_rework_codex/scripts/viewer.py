"""Use the audit viewer with the two worker-local revisions and the actual nine bindings."""
import hashlib, json, os
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1]
C=P.parent
R=C.parents[1]
viewer=P/'review/viewer'
viewer.mkdir(exist_ok=True)
html=(C/'audit_mm678_20261111/compare_viewer/index.html').read_text()
html=html.replace('../../mm6_goblin/','../../../mm6_goblin/').replace('After (installed)','A2 candidate')
html=html.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Installed source at left, MM9 donor candidate at right.')
html=html.replace('<option>head close-up</option>', '<option>head close-up</option><option>right hand</option><option>left hand</option><option>boots</option>')
html=html.replace("case 'side': dir", """case 'right hand': case 'left hand': case 'boots': {
      const prefix = view === 'left hand' ? 'B_L_' : 'B_R_';
      const bounds = new THREE.Box3();
      for (const side of Object.values(sides)) side.root.traverse(node => {
        if (!node.isBone || !node.name.startsWith(prefix)) return;
        const name = node.name.slice(prefix.length);
        const wanted = view === 'boots' ? /^(Foot|Toe)/ : /^(Hand|Finger)/;
        if (wanted.test(name)) bounds.expandByPoint(node.getWorldPosition(new THREE.Vector3()));
      });
      target = bounds.getCenter(new THREE.Vector3());
      const sign = view === 'right hand' ? -1 : 1;
      dir = new THREE.Vector3(sign*.45,.09,1);
      const aspect = Math.min(1, canvas.clientWidth / (2 * canvas.clientHeight));
      const radius = bounds.getSize(new THREE.Vector3()).length() / 2 + .04;
      dist = Math.max(view === 'boots' ? 1.4 : .84, radius / (aspect * Math.sin(THREE.MathUtils.degToRad(camera.fov / 2))));
      break; }
    case 'side': dir""")
# All nine rows really do use the same two bodies and club. Changing a palette needs only the new material.
html=html.replace("  await Promise.all([loadSide('before', current.before, t.before), loadSide('after', current.after, t.after)]);",
                  "  // The nine pilot descriptors share both GLBs and the club.")
html=html.replace('let playing = true','let playing = false').replace('id="play">Pause','id="play">Play')
html=html.replace('Same camera, same tier.', 'Shared camera and playback position.').replace('id="sync">','id="sync" checked>')
# The shared audit viewer frames the upright height. A recumbent dwarf also needs horizontal field of view.
html=html.replace("camera.near = h / 500;", """if (['front','back','side','three-quarter'].includes(view)) {
    const aspect = canvas.clientWidth / (2 * canvas.clientHeight);
    const half = THREE.MathUtils.degToRad(camera.fov / 2);
    const forward = dir.clone().normalize(), right = new THREE.Vector3().crossVectors(new THREE.Vector3(0,1,0), forward).normalize();
    const up = new THREE.Vector3().crossVectors(forward,right);
    for(const x of [box.min.x,box.max.x]) for(const y of [box.min.y,box.max.y]) for(const z of [box.min.z,box.max.z]) {
      const corner=new THREE.Vector3(x,y,z).sub(target);
      dist=Math.max(dist,corner.dot(forward)+1.04*Math.max(Math.abs(corner.dot(right))/aspect,Math.abs(corner.dot(up)))/Math.tan(half));
    }
  }
  camera.near = h / 500;""")
html=html.replace("const manifest = await (await fetch('manifest.json?v=' + Date.now())).json();", """const params = new URLSearchParams(location.search);
const baseline = ['source','previous'].includes(params.get('before')) ? params.get('before') : 'v1';
const lod = Number(params.get('lod') || 0);
if (![0,1,2,3].includes(lod)) throw Error('LOD must be 0–3');
const manifest = await (await fetch('manifest-'+baseline+'.json?v='+Date.now())).json();
document.getElementById('lb').textContent=({v1:'Saved v1',source:'Original source',previous:'Previous candidate'}[baseline])+' · LOD'+lod;
document.getElementById('la').textContent='Revised walk · LOD'+lod;""")
html=html.replace('Installed source at left, MM9 donor candidate at right.', 'Choose the saved v1 or original source at left. The correction is at right.')
html=html.replace('Shared camera and playback position.', """<a href="?before=previous&role=walking&view=three-quarter">Previous walk</a> · <a href="?before=v1">Saved v1</a> · <a href="?before=source">Original source</a>
      · LOD <a href="?lod=0">0</a> <a href="?lod=1">1</a> <a href="?lod=2">2</a> <a href="?lod=3">3</a>""")
html=html.replace('const loader = new GLTFLoader();', """const loader = new GLTFLoader();
loader.register(parser=>{
  // Select before GLTFLoader marks skin and mesh references for construction.
  for(const node of parser.json.nodes) if(node.mesh===0) node.mesh=lod;
  return {name:'review_selected_lod'};
});""")
html=html.replace('  side.root = root;',"""  const surface=gltf.scene.getObjectByName('Dwarf');
  const held=root.getObjectByName('Sword');
  const visibleMesh = scene=>{let count=0;scene.traverseVisible(o=>{if(o.isMesh)count+=(o.geometry.index?.count||o.geometry.attributes.position.count)/3;});return count;};
  if(!surface?.isSkinnedMesh||!surface.skeleton?.bones.length||!held||!side.attach?.length) throw Error('Skinned body or Sword attachment missing');
  document.body.dataset[key+'Bones']=String(surface.skeleton.bones.length);
  document.body.dataset[key+'Triangles']=String(visibleMesh(gltf.scene)-visibleMesh(side.attach.at(-1).scene));
  document.body.dataset[key+'Club']=String(visibleMesh(side.attach.at(-1).scene));
  side.root = root;""")
envelope=json.loads((P/'review/camera.json').read_text())
html=html.replace('  if (box.isEmpty()) return;',"""  if (box.isEmpty()) return;
  if (['front','three-quarter','back','side'].includes(view) && ['Standing','Walking','Jog','Hit','Fidget'].includes(sides.after.clipName)) {
    box.min.fromArray("""+json.dumps(envelope['min'])+""");
    box.max.fromArray("""+json.dumps(envelope['max'])+""");
  }""").replace('1.04*Math.max(', '1.14*Math.max(')
html=html.replace('  side.root = root;',"""  window.reviewHeadSample=()=>({fraction,heads:Object.fromEntries(Object.entries(sides).map(
     ([k,s])=>[k,s.root.getObjectByName('B_Head').getWorldPosition(new THREE.Vector3()).toArray()]))});
  side.root = root;""")
html=html.replace('let playing = false, fraction = 0;', "let playing = params.get('play') === '1', fraction = 0; $('play').textContent=playing?'Pause':'Play';")
gait=json.loads((P/'review/after_floor_gait.json').read_text())
walk_rate=next(row['rate'] for row in gait['gait']['standard'][0]['rows'] if row['state']=='wander')
html=html.replace('<option selected>1</option>',f'<option selected>1</option><option value="{walk_rate}">{walk_rate} (wander)</option>')
html=html.replace("const lod = Number(params.get('lod') || 0);", f"if(params.get('rate')==='game') $('speed').value='{walk_rate}';\nconst lod = Number(params.get('lod') || 0);")
(viewer/'index.html').write_text(html)
actors=yaml.safe_load((P/'work/before_rework/actors_entries.yml').read_text())
after=yaml.safe_load((P/'export/actors.fragment.yml').read_text())
def side(a,club):
    clips=a['clips']|{k:v for k,v in a['animation'].items() if k in ('cast','run')}
    return dict(skin=a['skin'],scale=a['scale'],yaw=a['yaw_offset'],clips=clips,attachments=[
        dict(node=prop['node'],url=os.path.relpath(club,viewer)) for prop in a['attachments']])
stock=R/'assets_source/worlds/mm7/models/mm7_m302_club.glb'
body_hash=hashlib.sha256((P/'export/mm7_m302.glb').read_bytes()).hexdigest()[:14]
for version,path in [('source','work/before_rework'),('v1','work/review1_before/export'),('previous','work/walk_review2_before/export')]:
    rows=actors if version=='source' else yaml.safe_load((P/path/'actors.fragment.yml').read_text())
    entry=dict(stem='mm7_m302',name='Dwarf Peasant Male',worlds=['mm7'],before='../../'+path+'/mm7_m302.glb',
               after='../../export/mm7_m302.glb?rev='+body_hash,streams=['rebuild'],tiers=[dict(descriptor=a['descriptor'],before=side(a,P/path/stock.name if version=='previous' else stock),
               after=side(b,P/'export/mm7_m302_club.glb')) for a,b in zip(rows,after)],notes=[dict(stream='rebuild',status='A2 correction',
               text='Attack and cast both play Standing. The dwarf flees using Jog.')])
    (viewer/f'manifest-{version}.json').write_text(json.dumps({'models':[entry]},indent=1))
(viewer/'manifest.json').write_text((viewer/'manifest-v1.json').read_text())
