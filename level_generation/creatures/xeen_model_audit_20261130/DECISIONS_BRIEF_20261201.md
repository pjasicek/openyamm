# Decider brief: open calls after the Xeen model remake (2026-12-01)

You are one of three independent deciders. The user asked for three deciders on each of these calls, converging on
the best decision. Decide each call on its merits for the player of an MM6/MM7-quality remake of World of Xeen. Look
at the evidence yourself before you rule. This is read-only: change no files.

## Context

- The plan and the progress so far: `devdocs/xeen/MODEL_REMAKE_PLAN.md`, especially §2, §3 and §8 with its open
  questions.
- How the original game draws each monster: `level_generation/creatures/xeen_tiers_claude/xeen_monster_images.json`.
  A monster's index is not always the picture it draws.
- Original sprites: `reference/mm4_5_world_of_xeen/unpacked/sprites/{xeen,dark}/NNN.mon/frame_*.png`. Open the PNGs
  and look at them.
- Rows: `assets_dev/worlds/xeen/source/monsters.yml`. Bindings: `assets_dev/worlds/xeen/models/actors.yml`.
- Encounter counts per descriptor: `level_generation/creatures/xeen_model_audit_20261130/tiercounts.json`. The fields
  are count, maps (a `*` means spawned) and name.
- Bestiary captures of our bodies today: `output/xeen_site_monsters/<id>.png`.
- Before/after sheets of the finished work: `level_generation/creatures/xeen_*_claude/review/` and
  `xeen_tiers_claude/remake_{a,b,c}/`.

Cost and constraints:
- A new Meshy model costs about 15–30 credits. The seven built today cost 145 in total.
- The user approved Meshy spend for the Xeen creature program.
- Rebinds to installed models cost nothing.
- A placed actor keeps its own collision height in the map's scene file. A row's height or radius therefore changes
  only together with a rebuild of each map that places it.
- Maps are rebuilt with their generators (`level_generation/projects/xeen/<key>/gen.py`). A rebuild needs:
  - the map's lock;
  - a lighting bake for indoor maps, run one at a time across the whole program;
  - a story-segment rerun.

  Other sessions edit Xeen maps at the same time (`git status`).
- The program's rule "no stand-ins in anything called done" applies.

## The calls

1. **Ogres**, about 122 encounters.
   - Clouds ogres (X2, X4, X5, XD-27) draw X32: a bald, grinning, round-headed brute in a black fur vest with thin
     limbs.
   - Darkside ogres (D2, DD-13: the Ogre Pass, Graalg) draw their own picture. Look it up in the JSON (dark index 42)
     and look at it.
   - Today all ogres are `xeen_ogr`, an MM6 armoured ogre with Xeen tiers.
   - The new giant body (`xeen_giant`, from D22) at ogre scale is shown in
     `xeen_giant_claude/review/ogre_option.png`.
   - Options:
     - keep `xeen_ogr`;
     - move the ogres onto `xeen_giant` with an ogre skin, possibly with a fur-vest attachment;
     - build a new ogre model, one for both sides or one per side;
     - anything better you find.
2. **Water Dragon** (Cloud dragons A, row 11640), drawn by X59: a serpent rising from waves.
   - It has three placed actors in X2's lake, which is water, and 18 spawn points in X7's mountains, which are not
     water. On X7, 10 % of its spawns are Water Dragons, about 2.7 a visit.
   - The `Swimmer` kind does not keep a spawned actor off land.
   - Today it is the MM6 dragon in turquoise.
   - Options:
     - keep it as it is;
     - split it: a placed-only lake tier on a Xeen copy of the MM6 sea serpent `mm6_seas`, with the X7 spawn tier
       kept as the dragon. This needs a new row (A2), X2's `gen.py` `LAKE_DRAGONS` and a rebuild of X2 (A5), and it
       touches quest Q-C13, the guide and the lake-dragon playtests;
     - other.
3. **Polter-Fool** (Spirit A, 16 encounters, X5) and **Ghost Rider** (Spirit D, 24 encounters, DD-03 and X5).
   - Xeen draws them with the Mad Fool picture (X10: a jester juggling balls) and the Jouster picture (X29: a mounted
     knight with a lance).
   - Today both are the MM6 sheet ghost, `mm6_gst`.
   - Check whether any installed model is a horse or rider (MM6–MM9, `assets_source`) and whether a jester-like body
     exists.
   - Options:
     - keep the ghosts;
     - give them ghostly (pale or translucent) versions of a jester and a rider, on new models or rebinds;
     - other.
4. **Collision boxes** that no longer match the drawn bodies:

   | Monster | Collision height | Drawn height | Placed on |
   | --- | --- | --- | --- |
   | Gnome Vampire | 180 | ~132 (radius 51 proposed) | DD-03, XD-24 (20 actors) |
   | Tomb Guard | 180 | 130 | DD-03 |
   | Tomb Terror | 180 | 222 | DD-03 |
   | Bat Queen | 52 | ~167 | X3 |
   | Hell Hornet | 220 | 141 | D3 |
   | Hornet Queen | 220 | 184 | D3 |
   | Yak Master | 154 | 112 | |
   | Power Lich | 180 | 100 | |
   | Ice Troll | 160 | 243 | X5, DD-11c |
   | Iguanasaurus | 160 | 141 | D5 |

   - Options:
     - fix them all now with map rebuilds;
     - fix only the ones that affect play: targeting, melee reach, a body clipping through ceilings or doors, a
       collision box much wider or taller than the body;
     - fix the rows now and let the maps pick them up at their next scheduled rebuild;
     - leave them.
   - Say what a player would notice in each case.
5. **Optional new models.**
   - N8 Beholder Bat (Night Bat C, 23 encounters; D18 is a big eye with bat wings; today a red-tier MM6 bat).
   - N9 Gamma Gazer (Eye C, 6 encounters; D28; today a green-tier MM6 beholder).
   - Build both, one, or neither?
6. **Models no binding uses any more**: `xeen_m246` (MM7 goblin copy), `xeen_mnk1` (MM6 monk copy) and `xeen_m556`
   (MM8 wasp warrior copy, with its sword and shield).
   - Options: retire them from the Xeen package now (they cost package size), or keep them.
   - Check that nothing else references them: actors, decorations, scenes, Lua, the guide.

## Answer

For each call give:
- the decision;
- the reason in two to four sentences, citing what you saw;
- the concrete work it implies: rows, models, maps, which lane does it, and Meshy credits;
- your confidence (high, medium or low).

Keep the whole answer under about 900 words.
