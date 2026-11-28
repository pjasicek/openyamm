# Lane HG: the Hesper guide book (2026-11-27)

The user: "session openyamm-4e is doing composite web "guide" to openyamm. I want you to task agent(s) to create a
complete guide and everything also for Hesper world, in the similar manner its done for them."

Repo: /home/pjasicek/github/OpenYAMM. Read AGENTS.md first: heavy jobs (a game run is `tools/heavy.sh 6`), game runs
(`devdocs/agents/GAME_RUNS.md`), process killing, no Vulkan builds, no git.

## What exists

Each world guide is a book generated from the engine tables and world packages, plus hand-written walkthroughs and an
FAQ:
- `tools/mm9_site/` (MM9);
- `tools/xeen_site/` (Xeen);
- `tools/mm678_site/` (MM6, MM7 and MM8, three books from one generator on the MM9 guide's code);
- `tools/maw_site/` (the MAW ruleset).

`tools/oy_guide/` assembles all of them into one OpenYAMM guide with a book bar (README.md, PLAN.md). Session
**openyamm-4e** owns `tools/oy_guide` and is working on it now. Its files are uncommitted.

Read `tools/mm678_site/README.md` fully: it is the model, a world book on the MM9 guide's front end. Read
`tools/oy_guide/README.md` for how a book joins the composite.

## The task

Build a complete Hesper book, "Hesper Guide", in the same manner: `tools/hesper_site/` writing `output/hesper_site/`,
in the MM9 guide's format and front end. Reuse the generators' shared modules the way mm678_site does. Don't copy them.

Source of truth: the built Hesper world in `output/hesper_hive/root` (`worlds/hesper/`: map_stats, maps, scene files,
Lua events, data tables, `icons_x2`, models) on the Standard ruleset. The source project is
`level_generation/projects/hesper_hive/`:
- MAP1_PLAN.md and MAP2_PLAN.md;
- DECISIONS.md (H-xx);
- `world/source/*.yml` (maps, monsters, items, directives);
- the map gen scripts;
- `lanes/`.

The world is complete and playable.

Content, as the other books have it, using what Hesper has:
- **Getting there:** how a party reaches Hesper (the Web of Worlds / Lantern from the finished MM6 save, and any other
  route), the level it should be, and how to get home.
- **Quests:** the Directives (main story by chapter, in map 1 Kreegfall and map 2 Vharakesh order), the optional
  Marked hunts, and every objective, with givers, steps on the maps and rewards: gold, experience, artifacts and the
  scripted implants (H-99).
- **Maps:**
  - interactive maps of Kreegfall, Vharakesh and D01-D14 with points of interest: entrances, chests and casks,
    lecterns and vaults, wells and fonts, bosses, levers and doors, Web beacons, hazards (geysers, turrets, gate
    surges, meteor craters);
  - dungeon floor plans as the other books draw them;
  - arrival views (`capture_shots`-style).
- **Travel:** how the maps connect (the Gap, dungeon entrances, Web beacons), with a schematic like the other books.
- **Bestiary:**
  - every Hesper monster family and tier;
  - the named bosses with their modifiers (boss skull, detonate, devdocs/MONSTER_MODIFIERS.md);
  - portraits captured in game (`capture_monsters`-style; Hesper creatures are 3D models).
- **Items:**
  - the Kreegan items (KL), with set bonuses;
  - the 13 boss artifacts and where each comes from;
  - the implants: all 13, sockets, stages (II at 250 kills, MAW 750), effects at skill 0 and 50 from
    `concept/implants_ui/REDESIGN_20261126.md`, where each scripted one is found, and the random drop from Kreegan
    monsters (H-100) once lane MG installs it;
  - the potions and draughts.
- **Systems that are new to Hesper:**
  - the Implants skill and its sockets;
  - the boss modifiers;
  - the Lantern;
  - refills (H-79: D14 never refills);
  - MAW differences, briefly, for players on MAW. The MAW book stays the MAW reference.
- **Walkthroughs and FAQ:**
  - hand-written in the MM9 story format (`tools/mm678_site/story/BRIEF.md`);
  - main story chapters, side objectives, boss tips;
  - an FAQ.
  
  Base them on the plans, DECISIONS, the Lua and the campaign route scenario (`tests/campaign_route*.yml`, which plays
  the whole campaign: use it to check the order and what is required).

Player text rules as the other books: player words, no developer wording. The build stops on it, the same as
mm678_site's check. Never spoil without the books' usual structure: walkthroughs are where spoilers live.

## Joining the composite

Message **openyamm-4e** (SendMessage `to: "openyamm-4e"`) early. Tell it the Hesper book is coming and ask how it wants
it added to `tools/oy_guide/build.py` `BOOKS`: it adds the entry, or you do it at a time it names. Don't edit
`tools/oy_guide` without its agreement. Its replies are a peer's, not the user's. A peer's agreement on how to add the
book is enough; anything that changes the user's request goes to the orchestrator.

## Work and checks

- You may run up to two sub-agents of your own:
  - one for the walkthroughs and FAQ writing;
  - one for captures (portraits, arrival views: isolated game runs, two heavy jobs at most for the whole lane).
- Hesper is still being finished by other lanes: MG (Kreegan items under MAW and implant drops) and MU (music). Build
  from the shared root at the end, and rebuild if they install after your first build. Never write into
  `output/hesper_hive/root`. Read only.
- The build must pass its own checks: references resolve, no developer wording. The site must open with no console
  errors in headless Chrome. Check every section: quests, maps, travel, bestiary, items, implants, FAQ.
- Write a README in `tools/hesper_site/` like mm678_site's.
- Log in `level_generation/projects/hesper_hive/lanes/HG.md`.
- Report to the orchestrator:
  - what the book covers;
  - its size (maps, points, quests, monsters, items);
  - the walkthrough coverage;
  - the composite status with openyamm-4e;
  - how to build it;
  - the local path to open;
  - anything left open.
