from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BEFORE=ROOT/'work/before_rework'
EXPORT=ROOT/'export/mm8_m440.glb'
import hashlib,json,yaml
before=yaml.safe_load((BEFORE/'mm8_actors.yml').read_text())
after=yaml.safe_load((ROOT/'integration/mm8_actors.yml').read_text())
v=ROOT/'review/viewer'
with EXPORT.open('rb') as source:
    revision = hashlib.file_digest(source, 'sha256').hexdigest()
with (ROOT.parents[2]/'assets_source/worlds/mm8/models/mm8_m440.glb').open('rb') as source:
    installed = hashlib.file_digest(source, 'sha256').hexdigest() == revision
caption = 'Installed Trellborg rig' if installed else 'Trellborg candidate'
src=(ROOT.parent/'audit_mm678_20261111/compare_viewer/index.html').read_text()
src=src.replace('../../mm6_goblin/review_20261006/vendor/','./vendor/').replace('After (installed)',caption).replace('>Before<','>December 2 baseline<')
src=src.replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.',
                f'The December 2 Ogre Warrior is on the left. The {caption.lower()} is on the right.')
src=src.replace('<option>head close-up</option>','<option>head close-up</option><option>grip close-up</option><option>corpse overhead</option><option>off-hand close-up</option><option>feet</option>')
src=src.replace("case 'three-quarter': dir = new THREE.Vector3(0.7","case 'three-quarter': dir = new THREE.Vector3(-0.7")
src=src.replace("case 'head close-up': dir",'''case 'feet': target.set(0,.21,.03); dist=1.65; dir=new THREE.Vector3(-.6,.15,1); break;
    case 'off-hand close-up': {
      const wrists=[sides.before.gltf.scene.getObjectByName('B_L_Hand'), sides.after.gltf.scene.getObjectByName(sanitize('B_L_Hand'))];
      const pts=wrists.map(o=>o.getWorldPosition(new THREE.Vector3())); target.copy(pts[0]).lerp(pts[1],.5);
      dist=.58+2.4*pts[0].distanceTo(pts[1]); dir=new THREE.Vector3(1,.12,.8); break; }
    case 'corpse overhead': dist=Math.max(size.x,size.z)*2.65; dir=new THREE.Vector3(-0.15,1,0.12); break;
    case 'grip close-up': {
      const points = Object.values(sides).map(s => s.gltf.scene.getObjectByName('Club').getWorldPosition(new THREE.Vector3()));
      target.copy(points[0]).lerp(points[1], 0.5); dist = 0.48 + 2.4 * points[0].distanceTo(points[1]);
      dir = new THREE.Vector3(-0.9, 0.10, 0.9); break; }
    case 'head close-up': dir''')
src=src.replace("target.y = box.max.y - size.y * 0.12; dist = h * 0.55;", "target.set(0,1.34,.12); dist=.95;")
src=src.replace("else console.warn('attachment node missing', att.node)","else throw new Error('attachment node missing '+att.node)").replace("console.warn('attachment', att.url, e);","throw e;")
src=src.replace('<title>MM6–MM8 Before / After</title>','<link rel="icon" href="data:,"><title>MM8 Ogre Warrior · A8 pilot</title>')
src=src.replace('side.root = null; side.gltf = null;', 'side.attach = []; side.root = null; side.gltf = null;')
src=src.replace('await applyVariant(s, b.skin);', 'await applyVariant(s, b.skin); for(const gltf of s.attach || []) await applyVariant({gltf},b.skin);')
src=src.replace('let target = centre.clone(), dist = h * 2.2', 'let target = new THREE.Vector3(0, 1.03, .14), dist = 4.65')
# Give the overhead strike and the fallen weapon a fixed margin on both comparison panels.
src=src.replace('  switch (view) {', '''  if (['front','side','back','three-quarter'].includes(view) && sides.after.clipName === 'Attack') {target.set(0,1.14,.30);dist=6.7;}
  if (['front','side','back','three-quarter'].includes(view) && ['Death','Dead'].includes(sides.after.clipName)) {target.set(0,.70,.14);dist=7.6;}
  switch (view) {''')
src=src.replace("renderRoles(); startClips(); });", "renderRoles(); startClips(); frameCamera($('view').value); });")
src=src.replace('g.position.y = box.min.y','g.position.y = 0')
src=src.replace("['attack_ranged', 'Ranged'], ['cast', 'Cast']", "['attack_ranged', 'Attack 2']")
# Both mixers share the recording clock, with the original duration of each clip.
src=src.replace('function resize() {', """window.reviewTime = (seconds, beforeRate=1, afterRate=1) => {
  playing = false;
  for (const [k,s] of Object.entries(sides)) s.mixer.setTime(seconds*(k==='before'?beforeRate:afterRate) % s.action.getClip().duration);
};
function resize() {""")
(v/'index.html').write_text(src)
tiers=[]
for b,a in zip(before,after):
    row={'descriptor':b['descriptor']}
    for side,x in [('before',b),('after',a)]:
        row[side]=dict(skin=x['skin'],scale=x['scale'],yaw=x['yaw_offset'],clips=dict(x['clips'],run='Jog',sprint='Sprint'),
                       attachments=[{'url':'../../work/before_rework/mm8_m440_club.glb','node':'Club'}])
    tiers.append(row)
entry=dict(stem='mm8_m440',worlds=['mm8'],name='Ogre Warrior',before='../../work/before_rework/mm8_m440.glb',after=f'../../export/mm8_m440.glb?v={revision[:16]}',
           streams=['rebuild'],tiers=tiers,notes=[dict(stream='rebuild',status='A8 pilot',text='MM9 Trellborg. MM8 helm, tusks, three cloth colours and the original wooden club.')])
(v/'manifest.json').write_text(json.dumps({'models':[entry]},indent=2))
