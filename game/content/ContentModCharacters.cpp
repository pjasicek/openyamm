#include "game/content/ContentModCharacters.h"

#include "game/content/ContentModManifest.h"
#include "game/content/ContentModTableCatalog.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <charconv>
#include <cstdio>
#include <map>
#include <set>

namespace OpenYAMM::Game
{
namespace
{
std::string cell(const ContentModRow &row, size_t column)
{
    if (column >= row.size())
    {
        return {};
    }

    const std::string &value = row[column];
    const size_t begin = value.find_first_not_of(" \t\r\n");
    return begin == std::string::npos ? std::string()
                                      : value.substr(begin, value.find_last_not_of(" \t\r\n") - begin + 1);
}

std::string lower(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

std::optional<uint32_t> number(const std::string &text)
{
    uint32_t value = 0;
    const char *pEnd = text.data() + text.size();
    return !text.empty() && std::from_chars(text.data(), pEnd, value).ptr == pEnd ? std::optional<uint32_t>(value)
                                                                                 : std::nullopt;
}

// An empty layer cell, or the game's spelling of none.
bool noLayer(const std::string &name)
{
    return name.empty() || name == "none" || name == "null" || name == "0";
}

std::string frameName(const std::string &prefix, int frame)
{
    char suffix[4] = {};
    std::snprintf(suffix, sizeof(suffix), "%02d", frame);
    return prefix + suffix;
}

// The published name of the character_data field in `column` (the provenance's name for it); empty when the column is
// not published.
std::string characterFieldName(size_t column)
{
    const ContentModTableDescriptor *pDescriptor = findContentModTable("character_data");

    if (pDescriptor != nullptr)
    {
        for (const ContentModField &field : pDescriptor->fields)
        {
            if (field.column == column)
            {
                return field.name;
            }
        }
    }

    return {};
}

// The rows a mod wrote, each with the source of its last write: its record's, else the last of its patched fields'.
std::map<std::string, ContentModSource> touchedRows(const ContentModTableProvenance &provenance)
{
    std::map<std::string, ContentModSource> rows;

    for (const ContentModRecordOrigin &record : provenance.records)
    {
        rows[record.key] = record.source;
    }

    for (const ContentModFieldOrigin &field : provenance.fields)
    {
        if (!field.source.mod.empty())
        {
            rows[field.key] = field.source;
        }
    }

    return rows;
}
}

std::vector<std::string> contentModCharacterProblems(
    const std::vector<ContentModRow> &characterRows,
    const ContentModTableProvenance &characters,
    const std::vector<ContentModRow> &rosterRows,
    const ContentModTableProvenance &roster,
    const std::vector<ContentModHandIn> &handIns,
    const std::function<bool(const std::string &mod, const std::string &icon)> &modIconExists,
    std::vector<std::string> &warnings)
{
    std::vector<std::string> problems;
    const std::map<std::string, ContentModSource> touchedCharacters = touchedRows(characters);
    std::map<uint32_t, const ContentModRow *> characterByNumber;
    std::set<std::string> gameLayers;
    std::set<std::string> gamePrefixes;
    const std::string facePrefixField = characterFieldName(ContentModCharacterFacePrefixColumn);

    for (const ContentModRow &row : characterRows)
    {
        const std::optional<uint32_t> id = number(cell(row, 0));

        if (!id || *id == 0)
        {
            continue;
        }

        characterByNumber[*id] = &row;
        const std::string key = "engine:character/" + std::to_string(*id);

        // The game's rows give the layers and faces to reuse, as the game ships them: what a cell held before any mod
        // patched it. A patched value is its mod's art and is checked as such below.
        if (characters.findRecord(key) != nullptr)
        {
            continue;
        }

        const auto shipped = [&characters, &key, &row](size_t column, const std::string &field)
        {
            const std::optional<std::string> before =
                field.empty() ? std::nullopt : characters.valueBeforePatches(key, field);
            return lower(before ? cell({*before}, 0) : cell(row, column));
        };

        for (const size_t column : ContentModCharacterLayerColumns)
        {
            gameLayers.insert(shipped(column, characterFieldName(column)));
        }

        gamePrefixes.insert(shipped(ContentModCharacterFacePrefixColumn, facePrefixField));
    }

    for (const auto &[key, lastSource] : touchedCharacters)
    {
        const std::optional<uint32_t> id = contentModCharacterNumber(key);
        const auto rowIt = id ? characterByNumber.find(*id) : characterByNumber.end();

        if (rowIt == characterByNumber.end())
        {
            continue;
        }

        const ContentModRow &row = *rowIt->second;
        const ContentModRecordOrigin *pRecord = characters.findRecord(key);
        // Whose value a cell holds: the mod that patched the field last, else the mod that added the record; nullptr
        // for a cell of a game row that no mod wrote. Another field's patch changes nothing here: a mod that renames
        // a required mod's character does not become the owner of its face.
        const auto cellSource = [&characters, &key, pRecord](const std::string &field) -> const ContentModSource *
        {
            const ContentModFieldOrigin *pField = field.empty() ? nullptr : characters.findField(key, field);
            return pField != nullptr ? &pField->source : (pRecord != nullptr ? &pRecord->source : nullptr);
        };
        const auto placeOf = [&id](const ContentModSource &source)
        {
            return source.text() + ": character_data " + std::to_string(*id) + ": ";
        };

        for (const size_t column : ContentModCharacterLayerColumns)
        {
            const ContentModSource *pSource = cellSource(characterFieldName(column));

            if (pSource == nullptr)
            {
                continue;
            }

            const std::string layer = lower(cell(row, column));
            const std::string own = pSource->mod + "_";

            if (noLayer(layer) || gameLayers.contains(layer)
                || (layer.starts_with(own) && modIconExists(pSource->mod, layer)))
            {
                continue;
            }

            problems.push_back(placeOf(*pSource) + "the doll layer '" + layer + "' is " + (layer.starts_with(own)
                ? "not among the mod's icons (assets/icons_x2/" + layer + ".png)"
                : "no layer of the game's portraits: reuse a game row's layers (a body of the same doll type), or "
                  "name an icon of the mod's own (" + own + "...)"));
        }

        const ContentModSource *pSource = cellSource(facePrefixField);

        if (pSource == nullptr)
        {
            continue;
        }

        const std::string where = placeOf(*pSource);
        const std::string own = pSource->mod + "_";
        const std::string prefix = lower(cell(row, ContentModCharacterFacePrefixColumn));

        if (prefix.starts_with(own))
        {
            int present = 0;

            for (int frame = 1; frame <= ContentModPortraitFrameCount; ++frame)
            {
                present += modIconExists(pSource->mod, frameName(prefix, frame)) ? 1 : 0;
            }

            if (!modIconExists(pSource->mod, frameName(prefix, 1)))
            {
                problems.push_back(where + "its face " + prefix + " has no frame 01: the mod's assets/icons_x2/ needs "
                    + frameName(prefix, 1) + ".png (118 x 158) at least");
            }
            else if (present < ContentModPortraitFrameCount)
            {
                warnings.push_back(where + "its face " + prefix + " has " + std::to_string(present) + " of "
                    + std::to_string(ContentModPortraitFrameCount) + " frames; the missing ones show frame 01");
            }
        }
        else if (!gamePrefixes.contains(prefix))
        {
            problems.push_back(where + "the face prefix '" + prefix + "' is neither the mod's own (" + own
                + "<name>, frames <prefix>01.png ... in assets/icons_x2/) nor a game row's prefix");
        }
    }

    for (const auto &[key, source] : touchedRows(roster))
    {
        const std::optional<uint32_t> id = contentModRosterNumber(key);
        const auto rowIt = std::find_if(rosterRows.begin(), rosterRows.end(),
            [&id](const ContentModRow &row) { return id && number(cell(row, 0)) == id; });

        if (rowIt == rosterRows.end())
        {
            continue;
        }

        const std::optional<uint32_t> picture = number(cell(*rowIt, ContentModRosterPictureColumn));

        if (!picture || !characterByNumber.contains(*picture + 1))
        {
            problems.push_back(source.text() + ": roster " + std::to_string(*id) + ": picture "
                + cell(*rowIt, ContentModRosterPictureColumn) + " names no portrait: it is a character_data number "
                "minus one (character " + std::to_string(picture.value_or(0) + 1) + " does not exist)");
        }
    }

    for (const ContentModHandIn &handIn : handIns)
    {
        if (handIn.recruit == 0)
        {
            continue;
        }

        const bool known = std::any_of(rosterRows.begin(), rosterRows.end(),
            [&handIn](const ContentModRow &row) { return number(cell(row, 0)) == handIn.recruit; });

        if (!known)
        {
            problems.push_back(handIn.source.text() + ": hand-in of topic " + std::to_string(handIn.topic)
                + ": recruit " + std::to_string(handIn.recruit) + " is no roster adventurer (table roster)");
        }
    }

    return problems;
}

std::vector<std::string> contentModRosterPictureOwnerProblems(
    const std::vector<ContentModRow> &rosterRows,
    const ContentModTableProvenance &roster,
    const ContentModTableProvenance &characters,
    const std::function<bool(const std::string &writer, const std::string &owner)> &reaches)
{
    std::vector<std::string> problems;
    const std::string pictureField = "picture";

    for (const auto &[key, lastSource] : touchedRows(roster))
    {
        const std::optional<uint32_t> id = contentModRosterNumber(key);
        const auto rowIt = std::find_if(rosterRows.begin(), rosterRows.end(),
            [&id](const ContentModRow &row) { return id && number(cell(row, 0)) == id; });
        const ContentModFieldOrigin *pField = roster.findField(key, pictureField);
        const ContentModRecordOrigin *pRecord = roster.findRecord(key);
        const ContentModSource *pWriter = pField != nullptr ? &pField->source
                                                            : pRecord != nullptr ? &pRecord->source : nullptr;
        const std::optional<uint32_t> picture =
            rowIt != rosterRows.end() ? number(cell(*rowIt, ContentModRosterPictureColumn)) : std::nullopt;

        if (pWriter == nullptr || !picture)
        {
            continue;
        }

        const ContentModRecordOrigin *pCharacter =
            characters.findRecord("engine:character/" + std::to_string(*picture + 1));

        if (pCharacter != nullptr && !reaches(pWriter->mod, pCharacter->source.mod))
        {
            problems.push_back(pWriter->text() + ": roster " + std::to_string(*id) + ": picture "
                + std::to_string(*picture) + " is the portrait character_data " + std::to_string(*picture + 1)
                + " of mod " + pCharacter->source.mod + ": add it to this mod's requires to wear it");
        }
    }

    return problems;
}

std::string contentModFaceAtlasManifestName(const std::string &frame)
{
    const std::string name = lower(frame);
    const size_t length = name.size();

    if (length < 3 || !std::isdigit(static_cast<unsigned char>(name[length - 1]))
        || !std::isdigit(static_cast<unsigned char>(name[length - 2])))
    {
        return {};
    }

    std::string set = name.substr(0, length - 2);

    if (set.ends_with('-'))
    {
        set.pop_back();
    }

    return set.empty() ? std::string() : "faces_" + set + ".yml";
}

std::vector<std::string> contentModFaceAtlasFrames(const std::string &manifestText)
{
    std::vector<std::string> frames;

    try
    {
        const YAML::Node manifest = YAML::Load(manifestText);

        if (!manifest.IsMap() || !manifest["schema_version"] || manifest["schema_version"].as<int>(0) != 1
            || !manifest["frames"].IsSequence())
        {
            return {};
        }

        for (const YAML::Node &frame : manifest["frames"])
        {
            if (!frame.IsScalar())
            {
                return {};
            }

            frames.push_back(lower(frame.Scalar()));
        }
    }
    catch (const YAML::Exception &)
    {
        return {};
    }

    return frames;
}

std::set<std::string> contentModFaceAtlasFramesLeftOut(
    const std::vector<std::string> &files,
    const std::function<std::string(const std::string &file)> &readText)
{
    const std::string icons = "assets/icons_x2/";
    std::set<std::string> leftOut;

    for (const std::string &file : files)
    {
        const std::string key = contentModPathKey(file);

        if (!key.starts_with(icons + "faces_") || !key.ends_with(".yml")
            || key.find('/', icons.size()) != std::string::npos)
        {
            continue;
        }

        const std::vector<std::string> frames = contentModFaceAtlasFrames(readText(file));

        for (size_t index = 1; index < frames.size(); ++index)
        {
            leftOut.insert(icons + frames[index] + ".png");
            leftOut.insert("assets/icons/" + frames[index] + ".png");
        }
    }

    return leftOut;
}
}
