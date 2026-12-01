# D-225 to D-229: a second look at the round's looks (decider R, 2026-12-01)

Brief: [DECIDER_BRIEF_20261201.md](DECIDER_BRIEF_20261201.md), Part R. Rules: [DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md).
Round: [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md). Precedents: D-56, D-58 (its D-7), D-214 to D-216
([D214_D220_DECISION.md](D214_D220_DECISION.md)).

Read-only. Captures on release 4 (`build-xeen/game/openyamm`, the installed maps, HUD off, one run at a time through
`tools/heavy.sh 6`), under `output/xeen_fb/p11_decider_r/shots/`: `x1/` (p32 pose, 1,600 and 2,600 off, cold and lit),
`x7/` (p9 pose and 1,600 off, cold and lit), `d6/` (p6 pose as loaded, `weather clear`, `weather ash medium`; the
signature view; the castle's south front and 2,500 back from it), `dd16/` (p1, its room, the stores), `d7/` (p1, the
capstone wide and south, p3, the lake board). Tours in `tours/`, runner `shoot.sh`. They show the same as the agents'
after-pictures in every case; D-227's numbers below are measured on them.

| Call | Ruling | Confidence |
| --- | --- | --- |
| D-225 Reflectors | kept (one Ancient column, no fountains); one housekeeping line | 80 % |
| D-226 Ancient chest `ch5`, family list | kept, both | 85 % |
| D-227 Castle Alamar's tone | **changed**: a darker derived hull `xahulldk` on the whole castle | 60 % |
| D-228 D7's blank boards | **changed**: lettered by script, 10 faces | 75 % |
| D-229 D7 capstone on its foot | kept; one stale NOTES line | 85 % |

---

## D-225: the Reflectors (D-214; X1 p32 "maybe plave a fountain here", X7 p9 "maybe place a fire fountain here")

**Kept.** WHY: the player's "fountain" asks for a machine that shows its element and changes when switched on, and the
built column does exactly that: lit, the Fire Reflector is two storeys of pouring flame and the Water Reflector a
running blue torrent in the rim's own Ancient hull, cold they are dark glass with the element faint behind it (the
"cold and silent" text); a basin or a fire bowl would read as one of Xeen's ~30 drinkable stat fountains (players
click those to drink), has no fair earth or air twin, and would split D-214's one rule for four; it is built on all
four maps with its gate (`check_reflectors.py` 0) and walk steps.

