#pragma once

#include "game/content/ContentModDefeats.h"

#include <array>
#include <compare>
#include <cstdint>
#include <map>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
// Content mods, `format: 2` of mod.yml (docs/plans/CONTENT_MODS.md, MODDING_IMPLEMENTATION.md): a mod adds records
// with their own identity, attaches children to existing records and patches published fields. Its folder is private:
// nothing in it shadows a game file, and only the files its manifest declares are read. This header is the envelope,
// shared by the game and Map Studio (core/CMakeLists.txt); format 1 stays in NamedMods.h.
inline constexpr uint32_t ContentModManifestFormat = 2;
// The folder of a mod's own art, models and sounds, which its records name by path inside it.
inline constexpr const char *ContentModAssetFolder = "assets";
// The content contract this build implements. A mod's `api: "<major>.<minor>"` needs this major and a minor that is
// not above this one.
inline constexpr uint32_t ContentModApiMajor = 1;
inline constexpr uint32_t ContentModApiMinor = 3;
// The longest mod id (isValidContentModId): the game, the schema and Map Studio's check share it.
inline constexpr size_t ContentModIdMaxLength = 48;

// A release number "1", "1.2" or "1.2.3" (missing parts are 0), compared part by part.
struct ContentModVersion
{
    uint32_t major = 0;
    uint32_t minor = 0;
    uint32_t patch = 0;

    std::strong_ordering operator<=>(const ContentModVersion &other) const = default;
    std::string text() const;
};

std::optional<ContentModVersion> parseContentModVersion(const std::string &text);

enum class ContentModOperation
{
    // A new record with its own identity.
    Append,
    // A new child under an existing record.
    Attach,
    // Named fields of one existing record.
    Patch,
};

const char *contentModOperationName(ContentModOperation operation);

// One `tables` entry: a logical table (map_stats, never a file name), one operation and the file of its records.
struct ContentModTableEntry
{
    std::string table;
    ContentModOperation operation = ContentModOperation::Append;
    std::string path;
    // The file's text, read with the manifest (readNamedModCatalog).
    std::string text;
};

inline constexpr std::string_view ContentModMapKindNew = "new";
inline constexpr std::string_view ContentModMapKindOverlay = "overlay";
// The files beside a new map's geometry (maps/<stem><suffix>) that the game reads for it when the folder holds them:
// the Studio scene, the map's own event script, the lighting bake with its lamps and land shade, the outdoor
// navigation and render data.
inline constexpr std::array<std::string_view, 7> ContentModMapCompanionSuffixes = {
    ".scene.yml", ".lua", ".lighting", ".lamps", ".landshade", ".nav", ".render"};

struct ContentModMapEntry
{
    std::string world;
    // Lower case.
    std::string file;
    // "new" or "overlay".
    std::string kind;
    // An overlay's named operations (ContentModMapAdditions.h), and their text once the catalogue read the folder.
    std::string operationsPath;
    std::string operationsText;
    // A new map's files in its folder (maps/<file> first, then the companions it holds), set when the catalogue reads
    // the folder; empty for an overlay.
    std::vector<std::string> files;
};

// Where a new map's file `fileName` lies in its mod's folder: maps/<file name in lower case>.
std::string contentModMapFilePath(const std::string &fileName);

// `requires`: another format 2 mod that must be on, earlier in the list, at `version` or a later one and, when the
// entry gives `below`, at a version before that one ({mod: saltwatch, version: "1.2.0", below: "2.0.0"}: any 1.x from
// 1.2 on).
struct ContentModRequirement
{
    std::string id;
    ContentModVersion minimumVersion;
    // The first version that no longer fits; nullopt when the entry has no upper bound.
    std::optional<ContentModVersion> belowVersion;

    bool accepts(const ContentModVersion &version) const;
    // "1.2.0 or later", or "from 1.2.0 and below 2.0.0".
    std::string versionText() const;
};

// `lua_api`: the mod Lua API (game/events/ModLuaApi.yml) the mod's scripts need.
struct ContentModLuaFeature
{
    std::string name;
    uint32_t revision = 0;
};

struct ContentModLuaApiRequirement
{
    // False when mod.yml has no `lua_api`: the mod needs no more than its `api`.
    bool declared = false;
    // `version`: the contract's "<major>.<minor>" (ModLuaApi.yml `api`).
    uint32_t major = 0;
    uint32_t minor = 0;
    // `features`: the least revision of each optional feature the scripts cannot do without.
    std::vector<ContentModLuaFeature> features;
};

// `idRanges`: an inclusive block of fixed numbers the mod reserves in one domain, holes included.
struct ContentModIdRange
{
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;

    bool operator==(const ContentModIdRange &) const = default;
};

// `bindings`: a structured file of the mod that one of the game's typed readers reads beside the game's own files of
// that kind (an actors.yml, a sky.yml, ...). Paths inside it name the mod's art through resolveContentModAssetPath.
// Which readers take a mod's file is each reader's: a kind is accepted here before its reader reads mods.
struct ContentModBinding
{
    // One of ContentModBindingKinds.
    std::string kind;
    std::string path;
};

