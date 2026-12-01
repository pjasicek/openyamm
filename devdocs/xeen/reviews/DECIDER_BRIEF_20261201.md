# Decider brief, 2026-12-01: a second look at the calls the 2026-11-30 round left for the user (D-225 to D-240)

The round of [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md) closed with calls that deciders or agents
made and flagged for the user's look ("DECIDE" lists in the agents' Results sections; the round summary at the top of
Results). The user sent them to three deciders instead. Each call is already built and installed (release 4 game and
oymap 16:18:59, the maps rebuilt that day). Your job per call: **keep it, change it or reverse it**, with the lane's
work if it changes. Three deciders, one part each; read only your part's sources and the shared rules.

## Rules for the deciders

The rules of [DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md) ("Rules for the decider") apply, with these
changes:
- The binary is release 4, `build-xeen/game/openyamm` (and `openyamm-studio/build-xeen/.../oymap` for read-only
  studio checks); scratch under `output/xeen_fb/p11_decider_<part letter>/`. Game runs through `tools/heavy.sh 6`,
  one at a time per decider.
- Look at the built state, not the pin: a capture at the pin's pose (and the agent's after-picture where it names
  one) before you rule. The pins and their pictures: `output/xeen_fb/p10_20261130/original/` and `pins.txt`.
- Precedents: [DECISIONS.md](../DECISIONS.md), last rows D-201 to D-224; the answers `D214_D220_DECISION.md`,
  `D221_DECISION.md`, `D222_D224_DECISION.md` in this folder.
- A call you keep needs one line of WHY, not the full shape; a call you change or reverse gets the full shape
  (DECISION / WHY / WHO ACTS / REVERSIBLE / SUMMARY ROW). Every call gets a SUMMARY ROW
  (`| D-n | 2026-12-01 | <question> (decider, second look) | <kept / changed: ...> | <who acts> |`).
- Weigh the player's words in the pin (the player plays MAW, often solo; it is the last pin archive for Xeen) and
  the user's standing rules in the old brief. When a change costs a rebuild, say which maps and roughly how big.

## Part R: looks (decider R, D-225 to D-229)

Sources: the outdoor follow-up section (agent xeen-fb8-outdoor2, "D-214, the Reflectors"), the dungeon agent's
section (D-215, its DECIDE 1 and 2), the outdoor agent's section (its DECIDE 1, 2 and 4), D214_D220_DECISION.md.
- **D-225, the Reflectors (D-214; X1 p32 "maybe plave a fountain here", X7 p9 "maybe place a fire fountain here").**
  The player asked for fountains; D-214 built one Ancient column for all four Reflectors (X1, X5, X6, X7), cold and
  lit textures `xcd*`/`xcore*`, kit `reflector()`, `check_reflectors.py`. Is a column the right answer to "fountain",
  or should the Water and Fire Reflectors (or all four) read as fountains (water or fire pouring, a basin), from
  existing art and free recipes only?
- **D-226, MM6's Ancient chest `ch5` on machine maps (D-215; DD-16 p1).** Its orange is loud against DD-16's bronze
  and the teal of DD-15, DD-17 and FD-01, at home on DD-22's red floors; kept as MM6 shipped it. Keep, tint (a free
  derived texture), or another kind per map? Also the family list in `check_chest_kinds.py` with MM7's Lincoln set
  `a2*`/`a3*` added (without it DD-16 is not a machine map by D-215's rule as written).
- **D-227, Castle Alamar in `xahull` (D-216; D6 p6 "the mirage").** D-216 measured the wrong way: `xahull` is the
  lighter picture, so the castle reads slightly paler against the sky (sky minus wall 34.4 before, 29.9 after).
  Accept, a darker hull tone (free derived texture), or the old texture with the stepped crowns?
- **D-228, D7's blank boards (D-58's D-7; D7 p3).** P5's boards are lettered by script (`xp5rest` and its family,
  D-56); the same script could letter D7's ten texts. Kept blank; the outdoor agent leans to lettering them.
