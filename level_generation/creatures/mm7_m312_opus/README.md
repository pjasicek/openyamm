# MM7 dwarf woman (`mm7_m312_opus`), Opus wave

Contract: `../opus_wave/BRIEF.md`. Prompt: `../astra_prompts/mm7/B03_mm7_m312.md`. Modelled by Claude from scripts, base MPFB (CC0). State and next steps: `HANDOFF.md`.

| Step | State |
|---|---|
| Look: sprites, masters, installed model in the game | done, `review/inputs/`, `review/ingame/before_*` |
| Model, rig, clips up to STOP A | second round (lead's eight points + `opus_wave/ASTRA_TIPS.md`), pictures and gate outputs in `review/stop_a/`; approved. Short list after it (eyes, frill, neck, attack contacts, run floor) done |
| UVs | frozen, `work/frozen/` with the mesh |
| Bake | done; inward normals repaired by `fix_normal.py` (raw maps kept as `work/<set>_normal_raw.png`) |
| Paint | 40 Codex pictures (`references_repaint/`), 0 Meshy credits; maps, nine palettes, LODs, export done |
| Candidate in the game | done, `review/ingame/cand_*`, `review/stop_b/`; approved, short list done (brows, neck frill, far apron and pocket) |
| Installed | **2026-12-23**, nine mm7 rows and nine Rise of Baa rows; old and new side by side in `review/installed_old_new.png`; waits for the user's verdict |

## Far levels and shadows reduced, 2026-12-23 (installed, accepted by the lead)
- Triangles: LOD0 11,843 kept byte for byte; LOD1 6,484 -> **4,999**, LOD2 2,998 -> **2,533**, LOD3 1,791 -> **1,505**; shadows 11,843 / 6,484 / 2,998 / 1,791 -> **3,700 / 2,516 / 1,481 / 866** (18,173 -> 5,492 vertices, doubles joined). Older numbers further down are from before.
- Installed: `export/mm7_m312.glb` (sha256 5b352b74...); no `actors.yml` change. **Way back:** `bash ../mm7_m246_opus/scripts/reduce/install_any.sh mm7_m312_opus back mm7_m312` installs the source of `work/reduce/before/` (`SHA256SUMS`; cooked file and textures in its `assets_dev/`).
- **Rebuilding with the project's own scripts (`build.sh`, `lods.sh`) brings the heavier levels back.** The recipe is `work/reduce/r3.sh` to `r8.sh` and, run together with the goblin woman, `../mm7_m442_opus/work/reduce/r9.sh` to `r12.sh`: LOD1 from LOD0's own vertices over all poses (`work/reduce/near2.npz`, 5,000), LOD2 and LOD3 by `scripts/reduce/far.sh` with `work/reduce/h/plan.json` and `i/plan.json`, lining twins where light came through (`leaks.py 2:.35 3:.45`), then `last.sh`. Tools: `../mm7_m246_opus/scripts/reduce/` with `REDUCE_PROJECT` set to this folder.
- Measured on the game's pictures against the level above (new, and the limit of 10 % over the old): LOD1 4.01 (4.03), LOD2 12.29 (12.98), LOD3 11.01 (11.66). LOD1 with 4,800, LOD2 with 2,250 and LOD3 with 1,182 went over.
- LOD0 stays: 1.5 % of its triangles can go within 1 mm, 4.2 % within 2 mm.
- Sheets old | new: `work/reduce/film/p_f/LOD1.png` to `LOD3.png`, `p_c/overview.png`; the installed file on the Rise of Baa women, running up and striking: `work/reduce/film/after_install.png`.

## What binds

- 9 looks = one body, two dyed regions: R dress (bodice, skirt, sleeve stripes, apron flowers), G hair. No outfit differs in shape.
- User's words so far: 2026-10-20 "OK reduce tris count now", ankle twist and head zigzag in the walk had to go. Nothing else recorded.
- Installed: scale 73.21 for a 1.7266 m model with bun; keep that height so the scale stays.
- Masters are used as they are; the sprite's head is about 1.27 times bigger against the body than theirs, the model lies between.
- Clean straight apron hem instead of the sprite's rags (task). Flowers of the master stay, in the dress colour.

## Clips (donors)

Stand, walk, run, wince, 3 fidgets, talk, die: the MM9 dwarf peasant woman (her change from her own bind on the trunk, her bone directions on arms and legs; the
pelvis takes half of the spine's bend, nearly all of it in the fall). Attack: the sprite takes the scissors from the pocket on her left hip, raises them over her head
and stabs down with the blade out of the bottom of the fist, left arm swinging back. The donor's own attack is an empty-handed swing from below, so trunk, head and
left arm come from an overhead chop with a step by a LoMM dwarf; feet are planted by IK, the right arm follows a grip path (pocket, overhead, stab, pocket).
1.60 s, blow at 0.80 s. Which library clip plays which role: `work/sources.json` (git-ignored, only on this PC; role -> source clip, `Rest` sets the joint axes). `clips.py`, `attack.py`, `mot.py`,
`rig.py` and `prof.py` read it and do not run without it. `work/donor_names.txt` holds the longer story.

## Scripts, in order

`scripts/run2.sh`: `fit.py` (skin under the clothes), `parts.py` (clothes), `extras.py` (hair, hands, shoes), `low.py` (LOD0), `see.py` (openings at rest).
Then `rig.py` -> `work/rig.npz` (102 joints), `run3.sh [clips]`: `clips.py` (one process per clip), pictures, `gate.py` (every frame, mesh against mesh),
`see_clips.py`. `stopa.py`: the STOP A sheets. `mot.py`: retarget, skirt (12 chains, Verlet, legs as capsules, tested on 816 surface samples), arms pushed off
the dress, ringlets, floor. Face: `face_fit.py` -> `body.py`.

Learned: never fork after the BVH (OpenMP) has run, start one process per clip. Test cloth against legs on the surface between the chains, not at the chain
nodes. The lining of a strip that turns from lying to standing follows the strip's own normal. A soft IK reach limit moves an arm that should stay.

Paint to game: `views.sh`, `codex_repaint.sh`, `project.py`, `fix_normal.py`, then `build.sh [merge|compose]` (merge, compose, export, variants, tier textures),
`lods.sh` (`build_far.py`, `transfer_far.py`), `gates_glb.sh <glb>`, `candidate.sh` (cooks the GLB with both new bindings), `shoot.sh <run> [views]`, `shots.py`, `stopb.sh`.
`plug.py` and `work/lace_lift.npy` add to the frozen mesh at export only: cups behind the armholes (24 triangles), front lacing 1.2 mm off the cloth.

Learned while painting:
- Side pictures draw the brow higher than the front picture; blended, she had two outer brows. The brow comes from the front picture alone (`merge.py`), and dark hair colours dye it only to 62 %.
- Highlights of a colour ramp are held back as a whole colour; clipping per channel turned gold green.
- The run's feet are authored at one ground speed (`clips.py` `steps()`); the donor's speed varied between 1 and 3 and the gait gate refused it.
- Far LODs: a budget threshold must compare the ratio, not the count (LOD2 had LOD3's budgets). Leave hidden faces out before the collapse, move cloth under other cloth inwards,
  and turn spiral curls into plain tubes; collapsed spirals become shards.
- Plain peasants run away in a fight. To see the attack play with the Rise of Baa layer (`shoot.sh <run> baa`): its infected women strike.

## After STOP B

- Neck frill: at the back and shoulders it has the weights of the bodice point it sits on (`rig.py`), its foot goes up to 2.2 mm deeper (`foot_sink.py`, in `work/lace_lift.npy`); in front it follows the skin.
- Brows: painted hairs at the skin's hue, a little darker, dyed to .42 (`tune.json`).
- Install tools: `backup.py`, `install.sh`, `bind_live.py [restore]`, `validate.sh`, `shared_docs.py`, `old_new.py`; `retry.sh <run> <views>` repeats `shoot.sh`, views `old*` = installed files, `before*` = the backup.
- Console tours at 3 FPS failed at `text` steps ("requires active SDL text input", cause not found); `ingame.py` uses the tour's `console:` step.

## LOD fix, 2026-12-23

- The frozen frames (`froz.py`: one clip frame written into Standing, filmed per forced LOD) showed no torn skirt, but a dark ragged hem at LOD1 (the hem had taken the lining's normals), and at LOD2/3 skirt through the
  waistband and a see-through gap beside the apron. LOD0, clips and textures of LOD0 are byte-identical to the first install.
- LOD1 (`layers1.py`): skirt, lining, apron, waistband and pocket are LOD0's own triangles. LOD2/3 (`build_far.py`, `CLOTH`): cloth and sleeves reduced over the poses of all clips (`posed.py`), linings are the
  reduced cloth turned round. `transfer_far.py` gives each triangle the part its three corners share.
- `dash.py <glb>` measures it against LOD0; set `UNTUCKED=work/lod/untucked.glb`, else coarse triangles get the label of the cloth below them. With cloth that fits, `tuck_far.py` needs 6 to 10 mm instead of 34.
- Do not drop the hidden upper row of the waistband before the reduction: its edge turns into a zigzag.

## Eyes at the far LODs and the walk, 2026-12-23 (installed)
- **Blank eyes at LOD3, all nine looks; washed out at LOD2.** The shared unwrap gives texels by surface: both eyes together had 33 texels of the 128 px head map at LOD3 (264 of 256 px at LOD2), so iris and pupil averaged to pale grey. `unwrap_far.py` lays the eyeballs out three times larger and gives LOD3's head 256 px: 1,724 and 1,834 texels. `tuck_far.py` moves the eyeball behind the lids 4 mm inwards, it came through the coarse lower lid as a white sliver.
- **Wobbling head in the walk.** The donor's trunk stands still sideways and only the head joint tilts, 11 degrees. `sway()` in `clips.py`: pelvis 2.4 % over the standing foot, 1 degree of hip drop, upright trunk, even rise, a third of the tilt; ankles stay on their old places, legs solved again. The skirt's foot margin for the walk is 20 mm (`mot.py`), else the trailing heel pressed 27 mm into it; the installed walk had 11 mm, now no contact.
- **Red streak and dark spot at the LOD2 mouth, like blood.** Triangles of 2 to 20 texels took lip red into the chin, LOD0's crease normals at the lips made light and dark spikes, and the dark plate behind the lips came through the coarse lower lip. `mouth_far.py`: those texels painted from LOD0's front view, normals smoothed over 2 mm with a flat normal map there, the plate 6 mm inwards.
- `put_clip.py` writes one clip into a finished GLB, so a clip change needs no new LODs.

## Second round of STOP A, what changed and why

- Face: `sculpt.json` + `marks.py`. The brow goes BACK over the inner eye; pushing the socket forward makes an overhang and she looks angry. The reduction keeps
  the loops of lid margin, lid crease, lip borders and closing line (`low.py`, `loop_`). The game mesh carries the sculpture's normals (`rig.npz` `n`).
- Hair: `hairform()` is one closed form from the brow over the ear into the bun. Curls: `rls()`, left pair shorter and looser than the right.
- Armhole: the border lies on a ball about the shoulder joint, the top puff is the same ball, so it fills the hole in every pose. The hem shares its knots with
  the border's 12 points (`HP`), else slivers of sleeve show between bodice and hem.
- Skirt lining has a row at z = .20: a single long quad stuck out through the bent skirt in the death.
- Gaits: `stretch()` in `clips.py` lengthens the donor's steps (walk 1.36, run 1.45) because MM9's pace is too slow for the game's speeds.
- Scissors: rigid in the hand from frame 9 (fist closed) to 39 (opens); in the pocket they lean to where the fist arrives (`attack.py`).
- Skin weights: neck and trunk used to meet in a jump under the chin (11 times stretch); now `trunk(v, True)`: the chest and the skin beside the frill stay with
  the trunk, else a head turn drags the chest through the frill (`look_check`).

Measured at STOP A (the frozen mesh now has 11,819 triangles, 6,553 vertices; newest numbers in `HANDOFF.md`): LOD0 11,835 triangles, 6,612 vertices, 102 joints. See-through 710 of 6.33 million rays, no cluster. Sleeve presses up to 41 mm into the bodice at the
pocket reach. Longest edges at the raised arm 2.5 (bodice, frame 36), 2.2 (sleeve). Scissors stay 105 mm or more from the hair.

Gates: `scripts/run3.sh` (own, every frame), `scripts/gates.sh` (check_glb, gait_gate, look_check, see_through on `work/clay.glb`), `scripts/stretch.py`
(longest edges, scissors to hair). Pictures: `stopa.sh`, `stopa2.py`.

## For the lead: regression case

LOD triangles: 11,843 / 6,484 / 2,998 / 1,791 (the far two from `build_far.py`, `transfer_far.py` and `tuck_far.py`). Model node names: skeleton root `B_Pelvis`, `B_Head`, look nodes `B_Neck` / `B_Head`; scissors are part of the body on node `Scissors` (no attachment).
Clips (s): Standing 2.23, Walking 0.67, Jog 0.47, Hit 1.03, Death 1.37, Dead 0.03, Fidget 2.03, Fidget2 2.03, Fidget3 4.03, Talk 2.03, Attack 1.60 (blow 0.80).
The run clip keeps the installed name `Jog`, so the nine Rise of Baa rows (`BaaInfected01-03`, attack_melee: Jog, impact 0.29) still find it.

Installed binding of the nine rows in `worlds/mm7/models/actors.yml` (accepted by gait_gate): `run: Jog`, `stride_length: 1.0`, `run_stride_length: 1.40`,
`attack_melee: Attack`, `attack_ranged: Attack`, `events: attack_melee / attack_ranged: impact: 0.80`; comment of the block: "scissors in the apron pocket are drawn for
the attack" instead of "no weapon, no attack". Nine rows in `engine/layers/rise_of_baa/actors.yml`: the same strides and the same Attack, impact 0.80 (lead's decision).
Look: `min_pitch_degrees: -20` is the downward limit. Changed lines: `HANDOFF.md`, Binding.
Native action: the descriptors use the walk sprite (`m313w`, 16 ticks = 1.0 s, no contact frame), so the wind-up of 0.80 s plays in 1.0 s, ratio 0.80.
Cast stays Standing. Both sets were written on 2026-12-23 by `scripts/bind_live.py` through `../opus_wave/shared.sh`.
