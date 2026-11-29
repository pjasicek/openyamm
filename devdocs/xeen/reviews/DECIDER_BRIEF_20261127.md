# Decider brief, 2026-11-27: the fifth pin round's design questions (D-201 to D-207)

From [PLAYER_FEEDBACK_20261127.md](PLAYER_FEEDBACK_20261127.md) (families F78–F86; 62 pins on Darkside). An open-ended
question goes to a panel of three that propose independently and then converge; a narrow one goes to one decider.

## Rules for every decider

- Read [AGENT_GUIDE.md](../AGENT_GUIDE.md) §6 (lanes, who owns what) and its "Decisions" section, and
  [DECISIONS.md](../DECISIONS.md) (precedents; the last rows: D-180 to D-200, U-16 to U-19).
- **Read-only.** Edit nothing except the output file your prompt names. No builds, installs, bakes or `git` writes.
  You may run read-only checks and tools; a heavy job goes through `tools/heavy.sh <cap>` (a game run or scenario 6,
  a Python tool 4); game runs headless (`SDL_AUDIODRIVER=dummy OPENYAMM_START_MINIMIZED=1`, your own `--user-data` and
  scratch under `output/xeen_fb/p7_decider/`). Pictures: read them at full size
  (`output/xeen_fb/p7_20261127/original/<stamp>-<map>.png`; `pins.txt` there maps stamps to text and poses).
- The maps in the pictures may already have changed (3.5 and the D-191–D-200 fixes came after most pins): look at the
  current map (its `devdocs/xeen/briefs/<map>/L4/` project, NOTES.md, the generator in
  `level_generation/projects/xeen/<map>/`, a capture at the pose; AGENT_GUIDE §5.7) before deciding.
- Answer each question in this shape:
  - **DECISION:** what is done, concrete enough for the lane to act without asking back (files, values, words).
  - **WHY:** the reasons, the precedents, the options you rejected and why.
  - **WHO ACTS:** the lane (A1 engine and Map Studio, A2 world tables, A3 quests and text, A4 towns, A5/A6 outdoor maps,
    A7/A8 dungeons, S 3D models, or "orchestrator") and roughly how big the job is.
  - **REVERSIBLE:** yes/no, and your confidence in per cent.
  - **SUMMARY ROW:** `| D-n | 2026-11-27 | <question> (decider) | <decision> | <who acts> |`
- New spending (Meshy credits, ElevenLabs) is the user's to approve: if your answer needs it, give the free fallback
  too and say which one stands until the user answers.
- Player-visible text: whole sentences, English; Xeen's voice per [STORY_AND_ATMOSPHERE.md](STORY_AND_ATMOSPHERE.md).
  Engine work stays shared and generic (AGENTS.md "Architecture"); no hack fixes that mask broken data.
- The user's rule for fixes: at the source, then every site of its kind in the Xeen world, with a check.

## The questions

- **D-201: D4 p10, Mirabeth's mermaid statue is a dwarf.** The decoration on D4 at [16158.6, -6121.6, 1092.8]
  (picture `20261126-182716-xeen_d4.png`) reads "A mermaid of grey stone, looking at the water. The plaque: 'Mirabeth,
  who waited.'" but draws a bearded, armoured dwarf statue. The player: "maybe use a female dwarf :D". Find which model
  is bound and why; list the statue models the engine and mm6/mm7/mm8 packages already have (Xeen may use engine,
  mm6, mm7, mm8 content, never mm9: D-44); decide: an existing model that fits, a new model (S lane; Meshy credits =
  new spending), or text changed to fit a statue that exists. Also: other Xeen decorations whose text names a figure
  the model does not show (a check?).
- **D-202: DD-12 p2, the Gorgons look like Minotaurs.** Picture `20261126-183502-xeen_dd12.png` (TB): a "Gorgon"
  drawn with the Minotaur model (bull head, axe). Xeen's original Gorgon (`reference/` Xeen notes, ORIGINAL_LINES.md,
  `assets_dev/worlds/xeen/source/monsters.yml`) and its stand-in history (D-44, the monster-art rows). Decide: keep the
  stand-in (and say why it reads right), a recolour tier, another existing model, or a new model (spending).
- **D-203 (panel of three): Darkside's town doors and openings.** Three pins: D3 p1 "maybe mirror the doors in to one
  big door" (Sandcaster's east gate: two arched single doors side by side; D-196 changed D1–D3's tower doors after this
  pin, so look at the current map), D3 p2 "maybe make the texture smaller, or use another door" (Sandcaster's guild
  gate: one large ornate door picture with a stained-glass fanlight in a stone frame), D6 p1 "make the opening for
  ever building the same" (Alamar's town: a plain double door on a dark stone building; every building's door bay
  differs in size and picture). Precedents: D-180 (b), D-189, D-190, D-196, the door rules in DECISIONS.md and
  `tools/xeen/door_check.py`, the kits (`level_generation/projects/xeen/common/classic_kit.py`, `classic_kit.yml`).
  Decide the rule Darkside towns follow for door bays (size classes, pictures, single vs double leaves, gates vs
  houses), which maps it applies to (D1–D7, and Cloudside if the same holds), and the check that enforces it.
- **D-204: DD-19 p2, a glowing white floor with a cyan grid.** Picture `20261126-141225-xeen_dd19.png`: "is the
  texture of the floor intended? If not this is not the only place where the texture is missing". Find the texture,
  its registry row (`assets_dev/worlds/xeen/source/textures.yml` or kit), whether it is a fallback or a deliberate
  choice (DD-19's brief), its brightness after D-100's bake limit, and every Xeen BLV that uses it. Decide keep,
  replace (with what), or darken; and a check if it is a fallback that shows.
- **D-205: D2 p5, a palisade enclosure with monsters inside.** Picture `20261126-133411-xeen_d2.png`: "why are there
  monster? And if this intended, maybe close the gaps": a timber palisade, a black doorway, gaps between its wall
  sections, monsters inside. Find what it is in D2's brief (a camp, a pen, a dungeon door?) and its encounter. Decide:
  the monsters stay or go, the gaps closed or kept (a way in?), the black doorway (D-189/D-190's built-doorway rule),
  and whether other palisades in the world share the gaps.
- **D-206: DD-01 p1/p2, rubble piles give nothing.** Pictures `20261126-124105-xeen_dd01.png`,
  `20261126-124119-xeen_dd01.png`: "Rubble" heaps (barrels, crates, bones, a jug) that a click names but that give no
  loot. Decide: searchable piles with a small loot table (like MM6–MM8's barrels? which treasure level, once only, how
  many in the world), purely decorative (then no name on hover? say why), or something else; and the scope (every
  "Rubble" decoration on Xeen maps).
- **D-207: D3 p10, Sandcaster's Magic Mirror.** Picture `20261126-190129-xeen_d3.png`: "sometimes the mirror works, or
  is is enabled, and i really dont know what this triggers". Read the mirror's event (D3's map Lua and its source in
  the quests/towns generators; Xeen's mirrors take a spoken destination), D-188's Winterkill mirror hint, and what a
  player sees on a click in each state. Decide what the mirror says and does so a player understands it (text, a
  list of known destinations, a hint where to learn the words), for every Magic Mirror in Xeen.

## Output

D-201, D-202, D-204–D-207 (one decider): `reviews/D201_D207_DECISION.md`. D-203 (panel): `reviews/D203_panel/<a|b|c>.md`
per member and round, the converged answer in `reviews/D203_DECISION.md`.
