## 1. First-round findings in your area

`Mods.cpp` refers to `openyamm-studio/core/Mods.cpp`, `registry/` to the sibling `openyamm-mods` repository, and `example/` to `examples/mods/bloodmoon_isle/`.

- **R3#1 / R2#2 / R4#4 — Partly fixed.** Optional listings work in `ContentModInstaller.cpp:1536–1576`, `registry/tools/registry_lib.py:611–619` and `tools/mod_submit.py:163–173`. Review and translation tooling still fail below.
- **R3#2 — Fixed.** `openyamm-studio/tests/ModPathTests.cpp:90–114` checks `fc_trader` with and without its required mod.
- **R3#3 / R4#2 — Fixed.** Explicit domains and registry allocations in `Mods.cpp:5942–6024` and `registry/tools/registry_lib.py:731–780`.
- **R3#4 — Partly fixed.** The scaffold stages records and passes the mount to both builds (`Mods.cpp:5552–5566`). The written workflow still puts records too late.
- **R3#5 — Fixed.** `Mods.cpp:537–565` reads contributed numbers. `MAPS.md:56` includes the mod and projects.
- **R3#6 / R2#5,#6 / R5#5 — Made worse.** Studio generates dependencies, save and reload. The registry cannot consume its output.
- **R3#7 — Fixed.** Copied outputs receive hashes and pre-write ownership checks (`Mods.cpp:1410–1462`, `ModPathTests.cpp:369–391`).
- **R3#8 — Fixed.** Absolute scenario paths, game destinations and interactive launch flags corrected in `MAPS.md`, `RULESETS_MAW.md` and `MAP_FINISHING.md`.
- **R3#9 — Fixed.** `MAPS.md:95–105` uses the outdoor generator implemented in `cli/QueryCommands.cpp:734–809`.
- **R3#10 — Partly fixed.** The local mount recognizes inherited geometry. The release audit loses that information.
- **R3#11 — Partly fixed.** Index rebuilding, Python dependencies and donor-file checks improved. Astra still imports private files.
- **R3#12 — Partly fixed.** Version precedes final tests and ZIP size is enforced (`README.md:186–191`, `Mods.cpp:6411`). The installed ZIP remains untested.
- **R3 missing `.gitattributes` — Fixed.** `Mods.cpp:5457–5464` and `example/sync_demo_repo.sh:43–45`.
- **R2#3,#4 — Fixed.** `registry/REVIEW_AGENT.md` sections 1, 4 and 8 distinguish the three results and identify the authoritative Lua contract.
- **R4#10 — Partly fixed.** Both packing routes check bake freshness. The generated script skips missing source bakes.
- **R5#7,#8,#10 — Fixed for the example reward.** `tests/scenarios/mods/bloodmoon_isle.yml:178–213` checks exact gold, items and persistence.

## 2. New findings

### 1. Registry gameplay review cannot start — blocker

`Mods.cpp:5169–5218` creates `check_mods/` containing only `enabled.yml`. Actual packages are in `mods.extra`. `registry/tools/review_scenarios.py:48–70,136–144` opens `check_mods/<id>/mod.yml`. Every generated candidate fails before Standard or MAW runs. The translation workaround also omits the add-on from the generated extras.

Pass the actual review fixture explicitly, replace the generated mount configuration and assert every reviewed mod after reload. Test with real Studio output.

### 2. Registry rejects Bloodmoon Isle's music — blocker

`engine/ModFileRules.h:28–29,70–81` permits MP3s directly under `assets/music/`, capped at 24 MiB. `registry/tools/registry_lib.py:49–50,329–330` rejects every MP3. The next sync includes `bloodmoon_isle_moonrise.mp3`.

Implement the same path and size rules after stripping the optional archive root. Update `CONTRIBUTING.md:25` and test both archive layouts.

### 3. Bloodmoon Isle fails strict audit after packaging — blocker

`example/studio/isle/README.md:184–186` explains that five boat findings depend on `model_copies` in `bloodmoonisle.studio.yml`. `Mods.cpp:1114,1685` excludes that file. `registry/tools/review_mount.py:19–20,49–55` does not restore it. `core/Audit.cpp:401–423` promotes unrecognized pairs to errors under the mandatory strict audit.

Fix the boat geometry or preserve minimal provenance that the audit independently verifies against shipped faces. Test the extracted ZIP.

### 4. Translation maintenance can deactivate every translation — major

`Mods.cpp:3069–3126,4966–5006,5313` extracts English from the add-on's own tables, maps and scripts. Those are forbidden in an add-on. Valid entries consequently appear stale. Following the suggested `update --mod` command moves translated entries into obsolete entries (`tools/l10n.py:2333–2379`).

