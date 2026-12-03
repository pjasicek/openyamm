from common import *
import yaml, os
dest=P/'review/viewer'; tiers=[]
for world in ['mm8','xeen']:
    for row in yaml.safe_load((P/f'work/before_rework/{world}-actors.yml').read_text()):
        binding=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],attachments=[],
              clips=row['clips']|{k:row['animation'][k] for k in ('run','sprint','cast')})
        tiers.append(dict(descriptor=row['descriptor'],before=binding,after=binding))
save(dest/'manifest.json',dict(models=[dict(stem='mm8_wolf',worlds=['mm8','xeen'],name='Dire Wolf',streams=['rebuild'],
    before=os.path.relpath(OLD,dest),after=os.path.relpath(OUT,dest),tiers=tiers,
    notes=[dict(stream='rebuild',status='A17',text='MM9 WOLF joint frames fitted to the MM8 mesh. MM8 bite impact at 0.875 s.')])]))
page=(P.parent/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
page=page.replace('MM6–MM8 before / after','Dire wolf pilot').replace('scale / (t.before.scale || 1)','scale / 237.39035344936403')
page=page.replace('<label>View <select', '<label>LOD <select id="lod"><option>0</option><option>1</option><option>2</option><option>3</option></select></label><label>View <select')
page=page.replace("  await Promise.all([loadSide('before', current.before, t.before), loadSide('after', current.after, t.after)]);",'')
page=page.replace('  let target = centre.clone(), dist = h * 2.2, dir;', '  let target = new THREE.Vector3(0, .48, .15), dist = 4.55, dir;')
page=page.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55;',"""target.copy(sides.after.root.getObjectByName('Head').getWorldPosition(new THREE.Vector3())); target.z+=.09; target.y-=.03; dir.set(1,.08,.42); dist=.96;""")
page=page.replace('g.position.y = box.min.y','g.position.y = 0')
page=page.replace("function clipFor(key)", """async function selectLod() {
  const level=Number($('lod').value);
  for (const side of Object.values(sides)) {
    const parser=side.gltf.parser;
    const mesh=side.gltf.scene.getObjectByName('Wolf');
    const base=parser.json.nodes.find(n=>n.name==='Wolf').mesh;
    const index=level ? parser.json.meshes[base].extras.openyamm_lods[level-1] : base;
    if (!side.nearGeometry) side.nearGeometry=mesh.geometry;
    mesh.geometry=level ? (await parser.getDependency('mesh',index)).geometry : side.nearGeometry;
    mesh.boundingBox=null; mesh.boundingSphere=null;
  }
}
$('lod').addEventListener('change', async()=>{await selectLod(); document.body.dataset.lod=$('lod').value;});
function clipFor(key)""")
(dest/'index.html').write_text(page)
