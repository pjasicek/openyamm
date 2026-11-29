# D-211 and D-212: the kit window rows; X7's spawn 40, the D-142 rings and X1/X6's empty zones (decider, 2026-11-27)

Questions from `reviews/PLAYER_FEEDBACK_20261127.md`, "Outdoor open items (agent xeen-fb7-outdoor)", DECIDE 1 and 2.
The lane's evidence is in `output/xeen_fb/p8_outdoor/`. My scratch, captures and measurements are in
`output/xeen_fb/p8_decider2/` (`shots/`, `shots2/`, `shots3/`, `fit/`, `facade_mock.png`, `tools/ez_sim.py`).

## D-211: the classic kit's window bays side by side (52 `textures.feature_repeated` errors)

**DECISION:** Option (a), with one change: the `windows: all` rows are fixed in the generators, not rewritten by the
kit.

1. `level_generation/projects/xeen/common/classic_kit.py` takes the over-door half of
   `output/xeen_fb/p8_outdoor/window_rule.diff` as written: `KIT_WINDOWS`, `BAY`, `_default_bays`, `_over_door` and the
   `over` count in the summary line. On a wall taller than one storey, if a single-leaf, ground-storey door has a kit
   window (`xvwin`, `xvswin`, `xvtwin`) beside it, the part gets `upper_walls` for that wall with the plain wall over
   the door. A wall that already has an `upper_walls` row is left alone, and so is a two-leaf door.
2. Leave out the diff's silent `windows: all` → `alternate` rewrite. Set `'windows': 'alternate'` at the source instead:
   - `x1/gen.py` 1424 (Witch Tower `mid`);
   - `x2/gen.py` 569 (the `chapel` plot kind, Tito's Chapel) and 1431 (Darzog's tower `top`);
   - `x3/gen.py` 800 (Tower of High Magic `top`);
   - `x4/places.py` 152 (`_chapel`, Chapel of the Crown).

   `x1/gen.py` 1427 (Witch Tower `top`) shows `xvtwall` as its window, so it becomes `'windows': 'none'`. This states
   what the part shows; the map looks the same.
3. The kit keeps the rule from coming back. In the same loop where the diff checked for it, `apply()` raises
   `ValueError` naming the building and part when a part whose kit window is in `KIT_WINDOWS` has `windows: all`. The
   message: "classic kit windows are one per bay: use windows: alternate (D-211)".
4. The rule is written down, one sentence each:
   - the `classic_kit.py` docstring;
   - `devdocs/xeen/formats/TEXTURE_FIT.md` under the shipped findings: "Xeen's kit windows (`xvwin`, `xvswin`,
     `xvtwin`) stand one per bay with a plain bay or a post between, as MM7's framed window bays; no window over a
     ground-floor door that has a window beside it (D-211)."
5. The check stays `oymap audit` (`textures.feature_repeated` is an error). The orchestrator adds a gate to
   `tools/xeen/regressions.sh`'s outdoor loop: the released `oymap audit <map> --world xeen --assets assets_dev` on
   the 13 outdoor maps, failing on any `error textures.` line. Today 52 errors on 9 maps; 0 after the rebuilds.
6. Rebuild, install and bake once each, with the lane's pipeline (two builds identical, gates, playtests,
   `a6_install_baked.sh`): **D1, D3, D4, X1, X2, X3, X4, X5, X6** (nine maps). D2, D5, D6 and X7 have no kit window
   errors and do not rebuild. Expected result: the audit's `textures.*` errors are 0 on all 13 maps, and
   `stale_bakes --check` gives 0.
7. Captures for the orchestrator, HUD off: before and after at the lane's poses. These are D3's alchemist and house
   14 (`tours/win_d3.yml`), Tito's Chapel (X2, my `tours/x2b.yml`), the Chapel of the Crown from the east
   (`tours/x4c.yml` pose `x4_chapel_east`; the front is hidden behind a house), Darzog's tower (X2) and the Witch Tower
   (X1).

**WHY:**
- **MM6–MM8 town houses.**
  - The audit's 97 shipped `feature_repeated` findings are all MM6 (`gbwin`, `whwin`, `strwin1`, `mswinm`,
    `deswin1`, ...): window rows along whole walls. `TEXTURE_FIT.md` records these as the user's own example of bad
    tiling.
  - MM7's half-timber window bays are the same kind of module as `xvwin`: a framed panel with one window
    (`hhm2bw`, `hhm3bw2`; picture `output/xeen_fb/p8_decider2/mm7_sheet.png`). Measured on 7out01/02/03/06/13
    (`p8_decider2/fit/`):
    - `hhm2bw` is never two side by side (56 surfaces, all 1 copy).
    - `hhm3bw2` stands alone on 47 of 59 surfaces and in pairs on 8 (Emerald Isle). It runs 4–5 across only as
      128-high strips on 7out03.
    - Their neighbours are plain bays and corner posts.
  - MM8 has no finding. So MM6–MM8 never put three full window bays side by side; MM7 alternates them.
