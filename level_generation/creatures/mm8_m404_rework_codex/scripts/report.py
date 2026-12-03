"""Write the project receipt only after the actual runtime, viewer, contact and image outputs exist."""
from common import *
import hashlib,subprocess
from PIL import Image
rv=ROOT/'review'
read=lambda f:json.loads((rv/f).read_text())
contracts=read('contracts.json');dense=read('dense.json');qa=read('after/body-gates/gates.json');before=read('before/body-gates/gates.json')
fit=read('fidget-fit.json');look=read('look.json');release=read('release.json');phys=read('guard-and-tail.json')
gates=read('after/triangles.json');btri=read('before/triangles.json');v=read('viewer-check.json')
assert not v['consoleErrors'] and not v['failed'] and v['ready']=='true' and v['switched']==33
assert len(dense)==len(gates)==10 and all(len(l)==4 for l in gates.values())
assert all('guard_head' not in q['overlap'] and 'blade_head' not in q['overlap'] for q in gates['Hit'])
assert len(list((rv/'matched').glob('*.png')))==54
for image in ['native-game.jpg','game.jpg','lods.jpg','shadow-game.jpg','tier-A.jpg','tier-B.jpg','tier-C.jpg','motion-strip.jpg']:
    with Image.open(rv/image) as shot:shot.verify()
assert (rv/'motion.mp4').stat().st_size>500_000
for side in ('before','candidate','native'):
    for place in ('in','out'):
        folder=rv/'game'/side/place;log=(Path((folder/'run.txt').read_text().strip())/'game.log').read_text()
        assert 'Lua failed' not in log and 'Menu tour: saved screenshot:' in log
        if side=='native':assert not any('result=failed' in line and 'texture="m404' in line for line in log.splitlines())
for capture in ('in','out','out_shadow1','out_shadow3'):
    assert (rv/'game/candidate'/capture/'cook.sha256').read_text().split()[0]==contracts['stages']['candidate'][BODY.name]['cook']
for f in ['regression.log','warrior-regression.log']:
    assert 'passed=1 failed=0' in (rv/'after'/f).read_text()
assert '198 descriptors on 61 models, 0 refused' in (rv/'after/validator.log').read_text()
assert qa['assets'][0]['sha256']==hashlib.sha256(EXPORT.read_bytes()).hexdigest()==contracts['stages']['candidate'][BODY.name]['source']
for source,e in contracts['backup_and_live'].items():
    assert hashlib.sha256((REPO/source).read_bytes()).hexdigest()==hashlib.sha256((ROOT/e['backup']).read_bytes()).hexdigest()==e['sha256']
