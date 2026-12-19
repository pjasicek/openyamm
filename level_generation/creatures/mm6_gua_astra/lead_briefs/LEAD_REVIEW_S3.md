# Lead review of stage 3 (Claude, 2026-12-18)

Accepted: the UVs, the rebuilt links in colour and relief, the coif matching the hauberk, the helmet shape, the tier
colours of sleeves and trousers, buckle and studs. Fix the points below in the paint step. **No new Meshy draw.**
Frozen UVs stay frozen.

1. **Mail looks like knitted wool** (`a_front`, `distance` at 3 and 6 m, `hem`). Only every second row catches light,
   as a pale pink-brown zigzag on a flat mid-brown ground. Masters 00/01 and the sprite show bright golden-bronze
   links with near-black gaps. Make the gaps much darker, the wire a warmer golden bronze with small hot highlights,
   and give both rows of links similar brightness so closed rings read, not zigzags. Tune roughness and metalness with
   it, so it glints rather than shining white over a whole shoulder (`a_turn`, `nape`). Refit the mail ramp ranges for
   A, B and C. Gate: mean colour and the 10th and 90th luminance percentiles of the mail, in an even-light render at
   3 m, against master 01 (A) and against each tier's native pixels; report before and after.
2. **Shoes look like varnished wood** (`shoes`): orange, with concentric grain. Remove the grain. Brown worn leather at
   the value of master 01 and the sprite, with fine creases at the toe bend, a seam and a dark sole.
3. **Belt** is orange. Darker red-brown leather as in master 01, with slight wear at edges and holes.
4. **Skin** (`hand`, `a_front`, `face`): pale pink and plastic, with salmon fingers against a beige hand. Use the warm
   tan of master 01 for face, neck, arms and hands alike, with gentle variation: slightly redder knuckles, faint veins
   and tendons on forearm and hand. No hard change of hue at the finger bases.
5. **Neck opening** (`face`, `seam`). The bare skin spreads sideways into two wings under the bib. Master 00/01 and
   the sprite have a narrow V. Paint the outer wings as mail that continues the hauberk's rows, leaving only the V.
6. **Ledge under the hem** (`a_front`, `hem`). Where the skirt joins the trousers, the joining strip shows below the
   hem as a teal shelf that steps in to the leg. Raise the inner ring of the strip so it sits above the hem line and is
   hidden from eye height. Move vertices only: same topology, UVs and weights. Paint the strip dark like the inside of
   the mail. Re-run the bind, contact and nine-view Death and Dead checks. Gate: no strip pixels in front, side, back
   and three-quarter views of Standing and Walk2 at 1.55 m eye height, 3 m away.
7. **Trousers** read as smooth plastic. Add a subtle cloth weave and soft fold shading at knee and ankle; colours stay.
8. **Helmet.** The dome is too clean and polished: add the brown patina, scratches and lower gloss of 06–10. Remove
   the odd grey reflection on his left pupil (`face`).

Redo the stage 3 look set (keep the old one as `review/s3_before/`) with the same cameras and light, and append a
"Lead review fixes" section to `review/STAGE3_REPORT.md`.

## Then stage 4 (runtime GLB and review) of `BRIEF.md`, completely

- `export/mm6_gua_astra.glb` to the engine contract in `BRIEF.md`: mesh node `Guard`, `Xbase`, the eleven clips with
  their exact names and durations, variants `gua_a/b/c`, six recoloured materials (body and head sets, three tiers
  each, one image and mask per set, ramps differing), `lodMeshes` as the regression case expects, shadow LODs.
- LOD2 and LOD3 through `lod_repair_claude`: helmet, coif, coloured sleeves and the mail's average colour must survive
  in the far maps, for all three tiers.
- Winding check, floor audit, and `claude_shared/postprocess/gait_gate.py --candidate` on the exported GLB.
- Review viewer with the halberd on `Xbase`, all clips, tiers and LODs, checked with `check_viewer.mjs` (it must leave
  no Chrome process behind).
- State in `review/STAGE4_REPORT.md` exactly which values of the installed Guard A/B/C binding must change (scale,
  strides, impact, look nodes), or that none do. Give the measured standing height.

**Do not install**, and do not edit `assets_dev/`, `assets_source/` or `actors.yml`. Stop after the stage 4 report.
