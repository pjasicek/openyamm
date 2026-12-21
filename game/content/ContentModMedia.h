#pragma once

#include "game/content/ContentModManifest.h"
#include "game/content/ContentModTables.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>

namespace OpenYAMM::Game
{
// A content mod's music and loading pictures (docs/modding/AUDIO.md, MAPS.md "Loading pictures"): the rows of its
// music and loading_pictures tables (ContentModTableCatalog.h), checked by the game's loader
// (GameDataLoader::bindContentModMedia) and `oymap mod check` with the functions below.

// A mod's track numbers: above every track the game ships (MM6-MM8 2-51, MM9 90001-, Xeen 92001-, Hesper 93001-) and
// within map_stats' music_track.
inline constexpr uint32_t ContentModMusicFirstTrack = 100000;
inline constexpr uint32_t ContentModMusicLastTrack = 999999;
// The most loading pictures one map has.
inline constexpr size_t ContentModLoadingPicturesPerMap = 8;

// A row of a mod's music table.
struct ContentModMusicTrack
{
    std::string mod;
    uint32_t track = 0;
    // Lower case: the file is the mod's assets/music/<name>.mp3.
    std::string name;
    // The record's file and line.
    std::string where;
};

// A row of a mod's loading_pictures table.
struct ContentModLoadingPicture
{
    std::string mod;
    // Lower case.
    std::string map;
    // Lower case: an icon name without extension.
    std::string picture;
    std::string where;
};

// The file of a mod's track inside its folder: assets/music/<name>.mp3.
std::string contentModMusicFile(const std::string &name);

// The tracks and pictures that rows composed by musicModTable and loadingPicturesModTable hold, each with the mod that
// added it (from the provenance; a row no mod added is left out).
std::vector<ContentModMusicTrack> contentModMusicTracks(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance);
std::vector<ContentModLoadingPicture> contentModLoadingPictures(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance);

// Why a music row cannot be the mod's track, or empty: its number lies outside the mod's idRanges music (or the mod
// declares none) or below ContentModMusicFirstTrack, its name lacks the mod's prefix or is no plain lower-case name, its
// file is not in the mod, or the game has a track of that number (a mod never replaces one).
std::string contentModMusicProblem(
    const ContentModIdRange *pRange,
    const ContentModMusicTrack &track,
    bool fileExists,
    bool gameTrackExists);

// Whether a file's first bytes begin an MP3 the game's MP3 demuxer reads: an ID3v2 tag or none, then an MPEG audio
// layer III frame header. `oymap mod check` refuses a track that does not (the game would refuse to play it).
bool contentModMusicLooksLikeMp3(const std::string &head);

// Why a map's music_track cannot play, or empty. `mapOwner`: the mod whose new map it is (empty: a map of the game);
// `trackOwner`: the mod whose music row has the number (empty: none); `ownerMayUse`: the map's mod is that mod or
// requires it. A number from ContentModMusicFirstTrack up is a mod's track, played only on that mod's maps or on the
// maps of a mod that requires it.
std::string contentModMapMusicProblem(
    const std::string &mapFile,
    const std::string &mapOwner,
    uint32_t track,
    const std::string &trackOwner,
    bool ownerMayUse);

// Why a picture a mod names (a loading picture; continent mods' emblems and pages too) cannot be its own, or empty:
// the name must start with the mod's id and an underscore and hold only lower case letters, digits and underscores,
// and the icon lookup must find it in the mod's own folder. `iconOwner`: the mod whose file the lookup finds for the
// name, empty for an icon of the game, nullopt when none has it.
std::string contentModPictureProblem(
    const std::string &modId,
    const std::string &picture,
    const std::optional<std::string> &iconOwner);

// PNG sources excluded from ZIPs and save fingerprints when cooked. Includes x4 face masters with both
// platform outputs and the loading pictures' PNG sources that a cooked page replaces, as path
// keys (contentModPathKey): assets/icons_x2/<picture>.png of a picture its loading_pictures table names, when
// assets/icons_x2/<picture>.oytex is among the files too (tools/cook_mod.py). The loading screen and the checks read
// the page first (Engine::findCookedOrImageAssetPath), so `oymap mod zip` leaves the PNG out and the gameplay
// fingerprint does not count it, as with the frames a face atlas covers. `manifestText`: the mod's mod.yml;
// `readText(file)` reads one of the files.
std::set<std::string> contentModCookedSourcesLeftOut(
    const std::string &manifestText,
    const std::vector<std::string> &files,
    const std::function<std::string(const std::string &file)> &readText);

// The loading pictures of a map from the mods' rows, in their order, or empty: those of its own mod.
std::vector<std::string> contentModMapLoadingPictures(
    const std::unordered_map<std::string, std::vector<std::string>> &picturesByMap,
    const std::string &mapFile);

// Why an ambient_sound addition's sound cannot be heard, or empty. `modSoundOwner`: the mod whose sounds table has a
// sound of that name (nullopt: none); `ownerReachable`: it is the adding mod or one it requires; `gameSoundExists`: the
// game has audio/<sound>.wav.
std::string contentModAmbientSoundProblem(
    const std::string &sound,
    const std::optional<std::string> &modSoundOwner,
    bool ownerReachable,
    bool gameSoundExists);

// The lowest number of a mod's sound: event scripts play a number below as an engine sound (EventRuntime).
inline constexpr uint32_t ContentModSoundFirstId = 30000;

// Why a mod's sounds row cannot be its sound, or empty: its number lies outside the mod's idRanges sounds (or the mod
// declares none) or below 30000 (event scripts read a lower number as an engine sound), its name lacks the mod's
// prefix or is no plain lower-case name, positional is neither 0 nor 3D, its clip assets/audio/<name>.wav is missing
// from the mod, or the game has a clip of that name. The game's loader (GameDataLoader, for the sound catalogue) and
// `oymap mod check` call it.
std::string contentModSoundProblem(
    const ContentModIdRange *pRange,
    const std::string &modId,
    uint32_t soundId,
    const std::string &name,
    const std::string &positional,
    bool clipExists,
    bool gameClipExists);

// The file a music track plays from: a mod's track's own file (`contentModTracks`, by number), else the game's
// Music/<track>.mp3.
std::string musicTrackVirtualPath(int track, const std::unordered_map<int, std::string> &contentModTracks);
}