// actor_models: models/actors.yml (ActorModelManifest); actor_sounds: actor_sounds.yml beside it; relations,
// modifiers, shields: the monster add-ons (relations.yml, modifiers.yml, shields.yml); decoration_models,
// indoor_decoration_models: the decoration model bindings (DecorationModelManifest); item_models:
// world_items/items.yml; sky: rendering/sky.yml (SkyPresets); maw_items, maw_balance: the mod's own items, maps and
// monsters under the MAW ruleset, rulesets/maw/items.yml and balance.yml in a world's formats (ContentModMaw.h);
// behaviors: the mod's own actor behaviours, a behaviors.yml of its scripts and monsters (ContentModBehaviors.h).
inline constexpr std::array<std::string_view, 12> ContentModBindingKinds = {"actor_models", "actor_sounds",
    "relations", "modifiers", "shields", "behaviors", "decoration_models", "indoor_decoration_models",
    "item_models", "sky", "maw_items", "maw_balance"};

// `writes_qbits`: a QBit outside the mod's ranges (the game's, another mod's) its scripts may set and clear, with the
// reason a reviewer reads. A script's write of any other QBit is refused (ModLuaApi.yml evt.SetQuestBit).
struct ContentModQBitWrite
{
    uint32_t qbit = 0;
    std::string reason;
};

// `replaces_events`: an interaction event of a shipped map its scripts replace (ModLuaApi.yml mod.replaceEvent), with
// the reason a reviewer reads. Two mods never replace one event, unless the later one requires the other and names it
// in `supersedes`.
struct ContentModEventReplacement
{
    // The map file, lower case.
    std::string map;
    uint16_t event = 0;
    std::string reason;
    // The mod whose replacement this one builds on, or empty.
    std::string supersedes;
    // The shipped event's fingerprint when the mod was written ("9f31c2aa", oymap mod check gives it), or empty. Only
    // the check compares it: a changed event is a warning, never a refusal.
    std::string expect;
};

// `aliases`: a name the mod's scripts give one of its own numbers (mod.item("seal") for 14002). Names only: the
// number stays the identity saves and tables use.
struct ContentModAlias
{
    // A canonical id domain (canonicalContentIdDomain).
    std::string domain;
    std::string name;
    uint32_t value = 0;
};

struct ContentModSetting
{
    std::string id;
    std::string name;
    int initial = 0;
    int maximum = 1;
    std::vector<std::string> choices;
    uint32_t lootTypes = 0;

    int checked(int value) const
    {
        return value >= 0 && value <= maximum ? value : initial;
    }
};

struct ContentModEnding
{
    std::string id;
    std::string headline;
    std::string text;
    bool video = false;
};

// `renumbered` (API 1.3): a block of numbers that earlier releases of the mod used and what its first one is now, so
// that saves of those releases go on (renumberSavedMods). Only NPC topics: few places of a save hold their numbers.
inline constexpr const char *ContentModRenumberedDomain = "npc_topics";

struct ContentModRenumbering
{
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;
    uint32_t to = 0;
};

struct ContentModManifest
{
    std::string id;
    std::string name;
    std::string versionText;
    ContentModVersion version;
    std::string author;
    std::string description;
    uint32_t apiMajor = 0;
    uint32_t apiMinor = 0;
    // The version of what the mod persists in saves; 0 for a translation add-on, which persists nothing.
    uint32_t saveSchema = 0;
    std::optional<ContentModVersion> compatibleFrom;
    std::map<std::string, uint32_t> mapStateRevisions;
    // Whether a save made without the mod may go on with it, and one made with it without it
    // (docs/plans/MOD_ADD_REMOVE_SAVES.md). Both may unless mod.yml says otherwise; empty: it says nothing.
    std::optional<bool> allowAddToSave;
    std::optional<bool> allowRemoveFromSave;
    std::vector<ContentModRenumbering> renumbered;
    std::vector<std::string> worlds;
    std::vector<ContentModRequirement> requirements;
    std::vector<ContentModTableEntry> tables;
    std::vector<ContentModMapEntry> maps;
    // Lua files of the mod (the mod Lua API, ModLuaApi.yml), in its order; scriptMaps[i] is the map file (lower case)
    // scripts[i] runs on, empty for a global script, which runs on every map.
    std::vector<std::string> scripts;
    std::vector<std::string> scriptMaps;
    std::vector<ContentModQBitWrite> writesQBits;
    std::vector<ContentModEventReplacement> replacesEvents;
    std::vector<ContentModAlias> aliases;
    std::vector<ContentModSetting> settings;
    std::vector<ContentModEnding> endings;
    std::vector<ContentModDefeat> defeats;
    ContentModLuaApiRequirement luaApi;
    std::vector<ContentModIdRange> idRanges;
    std::vector<ContentModBinding> bindings;
    // A translation add-on names the one gameplay mod whose text it translates; it declares no gameplay content.
    std::string translationFor;
    // The languages the folder holds a catalogue for (languages/<language>/text/mod.po), sorted: a mod's own bundled
    // translations, or an add-on's. Found in the folder, not declared (readNamedModCatalog).
    std::vector<std::string> translationLanguages;
    // The digest of its manifest and gameplay files (contentModGameplayFingerprint), set when the mod is mounted for
    // a game; empty before.
    std::string gameplayFingerprint;

