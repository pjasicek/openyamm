"""Protect the reviewed near paint, landmarks, hand and all nine character bindings during coarse reconstruction."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
import yaml
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'mm7_m398_rework_codex/scripts'))
import review_mesh as mesh
from glb_pose import Model
source=P/'work/review1_before/export'
old,new=[mesh.Glb(folder/'mm7_m302.glb') for folder in (source,P/'export')]
for key in ['nodes','materials','extensions']:
    assert old.json[key]==new.json[key],key
assert len(old.json['skins'])==len(new.json['skins'])==1
old_skin,new_skin=old.json['skins'][0],new.json['skins'][0]
assert {k:v for k,v in old_skin.items() if k!='inverseBindMatrices'}=={k:v for k,v in new_skin.items() if k!='inverseBindMatrices'}
assert np.array_equal(old.accessor(old_skin['inverseBindMatrices']),new.accessor(new_skin['inverseBindMatrices']))
a,f=mesh.geom(old,old.json['meshes'][0]);b,fb=mesh.geom(new,new.json['meshes'][0])
assert np.array_equal(f,fb)
for k in ['POSITION','NORMAL','TEXCOORD_0']:assert np.array_equal(a[k],b[k])
def payload(g,i):
    v=g.json['bufferViews'][g.json['images'][i]['bufferView']];o=v.get('byteOffset',0)
    return g.bin[o:o+v['byteLength']]
from PIL import Image
from io import BytesIO
masks={}
for level,i in [(0,3),(2,6),(3,10)]:
    mask=np.array(Image.open(BytesIO(payload(new,i))))
    active=(mask>100).mean(axis=(0,1))
    assert np.all(active[:2]>.04) and np.all(active[2:]==0),(level,active)
    masks[level]=active.tolist()
for i in range(4):assert payload(old,i)==payload(new,i)
names=np.array([new.json['nodes'][j]['name'] for j in new.json['skins'][0]['joints']])
def dense(a):
    w=np.zeros((len(a['POSITION']),len(names)))
    for k in range(4):np.add.at(w,(np.arange(len(w)),a['JOINTS_0'][:,k]),a['WEIGHTS_0'][:,k])
    return w
wa,wb=dense(a),dense(b);changed=(abs(wa-wb).max(1)>1.e-6)
y=b['POSITION'][:,1];boot=y<.102;body=(y>.65)&(abs(b['POSITION'][:,0])<.23)
assert not (changed&~(boot|body)).any()
hand=np.array(['Hand' in n or 'Finger' in n for n in names])
assert np.allclose(wa[:,hand],wb[:,hand],atol=1.e-6)
digits=[]
for n in range(4):
    aa,ff=mesh.geom(new,new.json['meshes'][n]);sh,fs=mesh.geom(new,new.json['meshes'][n+4])
    assert np.allclose(aa['POSITION'][ff],sh['POSITION'][fs])
    assert np.allclose(aa['WEIGHTS_0'][ff],sh['WEIGHTS_0'][fs])
    assert np.allclose(aa['WEIGHTS_0'].sum(1),1,atol=1.e-5)
    assert np.isfinite(aa['TEXCOORD_0']).all()
    row={}
    for side in 'LR':
        row[side]=[]
        for digit in range(5):
            finger=np.char.startswith(names[aa['JOINTS_0']],f'B_{side}_Finger{digit}')
            count=int(((finger*aa['WEIGHTS_0']).sum(1)>.25).sum())
            assert count>0,(n,side,digit)
            row[side].append(count)
    digits.append(row)
prop=P/'export/mm7_m302_club.glb'
co,cn=[mesh.Glb(path) for path in (P.parents[2]/'assets_source/worlds/mm7/models'/prop.name,prop)]
for n in range(2):
    ca,cf=mesh.geom(co,co.json['meshes'][n]);cb,cg=mesh.geom(cn,cn.json['meshes'][n])
    assert np.array_equal(cf,cg) and all(np.array_equal(ca[k],cb[k]) for k in ca)
v1=json.loads((P/'work/review1_before/review/donor_fit.json').read_text())
assert v1==json.loads((P/'review/donor_fit.json').read_text())
rows=yaml.safe_load((P/'export/actors.fragment.yml').read_text())
assert len({r['skin'] for r in rows})==9
m=Model(new)
for r in rows:
    assert r['animation']['cast']==r['clips']['attack_melee']==r['clips']['attack_ranged']=='Standing'
    assert all(clip in [a['name'] for a in new.json['animations']] for clip in r['clips'].values() if clip)
    assert r['attachments'][0]['node']=='Sword' and r['attachments'][0]['model'].endswith(prop.name)
    for n in ['Sword','B_Neck','B_Head','B_Spine']: assert any(node['name']==n for node in new.json['nodes'])
assert [n['name'] for n in new.json['animations']]==[n['name'] for n in old.json['animations']]
data=dict(near_vertices=len(y),region_mask_coverage=masks,weighted_vertices_per_digit_by_lod=digits,sole_vertices_reweighted=int((changed&boot).sum()),vest_vertices_reweighted=int((changed&body).sum()),
  near_paint_sha256=[hashlib.sha256(payload(new,i)).hexdigest() for i in range(4)],
  source_to_v1_texel_errors=json.loads((P/'work/review1_before/review/surface.json').read_text())['Dwarf'],
  donor_durations_events_unchanged=True, variants=[r['skin'] for r in rows],near_hand_weights_identical=True,near_club_identical=True)
(P/'review/surface.json').write_text(json.dumps(data,indent=2))
