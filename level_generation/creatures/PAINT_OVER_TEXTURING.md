# Paint-over texturing: how the Claude-built creatures got their textures

Studied 2026-12-26 from the project files, Codex logs and session transcripts of the "Opus wave" (`*_opus/`). Use it for every hand-modelled
creature, whoever does the work. Contract and stops: [opus_wave/BRIEF.md](opus_wave/BRIEF.md). UV and gutter targets:
[TEXTURE_QUALITY_PASS.md](claude_shared/TEXTURE_QUALITY_PASS.md). Repairing Astra-built models: [CLAUDE_TOUCHUP.md](opus_wave/CLAUDE_TOUCHUP.md).

## Why it looks better

**The painter is the same.** The pictures of the Claude-built models were painted by Codex `gpt-6.3-astra` too (medium effort, its image tool; the
model line of all 59 logs checked in six projects). What differs is what the painter gets and what happens to its pictures afterwards.

| | Claude workers (ten models of 25 Dec) | Astra workers (lead F's five, 26 Dec) |
|---|---|---|
| Pictures kept per character | about 38 (28 to 54) | about 5 (3 to 8) |
| Painted pixels | about 59 million | about 9 million |
| One 1254 px picture holds | one view of one part or garment | mostly four views, often of the whole body |
| Written material brief | per set: named material, hex tones, wear, "never" list | short prompts |
| After projection | grade per material: hue, brightness, contrast | grade plus computed noise on most materials |
| Body atlas used | 72 % on average | 66 % on average |

Example: the ogre's whole body stands about 575 px tall in his sheet, while the atlas has room for about 920 texels. The dragon hunter's face alone fills
a 1254 px picture, once per side.

**It is not mainly more repaint rounds.** Most sets were painted in one round. The brief lets the painter redo a picture once, so about 1.6 to 1.9
pictures were generated for each one kept (`mm8_m456`: 78 for 44, `mm7_m222`: 63 for 34, `mm6_mfp`: 54 for 28). Only single sets went back later, such as the thief's
jerkin. What is repeated often is the cheap step: 9 to 29 calls of the grade per model in the last two batches (text search in the transcripts, a rough count).

**Good pictures can still be lost in the grade.** The merchant's painted head sheet has pores and red cheeks; the finished face looked waxy. Compare the
finished model with the raw picture, not only with the sprite.

Limits of this comparison: undead in rags show fewer materials than armoured people, and the number of pictures was never tested alone. The
earlier Astra models checked (`mm6_pfem`, `mm6_gua`, `mm6_sor1`, `mm7_m342`, `mm7_m372`, `mm7_m406`) took a third route: Meshy, 20 credits for body and head, then local
fixes. `mm7_m406` is still the reference for materials, so Astra can reach this level.

## The steps

Template: `mm8_m456_opus/scripts/`. Copy into your own project, change the paths, never run it there.

1. **Detailed mesh first** (`detail.py`, `high.py`). Folds, hair grooves, mail rings, rivets and face lines are modelled. The painter follows forms; it does not invent them well.
2. **Freeze, then UVs** (`freeze.py`, `uv.py`, `uvs.sh`): `uv_atlas.py`, body 2K, head 1K as its own set. Face about 1.8 times denser, trims 1.25, linings .38.
3. **Bake part by part** (`bake.py`, `bakes.sh`): normals, occlusion and a **material number per texel**. The material map keeps gold off the steel in every later step.
4. **Plan the sets** (`sets.py`): 7 to 15 per character. Face without helmet, hair, beard, each garment without what hangs over it, hanging parts alone,
   hands alone and large, metal alone, boots, prop. Pairs stand apart in one picture. Nothing may hide anything else.
5. **Render the inputs** (`repaint_views.py`): 1254 x 1254, orthographic, front / left / back / right, plain blue-grey ground, soft light, with the baked normals and a
   flat colour per material. Skip linings and faces turned away.
6. **Write `references_repaint/CODEX_BRIEF.md`.** Best examples: `mm8_m456_opus`, `mm6_dwa1_opus`, `mm6_mfp_opus`.
   - Rules for all sets: keep outline and every fold; add nothing; neutral light, no cast shadows; paint `front` first and use it as reference for the other
     views; cover everything up to the outline; redo a picture once if its outline moved; must read at a third of the size.
   - Per set: the material by name, middle / light / dark tone as hex, structure (weave, grain, pores, single hairs), where it is worn, and what it must never look like ("not wax, not clay, not plastic").
   - The same skin text in every set that shows skin.
7. **Paint** (`codex_repaint.sh <set>`, `codex_all.sh <sets>`): one Codex call per set with its four renders plus a design picture or the sprite. The sets run side by side;
   the eleven of `mm8_m456` took about five minutes. **Open every picture before going on.**
8. **Project** (`project.py`): moves each picture onto its render (shift and scale), samples only surface that the view really sees, weights by angle, and brings the views to one tone where they overlap.
   Mail and hair come from the best view alone, eyes, nose and mouth from the front only. Read the log: outline match is normally .98 or more. Far less means the painter
   closed an opening or moved the shape: look at that picture. Add an oblique view where a visible area is seen badly.
9. **Merge** (`merge.py`): texels no view sees take the nearest colour and the grain of the same material and part.
10. **Grade** (`compose.py`, all settings in `tune.json`), always from the merged paint, never from an earlier result. Per material: target colour from the raw sprite,
    contrast, saturation, occlusion, specular, roughness, and fine relief from the paint into the normal map. Eyes are set by geometry (round iris, pupil, lid shade).
    The grade corrects hue and brightness; **missing detail means painting that set again**, not noise.
11. **Tiers**: region masks and ramps from the native palettes on the finished paint.
12. **Far levels** get their own small textures and head map, read from LOD0.
13. **Judge in the game**, every tier, beside the sprite and accepted models (`opus_wave/compare_viewer.sh <model>`). Then change `tune.json` and grade again, or repaint one set.

## Exceptions that worked

- **Regular pattern:** the sari of `mm6_mfp` has no painted view; `weave.py` lays the pattern by the cloth's own coordinates.
- **Polished metal:** the dragon hunter's painted steel was graded into random light and tier-colour patches, which the user saw as camouflage. `silver.py` lays light and sheen by form and keeps only the painted fine marks.
- **Refused picture:** the image service refused the legs of `mm6_natm`; they took colour and grain from the painted upper arms.
- **Flagged material early:** if the user rejected paint before, show one tier in the game before finishing all maps (`mm6_thf`, STOP P).

## Check before STOP B

- One view per picture, one part or garment per set, 28 pictures or more for a full figure (a plain one may need fewer: say why).
- Every material can be told apart in grey.
- Body atlas at least 68 %, head at least 65 %, fragments at most 3 % (`claude_shared/texture_quality.py`).
- Raw picture and finished model side by side: pores, weave and scratches are still there.
- Compared with accepted Claude-built models, not only with the installed one.

## Where the workflow and its records are

- Done and missing: [HUMANOID_LEDGER.md](HUMANOID_LEDGER.md), written by `astra_prompts/build_ledger.py` (change the job list, not the ledger). State and claims: [opus_wave/HANDOFF.md](opus_wave/HANDOFF.md).
- Per character: `opus_wave/lead_messages/<model>.md` (task and every review), `<model>_opus/README.md`. Lessons: `opus_wave/ASTRA_TIPS.md`, `BATCH2_NOTES.md` to `BATCH7_NOTES.md`.
- One lead with five characters, one worker each, resumed for every round. STOP A: shape, rig, clips, before the UV freeze. STOP B: painted candidate in the game, before the install.
- Sessions (config folder `.claude-pjasicek`, alias `claude2d`): first wave `fb644777`, lead A `db0c703f`, B `1d7592c7`, C `c44f860f`, D `090f77da`; with Astra workers E `e8d00729`, F `cb8accf7`.
