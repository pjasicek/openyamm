"""Populate the common comparison viewer and its original indexed, descriptor-timed native sprite panel."""
from common import *
from PIL import Image
import yaml
v=ROOT/'review/viewer';native=v/'native';native.mkdir(exist_ok=True)
s=json.loads((ROOT.parent/'mm7_m246/sources.json').read_text())
for tier in range(3):
    palette=s['palette_sources'][str(247+tier)];pal=REPO/palette['path'];assert sha(pal)==palette['sha256']
    for name,item in s['sources'].items():
        bmp=REPO/'assets_legacy/sprites_mm7_monsters_20261021'/item['path']
        assert sha(bmp)==item['sha256']
        im=Image.open(bmp);alpha=np.uint8(np.asarray(im)!=item['transparency_index'])*255
        im.putpalette(pal.read_bytes()[:768]);im=im.convert('RGBA');im.putalpha(Image.fromarray(alpha));im.save(native/f'{tier}-{name}.png')
rows=yaml.safe_load((ROOT/'integration/mm7-actors.yml').read_text())
rev=sha(EXPORT);tiers=[];nat={}
for i,row in enumerate(rows):
    desc=s['descriptor_bindings'][str(271+i)]
    nat[i]={}
    for clip,role in [('Standing','standing'),('Walking','walk'),('Attack','attack'),('Hit','hit'),('Death','death'),('Dead','corpse'),('Fidget','fidget'),('Jog','walk'),('Sprint','walk'),('Running','walk')]:
        nat[i][clip]=[[f['texture_name'],f['frame_length_raw'],'Image1' in f['flags']] for f in s['groups'][desc[role]]['frames']]
    data=dict(skin=row['skin'],scale=row['scale'],yaw=row['yaw_offset'],clips=dict(row['clips'],run='Jog',sprint='Sprint'),attachments=[dict(url='../../export/'+SWORD.name,node='Sword')])
    tiers.append(dict(descriptor=row['descriptor'],before=data,after=data))
entry=dict(stem='mm7_m246',worlds=['mm7'],name='Goblin',before='../../work/before_rework/'+BODY.name,after='../../export/'+BODY.name+'?sha='+rev,streams=['rebuild'],tiers=tiers,notes=[dict(stream='rebuild',status='Private A12 candidate',text='LoMM Goblin core fitted to the MM7 mesh. Source '+rev)])
save(v/'manifest.json',dict(models=[entry]))
page=(ROOT.parent/'audit_mm678_20261111/compare_viewer/index.html').read_text()
page=page.replace('../../mm6_goblin/review_20261006/vendor/','../../../mm6_goblin/review_20261006/vendor/').replace('After (installed)','LoMM fit').replace('MM6–MM8 before / after','MM7 Goblin').replace('Left: before the 2026-11-11 fixes (assets_source HEAD). Right: installed now.','Installed MM7 body and private LoMM fit.')
page=page.replace('<div id="list"></div>','''<div id="list"></div><figure style="margin:12px"><img id="nativeSprite" width="246" height="246" style="object-fit:contain;image-rendering:pixelated" alt="Original MM7 sprite"><figcaption id="nativeLabel"></figcaption></figure><nav style="padding:12px;line-height:1.9"><a style="color:#add" href="../evidence.html">Game captures, motion and measurements</a></nav>''')
page=page.replace('<option>head close-up</option>','<option>head close-up</option><option>grip</option><option>crest</option><option>corpse</option>')
page=page.replace('<label>View <select',"""<label>Mesh <select id="level"><option value="0">LOD0</option><option value="1">LOD1</option><option value="2">LOD2</option><option value="3">LOD3</option><option value="4">Shadow 0</option><option value="5">Shadow 1</option><option value="6">Shadow 2</option><option value="7">Shadow 3</option></select></label><label>View <select""")
page=page.replace('  hideHelpers(gltf.scene);','  await changeMesh(gltf,false);').replace('      hideHelpers(a.scene);','      await changeMesh(a,true);')
page=page.replace('function hideHelpers(root)',"""async function changeMesh(gltf,prop){
  const level=Number($('level').value),parser=gltf.parser, jobs=[];
  gltf.scene.traverse(o=>{
    if(!o.isMesh)return;
    const assoc=parser.associations.get(o),mi=assoc.meshes,extras=parser.json.meshes[mi].extras||{};
    const shadow=level>=4 && !prop;
    const target=shadow?extras.openyamm_shadow_lods?.[level-4]:level%4?extras.openyamm_lods?.[level%4-1]:mi;
    if(target==null || target===mi)return;
    jobs.push(parser.getDependency('mesh',target).then(obj=>{
      const mesh=obj.isMesh?obj:obj.children[assoc.primitives||0];
      o.geometry=mesh.geometry; o.material=mesh.material;
      parser.associations.set(o,{...assoc,meshes:target});
    }));
  }); await Promise.all(jobs);
}
function hideHelpers(root)""")
page=page.replace('await applyVariant(s, b.skin);',"""await applyVariant(s, b.skin);
    if(Number($('level').value)>=4) s.root.traverse(o=>{if(o.isMesh)o.material=new THREE.MeshBasicMaterial({color:0x101010});});""")
