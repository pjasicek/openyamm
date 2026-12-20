#pragma once

#include "game/content/ContentModManifest.h"
#include "game/data/MapScriptSources.h"

#include <yaml-cpp/yaml.h>

#include <filesystem>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Studio
{
// The record `oymap mod stage` leaves at the top of the mount it writes: the content mods whose records the mount's
// tables hold, by their folders on disk, in the order the game turns them on (required mods first). Map Studio reads
// what the tables cannot carry from these folders: the mods' decoration model bindings and their Lua. The game never
// reads it (a mount played with --extra-mount reads engine/ and worlds/ only).
inline constexpr const char *StagedModsFileName = "staged_mods.yml";

// A content mod and the folder it was read from.
struct StagedContentMod
{
    Game::ContentModManifest manifest;
    std::filesystem::path folder;
};

// A content mod folder as the game reads it (Game::readContentModFolder): the folder's name is its id.
std::optional<Game::ContentModManifest> readContentModAt(std::filesystem::path folder, std::string &errorMessage);

// The text of the record for these mod folders (made absolute), in this order.
std::string stagedModsRecordText(const std::vector<std::filesystem::path> &folders);

// The mods a mount's record names, in its order; none without a mount or a record. A mod that no longer reads is
// named in `warnings` and left out.
std::vector<StagedContentMod> stagedContentMods(const std::filesystem::path &mount, std::vector<std::string> &warnings);

// The mods' own decoration model bindings (their decoration_models binding, or indoor_decoration_models), in the
// mods' order, as the game appends them after its own manifests (DecorationModelManifest): a model, animated,
// free_model, collision_model or part named under the mod's assets/ becomes that file's path on disk; one of the
// game's (engine/..., worlds/...) stays relative to the asset root. A binding file that does not read is named in
// `warnings`.
std::vector<YAML::Node> contentModDecorationBindings(const std::vector<StagedContentMod> &mods, bool indoors,
    std::vector<std::string> &warnings);

// Reads the mods' files from their folders on disk, for the game's order of their scripts
// (Game::contentModMapScriptChunks, Game::contentModGlobalScriptChunks).
Game::ContentModFileReader contentModFolderReader(const std::vector<StagedContentMod> &mods);

// The manifests alone, in order.
std::vector<Game::ContentModManifest> manifestsOf(const std::vector<StagedContentMod> &mods);

// The mod that adds `mapFileName` (a `maps:` entry of kind new in `world`), or empty.
std::string contentOwnerOfMap(const std::vector<StagedContentMod> &mods, const std::string &world,
    const std::string &mapFileName);
}
