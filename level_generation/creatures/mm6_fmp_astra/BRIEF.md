# Astra brief: the MM6 peasant woman with apron (fmp), built in Blender

You are **Astra**, the 3D artist and technical artist of this project. You build a game-ready, rigged, animated and textured 3D
model of MM6's second village woman (`PeasantF2 A/B/C`, monsters 598–600) for OpenYAMM, a Might and Magic 6–8 engine that draws
skinned glTF actors. The lead (Claude) reviews your work between stages. User request (2026-12-18): rebuild her the way the
New Sorpigal peasant woman (`mm6_pfem_astra/`) and the guard (`mm6_gua_astra/`) were made. She stands in the same towns as
those two and the male peasant (`mm6_pman_astra/`): same skin tone range, hair quality, hand quality and scale, but she is
**another person** than the finished woman: her own face, dark hair, a cap instead of a band, a ponytail instead of a braid.

Your folder: `level_generation/creatures/mm6_fmp_astra/` (call it `<P>`). Write only inside it.

## Read first

1. `AGENTS.md`: **heavy jobs through `tools/heavy.sh`**, never kill a process you did not start, every helper you start (Chrome, server,
   Blender) ends on every exit path, no commits, no edits outside `<P>`. Another Astra session may still be finishing
   `mm6_pman_astra/`: read there, never write there.
2. **The template projects**, with `BRIEF.md`, `NOTES.md`, `lead_briefs/`, `scripts/`, `review/STAGE*_REPORT.md`:
   `mm6_pfem_astra/` (closest: bare face, hair shell, dress, long skirt, civilian clips), `mm6_pman_astra/` (later and
   better scripts for head pairs, shoulders, neck trials, look samples), `mm6_gua_astra/` (stage 4 and game brightness). Copy scripts
   into `<P>/scripts/` and adapt them. Their lead reviews list the faults found there: do not repeat them. The gates and "How to work"
   of `mm6_gua_astra/BRIEF.md` apply unless this brief says otherwise.
