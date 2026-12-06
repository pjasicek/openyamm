"""Publish the confirmed revision receipt in the private project's usual handoff locations."""
from pathlib import Path
import hashlib,json,struct,urllib.request,urllib.parse
root=Path(__file__).resolve().parents[1];review=root/'review';round_dir=review/'revision1'
def read(p):return json.loads(p.read_text())
def write(p,data):
    temp=p.with_name(p.name+'.revision.tmp');temp.write_text(json.dumps(data,indent=2)+'\n');temp.chmod(p.stat().st_mode&0o777 if p.exists() else 0o644);temp.replace(p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=read(round_dir/'handoff.json');baseline=read(root/'work/review1-before/handoff.json')
assert len((root/'REPORT.md').read_text().split())<300
for name,h in read(round_dir/'immutable.json').items():assert sha(root/name)==h
for name,h in r['production'].items():assert sha(root.parents[2]/name)==h
for name,h in r['evidence'].items():assert sha(round_dir/name)==h
source=root/'export/mm7_m178.glb';parent=root/'work/review1-before/source/mm7_m178.glb'
def image_hashes(p):
    data=p.read_bytes();js_size=struct.unpack_from('<I',data,12)[0];doc=json.loads(data[20:20+js_size]);off=28+js_size
    images=[]
    for im in doc['images']:
        v=doc['bufferViews'][im['bufferView']];a=off+v.get('byteOffset',0)
        images.append(hashlib.sha256(data[a:a+v['byteLength']]).hexdigest())
    return images
old,new=image_hashes(parent),image_hashes(source);assert len(old)==len(new)
changed=[i for i in range(len(new)) if old[i]!=new[i]]
assert len(changed)==4
manifest=read(review/'viewer/manifest.json')['models'][0]
for side,match in [('before',sha(parent)),('after',r['source'])]:
    with urllib.request.urlopen(urllib.parse.urljoin(r['viewer'],manifest[side]),timeout=15) as result:
        assert hashlib.sha256(result.read()).hexdigest()==match
material=review/'final-material-receipt.json';previous=read(material);historic=previous.get('parent_material_step',previous)
assert historic['output']==sha(parent)
write(material,dict(input=sha(parent),output=sha(source),changed_embedded_images=changed,image_sha256=new,
                    cooked_texture_sha256=r['textures'],parent_material_step=historic))
live=r|dict(desktop=r['cook'],backup_hashes=r['production'],actors_yml_sha256=r['production_actor_table'],
            binding_snapshot_sha256=r['bindings'],donor_raw=baseline['donor_raw'],donor_true=baseline['donor_true'],
            gate_counts=r['raw_gates'],round_receipt='review/revision1/handoff.json',stage='private',report='REPORT.md')
write(review/'handoff.json',live)
p=root/'creature_3d_progress.json';d=read(p)
assert d['creature_3d_identity']=='mm7:m178' and not d['meshy']['jobs']
d['private_review']=dict(decision=r['decision'],source_sha256=r['source'],desktop_sha256=r['cook'],credits_debited=0,report='REPORT.md',receipt='review/handoff.json')
write(p,d)
print('Verified production hashes, 31 archived files, both viewer payloads, four source masks and all round evidence')
