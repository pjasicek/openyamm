# Decider brief (2026-12-01b): collision cylinders of the remade Xeen monsters (D-244)

You are one of three independent deciders. Decide each call below and give reasons; do not change any file except your
answer file. The orchestrator reconciles the three answers (majority, then one convergence round if needed) and
records D-244 in `devdocs/xeen/DECISIONS.md`.

## What the user asked

After the 2026-12-01 model remake and triangle reduction, the user asked to "check the collision shapes/radius ... if
it fits". Then: "do what you proposed; if not sure ask 3 deciders which converge to a best solution".

The orchestrator's proposal, which you may change:
1. apply the rows nothing places now;
2. ask deciders about the zombies and harpies (model scale or row);
3. write edits for every placed row;
4. rebuild those maps in one coordinated pass.

**Step 4 conflicts with D-243** (DECISIONS.md, 2026-12-01: "No forced map rebuilds: placed actors pick the rows up at
their map's next scheduled rebuild"). Weigh it.

## Read

- `level_generation/creatures/xeen_tiers_claude/remake_viewer/collision_fit.json`, and the script `collision_fit.py`
  beside it. For every binding on a remade model, it gives:
  - the row's `height` and `radius` (`monster_descriptors.txt`);
  - the drawn body at its bind pose (the model at the binding's scale), measured three ways: `drawn_top`,
    `body_radius` (the 90th percentile of horizontal distance from the axis: the trunk), and `reach` (the largest
    horizontal distance);
  - the maps that place the row (`placed_on`).

  Run it yourself if you want other numbers.
- `level_generation/creatures/xeen_tiers_claude/remake_d/README.md` §3. This covers:
  - the rescales already done;
  - the rows already applied;
  - the 8 rows **held** for their maps' rebuilds, with edit files in `remake_d/bindings/held/`;
  - the engine fact: a placed actor is drawn at the binding's scale × (its **stored** height ÷ the row's height).
    Each placed actor also stores its radius and height in the map's `.scene.yml`.
- `devdocs/xeen/DECISIONS.md`: D-243 and `reviews/D243_DECISION.md`.
- `devdocs/xeen/AGENT_GUIDE.md` §5.1. A map rebuild means oymap build, playtest, install, the lighting bake, the
  checks, and the story segments that cross the map. Many of the maps below also have other sessions' uncommitted work
  today (`git status assets_dev/worlds/xeen/maps`).
- Where it helps:
  - the original Xeen sprites and bestiary captures (`tools/xeen_site/`, `output/xeen_site_monsters/`);
  - the installed models (viewer: `level_generation/creatures/xeen_tiers_claude/remake_viewer/index.html` through
    `http://127.0.0.1:8912/`);
  - `remake_d/ceiling_check.py` for indoor clearance.

## Calls

1. **Rows that should follow the drawn body.** For each, decide whether to set the height (and radius, if wrong) to the
   drawn body, or to leave it, and give the value:

   | Row | Height | Drawn top | Placed on |
   |---|---:|---:|---|
   | Toads A/B/C 11450-11452 | 160 | 102 | Toad C: XD-04 |
   | Sewer Stalkers B/C 11401/11402 | 160 | 89 / 102 | DD-18, DD-20 |
   | Guardian 11601 (floating skull, `xeen_guardian`) | 160 | 100 | DD-02, X8, XD-10 |
   | Sky Golem 11594 | 215 | 270 | D7, FD-03 |
   | Bosco's Guard 11054 | 181 | 142 | DD-25 |
   | Great Hydra 11662 | 233 | 346 | not placed |

   For the Great Hydra, consider where it spawns and its clearance. A flier's height also sets where missiles leave and
   are aimed (`tools/xeen/check_actor_heights.py` docstring).
2. **Zombies A-C** (11250-11252, `xeen_m438`, the MM7 zombie): drawn 219 against a row of 166, placed on X1. **Harpies
   A-C** (11520-11522, `xeen_hrp`): drawn 176 against a row of 93, placed on X8. For each: rescale the binding toward
   the row (and the original sprite's size), or raise the row to the drawn body?
3. **Radius much larger than the trunk:**
   - witches and coven, 74 against a trunk of 41;
   - vampires, 68 against 30-40;
   - Crodo and Ellinger 66; Clan Guard, Clan King and Bosco's Guard 66; zombies 64; Screamer 65;
   - Mad Fool 89; Ghost Rider 57 against 38;
   - Guardian 90 and Yak Master 83;
   - earth elementals 85-140.

   Leave them, or a rule (which, for which rows)? Consider walls and doors, crowding, melee and hit range, and what
   MM6-MM8 radius conventions look like for bodies of this size.
4. **Radius smaller than the body:**
   - Annihilator: 63 against a trunk of 119. remake_d's option is about 106 at FD-01, DD-17 and DD-22's rebuilds; D6
     also places it.
   - Hornet Queen 11352: 60 against 101 with wings; not placed.
   - Sewer Stalker C: 60 against 112.
   - Iguanasaurus and Rocs: long bodies and wingspans.

   Change which, to what?
5. **Rollout.** One of these, or another:
   - (a) rebuild every map that places a changed row now, in one coordinated pass;
   - (b) keep D-243: held edits applied at each map's next scheduled rebuild;
   - (c) a hybrid, naming which maps are rebuilt now and why.

   Count the maps and weigh the cost against what a player sees until then. Also consider a cheaper tool path, such as
   regenerating only the stored actor heights and radii in a map's scene without a full rebuild, and whether that
   would be legitimate (generated files are fixed at their generator, never by hand: AGENTS.md).

## Answer

Write `devdocs/xeen/reviews/D244_decider_<n>.md`, under 600 words: a table of calls with values, then reasons, then
anything you measured. Do not edit any other file.
