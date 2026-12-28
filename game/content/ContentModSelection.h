#pragma once

#include "game/content/ContentModManifest.h"
#include "game/content/ContentModTables.h"

#include <compare>
#include <cstdint>
#include <functional>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
struct ModLuaApi;

// The selection of content mods (mod.yml format 2) a game plays (docs/plans/MODDING_IMPLEMENTATION.md, "ID
// ownership" and step 2): which of the enabled mods are on together, and which numbers each owns. Reading a mods
// folder (readNamedModCatalog) only discovers; this decides, against the worlds that are mounted and every number
// the game, its worlds, rulesets, layers and overlay mods keep for themselves. Shared by the game and Map Studio.

// An inclusive block of numbers an owner keeps in one lookup, unused numbers included.
struct ContentIdReservation
{
    // "world mm9", "ruleset maw", "layer rise_of_baa", "mod legacy".
    std::string owner;
    // Canonical (canonicalContentIdDomain); a domain this build does not know keeps its own spelling.
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;
};

// One fixed number a mod takes in a lookup: a number its files embed, which no later step can change.
struct ContentIdClaim
{
    std::string domain;
    uint32_t id = 0;
    std::string mod;
    ContentModSource source;
};

// A reservation in its lookup's canonical domain; both spellings of the placed-name domain are one lookup.
ContentIdReservation contentIdReservation(
    const std::string &owner,
    const std::string &domain,
    uint32_t begin,
    uint32_t end);

// A table of the game whose rows are the game's own records of one lookup: award 1 of english/awards.txt, item 5 of
// items.txt. A mod's range reserves unused numbers; it never takes one of these (review R1#3).
struct ContentShippedIdTable
{
    std::string domain;
    // "engine/data_tables/items.txt".
    std::string path;
    // The cell that holds a row's number.
    size_t idColumn = 0;
};

// Every table whose numbers a mod's ranges must keep clear of: the tables mods add numbered records to (the catalogue's
// descriptors with an id domain) and the journal's awards and autonotes, which a mod's scripts may write.
const std::vector<ContentShippedIdTable> &contentShippedIdTables();

// The numbers `rows` hold in the table's id cell as reservations of "game <file name>": consecutive numbers are one
// block, and the numbers between blocks stay free. Rows without a whole number there (titles, headers) are skipped.
void reserveContentShippedIds(
    const ContentShippedIdTable &table,
    const std::vector<std::vector<std::string>> &rows,
    std::vector<ContentIdReservation> &reservations,
    const std::string &owner = {});

// The reservations of every table of contentShippedIdTables() (of `domains` only, when it names any), each read
// through `readText` (the text of "engine/data_tables/items.txt", or nullopt when the game has no such file, which
// reserves nothing). False with the reason when a table that exists cannot be parsed. The game calls it for the
// mounted files (collectNamedModResolveContext); an editor that builds its own ContentModSelectionContext calls it with
// a reader of its asset root and adds the result to the context's reservations.
bool collectContentShippedIds(
    const std::function<std::optional<std::string>(const std::string &path)> &readText,
    std::vector<ContentIdReservation> &reservations,
    std::string &errorMessage,
    const std::set<std::string> &domains = {});

// The numbers a lookup can hold at all (its narrowest consumer), when this build knows them.
struct ContentIdLimits
{
    uint32_t minimum = 1;
    uint32_t maximum = 0;
};

std::optional<ContentIdLimits> contentIdLimits(const std::string &domain);

// The fixed numbers a mod's appended records take (a new map's number). A record whose number does not parse is left
// to the table's composition to report.
std::vector<ContentIdClaim> contentModFixedClaims(const ContentModManifest &mod);

// The references supplied by the new auxiliary tables. The writer owns each individual field, including
// a patch of a record from a required mod. The game checks actual records, Studio checks the mounted ranges.
std::vector<std::string> contentModLinkProblems(const std::vector<ContentModManifest> &mods,
    const std::function<bool(const std::string &, uint32_t)> &gameHas,
    const std::function<bool(const std::string &)> &gameMap,
    const std::function<bool(const std::string &)> &gameVideo);

