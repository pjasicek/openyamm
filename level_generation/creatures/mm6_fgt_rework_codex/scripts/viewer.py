from common import *
import hashlib,json,yaml
before=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
after=yaml.safe_load((ROOT/'integration/mm6_actors.yml').read_text())
v=ROOT/'review/viewer'
with EXPORT.open('rb') as source:
    revision = hashlib.file_digest(source, 'sha256').hexdigest()
with (ROOT.parents[2]/'assets_source/worlds/mm6/models/mm6_fgt.glb').open('rb') as source:
    installed = hashlib.file_digest(source, 'sha256').hexdigest() == revision
caption = 'Installed Highwayman rig' if installed else 'Highwayman candidate'
src=(ROOT.parent/'audit_mm678_20261111/compare_viewer/index.html').read_text()
src=src.replace('../../mm6_goblin/review_20261006/vendor/','./vendor/').replace('After (installed)',caption).replace('>Before<','>December 2 baseline<')
src=src.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.',
                f'The December 2 Thug is on the left. The {caption.lower()} is on the right.')
src=src.replace('<option>head close-up</option>','<option>head close-up</option><option>grip close-up</option><option>corpse overhead</option><option>off-hand close-up</option><option>feet</option>')
src=src.replace("case 'three-quarter': dir = new THREE.Vector3(0.7","case 'three-quarter': dir = new THREE.Vector3(-0.7")
src=src.replace("case 'head close-up': dir",'''case 'feet': target.set(0,.21,.03); dist=1.65; dir=new THREE.Vector3(-.6,.15,1); break;
    case 'off-hand close-up': {
      const wrists=[sides.before.gltf.scene.getObjectByName('B_L_Hand'), sides.after.gltf.scene.getObjectByName(sanitize('Bip01 L Hand'))];
      const pts=wrists.map(o=>o.getWorldPosition(new THREE.Vector3())); target.copy(pts[0]).lerp(pts[1],.5);
      dist=.58+2.4*pts[0].distanceTo(pts[1]); dir=new THREE.Vector3(1,.12,.8); break; }
    case 'corpse overhead': dist=Math.max(size.x,size.z)*2.65; dir=new THREE.Vector3(-0.15,1,0.12); break;
    case 'grip close-up': {
      const points = Object.values(sides).map(s => s.gltf.scene.getObjectByName('Mace').getWorldPosition(new THREE.Vector3()));
      target.copy(points[0]).lerp(points[1], 0.5); dist = 0.48 + 2.4 * points[0].distanceTo(points[1]);
      dir = new THREE.Vector3(-0.9, 0.10, 0.9); break; }
    case 'head close-up': dir''')
src=src.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;", "target.set(0,1.52,0.07); dist=0.86;")
src=src.replace("else console.warn('attachment node missing', att.node)","else throw new Error('attachment node missing '+att.node)").replace("console.warn('attachment', att.url, e);","throw e;")
src=src.replace('<title>MM6–MM8 Before / After</title>','<link rel="icon" href="data:,"><title>MM6 Thug · A3 candidate</title>')
src=src.replace("await applyVariant(s, b.skin);","await applyVariant(s, b.skin); for(const gltf of s.attach || []) await applyVariant({gltf}, b.skin);")
src=src.replace("side.root = null; side.gltf = null;", "side.attach = []; side.root = null; side.gltf = null;")
src=src.replace('dist = h * 2.2','dist = h * 2.58')
src=src.replace("case 'side': dir", "case 'side': target.set(0,.82,0);dist=4.35;dir")
src=src.replace('<div id="bar">','<div id="bar"><a href="../head_bob/walk-run.mp4">Gaits</a> <a href="../game/in.jpg">Indoor</a> <a href="../game/out.jpg">Outdoor</a>')
src=src.replace('<option>feet</option>','<option>feet</option><option>shoulders</option>')
src=src.replace("case 'feet': target.set", "case 'shoulders': target.set(0,1.35,0);dist=1.48;dir=new THREE.Vector3(-.25,.04,1);break; case 'feet': target.set")
# Fit both panels' actual posed bounds for full-body photographs, including a falling body wider than its height.
src=src.replace("  camera.near = h / 500;", """  if (['three-quarter','front','back','corpse overhead'].includes(view)) {
    const forward = dir.clone().normalize(), right = new THREE.Vector3().crossVectors(new THREE.Vector3(0,1,0),forward).normalize();
    const up = new THREE.Vector3().crossVectors(forward,right), tangent = Math.tan(THREE.MathUtils.degToRad(camera.fov/2));
    for (const x of [box.min.x,box.max.x]) for (const y of [box.min.y,box.max.y]) for (const z of [box.min.z,box.max.z]) {
      const offset = new THREE.Vector3(x,y,z).sub(target);
      dist = Math.max(dist,offset.dot(forward)+1.08*Math.max(Math.abs(offset.dot(up)),Math.abs(offset.dot(right))/camera.aspect)/tangent);
    }
  }
  camera.near = h / 500;""")
(v/'index.html').write_text(src)
tiers=[]
for b,a in zip(before,after):
    row={'descriptor':b['descriptor']}
    for side,x in [('before',b),('after',a)]:
        row[side]=dict(skin=x['skin'],scale=x['scale'],yaw=x['yaw_offset'],clips=dict(x['clips'],run=x['animation']['run'],sprint='Sprint'),
                       attachments=[{'url':'../../work/before_rework/mm6_fgt_mace.glb','node':'Mace'}])
    tiers.append(row)
entry=dict(stem='mm6_fgt',worlds=['mm6'],name='Thug',before='../../work/before_rework/mm6_fgt.glb',after=f'../../export/mm6_fgt.glb?v={revision[:16]}',
           streams=['rebuild'],tiers=tiers,notes=[dict(stream='rebuild',status='A3 candidate',text='MM9 Highwayman. MM6 gauntlets, head, tier ramps and separate mace.')])
(v/'manifest.json').write_text(json.dumps({'models':[entry]},indent=2))
