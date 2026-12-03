# MM7 Hydra second reduction · 2026-12-02

**Keep the installed Hydra.** The deepest texture-aware trial saved 292 of 13,946 LOD0 triangles (2.09%). Its belly deviated 67.1 mm during Walking, above the 32.2 mm limit. Reaching 15% requires removing 2,092 triangles. Even before locking the neck roots and contact regions, only 1,989 faces were eligible. Meshy spend was **0 credits**.

## Visual review

The viewer opens on the installed Fire Hydra. Switch between installed and trial for each tier at the same camera and clip time. All six models loaded all nine clips, including Run2, in 54 switches with zero browser errors. The review GLBs use the original material for each tier with its region ramps baked into the base colour for three.js. The trial GLBs in `work/` carry the original materials and embedded images. [Interactive viewer](http://127.0.0.1:8912/level_generation/creatures/mm7_m266_reduce2_codex/review/viewer/)

| Look at | What to compare |
|---|---|
| [Walking belly at full size](review/walking_belly.png) | At 0.90 s the round underside becomes a flat-sided wedge between the legs. |
| [Body detail](review/body.jpg) | The walking flank, front paw and underside. The belly row looks at the site of the largest error at 0.90 s in Walking. |
| [Full-body poses](review/poses.jpg) | Front, three-quarter and rear views of Standing, Walking and Attack. Each pair shows the installed model on the left and the deepest trial on the right. |
| [All five heads](review/heads.jpg) | Head 1's fins, head 2's mane, the centre crest, head 4's grey jaw and head 5's horn and eye. Includes profile and low jaw views. |
| [Full-resolution PNGs](review/shots/) | 22 cameras × 3 tiers × 2 meshes, 1036 × 763 per capture. The camera positions and clip times are in [cameras.json](review/cameras.json). |

I inspected the body comparisons and the individual head captures at full size for Fire, Air and Chaos. The five heads retain their distinct silhouettes and markings, including the copper fifth head across all three tiers. The near foot and tail spikes track the same shapes. The flank and underside lose volume in the trial. The wide views make that local error easy to miss.

## Inputs and ownership

The authoritative input was `assets_source/worlds/mm7/models/mm7_m266.glb`. The desktop GLB embeds that exact source SHA-256 in its cook receipt. It adds back faces to the colour meshes. The October exports predate the current shared 2K atlas and Run2. The November texture pass documents the merged atlas. [Original build](../mm7_m266_claude/README.md) · [First reduction](../mm7_m266_reduce_claude/README.md) · [Texture pass](../mm7_m266_texpass_claude/README.md)

| Input | SHA-256 prefix | LOD0 |
|---|---|---:|
| [Installed source / rollback](work/before_rework/mm7_m266.glb) | `ec7e3fc8b8bf` | 13,946 |
| [Cooked desktop copy](work/before_rework/cooked_mm7_m266.glb) | `c7cbf1094918` | 14,364 |
| [October first reduction](work/before_rework/first_reduction.glb) | `ee144a4599f0` | 13,946 |
| [Original October export](work/before_rework/original_export.glb) | `a7cfb2dc0874` | 17,866 |

All six world actor manifests were checked. Only MM7 binds this file, through Hydra A, B and C at scales 170.6, 234.6 and 255.9. Their exact YAML entries, original socket offsets, impact time and clip bindings are in the rollback directory. The working lease was `mm7:m266`, owned by `stream-b-hydra-codex`. The lease was released after the keep decision. [Binding scan](work/before_rework/binding_scan.json) · [Binding backup](work/before_rework/mm7_actors.yml) · [Full checksums](work/before_rework/SHA256SUMS)

## Texture-aware ladder

The Xeen pose-aware half-edge reducer scores candidate collapses against all nine clips at 10 Hz. It uses the UV quadric (weight 4), the painted chart mask, and colour-error tests on each of the three Hydra tier images. Each accepted collapse substitutes a neighbouring source vertex. The script locks the boundary of the free patch and preserves the exact vertex attributes of every retained corner.

All 8,571 head-material triangles stayed intact. On the body, any triangle with positive head, paw or tail weight was locked (3,386). Locking the five neck roots added 828, the small spikes and other separate pieces added 89, the previous thigh spot added 5, foreign-head clearance added 44 and corpse contact added 11. Contact was checked at 60 Hz. In total 12,934 faces were fixed and 1,012 were available to the reducer. [Keep counts and per-step logs](work/ladder.json)

| Target remaining in free patch | Free triangles left | Source LOD0 | Source saving | Desktop LOD0 | Max deviation |
|---|---:|---:|---:|---:|---:|
| Installed | 1,012 | 13,946 | — | 14,364 | — |
| 80% | 810 | 13,744 | 1.45% | 14,152 | 33.2 mm, right thigh in Running at 0.533 s |
| 50% | 720 | 13,654 | 2.09% | 14,065 | 67.1 mm, underside in Walking at 0.900 s |
| 20% | 720 | 13,654 | 2.09% | 14,065 | Byte-identical to the 50% result |

The 50% and 20% requests exhausted admissible collapses at the same point. The whole-model two-way vertex-to-surface p99 was 0 mm for both distinct trials because the great majority of vertices survive exactly. The p99 restricted to removed vertices was 24.9 and 49.9 mm respectively. The maximum over 292 poses fails both. The deepest trial is preserved solely as review evidence. [Trial GLB](work/r20.glb) · [Pose measurements](review/gates/deviation.json)

| Geometry | Installed colour LOD0/1/2/3 | Trial colour LOD0/1/2/3 | Installed shadow 0/1/2/3 | Trial shadow 0/1/2/3 |
|---|---|---|---|---|
| Source | 13,946 / 6,953 / 4,106 / 2,204 | 13,654 / 6,953 / 4,106 / 2,204 | 13,946 / 6,953 / 4,106 / 2,204 | 13,654 / 6,953 / 4,106 / 2,204 |
| Desktop | 14,364 / 7,255 / 4,432 / 2,473 | 14,065 / 7,255 / 4,432 / 2,473 | 13,946 / 6,953 / 4,106 / 2,204 | 13,654 / 6,953 / 4,106 / 2,204 |

Desktop trial counts come from the production geometry cooker run in project scratch. The trial reindexes shadow 0 to match its colour geometry and retains the installed lower colour levels and their dedicated far atlases. Every one of the twelve colour and shadow primitives resolves all three tier mappings. Accessor payloads, rig, animations, sockets and material tables of the main trial pass the byte comparison against the rollback. [Contract and cook report](review/gates/contract.json)

## Gates on the deepest trial

| Gate | Installed to trial |
|---|---|
| UV charts and texture | Zero LOD0 escapes on both primitives. The same 204 body and 50 head faces escape at LOD1 in both files. The two far levels have their own maps and report zero. Shared atlas coverage 59.2% → 59.1%, density spread 1.30 → 1.30, p90 stretch 1.25 → 1.26 and fragment area 10.0% → 10.1%. [UV](review/gates/uv.log) · [Texture](review/gates/texture.log) |
| Winding and topology | Zero inverted closed parts on both files. Both have 680 boundary edges, 49 nonmanifold edges and 179 connected components. [Winding](review/gates/winding_r20.log) · [Installed motion audit](review/gates/motion/mm7_m266.json) · [Trial motion audit](review/gates/motion/r20.json) |
| Head contact | Every frame of nine clips matched. Six triangle-pair overlaps at Attack frame 13 are the existing head 4/head 5 contact. All other frames were clear. [Installed](review/gates/check_heads_glb_before.log) · [Trial](review/gates/check_heads_glb_r20.log) |
| Height, floor and stretch | All four colour levels measure 2.145 m at rest. Every sampled per-LOD, per-clip floor minimum and excessive-area-stretch count matched. LOD1–3 had zero faces stretching past 20×. LOD0's existing maximum was one such face per sampled frame. The largest edge-length ratio was 11.38× in Attack for both. The installed binding floor audit passed all three tiers. [Installed LODs](work/lod_check_before.json) · [Trial LODs](work/lod_check_r20.json) · [Floor](review/gates/floor.log) · [Edge stretch](review/gates/glb_stretch_r20.log) |
| Motion audit | In Walking the share of deformed surface above the audit threshold rose from 2.25% to 2.59%. In Death it rose from 3.13% to 3.43%. Clip samplers remain byte-identical. [Motion reports](review/gates/motion/) |
| Silhouette and viewer | The minimum silhouette IoU over six orientations and three poses was 0.9982 at 80% and 0.9937 at 20% (gate 0.98). Full-body SSIM for the deepest trial averaged 0.9947 / 0.9951 / 0.9952 by tier. The Fire Hydra walking flank scored 0.9274 and the underside at maximum error scored 0.9071. [Silhouettes](review/gates/silhouette.json) · [Viewer comparisons](review/gates/viewer_pixels.json) · [Viewer check](review/gates/viewer.log) |
| Coarse shadows | At Chaos Hydra scale, 8.25% of installed shadow-3 samples lay more than one world unit outside colour LOD0. The trial reached 10.12%. Reapplying the Hydra project's inward shadow adjustment to LOD1–3 produced 10.48% and zero inverted parts. That adjustment failed the baseline comparison. Both diagnostic files are retained. [Source](review/gates/shadow_before.json) · [Trial](review/gates/shadow_r20.json) · [Adjusted trial](review/gates/shadow_tucked.json) · [Adjustment GLB](work/r20_shadow_tuck.glb) |

The measurement and 15% gates settle this run. No installation, in-game trial, binding regression or shared-ledger change was performed. There are no held props or rigid attachments on these bindings.

## Replay

Run from the repository root with the archived inputs, the normal `mm7:m266` workspace lease for the Blender checks, and the shared review server on port 8912. The project already contains the rollback sources. The Blender steps in the two shell scripts use `tools/run_creature_blender.sh` with its fixed four threads. The commands below reproduce the primary trial and the evidence.

```bash
p=level_generation/creatures/mm7_m266_reduce2_codex
old=level_generation/creatures/mm7_m266_reduce_claude
slot=output/xeen_model_remake/heavyslot.sh
src="$p/work/before_rework/mm7_m266.glb"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export TMPDIR="$PWD/$p/work/tmp"
(cd "$p/work/before_rework" && sha256sum -c SHA256SUMS)
"$slot" 8 python3 level_generation/creatures/xeen_toad_reduce_claude/scripts/skin_textures.py "$src" M266 "$p/work/tiers"
"$slot" 8 python3 "$p/scripts/ladder.py"
"$slot" 8 bash "$p/scripts/checks.sh"
"$slot" 8 bash "$p/scripts/measure.sh"
"$slot" 8 python3 "$old/scripts/shrink_shadow_lods.py" "$p/work/r20.glb" "$p/work/r20_shadow_tuck.glb"
"$slot" 8 python3 level_generation/creatures/audit_mm678_20261111/lod_audit/shadow_check.py 255.9 "$p/work/r20_shadow_tuck.glb" > "$p/review/gates/shadow_tucked.json"
"$slot" 8 python3 level_generation/decorations/mm8_3d/animated/scripts/check_winding.py "$p/work/r20_shadow_tuck.glb" > "$p/review/gates/winding_tucked.log"
"$slot" 4 python3 "$p/scripts/silhouette.py"
python3 "$p/scripts/viewer.py"
"$slot" 6 python3 tools/run_creature_review.py --project "$p" check
"$slot" 6 python3 "$p/scripts/shots.py"
"$slot" 4 python3 "$p/scripts/sheets.py"
```

Suggested ledger row for the orchestrator

```text
| MM7 Hydra A/B/C | mm7_m266.glb | 13,946 | 13,946 | 6,953 / 4,106 / 2,204 | Texture-aware second pass, trial 13,654 (−2.09%), 67.1 mm Walking deviation | 0 | kept (no useful gain) | mm7_m266_reduce2_codex/ | mm7_m266_reduce2_codex/work/before_rework/mm7_m266.glb |
```
