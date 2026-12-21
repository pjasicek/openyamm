#include "game/content/ContentModMedia.h"

#include "game/content/ContentModTableCatalog.h"
#include "engine/ModFileRules.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>

namespace OpenYAMM::Game
{
namespace
{
std::string lowerTrimmed(const std::string &text)
{
    size_t begin = 0;
    size_t end = text.size();

    while (begin < end && std::isspace(static_cast<unsigned char>(text[begin])) != 0)
    {
        ++begin;
    }

    while (end > begin && std::isspace(static_cast<unsigned char>(text[end - 1])) != 0)
    {
        --end;
    }

    std::string lowered = text.substr(begin, end - begin);
    std::transform(lowered.begin(), lowered.end(), lowered.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return lowered;
}

std::string cell(const ContentModRow &row, size_t column)
{
    return column < row.size() ? lowerTrimmed(row[column]) : std::string();
}

// A name of the mod's own: its id and an underscore, then lower case letters, digits and underscores.
bool isOwnName(const std::string &modId, const std::string &name)
{
    const std::string prefix = modId + "_";
    return name.starts_with(prefix) && name.size() > prefix.size() && name.size() <= 96
        && std::all_of(name.begin(), name.end(), [](unsigned char character)
            { return std::islower(character) != 0 || std::isdigit(character) != 0 || character == '_'; });
}

// The rows a table's descriptor identifies, with the mod that added each.
template <typename Record, typename Fill>
std::vector<Record> recordsOf(const ContentModTableDescriptor &descriptor, const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance, Fill fill)
{
    std::vector<Record> records;

    for (const ContentModRow &row : rows)
    {
        const std::optional<ContentModRowIdentity> identity = descriptor.identify(row);
        const ContentModRecordOrigin *pOrigin = identity ? provenance.findRecord(identity->key) : nullptr;

        if (pOrigin == nullptr || pOrigin->source.mod.empty())
        {
            continue;
        }

        Record record;
        record.mod = pOrigin->source.mod;
        record.where = pOrigin->source.text();
        fill(row, record);
        records.push_back(std::move(record));
    }

    return records;
}
}

std::string contentModMusicFile(const std::string &name)
{
    return "assets/music/" + name + ".mp3";
}

std::vector<ContentModMusicTrack> contentModMusicTracks(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance)
{
    return recordsOf<ContentModMusicTrack>(musicModTable(), rows, provenance,
        [](const ContentModRow &row, ContentModMusicTrack &track)
        {
            // The composition checked the number's form and range.
            const std::string number = cell(row, ContentModMusicNumberColumn);
            track.track = number.empty() ? 0 : static_cast<uint32_t>(std::stoul(number));
            track.name = cell(row, ContentModMusicNameColumn);
        });
}

std::vector<ContentModLoadingPicture> contentModLoadingPictures(
    const std::vector<ContentModRow> &rows,
    const ContentModTableProvenance &provenance)
{
    return recordsOf<ContentModLoadingPicture>(loadingPicturesModTable(), rows, provenance,
        [](const ContentModRow &row, ContentModLoadingPicture &picture)
        {
            picture.map = cell(row, ContentModLoadingPictureMapColumn);
            picture.picture = cell(row, ContentModLoadingPictureNameColumn);
        });
}

std::string contentModMusicProblem(
    const ContentModIdRange *pRange,
    const ContentModMusicTrack &track,
    bool fileExists,
    bool gameTrackExists)
{
    const std::string what = "music " + std::to_string(track.track) + " (" + track.name + ")";

    if (pRange == nullptr)
    {
        return what + ": the mod declares no idRanges music";
    }

    if (track.track < pRange->begin || track.track > pRange->end)
    {
        return what + " lies outside the mod's idRanges music " + std::to_string(pRange->begin) + "-"
            + std::to_string(pRange->end);
    }

    if (track.track < ContentModMusicFirstTrack || track.track > ContentModMusicLastTrack)
    {
        return what + ": a mod's track is numbered from " + std::to_string(ContentModMusicFirstTrack) + " to "
            + std::to_string(ContentModMusicLastTrack) + ", above every track the game ships";
    }

    if (!isOwnName(track.mod, track.name))
    {
        return what + ": its name must start with " + track.mod + "_ and hold only lower case letters, digits and "
            "underscores";
    }

    if (gameTrackExists)
    {
        return what + ": the game has a track " + std::to_string(track.track) + " already (a mod never replaces one)";
    }

    if (!fileExists)
    {
        return what + ": its file " + contentModMusicFile(track.name) + " is not in the mod";
    }

    return {};
}

bool contentModMusicLooksLikeMp3(const std::string &head)
{
    size_t offset = 0;

    // An ID3v2 tag: "ID3", version, flags, then its size in four 7-bit bytes, plus a footer when flag 0x10 says so.
    if (head.size() >= 10 && head.compare(0, 3, "ID3") == 0)
    {
        size_t size = 0;

        for (size_t index = 6; index < 10; ++index)
        {
            const unsigned char byte = static_cast<unsigned char>(head[index]);

            if ((byte & 0x80) != 0)
            {
                return false;
            }

            size = (size << 7) | byte;
        }

        offset = 10 + size + ((static_cast<unsigned char>(head[5]) & 0x10) != 0 ? 10 : 0);
    }

    if (offset + 4 > head.size())
    {
        return false;
    }

    const unsigned char sync = static_cast<unsigned char>(head[offset]);
    const unsigned char second = static_cast<unsigned char>(head[offset + 1]);
    const unsigned char third = static_cast<unsigned char>(head[offset + 2]);
    const unsigned int version = (second >> 3) & 0x3;
    const unsigned int layer = (second >> 1) & 0x3;
    const unsigned int bitrate = third >> 4;
    const unsigned int sampleRate = (third >> 2) & 0x3;
    // Eleven set sync bits, an MPEG version (not the reserved 1), layer III (1), a bitrate that is neither free nor
    // bad, and a known sample rate.
    return sync == 0xFF && (second & 0xE0) == 0xE0 && version != 1 && layer == 1 && bitrate != 0 && bitrate != 15
        && sampleRate != 3;
}

std::string contentModMapMusicProblem(
    const std::string &mapFile,
    const std::string &mapOwner,
    uint32_t track,
    const std::string &trackOwner,
    bool ownerMayUse)
{
    if (track < ContentModMusicFirstTrack)
    {
        return {};
    }

    const std::string what = "map " + mapFile + " plays music " + std::to_string(track);

    if (trackOwner.empty())
    {
        return what + ", which no mod's music table holds";
    }

    if (mapOwner.empty())
    {
        return what + ", " + trackOwner + "'s own track: a mod's track plays only on its own new maps";
    }

    if (!ownerMayUse)
    {
        return what + ", " + trackOwner + "'s own track: " + mapOwner + " does not require " + trackOwner;
    }

    return {};
}

std::string contentModPictureProblem(
    const std::string &modId,
    const std::string &picture,
    const std::optional<std::string> &iconOwner)
{
    if (!isOwnName(modId, picture))
    {
        return "picture " + picture + ": its name must start with " + modId + "_ and hold only lower case letters, "
            "digits and underscores";
    }

    if (!iconOwner)
    {
        return "picture " + picture + ": the mod has no assets/icons_x2/" + picture + ".png (or a cooked "
            + picture + ".oytex beside it)";
    }

    if (*iconOwner != modId)
    {
        return "picture " + picture + ": " + (iconOwner->empty() ? std::string("the game") : "mod " + *iconOwner)
            + " has an icon of that name: a mod adds pictures, it never replaces one";
    }

    return {};
}

std::set<std::string> contentModCookedSourcesLeftOut(
    const std::string &manifestText,
    const std::vector<std::string> &files,
    const std::function<std::string(const std::string &file)> &readText)
{
    std::set<std::string> keys;

    for (const std::string &file : files)
    {
        keys.insert(contentModPathKey(file));
    }

    std::set<std::string> leftOut;
    for (const std::string &key : keys)
    {
        if (key.starts_with("assets/textures_x4/") && key.ends_with(".png"))
        {
            const std::string cooked = key.substr(7, key.size() - 11) + ".oytex";
            if (keys.contains("assets/" + cooked)
                && keys.contains("cooked/android/assets/" + Engine::modMobileTexturePath(cooked)))
            {
                leftOut.insert(key);
            }
        }
    }

    try
    {
        const YAML::Node tables = YAML::Load(manifestText)["tables"];

        if (!tables || !tables.IsSequence())
        {
            return leftOut;
        }

        for (const YAML::Node &table : tables)
        {
            if (!table.IsMap() || !table["table"] || !table["table"].IsScalar()
                || table["table"].Scalar() != "loading_pictures" || !table["append"] || !table["append"].IsScalar())
            {
                continue;
            }

            const YAML::Node rows = YAML::Load(readText(table["append"].Scalar()));

            for (size_t index = 0; rows.IsSequence() && index < rows.size(); ++index)
            {
                const YAML::Node picture = rows[index].IsMap() ? rows[index]["picture"] : YAML::Node();

                if (!picture || !picture.IsScalar())
                {
                    continue;
                }

                const std::string stem = "assets/icons_x2/" + lowerTrimmed(picture.Scalar());

                if (keys.contains(stem + ".png") && keys.contains(stem + ".oytex"))
                {
                    leftOut.insert(stem + ".png");
                }
            }
        }
    }
    catch (const YAML::Exception &)
    {
        return {};
    }

    return leftOut;
}

std::vector<std::string> contentModMapLoadingPictures(
    const std::unordered_map<std::string, std::vector<std::string>> &picturesByMap,
    const std::string &mapFile)
{
    const auto found = picturesByMap.find(lowerTrimmed(mapFile));
    return found != picturesByMap.end() ? found->second : std::vector<std::string>();
}

std::string contentModAmbientSoundProblem(
    const std::string &sound,
    const std::optional<std::string> &modSoundOwner,
    bool ownerReachable,
    bool gameSoundExists)
{
    if (modSoundOwner)
    {
        return ownerReachable ? std::string()
                              : "sound " + sound + " is mod " + *modSoundOwner + "'s: require that mod to play it";
    }

    return gameSoundExists ? std::string()
                           : "no sound is named " + sound + ": neither one of the mod's sounds table (or of a mod it "
                             "requires) nor a file audio/" + sound + ".wav of the game";
}

std::string contentModSoundProblem(
    const ContentModIdRange *pRange,
    const std::string &modId,
    uint32_t soundId,
    const std::string &name,
    const std::string &positional,
    bool clipExists,
    bool gameClipExists)
{
    const std::string sound = "sound " + std::to_string(soundId) + " (" + name + ")";

    if (pRange == nullptr)
    {
        return sound + ": the mod declares no idRanges sounds";
    }

    if (soundId < pRange->begin || soundId > pRange->end)
    {
        return sound + " lies outside the mod's idRanges sounds " + std::to_string(pRange->begin) + "-"
            + std::to_string(pRange->end);
    }

    if (soundId < ContentModSoundFirstId)
    {
        return sound + ": a mod's sound is numbered from " + std::to_string(ContentModSoundFirstId)
            + " up (event scripts play a lower number as one of the engine's sounds)";
    }

    const std::string prefix = modId + "_";
    const bool plain = std::all_of(name.begin(), name.end(), [](unsigned char character)
        {
            return std::islower(character) != 0 || std::isdigit(character) != 0 || character == '_';
        });

    if (!name.starts_with(prefix) || name.size() == prefix.size() || !plain)
    {
        return sound + ": its name must start with " + prefix + " and hold only lower case letters, digits and "
            "underscores";
    }

    const std::string lowerPositional = lowerTrimmed(positional);

    if (!lowerPositional.empty() && lowerPositional != "0" && lowerPositional != "3d")
    {
        return sound + ": positional is 0 or 3D, not '" + positional + "'";
    }

    if (gameClipExists)
    {
        return sound + ": the game has a clip audio/" + name + ".wav already";
    }

    if (!clipExists)
    {
        return sound + ": its clip assets/audio/" + name + ".wav is not in the mod";
    }

    return {};
}

std::string musicTrackVirtualPath(int track, const std::unordered_map<int, std::string> &contentModTracks)
{
    const auto found = contentModTracks.find(track);
    return found != contentModTracks.end() ? found->second : "Music/" + std::to_string(track) + ".mp3";
}
}
