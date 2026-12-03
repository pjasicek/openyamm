"""Public contract and gait checks against the candidate and the three exact staged bindings."""
from common import *
import copy,hashlib,yaml
import floor_audit,gait_audit,stride_audit
from stage import STAGE,REL

def check():
    before,after=Model(Glb(OLD)),Model(Glb(OUT))
    assert set(index(before))<=set(index(after)) and list(before.clips)==list(after.clips)
    assert [before.glb.json['nodes'][i]['name'] for i in before.joints]==[after.glb.json['nodes'][i]['name'] for i in after.joints]
    ix=index(after);desc=lambda i:after.glb.json['nodes'][i]['name']
    def parents(node):
        i=ix[node];names=[]
        while i>=0:
            names.append(desc(i));i=after.parent[i]
        return names
    look=parents('B_Head')
    assert all(n in look for n in ('B_Neck','B_Spine','B_Pelvis','Scene Root'))
    right=parents('Sword')
    assert 'B_R_Hand' in right and 'B_Spine' in right and 'B_Head' not in right
    assert 'B_Spine' not in parents('B_L_Foot')
    assert AXE.read_bytes()==OUT.with_name(AXE.name).read_bytes()
    bb,aa=before.glb.json,after.glb.json
    variants=aa['extensions']['KHR_materials_variants']['variants']
    assert bb['extensions']['KHR_materials_variants']['variants']==variants
    def ramps(doc,index):
        meshes=doc['meshes'];pr=meshes[index]['primitives'][0];assert len(meshes[index]['primitives'])==1
        maps=pr['extensions']['KHR_materials_variants']['mappings']
        colors={}
        for m in maps:
            mat=doc['materials'][m['material']];region=mat['extras']['openyamm_region_ramps']
            assert 'openyamm_region_mask' in mat['extras'] and mat['normalTexture'] and mat['pbrMetallicRoughness']['baseColorTexture']
            colors[m['variants'][0]]=region
        assert len({str(s) for s in colors.values()})==3
        return colors
    for lod in range(4):assert ramps(aa,lod)==ramps(bb,lod)
    assert aa['meshes'][0]['extras']==bb['meshes'][0]['extras']
    baseline=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
    rows=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())
    live=[]
    for f in (ROOT/'assets_dev/worlds').glob('*/models/actors.yml'):
        for r in yaml.safe_load(f.read_text())['actors']:
            if r.get('model')==str(REL/OUT.name) or any(t['model']==str(REL/AXE.name) for t in r.get('attachments',[])):
                live.append((f.parent.parent.name,r))
    assert live==[('mm7',r) for r in baseline]
    staged=yaml.safe_load((STAGE/REL/'actors.yml').read_text())['actors']
    assert [r for r in staged if r.get('model')==str(REL/OUT.name)]==rows
    for orig,row in zip(baseline,rows,strict=True):
        check=copy.deepcopy(row)
        for k in ('stride_length','run_stride_length','sprint_stride_length','events'):check['animation'][k]=orig['animation'][k]
        assert check==orig and row['skin'] in {v['name'] for v in variants}
        for v in row['animation']['events'].values():assert v['impact']==1.
    for line in (OLD.parent/'hashes.txt').read_text().splitlines():
        sha,path=line.split()
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha
        snap=OLD.parent/('runtime' if path.startswith('assets_dev') else '')/Path(path).name
        assert hashlib.sha256(snap.read_bytes()).hexdigest()==sha
    save(MET/'contracts.json',dict(callers=[f'{w}: {r["descriptor"]}' for w,r in live],
        coop='game/coop/CoopBodies.cpp resolves Dwarf A through the existing descriptor',
        clips=list(after.clips),retained_nodes=len(index(before)),added_nodes=sorted(set(ix)-set(index(before))),
        skin_joints=len(after.joints),variants=variants,head_chain=look,socket_chain=right,
        identical_ramps_at_four_lods=True,identical_axe=True,baseline_snapshot_hashes_match=True))
    for row in rows:row['model']=str(OUT)
    receipt={'floor':floor_audit.audit('mm7','Dwarf *',2.5,.01,rows),
             'strides':stride_audit.audit('mm7','Dwarf *',.1,rows),
             'standard':gait_audit.audit('mm7','Dwarf *',rows,'standard'),
             'maw':gait_audit.audit('mm7','Dwarf *',rows,'maw')}
    save(MET/'gaits.json',receipt)
    clips=json.loads((MET/'mm7_m190.json').read_text())['clips'];stand=clips['Standing']['deform']
    excess={c:{k:round(s['bad_pct']-stand[k]['bad_pct'],1) for k,s in d['deform'].items()} for c,d in clips.items()}
    save(MET/'all-region-excess.json',excess)
    print('Maximum excess over all ten clips',max((v,c,k) for c,e in excess.items() for k,v in e.items()))
    print('Floor',[(r['descriptor'],r['problems']) for r in receipt['floor']])
    print('Stride',[(r['clip'],r['flagged'],r['doubtful']) for r in receipt['strides']])
    for key in ('standard','maw'):print(key,[(r['descriptor'],r['flagged'],r['rows']) for r in receipt[key]])
if __name__=='__main__':check()
