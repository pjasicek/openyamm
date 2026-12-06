"""Populate the common review viewer with the two source GLBs, native sprite timeline and actual LOD materials."""
from common import *
import yaml,hashlib
v=ROOT/'review/viewer'
rows=yaml.safe_load((ROOT/'integration/mm8-actors.yml').read_text())
tiers=[]
for row in rows:
    b=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],clips=dict(row['clips'],run='Jog',sprint='Sprint'),
           attachments=[dict(node='Socket_Sword',url='../../work/before_rework/mm8_m404_sword.glb')])
    tiers.append(dict(descriptor=row['descriptor'],before=b,after=b))
save(v/'manifest.json',dict(models=[dict(stem='mm8_m404',worlds=['mm8'],name='Lizardman Warrior',
    before='../../work/review1_before/export/mm8_m404.glb?v=71590aab56aa3ff5',after='../../export/mm8_m404.glb?v='+hashlib.sha256(EXPORT.read_bytes()).hexdigest()[:16],
    streams=['rebuild'],tiers=tiers,notes=[dict(stream='rebuild',status='A9',text='LoMM Lizard Warrior fit. MM8 melee and right-palm release at 0.718 s.')])]))
a=json.loads((ROOT.parent/'mm8_m404/animations.json').read_text())['animations']['4']['actions']
seq={}
for name,role in dict(Standing='standing',Walking='walk',Jog='walk',Sprint='walk',Attack='attack',Attack2='attack2',
                       Hit='hit',Death='death',Dead='corpse',Fidget='fidget').items():
    frames=a[role]['native_group_record']['frames']
    seq[name]=[f['texture_name'] for f in frames for _ in range(max(1,f['frame_length_raw']))]
