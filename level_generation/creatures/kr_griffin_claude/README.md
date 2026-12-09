# kr_griffin_claude: the Pheasant Griffin and the First Griffin (Kore lane C, line C-11)

A copy of MM7's griffin (`mm7_m258.glb`, "Griffin A", x 1.6) as Kore's own file, with Kore's pheasant skins from
`kr_shared/palette.yml`. Rows 12269 The First Griffin (D02 boss, x 2.0, 100 x 240) and, in wave 2, 12260 to 12262
(Pheasant Griffin, Hunting Griffin, Royal Pheasant Griffin; 80 x 190; C x 1.12). Clips Fly, Attack, Hit, Death only;
two wings (K-23).

## Source version

<!-- source:begin -->
Copied by `kr_shared/copy_body.py` (rerun by `scripts/build.sh`): `assets_source/worlds/mm7/models/mm7_m258.glb`, sha256 `b6a31e7c2d716c71`, 9,759,528 bytes, modified 2026-11-11T19:10:21, copied 2026-12-05T15:22:52. Rework ledger: not on the list.

Clips: Attack 1 s, Dead 1 s, Death 1.2667 s, Fly 0.9 s, Hit 0.7333 s.
Skins: m258_a, m258_b, m258_c. Nodes: 31 (`source/source_version.json`).
<!-- source:end -->

## Build (2026-12-05, stage 1: skins and the boss death, no credits)

`scripts/build.sh` (re-runnable): copy; `add_region.py` splits the head and upper neck out of channel 0 by place
(channel 3, `scripts/head_region.json`); `reskin.py` maps plumage = 1+2 (flight feathers, lion body), breast = 0,
head = 3: skins `kr_griffin_a` (pheasant russet, teal breast, white head), `_b` (darker, tan head), `_c` (gold, peacock
green, red head), `kr_first_griffin` (russet leaf, bright teal, gold head). The First Griffin dies by its own
`Death_Boss` (`kr_shared/boss_death.py`, new: it rears its neck and rolls for 0.5 s, then the family's fall in 0.9 s;
1.4 s, on the floor) and holds `Dead_Boss`. Winding 0. Binding from MM7 "Griffin A" x 1.6.

Still to do on this file: the rigid tail fan and crest (a Codex master each, Smart Topology, a paint; attachments on
the tail and head bones), about 30 credits.

## Checks (2026-12-05)

Installed into `output/kore/root` (`tools/install_model.py --world kore --root output/kore/root --cooker
output/kore/bin/openyamm_model_texture_cook`); stand-ins regenerated; `build.py`; actor validation 174 descriptors on
34 models, 0 refused (`output/kore/C/validate_actors_s4_1.log`). Winding 0. Floor audit (`kr_shared/floor_audit.py`):
every binding ok. Viewer (`kr_shared/review_viewer.py`, `tools/run_creature_review.py check`): every skin and clip
loads, no console error. The rig and clips are the source's (detached parts as the source's). Left: the in-game
sheet (`kr_shared/lineup.py`).

## Stage 2: the tail plume and the crest (2026-12-05 stint 7, 30 credits with stint 4's Smart Topology)

Two rigid parts (C.md 6.3 step 4) by Kore's part route: `scripts/part_layout.py` (kr_shared/part_layout.py: the Smart
Topology turned into its masters' frame, base toward +Z, laid out by rigid_layout), `scripts/parts.py compose|export
<tail|crest>` (kr_shared/compose_paint.py into `textures_<part>/`, kr_shared/part_export.py into the bone's space).

| Part | Mesh | Layout (gate) | Paint | Placement |
| --- | --- | --- | --- | --- |
| `export/kr_griffin_tail.glb` | `kr_griffin_tail_st_v1`, 1,249 triangles, nine barred feathers | tail_v1: atlas 74.1 %, spread 1.02, stretch p90 1.05; fragments 12.6 % (the nine thin closed feathers: a mesh property, as TEXTURE_QUALITY_PASS.md says of loose teeth and fins; accepted) | `kr_griffin_tail_retex_v1` (10) | on Tail5, along Tail4 -> Tail5, 1.0 long, so the plume runs on past MM7's spear tuft |
| `export/kr_griffin_crest.glb` | `kr_griffin_crest_st_v1`, 1,052 triangles, seven feathers | crest_v1 PASS: atlas 75.5 %, spread 1.07, fragments 1.0 %, stretch p90 1.11 | `kr_griffin_crest_retex_v1` (10) | on Head, its base at the crown's back (0, 1.86, 0.60), sweeping back and up, 0.5 long |

Skins: palette families `griffin_tail` and `griffin_crest` carry the body's skin names (`carrier: griffins`), so each
tier's parts follow its body (an attachment without `skin:` takes the carrier's). Winding 0 on both. `scripts/build.sh`
binds both as `attachments` once they are exported; installed with lane E's cooker; `build.py`; actor validation 174
descriptors on 38 models, 0 refused. In game (`kr_shared/lineup.py run griffin`, kr_p1):
`output/kore/review/C/lineup_griffin.png`: the four tiers fly, attack, die with the red crest and the barred plume.
- **C-11 done** (stint 7); lease released. Left for a later pass: a close look at the plume against MM7's spear tuft at fighting distance.
