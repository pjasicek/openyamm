# MM8 Naga second reduction · 2026-12-02

**Kept (no useful gain).** The deepest texture-aware trial removed 86 of 11,563 body triangles (0.74%).
A 15% saving requires 1,735. Both distinct trial meshes failed the LOD0 UV audit, and the deeper one exceeded
the posed-deviation limit. The installed model is the selected result. Meshy spend was 0 credits.

The gold lower edge of the costume changes shape beneath the clasp on all three tiers. The waist outline also
becomes straighter. The face reads the same in all five close-ups, including the existing opening in the back of the hair.
The diagnostic GLBs stay under `work/`. There is no install candidate.

[Full-size comparison gallery](http://127.0.0.1:8912/level_generation/creatures/mm8_m624_reduce2_codex/review/) ·
[Interactive viewer](http://127.0.0.1:8912/level_generation/creatures/mm8_m624_reduce2_codex/review/viewer/) ·
[Naga torso](review/pairs/a_torso.jpg) · [Warrior torso](review/pairs/b_torso.jpg) · [Queen torso](review/pairs/c_torso.jpg)

## Source and treatment

The orchestrator's [rollback GLB](work/before_rework/mm8_m624.glb) matches the installed
[source](../../../assets_source/worlds/mm8/models/mm8_m624.glb) and the SHA-256 recorded inside the cooked GLB.
Both historical exports have different hashes. Checking every world's actor manifest reproduced the three
[launch bindings](work/before_rework/actors_at_launch.yml) exactly. Naga A, B and C each attach the same six
distinct sword GLBs to L1–L3 and R1–R3. The [contract check](review/gates/contract.json) records all hashes and counts.

The [first reduction](../mm8_m624_reduce_claude/README.md) measured maximum deviations of 57.4 mm on the coils,
33.8 mm at the elbows and 42.2 mm at hair tips when those regions were cut to 75%. A 60% torso cut distorted the
bust and navel. Face skin passed the geometric test at 65%, but the lips changed. The accepted first pass had
already taken 1,222 triangles out of the original 12,785.

This pass used the Xeen multi-pose half-edge reducer, UV weight 4, its source-chart guard, and a colour guard
from the actual green, violet and dark red paints. It scored collapses on 143 poses across all nine clips. Each
surviving corner uses the original position, UV, normal and skin weights. The reducer locks the free patch's
open boundaries. Faces touching the six grips and grafts, the head, neck, hair or serpent chain are exact.
The cuffs, shoulder and elbow deformation regions, and sampled gold trim are also protected. All source
positions were tested for coincident corners with differing weights.

The hands, head/hair, coils and small fittings alone leave 1,043 faces (9.02% of the body). Even removing all
of them would miss 15%. After the remaining protections, 386 faces were available. The [keep counts and ladder
log](work/ladder.json) distinguish total and additional faces per region.

| Requested fraction of the 386 free faces | Free faces left | Body LOD0 | Saved | LOD0 UV escapes | Worst posed error | Worst silhouette IoU |
|---|---:|---:|---:|---:|---:|---:|
| Installed | 386 | 11,563 | — | 0 | — | 1.0000 |
| 80% | 308 | 11,485 | 78 (0.67%) | 1 | 27.16 mm | 0.99863 |
| 50% | 300 | 11,477 | 86 (0.74%) | 1 | 37.02 mm | 0.99762 |
| 20% | 300 | 11,477 | 86 (0.74%) | 1 | 37.02 mm | 0.99762 |

The 50% and 20% requests produced byte-identical GLBs. The geometry is available as the
[80% trial](work/r80.glb) and the [deepest rejected trial](work/r20.glb).

## LOD and equipment counts

| Geometry | Installed LOD0 / 1 / 2 / 3 | Deepest rejected trial LOD0 / 1 / 2 / 3 |
|---|---|---|
| Source body colour | 11,563 / 5,778 / 2,890 / 1,444 | 11,477 / 5,778 / 2,890 / 1,444 |
| Source and cooked body shadow | 11,563 / 5,778 / 2,890 / 1,444 | 11,477 / 5,778 / 2,890 / 1,444 |
| Source body plus six swords | 13,515 / 6,754 / 3,378 / 1,685 | 13,429 / 6,754 / 3,378 / 1,685 |
| Cooked body colour | 11,831 / 6,002 / 3,109 / 1,603 | 11,745 / 6,002 / 3,109 / 1,603 |
| Cooked body plus six swords | 13,783 / 6,978 / 3,597 / 1,847 | 13,697 / 6,978 / 3,597 / 1,847 |

Each diagnostic substitutes just the LOD0 colour and matching shadow index arrays. The contract check compared
the complete remaining document and original binary buffer, including the rig, animations, attributes, maps
and all three variant mappings on every colour and shadow mesh. It ran the desktop geometry cook in memory.
The installed far chain and its inset shadows served as controls. A production far-chain rebuild and in-game
install checks were out of scope once the ladder stopped.

## Gate results

- **UV and texture.** Both trials introduced the same failing torso face, reaching 2.2 texels off the source chart.
  Its sampled gutter colour error was zero, but the hard gate requires zero escaping faces. The source's 147 LOD1
  escapes also appear in both trials. LOD2/3 have their own maps. Body atlas use was 41.0% throughout.
  Source to deepest median density was 318 to 317 px/m and p90 stretch was 1.69 to 1.70.
  [80% UV audit](review/gates/uv_r80.log) · [deepest UV audit](review/gates/uv_r20.log) · [texture measurements](review/gates/texture.log)
- **Motion and deviation.** Checked 723 poses, at 96 Hz for Attack and 48 Hz for the other eight clips.
  The two-way vertex-to-surface p99 was 0 mm for both cuts because almost every vertex survives.
  The maximum for each was at chest vertex 9068 during Cast at 0.917 s. The first pass's limits were 6.71 mm
  p99 and 33.57 mm maximum. The deepest trial exceeded the maximum by 3.45 mm. The independent 30 Hz motion
  audit covered 402 poses per mesh. Attack's deformed surface was 9.66% on both meshes.
  [Posed measurements](review/gates/posed.json) · [motion audit](review/gates/motion/)
- **Hands, weapons and floor.** All 3,152 hand vertices matched in bind position and weight. Their incident grip
  faces also survived verbatim. At the 169 sampled Attack poses, the blades cleared the body, each other
  and foreign arms. The existing R1/R2 shoulder contact had the same sampled counts on both meshes.
  Maximum wrist swing was 44.45°, maximum hand edge stretch 2.942×. Death and Dead have inherited weapon/limb
  contacts on the installed GLB, with matching counts on the trial. LOD0 floor delta was 0 mm at all 723 poses.
  The installed three-tier floor audit passed. [Grip measurement](review/gates/grip_r20.log) · [floor audit](review/gates/floor.log)
- **LODs and shadows.** All four colour levels decrease strictly. Bind heights were 2.1994 / 2.1996 /
  2.1994 / 2.1994 m on both meshes. Every clip/LOD kept its sampled floor and had zero faces exceeding the
  original 20× area-stretch threshold. LOD3 Dead sits 11.3 mm above the floor on both meshes.
  The largest share of shadow samples more than one world unit outside the drawn mesh went from 0.33% to
  0.43% (shadow 3 against colour 0). The winding tool reported zero inverted single-sided closed parts.
  An additional double-sided check found one inherited negative-volume LOD3 component and its shadow counterpart.
  LOD0 had 14 closed components, zero inverted, and 355 open edges on both meshes.
  [Source LOD measurements](work/lod_check_before.json) · [trial LOD measurements](work/lod_check_r20.json) ·
  [source shadows](review/gates/shadow_before.json) · [trial shadows](review/gates/shadow_r20.json)
- **Pictures.** Eight orthographic directions at five poses gave the silhouette scores above.
  The standard animated viewer passed all 54 tier/revision/clip switches. The gallery holds 87 matching
  pairs (174 screenshots, 1036 × 763 each) covering poses, five head angles, six individual grips, torso and coils.
  All six sword models load on their actual sockets for every shot. Full-body SSIM was at least 0.99869.
  The lowest close-up SSIM was 0.98278 on the green torso. The maximum head close-up difference was one RGB code value out of 255.
  The rear coil close-ups matched pixel for pixel outside the revision badge. Full-size inspection shows the gold trim and torso silhouette
  changing even where the full-body score is high.
  [Silhouettes](review/gates/silhouette.json) · [viewer measurements](review/gates/viewer_pixels.json) ·
  [viewer check](review/gates/viewer.log) · [six grips](review/grips.jpg) · [full poses](review/poses.jpg)

## Replay

Run from the repository root with the orchestrator's existing lease active and the standard review server on
port 8912. The Blender wrapper enforces four threads. Each heavy step below occupies one slot.

```bash
p=level_generation/creatures/mm8_m624_reduce2_codex
slot=output/xeen_model_remake/heavyslot.sh
src="$p/work/before_rework/mm8_m624.glb"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p "$p"/{work/{tiers,tmp},review/{gates,viewer,shots}}
"$slot" 8 python3 level_generation/creatures/xeen_witch_reduce_claude/scripts/skin_textures.py "$src" Body "$p/work/tiers"
"$slot" 8 python3 "$p/scripts/ladder.py"
python3 "$p/scripts/viewer.py"
"$slot" 8 bash "$p/scripts/checks.sh"
"$slot" 6 python3 -u "$p/scripts/shots.py"
"$slot" 4 python3 "$p/scripts/sheets.py"
```

Suggested ledger row for the orchestrator

| Model | Result | Installed LOD0 | Deepest trial | Reason | Credits |
|---|---|---:|---:|---|---:|
| MM8 Naga A/B/C · mm8:m624 | Kept (no useful gain) | 11,563 | 11,477 | 0.74% saving, one chart escape, 37.02 mm Cast deviation and visible costume/waist change | 0 |