    bool isTranslationAddOn() const;
    // Whether the mod may name a record of `owner` (the mod that defines it; empty for the game's own): the game's,
    // its own, and those of the mods it requires directly. A mod that is merely on, or required by a required mod,
    // is out of reach: only `requires` makes sure the record is there.
    bool reaches(const std::string &owner) const;
    bool requiresMod(const std::string &modId) const;
    // The declared range of a canonical domain, or null.
    const ContentModIdRange *findIdRange(const std::string &domain) const;
    // What `renumbered` makes of an earlier release's number, or nothing when it names no such number.
    std::optional<uint32_t> renumberedId(const std::string &domain, uint32_t id) const;
    // The binding file of a kind, or null.
    const ContentModBinding *findBinding(const std::string &kind) const;
};

// The `format` of a mod.yml, which decides its reader. Nullopt with the reason when the text is no YAML map or has no
// whole number there.
std::optional<uint32_t> readModManifestFormat(const std::string &yamlText, std::string &errorMessage);

// Lower case letters, digits and underscores, starting with a letter, and none of the names the game keeps for
// itself (engine, worlds, the shipped worlds and rulesets, ...). Packages mounted at run time are checked against the
// selection as well.
bool isValidContentModId(const std::string &id);
bool isReservedContentModId(const std::string &id);

// A path inside the mod's folder: relative, forward slashes, no empty, `.` or `..` part, no drive, no control
// character.
bool isContainedModPath(const std::string &path);
// The key two paths share when a case-insensitive file system would make them one file.
std::string contentModPathKey(const std::string &path);

// A mod's translations are PO catalogues at languages/<language>/text/mod.po, the game's own language layout: the
// language of such a path (letters, digits, `_` and `-`, starting with a letter), nullopt for any other path.
std::optional<std::string> contentModTranslationLanguage(const std::string &path);
std::string contentModTranslationPath(const std::string &language);

// The id domains a format 2 `idRanges` may name; a legacy spelling maps to the same lookup (monster_names is
// placed_monster_names). Nullopt for a domain this build does not know.
std::optional<std::string> canonicalContentIdDomain(const std::string &domain);

// Parses a format 2 mod.yml; `folderName` is the folder it was found in, which must be its id. Checks the envelope
// alone (keys, types, paths, repeated entries): whether this build supports a table or an API version is the
// selection's check, so that a disabled mod can still be listed. The table texts are not read.
std::optional<ContentModManifest> parseContentModManifest(
    const std::string &yamlText,
    const std::string &folderName,
    std::string &errorMessage);

// Every file the manifest declares, as it names them and in its order: table files, map operations, a new map's files
// (readContentModFolder: the map and the companions beside it), scripts and binding files; a path named twice (a
// companion maps/<stem>.lua also declared as a script) once, under its first name.
std::vector<std::string> declaredContentModFiles(const ContentModManifest &manifest);

// What the game serves of a mod's folder (AssetFileSystem::setPrivateMods), the one inventory the mount, the gameplay
// fingerprint (which reads what is mounted) and the installer's check of a folder agree on: every declared file once
// (declaredContentModFiles, which the installer requires to exist), its translation catalogues, and the folders served
// whole (a gameplay mod's assets/ and Android overlay). A file is served once however often it is named: a declared
// file inside a folder served whole is served with that folder, and a path declared again (a new map's companion
// maps/<stem>.lua declared as a script too) is not repeated, so that no folder the installer accepts is refused when
// it mounts.
struct ContentModServedFiles
{
    std::vector<std::string> files;
    std::vector<std::string> directories;
};

ContentModServedFiles contentModServedFiles(const ContentModManifest &manifest);

// The asset path the game reads for a path a mod's file gives (a model, a texture, a sound): `assets/...` is the mod's
// own file, served from its private folder (AssetFileSystem::privateModPath: @mods/<id>/assets/...); `engine/...` and
// `worlds/...` reuse a file the game ships and pass through unchanged. Nullopt with the reason for anything else: an
// absolute path, a `..`, a backslash or another folder of the mod.
std::optional<std::string> resolveContentModAssetPath(
    const std::string &modId,
    const std::string &path,
    std::string &errorMessage);

// Why this build cannot play the mod's API version, or empty.
std::string contentModApiProblem(const ContentModManifest &manifest);
}
