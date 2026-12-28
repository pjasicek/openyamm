#pragma once

#include "core/Json.h"

#include <array>
#include <cstdint>
#include <filesystem>
#include <optional>
#include <string>
#include <tuple>
#include <vector>

namespace OpenYAMM::Studio
{
// Named mods and sharing (docs/map_studio/S6_PLAN.md item M), the studio's side. A mod is a folder:
//
//   <mod>/mod.yml        the manifest (schema/mod.schema.json): id, name, version, author, worlds, the maps it brings
//                        or overlays, the table rows it adds, the map numbers it uses
//   <mod>/engine/...     files as the game's packages hold them (none yet but tables the game reads whole)
//   <mod>/worlds/<w>/... maps, scenes, scripts, cinematics, overlays
//   <mod>/tables/<table>.override.txt, <table>.append.txt
//                        the rows of engine tables it changes (cells, the ruleset's override format) and adds
//
// The game today mounts one merged `<install>/mods` folder (AssetFileSystem::mountMods), where a table file replaces
// the whole table. `merged` installs write the mod's files there and compose each table from the asset root's and the
// installed mods' rows, so two mods that add map rows do not clash; a record of what is installed
// (`<mods>/studio_mods.yml`, with a copy of each mod in `<mods>/studio_mods/<id>/`) lets a mod be switched off and on
// again (its files taken out, the tables composed anew). `named` installs write `<mods>/<id>/` and `<mods>/enabled.yml`,
// the layout of the game's named mods (docs/NAMED_MODS.md): the game composes their table rows itself.

struct ModPackRequest
{
    std::vector<std::filesystem::path> projects;
    std::filesystem::path assetRoot;
    std::filesystem::path out;
    std::string id;
    std::string name;
    std::string version = "1.0";
    // 1: a format 1 named mod (files mounted over the game's, tables/<table>.append.txt); 2: a content mod (mod.yml
    // format 2: new maps only for now, under maps/, their map_stats rows in tables/maps.yml; version MAJOR.MINOR.PATCH).
    int format = 1;
    std::string author;
    std::string description;
    // The map numbers the mod declares as its own (mod.yml `idRanges.maps`): its new maps' map_stats ids lie in it,
    // and a new project of the mod takes the first free one (proposeMapNumber). None: no range declared.
    std::optional<std::array<int, 2>> mapRange;
    // Build each project first (oymap mod pack, mod.pack): else each must have been built.
    bool build = false;
    // Each project's build in <builds>/<project id>/ instead of <project>/build: read there, and with `build` built
    // there.
    std::filesystem::path builds;
    // A mount folder (the game's --extra-mount). With `build`, each project is built with it and installed into it
    // after its build, so a later project's arrivals and names resolve against the earlier ones. Format 2 also takes
    // an outdoor map's terrain material files from it (worlds/<world>/terrain_materials/<stem>.yml and its images,
    // which openyamm-studio/calibration/outdoor_materials.py writes there).
    std::filesystem::path mount;
    // Format 2: overwrite a file the pack would write even when no pack wrote it or someone changed it since (by
    // default such a file is kept and the pack refused): the maps, scripts, scenes and terrain material files it
    // copies, and tables/maps.yml, tables/bolster_maps.yml and rendering/sky.yml.
    bool replace = false;
};

// Where a format 2 pack keeps its record, beside the mod's folder: <out>/.oymap_pack/<id>.yml, the SHA-256 of every
// file the pack wrote into <out>/<id>/. A later pack overwrites a file only when it still has the recorded bytes
// (or the bytes the pack would write anyway): a map script or scene someone wrote or changed by hand stops the pack
// before anything is written. Kept in version control with the mod; the game skips dot folders of a mods folder.
constexpr const char *ModPackRecordFolder = ".oymap_pack";

struct PackedMap
{
    std::string file;
    std::string world;
    // new or overlay.
    std::string kind;
    std::string project;
    // A new map's map_stats number (0: an overlay).
    int number = 0;
};

struct ModPackResult
{
    std::filesystem::path folder;
    std::vector<std::string> files;
    std::vector<PackedMap> maps;
    // The engine tables whose rows it carries.
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
};

// Packs the projects' builds (`<project>/build` or `<builds>/<project id>`, made first when `build`) into
// `<out>/<id>/`. Format 1 writes the folder anew. Format 2 writes only the files a pack owns: each map with its
// companions (maps/), an outdoor map's terrain material files (assets/terrain_materials/) and minimap
// (assets/icons_x2/<id>_<stem>.png), tables/maps.yml, tables/bolster_maps.yml, tables/map_navigation.yml (the outdoor
// maps' squares and their edges between the mod's own maps) and the sky themes of its outdoor maps
// (rendering/sky.yml); mod.yml only when the folder has
// none (one written by hand is kept, and what it fails to declare is named in a warning). A file that no pack wrote,
// or that was changed since a pack wrote it (ModPackRecordFolder), is never overwritten without `replace`: the pack
// is refused before anything is written. A map script that calls what the mod Lua API (game/events/ModLuaApi.yml)
// lacks is refused the same way: the game would not run it in a content mod.
bool packMod(const ModPackRequest &request, ModPackResult &result, std::string &errorMessage);

struct ModInstallResult
{
    std::vector<std::string> files;
    std::vector<std::string> tables;
    std::vector<std::string> warnings;
};

// Installs a mod into `modsRoot`: `layout` merged (format 1 only: its files copied into one merged folder) or named
// (a mod folder or ZIP, through the game's installer, Game::installContentMod: checked, staged, published by renames,
// the old version kept for a rollback, enabled.yml untouched so a new mod stays off).
bool installMod(const std::filesystem::path &modFolder, const std::filesystem::path &modsRoot,
    const std::filesystem::path &assetRoot, const std::string &layout, ModInstallResult &result,
    std::string &errorMessage);

// Puts the previous version of a named install back (Game::rollbackContentMod).
bool rollbackMod(const std::string &id, const std::filesystem::path &modsRoot, ModInstallResult &result,
    std::string &errorMessage);

// Switches an installed mod off or on again. merged: its files leave the merged folder or come back, and the tables
// are composed anew. named: the mod is taken out of enabled.yml or appended to it (Game::setNamedModEnabled).
bool setModEnabled(const std::string &id, bool enabled, const std::filesystem::path &modsRoot,
    const std::filesystem::path &assetRoot, const std::string &layout, ModInstallResult &result,
    std::string &errorMessage);

// `oymap mod check`: the structural checks of a content mod (format 2) with the game's own core functions, against an
// asset root's tables and the other mods of a mods folder. The full typed load is the headless game check that
// modCheckScenario writes (tests/scenarios/mods/check_template.yml is its example).
struct ModCheckRequest
{
    std::filesystem::path modFolder;
    std::filesystem::path assetRoot;
    // Other mods (a mods folder): the mods it requires, and every other content mod to report conflicts with.
    std::filesystem::path modsRoot;
    // The registry's allocation list as a file (readModAllocations; the modder downloads it, Studio never goes on the
    // network); empty: not compared. Its ranges and map numbers of other mods that the mod's own overlap are warnings;
    // a missing or unreadable list is a note, never a problem.
    std::filesystem::path allocations;
    std::filesystem::path against;
};

// The registry's allocation list (https://mods.jasicek.net/allocations.json, format 1, written by the registry's
// publish build from every published release): the id ranges each mod declares, by the game's lookup names, and the
// map_stats numbers of its new maps. Unsigned: advice for authors, never a reason to refuse a mod.
constexpr const char *ModAllocationsUrl = "https://mods.jasicek.net/allocations.json";

struct ModAllocation
{
    std::string mod;
    // {lookup, begin, end}, both ends included.
    std::vector<std::tuple<std::string, uint32_t, uint32_t>> ranges;
    std::vector<uint32_t> maps;
};

// Reads the list's JSON; false with the reason when it is no format 1 list.
bool readModAllocations(const std::string &text, std::vector<ModAllocation> &allocations, std::string &errorMessage);

// One table entry of the manifest and what it did when composed.
struct ModCheckContribution
{
    std::string table;
    // append, attach or patch.
    std::string operation;
    std::string file;
    // Records it added and fields it wrote.
    size_t records = 0;
    size_t fields = 0;
};

// A map the mod brings or changes: its own new maps, the maps it adds to, the maps whose rows it patches.
struct ModCheckMap
{
    std::string world;
    std::string file;
    // new, overlay (with `additions`) or patched (its map_stats row).
    std::string kind;
    size_t additions = 0;
    // An overlay on a new map of a mod it requires: that mod's id (empty: the game's map, or its own).
    std::string ofMod = {};
};

struct ModCheckReport
{
    std::string id;
    std::string name;
    std::string version;
    // The mods it requires, in the order a game must enable them before it.
    std::vector<std::string> requiredMods;
    // What makes the game refuse the mod, each a line.
    std::vector<std::string> problems;
    std::vector<std::string> warnings;
    // Advice that never refuses: art left uncooked (a GLB's PNG textures, a portrait set without its face atlas), each
    // with its size, its GPU memory and the cook command (docs/modding/TEXTURES_AND_PROPS.md "Cooking").
    std::vector<std::string> notes;
    std::vector<ModCheckContribution> contributions;
    // The numbers it owns: "<domain> <begin>-<end>" for each idRanges entry, then "<domain> records <id>, <id>..." for
    // the fixed numbers its records take.
    std::vector<std::string> owns;
    // Clashes with the other content mods of the mods folder, each "<other mod>: <why>" (either order refused).
    std::vector<std::string> conflicts;
    std::vector<ModCheckMap> maps;
    // Under the MAW ruleset: each of its items and new maps, "item <id> <name>: MAW: explicit" or "...: MAW: derived
    // from <item or map>" (Game::ContentModMaw.h; docs/modding/RULESETS_MAW.md).
    std::vector<std::string> maw;
    // Its translations (languages/<language>/text/mod.po).
    std::vector<std::string> languages;
    // The worlds it plays in (mod.yml worlds; empty: every world).
    std::vector<std::string> worlds;

