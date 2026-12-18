# Doomfall, Rise of Baa and the class pack (Heroes of the Nexus mods)

Doomfall and Rise of Baa are implemented as of 2026-12-13. This project brings OpenYAMM the ideas of three MMMerge mods
by "Heroes of the Nexus". We rebuild them natively with our own code, and every monster is 3D. The unpacked mods, the
diff tools and the raw inventories are local only, in `reference/hotn_mods/` (git-ignored; its README lists what every
file is).

## Rights

| Source | May we use it | How |
|---|---|---|
| Maestro's art (most Rise of Baa monster sprites, the 48 faces and paperdolls of the character pack) | **Yes**: the user has Maestro's explicit agreement (recorded 2026-12-08) to use his art or base work on it, and he has offered any of it in HD | As the design source of our 3D models (HD masters, retexture references), and directly where 2D art is right (portraits, paperdolls). What to ask for: [MAESTRO_REQUEST.md](MAESTRO_REQUEST.md) |
| Rise of Baa sprites that are not Maestro's | Not until their source is known | The mod says "most" sprites are his: check each set against Maestro's own mod before use (MODELS_3D.md) |
| The three droid families | No | Star Wars designs; dropped |
| The mods' Lua, tables and texts (Heroes of the Nexus, DavHern, LemonKitsune) | Not covered by the agreement | Behaviour reference only; we write our own code, data and dialogue |

| Document | What it covers |
|---|---|
| [MUTATORS.md](MUTATORS.md) | Doomfall difficulty, density and boss sliders at creation and during play |
| [RISE_OF_BAA.md](RISE_OF_BAA.md) | Rise of Baa: the Baa occupation and the plague as a content layer over the normal campaign |
| [CLASSES.md](CLASSES.md) | The Advanced Class pack: 25 classes, abilities, summons, and what it changes for standard parties |
| [MODELS_3D.md](MODELS_3D.md) | The 3D delta: every Rise of Baa family mapped to a model we have, a new tier, a retexture, a variant or a new model |
| [Rise of Baa asset brief](../../level_generation/creatures/rise_of_baa/ORCHESTRATOR.md) | The end-to-end production brief for those models (orchestrator with up to eight lanes), its ledger and the extracted frames |
| [MAESTRO_REQUEST.md](MAESTRO_REQUEST.md) | What to ask Maestro for in HD (he has offered any of his art), in priority order, with a message draft |

## The three mods

They are one chain by one author; each later mod contains the earlier one. All are overlays of MMMerge Pack 20231105 +
Patch 20240930 and bundle the community MMMerge co-op module and MAW's Skillz extension.

| Mod (Nexus MM8 id) | Version | Own work | Kind |
|---|---|---|---|
| Advanced Class pack (20) | 6.1, 2026-09-13 | about 9k lines of Lua, class tables, 48 faces, a kobold | content with rule changes |
| Doomfall (23) | 5.4, 2026-09-13 | the class pack + about 11k lines of Lua (difficulty, density, 51 boss affixes) | mutator |
| Rise of Baa (27) | 2.0, 2026-05-27 | an earlier Doomfall + 258 monsters, 737 MB of sprites, 7 spawn scripts, 42 rewritten texts | adventure scenario with density-scaled town garrisons |

Corrections to first impressions, from reading the files:

- **Rise of Baa is not a separate world or campaign.** It changes no map, map script, quest or ending, and it covers
  MM6, MM7 and MM8. It is a bestiary plus spawn rules plus rewritten dialogue on top of Doomfall's density system.
- **The class pack is not neutral for standard parties.** Dodging, thieves, Summon Wisp, friendly fire, skill caps and
  promotions change for everyone (CLASSES.md lists all of it).
- **Doomfall is a true mutator.** Its sliders need nothing from the new classes and are meant to run over any rules.

## Our approach

1. **New-game settings.** Doomfall has its own button on the continent screen. Its settings live in
   `RulesetSelection`, appear on the Load screen and must match for co-op. The same choices apply to Standard and MAW.
   - **Content layers** live in `assets_dev/engine/layers/<id>/`. The class packs are always available. The new
     Scenario button chooses Original or Rise of Baa. A selected adventure adds a final layer with table patches,
     monster bindings, relations and Lua overlays. Its id travels with the save and co-op rules.
     See [Game modes](../GAME_MODES.md).
2. **Shared systems.** Standard’s bosses have Doomfall’s own powers, MAW’s keep MAW’s. Density uses checked pack reserves where available
   and the world’s own placement checks for extra monsters on other maps. Class
   abilities are spells with a cooldown, and summons extend the native Summon Wisp path.