// Why the mod's ranges and fixed numbers cannot stand beside the reservations and the claims and ranges of the mods
// already on, or empty. Each line names the lookup, the number or range, both owners and what to change. Checked in
// both directions: a claim inside a range, a range over a claim, two ranges, two claims. A lookup is compared only
// with itself: roster 401, award 401 and placed name 401 are three different things.
std::vector<std::string> contentModIdProblems(
    const ContentModManifest &mod,
    const std::vector<ContentIdClaim> &claims,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &earlierClaims);

// Why a mod's records that name another domain's numbers cannot stand, or empty: an item_effects row for an item
// outside the mod's items range, a kill_credits row for a map that is not one of the mod's new maps, a QBit that a
// kill credit or an addition's on_killed sets or clears outside the mod's qbits range, and an entrance to a house
// neither in the mod's houses range nor in a required mod's (`requiredMods`). Files that do not parse are left to
// their composition or loader to report.
std::vector<std::string> contentModOwnedRecordProblems(
    const ContentModManifest &mod,
    const std::vector<const ContentModManifest *> &requiredMods);

// The names a mod's icons (assets/icons/ and assets/icons_x2/, by file stem in lower case) may have, one rule for the
// game and `oymap mod check`: `<mod>_<name>`, or a portrait `npc<number>` (at least four digits, as the game draws
// npc%04u) under a number inside the mod's own idRanges npcs, which no other mod's range overlaps. Empty when the stem
// may stand; otherwise the reason. That no icon of the game or of another mod has the name is checked against the
// mounted files apart.
std::string contentModIconNameProblem(const ContentModManifest &mod, const std::string &stem);

// The icon an outdoor map a mod adds (kind new) shows on the minimap when its scene names none: `<mod>_<map stem>`,
// lower case (`bloodmoon_isle_bloodmoonisle` for bloodmoonisle.odm).
std::string contentModMinimapName(const std::string &modId, const std::string &mapFile);

// Why the minimap_texture a mod's new outdoor map's scene names cannot stand (not one of the mod's own icon names), or
// empty (also for no name).
std::string contentModMinimapProblem(const ContentModManifest &mod, const std::string &minimapTexture);

// What a selection is resolved against.
struct ContentModSelectionContext
{
    // The mounted worlds' ids.
    std::vector<std::string> worlds;
    // False when the worlds are not known (a catalogue read without the game's files): `worlds` is not checked.
    bool worldsKnown = true;
    std::vector<ContentIdReservation> reservations;
    // Installed mods that are not candidates, for a requirement's message: off, or a format 1 mod.
    std::vector<std::string> installedOffIds;
    std::vector<std::string> overlayModIds;
    // The ids of the game's own packages (worlds, rulesets, layers): a mod with one of them is refused, because its
    // qualified keys would read as the game's.
    std::vector<std::string> packageIds;
};

// What the player is told of a mod that is refused or waits (bug B13 of the modding review): a code that names one
// sentence of the Mods page, which translates it, and the values it names (`mod`: a mod's id, which the page shows by
// its name). The English `reason` beside it is the detail for the log and `oymap mod check`; no player text is built
// from it.
using ContentModProblemArgs = std::vector<std::pair<std::string, std::string>>;

