#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace YAML
{
class Node;
}

namespace OpenYAMM::Game
{
struct ContentModManifest;

// mod.yml `defeats` (docs/modding/MAPS.md "Where a defeated party wakes"): what a defeat on the mod's new maps does,
// in place of the world's and the continent's death maps. The first rule that lists the map and whose QBits hold wins:
//   defeats:
//     - maps: [isle.odm, isle_keep.blv]              the mod's own new maps; left out: all of them
//       wake: {map: isle.odm, at: [x, y, z], facing: 90}
//       video: assets/videos/isle_fall.ogv           the mod's own movie, a cutscene of the game by name, or none;
//                                                    left out: the movie the defeat would show without the rule
//       qbits: [140010]                              every one set
//       not_qbits: [140011]                          every one clear
// A map no rule holds for keeps the game's own death map.
inline constexpr size_t ContentModDefeatLimit = 64;
inline constexpr size_t ContentModDefeatQBitLimit = 16;
inline constexpr std::string_view ContentModDefeatNoVideo = "none";

struct ContentModDefeat
{
    // Lower case, never empty once read.
    std::vector<std::string> maps;
    // Lower case.
    std::string wakeMap;
    std::array<int, 3> position = {};
    // From 0 to 359, 0 = east, counter-clockwise.
    int facingDegrees = 0;
    // nullopt: the defeat's own movie; ContentModDefeatNoVideo; a file of the mod (assets/videos/<name>.ogv); else the
    // name of a cutscene of the game.
    std::optional<std::string> video;
    std::vector<uint32_t> qbits;
    std::vector<uint32_t> notQBits;

    // Whether `video` is a file of the mod.
    bool hasOwnVideo() const;
};

// Reads the `defeats` list into manifest.defeats; manifest.maps is read already.
bool parseContentModDefeats(const YAML::Node &node, ContentModManifest &manifest, std::string &errorMessage);

// A rule and the mod it belongs to.
struct ContentModDefeatMatch
{
    const ContentModManifest *pMod = nullptr;
    const ContentModDefeat *pDefeat = nullptr;
};

// The rule for a defeat on `mapFile` (in any case), or nullopt.
std::optional<ContentModDefeatMatch> findContentModDefeat(
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFile,
    const std::function<bool(uint32_t)> &hasQuestBit);

// What the rules name that is not there: a wake map neither the game nor a mod within reach has, a movie the game does
// not have. The game's loader and `oymap mod check` call it. `gameMap` and `gameCutscene` take lower case names.
std::vector<std::string> contentModDefeatProblems(
    const std::vector<ContentModManifest> &mods,
    const std::function<bool(const std::string &)> &gameMap,
    const std::function<bool(const std::string &)> &gameCutscene);
}
