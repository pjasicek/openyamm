# Lane ES: Web of Worlds button, flat energy shields, shield bars (2026-11-27)

Repo /home/pjasicek/github/OpenYAMM. Read AGENTS.md first: heavy jobs (a C++ build is `tools/heavy.sh 24 ... -j16`, a
game run cap 6), game runs, process killing, coding style, no Vulkan builds, no git. Before changing any screen's look,
read `devdocs/agents/UI_DESIGN_BASELINE.md` and `devdocs/HUD_RENDERING.md`. The Hesper build is `build-hesper` (its
game runs use `output/hesper_hive/root`); engine changes must keep MM6-MM8, MM9 and Xeen unchanged except for what is
asked here.

## 1. Web of Worlds placement in Town Portal

The user, with a screenshot of the Town Portal map screen (`lanes/ES/user_web_button_place.png`): "I guess we want it
placed here". The red box is the top-right corner of the screen, on the parchment corner above the map, right of the
map's top edge.

The tab is unlocked by QBit 784, 783 or 228 (`worlds/hesper/data_tables/web_of_worlds.yml`). Today it is the seventh
tab (`game/ui/GameplayWebOfWorlds.*` and the Town Portal code; devdocs/hesper/README.md). Move the entry to that
corner:
- a clickable control that fits the screen's art (an emblem or small framed button in the existing style, with hover
  and pressed states);
- the tab row goes back to the six MM tabs plus Close;
- the control is hidden until a planet is unlocked, as the tab is today.

If it needs new art, make it in the HUD art's style per the UI baseline (Codex image workers as the UI work did; keep
to one or two generations). Check it at the desktop resolutions and the Android layout the baseline lists.

## 2. Energy shields: check the mechanics, make them flat

The user: "check the energy shield, like the mechanics of it. I do not yet want any special treatment of the energy
shield damage reductions vs non-eregy damage, I want it flat as it is probably."

Today (`devdocs/ENERGY_SHIELDS_AND_RELATIONS.md`, `game/tables/MonsterShields.*`, `worlds/hesper/shields.yml`):
- grades with per-tier rates (`physical: 0.5`, `classic_blaster`, `kreegan_energy`, `spell: 0.0`);
- `exposed_energy_multiplier: 1.5` on a body whose shield is down;
- a raised shield takes the whole hit and the excess is lost;
- party personal shields.

Verify all of this in code and data first.

Make it flat:
- every damage tier hits a monster's shield at 1.0, whatever its type;
- energy hits the exposed body at 1.0;
- damage past the remaining shield carries on to health, so the shield reads as an extra health pool, which the new
  bar shows.

Do it with the data where the data can say it (rates, multiplier). Where the code fixes a rule (the lost excess), add
the smallest data switch or change the rule, whichever keeps the code simpler, and update the doc.

Keep the other shield features as they are and list them in your report so the orchestrator can ask the user:
- regeneration delay and time;
- Overseer links;
- overload (Energy Blades Grandmaster);
- machine stun;
- Glassback energy immunity, which is a body trait, not the shield;
- the party's personal shields.

Update every test the change touches (`tests/` unit tests for MonsterShields, the Hesper scenarios in
`level_generation/projects/hesper_hive/tests/`).

## 3. A shield bar above the health bar

The user: "I want on the monsters like the "energy color" additional health bar both on inspect and on the displayed
runtime health bars, likely above the current health bar. so we can see the state of it."

- **Runtime bars:** the health bars drawn over monsters in the world get a second, thinner bar above, in the shield's
  energy colour (the rim's cyan, from the shield code). It shows the current shield as a share of maximum, and only on
  monsters with a shield. Drain and regeneration should read clearly.
- **Inspect:** the monster info panel (right-click) gets the same shield bar above its health bar, with the points as
  text where the panel shows health points.
- Follow the baseline's bar styles. MAW's boss badges and the boss skull must stay where they are.
- No cost for worlds without shields.

## Work and checks

1. Build `build-hesper`.
2. Run the unit tests, the runtime tests, the release scenarios, MM7/Xeen parity (3 of 27 are the known Xeen inn drift)
   and the Hesper suite (`ki_kinetic_coil` is a known flake).
3. Load on a private root, then install binary and data together into `output/hesper_hive/root` under
   `flock output/hesper_hive/world_install.lock`.
4. Capture desktop screenshots (`--isolated`, HUD on where the bars are the point; the user reviews):
   - Town Portal with and without the Web unlocked;
   - the Web screen opened from the new control;
   - monsters with shields: full, draining, broken, regenerating, both runtime bars and inspect;
   - a monster without a shield, for comparison.
5. Make one HTML review page with the captures in `output/hesper_hive/ES/review/index.html`; I publish it.
6. Log in `level_generation/projects/hesper_hive/lanes/ES.md`.

Report in under 350 words:
- the shield mechanics found;
- what changed to make them flat, and the files;
- the kept features;
- the button and bars;
- test results;
- the install time;
- the review page path.
