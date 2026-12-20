#pragma once

#include "engine/AssetFileSystem.h"
#include "game/content/ContentManifest.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModSelection.h"

#include <cstdint>
#include <filesystem>
#include <functional>
#include <optional>
#include <utility>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
// Named mods (devdocs/NAMED_MODS.md): a mod is a folder <user data>/mods/<id>/ with its manifest mod.yml (the Map
// Studio's openyamm-studio/schema/mod.schema.json), its files under engine/ and worlds/<world>/ as the game's packages
// hold them, and the rows it changes in engine tables under tables/. mods/enabled.yml lists the mods that are on, in
// the order they mount; a mod it does not list is off. The game reads the folder once, at its start.
//
// mod.yml's `format` decides the reader. Format 1 is the layout above. Format 2 (ContentModManifest.h, a content mod)
// lives in the same folder and list, but its folder is private: it is never mounted over the game's files, it holds no
// engine/ or worlds/ folder, and only the files its manifest declares are read. The file names, the enabled list and
// the folder reader of format 2 are in ContentModInstaller.h, which Map Studio shares.
inline constexpr uint32_t NamedModManifestFormat = 1;

struct NamedModMap
{
    std::string file;
    std::string world;
    // "new" or "overlay".
    std::string kind;
};

// The rows a mod changes in one engine table, engine/data_tables/<table>: an override file in the rulesets' format (a
// "key<TAB>column<TAB>value" header, then one changed cell per line; the key is a row's first cell, the column
// "#<index>" or a name from the table's first row) and an append file of whole rows in the table's own layout, each
// with a key the table does not have. Both paths are inside the mod's folder; their texts are read with the manifest.
struct NamedModTable
{
    std::string table;
    std::string overridePath;
    std::string appendPath;
    std::string overrideText;
    std::string appendText;
};

struct NamedModManifest
{
    std::string id;
    std::string name;
    std::string version;
    std::string author;
    std::string description;
    std::vector<std::string> worlds;
    std::vector<NamedModMap> maps;
    std::vector<NamedModTable> tables;
    // The map_stats numbers its new maps take (`map_numbers`).
    std::vector<uint32_t> mapNumbers;
    // The ids it declares as its own by domain (`idRanges`, as world.yml and ruleset.yml declare theirs): `maps`, the
    // map_stats numbers of its new maps.
    std::vector<ContentIdRangeDefinition> idRanges;
};

// Parses mod.yml; `folderName` is the folder it was found in, which must be its id. The table texts are not read.
std::optional<NamedModManifest> parseNamedModManifest(
    const std::string &yamlText,
    const std::string &folderName,
    std::string &errorMessage);

enum class NamedModState
{
    // Installed, not in the enabled list.
    Off,
    // Mounted, its rows composed.
    On,
    // In the enabled list but not mounted: its manifest is invalid, or it clashes (`reason`).
    Refused,
    // A translation add-on in the enabled list whose target is not on (`reason`): nothing is wrong with it.
    Waiting,
};

struct NamedModEntry
{
    // The folder's name.
    std::string id;
    // mod.yml's format: 1, 2, or 0 when it could not be read.
    uint32_t format = 0;
    // A format 1 mod's manifest.
    std::optional<NamedModManifest> manifest;
    // A format 2 mod's manifest, with the texts of its table files.
    std::optional<ContentModManifest> contentManifest;
    // Off when the folder was read (enabled.yml does not list it): only its mod.yml was read and parsed, enough to list
    // it; its table files, map operations and folder were not (no texts, no map companions, no translations), so a
    // catalog read with it off never puts it on (resolveNamedMods refuses it until a new read).
    bool metadataOnly = false;
    NamedModState state = NamedModState::Off;
    // Why it is refused or waits: the English detail for the log, and the player's sentence (ContentModProblemCode)
    // with its values for the Mods page.
    std::string reason;
    std::string code;
    ContentModProblemArgs args;
};

// A declarer of id ranges the mods must keep clear of: a world (world.yml) or a ruleset (ruleset.yml).
struct NamedModRangeOwner
{
    std::string name;
    std::vector<ContentIdRangeDefinition> ranges;
};

struct NamedModCatalog
{
    std::filesystem::path modsRoot;
    // The enabled list as read; empty when enabled.yml is missing or malformed (enabledListError).
    std::vector<std::string> enabledIds;
    std::string enabledListError;
    // Every installed mod (a folder with mod.yml), by id.
    std::vector<NamedModEntry> mods;
    // Ids the enabled list names that are not installed.
    std::vector<std::string> missingIds;
    // The format 1 mods that are on, in the enabled list's order: each one mounts in front of those before it, and
    // its rows apply after theirs.
    std::vector<std::string> mountOrder;
    // The format 2 gameplay mods that are on, in the enabled list's order. They are never in mountOrder: nothing of
    // theirs is mounted over the game's files.
    std::vector<std::string> contentOrder;
    // The format 2 translation add-ons whose target is on, in the enabled list's order. They take no part in the
    // gameplay order, in ids or in saves.
    std::vector<std::string> translationOrder;
    // The fixed numbers the mods of contentOrder take.
    std::vector<ContentIdClaim> contentClaims;
    // Why the whole content selection was put aside after it was resolved (it does not compose under the ruleset the
    // game starts with, or its folders could not be mounted); empty otherwise.
    std::string contentSelectionProblem;

    const NamedModEntry *find(const std::string &id) const;
    // The manifests of mountOrder, in that order.
    std::vector<NamedModManifest> mountedManifests() const;
    // The manifests of contentOrder, in that order.
    std::vector<ContentModManifest> contentManifests() const;
    // The manifests of translationOrder, in that order.
    std::vector<ContentModManifest> translationManifests() const;
    // The private folders of contentOrder and translationOrder for AssetFileSystem::setPrivateMods: each mod's
    // declared files, its catalogues and its assets folder.
    std::vector<Engine::PrivateModRoot> privateRoots() const;
};