3. **3D only.** Every new monster is a model. Most Rise of Baa families are tiers or retextures of models we already
   have (MODELS_3D.md); only a handful need new geometry. Maestro's frames are the look we aim for: HD masters and
   retexture references are made from them, as MM6-8 creatures are made from their native bitmaps.
4. **Our own design where the mods are weak.** We keep the ideas, not the bugs. Doomfall's damage bonus by map average
   level, its stub affixes and its once-per-map cloning are replaced; Rise of Baa's runtime spawns become authored posts
   in map scripts; the class pack's dagger retagging becomes a `wield` rule.

## Phases

| Phase | Content | Depends on | Size |
|---|---|---|---|
| H0 | Decisions D1-D8 below; id allocation; layer mechanism in `RulesetSelection` and the Rules panel | — | S-M |
| H1 | Mutators: difficulty, experience/gold scaling, density on spawn points, boss affixes, presentation, co-op | H0 | L |
| H2 | Density for placed groups indoors and outdoors with collision checks and existing reserves | H1 | L |
| H3 | Rise of Baa content layer: cult and corrupted families, occupation overlays, plague, texts; models per MODELS_3D | H0, H1; H2 for its higher levels | L |
| H4 | Class engine work: class/skill registries, rules add-on stages, ability slot, class summons, auto-promotion | H0 | L |
| H5 | Class content: the Summoner and its Summoning school, the Jarl (Runes page), the Barbarian (rage, Fury page), the Marksman (bow or blaster only, the pack's Artificer); the Witch and a hex school only if these land | H4 | L |

H1 and H2 are implemented for both rulesets in all six worlds. H3 covers MM6–MM8. It shares its cult models with the Kreegan
campaign (`devdocs/kreegan/v1/BATTLES.md` uses Baa priests and the cult's temples; its item E27 rolls "Baa's people" on
fallen maps), so build those models once for both.

## Ids

Allocated here so the layers can be checked like worlds and rulesets (`idRanges` in `layer.yml`).

| Domain | Range | Nearest taken |
|---|---|---|
| monsters | 14000-14999 (Rise of Baa) | Kreegan 13000-13999 (planned), Kore 12000-12999 (planned), Xeen 11000, Hesper 10000-10999 |
| qbits | 123000-123999 | Kreegan 122000-122999 (planned), Hesper 120000-120999 |
| npc topics | 54000-54999 | Kreegan 52000-53999 (planned) |
| classes | 70 and up, kinds 22 and up (class pack) | MAW 53-64 kinds 17-20, Kreegan 65-69 kind 21 (planned) |
| skills | after the registry work of H4 | 44-47 MAW, 48 Implants, 49 Arcane; Kreegan's planned 49-51 already clash with Arcane |
| character_data rows | after Kreegan's 83+ | Lizardfolk 79-82 |

## Decisions for the user

| # | Question | Recommendation |
|---|---|---|
| D1 | Home for the three: new-game layers in `RulesetSelection` (this plan), named mods, or rulesets | Layers; named mods lack save records, `requires` and localization |
| D2 | Rise of Baa: keep its premise (an occupied, plague-ridden Enroth, Antagarich and Jadame) as an optional layer | Implemented as a scenario with the full fantasy roster, omitting the droids |
| D3 | Mutator bosses under MAW: replace MAW's bosses, add to them, or off | Off preserves native behavior. Other settings select the frequency for both rulesets; Standard rolls Doomfall’s powers, MAW its own (2026-12-18) |
| D4 | Density: offline reserves only (safe, MAW's rule) or also a runtime clone fallback for maps without a reserve | Use available reserves and collision-checked new spawns elsewhere |
| D5 | Class pack scope | **User, 2026-12-10:** quality over quantity. The Summoner with a new Summoning school; maybe the Witch later with a hex school; no other pack class. **User, 2026-12-11:** the Jarl and the Barbarian added after a Discord request, each with its own ability page; the Marksman (the ultimate archer, no magic) (CLASSES.md, "Scope") |
| D6 | The class pack's changes to standard classes (dodge, thieves, wisp, promotions) | Dropped with the rest of the pack's classes (CLASSES.md, "Scope") |
| D7 | Look of new monsters and classes: follow Maestro's art, or design our own | Follow Maestro's art (agreement on record); our own design only for sets that are not his |
| D8 | Text: rewrite NPC dialogue for Rise of Baa, or only add new lines | Overlay rows for about 42 records plus new lines, through `tr()` and table localisation |

## Status

[Doomfall](MUTATORS.md) and [Rise of Baa](RISE_OF_BAA.md) work under both rulesets. See [Game modes](../GAME_MODES.md) for the content layers.
