# Continuing an adventure across mod updates

Implementation notes, 2026-12-21. Save version 238 and content API 1.1. The examples describe the contract.
Run `python3 tests/scenarios/mods/mod_save_upgrade.py` for the cross-release scenarios.
[Named mods](../NAMED_MODS.md) documents the running game. This extends the [content mod design](CONTENT_MODS.md)
for single-player format 2 gameplay mods.

**Let a player continue on an author-approved newer release, keep a way back, and use the game's existing
rebuild and refill rules on each map.** Installing an update changes no save and starts no respawn clock.

## The player's experience

Mira plays The Exiles 0.2.2. She empties a chest, kills one of two raiders, leaves a sword on the ground and
saves. The author ships five updates that change dialogue, sounds and balance. Mira installs 0.2.7 and restarts.
She selects her existing save.

> **Continue with The Exiles 0.2.7?**
>
> You saved with 0.2.2. The author supports this update. We'll keep a copy of your original save.
>
> **Continue and keep a backup** · **Restore 0.2.2** · **Cancel**

The chest stays empty, the sword stays where she left it and one raider remains. Killing it awards the quest
credit once. The next ordinary save records 0.2.7. Loading that save again needs no confirmation.

Use one decision for the entire mod set. Show the versions changing and any known map consequences. For example,
“The castle has been rebuilt. You'll start at the entrance. Items left on the floor may be lost.” If other maps
will be checked later, say so. Never promise that all visited maps will survive on the strength of the save summary.
For an unavailable release offer **Find original version** with the actual recovery options.