// What the enabled mods are resolved against.
struct NamedModResolveContext
{
    NamedModResolveContext() = default;
    // The owners alone, for a mods folder read without the game's files.
    NamedModResolveContext(std::vector<NamedModRangeOwner> rangeOwners) : owners(std::move(rangeOwners))
    {
    }

    // The worlds, rulesets and layers that declare id ranges.
    std::vector<NamedModRangeOwner> owners;
    // The mounted worlds' ids, for a format 2 mod's `worlds`; nullopt when they are not known (a mods folder read
    // without the game's files), which leaves that one check out.
    std::optional<std::vector<std::string>> worlds;
    // The ids of the game's own packages (worlds, rulesets, layers): no mod can have one.
    std::vector<std::string> packageIds;
    // The numbers the game's own records hold (collectContentShippedIds): a format 2 mod's range that holds one is
    // refused, so a declared range never makes a mod the owner of a record the game ships.
    std::vector<ContentIdReservation> shippedIds;
};

// Reads a mods folder: enabled.yml, then each folder with mod.yml (a folder whose name starts with a dot, the
// installer's, is no mod). A mod enabled.yml lists is read whole (its manifest and table files; a manifest or a table
// file that cannot be read refuses the mod; a format 2 folder with an engine/ or worlds/ folder, or whose declared file
// is missing, a link or outside it, is refused); a mod it does not list is read as its manifest alone
// (NamedModEntry::metadataOnly), so that installed mods that are off cost a start nothing but their mod.yml. The mods
// are all Off; resolveNamedMods decides. A missing folder reads as an empty catalog without touching the disk further.
NamedModCatalog readNamedModCatalog(const std::filesystem::path &modsRoot);

// Turns the enabled mods On in the list's order, unless one is refused: an invalid manifest; a map number outside its
// own `maps` range; an id range overlapping an owner's (a world, a ruleset) or an earlier mod's; a map number another
// mod already takes or declares. The earlier mod in the list keeps its place, the later one is refused. The format 2
// mods are decided together (resolveContentModSelection): a gameplay mod goes on (contentOrder) when this build plays
// its API version and its tables, its worlds are mounted, the mods it requires are on before it, and its numbers are
// free of every owner's, of the game's own records (shippedIds), of the format 1 mods' that are on and of the earlier
// format 2 mods'. A translation add-on is
// on (translationOrder) when its target is, and Waiting otherwise.
void resolveNamedMods(NamedModCatalog &catalog, const NamedModResolveContext &context);

// Takes a mod that is On off its mount order, as Refused for `reason`.
void refuseNamedMod(NamedModCatalog &catalog, const std::string &id, const std::string &reason,
    const char *pCode = ContentModProblemCode::Tables);
// Puts the whole content selection aside for `reason`: every format 2 mod that is On becomes Refused, and the
// translation add-ons with them. Format 1 mods are not touched.
void refuseContentModSelection(NamedModCatalog &catalog, const std::string &reason);

// The digest a save records of a content mod (SHA-256, hex): its mod.yml and every gameplay file the file system
// serves for it (privateModFiles: declared files, assets and the Android overlay; translation catalogues, the
// portrait frames a face atlas holds and the loading pictures' PNGs a cooked page replaces, which a release leaves
// out, are left out), each as its case-folded path, size
// and the bytes its folder holds (readPrivateModFile: the same on every platform), in path order. Nullopt when a file
// cannot be read.
std::optional<std::string> contentModGameplayFingerprint(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &modId,
    const std::string &manifestText);
// The same digest over the files a mod's folder serves (`served`, as AssetFileSystem::privateModFiles lists them) read
// by `readFile` as the folder holds them: for a folder that is not mounted (ContentModArchive.h).
std::optional<std::string> contentModGameplayFingerprint(
    const std::string &manifestText,
    const std::vector<std::string> &served,
    const std::function<std::optional<std::vector<uint8_t>>(const std::string &file)> &readFile);

// The owners, mounted worlds and package ids of the file system's game, for resolveNamedMods: every mounted world
// (world.yml idRanges and its own `qbits` block), every available ruleset and every layer package, permanent or a
// scenario's; and the numbers of the game's own records (shippedIds).
bool collectNamedModResolveContext(
    const Engine::AssetFileSystem &assetFileSystem,
    NamedModResolveContext &context,
    std::string &errorMessage);

// Applies a mod's rows of one table: its overrides, then its appended rows (key column 0, header row 0). False with
// the reason, and the rows as they were, when a key is unknown or repeated or an added key exists already.
bool applyNamedModTable(
    std::vector<std::vector<std::string>> &rows,
    const NamedModTable &table,
    std::string &errorMessage);

// Every mod's rows of the table at `tableVirtualPath` (engine/data_tables/<table>) in the mods' order. A mod whose
// rows do not apply is left out of this table with a line in `errors` ("<id>: <reason>").
void applyNamedModTables(
    std::vector<std::vector<std::string>> &rows,
    const std::vector<NamedModManifest> &mods,
    const std::string &tableVirtualPath,
    std::vector<std::string> &errors);

// At the game's start: reads the file system's mods folder (InstalledContentOptions::modsRoot), refuses the enabled
// mods that clash with the mounted worlds, the available rulesets or each other, mounts the others
// (AssetFileSystem::setNamedMods), then refuses any whose table rows do not apply to the tables as mounted and mounts
// again without it. Logs each decision. Without a mods folder or an enabled mod nothing is mounted again. False only
// when mounting fails.
bool mountNamedMods(Engine::AssetFileSystem &assetFileSystem, NamedModCatalog &catalog);
}