- **Xeen's original towns.** They have no windows at all: `ftown1`/`ftown2` are plain plaster panels and a plank door
  (`level_generation/xeen_art/kit_textures/vertigo_classic/README.md`). The windows are the kit's own addition, so
  MM7, the kit's model, decides how they are placed.
- **The captures.**
  - Houses (`shots/before_win.jpg`): three window bays over window–door–window read as an orderly upper floor; the
    posts frame each bay.
  - Chapels and towers: they read as wallpaper.
    - Tito's Chapel shows a 5 × 2 grid of identical arched windows (`p8_decider2/shots2/01-x2_tito.png`).
    - The Chapel of the Crown runs 5–7 windows in a row, 120 apart, on every wall (`shots3/04-x4_chapel_east.png`).
    - Darzog's tower and the Witch Tower have a slit in every bay of every storey all the way round
      (`shots2/02-x2_darzog.png`, `01-x1_witch.png`).
  - `facade_mock.png` puts the kit pictures side by side. Before and after for the house, then the chapel row: in
    both, alternating reads as windows in a wall, not as a repeated picture.
  - The house case is the mildest. It still follows the MM7 rule, and the plain wall over the door gives the
    façade a middle.
- **The source.** `windows: all` is the generators' data, so it is fixed there. A kit that quietly turns `all` into
  `alternate` would hide what the generators asked for (AGENTS.md: no fixes that mask data). The over-door case is the
  studio's default bay layout. That default is shared with the Map Studio calibration rebuilds of MM6–MM8, where MM7's
  window panels are classed as bands. Changing it in the studio would move those maps, so the Xeen kit writes explicit
  `upper_walls` (studio vocabulary, not a workaround).
- **Rejected.**
  - (b), a "repeats across" class with keeping the rows: this needs an A1 studio change to approve a look that MM6–MM8
    don't use and the chapel and tower captures show as tiling.
  - (c), (a) for the over-door case only: this keeps the worst cases, the chapels and towers, as exceptions.

**WHO ACTS:**
- A5/A6, the one outdoor agent the orchestrator assigns: the kit patch, 6 generator lines, the docs line and 9 rebuilds
  with bakes. About half a day, mostly pipeline time. Do it in the same pass as D-212 so X1 and X6 are rebuilt once.
- Orchestrator: the `regressions.sh` audit gate, the `DECISIONS.md` row, and a look at the after captures.

**REVERSIBLE:** yes (generator values and one kit function; 9 rebuilds to undo). Confidence 85 %.

**SUMMARY ROW:**
`| D-211 | 2026-11-27 | Kit window bays side by side: 52 textures.feature_repeated on D1, D3, D4, X1–X6 (decider) | (a): classic_kit.py _over_door (the plain wall over a ground-floor single door with a kit window beside it, upper_walls; from window_rule.diff), windows: all → alternate in the generators (x1/gen.py 1424 and 1427 → none, x2/gen.py 569 and 1431, x3/gen.py 800, x4/places.py 152), the kit raises on windows: all with a kit window. MM6's window rows are the user's bad example; MM7 alternates its framed window bays (hhm2bw never paired, hhm3bw2 single 47/59); Xeen's towns had no windows. Rebuild + bake D1, D3, D4, X1–X6; regressions.sh outdoor gate: oymap audit no error textures. on the 13 maps; TEXTURE_FIT.md line. 85 %. Detail: reviews/D211_D212_DECISION.md | A5/A6 (one outdoor agent), orchestrator (gate, look) |`

## D-212: X7's spawn 40, the D-142 rings as quiet land, and X1/X6's empty zones

**DECISION:**
1. **X7 confirmed as the lane did it.**
   - `places.SOUTH_MOVES` is empty, and marker 2 of `pop:red_river` stays where D-142 puts it, at (99, 106).
   - `gen.py` has `in_bounds()` in `spot_ok`, and refuses any circle past the bounds after D-142's moves.
   - The two `tools/xeen/empty_zones.yml` entries stay as they are: the XD-05 gate's arrival (11776, -18432) and the
     X1 road's arrival (2560, -22016), radius 5,888 each, because X7's three slots all shoot.
   - No change to X7.
2. **X1 and X6 are kept, not filled.** Both failing zones are D-85 rings of a talking giver, the same case as
   Sablewing's ring on X7 and Luna's grove on D1. Add to `tools/xeen/empty_zones.yml`:
   - `xeen_x1`: `{at: [-18842, 1638], radius: 5888, anchor: "npc 4048", why: "the druid grove's Elder Druid: no
     hostile within 5,888 of a talking giver (D-85); the grove stands near the west edge, so no marker can stand
     beyond it (D-212)"}`
   - `xeen_x6`: `{at: [-16845, -3379], radius: 5888, anchor: "npc 4602", why: "Saul the Hermit's hermitage: no
     hostile within 5,888 of a talking giver (D-85; beside L1 zone:central_pan, the quiet pan of the caravan road)
     (D-212)"}`

   Measured with these entries (`p8_decider2/tools/ez_sim.py` = `empty_zones.measure` plus the circles):
   - X1: the west-edge zone (12,548 at (-22272, 2816), 303 tiles) is gone. The largest is then 11,019 / 476 tiles
     (the north meadow), within the limits.
   - X6: the 536-tile zone becomes 297 tiles, deepest 9,359.
   - Every other map already passes, so `empty_zones.py --check` exits 0 on all 13. No monsters are added, and no map
     is rebuilt for D-212.