    bool clean() const;
};

// False only when the check cannot run (no asset root's tables); every finding goes into the report.
bool checkContentMod(const ModCheckRequest &request, ModCheckReport &report, std::string &errorMessage);
void writeModCheckReport(const ModCheckReport &report, JsonWriter &writer);
// The headless game check of a checked mod (tests/scenarios/mods/check_template.yml is its example): a scenario whose
// run holds exactly the mod and the mods it requires, as `modsRoot` resolved them (scenario key `mods.extra`: each
// folder by its absolute path, copied by the game beside `fixture`, a folder with the selection's enabled.yml alone).
// It starts a new game, reads the console's `mods` line, loads each map of `report.maps`, saves, loads the save and
// checks the mod and the map again. Run it with `openyamm --headless-run-scenario <file>`.
std::string modCheckScenario(const ModCheckReport &report, const std::filesystem::path &modFolder,
    const std::filesystem::path &modsRoot, const std::filesystem::path &fixture);
// Writes the scenario to `scenarioFile` and its fixture folder beside it (<scenario file's stem>_mods/enabled.yml).
// False with the reason when that folder holds anything else already (the run would copy it in as mods).
bool writeModCheckScenario(const ModCheckReport &report, const std::filesystem::path &modFolder,
    const std::filesystem::path &modsRoot, const std::filesystem::path &scenarioFile, std::string &errorMessage);

// `oymap mod stage`: the content mod's tables composed into a mount folder's engine tables (each from the asset
// root's table, written to <mount>/engine/data_tables/), so that Map Studio's readers build and check the mod's own
// maps with its records (its items, NPCs, houses, monsters). Run it before the mod's projects are installed into the
// mount: an install writes its own map_stats row. `tables` gets the files written. The mods it requires are read
// from `modsRoot`, or from the folder that holds the mod when that is empty. It also writes the mount's record of the
// staged mods (core/StagedMods.h), through which builds and audits read their decoration bindings and Lua.
bool stageContentMod(const std::filesystem::path &modFolder, const std::filesystem::path &assetRoot,
    const std::filesystem::path &mount, std::vector<std::string> &tables, std::vector<std::string> &warnings,
    std::string &errorMessage, const std::filesystem::path &modsRoot = {});

struct StagedContentMod;

// The content mod whose folder holds a map given by its path (<mod folder>/maps/<file>), after the mods it requires
// found beside it, in the order the game turns them on; none when the path is not in a mod's maps/ folder.
std::vector<StagedContentMod> contentModsOfMapFile(const std::filesystem::path &mapFile,
    std::vector<std::string> &warnings);

// `oymap mod pot`: the translation template of a content mod (gettext .pot): every display text its records supply,
// with the game's context (`<kind>:<name>.<field>`, ContentModFieldOrigin::textContext), each entrance hint of its map
// additions (`map_addition:<map stem>/<id>.hint`), and the literal arguments of `_ModText(owner, context, text)` and
// `tr(text)` in its Lua, found by lexing it (never by running it). Each entry names its file and line. The mods it
// requires as for stageContentMod, refused when one is missing. A translation add-on's template is the texts of the mod
// it translates (`translation_for`), so that its catalogues are made and checked against them.
bool contentModPot(const std::filesystem::path &modFolder, const std::filesystem::path &assetRoot, std::string &pot,
    std::vector<std::string> &warnings, std::string &errorMessage, const std::filesystem::path &modsRoot = {});

// The mods of a mods folder (merged and named), with their state, as JSON members.
void writeModList(const std::filesystem::path &modsRoot, JsonWriter &writer);

// A map number for a new project (S6_PLAN.md item M, S5_BROWSER_EDITOR.md 6.3: "a range table in S6's world and mod
// manifests lets the studio propose a free number"): the first number of a range that no map takes. The range is the
// mod's (`mod`: its mod.yml `idRanges.maps`, in `modsRoot`), else the world's (world.yml `idRanges.maps`), else the
// studio's own band. Taken: the asset root's map_stats rows, the map numbers of every mod in `modsRoot` (merged and
// named installs and packed mods: a format 1 mod's `map_numbers`, a content mod's map_stats records, read with the
// game's reader), and the projects' map cards (the mod's own unfinished projects, not packed yet).
struct MapNumberRequest
{
    std::filesystem::path assetRoot;
    std::string world;
    std::filesystem::path modsRoot;
    std::string mod;
    std::vector<std::filesystem::path> projects;
};

struct MapNumberProposal
{
    int number = 0;
    std::array<int, 2> range = {};
    // "mod:<id>", "world:<world>" or "studio".
    std::string from;
    // The numbers of the range already taken, ascending.
    std::vector<int> taken;
    // Declared ranges that overlap (two mods, or a mod and the world).
    std::vector<std::string> warnings;
};

// The studio's band when neither a mod nor the world declares a range (project.new's old default is its start).
constexpr std::array<int, 2> StudioMapNumbers = {9400, 9999};

// False with a reason when the mod is not in `modsRoot`, declares no map range, or the range is full.
bool proposeMapNumber(const MapNumberRequest &request, MapNumberProposal &proposal, std::string &errorMessage);

// `oymap mod new --domains` and `oymap mod ids`: the numbers a content mod declares (mod.yml idRanges). A declared
// range is kept from every other mod, used or not (the game reserves its holes too), so a mod declares a domain only
// once it has records in it. Each lookup has a band for mods (ModIdBands); the block inside it is chosen by a hash of
// the mod's id, so two modders rarely pick the same one, then moved past any block an asset root's worlds, rulesets
// and layers keep, any range a mod of `modsRoot` declares and any range or map number of another mod in the
// registry's allocation list.
struct ModIdBand
{
    const char *pDomain;
    uint32_t first;
    uint32_t last;
    // The size of one mod's block, and the alignment of its start (monsters: families of three from 3k+1).
    uint32_t block;
    uint32_t alignment;
    uint32_t alignmentOffset;
};

struct ModIdBlock
{
    std::string domain;
    uint32_t begin = 0;
    uint32_t end = 0;
};

extern const std::array<ModIdBand, 23> ModIdBands;

struct ModIdRequest
{
    std::string id;
    std::filesystem::path assetRoot;
    // Installed mods whose numbers the blocks avoid (optional).
    std::filesystem::path modsRoot;
    // The domains to give a block each, by their ModIdBands names.
    std::vector<std::string> domains;
    // The registry's allocation list as a file (optional): the blocks avoid the other mods' entries.
    std::filesystem::path allocations;
};

// False with a reason when a domain has no band or its band has no free block left. `notes` gets an allocation list
// that does not read (the blocks are then chosen without it).
bool proposeModIdRanges(const ModIdRequest &request, std::vector<ModIdBlock> &blocks, std::vector<std::string> &notes,
    std::string &errorMessage);

// `oymap mod ids <mod folder> <domain>...`: a block for each domain the mod does not declare yet, added to its
// mod.yml under `idRanges` (the file's other text and comments are kept; the result must read as a content mod, else
// nothing is written and `errorMessage` gives the lines to add by hand).
struct ModIdsRequest
{
    std::filesystem::path modFolder;
    std::filesystem::path assetRoot;
    std::filesystem::path modsRoot;
    std::vector<std::string> domains;
    std::filesystem::path allocations;
    // Propose only: mod.yml stays as it is.
    bool dryRun = false;
};

struct ModIdsResult
{
    std::vector<ModIdBlock> blocks;
    std::vector<std::string> notes;
};

bool addModIdRanges(const ModIdsRequest &request, ModIdsResult &result, std::string &errorMessage);

// `oymap mod new <id> --world <w> [--dir <folder>]`: a modder's own mod repository, laid out as
// docs/modding/README.md describes ("The two repositories"):
//   AGENTS.md, CLAUDE.md   point an agent at the core's docs/modding/README.md
//   README.md, .gitignore  (output/ and dist/ ignored)
//   .gitattributes         every file under mods/ kept byte for byte (`-text`): a save's fingerprint of a mod is over
//                          its files' bytes, which a line-ending conversion at checkout would change
//   pack.sh                builds the Map Studio projects under studio/ and packs them into mods/<id>/
//   bake.sh                bakes one project's lighting with Blender into studio/<project>/bake/, for pack.sh
//   mods/enabled.yml       the mod on, for scenarios and run_game --mods
//   mods/<id>/mod.yml      format 2, version 0.1.0, the world, no tables or maps yet; idRanges only for `domains`
//                          (proposeModIdRanges), since a declared block is kept from every other mod even when empty:
//                          `oymap mod ids` adds a domain's block when the mod's first record needs it
//   mods/<id>/listing.yml  a listing to fill in (its preview image is the author's)
//   tests/<id>.yml         a scenario that turns the mod on in a new game of its world
struct ModScaffoldRequest
{
    std::string id;
    std::string world;
    // The new repository's folder: it must not exist or be empty.
    std::filesystem::path folder;
    std::filesystem::path assetRoot;
    // Installed mods whose numbers the new mod avoids (optional).
    std::filesystem::path modsRoot;
    // The core checkout as the scaffold's files name it, relative to `folder` (default: the asset root's parent,
    // made relative).
    std::string corePath;
    std::string name;
    std::string author;
    // The id domains the mod is known to need from the start (ModIdBands names); none: no idRanges yet.
    std::vector<std::string> domains;
    // The registry's allocation list as a file (optional), for `domains`.
    std::filesystem::path allocations;
};

struct ModScaffoldResult
{
    std::vector<std::string> files;
    std::vector<ModIdBlock> blocks;
    std::vector<std::string> notes;
    std::string corePath;
};

bool scaffoldMod(const ModScaffoldRequest &request, ModScaffoldResult &result, std::string &errorMessage);

// `oymap mod zip <mod folder> [--out <file.zip | folder>]`: the release ZIP of a content mod, its bytes a function of
// the folder's files alone (ZipWriter.h), so a release can be rebuilt and compared with the SHA-256 the registry pins.
// The folder must pass the installer's and the game's reader's checks (Game::readContentModFolder), be named after its
// id, and its listing.yml (when present) must match listing.schema.json with every image it names. The archive holds
// one folder, <id>/, with the files sorted by path; `.DS_Store` files are left out, as the installer ignores them.
// `out` a folder or empty (the current folder): <out>/<id>-<version>.zip. An archive over ModZipMaxBytes, the most
// the registry takes (openyamm-mods tools/registry_lib.py MAX_ZIP_BYTES), is refused and nothing is written
// (`maxBytes` lower only in tests).
constexpr uintmax_t ModZipMaxBytes = uintmax_t(2) * 1024 * 1024 * 1024;

struct ModZipResult
{
    std::filesystem::path file;
    std::string id;
    std::string version;
    size_t fileCount = 0;
    uintmax_t bytes = 0;
    std::string sha256;
    std::vector<std::string> warnings;
};

bool zipMod(const std::filesystem::path &modFolder, const std::filesystem::path &out, ModZipResult &result,
    std::string &errorMessage, uintmax_t maxBytes = ModZipMaxBytes);

// A tab table's text with a mod's changed cells ("key<TAB>column<TAB>value", column `#<index>`) and added rows applied.
std::string applyTableRows(const std::string &baseText, const std::string &overrideText, const std::string &appendText);

// The rows `changedText` changes or adds against `baseText` (keyed by their first cell): the override and append
// texts of a mod's table.
void diffTableRows(const std::string &baseText, const std::string &changedText, std::string &overrideText,
    std::string &appendText);

// What one script, alone, names that a content mod's Lua environment lacks (the checks of `mod check` and `mod pack`):
// `evt.` functions outside the mod Lua API, calls of other bare globals and reads of global tables it has not
// (`Season.Winter`), as "<path>:<line>: <name>".
std::vector<std::string> modScriptOutsideApi(const std::string &path, const std::string &text);

// The calls of one script to the mod Lua API whose argument count or literal arguments fit none of the function's
// call forms (ModLuaApi.yml `signatures`), with the error the game raises when such a call runs
// (Game::modLuaApiCallProblem), as "<path>:<line>: <message>". An argument that is no literal fits any type, and a
// call whose last argument may be several values is not checked. `oymap mod check` reports them as problems.
std::vector<std::string> modScriptCallProblems(const std::string &path, const std::string &text);
}
