## 1. Top findings

### 1. Joining an existing campaign can erase map progress — blocker

CI defines additive as no shipped-row patches and no map replacement. Bloodmoon Isle qualifies, yet its Evenmorn decorations change the saved layout identity. A reset discards doors, chests, floor items and map variables. Lua can also change existing campaign state.

**Evidence** — `MOD_CONTINENTS.md:237`, `game/maps/MapAssetLoader.cpp:4892–4897,5639–5645`, `devdocs/SAVED_MAP_STATE_IDENTITY.md:78–110`.

Restrict initial eligibility to demonstrably safe contributions. Check visited maps and saved instances, preserve existing assignments and order, migrate a copy, and test previously looted chests and completed quests. CI deserves a separate migration project.

### 2. Independently authored mods will collide unnecessarily — major

The modding root recommends keeping unused ID blocks because they supposedly cost nothing. Studio reserves 14 blocks per mod. The runtime rejects overlaps even in unused ranges.

For example, `silver_keep` and `moon_spire` independently select the same initial item block, 23200–23299. They also select the same topic and text blocks.

**Evidence** — `devdocs/modding/README.md:108–113`, `openyamm-studio/core/Mods.cpp:3874–3889,4253–4295,4391–4395`, `game/content/ContentModSelection.cpp:277–286`.

Respect the decision to defer symbolic IDs. Reserve only used domains, publish registry allocations, and check new claims before authors embed numbers in maps. Preserve released allocations and retired IDs.

### 3. Updates strand older campaigns after two upgrades — major

Saves require exact versions and fingerprints. Installing another update deletes the previous rollback folder. Removing a mod also replaces that folder. Browse selects the newest compatible release. A player with campaigns on three releases must recover older versions manually.

**Evidence** — `game/content/ContentModInstaller.cpp:1135–1146,1244–1252`, `game/ui/screens/ModsScreen.cpp:1575–1585`, `CONTENT_MODS.md:193–203`.

Add a save-driven recovery action that restores exact releases and ordering. Show affected saves before update or removal. Test A → B → C followed by loading A. Keep arbitrary migration deferred.

### 4. Registry translation add-ons cannot be installed — major

The review brief explicitly admits translation add-ons. Registry validation requires `listing.yml` and preview art. The installer refuses every file except `mod.yml` and translation catalogues.

**Evidence** — `openyamm-mods/REVIEW_AGENT.md` §2, `openyamm-mods/tools/registry_lib.py:443–447,507–508`, `game/content/ContentModInstaller.cpp:966–1005`.

Allow narrowly defined listing metadata and images outside the gameplay mount. Add a registry-to-game translation installation fixture, including an absent target.

### 5. The API compatibility promise lacks enforcement — major

The Lua plan promises required feature revisions and deprecation warnings. The manifest rejects any such declaration. `mod.supports` only handles optional features. Studio still emits calls outside the public contract.

**Evidence** — `MOD_LUA_API.md:68–74,88–106`, `game/content/ContentModManifest.cpp:356–362`, `MODDING_IMPLEMENTATION.md:366–371`.

Before freezing 1.0, define required revisions, validate them before activation, reject unsupported Studio wiring during export, and test unchanged older packages against later engines. Assign ownership for publishing the API range promised in `MOD_REGISTRY.md:81–89`.

### 6. Dependency compatibility stops at a minimum version — major

A mod requiring 1.2 accepts a breaking 2.0 release. Browse checks API and worlds without resolving dependencies. The registry review proposes comparing with every other registry mod, while Studio checks individual pairs and skips some dependent combinations.

**Evidence** — `game/content/ContentModSelection.cpp:564–623`, `game/mods/ModRegistry.cpp:728–775`, `openyamm-studio/core/Mods.cpp:3611–3648`, `openyamm-mods/REVIEW_AGENT.md` §5.

Support bounded version requirements. Preview the complete proposed selection, including dependency order and conflicts, before installation. Distinguish invalid packages from valid but mutually exclusive packages.

### 7. MT needs a platform and save-identity contract — major

MT specifies two texture profiles in one ZIP. Fingerprints currently hash the files served through the private mount. Platform-specific overlay selection could produce different fingerprints for the same release. Android also lacks registry transport and file installation through the Mods screen.

**Evidence** — `FINISH_PLAN.md:157–176,310–311,404`, `game/content/NamedMods.cpp:545–570,906–948`.

