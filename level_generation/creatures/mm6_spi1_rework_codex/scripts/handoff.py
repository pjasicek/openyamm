"""Write the pilot handoff from the measured, hash-checked receipts."""
from common import *
def read(n):return json.loads((P/n).read_text())
m=read('review/metrics.json');checks=read('review/acceptance.json')['sides'];b,a=m['before'],m['after'];base,candidate=checks.values()
view='http://127.0.0.1:8912/level_generation/creatures/mm6_spi1_rework_codex/review/viewer/#mm6_spi1'
tiers=list(a['tiers'].values())
physical=read('review/after/physical.json')
cl=read('review/after/leg-intersections.json')
stroke=read('review/after/bite.json')
hit=min(stroke,key=lambda x:abs(x['t']-.442));up=min(stroke,key=lambda x:abs(x['t']-.272));end=stroke[-1]
paint=read('review/paint-fidelity.json')['levels']['0']['all']
def triple(d):return ' / '.join(f'{v:.2f}' for v in d.values())
def switch(s,l,d='down'):return s['worst_switch_outline_colour'][f'L{l}_{d}']
def interest(s):return max(s['signed_shadow_worst_by_tier'].values())
gait_names=('Walk2','Run2','Sprint')
def fmt_k(leg):return ', '.join(f'{v*1000:.1f}' for v in leg)
outlines=[k for k,lim in [(2,6),(3,13)] if any(switch(candidate,k,d)[0]>lim for d in ['up','down'])]
notes=[]
for l in outlines:
    notes.append(f"LOD{l} silhouette disagreement reaches {max(switch(candidate,l,d)[0] for d in ('up','down')):.2f}% against the {6 if l==2 else 13}% target.")
if candidate['detached_parts']:notes.append('The attachment audit flags '+', '.join(candidate['detached_parts'])+'.')
for c,pairs in candidate['distal_intersections'].items():
    if pairs: notes.append(f"{c} has sampled lower-leg shell intersections ({', '.join(f'{p} in {n}/97 phases' for p,n in pairs.items())}).")
