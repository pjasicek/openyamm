from common import *
import yaml
v=ROOT/'review/viewer'
page=(C/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('<title>','<link rel="icon" href="data:,"><title>').replace('MM6–MM8 before / after','MM7 Devil').replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace('dist = h * 2.2','dist = Math.max(4.6,h * 2.4,4.0/camera.aspect)')
page=page.replace('<option>head close-up</option>','<option>head close-up</option><option>claws</option><option>knees</option><option>tail</option>')
page=page.replace("  camera.near = h / 500;", """  const focus = {'head close-up':['B_Head',.97],'claws':['B_R_Hand',2.30],'knees':['B_L_Calf',1.42],'tail':['B_Tail4',2.8]}[view];
  if(focus){
    target=sides.before.root.getObjectByName(focus[0]).getWorldPosition(new THREE.Vector3());
    if(view==='claws') {target.lerp(sides.after.root.getObjectByName('B_R_Hand').getWorldPosition(new THREE.Vector3()),.5); target.lerp(sides.after.root.getObjectByName('B_R_Finger2').getWorldPosition(new THREE.Vector3()),.18);}
    dir = view==='tail'?new THREE.Vector3(1,.17,-.35):view==='claws'?new THREE.Vector3(-1,.03,.20):new THREE.Vector3(-.6,.12,1);
    dist=focus[1]/Math.min(1,camera.aspect);
  }
  camera.near = h / 500;""")
page=page.replace('<div id="list"></div>','<div id="list"></div><p style="padding:0 12px;line-height:2"><a href="../native.jpg">Native attack and fall</a><br><a href="../game.jpg">Indoor and outdoor comparison</a><br><a href="../motion.mp4">Movement and strike at 1×</a><br><a href="../details.jpg">Face, knees, claw and tail</a><br><a href="../../REPORT.md">Pilot report</a></p>')
page=page.replace('<label>View <select','<label>LOD <select id="lod"><option>0</option><option>1</option><option>2</option><option>3</option></select></label><label>View <select')
page=page.replace('function clipFor(key)',"""async function setLod() {
  const level=Number($('lod').value), vi=Number($('modelRevision').value);
  for(const s of Object.values(sides)) {
    const parser=s.gltf.parser, base=parser.json.meshes[0]; let mesh;
    s.gltf.scene.traverse(o=>{if(o.isMesh && parser.associations.get(o)?.meshes===0)mesh=o;});
    if(!mesh.userData.nearGeom)mesh.userData.nearGeom=mesh.geometry;
    const i=level ? base.extras.openyamm_lods[level-1] : 0;
    const pr=parser.json.meshes[i].primitives[0], variants=pr.extensions?.KHR_materials_variants?.mappings;
    const mi=variants?.find(m=>m.variants.includes(vi))?.material ?? pr.material;
    mesh.geometry=level ? (await parser.getDependency('mesh',i)).geometry : mesh.userData.nearGeom;
    mesh.material=await parser.getDependency('material',mi);regionMaterial(mesh.material,parser);
    mesh.boundingBox=null;mesh.boundingSphere=null;
  }
  document.body.dataset.lod=String(level);
}
$('lod').addEventListener('change',()=>setLod());
function clipFor(key)""").replace('await applyTier();','await applyTier(); await setLod();')
page=page.replace('Pilot report</a>', 'Pilot report</a><br><a href="../lods.jpg">Colour and shadow outlines</a><br><a href="../sizes.jpg">Tier colours at three distances</a><br><a href="../fire.jpg">Native ranged and spell effects</a><br><a href="../palms.jpg">Matched palm and release frames</a><br><a href="../donor-poses.jpg">Lesser Demon motion study</a>')
page=page.replace('<option selected>1</option>', '<option selected>1</option>'+''.join('<option>'+str(rate)+'</option>' for rate in [.85,.86,1.07,1.08,1.28,1.29]))
page=page.replace('fraction = Number(qt); setFraction();','fraction = Number(qt); setFraction(); frameCamera($(\'view\').value);')
page=page.replace("if (first && q.get('view'))", "if(first && q.get('clip')){clipName=q.get('clip');$('clip').value=clipName;} if (first && q.get('view'))")
page=page.replace("  camera.near = h / 500;", """  if(!focus){
    const camsides=Object.values(sides), points=[], bounds=new THREE.Box3();
    const phases=Array.from({length:13},(_,i)=>i/12);
    for(const phase of [...phases,fraction])for(const s of camsides){
      if(s.action)s.mixer.setTime(phase*s.action.getClip().duration);
      s.root.updateMatrixWorld(true);
      s.root.traverse(o=>{
        if(!o.isSkinnedMesh || !o.visible)return;
        o.skeleton.update();const attr=o.geometry.getAttribute('position');
        for(let i=0;i<attr.count;i+=5){
          const pt=o.getVertexPosition(i,new THREE.Vector3()).applyMatrix4(o.matrixWorld);
          points.push(pt);bounds.expandByPoint(pt);
        }
      });
    }
    setFraction();
    const gaze=dir.clone().normalize(),right=new THREE.Vector3().crossVectors(camera.up,gaze).normalize();
    const up=new THREE.Vector3().crossVectors(gaze,right),tan=Math.tan(camera.fov*Math.PI/360);
    if(points.length){
      target=bounds.getCenter(new THREE.Vector3());let needed=0;
      for(const pt of points){pt.sub(target);needed=Math.max(needed,pt.dot(gaze)+1.15*Math.max(Math.abs(pt.dot(right))/(camera.aspect*tan),Math.abs(pt.dot(up))/tan));}
      dist=Math.max(dist,needed);
    }
  }
  camera.near = h / 500;""")
page=page.replace('step="0.001"','step="0.000001"').replace('<title>MM6–MM8 Before / After</title>','<title>MM7 Devil · first correction</title>')
page=page.replace('<div class="label" id="lb">Before</div>','<div class="label" id="lb">Archived parent</div>')
page=page.replace("const manifest = await (await fetch('manifest.json?v=' + Date.now())).json();", """const manifest = await (await fetch('manifest.json?v=' + Date.now())).json();
if(new URLSearchParams(location.search).get('baseline')==='installed'){
    manifest.models[0].before='../../work/before_rework/mm7_m178.glb';
    document.querySelector('#lb').textContent='Installed';
}""")
page=page.replace('Native attack and fall</a>', 'Native attack and fall</a><br><a href="?baseline=installed">Compare installed body</a><br><a href="../revision1/game-side-1x.mp4">Wander and pursuit in game</a><br><a href="../revision1/eyes.jpg">Cooked eyes at four LODs</a>')
page=page.replace("if (first && q.get('tier'))", "if (first && q.has('lod')) $('lod').value=q.get('lod'); if (first && q.get('tier'))")
(v/'index.html').write_text(page)
rows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text());tiers=[]
for row,label in zip(rows,['220 Devil Worker','221 Devil Warrior','222 Devil Captain']):
    binding=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],clips=dict(row['clips'],run='Jog',cast='Attack'),attachments=[])
    tiers.append(dict(descriptor=label,before=binding,after=binding))
save(v/'manifest.json',dict(models=[dict(name='Devil',stem=BODY.stem,worlds=['mm7'],streams=['rebuild'],tiers=tiers,
 before='../../work/review1-before/source/'+BODY.name,after='../../export/'+BODY.name+'?v='+sha(EXPORT)[:12],
 notes=[dict(status='A11',stream='rebuild',text='Worker, Warrior and Captain share the right-claw swipe. Impact 0.886 s.')])]))