namespace ContentModProblemCode
{
// The mod's id is one of the game's own packages.
inline constexpr const char *PackageId = "package_id";
// {api}: the content API it needs; {game}: the one this game provides.
inline constexpr const char *Api = "api";
// A table, an operation or a field this game does not take.
inline constexpr const char *Tables = "tables";
// Not given since the game runs mods' scripts (the mod Lua API 1.0); the Mods page still has its sentence.
inline constexpr const char *Scripts = "scripts";
// {world}: a world the game does not have.
inline constexpr const char *World = "world";
// {mod} {version}: a mod it requires is not installed.
inline constexpr const char *RequiresMissing = "requires_missing";
// {mod}: a mod it requires is installed and off.
inline constexpr const char *RequiresOff = "requires_off";
// {mod}: a mod it requires is a format 1 mod or a translation add-on, which cannot be required.
inline constexpr const char *RequiresKind = "requires_kind";
// {mod}: a mod it requires is listed after it.
inline constexpr const char *RequiresOrder = "requires_order";
// {mod}: its requirements and those of {mod} form a cycle.
inline constexpr const char *RequiresCycle = "requires_cycle";
// {mod}: a mod it requires is refused.
inline constexpr const char *RequiresRefused = "requires_refused";
// {mod} {version} {installed}: it needs that version of a mod or a later one.
inline constexpr const char *RequiresVersion = "requires_version";
// {mod} {version} {below} {installed}: it needs a version of a mod from {version} and below {below}; a later one is
// installed.
inline constexpr const char *RequiresVersionBelow = "requires_version_below";
// {limit}: more gameplay mods are on than a save can record; this one and the later ones stay off.
inline constexpr const char *TooMany = "too_many";
// {api} {game}: the mod Lua API version its scripts need (mod.yml lua_api) and the one this game has.
inline constexpr const char *LuaApi = "lua_api";
// {feature} {revision} {game}: a feature of the mod Lua API its scripts need at that revision; {game} is the revision
// this game has, 0 when it has no such feature.
inline constexpr const char *LuaFeature = "lua_feature";
// {mod}: its numbers clash with those of another mod that is on before it.
inline constexpr const char *IdClash = "id_clash";
// {mod}: it replaces an event that mod, on before it, replaces too (mod.yml replaces_events).
inline constexpr const char *EventClash = "event_clash";
// {owner}: its numbers lie in a block the game keeps (a world, a ruleset or a layer).
inline constexpr const char *IdReserved = "id_reserved";
// Its numbers do not fit this game (outside what a lookup can hold, outside its own ranges).
inline constexpr const char *Ids = "ids";
// Its records name numbers that are not its own.
inline constexpr const char *Records = "records";
// {mod}: a translation add-on that translates another add-on.
inline constexpr const char *TranslatesAddOn = "translates_add_on";
// {mod}: a translation add-on whose mod is refused, off or not installed; it waits.
inline constexpr const char *WaitsRefused = "waits_refused";
inline constexpr const char *WaitsOff = "waits_off";
inline constexpr const char *WaitsMissing = "waits_missing";
// Its mod.yml or files cannot be read as a mod (NamedMods).
inline constexpr const char *Manifest = "manifest";
// The mods that are on do not play together with the game's ruleset; all were put aside (NamedMods).
inline constexpr const char *Selection = "selection";
}

struct ContentModRefusal
{
    std::string id;
    // The English detail, for the log and `oymap mod check`.
    std::string reason;
    // The player's sentence (ContentModProblemCode) and its values.
    std::string code;
    ContentModProblemArgs args;
};

struct ContentModSelection
{
    // The gameplay mods that are on, in the enabled order. Translation add-ons are never here: they take no part in
    // order, ids or saves.
    std::vector<std::string> gameplay;
    // The translation add-ons whose target is on, in the enabled order.
    std::vector<std::string> translations;
    std::vector<ContentModRefusal> refused;
    // Translation add-ons whose target is not on: not an error, they wait.
    std::vector<ContentModRefusal> inactive;
    // The fixed numbers of `gameplay`.
    std::vector<ContentIdClaim> claims;

    const ContentModRefusal *findRefusal(const std::string &id) const;
};

// How the installed version of a required mod stands against one `requires` entry: nullopt when it fits, else the
// refusal (RequiresVersion below the least version, RequiresVersionBelow at or above `below`), without the mod's id.
std::optional<ContentModRefusal> contentModRequirementVersionProblem(
    const ContentModRequirement &requirement,
    const ContentModVersion &installed);

// Whether a set of installed mods satisfies the mod's `requires`, for a preview before anything is installed or
// switched (the Mods page's Browse tab) and for the selection itself: one refusal per requirement that is missing
// (RequiresMissing) or installed at a version outside its bounds, in the order of `requires`; empty when all fit.
// `installedVersions` maps a mod's id to its version. Order, cycles and refusals of the required mods are the
// selection's to say (resolveContentModSelection).
std::vector<ContentModRefusal> contentModRequirementProblems(
    const ContentModManifest &mod,
    const std::map<std::string, ContentModVersion> &installedVersions);

// Why this game's mod Lua API (`api`: modLuaApi(), game/events/ModLuaApi.yml) does not have what the mod's `lua_api`
// asks for, or nullopt: its version (same major, minor not above the game's) and each required feature's revision.
std::optional<ContentModRefusal> contentModLuaApiProblem(const ContentModManifest &mod, const ModLuaApi &api);

