# Decider brief, 2026-11-30: the sixth pin round's design questions (D-214 to D-220)

From [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md) (families F87–F96; 49 pins, the player's last
archive). One decider for all seven: each is narrow. If you find one of them too open to settle alone, say so in its
answer and the orchestrator runs a panel of three for it.

## Rules for the decider

- Read [AGENT_GUIDE.md](../AGENT_GUIDE.md) §4 "Content rules from the user", §6 (lanes, who owns what) and its
  "Decisions" section, and [DECISIONS.md](../DECISIONS.md) (precedents; the last rows: D-201 to D-213, U-16 to U-19).
- **Read-only.** Edit nothing except the output file named below. No builds, installs, bakes or `git` writes. You may
  run read-only checks and tools; a heavy job goes through `tools/heavy.sh <cap>` (a game run or scenario 6, a Python
  tool 4); game runs headless (`SDL_AUDIODRIVER=dummy OPENYAMM_START_MINIMIZED=1`, binary `build/game/openyamm` with
  `--binary`, your own `--user-data` and scratch under `output/xeen_fb/p10_decider/`). Pictures: read them at full
  size (`output/xeen_fb/p10_20261130/original/<stamp>-xeen_<map>.png`; `pins.txt` there maps stamps to pin ids, text
  and poses).
- Every pin was made on 3.5; the maps were rebuilt since. Look at the current map (its
  `devdocs/xeen/briefs/<map>/L4/` project, NOTES.md, the generator in `level_generation/projects/xeen/<map>/`, a
  capture at the pose; AGENT_GUIDE §5.7) before deciding.
- Answer each question in this shape:
  - **DECISION:** what is done, concrete enough for the lane to act without asking back (files, values, words).
  - **WHY:** the reasons, the precedents, the options you rejected and why.
  - **WHO ACTS:** the lane (A1 engine and Map Studio, A2 world tables, A3 quests and text, A4 towns, A5/A6 outdoor
    maps, A7/A8 dungeons, S 3D models, or "orchestrator") and roughly how big the job is.
  - **REVERSIBLE:** yes/no, and your confidence in per cent.
  - **SUMMARY ROW:** `| D-n | 2026-11-30 | <question> (decider) | <decision> | <who acts> |`
- The user's standing rules that bear on these: no new equipment items or icons; loot and looks reuse MM6–MM8 art
  where it exists; decorations and models may be built free from existing recipes (the mermaid statue, D-201) but
  **new spending (Meshy, ElevenLabs) is the user's to approve**: if an answer needs it, give the free fallback too
  and say which one stands until the user answers. Props never block doors or passages. MM6–MM8 conventions, simple
  but fun. Texture budget a bit more than MM7/MM8, never several times.
- Player-visible text: whole sentences, English; Xeen's voice per [STORY_AND_ATMOSPHERE.md](STORY_AND_ATMOSPHERE.md).
  Engine work stays shared and generic (AGENTS.md "Architecture"); no hack fixes that mask broken data.
- The user's rule for fixes: at the source, then every site of its kind in the Xeen world, with a check.

## The questions

- **D-214: X1 p32 and X7 p9, the Reflectors.** Pictures `20261128-201646-xeen_x1.png` ("maybe plave a fountain
  here": the "Water Reflector", a plain stone obelisk on the meadow by the world's rim) and
  `20261128-201909-xeen_x7.png` ("maybe place a fire fountain here": the "Fire Reflector", the same obelisk). M37
  (`assets_dev/worlds/xeen/source/quests/m37.yml`): four Ancient machines at Cloudside's corners (Air, Fire, Earth,
  Water) that the party switches on. Decide what a Reflector looks like so a player recognises it as an Ancient
  machine of its element and sees it change when switched on: the obelisk alone, an element feature beside or on it (a
  basin of water, a fire bowl, wind vanes, a crystal), existing decorations and models only or a free recipe-built
  piece, lights and sounds, on and off states. One rule for all four.
- **D-215: DD-16 p1, a wooden chest in Corak's Pod.** Picture `20261127-192915-xeen_dd16.png`: "maybe change the
  skin of the chest to a more futuristic look". Decide the chest look for Xeen's machine and spaceship maps (DD-16
  Corak's Pod, DD-17 Castle Alamar, FD-01 Alamar Depths, the machine rooms of FD-04 and others you find): which
  existing chest or container model or skin (MM6–MM8's, Xeen's own, another mounted world's only if the package rules
  allow it), or a free re-skin of the Xeen chest; where it applies (a rule a check can enforce: by map, by texture
  family); and what stays wooden.
- **D-216: D6 p6, the mirage.** Picture `20261127-132512-xeen_d6.png`: "the mirage looks strange", a grey translucent
  castle of plain boxes beyond the lava in the Forbidden Zone. Find what it is meant to be (D6's NOTES.md, generator
  and DECISIONS rows; Castle Alamar's or Blackfang's mirage?) and decide how it should look and behave (the real
  castle's kit drawn translucent, shimmer, fading as the party nears, or no mirage at all), within what the engine
  draws today or with a named small engine request.
- **D-217: D7 p2 and p10, flyers over the void.** Pictures `20261127-195625-xeen_d7.png` ("not reachable": winged
  creatures far below the Skyroad) and `20261127-201344-xeen_d7.png` ("dragons are not reachable"). D7 is an indoor
  (BLV) open-air map of roads on clouds. The golems seen off the roads (six pins) are a plain fault and are being
  fixed without you. Decide the rule for flying monsters on D7 and the other open-air BLV maps (X8, X9, P1–P4): may
  they leave the walkable floors at all, how far out and how far below, do they come back to a party that cannot fly
  (Fly is restricted in Xeen), and what counts for MAW's "Cleared n / m" when one does stray. Say what a check
  measures.
- **D-218: XD-17 p4, Shangri-La's rim.** Picture `20261127-224827-xeen_xd17.png`: "maybe block, that you can't come
  up here", the party stands high on the valley's rim wall and sees the village's roofs from above (it also shows the
  roofs of F91's XD-17 p1/p2 from above). Decide: block the climb (how: steeper wall, an unseen wall, a ledge
  rule), or make the top a place worth reaching, and the rule for the other valley and crater maps of this kind.
- **D-219: D6 p7, the mine mouth.** Picture `20261127-175433-xeen_d6.png`: "make it a bit bigger", a mine mouth as a
  small black trapezoid in the rubble between two timber posts. The previous round set D6's boarded mine frames 448
  deep with a `doorways.proud` check (PLAYER_FEEDBACK_20261127.md, xeen-fb7-outdoor). Decide the size and look of a
  mine or cave mouth the party enters on D6 and the other outdoor maps (opening width and height against the party
  and the frame, what fills it: black, a door picture per D-189, a lit throat), as numbers a check can hold.
- **D-220: X7 p8, rain on the volcano.** Picture `20261127-225517-xeen_x7.png`: "rain in a vulcano?", rain over
  Mount Firestone's lava lake. Read how Xeen maps get their weather (`level_generation/lighting/WEATHER_PLAN.md`,
  the world's or the maps' `weather.yml` or scene keys) and decide X7's weather (none, ash fall if the weather system
  has it, heat haze, storms without rain) and the rule for the other maps where rain or snow does not fit (D6 The
  Forbidden Zone, desert maps, the planes).

## Output

`devdocs/xeen/reviews/D214_D220_DECISION.md`: the seven answers in the shape above, then the seven summary rows
together at the end. Reply to the orchestrator with the summary rows and, per question, your confidence and anything
you think the user should look at.
