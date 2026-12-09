# What placing the cameras found in the baseline (2026-12-04)

The two dungeon view agents placed 63 cameras inside the baseline's rooms and checked what each one sees. That
found the gaps below: things that would have surfaced only when lane D built the map. Each row says what the view
assumed (its painting shows that). The fix pass makes the baseline agree, in the view's direction unless that is
wrong, and lists the views to repaint where it goes the other way.

**Settled (revision 4, `baseline/world/CHANGES.md`).** All 26 rows are fixed in the baseline; both checkers pass.
Five views were repainted where the fix went another way (`rind_v1`, `rind_v2`, `d13_v2` to `d13_v4`). The one
decision that changed a map is B3: one lamp, docked over the Season Lock wall above the gate; the Sun Rail runs
along the wall's top from the tower to it.

## Blocking a set piece

| # | Map | Gap | The view assumed |
| --- | --- | --- | --- |
| A1 | D01 Window gallery, slice 0's view gallery | The sill is 256 over the floor, above the party's eye (176): every line through the pane rises, so the 1:4 valley 1,536 lower is never seen, only sky. Slice 0's proof P2 copies the sill and would pass showing sky. The miniature's high ground outside its west wall sits about 176 under the eye and may hide the near valley | A low sill (glass nearly to the floor), `d01_v3_window_gallery` |
| A2 | R00 the Limb from the Dock | A 96 parapet with the ice falling away behind it hides the slope from more than about 200 back: from the gate ring (2,432 back) the party sees the parapet with stars down to its line, not ice curving away | `rind_v2_heated_track` stands 128 from the parapet. Better fix: the Limb's first 2,048 level with the Dock, then falling, so the ice reaches a near horizon and curves away to stars from anywhere in the Dock |
| A3 | R00 the first look down | From the rim walk the steepest line through the glass is about 9 degrees and never reaches the miniature's floor: the look down works only standing on the glass. The 2,560 ice ridges hide the black sky from a glass camera that shows the model | `rind_v3_look_down` stands on the glass, pitch -30. The note "where the track meets the rim is the first look down" becomes "the first sight of the glow" |
| A4 | D06 the Crown | The set piece wants the lamp at eye level; lane T lists `kr_first_morning` (lamp at 40 degrees) for the crown. View room 10 is centred at x 16,000 but its note puts the miniature under the crown (x 10,240), and a 1:4 miniature there passes room 10's west edge | `d06_v5_crown`: the lamp at eye level (a crown preset), the deck far below |
| A5 | D03-2 | `breakables.yml` puts the vault outside the west wall; `ambushes.yml`'s tell has the giant frozen in "the ice wall" with the aurora behind it, and the ice wall is the east wall | The giant in an ice panel on the west wall, `d03_v3_vane_stair` |
| B1 | D09 Sluice stair | z -768 with h 896 puts a flat ceiling 128 over the stair head; the stair's foot is 448 under the First cistern's water behind an open arch | The ceiling follows the stair; the lowest steps under water, `d09_v1_sluice_stair` |
| B2 | D12 Sieve decks | Read literally (0, -256, -512) the third deck sits inside the Chaff pit (pit ceiling -256) | Decks at 512, 256, 0 (as the drum room and the hangar); the cab 512 over both gates' floors, `d12_v4_sieve_decks` |
| B3 | D13 and D14 geography | The lamp (D14) lies east beyond Lastleaf, but on both decks it hangs over the Season Lock wall. D13's sky does not give the lamp's height; `d13_v2` needs it at about 20 degrees or lower to be in frame. The Sky hatch is "in the ceiling" but its ramp leaves through the east wall | The lamp ahead and low in D13; both decks either side of the Lock wall below |
| B4 | D10-1 | `placement.yml` puts it in the Midden hatch, the map's first room, which the fairness rule forbids; `breakables.yml` puts it in room 2. Lane C's "tipping gantry over the pit" for D10-3 is not in `dungeons.yml` | Room 2; no gantry painted |

## Unclear (the view chose)

| # | Map | Gap | The view assumed |
| --- | --- | --- | --- |
| A6 | All miniatures | Orientation not stated | The deck's north faces the map's north |
| A7 | R00 ice shelves | They "hang over" their leaks but stand "three cells from" them in `environment.yml` | Over the leak |
| A8 | R00 the Thawed's pocket | Roofed or open is not said | An ice vault at 2,560 (the icicles hang from it) |
| A9 | D05 Royal cell | A clear floor of 4,096 by 3,548 points the hexagon east-west, putting the gate on a corner | Flat side at the gate |
| A10 | R00 Rimeworks foot | If h 5,120 is the court's wall height, the north wall hides the three fins behind it | Low ice ridges; the fins over them |
| A11 | Rime Alloy tile set | No clear glass face, which the Skylight and the Window gallery need | A glass face |
| A12 | Placed by the views | Fin spacing; Vane stair landings at 0, 1,536, 3,072; Hollow landings at 2,560, 3,328, 4,096, 4,864; Stove house orchid banks on the diagonals; impellers in the diagonal walls; D03's channels; Honey hall channels across the way; the sap pool's size; D07's first garden deck | As each view's `in_frame` says |
| B5 | D08 seed drift | A lift floor sinking 384 cannot uncover an arch 640 tall; the drift's height is not given | The drift buries the arch |
| B6 | D12 Belt hall | Three belts of 768 and two floor strips of 512 make 3,328 in a 3,072 hall | As painted |
| B7 | D12 cab windows | No wall named; the west wall holds both gates; at 30 degrees the lamp disc shows only within about 3,200 of the window wall | The disc out of frame; amber sky in the windows |
| B8 | D12 drum | Axis and catwalk height not given | North-south axis, floor-level catwalks |
| B9 | D10 Spore hall, veils, floors | Pillars have no count, size or place; veils 640 tall in a 1,280 hall hang from nothing named; floors step 0, -512, -1,024 with no stair named | The great caps' stems as pillars; veils from ceiling rails |
| B10 | Miniature lighting | D14 has no sun, so its 1:16 miniatures must light themselves; W-3 names only the Rind's as self-lit. In D13 the sun comes from the east while each miniature's baked light comes from its own wall | Self-lit miniatures in D13 and D14 |
| B11 | D14 placements | The tree, the bloom nodes, the pane sills (a look-down needs glass to the floor), which deck lies on which side, the lamp's height, the rings' orientation. Lane C's ring "case lever" and exhibit cases are not in lane W's files | As `d14_v4` and `d14_v5` paint them |
| B12 | Light sources | The Granary set has no glowing face; no light is named in D08, D11, D12 besides spark lamps and cab windows, none in D14's Calendar hall, Winter ring or bridge. The Granary set has no grate face for the sieve decks | Glowing vents (`kr_grvent`), cyan lamps, gold seams; a grate face |
| B13 | D11 stalls | Eight stalls of 896 leave 512 of wall; the Feed store door must fit in the south wall | As painted |
| B14 | D09-2 | The boss gate at the siphon's low end is half under the flood | As painted |

## Resolved (2026-12-04)

Lane W's fix pass closed every row above in the baseline: `baseline/world/CHANGES.md`, "Revision 4", gives each
row's change and the files. The view entries were brought into line with it; `rind_v1_dock_arrival`,
`rind_v2_heated_track`, `d13_v2_rail_gantries`, `d13_v3_both_decks` and `d13_v4_lamp_approach` now show something
else and are to be repainted.
