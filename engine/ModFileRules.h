#pragma once

#include "engine/ModVideo.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <cstddef>
#include <cstdint>
#include <string>
#include <string_view>

// The files a content mod may hold (docs/modding/SECURITY.md), defined once for the installer, the mod folder
// reader (game/content/ContentModInstaller.*), the private folder the game serves a mod's files from
// (AssetFileSystem) and the mod registry's CI.
namespace OpenYAMM::Engine
{
// The file types a mod may hold, by extension: what the game serves to a format 2 mod (tables, scripts, maps and
// their companions, catalogues, its assets) and the text an author ships beside it. Each has a reader that checks
// every length, count and offset it takes from the file and is fuzzed (tests/fuzz/).
inline constexpr std::array<std::string_view, 16> ModFileExtensions = {"yml", "lua", "blv", "odm", "lighting", "lamps",
    "landshade", "nav", "render", "po", "png", "wav", "glb", "oytex", "txt", "md"};
// The most files one mod ships, the largest file and the most bytes in all. A cooked texture is two files (desktop and
// cooked/android/). The registry's CI holds the same numbers (openyamm-mods, tools/registry_lib.py).
inline constexpr size_t ModFileCountLimit = 16384;
// The most files an author's mod folder holds, counting the sources `oymap mod zip` leaves out (the portrait frames of
// a face atlas, the PNGs of cooked pictures), which do not count against ModFileCountLimit.
inline constexpr size_t ModFolderFileCountLimit = 2 * ModFileCountLimit;
inline constexpr uintmax_t ModFileSizeLimit = 256u * 1024u * 1024u;
inline constexpr uintmax_t ModTotalSizeLimit = uintmax_t(4) * 1024u * 1024u * 1024u;
// A mod's music tracks (its `music` table, docs/modding/AUDIO.md): MP3 files directly in assets/music/, read by the
// game's MP3 demuxer and decoder only (game/audio/MusicStream.cpp), each at most ModMusicFileSizeLimit (about eleven
// minutes at 256 kbit/s; the largest track the game ships is 12.2 MiB).
inline constexpr std::string_view ModVideoFolder = "assets/videos/";
inline constexpr std::string_view ModMusicFolder = "assets/music/";
inline constexpr uintmax_t ModMusicFileSizeLimit = 24u * 1024u * 1024u;

// Android and iOS read textures from cooked/android/assets/. Both profiles count against the limits above
// and contribute to the save fingerprint on every platform. tools/cook_mod.py keeps its receipts outside
// the mod folder. See docs/modding/TEXTURES_AND_PROPS.md.
inline constexpr std::string_view ModCookedFolder = "cooked/";
inline constexpr std::string_view ModAndroidOverlayFolder = "cooked/android";

// Relative to assets/. Only map faces change resolution on mobile. Keep the actual tier in the path so
// the renderer and Studio recover the same logical dimensions from both files.
inline std::string modMobileTexturePath(const std::string &desktop)
{
    constexpr std::string_view Prefix = "textures_x4/";
    return desktop.starts_with(Prefix) ? "textures_x2/" + desktop.substr(Prefix.size()) : desktop;
}

inline std::string lowerModPath(std::string_view path)
{
    std::string lowered(path);
    std::transform(lowered.begin(), lowered.end(), lowered.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return lowered;
}

// Whether a path inside a mod names a file of an allowed type (its last extension, any case). Below cooked/ only the
// Android overlay's cooked textures are allowed: cooked/android/assets/**.oytex. An .mp3 only directly in
// assets/music/.
inline bool isAllowedModFile(std::string_view path)
{
    const size_t slash = path.find_last_of('/');
    const size_t dot = path.find_last_of('.');

    if (dot == std::string_view::npos || (slash != std::string_view::npos && dot < slash) || dot + 1 == path.size())
    {
        return false;
    }

    const std::string lowered = lowerModPath(path);

    if (lowered.starts_with(ModCookedFolder))
    {
        return lowered.starts_with(std::string(ModAndroidOverlayFolder) + "/assets/") && lowered.ends_with(".oytex");
    }

    const std::string extension = lowered.substr(dot + 1);

    if (extension == "ogv")
    {
        return lowered.starts_with(ModVideoFolder) && lowered.find('/', ModVideoFolder.size()) == std::string::npos;
    }
    if (extension == "mp3")
    {
        return lowered.starts_with(ModMusicFolder) && lowered.find('/', ModMusicFolder.size()) == std::string::npos;
    }

    return std::find(ModFileExtensions.begin(), ModFileExtensions.end(), extension) != ModFileExtensions.end();
}

// The largest a file at this path inside a mod may be: a music track's own cap, else ModFileSizeLimit.
inline uintmax_t modFileSizeLimit(std::string_view path)
{
    const std::string lowered = lowerModPath(path);
    if (lowered.ends_with(".ogv"))
    {
        return ModVideoSizeLimit;
    }
    return lowered.ends_with(".mp3") ? ModMusicFileSizeLimit : ModFileSizeLimit;
}
}