Extract from the target and write to the add-on. Refuse an unavailable target. Document a complete add-on and first-language command. Remove obsolete installer warnings in `registry/CONTRIBUTING.md:31–36` and `REVIEW_AGENT.md:198–206`.

### 5. Project previews lose staged records — major

`cli/Commands.cpp:859–880` rebuilds projects in `openTarget` without assigning `BuildOptions.mountRoot`. Direct builds do assign it. `OutdoorBuild.cpp:3203` needs that mount for custom sounds. The isle's four surf placements demonstrate the dependency.

Propagate the mount through project inspection commands. Move prerequisite records before map building in `modding/README.md:125–142`. Correct `example/studio/isle/README.md:140–142`, which omits staging and the mount.

### 6. Updates can ship old maps and lighting — major

`modding/README.md:200–202` repeats steps 7–14 after edits. None rebuilds changed projects. Even when repacking, `Mods.cpp:5577–5586` visits only existing source `.lighting` files. Removing one leaves its installed copy outside the freshness check.

Require repacking changed projects before final checks. Check expected bake paths whenever either source or installed lighting exists, as the example's `pack.sh:76–94` does.

### 7. Edited loading pictures can disappear from releases — major

`Mods.cpp:3775–3800` compares the two cooked profiles. Both can match each other while predating an edited PNG. `Mods.cpp:6377–6385` then excludes that PNG from the ZIP. `tools/cook_mod.py:509–525` already checks source freshness.

Compare the source hash whenever a loading PNG exists. Accept cooked-only installations. Test editing a PNG after cooking and immediately running `mod zip`.

### 8. Sound validation promises more than it checks — major

`AUDIO.md:93–96` promises clip validation. `Mods.cpp:4131–4171` resolves mod sound names from table rows without checking the corresponding mod WAV. The runtime checks the file in `SoundCatalog.cpp:666`. Removing the surf WAV can therefore survive Studio validation.

Share the runtime clip check. Also remove `evt.PlaySoundName` from `AUDIO.md:21`. The mod contract exposes `evt.PlaySound(number)`.

### 9. Walkable-decoration verification can check zero models — major

`TEXTURES_AND_PROPS.md:97–111,146` demonstrates engine installation and `cook_models.py --verify --only <path>`. The latter defaults to core assets, matches relative paths and succeeds with zero matches (`tools/cook_models.py:438–443,739–776`).

Show `install_model.py --mod "$D" <source.glb> --decoration`, the mod binding and verification with `--dev "$D/assets" --android "$D/cooked/android/assets" --only 'models/<name>.glb'`. Fail an explicitly selected empty verification.

### 10. Astra's worked rebuild still needs private donors — major

`MONSTERS.md:112–120` suggests redirecting the brief to available donors. The actual audition code imports `mm6_pfem_astra/scripts/source.py:8`, which directly loads the untracked `mm9_peasantf8_claude/source/mm9_lib/pfemale.glb`. The animation stage also names private clips.

Make donor selection configurable throughout the scripts and demonstrate a tracked donor build. Otherwise label this example non-reproducible.

### 11. The public template documents the wrong working tree — minor

`example/sync_demo_repo.sh:56–67` copies project instructions unchanged. `studio/house/README.md:83–95` and `studio/isle/README.md:135–143` address the core's example directories. Following them from a template can rebuild the wrong copy. `demo_repo/README.md:36–37` also retains the old Android model limitation.

Use repository-relative project paths and `OPENYAMM` for core tools. Describe Android verification separately from implemented cooking support.

### 12. Several documented commands still fail — minor

`modding/README.md:148` omits `script-reference --assets $A`. `MONSTERS.md:186` and `PCS_AND_PAPERDOLLS.md:162` omit required `mod check --assets`. `MOD_LUA_API.md:69` names nonexistent `mod texts`. `example/README.md:121` omits the mods root and layout for `enable`.

Correct these against `cli/QueryCommands.cpp:683–694` and `cli/Commands.cpp:4496,4555`. Use `mod pot` for extraction.

## 3. Approach

- Make the extracted release ZIP the common input to installation, strict audit and gameplay acceptance.
- Exercise the actual generated scaffold and synchronized template in a clean sibling checkout.
- Music and loading pictures have usable authoring recipes. Ambient sounds need earlier staging. Walkable props need a complete mod-specific example.
- Ordinary submission is understandable. Translation submission needs a worked target/add-on pair through publication and reload.
- Reconcile the capability summary with indoor additions, supported doll-slot artwork and the missing `music` and `player_bits` domains (`Mods.cpp:5362–5365`). The continent and co-op limitations remain appropriate.

## 4. Confidence

High for the documented workflow, generated scripts, command parsing, registry integration and example layout. I traced the next sync from its script. I skimmed rendering internals and unrelated engine fixes.

Read-only review. I did not build, run scenarios, synchronize repositories or test Android. The three release blockers are based on code inspection.