contact=read('review/shared-shoulder-contacts.json')
limb='Tibia_L1/Femur_L2'
gaits=['Run2','Sprint']
before_contact=[len(contact['before']['shell_pairs'][c][limb]) for c in gaits]
after_contact=[len(contact['after']['shell_pairs'][c][limb]) for c in gaits]
notes.append(f"The front-left tibia still intersects the second left femur in {after_contact[0]}/97 Run2 phases and {after_contact[1]}/97 Sprint phases, down from {before_contact[0]}/97 and {before_contact[1]}/97. Walk2 clears this pair. [Contact close-ups](review/shared-shoulder.jpg) · [Measured intersection spans](review/shared-shoulder-span.json)")
if candidate['distal_torso_intersections']:notes.append('Distal shells touch the torso in '+', '.join(candidate['distal_torso_intersections'])+'.')
visual=(P/'work/visual-verdict.txt').read_text().strip()
notes.append(visual)
table='\n'.join(f"| {r['name']} | {r['id']} | {r['palette']} | {r['native_scale']:.6f} | {r['model_scale']:.2f} | {r['move_speed']} / {r['move_speed']*2} | "+' / '.join(f"{r['gaits'][k]['max_stance_drift_world']:.3f}" for k in gait_names)+' |' for r in tiers)
worst=a['queue_worst'];bw=b['queue_worst']
fpath=P/'README.md'
fpath.write_text(f"""# A20 · MM6 Spider, Giant Spider and Huge Spider

Private pilot awaiting the user's decision. Meshy spend was 0 of 45 credits. The production source, desktop cook, twelve textures and three mounted bindings match the coordinator's backup. The verified lease belongs to `rework-a20-spider` for `mm6:spi1`. The current mounted registries have three direct consumers, all in MM6. [Inventory](review/baseline-verification.json)

[Open the matched viewer]({view}) · [Temple wander and chase at 1×](review/game/comparison.mp4) · [Temple stills](review/game/temple.jpg) · [Matched poses](review/matched.jpg) · [Donor comparison](review/donors.jpg)

## Motion and appearance

Both LoMM bodies were extracted with their original key times. SPIDER's 41-node rig opens both jaws and closes them together at its 640 ms bite. SPIDER2's 49-node rig raises the forelegs asymmetrically at its 409 ms strike. SPIDER supplies the bite and recoil. SPIDER2's walk and run alternate the two support sets seen in the native views. Its gait is fitted to the accepted gait lengths, with each planted tarsus measured at its mesh tip. The five HD masters, native views and masks, palette sheet and accepted paint supply the appearance. [Raw donors](work/baseline.json) · [Native tiers](review/native-tiers.jpg) · [HD and native views](review/native-and-masters.jpg) · [Reference hashes](review/reference-sha256.json)

At 0.272 s the front tips rise to {fmt_k(up['front_tip_y'])} mm and the fangs open to {1000*up['gap_m']:.1f} mm. At the bound 0.442 s key the tips of the two fangs are {1000*hit['gap_m']:.1f} mm apart. Both sockets reach their furthest forward position on that same sample. Their socket-to-mesh errors are {fmt_k(hit['socket_to_fang_vertex_m'])} mm. The mouth points forward and down. Both forelegs recover, and at 0.750 s the fang gap is {1000*end['gap_m']:.1f} mm. The mounted sprite uses native contact frame 4. In the Temple the AI trace reports {candidate['native_ai_melee_impact_seconds']} s of action time. The marked-action renderer maps the clip's 0.442 s key onto that gameplay contact. [Both socket trajectories](review/after/bite.json) · [Temple trace](review/game/after/game.log)

The native fidget slot is 0.750 s in all three rows. The accepted clip was 1.000 s and now finishes in the slot. Death rolls {abs(a['corpse']['roll_deg']):.0f}° and curls the lateral toe span from {a['corpse']['live_tip_span_x_m']:.3f} to {a['corpse']['corpse_tip_span_x_m']:.3f} m. During the original tumbling arc the lowest surface ranges from {1000*physical['actions']['Death']['floor_range_m'][0]:.1f} to {1000*physical['actions']['Death']['floor_range_m'][1]:.1f} mm relative to the floor. The final Death mesh and held Dead mesh coincide. The settled minimum is {1000*a['corpse']['settled_floor_m']:.2f} mm relative to the floor. [Floor](review/after/floor.json) · [Pose measurements](review/after/physical.json)

## Before and after

| Measurement | Installed | Pilot |
|---|---:|---:|
| Attack relative to MM9 non-bipeds | {b['attack_mm9_ratio']:.3f} | {a['attack_mm9_ratio']:.3f} |
| December regional excess, {worst['clip']} {worst['region']} | {bw['excess_pct']:.1f} pp | {worst['excess_pct']:.1f} pp |
| Largest excess including generic limb regions and all clips | {b['worst_excess_pp']:.1f} pp | {a['worst_excess_pp']:.1f} pp ({a['worst_clip']}, {a['worst_region']}) |
| Near atlas occupied | {b['atlas_pct']:.1f}% | {a['atlas_pct']:.1f}% |
| Surface in fragmented charts | {b['fragment_pct']:.1f}% | {a['fragment_pct']:.1f}% |
| Visible triangles, LOD0 through LOD3 | 5,260 / 2,629 / 1,314 / 657 | 5,260 / 2,629 / 1,314 / 657 |
| Maximum planted drift in mm, Walk2 / Run2 / Sprint | {triple(base['max_drift_mm'])} | {triple(candidate['max_drift_mm'])} |

The motion ratio uses the December median amplitude, body share and peak speed for 25 MM9 non-bipeds. Regional excess is relative to each body's Standing pose. The near atlas reuses the painted albedo, mask and material maps, with tangent normals reoriented after packing. Sampling the same surface points gives {paint['base_rgb_mae']:.2f}/255 base-colour error and {paint['ramp_label_agreement_pct']:.2f}% ramp-label agreement. LOD2 and LOD3 preserve their painted maps and triangle topology. Their vertices were adjusted to follow the finer silhouette and their shadow shells were tucked. [Paint correspondence](review/paint-fidelity.json) · [Per-tier metrics](review/metrics.json)

| Mounted name | Monster ID | Palette | Native scale | Model scale | Wander / chase speed | Planted drift in world units, Walk2 / Run2 / Sprint |
|---|---:|---:|---:|---:|---:|---:|
{table}

The two support groups are L1/R2/L3/R4 and R1/L2/R3/L4. Strides are 0.4845, 0.6998 and 1.018 m. The minimum vertical knee offset above the hip–ankle axis across both sides is {triple(candidate['min_knee_clearance_mm'])} mm respectively. The signed floor and translated toe tests sample 577 phases. A separate triangle intersection test samples 97 phases per clip. Walk2 and Run2 keep at least four tips within 10 mm of the floor. All eight tips exceed that height for {100*sum(n==0 for n in physical['gaits']['Sprint']['support_counts_10mm'][:-1])/576:.1f}% of Sprint. The proximal plates meet around the thorax. [Every leg and phase](review/after/gait-traces.json) · [Leg pairs](review/after/leg-intersections.json) · [Legs against torso](review/after/limbs-and-torso.json) · [Attachments](review/after/attachments.json)

## Switches and game checks

The comparison uses each cooked primitive's culling setting and the cooked texture mip chain. The down switches are 450, 180 and 72 projected px. The up switches are 550, 220 and 88 px. Frozen corpses use 1.5 times those sizes. Each shadow cascade was compared with every finer visible level it can draw beside. The table shows the largest outline disagreement at each down switch, and the largest colour difference for any tier on a 0–255 scale. [Switch pairs](review/switch-pairs.jpg) · [All angles and thresholds](review/switches.json) · [Signed surface distances](review/parity-and-shadows.json)

| Down switch | Installed outline / colour | Pilot outline / colour |
|---|---:|---:|
"""+'\n'.join(f"| L{l-1} → L{l} | {switch(base,l)[0]:.2f}% / {switch(base,l)[1]:.2f} | {switch(candidate,l)[0]:.2f}% / {switch(candidate,l)[1]:.2f} |" for l in (1,2,3))+f"""

The largest fraction of a shadow sampled more than one game unit outside visible geometry fell from {interest(base):.2f}% to {interest(candidate):.2f}%. The three tier results are {triple(candidate['signed_shadow_worst_by_tier'])}%. The outdoor plates show matched low and high shadow quality with real actor bindings, plus forced visible levels. The Temple movie uses native friendly wander and hostile chase at 1×, a fixed camera and 30 fps. The recorder wrote {base['frames']} installed frames and {candidate['frames']} pilot frames, with zero dropped. [Outdoor baseline](review/game/before/game-switches.jpg) · [Outdoor pilot](review/game/after/game-switches.jpg) · [AI speeds and positions](review/game/after/gait-rates.json)

The compare viewer passed all 36 switches. The shared Standard and MAW gait and floor checks passed. The winding audit found zero inverted closed parts. MM6 loaded 173 descriptors on 59 models with zero refusals. The cross-world regression loaded 647 descriptors on 185 models with zero failures against the private desktop cook. [Cook receipt](review/after/cook.json) · [Game regression](review/game/regression-receipt.json) · [Gate summary](review/acceptance.json)

## Review decision

"""+'\n\n'.join(notes)+f"""

Approval remains pending. Candidate source SHA-256 `{candidate['source_sha256']}`. Private desktop SHA-256 `{candidate['cook_sha256']}`. [Source GLB](export/mm6_spi1.glb) · [Packed editable Blender scene](work/mm6_spi1_motion.blend) · [SHA-256 manifest](review/evidence-sha256.json) · [Ed25519 signature](review/evidence.sig) · [Pilot public key](review/pilot-public.pem)

From the project directory, `openssl pkeyutl -verify -pubin -inkey review/pilot-public.pem -rawin -in review/evidence-sha256.json -sigfile review/evidence.sig` verifies the pilot evidence signature. The coordinator retains the lease. Production installation requires the user's approval.
""")
report=f"""# A20 · decision requested

Private MM6 pilot, 0 Meshy credits. Verified lease `mm6:spi1`, installed SHA-256s and all three mounted rows. Spider, Giant Spider and Huge Spider keep their brown, dark blue and dark red skins and native scale progression.

SPIDER supplies the two-fang bite and recoil. SPIDER2 supplies the travelling gait. The binding releases at 0.442 s and the fidget now fits 0.750 s. The roll finishes in the held, curled corpse. Maximum planted-tip movement in Walk2 / Run2 / Sprint fell from {triple(base['max_drift_mm'])} to {triple(candidate['max_drift_mm'])} mm.

| Metric | Installed | Pilot |
|---|---:|---:|
| Attack / MM9 | {b['attack_mm9_ratio']:.3f} | {a['attack_mm9_ratio']:.3f} |
| December worst excess, Attack spine | {bw['excess_pct']:.1f} pp | {worst['excess_pct']:.1f} pp |
| Near atlas occupied | {b['atlas_pct']}% | {a['atlas_pct']}% |
| Fragmented surface | {b['fragment_pct']}% | {a['fragment_pct']}% |

Both bodies have 5,260 / 2,629 / 1,314 / 657 visible triangles. MM6 validated 173 bindings. The 647-binding regression passed on 185 models against the private desktop cook. The 1× Abandoned Temple comparison uses all three real actors. The viewer passed 36 switches.

[Viewer]({view}) · [Temple footage]({P}/review/game/comparison.mp4) · [Matched sheet]({P}/review/matched.jpg) · [Metrics]({P}/review/metrics.json) · [Signed evidence]({P}/review/evidence-sha256.json)

{' '.join(notes).replace('(review/','('+str(P)+'/review/')}

Production installation requires approval.
"""
(P/'review/worker-report.md').write_text(report)
(P/'work/worker-result.md').write_text(report)
progress=read('creature_3d_progress.json')
progress['pilot'].update(status='private pilot delivered, awaiting user decision',spend=0,source_sha256=candidate['source_sha256'],desktop_sha256=candidate['cook_sha256'],viewer=view)
save(P/'creature_3d_progress.json',progress)