3. `level_generation/creatures/CLAUDE_ASTRA_BLENDER_ROUTE.md`, `CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (gates G1–G7, arm and hand gate),
   `CLAUDE_CREATURE_TEXTURES.md`, `claude_shared/TEXTURE_QUALITY_PASS.md` §0.
4. **Her history** (reuse no mesh): `mm6_fmp_codex/README.md`, `mm6_fmp_reduce_claude/README.md`, `gait_rollout_20261031/h04/README.md`.
   Binding user decisions: **no attack**: no `Attack` clip, no rolling pin, no weapon, no hand socket; ordinary relaxed hands.
   The forward kneeling fall was accepted.

**What is wrong with the installed one** (`<P>/review/ingame/before/`, `before_fight/`): flat mask of a face; arms held off the body like a
doll's with flat spread hands; narrow sloping shoulders; a blouse so pale that chest and arms read as bare skin; flat cap like a
disc; a **blue fringe down the apron edge and tie in the ochre and lavender tiers**; a stiff bell of a skirt with the apron painted to it.

## Inputs

- **HD masters (design authority)**, `<P>/references_hd/`, transparent, alpha = silhouette: body A-pose `00_three_quarter`, `01_front`,
  `02_back`, `03_left` (camera on HER left, she faces image-left), `04_right` (faces image-right); head 1254² `06_head_front`,
  `07_head_three_quarter`, `08_head_left`, `09_head_back`, `10_head_right`; `10b_head_right_turned` (surface detail only, not a
  profile); `05_hero_native_pose` (her stance in the
  game: **pose only**; garment lengths and widths, the apron's too, come from 01–04). In the older project the names left and right were swapped; here they are right.
- **Original sprites (identity authority):** `mm6_fmp/native/` (`fmpsta*` standing front … back, `fmpwal*` walk, `fmpwin*` hit, `fmpfid*`
  fidget, `fmpdyi*` fall) and `mm6_fmp/native_variants/*_789|790|791.png`: tiers A pale lavender-white, B periwinkle blue, C ochre-orange
  (palettes `assets_dev/worlds/mm6/textures/pal789.act` …; confirm the ids per the playbook).
- **Clips** to audition (G1) on their own rigs and on a proxy of your body: the installed clips in
  `assets_source/worlds/mm6/models/mm6_fmp.glb` (read only), `anim_library/humanoid_set/` (`Relax`), Mixamo through
  `claude_shared/anim_library/build_anim_index.py find`, and MM9's `mm9_peasantf8_claude/source/mm9_lib/pfemale.glb`.

## The character

A sturdy working woman of about 30 to 35, a little fuller and older than the finished peasant woman. **1.6497 m** from floor to the top of
the cap, which is today's scale (249 px × 0.699997 = 174.299 game units, 105.6564 units/m). Head size in game units within 3 % of pfem's.

- **Face:** masters 06–08, 10: broad oval, full cheeks, dark brown eyes, straight nose with a level tip, full calm mouth, rounded chin, a
  clear jaw from ear to chin with the neck starting inside it. Friendly-neutral: no frown, no glare, no smirk, level brows.
  Round irises (≥ 16 segments) partly under the upper lid, lids with thickness, ears with helix, concha and lobe. One closed skin from
  face down the neck into the collar. Laid beside pfem's clay she must be clearly a different woman.
- **Hair:** near-black brown, parted, swept back over the top half of the ears and gathered low at the nape by a plain dark tie into
  a **short ponytail** that ends about at the collar. One smooth closed shell with broad rounded ridges flowing to the tie; it grows
  from the skin at temples and nape (no step, no helmet edge, no shaved temple); no shards, no cards and **no loose strands in front
  of the ears** (the user had them removed from pfem, even though the masters show them).
- **Cap:** a soft flat-topped cloth cap (tier colour): a band about 4 cm high dipping to a small point over the forehead, then a slightly
  wider, softly creased crown. Thickness at its lower edge; seated on the hair all round, no gap, no floating disc; visible hair
  volume under it. No hidden hair or skull faces under it beyond a thin margin.
- **Blouse:** ochre-tan linen, stand collar that hugs the neck, long sleeves full at the upper arm and easing to a buttoned cuff at the wrist,
  a few soft diagonal folds at elbow and armpit. Natural round shoulders.
- **Dress:** coarse dark-brown wool. Sleeveless bodice with two broad straps and a square neck front and back, following a full bust and
  waist without a shelf; ankle-length skirt gathered at the waist, A-line, with uneven broad folds and a slightly wavy hem with thickness.
- **Apron (tier colour), a layer of its own:** waist tie all round with a seam lap at her right front, a small bow with two short tails at the
  back, and a flat front panel from the tie to a little below the knee, about 40 % of the skirt's front width at its lower edge. Real cloth
  with closed edges about 4 mm thick, lying 5–15 mm in front of the skirt and following its big folds loosely, its lower corners free.
- **Hands:** natural woman's hands, five separate fingers, relaxed curl, palm pads, nails. **Shoes:** plain brown leather, low heel, thin
  sole, as the masters show. Legs only as far up as the hem can ever show them.

## Engine contract (keep it, so the install is close to a drop-in)

- `export/mm6_fmp_astra.glb`: skinned body mesh node named **`PeasantF2`** (plus head material set), metres, facing −Y in Blender, feet on
  z = 0, rest = bind, 30 fps from t = 0, three LODs plus shadow LODs.
- Clips, exact names: `Standing` (loop), `Walking` (loop, in place), `Jog` (loop, in place: running and fleeing; peasants flee often),
  `Fidget`, `Hit` (≤ 0.75 s), `Death`, `Dead` (holds Death's last pose). One-shots start from and return to Standing frame 0. The installed
  `Run` is bound to nothing: leave it out. Today's lengths are pinned in the case `mm6_fmp_actor_model_fleeing_peasant_tiers`; take the best
  clips, report the new lengths, and the lead updates the case.
- Variants `fmp_a`, `fmp_b`, `fmp_c` through `KHR_materials_variants` on every primitive: one shared texture set + region mask + ramps from the
  native tier pixels. Cap, apron, tie, bow and their edges and insides change; nothing else does.
- Joint names: keep `B_Pelvis`, `B_Spine`, `B_Spine1`, `B_Spine2`, `B_Neck`, `B_Head` if you use that hierarchy; report the upper-body root and look nodes.
- LOD0 ≤ 12,000 triangles (a ceiling), ≤ 110 bones, ≤ 4 influences. Body 2K colour + 1K normal/ORM + 1K mask; head set 1K.
- **No install** unless a lead review names it: never write to `assets_dev/` or `assets_source/`, never edit `actors.yml` or engine code.

## Stages (stop after each, with `review/STAGE<n>_REPORT.md`; the lead reviews before you go on)

**1. Model** (no rig, no textures). Body IoU ≥ 0.90 per view against 01–04; head IoU ≥ 0.93 on 06/07/08/10 (mask out the loose temple
strands); ≥ 30 landmarks per head view within 2.5 % of head height; feature-line overlays (brows, lids, lips, ears, jaw, hairline, cap edge);
finger-separation test and finger ratios; closed shells; dihedral ≤ 35° on hair and smooth cloth; triangles by part;
non-manifold / zero-area / hidden-face counts. Also:
- **Likeness sheet** `review/head_pairs.png`: 06, 07, 08, 09, 10, your clay beside the desaturated master at the same size. Ask whether it is
  the same woman before you report; passing numbers have never been enough.
- **Shoulder trial** (temporary armature): arms lowered to hanging, and raised 60° forward; front, back and side. Round deltoid, no shelf, no
  pad, no hollow before the armpit, the sleeve clear of the skirt.
- **Neck trial:** head turned 60° and pitched ±35°: no gap, no collar cut, ponytail clear of collar and back.
- **Layer trial:** apron pushed by one thigh lifted 30°: it must stay in front of the skirt. This checks that the topology of both layers matches
  well enough to move together (aligned rows and columns under the apron).
- Clay renders: body five views, head five views, both hands (back, palm, side), master overlays at 50 %, cap from above, apron edge and bow
  close-ups, and one line-up with the LOD0 of pfem, the guard and the male peasant at true relative scale.

**2. Rig and clips.** Three bones per finger, forearm twist, skirt chains all round (≥ 8 × 3 joints), **the apron's own chains** (left, middle, right
× ≥ 3 joints) and short chains for the bow tails and the ponytail.
- **Skirt and apron move as two layers:** the apron follows the legs through the skirt, then lags and swings a little on its own, mostly at its
  free lower corners. It never cuts into the skirt, never floats more than about 4 cm off it in Standing and Walking, never looks glued on.
  Gate: signed apron-to-skirt distance > 0 at every apron vertex at every half frame of every clip; report the spread of the gap and the
  relative motion of the lower corners in Walking and Jog (it must be visible: at least 1.5 cm).
- **Standing** as `05` and the sprite: weight honest, shoulders level and relaxed, arms hanging close to the body with soft elbows, hands
  with a natural curl just clear of the skirt, ankles 0.15–0.25 m apart. Not pfem's clasped hands, and not her idle: two women side by side
  must not move in step. **Fidget** small and civilian. **Walking** purposeful with calm arm swing. **Jog** hurried, no sprinting athlete.
  **Hit** like `fmpwin*`: a short recoil with a half turn. **Death** like `fmpdyi*`: doubles over, kneels, falls forward; **Dead** lies face down or on
  her side with head turned, one arm bent, and reads as a body: skirt and apron laid down, no lining, no cut legs, nothing under the floor.
- Gates as the male peasant's stage 2: arm and hand gate, every clip at half frames with zero penetrations of hands, legs, arms, hair and garments,
  shoulders level within 1 cm in Standing, floor ±2 cm, the engine's head-look samples (60° / 35°) in every clip, Death and Dead from nine
  eye-level views at 3, 4 and 5 m, `claude_shared/postprocess/gait_gate.py --candidate` if it can run. Strips of every clip, front and
  side (Standing, Walking, Fidget and Jog also from behind), a turntable, and Standing beside the other three.

**3. UVs and textures.** Clay close-up of the head before the freeze. `uv_atlas.unwrap` (head set separate and denser), `texture_quality.py`
(atlas ≥ 65 %, stretch p90 ≤ 1.5, fragments ≤ 3 %). Claim with `tools/creature_workspace.py claim --project <P> --identity mm6:fmp_astra --owner
astra --state creature_3d_progress.json --budget 60`; body and head retexture at 4K on the frozen UVs through `tools/run_creature_meshy.sh` (body: 01,
03, 02, 04; head: 06, 08, 09, 10), one draw each, 60 credits at most, release at the end, stop on HTTP 402. Known traps:
- no painted frown, furrow, freckle or dirt; no painted temple strands; no seam where head and body sets meet; hands the same skin as the face;
- hair near-black brown with visible strands and soft highlights, not a black hole;
- blouse clearly **ochre-tan cloth**, warmer and darker than skin, so that it never reads as bare arms; weave, collar seam and cuffs visible;
- dress wool dark brown with a fine tweed that does not shimmer; no white flecks, no light bands, no shine;
- the region mask covers the whole cap, apron, tie, bow, their edges and insides: **no blue left in A or C**, no tier colour on the dress.

**4. Runtime GLB and review.** Export, LODs (`lod_repair_claude` chain), variants, floor audit, parity with the master, gait gate, viewer checked with
`claude_shared/check_viewer.mjs`, a proposed `actors.yml` binding in the report. LOD2/LOD3 use area-averaged colour, normal and ORM, mean per region within
3 % of LOD0, the cap, apron and ponytail still readable. **Brightness under the game's light** decides, not your renders. The installed model at the
camera of `before/01-close.png` (1600×900 px crops x0,y0,x1,y1; mean Rec.709 luma, 0–255):

| Tier | Apron crop | luma | Bodice crop | luma | Sleeve crop | luma |
|---|---|---:|---|---:|---|---:|
| A | 1260,630,1315,770 | 127 | 1235,545,1290,585 | 83 | 1190,570,1210,630 | 161 (too pale) |
| B | 775,615,825,690 | 139 | 778,545,830,585 | 78 | 738,560,755,620 | 150 (too pale) |
| C | 285,640,340,760 | 98 | 312,530,365,570 | 70 | 280,560,300,620 | 125 (too pale) |

Aim: bodice as now ±10 %; sleeves about 105–120 and clearly ochre; apron A about 145 and almost white with a lavender shade, B as now, C about 110
and a clear ochre-orange as in the sprite, where today it is brown. The lead measures again in the game.

## How to work

As in `mm6_gua_astra/BRIEF.md` ("How to work"): Blender 5.3.1 `/snap/bin/blender` headless through `tools/heavy.sh 16`, everything from scripts in
`<P>/scripts/`, `rebuild.sh` replays the chain, causes fixed and replayed, never a hand-patched export. Look at every review picture yourself at full
size, beside the master, before you call a step done. Keep reports short: what you did, gate numbers, pictures, open problems.