3. **Keep the hand list honest.**
   - Every D-85 or D-142 entry in `empty_zones.yml` carries an `anchor:`: `"npc <id>"` (a placed actor with that
     `npc_id` in the map's scene) or `"entrance:<id>"` (the named arrival, read as `d85.py` and `check_arrivals` read
     arrivals).
   - `empty_zones.py --check` fails an entry whose anchor is missing or stands more than 512 from its `at`. Today's
     offsets: Sablewing 360, Luna 434.
   - Add anchors to the existing entries:

     | Map | Entry | Anchor |
     | --- | --- | --- |
     | X7 | Sablewing | npc 4720 |
     | X7 | XD-05 gate's arrival | entrance:xd05_gate |
     | X7 | X1 road's arrival | entrance:south_road |
     | D1 | Luna's grove | npc 4952 |
     | D1 | Kalindra's forecourt | entrance:kalindra_gate |

   - The D-40 watch and D5's barrier entries have no anchor and are not checked.
4. The orchestrator adds `"empty_zones.py --check"` to `regressions.sh`'s outdoor loop. It passes once steps 2–3 are
   in.

**WHY:**
- **X7.**
  - A marker outside the party's bounds has orcs that never reach the party: it is a fake source. It only made the
    measure pass, and `check_reach` rightly fails it.
  - Inside the bounds, D-142's ring (5,888 for shooting slots around an edge or dungeon-exit arrival) leaves no legal
    spot in that strip. The lane's search (`x7_spot.py`) showed this.
  - So the strip is quiet by decision, exactly as D-85's rings are, and the yml's own rule ("add a place only with its
    decision") covers it.
  - `d85.py` gives X7 0 FAIL / 0 FF, so the arrivals keep their buffers.
- **X1 and X6.**
  - **Geometry.** X1's deepest point lies 3,626 from the Elder Druid at the druid grove (`poi:druid_grove` [26, 60]).
    The grove stands 3,400 from the west edge, and D-85 keeps every hostile 5,888 from him (`d85.py`: none within
    6,500). Any marker east of the ring is at least 9,300 from the edge strip, so this zone follows from D-85 plus
    the map edge.
  - **X6's zone** is Saul's ring next to the central pan, which X6's L1 designed as quiet.
  - **Size against the shipped maps.** Both are within the shipped range. X1's 12,548 is about the MM6–MM8 median
    largest radius (12,400; the 12,000 limit is that median). X6's 536 tiles is at the shipped p75 (522).
  - **Filling them.** It would mean markers squeezed between a decided ring and the map edge, or moving a giver the
    quests placed. That is worse than keeping land quiet that the decisions already keep quiet.
- **Anchors.** The hand list is the established convention, and it is explicit and easy to review. Its weakness is a
  stale circle after a giver or marker moves (X7's marker already moved once). The anchor check closes that gap with
  about 40 lines, and does not exempt every arrival and giver automatically. An automatic exemption would also hide
  empty land on maps where nothing forces it.
- **Rejected:**
  - more markers on X1's west edge and in X6's pan: they would conflict with D-85 and with X6's L1;
  - raising LIMIT or AREA_LIMIT: they are calibrated on the shipped maps;
  - exempting all arrivals automatically: it is broader than any decision.

**WHO ACTS:**
- A5/A6, the same outdoor agent as D-211: the two yml entries, the anchors, and the `empty_zones.py` anchor check,
  about 1 hour. No rebuild for D-212; run `--check` again after D-211's X1/X6 rebuilds.
- Orchestrator: the `regressions.sh` line and the `DECISIONS.md` row.

**REVERSIBLE:** yes (yml lines and a tool check). Confidence 85 %.

**SUMMARY ROW:**
`| D-212 | 2026-11-27 | X7 spawn 40 past the bounds; D-142 rings as quiet land; empty_zones --check failing on X1 and X6 (decider) | X7 confirmed: SOUTH_MOVES empty, gen.py in_bounds() refusal, the XD-05 gate and X1 road arrivals' 5,888 rings stay in empty_zones.yml (a marker past the bounds is a fake source). X1/X6 kept, not filled: both zones are D-85 rings of a talking giver near an edge or a quiet pan. Add xeen_x1 {at [-18842, 1638], 5888, Elder Druid npc 4048} and xeen_x6 {at [-16845, -3379], 5888, Saul npc 4602}: X1 → 11,019 / 476 tiles, X6 → 297 tiles, --check 0 on 13 maps. D-85/D-142 entries get anchor: (npc id or entrance id); --check fails an anchor gone or > 512 from at (existing entries anchored). regressions.sh outdoor loop: empty_zones.py --check. No rebuild. 85 %. Detail: reviews/D211_D212_DECISION.md | A5/A6 (same agent as D-211), orchestrator (gate) |`
