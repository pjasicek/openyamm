"""Write the two staged binding sets, derive event times, and prepare the isolated game and viewer."""
import copy,hashlib,json,sys,yaml
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
P=Path(__file__).resolve().parents[1];ROOT=P.parents[2]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb,Model
old=P/'work/before_rework/mm7_m352.glb';after=P/'export/mm7_m352.glb'
def standing(path):
    m=Model(Glb(path));points=np.vstack([q for q,*_ in m.skinned_positions(m.world(m.sample('Standing',0)))])
    return float(np.ptp(points[:,1]))
scale=round(102.6*standing(old)/standing(after),3)
gait=(P/'review/gates/10_gait.log').read_text().split('actors.yml for every descriptor of the model: ')[-1].splitlines()[0]
strides={k:float(v) for k,v in (part.split(': ') for part in gait.split(', ')) if 'stride_length' in k}
assert len(strides)==2
import os,shutil,subprocess
mount=P/'work/runtime_root';source=ROOT/'assets_dev'
# PhysFS refuses filesystem symlinks. Give it a complete private directory tree; replace modified entries atomically.
if not mount.exists():
    tmp=P/'work/runtime_root_preparing'
    subprocess.run(['cp','-al',str(source),str(tmp)],check=True)
    tmp.rename(mount)
def private_file(path,data):
    temporary=path.with_name(path.name+'.m352-new')
    temporary.write_bytes(data);os.replace(temporary,path)
cooked=P/'work/cooked/worlds/mm7/models'
if (cooked/'mm7_m352.glb').is_file():
    for path in [cooked/'mm7_m352.glb',*(cooked/'textures').glob('*.oytex')]:
        local=mount/'worlds/mm7/models'/path.relative_to(cooked)
        private_file(local,path.read_bytes())
tiers=[]
for world in ['mm7','xeen']:
    rows=yaml.safe_load((P/f'work/before_rework/{world}_actors.yml').read_text()); staged=copy.deepcopy(rows)
    for a in staged:
        a['animation'].update(strides);a['scale']=scale
    (P/f'integration/{world}_actors.yml').write_text(yaml.safe_dump(staged,sort_keys=False))
    reg=Path('worlds')/world/'models/actors.yml';whole=yaml.safe_load((source/reg).read_text());mapping={r['descriptor']:r for r in staged}
    assert isinstance(whole['actors'],list)
    for i,r in enumerate(whole['actors']):
        if r['descriptor'] in mapping:whole['actors'][i]=mapping.pop(r['descriptor'])
    assert not mapping
    serialized=yaml.safe_dump(whole,sort_keys=False).encode()
    private_file(mount/reg,serialized)
    # The earlier preview tree points at the current cook and needs its matching stride as well.
    preview=P/'work/game_root'/reg
    if preview.exists():
        assert preview.parent.resolve().is_relative_to(P/'work/game_root')
        private_file(preview,serialized)
    if world=='mm7':
        for a,b in zip(rows,staged):
            def binding(r):
                return dict(skin=r['skin'],scale=r['scale'],yaw=r['yaw_offset'],attachments=[],clips=dict(r['clips'],cast='Standing',run='Jog'))
            tiers.append(dict(descriptor=a['descriptor'],before=binding(a),after=binding(b)))
roles=json.loads((P/'scripts/roles.json').read_text())['roles'];m=Model(Glb(after));receipt={}
donors={c['name']:c for c in yaml.safe_load((P.parent/'mm9_peasantm1_claude/source/mm9_lib/pmale.model.yml').read_text())['animations']}
for clip in m.clips:
    src=roles[clip]['clips'][0] if clip!='Dead' else 'die1';d=donors[src];t=max(m.clip_times(clip));swing=roles.get(clip,{}).get('swing',0)
    events=[]
    for e in d['events']:
        u=e['timeMs']/d['durationMs'];phase=brentq(lambda x:x+swing*np.sin(4*np.pi*x)/(4*np.pi)-u,0,1)
        if clip!='Dead':events.append(dict(event=e['event'],seconds=round(t*phase,5)))
    receipt[clip]=dict(donor=src,seconds=round(t,5),events=events)
(P/'integration/clip_timings.json').write_text(json.dumps(receipt,indent=2)+'\n')
v=P/'review/viewer';v.mkdir(exist_ok=True)
html=(P.parent/'rework_20261202/compare_viewer/index.html').read_text().replace('../../mm6_goblin/','../../../mm6_goblin/')
# This family has no attachments. Tier changes can reuse the loaded skeletons and texture resources.
html=html.replace("  await Promise.all([loadSide('before', current.before, t.before), loadSide('after', current.after, t.after)]);", "")
html=html.replace('<option>head close-up</option>', '<option>head close-up</option>'+''.join('<option>'+side+' '+limb+'</option>' for side in ['left','right'] for limb in ['hand','foot']))
html=html.replace("  switch (view) {", """  if (/^(left|right) (hand|foot)$/.test(view)) {
    const [side, part] = view.split(' '), token = side === 'left' ? 'L' : 'R';
    const joint = part === 'hand' ? 'Hand' : 'Foot';
    function jointPosition(side, name) {
      const match = side.gltf.parser.json.nodes.findIndex(n => n.name === name);
      let bone;
      side.root.traverse(o => {
        if (side.gltf.parser.associations.get(o)?.nodes === match || o.name === sanitize(name) || o.userData?.name === name) bone = o;
      });
      if (!bone) throw Error('Missing close-up joint '+name);
      return bone.getWorldPosition(new THREE.Vector3());
    }
    target = jointPosition(sides.before, 'B_' + token + '_' + joint)
      .lerp(jointPosition(sides.after, 'Bip01 ' + token + ' ' + joint), .5);
    target.y -= h * .022;
  }
  switch (view) {
    case 'left hand': case 'right hand': case 'left foot': case 'right foot':
      dir = new THREE.Vector3(view.startsWith('left') ? .65 : -.65, .05, 1); dist = h*.54; break;""")
html=html.replace('select(start);', """if (new URLSearchParams(location.search).get('baseline') === 'v1') {
  start.before = start.pilot;
  for (const tier of start.tiers) tier.before = tier.after;
  $('lb').textContent = 'Pilot v1';
  $('la').textContent = 'Revised walk';
}
select(start);""").replace("jointPosition(sides.before, 'B_' + token + '_' + joint)",
    "jointPosition(sides.before, new URLSearchParams(location.search).get('baseline') === 'v1' ? 'Bip01 ' + token + ' ' + joint : 'B_' + token + '_' + joint)")
(v/'index.html').write_text(html)
prefix='/'+P.relative_to(ROOT).as_posix()+'/'
(v/'manifest.json').write_text(json.dumps({'clips':{name:{'duration':entry['seconds']} for name,entry in receipt.items()},'models':[dict(stem='mm7_m352',worlds=['mm7','xeen'],name='Peasant Human1 Male',streams=['rebuild'],tiers=tiers,before=prefix+'work/before_rework/mm7_m352.glb',pilot=prefix+'review/walk_revision1/v1/mm7_m352.glb',after=prefix+'export/mm7_m352.glb?rev='+hashlib.sha256(after.read_bytes()).hexdigest()[:16],notes=[dict(stream='rebuild',status='Walk revision 1',text='Both attack bindings play the native civilian walk.')])]},indent=1))
arena=P/'review/arena_mm7';tour=yaml.safe_load((arena/'before.yml').read_text());tour['output_dir']='after';(arena/'after.yml').write_text(yaml.safe_dump(tour,sort_keys=False))
print('resting heights',standing(old),standing(after),'scale',scale)