Three useful precedents are
[OpenTTD's oldest compatible release](https://newgrf-specs.tt-wiki.net/wiki/NML%3ABlock_syntax),
[Factorio's option to recover exact versions](https://wiki.factorio.com/Installing_Mods) and
[SMAPI's automatic backups](https://github.com/Pathoschild/SMAPI#readme). Here the backup belongs to the upgrade
itself because testers may cross several releases in one day.

## What the author promises

Excerpt from the **new** release's `mod.yml`. Versions and content in the examples are illustrative.

```yaml
format: 2
id: the_exiles
name: The Exiles
version: "0.2.7"
api: "1.1"
save_schema: 1
compatible_from: "0.2.2"
```

- `version` identifies immutable release files. `api` says which engine features are needed. The new keys need
  content API 1.1 so an older browser can flag an unsupported release.
- `save_schema` identifies the meaning of campaign data. Keep it when the same numbers still mean the same
  quests, items, people and variables. Raise it when old campaign state needs conversion. A bump blocks old
  saves until an explicit migration exists.
- Optional `compatible_from` promises a direct upgrade from **every** earlier version at or above that minimum
  within the same schema. Without it require the exact release, including for all existing manifests.
  This lets a frequently updated mod keep the same minimum for months. A list of every patch is unnecessary.
- Parse the floor with `parseContentModVersion`. Require a valid, strictly older version. Reject the new keys
  on translation add-ons. Keep translations outside gameplay comparisons as today.

| Saved | Mounted | Decision |
|---|---|---|
| 0.2.7 | Identical release | Load normally. |
| 0.2.2 or 0.2.6 | 0.2.7 with floor 0.2.2 | Offer the upgrade even offline, without installing intermediate releases. |
| 0.2.9 | 0.2.10 with the same floor and schema | Offer it. Compare dotted numbers numerically. |
| 0.2.1 | 0.2.7 with floor 0.2.2 | Offer exact restore. Never infer compatibility through 0.2.2. |
| 0.2.7 | Different files under 0.2.7 | Refuse. A spelling change such as 1.2 to 1.2.0 cannot qualify as an upgrade. |
| 0.2.8 | 0.2.7 | Restore 0.2.8 or open an older save with its releases. |
| Schema 1 | Schema 2 with a matching floor | Refuse. Explain which release the save needs. |

If 0.2.4 shipped broken state, set the floor to 0.2.5 only if all saves from there are safe, including saves
continued from 0.2.4. Otherwise withdraw the promise until repaired. Give independent forks distinct IDs.

**Numbers that must move.** A newer release may give its NPC topics other numbers and name the old block in
`renumbered` (content API 1.3, 2026-12-28): [when numbers clash](../modding/README.md#when-numbers-clash-or-a-block-is-full).

**Two mods must work together.** Suppose Bridge requires The Exiles below 0.2.6. Installing The Exiles 0.2.7
alone cannot upgrade that campaign. Explain the dependency and offer the original set. A compatible Bridge
update can solve both in one step. Never silently omit a refused mod.

## Deciding whether to load

Use a single comparison in [ContentModSelection](../../game/content/ContentModSelection.cpp) for the Load
screen and `GameApplication::contentModLoadProblem`. Give each save one of three outcomes.

1. **Exact.** Keep today's equality checks and fast path. Preserve the stored identity for archive lookup.
2. **Upgrade available.** Compare gameplay IDs **in order** before comparing individual releases. Each pair
   must be exact or satisfy `floor <= saved < mounted` with equal schema. Read permission from the mounted
   manifest. Check order even when versions differ. A reorder and a version change can happen together.
3. **Blocked.** Name all obstacles and the action that resolves each. Missing, added or reordered gameplay
   mods, downgrades and undeclared differences require exact restore. Keep the author's same-version
   `allow_changed_mods` switch separate. Never combine that override with a release upgrade.

Save version 236 has the mod record and 237 includes it in the summary. These already support a preliminary offer.
On confirmation reread the selected save and recheck the active files. Discard stale consent if either side
changed. Validate the full record, existing assignments, dependencies, API and Lua requirements, world,
scenario, ruleset, required package schemas and persistent references against the **target** tables. Check
the current map and saved destinations. Stop before replacing the running party or switching worlds on failure.

In [GameApplication](../../game/app/GameApplication.cpp), validate the candidate tables and map before
committing a switch. Check `validateRequiredContentPackages` again against the live tables. Use the same
decision for Load, Continue, quickload, startup saves and automatic reload after defeat. A path without a
confirmation UI should select the save in Load or return an explicit refusal in headless mode. Test harnesses
must opt in explicitly. Keep co-op's current restrictions.

For new saves record the original mod owner for persistent numeric references where today's save only lists
the set of packages. Compare by domain and number against the target. For example, if A and B both supply
gear, B must never inherit A's ring 14502 while both mods remain on. Include these ownership records in
the versioned save change below, bound and validate them, and keep symbolic assignments separate. For
legacy saves use all available evidence and the author's promise. A known conflict always blocks the load.

## Keeping a way back

1. After validation and consent, copy the exact source bytes to a temporary file beside the saves. Verify the
   copy against the bytes approved for loading. Publish it under a new protected name such as
   `saves/preupgrade_<unique>.oysav` before
   gameplay can autosave. Reuse an identical recovery copy on retry. A failed copy, full disk or cancellation
   leaves the original and the running adventure alone. Copying costs no MAW food and records no save action.
2. Keep the playthrough ID and its lifetime statistics. Show recovery points in their own section under the
   adventure. Exclude them from Continue, newest-save shortcuts, rotating slots and all overwrite targets.
   Allow deliberate deletion with a warning and show disk use. The original slot remains unchanged by loading.
3. Keep recovery points visible to [the mod archive](../../game/content/ContentModArchive.cpp). Its scan sees
   top-level `.oysav` files. A backup can therefore keep a whole release on disk. Group repeated updates and
   deduplicate identical saves. Let players decide when to release the last copy.
4. Keep **Restore original versions** available even for an eligible upgrade. Reuse the exact restore plan,
   including the installed folder, previous version, archive and optional registry download. Verify the actual
   release against the saved gameplay fingerprint. The ZIP checksum measures a different thing. If someone
   manually replaced the old folder and no release is available, tell them they may need the original files.
   A backup protects progress but cannot recreate missing assets.

**Rollback example.** Mira plays five more hours on 0.2.7 using only autosaves, then restores 0.2.2.
Both versions share the same playthrough's rotating slots. Before switching releases, protect the newest
progress that would otherwise exist only in those slots. Also guard the last cross-version slot against
rotation after a manual switch. After restart select the matching recovery point. Mira can resume either
timeline by pairing its save with its releases. The five newer hours stay on 0.2.7.

## One map decision on entry

Keep [saved map identity and progress carry](../SAVED_MAP_STATE_IDENTITY.md) in
`GameApplication::buildSelectedMapRuntime`. Check the composed map with the saved Doomfall density first.
Treat the state of each map instance separately. Do this on load for the current map and on entry for others.
Avoid loading every dungeon while browsing saves. During upgrade confirmation, report known revision
changes for visited maps and explain the risk of additional layout changes discovered on entry.

| State on entry | Existing path to use |
|---|---|
| Never visited | Build from current content. |
| Local state still fits and layout matches | Keep the snapshot eligible for ordinary play. Check refill below. |
| Local state still fits and the outdoor map only gained buildings at the end | Extend face attributes as today. Still check refill. |
| Layout no longer fits or local state is incompatible | Run the existing rebuild once. Discard only that snapshot. |
| Kept snapshot with a timed or forced refill due | Use ordinary ruleset refill, including placements exempt from refill. |
| Kept snapshot with no refill due | Restore the saved encounter, chests, variables, timers and position as usual. |

A rebuild preserves exploration where possible. It carries eligible kills when no refill is due or forced and
no death hooks require the encounter to run again. Keep the existing matching exclusions for unique monsters,
NPCs and summons. Do not replay experience or kill events. If a refill was due, suppress kill carry and
populate once. Preserve arena, MAW instance and other special rules. A version bump never forces a refill.

**A rebuild can empty a player's storage.** Doors, chests, floor items, local variables and timers can all be
lost or recreated. A player loading inside starts at the authored start point. Ordinary travel still uses the
current destination. Party inventory, campaign flags, journal and unrelated maps survive. One town has one
shared snapshot, so a change by one mod can affect every mod there. Warn about this before approval and name
each actual reset on entry. Don't offer a switch that silently resets every map with an edited file.

### When the same layout means something different

Use one optional manifest dictionary so a map-bound script can declare a local change even without a
`maps` operation. Keys are canonical map filenames for maps the mod owns, adds to or explicitly scripts.
Reject duplicates, unknown targets and nonpositive revisions. Omitted entries start at 1. Keep raised values
in subsequent releases, including releases with no further changes to that map.

```yaml
map_state_revisions:
  exiles_castle.blv: 2
```

For example, the castle used local variable 12 for a lever. It now stores a puzzle step. Revision 2 rebuilds
the castle on next entry. A dialogue correction keeps revision 2. A consumed key must remain useful through
a permanent quest flag that opens the gate again. Guard one-time rewards the same way. If the author cannot
reconstruct a playable state, require a schema bump or migration.

Store two facts beside each indoor and outdoor snapshot's `mapLayoutIdentity` in save version 238.

- A deterministic signature of the contributing mod IDs and their **non-default** revisions for this map.
  The empty set is the legacy baseline. Changing one contributor must still count when another has a higher
  revision. Check it before either keep path, including the outdoor building exception.
- A separate optional signature of the ordered, persistent mod placements after composition. Include owner,
  stable addition ID, kind, assigned event and kill group, actor slots and monster identities, chest slots and
  pickup keys where relevant. Use the actual assignments from `numberContentModMapAdditions` and
  `appendContentModAdditionRecords`. Ignore dialogue, art, sound, loot values and other balance numbers.
  A known mismatch disallows both keep paths. Keep the global `LayoutIdentityAlgorithm` unchanged.

Capture these facts with the live map. **Never stamp untouched snapshots when saving elsewhere.** A dungeon
last visited on 0.2.2 stays at revision 1 when Mira saves in town on 0.2.7. On 0.2.9 the dungeon reaches
revision 2 exactly once. A second visit restores it normally. A rift's snapshot is independent.

Older saves lack the ordered placement signature. Preserve that unknown value until the map is visited.
For these saves use the existing layout check, baseline revision and the author's explicit promise. Require
authors to raise the revision for incompatible old ordering even when a newer engine could detect it. Never
reset a map merely because its old signature is absent. Exact loads of legacy saves must keep working.

### Examples that constrain the design

| Change | Expected result |
|---|---|
| A WAV, a translated line or a texture changes | Keep map progress. Translation-only packages already stay outside save identity. |
| Loot weights or encounter balance changes | Leave materialized loot and existing encounters to the normal snapshot rules. Use the new tables for fresh rolls. |
| A model changes appearance versus a new placed statue | The first keeps the layout. The second may change decoration indices and rebuild the town. |
| A new dungeon opens through a new entrance | The dungeon is fresh. Check the entrance's host map separately. |
| Two quest monsters swap order with the same actor count | Their kill groups can now refer to the wrong actors. Detect the binding change and rebuild safely or withdraw compatibility. |
| Mod A inserts an entrance ahead of mod B's chest | B's event 62000 can shift even though B never changed. Compare the combined order. |
| A Lua typo is fixed | Keep state. Preserve timer and observer identity. A stopped alarm must stay stopped. |
| A global script reuses a campaign flag for another quest | Reject the upgrade. A map reset cannot repair campaign state. |
| A beacon targets a room removed by a rebuild | Prevent recall to obsolete coordinates, including when recall itself enters the map. |

For the last case, [Lloyd's Beacon](../../game/party/PartySpellSystem.cpp) carries coordinates across worlds.
When a layout rebuild invalidates them, clear affected stale beacons and notify the player. If a recall is
already in flight, land at the map start. Keep unaffected beacons. A local script revision alone does not
move walls. Block unsupported structural upgrades until destination safety is covered.

**Timer example.** [The sandbox](../../game/events/ModLuaSandbox.cpp) allocates observer event numbers in
registration order. Inserting a daily greeting before a daily gate alarm can change which event inherits
the alarm's saved schedule. Keep the existing registration order and append the greeting. Check the result
against [timer reconciliation](../../game/events/ScriptedEventTimer.cpp). If the old timer now means something
else, use a local revision for an isolated map or a schema change when the effect spans the campaign.

## Author workflow and release checks

Compare the **packed outputs** using [Studio](../../openyamm-studio/core/Mods.cpp).

```sh
oymap mod check /work/exiles/mods/the_exiles --assets assets_dev --against /work/releases/0.2.2/the_exiles
```

Run it for the floor and previous release locally. The registry review fixture compares every published version
covered by the promise within the schema. Check the current selection together when dependencies contribute
to the same map. Keep release checks independent of a player's access to old ZIPs.

- **Block the claim** on removed persistent records, shifted ownership, changed map filenames or numbers,
  abandoned reserved IDs or a dropped revision. Use `contentModFixedClaims`, ranges and Studio's ID locks.
  Retire an item by removing future drops while keeping its definition. A broken claim can still ship as
  an incompatible release.
- **Report for review** changes to Lua, aliases, timer registration order, map layouts and placement bindings.
  Compare stable IDs, never translated names. Explain which map can reset and which other contributors share it.
  Require a revision for an incompatible change hidden from the normal layout check.
- **Play the old save.** Two item definitions can exchange meanings without changing either number. A script
  can repurpose a flag with no table change. The save's symbolic assignment list is currently unused for fixed
  records. Even a clean comparison cannot prove intent or authenticate an unknown private fork.

## Delivery and acceptance tests

Ship eligibility, recovery and map safeguards together. Keep the first release focused on continuing the same
ordered gameplay mods. Defer scripted migrations, adding or removing gameplay mods mid-campaign, and co-op.
Trying a different selection should leave existing adventures available through exact restore.

1. **Manifest and selection.** Update the reader, [schema](../../openyamm-studio/schema/mod2.schema.json),
   Studio, registry validation, submission checks and author docs together. Cover the decision table, changed
   order plus changed versions, missing dependencies and debug overrides in `ContentModSelectionTests.cpp`.
2. **Load and recovery.** Exercise saves from versions 236 and 237, early target validation, full disk, stale
   confirmation, repeated loads, rollback after autosaving, protection from overwrite and archive pruning.
   Extend `ContentModArchiveTests.cpp` and
   [the MAW failure scenario](../../tests/scenarios/mods/content_mod_maw_failure.yml).
   Assert the original bytes and live party survive refusal.
3. **Persistent references.** Check carried, stored, dropped indoor and outdoor items, shop stock, followers
   and rewards waiting for bag space. [SaveGame](../../game/maps/SaveGame.cpp) serializes `waitingGivenItems`
   and `persistentSaveItemIds` includes them. Validate missing IDs on upgrade without demanding metadata that
   legacy writers omitted. Test two mods trading ownership of the same number even when both remain installed.
4. **Map behavior.** Extend [rebuilt maps](../../tests/scenarios/release/rebuilt_map_save.yml) and
   [beacon recall](../../tests/scenarios/mods/content_beacon_defeat.yml). Cover a party saved inside, a consumed
   key, changed revision with outdoor building extension, due and forced refills, death hooks, skipped releases,
   separate instances, and an untouched control map.
5. **End to end.** Use two actual releases in separate launches with the same isolated saves. Start from
   [the existing Evenmorn fixture](../../tests/scenarios/mods/content_map_operations.yml). Loot `sea_chest`,
   collect `beached_sword`, kill one raider and save. Update text and sounds, load and verify one survivor,
   empty chest, no second sword and QBit 142101 still clear. Kill the last raider for credit, save and reload.
   Repeat with a changed dungeon and unchanged beach, then restore the original release and original save.
   Run the supported cases under Standard and MAW, in party and solo play.
