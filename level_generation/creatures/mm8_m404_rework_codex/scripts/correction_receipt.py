"""Re-read final sources, deliveries, game runs and every published evidence family before issuing the receipt."""
from common import *
import hashlib,csv
from collections import Counter
from PIL import Image
rv=ROOT/'review';qa=rv/'correction1';prior=ROOT/'work/review1_before'
def read(path):return json.loads(path.read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
hc=read(rv/'contracts.json');src=sha(EXPORT);body=hc['stages']['candidate'][BODY.name];sword=hc['stages']['candidate'][SWORD.name]
assert src==body['source'] and sha(prior/'export/mm8_m404.glb')=='71590aab56aa3ff55fb477900144aa216f2d024b04371ff5724897490e47cd41'
for f,r in hc['backup_and_live'].items():assert sha(REPO/f)==r['sha256']==sha(ROOT/r['backup'])
for r in [read(qa/'release-revised.json'),read(qa/'dense-grip.json'),read(qa/'witness-revised.json'),read(qa/'stance.json')['revised']]:assert r['source']==src
assert read(qa/'performance-parity.json')['sources'][-1]==src
results=[read(path) for path in [rv/'before/body-gates/gates.json',prior/'review/after/body-gates/gates.json',rv/'after/body-gates/gates.json']]
assert results[-1]['assets'][0]['sha256']==src and all(r['error'] is None for r in results)
for key in ('thresholds','clip_thresholds','refine_hz','source_rotation_limits'):
    assert results[0]['config'][key]==results[-1]['config'][key],key
assert results[0]['default_thresholds']==results[-1]['default_thresholds']
for region in ('out','in'):
    for rank in (4,5,6):
        with Image.open(rv/f'game/candidate/{region}/corpse_{rank}.png') as im:im.verify()
        if region=='in':
            solo=rv/f'game/candidate/in_corpse{rank}'
            assert (solo/'cook.sha256').read_text().split()[0]==body['cook']
            assert sha(solo/'dead.png')==sha(rv/f'game/candidate/in/corpse_{rank}.png')
assert len(hc['bindings'])==3 and len(hc['backup_and_live'])==4
values={}
for key,res,rel in zip(['installed','previous','revised'],results,['live','previous','revised']):
    rows=res['gates'];peaks={}
    for gate in ['grip_gap_mm','grip_penetration_mm','arm_body_penetration_mm','prop_body_penetration_mm','cloth_penetration_mm']:
        r=max((r for r in rows if r['gate']==gate),key=lambda r:r['worst']);peaks[gate]={k:r[k] for k in ('worst','clip','lod','region','time_s')}
    held=max(r['worst'] for r in rows if r['gate']=='grip_gap_mm' and r['clip'].startswith('Attack') and r['lod']=='M404/colour0')
    source=read(qa/f'release-{rel}.json');release={}
    for side in 'LR':
        rvls={}
        for mesh,series in source['rows'].items():
            if not mesh.endswith(' '+side):continue
            tab=np.array(series);opening=.10 if side=='L' else .35;tab=tab[tab[:,0]>opening+1e-8]
            contact=tab[:,3]>0
            clear=np.flatnonzero(~contact);first=int(clear[0]) if len(clear) else len(contact)
            reentries=np.flatnonzero(contact[first:]&~np.r_[False,contact[first:-1]]) if first<len(contact) else []
            rvls[mesh]=dict(sword_into_hand_mm=tab[:,1].max(),hand_into_sword_mm=tab[:,2].max(),
                peak_triangle_pairs=int(tab[:,3].max()),first_clear_s=float(tab[first,0]) if first<len(tab) else None,
                reentry_seconds=[float(tab[first+i,0]) for i in reentries],
                last_cross_s=float(tab[contact,0].max()) if contact.any() else None)
        release[side]=rvls
    values[key]=dict(hash=res['assets'][0]['sha256'],counts=res['counts'],peaks=peaks,near_attack_gap_mm=held,release=release)
for place in ('out','in','out_shadow1','out_shadow3'):
    f=rv/f'game/candidate/{place}';assert (f/'cook.sha256').read_text().split()[0]==body['cook']
    log=(Path((f/'run.txt').read_text().strip())/'game.log').read_text()
    assert 'Lua failed' not in log and 'Menu tour: saved screenshot:' in log
for fn in ['regression.log','warrior-regression.log','validator.log']:
    txt=(rv/'after'/fn).read_text();assert ('198 descriptors on 61 models, 0 refused' if fn=='validator.log' else 'passed=1 failed=0') in txt
for fn in ['winding.txt','sword-winding.txt']:assert 'inverted closed parts: 0' in (rv/'after'/fn).read_text()
v=read(rv/'viewer-check.json');assert not v['consoleErrors'] and not v['failed'] and v['ready']=='true' and v['switched']==33
man=read(rv/'viewer/manifest.json')['models'][0];assert src[:16] in man['after'] and 'review1_before' in man['before']
assert len(list((rv/'matched').glob('*.png')))==54 and (rv/'motion.mp4').stat().st_size>500_000
for img in ['tier-A.jpg','tier-B.jpg','tier-C.jpg','motion-strip.jpg','lods.jpg','armed-lods.jpg','game.jpg','native-game.jpg','shadow-game.jpg','correction1/cloth.jpg','correction1/stance.png','correction1/corpse-game.jpg']:
    with Image.open(rv/img) as im:im.verify()
witness=read(qa/'witness-revised.json')['rows']
assert all((qa/(key+'.jpg')).is_file() for key in witness)
assert len(list(csv.DictReader((qa/'gate-inventory.csv').open())))>=results[-1]['counts'].get('FAIL',0)
dg=read(qa/'dense-grip.json')['rows']
exceptions=[dict(surface_clip=k,limit=v['limit_mm'],observed=max(v['exact_maximum_mm']),upper=max(v['conservative_upper_mm'])) for k,v in dg.items() if max(v['conservative_upper_mm'])>v['limit_mm']+.0002]
save(qa/'receipt.json',dict(body_source=src,desktop_cook=body['cook'],sword_source=sword['source'],sword_cook=sword['cook'],backups=hc['backup_and_live'],source_comparison=values,
    dense_held=dict(rows=len(dg),poses=sum(v['poses'] for v in dg.values()),max_examined_mm=max(max(v['exact_maximum_mm']) for v in dg.values()),upper_mm=max(max(v['conservative_upper_mm']) for v in dg.values()),exceptions=exceptions),
    physical_plates=len(witness),single_corpse_game_views=6,binding_parity=hc['consumers'],viewer=v,matched_stills=54,game_captures=4,body_texture_bytes=body['bytes'],gpu_block_bytes=body['gpu_block_bytes'],
    new_jobs=[],new_debits=0,staging_receipt='../../work/stage/candidate/receipt.json'))