Housekeeping (A6, no rebuild): the four `xcd*` rows in `assets_dev/worlds/xeen/source/textures.yml` have a family
that `tools/xeen/texture_budget.py` cannot place ("textures with neither a kit nor a map family: xcdair, xcdearth,
xcdfire, xcdwater"). Start each family with the kit's name: `family: "ancient; the fire core panel xcorefire (XD-19),
darkened: D-214's cold Reflector"` (and the same for air, earth, water); `texture_budget.py` then counts them in
`kit ancient` (4 → 8 of 30) and prints no orphan line.

**SUMMARY ROW.** `| D-225 | 2026-12-01 | The Reflectors: a column or fountains? (X1 p32, X7 p9; D-214) (decider, second look) | kept: D-214's Ancient column with element panels (lit fire/water read as pouring element; a basin or fire bowl would read as a drinkable stat fountain and has no earth/air twin). Housekeeping: the four xcd* rows in source/textures.yml take family "ancient; …" so texture_budget.py counts them in kit ancient. 80 % | A6 (four family lines) |`

---

## D-226: MM6's Ancient chest `ch5` on the machine maps (D-215; DD-16 p1), and the family list

**Kept, both parts.** WHY (the orange): it is MM6's own chest for the Ancients' own ship, the player asked for "a more
futuristic look" and the orange box with its red button and green lights is unmistakably that; a chest that is the
brightest thing in a dark bronze or teal room is a find the player sees, as MM6's chests are; a tint is a new chest
kind or a per-chest surface override in Map Studio (A1 work and a copy of MM6's art) for a taste call D-215 already
weighed, so the cheaper and more faithful state stays.
WHY (the family list): DD-16, the pin's own map, is walled in MM7's Lincoln set (`a3b`, `a3bs`, ribs `a1b`, panels
`a2b`), so without it the rule would not reach the chest the player pinned; no other Xeen BLV uses an `a<digit>`
texture (D6's `a2c` doors are outdoor, which the check does not read). The regex is `a[0-9]`, so it also takes `a1b`;
the check's docstring says "`a2*`/`a3*`": A7 corrects that one docstring line to "`a1*`-`a3*`" at its next edit.

**SUMMARY ROW.** `| D-226 | 2026-12-01 | MM6's Ancient chest ch5 on machine maps; MM7's Lincoln set in check_chest_kinds.py (D-215; DD-16 p1) (decider, second look) | kept: ch5 as MM6 shipped it (the Ancients' chest in the Ancients' ship, the room's brightest find; a tint needs a new chest kind for a taste call); a[0-9] stays in the machine family (DD-16 is walled in a1b/a2b/a3b/a3bs, no other Xeen BLV uses the set); docstring "a2*/a3*" → "a1*–a3*". 85 % | A7 (one docstring line) |`

---

## D-227: Castle Alamar in `xahull` (D-216; D6 p6 "the mirage")

**Facts.** D-216 chose `xahull` because "its large dark-teal plates hold their colour in haze". They do not: at x2 its
mean luma is 80 (RGB 54, 93, 79). On release 4 (`shots/d6/`, the same crops throughout): lit by D6's sun the wall
reads 80 near (`05-d6_castle_south.png`, sky 150); at the p6 pose, 8,500 away, the tower reads 134 against a sky of
159, **sky minus tower 25.1** (`02-d6_p6_clear.png`; 25.0 as loaded, 28.3 under ash); and **2,500 back from the south
front it is 142 against 155, only 13.1** (`06-d6_castle_mid.png`: the whole castle a pale green ghost). The agent's
before picture gave 29.6 on the same crop (their own crop: 34.4 before, 29.9 after). So the pin's pale,
see-through-looking block is still there: the grid of `swll4dk` is gone, the paleness is not, and D-216's crowns
read only close up. Near, `xahull` is right: teal Ancient plates that match the rim and
the ruin's burnt `xahullbn`, the lit `xaenergy` strips standing out.

**DECISION.** Changed: keep `xahull`'s look but in the darker tone D-216 meant.
1. One derived texture, `xahulldk`: `xahull`'s x4 master at 55 % value (HSV V × 0.55), hue and saturation kept, no
   other change; made by a small PIL script `level_generation/projects/xeen/common/hull_tone.py` (pattern of
   `reflector_panels.py`: `--check`), x4 master in `assets_source/worlds/xeen/textures_x4/`, x2 in `assets_dev`,
   registered in `source/textures.yml` with `family: "ancient; xahull darkened for Castle Alamar's whole walls,
   D-227"`, same class as `xahull`, cooked. Kit ancient 4 (8 after D-225's housekeeping) → 9 of 30.
2. `d6/gen.py`: `xahull` → `xahulldk` in `ALAMAR_TEX` (`wall`, `post_left`, `post_right`, `gable`), the crowns'
   `'wall'` (both `square_tower()` and the keep's crown) and the curtain wall's `wall_tex['wall']`. `xaenergy` panels,
   `gn_mtl03` trim and roofs, `swdoora`, the ruin (`xahullbn`), the pods' `xahull` bands and every other map's
   `xahull` (the rims, the Reflectors) unchanged. Crowns stay set back 128.
3. Rebuild and bake D6 (§5.1, the same size of job as D-216's: one ODM, one bake); D6's playtests; MAW reserve rerun.
4. The measure D-216 set, held on the new state: at the p6 pose on a clear day (`weather clear`), the tower's mean
   luma at least 35 under the sky's (it is about 25 today); at `d6_castle_south` the lit panels still read. If the
   value of 0.55 misses 35, lower it to 0.45, no further.

**WHY.** The player's word is about a castle that looks like a ghost; what makes it ghostly at that range is a pale
wall in heavy haze, and a lighter texture was D-216's measuring slip, not its intent ("dark-teal plates"). The haze
blends a share f of the sky into the wall (f about 0.68 at the p6 pose, about 0.83 in the 2,500 view, by the numbers
above), so the contrast left is (1 − f) × (sky − near wall); a near wall of 44 instead of 80 lifts the p6 pose from
25 to about 37 and the 2,500 view from 13 to about 19. That turns the far block into a dark mass on the sky, and a
dark castle suits Alamar. It will not make the castle crisp at 2,500: what is left there is D6's own haze, which D-49
tuned and D-216 chose to keep; if the user wants Alamar solid at that range, that is a fog question for the map
(`view_distance` 1.8, the sky fog), not a texture. Rejected:
- accept as built: the pin's look is unchanged and the decision's own premise was wrong;
- the old `swll4dk` with the crowns: brings back the fine grid that faded to grey and only gains about 4 luma;
- thinner fog: D-49's tuned haze for the signature views; a whole-map change for one landmark.

**WHO ACTS.** A6 (the script, the texture, D6's generator, rebuild, bake, captures). Small: one texture, one map.

**REVERSIBLE.** Yes (one dict back to `xahull`, a rebuild). 60 %: the gain is real but bounded by D6's haze (13 → about
19 in the 2,500 view), and a darker wall close up is a taste call the after-pictures should confirm.

**SUMMARY ROW.** `| D-227 | 2026-12-01 | Castle Alamar in xahull reads paler against D6's sky (D-216's measure the wrong way; D6 p6) (decider, second look) | changed: one free derived texture xahulldk (xahull at HSV value × 0.55, hue/saturation kept; common/hull_tone.py --check; family "ancient; …") on Alamar's whole walls, posts, gables, crowns and curtain wall; panels, trim, roofs, ruin and every other xahull unchanged; D6 rebuild + bake; at the p6 pose on a clear day sky minus tower ≥ 35 mean luma (release 4: 25.1; 13.1 at 2,500 from the south front, D6's haze, left to D-49), else value 0.45. Rejected: accept (pin unchanged), swll4dk back (grid, +4). 60 % | A6 |`

---

## D-228: D7's blank boards (D-58's D-7; D7 p3)

**Facts.** D7 builds 13 boards on P5's blank face `xp5brd` (`d7/gen.py all_boards()`: nine along the roads and the
four zone boards at the tips), each 768 × 384 on two legs, words on hover only; its eight Rest Stop signs already
carry P5's lettered `xp5rest`. So the same road shows lettered signs and blank ones. The ten texts, source spellings:
"XEEN Skyroad", "Eat at Joe's" (three boards), "Speeding??", "Speeding???", "DANGER!  Mega Dragon" (two boards),
"Sky Lake", "Fire Zone", "Air Zone", "Earth Zone", "Water Zone". P5's ten fronts are lettered by
`output/studio_cal/p5/tex/letter.py` (Fondamento, SIL OFL, on the blank's own grain, a ground colour per board) and
read well (`output/xeen_site_shots/xeen_p5/02-a0.png`). That script lives only in scratch. World budget 216 of 450;
D7 has no class cap (51 face textures). The player's p3 asked to move the board, not to letter it; the blank front
is still the most "unfinished" thing in that picture.

**DECISION.** Changed: D7's boards are lettered; D-58's D-7 ("no lettered faces, no new textures for the boards") is
amended to ten lettered faces.
1. **The script into the repository:** `level_generation/projects/xeen/common/letter_boards.py`, from P5's
   `letter.py` (A5 wrote it; same font, same method), with a table per map. P5's table goes in unchanged; a run must
   reproduce P5's eleven faces (identical, or the differences listed and shown before anything of P5 is replaced).
   `--check` compares the written textures with the table.
2. **D7's ten faces** on `xp5brd`, Fondamento, the source's words and line breaks, the letters taking the grain:

   | texture | words (lines) | ground | letters |
   | --- | --- | --- | --- |
   | `xd7sky` | XEEN / Skyroad | 32, 40, 70 | 236, 214, 120 |
   | `xd7joe` | Eat at / Joe's | 150, 36, 32 | 244, 226, 180 |
   | `xd7spd2` | Speeding?? | 220, 180, 40 | 40, 24, 16 |
   | `xd7spd3` | Speeding??? | 220, 180, 40 | 40, 24, 16 |
   | `xd7dngr` | DANGER! / Mega Dragon | 120, 20, 20 | 250, 220, 120 |
   | `xd7lake` | Sky Lake | 60, 120, 150 | 244, 236, 210 |
   | `xd7zfir` | Fire / Zone | 190, 70, 30 | 244, 226, 180 |
   | `xd7zair` | Air / Zone | 100, 64, 120 | 240, 226, 190 |
   | `xd7zear` | Earth / Zone | 40, 110, 60 | 244, 230, 190 |
   | `xd7zwat` | Water / Zone | 40, 70, 140 | 240, 228, 196 |

   Registered in `source/textures.yml` (`family: "map D7; xp5brd with its panel recoloured and lettered"`, class as
   P5's lettered faces), x4 masters in `assets_source`, x2 in `assets_dev`, cooked.
3. **`d7/gen.py`:** the board's front face takes its text's lettered texture (a dict from the words to the texture;
   the generator raises on a board text without one); the back and the legs stay as built; hover titles unchanged;
   no board moves (p3's new spot stays).
4. **Rebuild D7** (open-air BLV, no bake): playtests, audit, `check_open_air.py`, `check_slots.py`, MAW reserve
   rerun. The planes' returns read D7's studio file but no point moves, so P1–P4 are not regenerated
   (`regen.py --check` on them to prove it). HUD-off captures of the Skyroad board, the lake board and one zone board.

**WHY.** One road, one rule: the Rest Stops are lettered, so blank boards beside them read as missing art, not as
a choice; the texts are the Skyroad's jokes from the source ("Speeding???", "Eat at Joe's", "DANGER! Mega Dragon"),
which hover-only hides from most players; D-56 already made the method and its licence, so the cost is ten small
derived textures (world 216 → 226 of 450, "a bit more than MM7/MM8, never several times") and one D7 rebuild without
a bake. Rejected: keep blank (the pinned picture's most unfinished thing); letter only the zone boards (still mixed
on one road); merge "Speeding??" and "Speeding???" into one face (the source's two spellings, D-56's rule).

**WHO ACTS.** A5 (script into the repo, D7's faces, `d7/gen.py`, rebuild, captures), A6 (registration, cooking).
About half a session.

**REVERSIBLE.** Yes (the generator's dict back to `xp5brd`; ten textures dropped). 75 %.

**SUMMARY ROW.** `| D-228 | 2026-12-01 | D7's blank boards (D-58's D-7; D7 p3) (decider, second look) | changed: lettered, D-7 amended. P5's letter.py moves to level_generation/projects/xeen/common/letter_boards.py (P5's eleven faces reproduced, --check); ten D7 faces on xp5brd in Fondamento, source words and spellings (xd7sky, xd7joe, xd7spd2, xd7spd3, xd7dngr, xd7lake, xd7zfir/zair/zear/zwat; colours in D225_D229_DECISION.md), registered "map D7; …", cooked; d7/gen.py fronts by text (raises on a missing one), backs/legs/positions unchanged; D7 rebuild (no bake), playtests, checks, MAW reserve; P1–P4 regen.py --check only. World 216 → 226/450. 75 % | A5, A6 |`

---

## D-229: the D7 capstone on a foot in its cloud (D7 p1 "is this floating intended?")

**Kept.** WHY: the player read the 64 gap as a fault, and it was one: the porch and the green sky door stood on the
cloud while the pyramid hung beside them, a mixed state no MM6–MM8 map shows; the gilt foot (`CAP_FOOT` 64) reads as
the capstone's own plinth and also keeps the party off its sloping faces (`slope.low_lip`, `reach.rim`), and a float
that reads as intended would need far more than 64 and a door reached some other way, for a word in L1's concept.

Stale text (A5, NOTES only): `devdocs/xeen/briefs/d7/L4/NOTES.md`'s "The capstone (F91, p1)" line still says "It
stands in the cloud (`CAP_FLOAT` -8 …)"; the built map has the gilt foot from 8 in the cloud to `CAP_FOOT` 64 over it,
the capstone on it (`d7/gen.py capstone()`). Write that.

**SUMMARY ROW.** `| D-229 | 2026-12-01 | D7's capstone on a foot in its cloud vs floating 64 over it (D7 p1) (decider, second look) | kept: the gilt foot (CAP_FOOT 64) reads as the capstone's plinth and keeps the party off its slopes; a 64 float with the porch on the cloud was the fault the player pinned. NOTES' stale "CAP_FLOAT -8" line rewritten. 85 % | A5 (NOTES line) |`

---

## Summary rows

| D-225 | 2026-12-01 | The Reflectors: a column or fountains? (X1 p32, X7 p9; D-214) (decider, second look) | kept: D-214's Ancient column with element panels (lit fire/water read as pouring element; a basin or fire bowl would read as a drinkable stat fountain and has no earth/air twin). Housekeeping: the four xcd* rows in source/textures.yml take family "ancient; …" so texture_budget.py counts them in kit ancient. 80 % | A6 (four family lines) |
| D-226 | 2026-12-01 | MM6's Ancient chest ch5 on machine maps; MM7's Lincoln set in check_chest_kinds.py (D-215; DD-16 p1) (decider, second look) | kept: ch5 as MM6 shipped it (the Ancients' chest in the Ancients' ship, the room's brightest find; a tint needs a new chest kind for a taste call); a[0-9] stays in the machine family (DD-16 is walled in a1b/a2b/a3b/a3bs, no other Xeen BLV uses the set); docstring "a2*/a3*" → "a1*–a3*". 85 % | A7 (one docstring line) |
| D-227 | 2026-12-01 | Castle Alamar in xahull reads paler against D6's sky (D-216's measure the wrong way; D6 p6) (decider, second look) | changed: one free derived texture xahulldk (xahull at HSV value × 0.55, hue/saturation kept; common/hull_tone.py --check; family "ancient; …") on Alamar's whole walls, posts, gables, crowns and curtain wall; panels, trim, roofs, ruin and every other xahull unchanged; D6 rebuild + bake; at the p6 pose on a clear day sky minus tower ≥ 35 mean luma (release 4: 25.1; 13.1 at 2,500 from the south front, D6's haze, left to D-49), else value 0.45. Rejected: accept (pin unchanged), swll4dk back (grid, +4). 60 % | A6 |
| D-228 | 2026-12-01 | D7's blank boards (D-58's D-7; D7 p3) (decider, second look) | changed: lettered, D-7 amended. P5's letter.py moves to level_generation/projects/xeen/common/letter_boards.py (P5's eleven faces reproduced, --check); ten D7 faces on xp5brd in Fondamento, source words and spellings (xd7sky, xd7joe, xd7spd2, xd7spd3, xd7dngr, xd7lake, xd7zfir/zair/zear/zwat; colours in D225_D229_DECISION.md), registered "map D7; …", cooked; d7/gen.py fronts by text (raises on a missing one), backs/legs/positions unchanged; D7 rebuild (no bake), playtests, checks, MAW reserve; P1–P4 regen.py --check only. World 216 → 226/450. 75 % | A5, A6 |
| D-229 | 2026-12-01 | D7's capstone on a foot in its cloud vs floating 64 over it (D7 p1) (decider, second look) | kept: the gilt foot (CAP_FOOT 64) reads as the capstone's plinth and keeps the party off its slopes; a 64 float with the porch on the cloud was the fault the player pinned. NOTES' stale "CAP_FLOAT -8" line rewritten. 85 % | A5 (NOTES line) |
