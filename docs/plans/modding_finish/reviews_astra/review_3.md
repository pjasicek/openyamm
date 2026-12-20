## 1. Top findings

1. **Translation add-ons cannot be published — blocker.** The registry explicitly accepts translations (`openyamm-mods/REVIEW_AGENT.md:38`). Its checker requires `listing.yml` and a preview (`tools/registry_lib.py:442–457`). The game rejects every add-on file except `mod.yml` and its catalogues (`game/content/ContentModInstaller.cpp:966–999`). `mod_submit.py:126` also requires the listing. Allow listing metadata and pictures in translation add-ons without exposing them as gameplay assets. Test the complete submission and installation path.

2. **Studio rejects the project's own two-mod example — blocker.** `fc_trader` legitimately adds a door to Bloodmoon Isle (`tests/scenarios/mods/fixtures/content_two_mods/fc_trader/mod.yml:35–40`). `openyamm-studio/core/Mods.cpp:3467–3491` checks overlay targets against shipped map files only. Travel destinations also exclude required mods' maps. The registry requires a clean Studio check. Resolve maps from the complete selected dependency set. Add this existing fixture to Studio's tests.

3. **Unused ID reservations cause avoidable incompatibilities — major.** `docs/modding/README.md:107–113` says unused blocks cost nothing and recommends keeping them. The game reserves every block, including holes (`ContentModSelection.cpp:277–296,783–786`). Studio allocates all 14 domains from the same hash (`Mods.cpp:3874–3902,4253–4293`). For example, independently scaffolded `golden_isle` and `white_isle` both request NPCs 25800–25849, even if neither adds NPCs. Keep unused suggestions outside the released manifest. Check allocations against registry entries before publication.

4. **The generated build script cannot reproduce the demonstrated workflow — major.** `Mods.cpp:4052–4062` validates projects without staging the mod's records. The public example injects that missing step using `sed` (`examples/mods/bloodmoon_isle/sync_demo_repo.sh:45–54`). Its dungeon needs those records to resolve its monsters and boss name. Put staging in the scaffold, explain when records must precede map work, and test a freshly generated repository containing a custom monster.

5. **Map numbering can reuse an existing ID — major.** `MAPS.md:51–56` omits `--mods` and `--mod`, selecting Studio's 9400–9999 band instead of the scaffold's 20000–32699 band. Even the root's better command misses existing format 2 rows. `Mods.cpp:505–555` reads legacy `map_numbers` and explicitly supplied projects. Format 2 forbids `map_numbers`. Read declared `map_stats` contributions and show how to include unfinished projects. Test successive allocations.

6. **The registry's prescribed review cannot run as written — major.** `openyamm-mods/REVIEW_AGENT.md:81–94` assumes `mod stage` installs maps. It writes composed tables only (`Mods.cpp:3787–3799`). The generated scenario uses the submitted folder's parent regardless of `--mods`, and contains no save/load (`Mods.cpp:3698–3739`). The desktop command passes `--isolated` directly to Python. Provide a tested review procedure using an assembled dependency fixture, actual map files, explicit save/load steps and the shell launcher.

7. **Repacking silently overwrites hand-written map files — major.** `NAMED_MODS.md:521–527` promises protection through pack markers. `Mods.cpp:980–995,1210–1251` checks only generated text entries. A hand-written `maps/<stem>.lua` or scene companion is overwritten through the separate copies loop without `--replace`. Track ownership of copied outputs too. Refuse unowned changes before writing anything. Direct authors to `scripts/` for additional handlers.

8. **Several documented playtests fail or terminate almost immediately — major.** `MAPS.md:117–121` and both example project READMEs pass relative scenario paths with `--user-data`. The game changes directory before opening them (`game/app/main.cpp:367,542`, `ScenarioYamlLoader.cpp:837`). Use absolute scenario paths. `RULESETS_MAW.md:90–91` omits the required `--map`, `--save` or `--menu`. The root and finishing player passes inherit a 15-second timeout (`tools/run_game.py:64–76`). Use `--visible --seconds 0` for interactive checks.

9. **The outdoor starting instructions copy dependencies the author does not own — major.** `MAPS.md:94–98` denies an outdoor creation command. `cli/QueryCommands.cpp:734–754,802–835` implements `new --kind outdoor`. Changing the four suggested fields in the isle leaves its custom Ghouls, dungeon destination and house 2001 (`studio/isle/project.yml:22–35`, `sketch.yml:186,235`). Start with the outdoor generator. Document the example as a more advanced reference.

10. **The example contradicts the mandatory finishing gate — major.** `MAP_FINISHING.md:17–21,136–142` requires zero errors. The isle README at lines 175–184 expects five errors and exit status 1 from the inherited boat. Registry review also requires zero errors. Fix the geometry or define a narrowly checked exception for inherited geometry. Have the example satisfy the actual release gate.

11. **The first art pass still depends on local state — major.** `texture_use.py:24–26,57–59,90–97` opens two ignored indexes without rebuilding them. Both texture guides omit `--rebuild-index`. The donor helper imports undeclared `pygltflib` (`clips_mm9.py:21`). The humanoid `libpath.sh:4–11` checks directory existence, although tracked `level_generation/creatures/ANIM_LIBRARY.md` creates that directory in public clones. Astra's `scripts/rebuild.sh:7` hardcodes Snap Blender and the 24 GB reserve wrapper. Add explicit prerequisites, check for actual donor files and provide a portable worked donor build.

12. **Release instructions leave the published version untested — major.** The root tests version 0.1.0, then changes it in step 11 (`README.md:152–179`). The scaffold's scenario still expects 0.1.0 (`Mods.cpp:4011`). ZIP creation does not repeat gameplay validation or enforce the registry's 512 MiB archive limit (`Mods.cpp:4439–4516`, `registry_lib.py:34`). Set the version before final checks, update assertions, and test the exact installed release ZIP before publishing.

## 2. Approach

- Make package X execute documented commands against a disposable sibling checkout. A path checker alone would miss most findings above.
- Give authors one working route for each supported feature. Move engine-development recipes into clearly separate sections. `TEXTURES_AND_PROPS.md:96–110` currently teaches an engine installation where authors need `--mod --decoration`.
- Describe `mod check` as structural validation. The root's claim at line 148 exceeds its coverage. Keep the game scenario mandatory.
- Correct the standalone `mod check` examples in MONSTERS and PCS to include `--assets`. Supply a language argument for the first `l10n.py update --mod` (`tools/l10n.py:2334–2338`).
- Link registry admission criteria before design. Authors should learn about rejected single tweaks and unregistered dependencies before paying for art.
- Generate the public template's project instructions for its actual layout. Its copied READMEs still operate on `examples/mods/bloodmoon_isle/` inside the core.

## 3. Missing from every plan

- A registry-wide allocation and conflict check available to authors before their first release, with guidance for resolving collisions after publication.
- Cross-platform byte preservation in generated mod repositories. Core `.gitattributes:6–7` protects example bytes. Neither the scaffold nor the public template carries that protection. Line-ending conversion can change save fingerprints (`NamedMods.cpp:906–948`).
- A release inventory that identifies obsolete generated files after renaming or removing a map. ZIP creation currently includes every remaining regular file.

## 4. Confidence

High for the scaffold, map allocation, dependency handling, packaging, launcher arguments, example layout and submission contradictions. I checked all eight modding pages and their local Markdown link targets. `TABLES.md` is absent and already planned under X.

I skimmed the deeper art pipelines and MAW implementation. This was a read-only review. I did not build, run the game, submit anything or exercise paid services.