page=(ROOT.parent/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('MM6–MM8 before / after','MM8 Lizardman Warrior').replace('>Before<','>Previous fit<')
page=page.replace('<title>','<link rel="icon" href="data:,"><title>').replace('side.attach = (side.attach || [])','side.attach = (side.attach || [])')
page=page.replace("  const gltf = await loader.loadAsync(url);","  side.attach=[]; const gltf = await loader.loadAsync(url);")
page=page.replace("else console.warn('attachment node missing', att.node)","else throw Error('Missing socket '+att.node)").replace("console.warn('attachment', att.url, e);","throw e;")
page=page.replace('<div id="list"></div>','''<div id="list"></div><div style="padding:14px;line-height:2"><a href="../motion.mp4">Normal-speed gait and strike</a><br><a href="../game.jpg">Game comparison</a><br><a href="../lods.jpg">Colour and shadow LODs</a><br><a href="../../../mm8_m404/viewer.html">Native palette and mask study</a></div>''')
page=page.replace('<label>View <select','<label>LOD <select id="lod"><option>0</option><option>1</option><option>2</option><option>3</option></select></label><label>View <select')
page=page.replace('<option>head close-up</option>','<option>head close-up</option><option>grip</option><option>corpse overhead</option><option>feet</option>')
page=page.replace('<div id="divider">','<div style="position:absolute;bottom:28px;left:8px;pointer-events:none;background:#242a30dd;color:white;text-align:center;padding:5px;font:12px sans-serif"><img id="nativeSprite" alt="Native warrior pose" style="width:118px;height:118px;object-fit:contain;image-rendering:pixelated"><div id="nativeLabel">Native sprite</div></div><div id="divider">')
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace('dist = h * 2.2','dist = Math.max(4.85, h * 2.4)')
page=page.replace("    case 'head close-up': dir", """    case 'grip': target.copy(sides.after.gltf.scene.getObjectByName('Socket_Sword').getWorldPosition(new THREE.Vector3()));dist=.86;dir=new THREE.Vector3(-.75,.24,.8);break;
    case 'feet': target.set(0,.27,-.11);dist=1.85;dir=new THREE.Vector3(.88,.16,.50);break;
    case 'corpse overhead': dist=Math.max(size.x,size.z)*2.65;dir=new THREE.Vector3(0,1,.03);break;
    case 'head close-up': dir""")
page=page.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55;',"""target.copy(sides.after.gltf.scene.getObjectByName('B_Head').getWorldPosition(new THREE.Vector3()));target.y+=.10; dist=.99; dir=new THREE.Vector3(.8,.10,.55);""")
page=page.replace('function clipFor(key)',"""async function setLod() {
  const level=Number($('lod').value), vi=Number($('modelRevision').value);
  for(const s of Object.values(sides)) for(const gltf of [s.gltf,...s.attach]) {
    const parser=gltf.parser, base=parser.json.meshes[0]; let mesh;
    gltf.scene.traverse(o=>{if(o.isMesh && parser.associations.get(o)?.meshes===0) mesh=o;});
    if(!mesh)throw Error('Missing near mesh in '+base.name);
    if(!mesh.userData.nearGeom) mesh.userData.nearGeom=mesh.geometry;
    const shadow=new URLSearchParams(location.search).get('shadow')==='1' && mesh.isSkinnedMesh;
    const i=shadow?base.extras.openyamm_shadow_lods[level]:(level ? base.extras.openyamm_lods[level-1] : 0);
    const pr=parser.json.meshes[i].primitives[0], vars=pr.extensions?.KHR_materials_variants?.mappings;
    const mi=vars?.find(m=>m.variants.includes(vi))?.material ?? pr.material;
    mesh.geometry=i ? (await parser.getDependency('mesh',i)).geometry : mesh.userData.nearGeom;
    if(shadow){mesh.material=new THREE.MeshStandardMaterial({color:0x9caab5,roughness:.8});}
    else {mesh.material=await parser.getDependency('material',mi);regionMaterial(mesh.material,parser);}
    if(mesh.isSkinnedMesh){mesh.boundingBox=null;mesh.boundingSphere=null;}
  }
  document.body.dataset.lod=String(level);
}
$('lod').addEventListener('change',()=>setLod());
function clipFor(key)""")
page=page.replace('  controls.update();\n  const w = canvas',"""  if (sides.after.action) {
    const name=clipFor('after'), seq=NATIVE[name];const v=$('view').value;
    if(seq) { const frame=seq[Math.min(seq.length-1,Math.floor(fraction*seq.length))];
      const dir=({'side':2,'back':4,'front':0,'three-quarter':1,'head close-up':1,'grip':1,'feet':1,'corpse overhead':0})[v];
      const src='../../../mm8_m404/native_variants/'+frame+dir+'_'+(405+Number($('modelRevision').value))+'.png';
      if($('nativeSprite').getAttribute('src')!==src)$('nativeSprite').src=src;
      $('nativeLabel').textContent=['Jog','Sprint'].includes(name)?'Native walk reference':'Native sprite';
    }
  }
  controls.update();
  const w = canvas""").replace('const clock =','const NATIVE='+json.dumps(seq)+';\nconst clock =')
page=page.replace('await applyTier(); fillClips();','await applyTier(); await setLod(); fillClips();')
page=page.replace("  camera.near = h / 500;", """  if (view!=='grip' && view!=='feet') {
    const points=[], bounds=new THREE.Box3();
    for(const s of Object.values(sides))s.root.traverse(o=>{
      if(!o.isMesh || !o.visible || (view==='head close-up' && !o.isSkinnedMesh))return;
      const attr=o.geometry.getAttribute('position');
      for(let i=0;i<attr.count;++i){
        if(view==='head close-up' && attr.getY(i)<1.59)continue;
        const pt=o.getVertexPosition(i,new THREE.Vector3()).applyMatrix4(o.matrixWorld);
        points.push(pt);bounds.expandByPoint(pt);
      }
    });
    const gaze=dir.clone().normalize(),right=new THREE.Vector3().crossVectors(camera.up,gaze).normalize();
    const up=new THREE.Vector3().crossVectors(gaze,right),tan=Math.tan(camera.fov*Math.PI/360);
    if(points.length){
      target=bounds.getCenter(new THREE.Vector3());
      let fit=0;
      for(const pt of points){pt.sub(target);fit=Math.max(fit,pt.dot(gaze)+1.16*Math.max(
        Math.abs(pt.dot(right))/(camera.aspect*tan),Math.abs(pt.dot(up))/tan));}
      dist=view==='head close-up'||view==='corpse overhead'?fit:Math.max(fit,dist);
    }
  }
  camera.near = h / 500;""")
page=page.replace("const points=[], bounds=new THREE.Box3();", """const points=[], bounds=new THREE.Box3();
    const phases=window.frameWholeCycle?Array.from({length:25},(_,i)=>i/24):[null];
    for(const phase of phases){
      if(phase!==null)for(const s of Object.values(sides)){
        s.mixer.setTime(phase*s.action.getClip().duration);s.root.updateMatrixWorld(true);
        s.root.traverse(o=>{if(o.isSkinnedMesh)o.skeleton.update();});
      }""").replace("for(let i=0;i<attr.count;++i){","for(let i=0;i<attr.count;i+=(window.frameWholeCycle && o.isSkinnedMesh?6:1)){").replace(
        "const gaze=dir.clone().normalize()", """}
    if(window.frameWholeCycle)setFraction();
    const gaze=dir.clone().normalize()""")
page=page.replace("async function select(entry)","window.frameCycle=v=>{window.frameWholeCycle=true;try{frameCamera(v);}finally{window.frameWholeCycle=false;}};\nasync function select(entry)")
page=page.replace("async function select(entry) {", """async function select(entry) {
  if(new URLSearchParams(location.search).get('baseline')==='live'){
    entry={...entry,before:'../../work/before_rework/mm8_m404.glb?v=068e27ca'};
    document.getElementById('lb').textContent='Installed';
  }""").replace('Normal-speed gait and strike</a>', 'Normal-speed gait and strike</a><br><a href="../correction1/index.html">Physical contact witnesses</a><br><a href="?baseline=live">Compare installed source</a>')
page=page.replace("    first = false;", """    if(first && q.has('level')){$('lod').value=q.get('level'); await setLod();}
    if(first && q.has('take')){clipName=q.get('take');$('clip').value=clipName;}
    first = false;""").replace("fraction = Number(qt); setFraction();","fraction = Number(qt); setFraction(); frameCamera($('view').value);")
page=page.replace('Physical contact witnesses</a>', 'Physical contact witnesses</a><br><a href="../correction1/failures.html">All flagged measurements</a>')
(v/'index.html').write_text(page)