page=page.replace("$('roles').addEventListener","$('level').onchange=()=>$('modelRevision').dispatchEvent(new Event('change'));\n$('roles').addEventListener")
page=page.replace("else console.warn('attachment node missing', att.node)","else throw new Error('missing '+att.node)").replace("console.warn('attachment', att.url, e);","throw e;")
page=page.replace("case 'head close-up':", """case 'grip': { const q=sides.after.gltf.scene.getObjectByName('Sword');q.getWorldPosition(target); dist=.72;dir=new THREE.Vector3(-.6,.15,1); break;}
    case 'crest': target.set(0,1.42,-.08);dist=1.13;dir=new THREE.Vector3(.6,.2,-1);break;
    case 'corpse':target.set(0,.29,-.15);dist=3.35;dir=new THREE.Vector3(.25,1,.5);break;
    case 'head close-up':""")
page=page.replace('target.y = box.max.y - size.y * 0.12; dist = h * 0.55;', 'target.set(0,1.42,.06);dist=.9;')
nativejs="""const nativeFrames=NATIVE_DATA;
function syncNative(){
  if(!current)return;
  const tier=$('modelRevision').value||0, clip=sides.after.clipName||'Standing', frames=nativeFrames[tier][clip];
  if(!frames)return;
  let left=fraction*frames.reduce((sum,f)=>sum+f[1],0),frame=frames.at(-1);
  for(const f of frames){left-=f[1];if(left<0){frame=f;break;}}
  const view=$('view').value,angle=frame[2]?'':({side:'2',back:'4',crest:'4','three-quarter':'1'})[view]||'0';
  const file='native/'+tier+'-'+frame[0]+angle+'.png';
  if($('nativeSprite').getAttribute('src')!==file)$('nativeSprite').src=file;
  $('nativeLabel').textContent='MM7 palette '+(247+Number(tier))+' · '+frame[0]+angle;
}
""".replace('NATIVE_DATA',json.dumps(nat))
page=page.replace('const clock =',nativejs+'\nconst clock =').replace('  controls.update();\n  const w','  syncNative(); controls.update();\n  const w')
page=page.replace("const clock =", """window.a12Range = (pixels) => {
  const dist=1.706*canvas.clientHeight/(2*Math.tan(camera.fov*Math.PI/360)*pixels);
  const target=new THREE.Vector3(0,.84,0);
  camera.position.copy(target).addScaledVector(new THREE.Vector3(.58,.13,1).normalize(),dist);
  controls.target.copy(target); controls.update();
};
const clock =""").replace("g.position.y = box.min.y","g.position.y = 0").replace("side.attach = (side.attach || []).concat([a]);","")
page=page.replace("dist = h * 2.2","dist = h * 2.95")
page=page.replace("<title>MM6–MM8 Before / After</title>","<title>MM7 Goblin · A12 comparison</title>")
(v/'index.html').write_text(page)
