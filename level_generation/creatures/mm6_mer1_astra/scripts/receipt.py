"""Audit the candidate on disk and summarize same-camera LOD changes."""
from compare_final import *
from accepted import motion
import hashlib

ready=P/'ready'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def counts(obj,key):
    start=obj.skinned_mesh() if 'skins' in obj.d else 0
    meshes=obj.d['meshes']
    indices=meshes[start].get('extras',{}).get(key,[])
    if key=='openyamm_lods':indices=[start]+indices
    return [sum(len(obj.acc(p['indices']))//3 for p in meshes[i]['primitives']) for i in indices]
def receipt():
    assert final
    print('# LODs and readback\n')
    print('| File | LOD0 | LOD1 | LOD2 | LOD3 |')
    print('|---|---:|---:|---:|---:|')
    new=Glb(ready/'mm6_mer1.glb')
    club=Glb(ready/'mm6_mer1_club_astra.glb')
    for label,actor,weapon in [('Installed',old,oldstick),('S5',new,club)]:
        for part,obj,key in [('body',actor,'openyamm_lods'),('shadows',actor,'openyamm_shadow_lods'),('club',weapon,'openyamm_lods')]:
            values=counts(obj,key)
            print('|',label,part,'|',' | '.join(map(str,values+['—']*(4-len(values)))),'|')
    print('\nA dash means no dedicated mesh at that level. The installed model has',
          len(old.d['skins'][0]['joints']),'joints. S5 has',len(ids),'including the Club socket.')
    print('\n## Direct checks\n')
    clay=Glb(P/'export/mm6_mer1.glb')
    assert new.d['nodes']==clay.d['nodes']
    assert np.array_equal(new.acc(new.d['skins'][0]['inverseBindMatrices']),clay.acc(clay.d['skins'][0]['inverseBindMatrices']))
    approved=np.load(P/'work/approved.npz')
    channels=motion(new)
    assert set(channels)==set(approved.files)
    assert all(np.array_equal(approved[k],v) for k,v in channels.items())
    print('All',len(channels),'channel outputs agree with the A3 archive. S5 matches the A4 nodes and inverse binds.')
    print('The original source has these clips —',', '.join(a['name'] for a in old.d['animations'])+'.')
    print('S5 has',', '.join(roles)+'.')
    nw=err=ne=uvfaces=0
    for actor,sourcefile,reader in [(new,clay,g),(club,Glb(P/'export/mm6_mer1_club_astra.glb'),stick)]:
        for l,mesh in enumerate(actor.d['meshes']):
            for pr in mesh['primitives']:
                attrs=pr['attributes']
                ne=max(ne,np.abs(np.linalg.norm(actor.acc(attrs['NORMAL']),axis=1)-1.).max())
                if 'WEIGHTS_0' in attrs:
                    w=actor.acc(attrs['WEIGHTS_0'])
                    nw=max(nw,(w>0).sum(1).max())
                    err=max(err,abs(w.sum(1)-1.).max())
                    if l<4:
                        mappings=pr['extensions']['KHR_materials_variants']['mappings']
                        assert sorted(i for m in mappings for i in m['variants'])==[0,1,2]
            if l>=4:continue
            u,f,uv,_=textured.unified(reader,l)
            pr=sourcefile.d['meshes'][l]['primitives'][0]
            assert np.array_equal(f,sourcefile.acc(pr['indices']).reshape(-1,3))
            assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
            uvfaces+=len(uv)
            if actor is new:
                for k in ['JOINTS_0','WEIGHTS_0']:
                    assert np.array_equal(u[k],sourcefile.acc(pr['attributes'][k]))
            moved=np.flatnonzero((u['POSITION']!=sourcefile.acc(pr['attributes']['POSITION'])).any(1))
            span=[(168,192),(83,95),(39,46),(22,27)][l] if actor is new else (0,0)
            expected=np.arange(*span)
            if actor is new and l==0:
                expected=np.union1d(expected,np.flatnonzero((V!=adjusted()).any(1)))
            assert np.array_equal(moved,expected)
        prior=Glb(P/'work/beforeB2'/actor.path.name)
        assert actor.d['nodes']==prior.d['nodes'] and actor.d['meshes']==prior.d['meshes']
        changed=[i for i in range(len(actor.d['accessors'])) if not np.array_equal(actor.acc(i),prior.acc(i))]
        permitted=[p['attributes'][a] for p in actor.d['meshes'][0]['primitives'] for a in ('POSITION','NORMAL')] if actor is new else []
        if actor is new:
            for level in range(1,4):
                pr=actor.d['meshes'][level]['primitives'][0]
                i=pr['attributes']['NORMAL']
                permitted.append(i)
                q=np.load(P/f'work/frozen/Far{level}.npz')
                take=(prior.acc(i)!=actor.acc(i)).any(1)
                faces=take[actor.acc(pr['indices']).reshape(-1,3)].any(1)
                assert set(q['lab'][faces])<={'Crop','REye','LEye','Face','RBrow','LBrow'}
        assert changed==permitted,(changed,permitted)
        print(f'{len(changed)} changed accessors out of {len(actor.d["accessors"])} for {actor.path.name} since STOP B.')
    assert nw<=4 and err<1e-5 and ne<.02
    print(f'\nMaximum influences {nw}, weight error {err:.3g}, unit-normal error {ne:.3g}.')
    print(f'All {uvfaces} coloured triangles retain their exact frozen UVs and A4 indices after joining UV splits.')
    print('Every body colour primitive has A, B and C. Skin indices and weights match A4. The neckline retains the B correction. LOD0 positions and normals change at the upper lids and thumb roots. Only head shading normals change in the reduced geometry.')
    shift=np.linalg.norm(V-adjusted(),axis=1)
    for k in np.unique(lab[shift>0]):
        use=shift[(shift>0)&(lab==k)]
        print(f'{k} moved {len(use)} vertices, maximum {use.max():.3f} mm.')
    assert (ready/'actors_rows.patch').read_bytes()==(P/'work/beforeB2/actors_rows.patch').read_bytes()
    grip=[line for line in (A/'probe.txt').read_text().splitlines() if line.startswith('grip ')]
    baseline=[line for line in (P/'review/stopB/probe.txt').read_text().splitlines() if line.startswith('grip ')]
    assert len(grip)==51 and grip==baseline
    assert (A/'opposition.tsv').read_bytes()==(P/'review/stopB/opposition.tsv').read_bytes()
    print('All 51 key samples agree with B at 0.001 mm for shaft and opposition contacts.')
    print('\n## Switches\n')
    print('Absolute RGB error on overlapping pixels, on a 0–255 scale. Mean of per-view values. IoU is silhouette intersection divided by union. See switch.tsv for the individual cameras.')
    print('The installed model and S5 have different rigs, poses and palettes. Each switch compares adjacent levels within one model. Cross-model rows use equal fractions of each clip.\n')
    data=list(csv.DictReader((A/'switch.tsv').open(),delimiter='\t'))
    print('| To | Pair | Samples | Mean | p99 | IoU | Lowest IoU and pose |')
    print('|---|---|---:|---:|---:|---:|---|')
    for level in '123':
        for pair in ['installed switch','new switch','old to new']:
            rows=[r for r in data if r['lod']==level and r['pair']==pair]
            mean,p99,iou=np.mean([[float(r[k]) for k in ['mean_255','p99_255','iou']] for r in rows],0)
            q=min(rows,key=lambda a:float(a['iou']))
            print(f"| LOD{level} | {pair} | {len(rows)} | {mean:.2f} | {p99:.2f} | {iou:.4f} | {q['iou']} {q['role']} {q['frame']} at {q['az']}° |")
    print('\nThe stress sheets use 550 / 220 / 88 px per 1.744 m, 1.5 times that for Dead. The nominal switch sheets use the posed joint bounds and a 900 px focal length. ModelLod.h changes levels at ±10% of each nominal projected diameter. The engine can use a different lens.')
    print('\n## Files verified\n')
    for line in (ready/'sha256.txt').read_text().splitlines():
        check,file=line.split()
        assert sha(ready/file)==check
        if file.endswith('.glb'):assert sha(P/'work/cand/source/worlds/mm6/models'/file)==check
        print(f'- `{check}`  {ready/file}')
    for entry in ['mm6_mer1.glb','mm6_mer1_club.glb']:
        print(f'- `{sha(source/entry)}`  {source/entry}')
    for line in (P/'work/paint/sha256.txt').read_text().splitlines():
        digest,file=line.split()
        assert sha(Path(file))==digest
    for group in ['Head','Body','Club','Far1','Far2','Far3']:
        rep=json.loads((A/f'uv_{group}.json').read_text())
        assert not rep['fallbacks'] and rep['use']>=.65
if __name__=='__main__':
    with (A/'reduction.md').open('w') as stream:
        sys.stdout=stream
        receipt()
