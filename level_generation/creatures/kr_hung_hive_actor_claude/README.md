# kr_hung_hive_actor_claude: the Hung Hive (Kore lane C, line C-03)

Row 12560, `KR Hung Hive` (70 x 160, `fly: Y`, `anchored`, KoreTag shield, 60 hit points): a hive hanging 512 over the
ground from a bough; proof P12 on `kr_p1.odm` (patch A), eight in the Blossom Orchards in wave 2. **Kore's first
prop-actor**: the template for C-20 (decanting bank), C-36 (mould carpet), C-41 (sensor post), C-42 (hung seed pod)
and C-43 (seed pod). Its static mesh, at rest and fallen, is what lane P needs for D05's four hive decorations.

## Look

No bestiary painting shows it; it is a small cousin of the Apiary's comb spires (`f04_apiary`, `source/concept_crop.png`):
an amber honeycomb lantern held by six bone-white ceramic ribs under a mossy ceramic cap, a ceramic finial at its tip,
hanging on a verdigris stalk with a ring. Masters: Codex paint-overs of the clay views (`references_hd/`,
silhouettes 96.9 to 98.8 % on their guides).

## The body (`scripts/build_hive.py hive_v1`, kr_shared/rigid.py)

1.6 m tall, 0.47 m in radius (binding scale 100: 160 x 47 inside the row's 160 x 70); 1,462 triangles. Origin at the
bottom tip (the actor's position, 512 over the ground). Bones: `Root` -> `Stalk` (stays on the bough) and `Hive`
(pivot at the hang point, 1.5 m: it sways from there) -> `Half_L`, `Half_R` (the comb, ribs, cap and finial split
along x = 0, closed by flat honey faces) and `Tag`.

`Socket_Tag` (child of `Tag`) sits 1.92 m under the tip with a node scale of 0.01: lane P's `kr_fault_tag_hung.glb`
is built in game units (192 tall: a 64 cord over a 128 plate, origin at its bottom) and an attachment takes the
actor's binding scale (100), so the tag keeps its own size, the cord meets the tip and the plate hangs 64 under it.

Clips (24 fps, no floor rules while hanging): Standing 3.0 s (slow sway and twist), Hit 0.5 s, Death 1.0 s (the tag
goes out at 0.1 s; the hive drops 5.12 m = 512 units with gravity and lands at 0.55 s, tips onto its side and splits
open like a pod; it rests on the ground 5.12 m under its origin from 0.56 s), Dead 1.0 s. The engine keeps an
`anchored` row where it was placed in death, so the fall is the clip's: **the fall assumes the baseline's hang height
of 512**; a hive hung higher or lower would land in the air or in the ground (lane W's `outdoor.yml`: all eight at
512).

## Texture

Layout `layout_v1` failed the fragment bar (3.9 %); `layout_v2` (merge_below 24): PASS, atlas 77.9 %, spread 1.18,
27 islands, 0.0 % fragments, stretch p90 1.12. **Paid, never re-run**: `kr_hung_hive_retex_v1` (10 credits, meshy-7
4K PBR on layout_v2). Compose (`scripts/compose.py layout_v2 kr_hung_hive_retex_v1`): comb 75 % (the amber cells and
the honey split faces), housing 25 % (bone ceramic); the stalk stays outside the mask. Skin `kr_hung_hive`
(`palette.yml` `hung`: honey comb, bone housing). The comb glows amber through `claude_shared/emission.py` (its
brighter cells, strength 0.9, pulse 8 % over 3 s).

## Binding (`scripts/write_binding.py`)

`KR Hung Hive`: scale 100, skin `kr_hung_hive`, clips standing/walking/fidget Standing, hit Hit, dying Death, dead
Dead, attachment `worlds/kore/models/kr_fault_tag_hung.glb` on `Socket_Tag`. No animation block (no attack, no cast).

## Checks (C.md section 7), 2026-12-05 stint 2

- **Floor** (`kr_shared/floor_audit.py`, its hanging rule: living clips keep the hang point, the death never goes
  under the ground 512 below, the corpse rests on it): passes; living lowest +0.0, corpse 0.0 from the ground.
- **Detached parts** (`claude_shared/detached_parts_audit.py`): two findings, both the designed break, **accepted**:
  the `Stalk` (ring and stem, parts 7 and 10) stays on the bough while the hive drops away in Death from 0.13 s (worst
  gap 6.1 m once it lies on the ground); nothing else parts (the split halves stay rooted on each other, 5.8 mm at
  the shallowest). Report `output/kore/C/audits/kr_hung_hive_actor_detached.md`.
- **Winding** 0. **Viewer** `review/viewer/` (`kr_shared/review_viewer.py`, whose `feet` and `skirt` focuses frame
  the corpse and the whole fall): `tools/run_creature_review.py check` loads the skin and four clips with no console
  error; shots read at full size (`review/shots/sheet.png`: Standing twice, Hit, the fall, the landing, Dead split
  open). The tag is an attachment and is not in the viewer.
- **Socket fix (2026-12-05, found in game):** `Socket_Tag` had been made in the `Tag` bone's frame, so lane P's tag
  hung on it lay on its side with its edge to the camera. `kr_shared/rigid.add_socket` now keeps sockets upright in
  armature space; `scripts/fix_socket.py layout_v2` set the socket upright plus a quarter turn about the up axis (the
  plate faces the actor's front) in the frozen layout's blend (once; backup `rigged_before_socket.blend`), and
  `build_hive.py` does the same for a rebuild. Re-exported with `scripts/runtime.sh` (the runtime chain written out;
  it also re-runs `static_copies.py`): materials, all five images, triangles and clips equal to the first install's
  (backup `work/export_before_socket/`). Reinstalled 13:1x into `output/kore/root`.
- **Actor validation** (`output/kore/bin/openyamm --asset-root output/kore/root --world kore
  --headless-validate-actor-models`, 12:55): 174 descriptors on 30 models, 0 refused.
- **In game** (`kr_shared/lineup.py run hive_p0`, sheet `output/kore/review/C/lineup_hive_p0.png`): `kr_p1.odm` (proof
  P12's placed hive) does not load yet (lane T's cooked terrain layers are not in the root), so the hive was summoned
  512 over the solid walkway of `kr_p0.blv`'s Glass court: it hangs with the tag 64 under its tip, plate to the front;
  Hit; the fall (tag gone); the split pod on the floor. To redo on `kr_p1` (group `hive`) once it loads, beside f04.

## Static copies for lane P (D05's hives)

`scripts/static_copies.py` (no Blender, no credits; re-run after any new export) writes, from the export with its
skin baked into the base colour and the region extras dropped, posed and unskinned, in game units (x 100):

| File | Pose | Triangles | Size (x, up, z) | Origin |
| --- | --- | --- | --- | --- |
| `export/kr_hung_hive.glb` | Standing, first frame, stalk included | 1,462 | 101 x 160 x 94 | the bottom tip (the actor's): the stalk's ring is 160 above it |
| `export/kr_hung_hive_fallen.glb` | Dead (split open on its side), no stalk | 1,290 | 131 x 112 x 159 | on the floor under the middle of its footprint |

The amber glow (emissive texture, pulse 8 % over 3 s) is kept; winding 0 on both; renders `work/static/sheet.png`.
Lane P owns the decorations: it installs these (`tools/install_model.py ... --world kore`) and binds them; the fault
tag is its own `kr_fault_tag_hung`, 64 under the tip as on the actor.