// Decides the enabled format 2 mods (`enabled`, in the enabled list's order). A gameplay mod goes on when this build
// plays its API version and takes its tables, has the mod Lua API its `lua_api` asks for, its worlds are mounted,
// every mod it requires is on before it at a version inside the requirement's bounds, and its numbers are free: of
// the reservations (the records the game ships among them: a range that holds one is refused) and of the earlier
// mods'. A refused mod refuses the mods that require it. Requirements that form a cycle are named as one. At most
// SavedContentModLimit gameplay mods go on: the next one is refused, since no save could record it. A translation
// add-on is on when its target is.
ContentModSelection resolveContentModSelection(
    const std::vector<ContentModManifest> &enabled,
    const ContentModSelectionContext &context);

// Who may be named from one mod's files: the mod itself, the game's packages and the mods it requires.
struct ContentModReferenceScope
{
    std::string mod;
    std::vector<std::string> requiredMods;
    // "engine", and the ids of the worlds, rulesets and layers.
    std::vector<std::string> packageIds;
    // Translation add-ons that are installed: never an owner of a record.
    std::vector<std::string> translationAddOns;
};

// The qualified key "<owner>:<kind>/<name>" of a reference a mod's file gives where a record of `kind` is expected: a
// bare name ("tide_ring") is the mod's own, a qualified one ("saltwatch:item/tide_ring", "mm6:npc/andover_potbello")
// must name that kind, and its owner must be the mod, a package of the game or a mod it requires. Nullopt with the
// reason otherwise. Whether the record exists is its table's to say; enabled mods are never searched by name.
std::optional<std::string> qualifyContentModReference(
    const std::string &reference,
    const std::string &kind,
    const ContentModReferenceScope &scope,
    std::string &errorMessage);

// Numbers assigned for one game to records whose every reference is symbolic.

// The numbers mods may be given in one lookup.
struct ContentIdPool
{
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;
    // The numbers one record takes together, aligned as the lookup groups them: 3 for a monster family (1-3, 4-6).
    uint32_t groupSize = 1;
};

struct ContentIdSymbol
{
    std::string domain;
    // Qualified: "saltwatch:item/tide_ring".
    std::string key;
};

struct ContentIdAssignment
{
    std::string domain;
    std::string key;
    // The first number of its group.
    uint32_t id = 0;

    auto operator<=>(const ContentIdAssignment &other) const = default;
};

// What a save records of the content mods it was made with (step 3 of the plan): the gameplay mods in their order,
// never a translation add-on, and the numbers the game assigned to their symbolic records.
struct SavedContentMod
{
    std::string id;
    std::string version;
    uint32_t apiMajor = 0;
    uint32_t apiMinor = 0;
    uint32_t saveSchema = 0;
    // contentModGameplayFingerprint: its manifest and gameplay files, translations left out.
    std::string fingerprint;

    bool operator==(const SavedContentMod &other) const = default;
};

// What a save remembers of one of its mods so that it can go on without it, when nothing of the mod may be installed
// (docs/plans/MOD_ADD_REMOVE_SAVES.md). From save version 245.
struct SavedContentModFacts
{
    struct Map
    {
        // Lower case.
        std::string file;
        // The key of its saved state (MapStatsEntry::canonicalId).
        std::string canonicalId;
        std::string worldId;

        bool operator==(const Map &) const = default;
    };

    std::string mod;
    std::string name;
    bool allowRemove = true;
    // The numbers that are its own: its idRanges, and the records it adds outside them.
    std::vector<ContentModIdRange> ranges;
    // The new maps it ships.
    std::vector<Map> maps;
    std::map<std::string, uint32_t> mapStateRevisions;
    // The English names of its items the party holds, for the player's list when it is gone.
    std::map<uint32_t, std::string> itemNames;

    bool operator==(const SavedContentModFacts &) const = default;
    bool owns(std::string_view domain, uint32_t id) const;
    // By file name or canonical id, whatever the case.
    const Map *findMap(const std::string &map) const;
};

struct ContentModSaveRecord
{
    std::vector<SavedContentMod> mods;
    std::vector<ContentIdAssignment> assignments;
    // Fixed records use the owning mod id as key. Absent before save version 238.
    std::vector<ContentIdAssignment> owners;
    // One per mod, in their order; empty before save version 245.
    std::vector<SavedContentModFacts> facts;

    const SavedContentModFacts *findFacts(const std::string &mod) const;
    bool operator==(const ContentModSaveRecord &other) const = default;
};

