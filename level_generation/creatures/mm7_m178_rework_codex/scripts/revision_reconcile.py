"""Reconcile original raw alarms one-for-one and retain newly failing mesh/region rows with unchanged thresholds."""
from revision_common import *
from collections import defaultdict, Counter
import csv
vfiles=[ROOT/'review/before/body-gates/gates.json',ARCH/'gates.json',ROOT/'review/after/body-gates/gates.json']
docs=[json.loads(path.read_text()) for path in vfiles]
assert docs[2]['assets'][0]['sha256']==sha(EXPORT)
def key(r):return tuple(r[x] for x in ('asset','clip','lod','gate','region'))
base,parent,new=({key(v):v for v in x['gates']} for x in docs)
original=[r for group in json.loads((ARCH/'failure-index.json').read_text())['grouped_rows'] for r in group['lod_samples']]
assert len(original)==393 and {key(r) for r in original}=={k for k,r in parent.items() if r['status']=='FAIL'}
assert docs[1]['default_thresholds']==docs[2]['default_thresholds'] and docs[1]['config']['hands']==docs[2]['config']['hands']
sig=json.loads((V/'signed.json').read_text())
def interpretation(g,clip):
    if g=='foot_yaw_deg':return 'Heel-to-toe centroids of the lowest 5 mm of bind-space vertices, relative to travel. Compare the measured pad tracks and raised rear spur. The original toe splay was reviewed. Rotation relative to travel remains subject to coordinator review.'
    if g=='palm_thigh_deg':return 'Signed fitted four-knuckle normal versus the horizontal line to the thigh. Fidget contains the original roar, and both hands in Standing and Walking retain the native curled display. The formal free-palm limit remains open.'
    if g.startswith('walking_knee'):return 'Raw unbound Walking. Compare thigh/calf/ankle geometry at the reported extremum. The default 40–60 degree range is a humanoid walk target. The raised digitigrade ankle is retained.'
    if g.startswith('walking_lift'):return 'Raw unbound Walking. The measured lowest skinned sole must be compared with the joint angle, planted tracking and real bound Walk2.'
    if g=='lod_ratio':return 'Against the shared reduction ratio. The accepted triangle caps and silhouette comparisons are separate checks. Coordinator review is required for the retained reduced meshes.'
    if g.startswith('running_'):return 'Raw Running. Use each original probe and its own LOD. The independent toe/pad duty and the time when both feet clear the floor appear in contacts.json.'
    if g.startswith('rest_sole') or g.startswith('floor_'):return 'Actual floor or low sole-band extremum. Compare the independent whole-surface minimum, heel and pad tracks. A raised rear spur can sit above the loaded toe.'
    if g=='arm_body_penetration_mm':return 'Signed nearest triangle and dominant bones at this exact time are in signed.json. The all-clip crossing table independently checks opposing surfaces.'
    return 'Fitted-axis limit. Compare the archived peak to the newly sampled peak. An outstanding failure remains applicable until the actual pose and trajectory are accepted.'
out=[]
allkeys=[key(r) for r in original]+[k for k,r in new.items() if r['status'] in ('FAIL','UNVERIFIED') and not (k in parent and parent[k]['status']=='FAIL')]
for k in allkeys:
    old=parent.get(k);now=new[k];native=base.get(k)
    if old:assert old['threshold']==now['threshold'] or now['status']=='UNVERIFIED' or old['status']=='UNVERIFIED',(k,old,now)
    # Protected 0.886 s action, native stance and older approvals do not automatically waive a current FAIL.
    state='resolved by raw gate' if now['status']=='PASS' else 'open '+now['status'].lower()
    witness=[z for z in sig if z['clip']==now['clip'] and z['lod']==now['lod'] and z['side']==now['region'] and
        any(x and x['time_s'] is not None and abs(z['s']-x['time_s'])<1e-6 for x in (old,now))] if now['gate']=='arm_body_penetration_mm' else []
    out.append(dict(original=bool(old and old['status']=='FAIL'),key=k,installed=native,parent=old,revision=now,
        disposition=state,scope=interpretation(now['gate'],now['clip']),signed_samples=witness))
groups=defaultdict(list)
for row in out:groups[(row['key'][3],row['key'][1],row['key'][4])].append(row)
with (V/'failure-groups.csv').open('w',newline='') as stream:
    writer=csv.writer(stream);writer.writerow(['gate','clip','region','original_failures','now_pass','now_fail','now_unverified','worst_lod','worst_value','threshold','time_s'])
    for group,entries in sorted(groups.items()):
        r=entries[0]['revision'];known=[x['revision'] for x in entries if x['revision']['worst'] is not None]
        if known:r=(min if known[0]['comparison']=='>=' else max)(known,key=lambda x:x['worst'])
        counts=Counter(e['revision']['status'] for e in entries)
        writer.writerow([*group,sum(e['original'] for e in entries),counts['PASS'],counts['FAIL'],counts['UNVERIFIED'],r['lod'],r['worst'],r['threshold'],r['time_s']])
save(V/'failure-reconciliation.json',dict(raw_hashes=[sha(x) for x in vfiles],source_sha256=sha(EXPORT),raw_counts=[d['counts'] for d in docs],original_rows=393,new_or_previously_passing=len(out)-393,entries=out))
