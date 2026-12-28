#include "game/content/ContentModDefeats.h"

#include "engine/ModFileRules.h"
#include "game/content/ContentModManifest.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <charconv>
#include <cmath>
#include <set>

namespace OpenYAMM::Game
{
namespace
{
constexpr int CoordinateLimit = 32767;
constexpr int QBitMaximum = 999999;

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

bool readInteger(const YAML::Node &node, int minimum, int maximum, int &value)
{
    if (!node || !node.IsScalar())
    {
        return false;
    }

    const std::string &text = node.Scalar();
    const std::from_chars_result parsed = std::from_chars(text.data(), text.data() + text.size(), value);
    return parsed.ec == std::errc() && parsed.ptr == text.data() + text.size() && value >= minimum && value <= maximum;
}

bool hasOnlyKeys(const YAML::Node &node, const std::set<std::string> &known, std::string &problem)
{
    std::set<std::string> seen;

    for (YAML::const_iterator entry = node.begin(); entry != node.end(); ++entry)
    {
        const std::string key = entry->first.IsScalar() ? entry->first.Scalar() : std::string();

        if (!known.contains(key) || !seen.insert(key).second)
        {
            problem = known.contains(key) ? "has the key '" + key + "' twice" : "has an unknown key '" + key + "'";
            return false;
        }
    }

    return true;
}

bool readQBits(const YAML::Node &node, const std::string &key, std::vector<uint32_t> &qbits, std::string &problem)
{
    if (!node)
    {
        return true;
    }

    bool valid = node.IsSequence() && node.size() > 0 && node.size() <= ContentModDefeatQBitLimit;

    for (size_t index = 0; valid && index < node.size(); ++index)
    {
        int qbit = 0;
        valid = readInteger(node[index], 1, QBitMaximum, qbit);
        qbits.push_back(uint32_t(qbit));
    }

    if (!valid)
    {
        problem = key + " is a list of 1 to " + std::to_string(ContentModDefeatQBitLimit)
            + " QBits, whole numbers from 1 to " + std::to_string(QBitMaximum);
    }

    return valid;
}

bool readWake(const YAML::Node &node, ContentModDefeat &defeat, std::string &problem)
{
    problem = "needs wake: {map, at: [x, y, z], facing}, with whole coordinates from -"
        + std::to_string(CoordinateLimit) + " to " + std::to_string(CoordinateLimit)
        + " and facing in whole degrees above -360 and below 360 (0 = east; left out, 0)";

    if (!node || !node.IsMap() || !hasOnlyKeys(node, {"map", "at", "facing"}, problem) || !node["map"]
        || !node["map"].IsScalar() || !node["at"] || !node["at"].IsSequence() || node["at"].size() != 3)
    {
        return false;
    }

    defeat.wakeMap = lowerAscii(node["map"].Scalar());

    if (!defeat.wakeMap.ends_with(".odm") && !defeat.wakeMap.ends_with(".blv"))
    {
        problem = "wake: map '" + node["map"].Scalar() + "' is no map file (.odm or .blv)";
        return false;
    }

    for (size_t axis = 0; axis < 3; ++axis)
    {
        if (!readInteger(node["at"][axis], -CoordinateLimit, CoordinateLimit, defeat.position[axis]))
        {
            return false;
        }
    }

    int facing = 0;

    if (node["facing"] && !readInteger(node["facing"], -359, 359, facing))
    {
        return false;
    }

    defeat.facingDegrees = (facing + 360) % 360;
    problem.clear();
    return true;
}

bool readVideo(const YAML::Node &node, ContentModDefeat &defeat, std::string &problem)
{
    if (!node)
    {
        return true;
    }

    const std::string video = node.IsScalar() ? node.Scalar() : std::string();
    defeat.video = video;
    const bool ownFile = defeat.hasOwnVideo();
    std::string stem = video;

    if (ownFile && lowerAscii(video).ends_with(".ogv"))
    {
        stem = video.substr(Engine::ModVideoFolder.size(), video.size() - Engine::ModVideoFolder.size() - 4);
    }

    // The player opens <folder>/<stem>.ogv, so the file's extension is lower case.
    const bool valid = !stem.empty() && stem.size() <= 96 && (!ownFile || video.ends_with(".ogv"))
        && std::all_of(stem.begin(), stem.end(), [](unsigned char character)
            { return std::isalnum(character) != 0 || character == '_' || character == '-'; });

    if (!valid)
    {
        problem = "video is a movie of the mod (assets/videos/<name>.ogv), a cutscene of the game by its name without "
            "extension, or none";
    }

    return valid;
}

bool readMaps(const YAML::Node &node, const std::vector<std::string> &ownMaps, ContentModDefeat &defeat,
    std::string &problem)
{
    if (!node)
    {
        defeat.maps = ownMaps;
        problem = ownMaps.empty() ? "is for the mod's own new maps (maps: kind new), and it has none" : "";
        return !ownMaps.empty();
    }

    if (!node.IsSequence() || node.size() == 0)
    {
        problem = "maps is a list of the mod's own new maps; leave it out for all of them";
        return false;
    }

    for (const YAML::Node &entry : node)
    {
        const std::string map = entry.IsScalar() ? lowerAscii(entry.Scalar()) : std::string();

        if (std::find(ownMaps.begin(), ownMaps.end(), map) == ownMaps.end()
            || std::find(defeat.maps.begin(), defeat.maps.end(), map) != defeat.maps.end())
        {
            problem = "maps: '" + map + "' is not one of the mod's own new maps (maps: kind new), each once";
            return false;
        }

        defeat.maps.push_back(map);
    }

    return true;
}
}

bool ContentModDefeat::hasOwnVideo() const
{
    return video && video->starts_with(Engine::ModVideoFolder);
}

bool parseContentModDefeats(const YAML::Node &node, ContentModManifest &manifest, std::string &errorMessage)
{
    if (!node.IsSequence() || node.size() == 0 || node.size() > ContentModDefeatLimit)
    {
        errorMessage = "defeats needs a list of 1 to " + std::to_string(ContentModDefeatLimit) + " rules";
        return false;
    }

    std::vector<std::string> ownMaps;

    for (const ContentModMapEntry &map : manifest.maps)
    {
        if (map.kind == ContentModMapKindNew)
        {
            ownMaps.push_back(lowerAscii(map.file));
        }
    }

    for (size_t index = 0; index < node.size(); ++index)
    {
        const YAML::Node &entry = node[index];
        ContentModDefeat defeat;
        std::string problem = "is a map";

        if (!entry.IsMap() || !hasOnlyKeys(entry, {"maps", "wake", "video", "qbits", "not_qbits"}, problem)
            || !readMaps(entry["maps"], ownMaps, defeat, problem) || !readWake(entry["wake"], defeat, problem)
            || !readVideo(entry["video"], defeat, problem)
            || !readQBits(entry["qbits"], "qbits", defeat.qbits, problem)
            || !readQBits(entry["not_qbits"], "not_qbits", defeat.notQBits, problem))
        {
            errorMessage = "defeats rule " + std::to_string(index + 1) + " " + problem;
            return false;
        }

        manifest.defeats.push_back(std::move(defeat));
    }

    return true;
}

std::optional<ContentModDefeatMatch> findContentModDefeat(
    const std::vector<ContentModManifest> &mods,
    const std::string &mapFile,
    const std::function<bool(uint32_t)> &hasQuestBit)
{
    const std::string map = lowerAscii(mapFile);

    for (const ContentModManifest &mod : mods)
    {
        for (const ContentModDefeat &defeat : mod.defeats)
        {
            if (std::find(defeat.maps.begin(), defeat.maps.end(), map) != defeat.maps.end()
                && std::all_of(defeat.qbits.begin(), defeat.qbits.end(), hasQuestBit)
                && std::none_of(defeat.notQBits.begin(), defeat.notQBits.end(), hasQuestBit))
            {
                return ContentModDefeatMatch{&mod, &defeat};
            }
        }
    }

    return std::nullopt;
}

std::vector<std::string> contentModDefeatProblems(
    const std::vector<ContentModManifest> &mods,
    const std::function<bool(const std::string &)> &gameMap,
    const std::function<bool(const std::string &)> &gameCutscene)
{
    std::vector<std::string> problems;
    const auto mapOwner = [&mods](const std::string &file) -> const ContentModManifest *
    {
        for (const ContentModManifest &mod : mods)
        {
            for (const ContentModMapEntry &map : mod.maps)
            {
                if (map.kind == ContentModMapKindNew && lowerAscii(map.file) == file)
                {
                    return &mod;
                }
            }
        }

        return nullptr;
    };

    for (const ContentModManifest &mod : mods)
    {
        for (size_t index = 0; index < mod.defeats.size(); ++index)
        {
            const ContentModDefeat &defeat = mod.defeats[index];
            const std::string where = mod.id + " mod.yml: defeats rule " + std::to_string(index + 1) + ": ";
            const ContentModManifest *pOwner = mapOwner(defeat.wakeMap);

            if (pOwner != nullptr ? !mod.reaches(pOwner->id) : !gameMap(defeat.wakeMap))
            {
                problems.push_back(where + "the party wakes on " + defeat.wakeMap + (pOwner != nullptr
                    ? ", a map of mod " + pOwner->id + ": require that mod to wake there"
                    : ", which is no map the game knows (a mod's map needs that mod on and required)"));
            }

            if (defeat.video && *defeat.video != ContentModDefeatNoVideo && !defeat.hasOwnVideo()
                && !gameCutscene(lowerAscii(*defeat.video)))
            {
                problems.push_back(where + "the game has no cutscene '" + *defeat.video + "'; a movie of the mod is "
                    "named by its file, assets/videos/<name>.ogv");
            }
        }
    }

    return problems;
}
}