// What a save records of the mod for a time without it; the canonical ids of its maps and the item names are the
// save's to add (GameDataRepository::contentModSaveRecord).
SavedContentModFacts savedContentModFacts(const ContentModManifest &mod);

// The most a save may record, so that a damaged file cannot make the reader allocate without end. The selection puts
// no more gameplay mods on than this (resolveContentModSelection).
inline constexpr size_t SavedContentModLimit = 256;
inline constexpr size_t SavedContentIdAssignmentLimit = 1u << 20;

// Why a record read from a save is no record this game wrote, or empty: too many entries, an id that is no mod id, a
// mod twice, a binding of an unknown lookup, a number 0, one symbol or one number bound twice in a lookup.
std::string contentModSaveRecordProblem(const ContentModSaveRecord &record);

// Why a save made with `saved` cannot be continued with the mods that are on now (`current`), or empty when it can.
// For now the same gameplay mods must be on, at the same versions and bytes, in the same order: adding or removing a
// content mod needs a new game until a migration exists. The reason says what to install, enable, update, switch off
// or reorder. A save from before content mods records none, and continues while none is on. The numbers bound to
// symbolic records must be the same too: no game assigns any yet (assignContentIds is not called), so a save that
// carries some was not written by this game and is refused.
// Whether the mod on now (`now`, whose manifest is among `mounted`) takes saves of the older release `old` over: its
// compatible_from covers it, with the same save schema.
bool contentModReleaseTakesOver(const SavedContentMod &old, const SavedContentMod &now,
    const std::vector<ContentModManifest> &mounted);
bool contentModUpgradeAvailable(const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current, const std::vector<ContentModManifest> &mounted);
std::string contentModSaveMismatch(const ContentModSaveRecord &saved, const ContentModSaveRecord &current,
    const std::vector<ContentModManifest> &approved = {});

// How one mod of a save compares with the mods that are on now, for the Load screen and the player's refusal text.
enum class SavedContentModStatus
{
    // On at the version and bytes the save was made with, in its place.
    Same,
    // The save needs it and it is not on.
    NotOn,
    // Another version is on.
    OtherVersion,
    // The same version with other files (or another save schema).
    OtherFiles,
    // It is on now, and the save was made without it.
    NotInSave,
    // The same mods are on in another order: one entry per mod of the save.
    Order,
};

struct SavedContentModCheck
{
    std::string id;
    // The version the save names; for NotInSave the version on now.
    std::string version;
    // The version on now, when it is on.
    std::string currentVersion;
    SavedContentModStatus status = SavedContentModStatus::Same;
};

// The save's mods in its order, then the mods on now that it lacks. Every entry is Same when the save continues with
// the mods that are on (contentModSaveMismatch is empty exactly then).
std::vector<SavedContentModCheck> checkSavedContentMods(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current);

// [debug] allow_changed_mods (a modder's own test saves): the mods of a save that are on now at the save's version and
// save schema with other files (OtherFiles), by id in the save's order; and the save's mods with those mods' current
// fingerprints, which contentModSaveMismatch and checkSavedContentMods then take as the same. Every other difference
// (another version or save schema, a mod off or added, another order) still refuses the save.
std::vector<std::string> savedContentModsWithChangedFiles(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current);
std::vector<SavedContentMod> savedContentModsAcceptingChangedFiles(
    const std::vector<SavedContentMod> &saved,
    const std::vector<SavedContentMod> &current);

// Assigns each symbol a number of its lookup's pool: the saved assignments first, exactly as saved (a save's numbers
// are never guessed again, and a saved symbol that is gone keeps its number retired), then the others in the order of
// lookup and key, each the lowest free group. Independent of file order and of the enabled order. False with the
// reasons, and no assignment, when a saved number is taken by something else now, two saved symbols share a number,
// a symbol is named twice, or a pool is full: a family is never split and nothing wraps around.
bool assignContentIds(
    const std::vector<ContentIdPool> &pools,
    const std::vector<ContentIdReservation> &reservations,
    const std::vector<ContentIdClaim> &fixedClaims,
    const std::vector<ContentIdAssignment> &saved,
    const std::vector<ContentIdSymbol> &symbols,
    std::vector<ContentIdAssignment> &assignments,
    std::vector<std::string> &problems);
}