c=contracts['stages']['candidate'];b=contracts['stages']['before'];k=BODY.name
ck=c[k]['cook'];sk=c[k]['source']
wave=dense['Fidget']['lods'][0]
def jerk(side,n):return wave[side]['landmarks'][n]['playback']['authored']['jerk48_m_s3']
floor=min(r['body_sword_floor_mm'][1][0] for vv in dense.values() for r in vv['lods'])
maxgap=max(r['worst'] for r in qa['gates'] if r['gate']=='grip_gap_mm' and r['status']=='FAIL')
maxdepth=max(r['worst'] for r in qa['gates'] if r['gate']=='grip_penetration_mm' and r['status']=='FAIL')
score=read('after/score.json');mo=read('after/mm8_m404.json')['clips'];stand=mo['Standing']['deform']['head']['bad_pct']
fidget=mo['Fidget']['deform']['head']['bad_pct']-stand;hit=mo['Hit']['deform']['head']['bad_pct']-stand
msg=f'''# A9 decision report

**Keep the private candidate in review.** It preserves the approved full-body walk, h16 high gaits, two-handed strike, 0.718 s gameplay event and right-hand Arrow. Attack/MM9 is {score['motion_ratio']:.2f}. The physical tip peaks at 0.640 s in both sources. The near palms and claws stay within 2.04 mm of the shaft during both attacks.

LoMM’s fitted neck and jaw bring Fidget head deformation from 15.8 to {fidget:.1f} percentage points above Standing. Hit drops from 13.9 to {hit:.1f}. The 8° recoil correction clears the previous blade/snout contact on all four LODs. Neither body nor sword crosses the floor in the dense sweep. Coverage is 62.1–65.3%, fragment area is 0.2–4.7%, and body GPU texture blocks fall from 11.32 to 7.12 MB.

The shared gate records {qa['counts']['FAIL']} failing rows and six unverified open-cloth setup rows. The approved nine joint/acceleration flags per strike reproduce in both files. Coarse claw-to-hilt gaps reach {maxgap:.1f} mm and penetration reaches {maxdepth:.1f} mm. Death retains 8.3 mm of contact just after left-hand release. The dropped near blade settles 8.0 mm above the plane, matching the original. Apron/knee and mantle/arm intersections remain. Peak loaded heel drift is 0.22 mm walking and 27.8 mm sprinting, also present in the installed h16 gait. The real-time film, per-tier plates and measured witnesses are linked in the README.

Both actor regressions and the MM8 validator passed. Chrome checked 33 switches with zero errors. All four originals match their recorded SHA-256 digests. Pilot spend was zero. Adoption and lease release belong to the coordinator.
'''
assert len(msg.split())<300
(ROOT/'REPORT.md').write_text(msg)
log=f'''# A9 session output

Private source `{sk}`  
Private desktop cook `{ck}`  
Original and private sword source `{c[SWORD.name]['source']}`  
Original and private sword cook `{c[SWORD.name]['cook']}`

| Check | Result |
|---|---|
| Bindings | Identical on all three direct consumers. The merged table gives secondary Arrow chances of 10%, 15% and 25%. |
| Runtime | 198 MM8 descriptors, 61 models, zero refused. Both requested regressions pass. |
| Source and cook parity | All animation channels, time/value arrays, skin joint names, inverse binds, garment/weapon front triangles and per-vertex skin influences checked. |
| Runtime color triangles | Installed {b[k]['geometry'][0]['runtime_triangles']:,} / {b[k]['geometry'][1]['runtime_triangles']:,} / {b[k]['geometry'][2]['runtime_triangles']:,} / {b[k]['geometry'][3]['runtime_triangles']:,}. Fitted {' / '.join(str(q['runtime_triangles']) for q in c[k]['geometry'][:4])}. Automatic back-face copies account for the difference from the approved source budgets. |
| Source body and sword winding | Both checks report zero inverted closed parts. |
| Physical floor | Lowest color body {floor:.2f} mm. Full source and cooked bindings use identical scale. |
| Fidget | Crest peak 48 Hz jerk {jerk('before','crest'):.0f} → {jerk('after','crest'):.0f} m/s³. Snout {jerk('before','snout'):.0f} → {jerk('after','snout'):.0f} m/s³. Selected endpoint easing {fit.get('selected_ease')} s. |
| Look | Six signed combinations to 25°/15°. B_Spine, B_R_Hand and Socket_Sword pass subtree isolation. |
| Shared gates | Installed {before['counts']}. Candidate {qa['counts']}. All rows preserved. |
| Desktop texture payload | Body {b[k]['gpu_block_bytes']:,} → {c[k]['gpu_block_bytes']:,} GPU block bytes. Sword {c[SWORD.name]['gpu_block_bytes']:,} on both sides. |
| Chrome | 33 tier/clip switches, 0 failed, 0 console errors. The review also covers four real LODs on three palettes. |
| Evidence | 54 matched stills, native/installed/candidate runtime plates, two runtime shadow qualities, four color/shadow silhouettes, normal-speed 24 fps film. |
| Reversibility | Candidate-only private mount. Four unchanged backups and four installed file hashes re-read. |
| Credits | Zero new paid jobs. Historical body and head paint each cost ten credits. |
'''
(ROOT/'SESSION.md').write_text(log)
pro=json.loads((ROOT/'creature_3d_progress.json').read_text());pro['review']=dict(status='private_candidate_with_open_gates',source_sha256=sk,cook_sha256=ck,decision='coordinator',viewer=v['url'],report='REPORT.md');(ROOT/'creature_3d_progress.json').write_text(json.dumps(pro,indent=2)+'\n')
