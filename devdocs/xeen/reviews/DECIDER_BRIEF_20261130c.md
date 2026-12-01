# Decider brief, 2026-11-30 (c): MAW self-damage, MAW's reset of story-empty dungeons, FD-04's lizard (D-222 to D-224)

From [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md), family F93, and the engine agent's section under
"Results" there (xeen-fb8-engine; read it first: the facts below are its). One decider.

## Rules for the decider

The rules of [DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md) ("Rules for the decider") apply unchanged:
read-only except your output file, the answer shape (DECISION / WHY / WHO ACTS / REVERSIBLE / SUMMARY ROW), the
user's standing rules, scratch under `output/xeen_fb/p10_decider/`, game runs through `tools/heavy.sh 6` with
`--binary build-xeen/game/openyamm` (release 2, 14:20:33). Also read [devdocs/maw/HANDOFF.md](../../maw/HANDOFF.md),
`devdocs/maw/DEVIATIONS.md` (rows 206-209) and [devdocs/maw/XEEN_SUPPORT.md](../../maw/XEEN_SUPPORT.md): MAW is a
ruleset other people play in every world; a MAW rule change is recorded as a DEVIATIONS row.

## The questions

- **D-222: XD-23 p3, "the higher the dungen, the selfharm gets from eg Firball".** Facts (engine agent, verify what
  your answer rests on): a party spell's blast that hits the party is attributed to the map's actor 1 (the party's
  source id is resolved as a map actor), and MAW then sizes the damage by that monster's level. Fireball at 300 units,
  solo Sekhem level 154, HP lost: XD-01 4-6, XD-23 18-27, FD-04 258-370; standard rules 96-124 on all three. Options:
  (a) a party blast resolves no map actor (small shared fix; under MAW it then becomes trap damage that still grows
  with the map); (b) MAW's own rule: the caster's dice with a distance falloff at the caster's level, no map term
  (medium); (c) a party's own blasts spare the party; (d) leave it and document. The engine agent proposes (a) with (b).
  Decide what the party's own area spells do to the party under standard rules and under MAW, in every world, and the
  test that holds it.
- **D-223: XD-23 p2, MAW's reset of a dungeon its story holds empty.** The Troll Warren's own load event hides every
  troll once it is burnt, so MAW's dungeon reset refilled it into "Cleared 0 / 0". The engine agent made MAW offer no
  reset of a dungeon declared `story_empty` (XD-23, XD-22; DEVIATIONS 209). The alternative: the reset brings the
  monsters back, as the offer's text promises; that reads well for the burnt warren but contradicts Q-C4 in the Pagoda
  and needs a studio stage condition or a MAW overlay plus rebuilds. Keep or change, and what the player is told
  when no reset is offered.
- **D-224: FD-04 p1, "he was exchanged with a lizard".** Not a fault: D-57 Q27 puts a lizard decoration where Alister
  stood (read D-57 and Q-F1's source in `assets_dev/worlds/xeen/source/quests/`). Two generated status-line hooks exist
  (`q-f1.alister_changed`, `q-f1.lizard`) that FD-04 does not call yet. Decide the two lines' wording (Xeen's voice,
  whole sentences), the lizard's hover name (the engine agent suggests "Alister"), and whether anything else should
  tell the player what happened (the pin shows the player did not understand it).

## Output

`devdocs/xeen/reviews/D222_D224_DECISION.md`: the three answers in the shape above, the three summary rows together at
the end (`| D-222 | 2026-11-30 | ... (decider) | ... | ... |`). Reply to the orchestrator with the rows, your
confidence per question and anything the user should look at.