- **D-229, the D7 capstone on a foot in its cloud** instead of floating 64 over it (L1's concept said "floating";
  D7 p1 "is this floating intended?"). `CAP_FOOT` and one more constant float it again.

## Part G: play (decider G, D-230 to D-233)

Sources: the engine agent's section (D-221 rows, its DECIDE 4), the dungeon agent's section (DD-04 p2, its DECIDE 3
and 4), D221_DECISION.md, the quest sources in `assets_dev/worlds/xeen/source/quests/` (`q-d1.yml`, `q-d16`).
- **D-230, DD-24's People throw rocks (D-221; DD-24 p1 "they cannot attack me").** Giant 11084 and Elder Giant 11085
  got the Cyclops's `attack2: [Phys, curve, Rock, 25]`; the wild giants 11081/11082 (X5) stay melee only. The war in
  DD-24 (Q-D16) is harder for it; the scenario only proves the route (immortal party). D-221's fallback (throw chance
  15 %) was not applied. Is 25 % right for a MAW solo player in the hall (measure if you can: a mortal party at war,
  `tools/heavy.sh 6`), and should X5's wild giants throw too?
- **D-231, DD-04's treasury (DD-04 p2 "it says the chair is empty, but i cannot loot the chest").** Now it opens after
  Gettlewaithe's death unless the Mayor's gift was paid; in that state the throne and chest say the treasury went to
  the Mayor. The other way: make him unkillable once peace is made. Two lines in `q-d1.yml`.
- **D-232, the Ultimate shrine** breaks only by its question's Yes, and the question says the party will be thrown out.
- **D-233, D1 p9's reading.** "ruby is missing" was read as the unidentified blue "Broadsword" (about 60 % sure);
  quest gifts given by id now arrive identified (shared). Is there a likelier reading (a ruby item, gem or quest
  object on D1's routes, the picture's context) that still needs a fix?

## Part K: checks and gates (decider K, D-234 to D-240)

Sources: the dungeon agent's section (its DECIDE 5 to 7), the outdoor agent's section (its DECIDE 3, 5, 6 and 7), the
outdoor follow-up ("Slot traps"), the gates themselves in `tools/xeen/` and their `.yml` kept lists, D-100, D-185.
The question for each: is the rule and its threshold right for every Xeen map (and are the kept lines honest, or do
they hide faults that should be fixed)?
- **D-234, `slot.wedge`** (`check_slots.py`: a gap of 37 to 80 beside a walked top, both ends shut) as a map rule,
  rather than an engine rule that a body never walks out over a gap it cannot fit down; and its kept lines (5 kept,
  69 maps, 0 open, after D7, P1 and P4 were rebuilt).
- **D-235, `doorway.blocked`** counts a decoration only when it leaves under 128 on both sides (28 decorations beside
  a jamb with the doorway free are not errors).
- **D-236, FD-02's and XD-15's bake profiles at `rendered_limit.mean` 80** against D-100's 90 for every Xeen profile.
- **D-237, `arrival.edge` at 512**, and five D7 arrivals kept nearer than that with their reasons.
- **D-238, `staged.shade` kept lines** (burned things as scorch marks) against RQ-4 (the outdoor bake: faces an event
  hides still shade the ground) for all of them.
- **D-239, the 22 `arrival.off_name` warnings:** should every dungeon generator read its outdoor arrival by name, as
  DD-02 now does (a lane job), or stay warnings?
- **D-240, skirt and talus feet on P1 and P3** are upright bands 60-76 high until RQ-5 (bodies under steep floor
  faces; needs an MM6-MM8 survey). Also P1's 14 walkable scree tops 65-74 over the lava, unflagged.

## Output

One file per part: `D225_D229_DECISION.md` (R), `D230_D233_DECISION.md` (G), `D234_D240_DECISION.md` (K), in this
folder, the summary rows together at the end. Reply to the orchestrator with the rows, your confidence per call, and
anything the user should see (pictures by full path).
