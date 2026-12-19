# Lead review of stage 4, in the game (Claude, 2026-12-18)

The lead installed your export as `mm6_gua.glb` (the user allowed installing in `assets_dev` for now) and ran it in New
Sorpigal. Gait gate passed. Attacks, idle, hit, fall, grips, helmet, face, coif, hem and shoes hold up in the game; keep
them. Shots: `review/ingame/{before,after,lod2,lod3,fight}/` (`before` is the old guard at the same cameras).

## Faults that only the engine's light shows

1. **The mail is much too dark.** Chest crops of `01-close.png`, mean RGB and Rec.709 luma, 0–255:

   | Tier | Old guard | Yours, LOD0 | LOD2 | LOD3 |
   |---|---|---|---|---|
   | A | 82/57/40, 61 | 55/39/27, 41 | 32 | 30 |
   | B | 84/56/53, 62 | 45/28/28, 32 | 25 | 25 |
   | C | 57/34/28, 39 | 37/20/18, 24 | 19 | 18 |

   B and C are nearly black and look like the same rank. Pure black fills too much of the area between thin wires. Make
   the wire thicker, let the gaps show a second, darker layer of links instead of black, and lower the metalness as far
   as the engine's light needs. Keep the ring pattern, not the knitted look of the first version.
   **Target in the game at that camera, ±10 %: A 58, B 52, C 40 luma**, p10 at least 10, hue as the native tiers: A
   golden bronze, B rose copper, C dark red copper. All three must be told apart by the mail alone.
2. **LOD2 and LOD3 are speckled** (`lod2`, `lod3`, and `after/03-mid.png` at natural distance). At those sizes links cannot
   resolve. Use the area-averaged mail colour with faint rows at most, in colour, normal and ORM. Gate: mean luma within
   8 % of LOD0 in the same shot for each tier, and local contrast (standard deviation) no higher than half of LOD0's.
3. **The halberd stands edge-on**, so in Standing it reads as a spear from the front and vanishes at mid distance. The
   old guard showed the blade. In Standing and Fidget, roll the weapon about its own shaft axis so that blade and spike
   show broadside from his front, crescent pointing outward to his right, the fist and the shaft's place unchanged. Keep
   at least 5 cm to helmet, shoulder and arm. Ease into and out of it in the one-shots that start or end on Standing
   (Attack, Attack2, Hit, Death). The crescent must still lead both blows, and the fall must not pop. Put the roll where
   it belongs in the chain (weapon joint keys), without changing the attachment GLB. Re-run the contact, grip, motion
   and blow-direction checks at half frames for every clip you touch.

## Testing in the game

You may reinstall this one model as often as needed, and only with
`tools/heavy.sh 8 python3 tools/install_model.py <P>/export/mm6_gua_astra.glb --world mm6 --name mm6_gua.glb`.
Touch nothing else in `assets_dev/` or `assets_source/`, no `actors.yml`, no engine code.
Before your first install, wait until the lead's regression run is over: `tail --pid=2327689 -f /dev/null`
(skip it if that PID is gone or is not `openyamm`). Do not kill it.
Shots: `SDL_AUDIODRIVER=dummy python3 <P>/scripts/lead_ingame.py <run name> [lod 2|lod 3]`; use new run names. One game at a
time.

Then redo the stage 4 export checks (winding, floor, gait gate, variants, clip names and durations, viewer), leave the final
export installed, and append "In-game review fixes" to `review/STAGE4_REPORT.md` with the table above filled in for the
new version, and a before/after sheet. No Meshy. Stop.
