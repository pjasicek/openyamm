# plate_woman close-up review

**Installed or bound: no.** This is L7's R model (the retextured MM7 Fighter Plate, `rob_plate_woman_claude/`,
export sha256 `1832cc1d…`). It is superseded:

- `assets_source/engine/models/rob_plate_woman.glb`, `_b.glb`, `_c.glb` now hold the N model
  (sha256 `96689e8e…`, `e980e528…`, `21bade9f…`, matching `../LEDGER.md` 2026-12-11 "rob_plate_woman INSTALLED by
  L10"), cooked into `assets_dev/engine/models/` under the same names. The R GLB exists only in
  `rob_plate_woman_claude/export/` and its review viewer.
- `../bindings_draft.yml` has only the `# >>> L10 plate_woman` block (718, 719, 723 on the N GLBs, scale 77.4). L7's R
  block is gone. No text file under `assets_dev/` or `mods/` names `rob_plate_woman` or "Veteran of Baa", so the
  Rise of Baa bindings are still only in the draft.
- The composite viewer still has row `plate_woman` (`../viewer/families.json`), and its summary says "Superseded
  2026-12-11 by the N model plate_woman_n".

The findings below matter only if this model is used again. Rows 3 and 7 come from the base `mm7_m230` clips, which
the installed MM7 Fighter Plate also uses, so they may also apply to that monster (not checked here). If this GLB is
bound again, its clips are named `Attack`/`Death` and not the N bindings' `AttackMelee`. The audit used Attack contact
0.9 s ("mid"; no bindings impact).

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible | A | head, front and quarter (also grip, Attack contact distal) | The lower face has a flat, pale band across the chin with a hard horizontal edge. It looks like a strip of glass over the chin and the mouth stops above it | paint | Repaint the chin rows of both face sheets from the skin just above (extend `face_smudge.py`/`face_layers.py` below y 1.385 m), then rerun the two-sheet copy so the sheets match |
| 2 | minor | B | head, front | The same chin band, fainter: a lighter flat strip with a line at the gorget rim | paint | Same repaint as row 1 on tier B |
| 3 | visible | A, B, C | motion_misc, Death 2.200 s and Dead (quarter, right) | The corpse rests on the helm crest and plume. The torso floats about 15 cm above the floor and the planted foot of the raised leg about 25 cm (camera at 0.32 m, FOV 35°, so the floor line is near y 517 px and the body's lowest edge is at y ≈ 460 px). The sword arm stays raised with the blade level in the air | clip | Re-key the last Death frame and Dead so the pelvis, back and foot touch the floor and the sword arm drops; the crest and plume must not hold the body up |
| 4 | minor | A, B, C | attack_strip, 0.771 s quarter and right [4/8] | At the top of the wind-up the blade passes down through the plume behind the helm, and the tip comes out under the plume | clip | Turn the wrist 15-20° outward at 0.6-0.9 s so the blade clears the plume and head |
| 5 | minor | A, B, C (clearest on C) | head, back | Loose plume strand cards hang beside the plume at the shoulders, and the plume's tip goes into the back armour | mesh | Delete the stray strand cards and shorten the plume tip, or weight its last ring to the spine so it rides above the back plate |
| 6 | minor | C | attack_strip, right [4/8] (raw `attack_right_3`); body, right | A smeared grey patch covers one front-side panel of the mail skirt, with no mail pattern | paint | Re-fill that panel from the mail texels next to it (nearest-texel copy) |
| 7 | minor | C | feet, Standing and Walking right | Gold flecks on the steel greaves, and a dark seam line down the front of the shin | paint, UV | Mask the gold ramp to the trim bands only and blend the shin seam's texels across the seam |
| 8 | minor | A, B, C | grip, Attack contact sideB; hands, R hand back and L hand top | The gauntlet back and wrist texture is stretched into black and white zebra streaks, with a dark notch at the wrist joint | UV | Give the back-of-hand and wrist charts more texels in the UV pack, or repaint them from the forearm's gauntlet texture |

The grip is fine: the fist closes on the handle at Standing, Walking, Attack contact and Hit in every tier. Feet stand
on the floor at Standing and Walking. The open helms on A and B, the crest plume on every tier, the base sword and
the bulky figure are the README's accepted base-shape departures and are not reported.