Define canonical package hashing independently of selected textures. Specify overlay precedence, source receipts and combined size limits. Test desktop-to-Android save transfer and document manual Android installation. Separate cooking support from browser parity.

### 8. DM overlooks an existing collision implementation — major

Studio already builds invisible collision BModels with proxy meshes, LOD support and placement transforms. DM proposes another implementation using synthetic runtime indices. Cooked navigation on BModelWorld maps iterates existing navigation references, so extra geometry alone will miss that path.

**Evidence** — `openyamm-studio/core/OutdoorDecorationCollision.h:54–72`, `game/outdoor/OutdoorPathfindingBuilder.cpp:397–439,498–514`, `FINISH_PLAN.md:178–190`.

Share collision extraction and placement. Use compiled geometry where possible. Specify runtime additions separately, including cylinder suppression, visibility changes, navigation and save reload. Two to three days is optimistic.

### 9. Continent composition has unresolved runtime semantics — major

The proposed format separates start and death destinations, but New Game currently reads `deathMap1`. Appending pedestal entries to the existing door table changes screen selection. MAW progress and experience also compare physical continent IDs directly, bypassing a bank helper.

**Evidence** — `MOD_CONTINENTS.md:89–114,230–237`, `game/app/GameApplication.cpp:17859–17878`, `game/tables/MergedBaseTables.cpp:1139–1158`, `game/rules/maw/MawProgress.cpp:76–93`, `MawMonsterRules.cpp:636–637`.

Implement and test distinct start destinations, a separate pedestal collection and consistent host-continent resolution before building the screens. CE's one-day estimate is unrealistic.

### 10. W can leave the public example using obsolete bake rules — major

The public repository's pack script comes from the Studio scaffold, with a staged-record modification. Changing the core example's script alone will miss it. Current scaffold staleness compares map bytes only. Scene, shadow-source and lamp changes can escape that check.

**Evidence** — `examples/mods/bloodmoon_isle/sync_demo_repo.sh:44–55`, `openyamm-studio/core/Mods.cpp:4070–4089`, `tools/lighting/stale_bakes.py:46–69`.

Reuse dependency tracking across both pack routes. Test an unchanged map with changed lighting inputs. Verify equivalent release contents from clean checkouts of both repositories.

### 11. Registry publishing becomes increasingly expensive and fragile — major

Each publication downloads and validates every historical ZIP. One unreachable release can stop publication. The game caps the index at 4 MiB and releases at 256 per mod. The registry entry schema has no corresponding release-count limit.

**Evidence** — `openyamm-mods/tools/build_site.py:43–53,74–97`, `game/mods/ModRegistry.h:23`, `ModRegistry.cpp:20–21,389,453`.

Cache approved metadata by digest, validate publication against client limits, and separate historical release lookup before the catalogue reaches those limits.

## 2. Approach

- Refresh `HANDOFF.md` first. It still queues completed Q–U and RG3 work. Record V's actual publication status across all three repositories.
- Freeze the supported API and save recovery rules before further public releases.
- Finish W and MT before producing the definitive example fixture. Run Y against that exact ZIP.
- Split Y into compatibility, packaged-runtime and regression checks. Its current medium estimate overlooks unresolved implementation work.
- Give every unfinished step 8 row an owner or explicit deferral. Voices, item sets, projectile bindings and several Lua operations remain outside the package schedule.
- Build a minimal continent fixture before CG's five-town example. Prove travel, death, MAW and reload with it.
- Re-estimate wave 8 after that fixture. Four agent-weeks looks optimistic, especially with CI included.
- Let X generate reference material continuously. Keep final editorial review separate.

## 3. Missing from every plan

- Per-campaign mod profiles with exportable exact selections.
- A registry withdrawal mechanism covering cached listings, unsafe releases and player warnings. Existing takedown instructions cover mirror removal.
- Explicit mod ownership transfer and abandoned-project succession.
- Localized registry listings, including language availability and fallback.
- Mod-specific settings with declared defaults and save-impact rules.
- Modded startup, memory and frame-time budgets. Include large selections and Android.
- Crash recovery that can start with mods disabled, plus an opt-in diagnostic report identifying active releases and recent script failures.

## 4. Confidence

High on the planning contradictions, ID allocation, save restrictions, translation packaging and existing collision paths. I checked the relevant implementation and both adjacent repositories. I calculated the collision example independently.

I skimmed individual Lua bindings, rendering details and MAW's wider combat hooks. The review was read-only. I did not build, run tests, launch the game or verify live registry deployments.