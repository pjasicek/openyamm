#include "game/content/WorldDecorations.h"

#include "engine/AssetFileSystem.h"
#include "engine/TextTable.h"
#include "game/StringUtils.h"
#include "game/content/ContentModTableCatalog.h"

#include <algorithm>
#include <cctype>
#include <cstdint>
#include <limits>
#include <optional>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// The largest decoration number: decoration_list_id is 16-bit.
constexpr uint32_t MaxDecorationNumber = uint32_t(std::numeric_limits<uint16_t>::max()) + 1;

std::string trimmedCell(const std::vector<std::string> &row, size_t index)
{
    if (index >= row.size())
    {
        return {};
    }

    const std::string &value = row[index];
    size_t begin = 0;
    size_t end = value.size();

    while (begin < end && std::isspace(static_cast<unsigned char>(value[begin])) != 0)
    {
        ++begin;
    }

    while (end > begin && std::isspace(static_cast<unsigned char>(value[end - 1])) != 0)
    {
        --end;
    }

    return value.substr(begin, end - begin);
}

// The row's decoration number; none for header and comment lines.
std::optional<uint32_t> decorationNumber(const std::vector<std::string> &row)
{
    const std::string cell = trimmedCell(row, 0);

    if (cell.empty() || cell.size() > 9)
    {
        return std::nullopt;
    }

    for (const char character : cell)
    {
        if (std::isdigit(static_cast<unsigned char>(character)) == 0)
        {
            return std::nullopt;
        }
    }

    return uint32_t(std::stoul(cell));
}

bool readTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &virtualPath,
    std::vector<std::vector<std::string>> &rows,
    std::string &errorMessage)
{
    const std::optional<std::string> contents = assetFileSystem.readTextFile(virtualPath);

    if (!contents)
    {
        errorMessage = "could not read " + virtualPath;
        return false;
    }

    const std::optional<Engine::TextTable> table = Engine::TextTable::parseTabSeparated(*contents);

    if (!table)
    {
        errorMessage = "could not parse " + virtualPath;
        return false;
    }

    rows.clear();
    rows.reserve(table->getRowCount());

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        rows.push_back(table->getRow(rowIndex));
    }

    return true;
}
}

bool composeDecorationTableRows(
    const std::vector<std::vector<std::string>> &engineRows,
    const WorldDecorationRows *pWorldRows,
    std::vector<std::vector<std::string>> &composedRows,
    std::string &errorMessage)
{
    errorMessage.clear();
    composedRows = engineRows;

    if (pWorldRows == nullptr)
    {
        return true;
    }

    uint32_t engineLastNumber = 0;
    std::unordered_set<std::string> names;

    for (const std::vector<std::string> &row : engineRows)
    {
        if (const std::optional<uint32_t> number = decorationNumber(row))
        {
            engineLastNumber = std::max(engineLastNumber, *number);
            const std::string name = toLowerCopy(trimmedCell(row, 1));

            if (!name.empty())
            {
                names.insert(name);
            }
        }
    }

    const std::string owner = "world '" + pWorldRows->packageId + "' decorations";
    const ContentIdRangeDefinition &range = pWorldRows->idRange;

    if (range.begin <= engineLastNumber || range.begin > range.end || range.end > MaxDecorationNumber)
    {
        errorMessage = owner + " range " + std::to_string(range.begin) + "-" + std::to_string(range.end)
            + " must start past the engine's last decoration (" + std::to_string(engineLastNumber)
            + ") and end by " + std::to_string(MaxDecorationNumber);
        return false;
    }

    uint32_t previousNumber = 0;

    for (const std::vector<std::string> &row : pWorldRows->rows)
    {
        const std::optional<uint32_t> number = decorationNumber(row);

        if (!number)
        {
            continue;
        }

        const std::string name = toLowerCopy(trimmedCell(row, 1));
        const std::string label = owner + " row " + std::to_string(*number) + " (" + name + ")";

        if (*number < range.begin || *number > range.end)
        {
            errorMessage = label + " is outside the world's range " + std::to_string(range.begin) + "-"
                + std::to_string(range.end);
            return false;
        }

        if (*number <= previousNumber)
        {
            errorMessage = label + " repeats or comes before row " + std::to_string(previousNumber)
                + ": rows must be in increasing order";
            return false;
        }

        if (name.empty() || !names.insert(name).second)
        {
            errorMessage = label + (name.empty() ? " has no name" : " repeats a decoration name in use");
            return false;
        }

        previousNumber = *number;
        composedRows.push_back(row);
    }

    return true;
}

bool loadDecorationTableRows(
    const Engine::AssetFileSystem &assetFileSystem,
    std::vector<std::vector<std::string>> &rows,
    std::string &errorMessage)
{
    rows.clear();
    errorMessage.clear();
    std::vector<std::vector<std::string>> engineRows;

    if (!readTableRows(assetFileSystem, EngineDecorationTablePath, engineRows, errorMessage))
    {
        return false;
    }

    std::string manifestError;
    const WorldManifest manifest =
        loadActiveWorldManifestOrDefault(assetFileSystem, assetFileSystem.getActiveWorldId(), manifestError);

    if (!manifestError.empty())
    {
        errorMessage = "world.yml: " + manifestError;
        return false;
    }

    std::optional<WorldDecorationRows> worldRows;

    for (const TableContributionDefinition &contribution : manifest.tableContributions)
    {
        if (contribution.table != DecorationContributionTable)
        {
            continue;
        }

        const ContentIdRangeDefinition *pRange = manifest.findIdRange(contribution.idDomain);

        if (worldRows || contribution.mode != TableContributionMode::Append || pRange == nullptr)
        {
            errorMessage = "world '" + manifest.id
                + "' needs one decorations contribution, mode append, with a declared id range";
            return false;
        }

        worldRows = WorldDecorationRows{manifest.id, *pRange, {}};

        if (!readTableRows(
                assetFileSystem, "worlds/" + manifest.id + "/" + contribution.path, worldRows->rows, errorMessage))
        {
            return false;
        }
    }

    return composeDecorationTableRows(engineRows, worldRows ? &*worldRows : nullptr, rows, errorMessage);
}

void sortDecorationRowsByNumber(std::vector<std::vector<std::string>> &rows)
{
    std::stable_sort(rows.begin(), rows.end(),
        [](const std::vector<std::string> &left, const std::vector<std::string> &right)
        {
            return decorationNumber(left).value_or(0) < decorationNumber(right).value_or(0);
        });
}

bool appendWorldDecorationSpriteFrames(
    const Engine::AssetFileSystem &assetFileSystem,
    SpriteFrameTable &spriteFrameTable,
    std::string &errorMessage)
{
    errorMessage.clear();
    const std::string path =
        "worlds/" + assetFileSystem.getActiveWorldId() + "/rendering/sprite_frame_data_world_decorations.yml";
    const std::optional<std::string> contents = assetFileSystem.readTextFile(path);

    if (!contents)
    {
        return true;
    }

    std::string loadError;

    if (!spriteFrameTable.loadFromYaml(*contents, loadError, true))
    {
        errorMessage = path + ": " + loadError;
        return false;
    }

    return true;
}

std::string contentModDecorationModelsPath(const std::string &kind)
{
    return kind == "indoor_decoration_models" ? "models/indoor_decorations.yml" : "models/decorations.yml";
}

uint32_t lastDecorationNumber(const std::vector<std::vector<std::string>> &rows)
{
    uint32_t last = 0;

    for (const std::vector<std::string> &row : rows)
    {
        last = std::max(last, decorationNumber(row).value_or(0));
    }

    return last;
}

std::string contentModDecorationProblem(
    const ContentModIdRange *pDecorations,
    const ContentModIdRange *pSprites,
    const std::string &modId,
    uint32_t number,
    uint32_t engineLastNumber,
    const std::string &name,
    const std::string &flags,
    uint32_t spriteId,
    bool spriteTaken)
{
    const std::string decoration = "decoration " + std::to_string(number) + " (" + name + ")";
    const auto rangeText = [](const ContentModIdRange &range)
    {
        return std::to_string(range.begin) + "-" + std::to_string(range.end);
    };

    if (pDecorations == nullptr)
    {
        return decoration + ": the mod declares no idRanges decorations";
    }

    if (number < pDecorations->begin || number > pDecorations->end)
    {
        return decoration + " lies outside the mod's idRanges decorations " + rangeText(*pDecorations);
    }

    if (number <= engineLastNumber)
    {
        return decoration + ": a mod's decoration is numbered past the engine table's last row ("
            + std::to_string(engineLastNumber) + ")";
    }

    const std::string prefix = modId + "_";

    if (!toLowerCopy(name).starts_with(prefix) || name.size() == prefix.size())
    {
        return decoration + ": its name must start with " + prefix;
    }

    size_t begin = 0;
    const std::string flagText = trimmedCell({flags}, 0);
    const std::vector<std::string> &known = contentModDecorationFlags();

    while (flagText != "0" && begin < flagText.size())
    {
        const size_t comma = std::min(flagText.find(',', begin), flagText.size());
        const std::string flag = toLowerCopy(trimmedCell({flagText.substr(begin, comma - begin)}, 0));
        begin = comma + 1;

        if (std::none_of(known.begin(), known.end(),
                [&flag](const std::string &word) { return toLowerCopy(word) == flag; }))
        {
            std::string list;

            for (const std::string &word : known)
            {
                list += (list.empty() ? "" : ", ") + word;
            }

            return decoration + ": flag '" + flag + "' is no flag the game reads (0, or words from " + list + ")";
        }
    }

    if (pSprites == nullptr)
    {
        return decoration + ": the mod declares no idRanges sprites for its sprite";
    }

    if (spriteId < pSprites->begin || spriteId > pSprites->end)
    {
        return decoration + ": sprite " + std::to_string(spriteId) + " lies outside the mod's idRanges sprites "
            + rangeText(*pSprites);
    }

    if (spriteId < ContentModSpriteFirstId)
    {
        return decoration + ": a mod's sprite is numbered from " + std::to_string(ContentModSpriteFirstId)
            + " up (the game's own sprites lie below)";
    }

    if (spriteTaken)
    {
        return decoration + ": sprite " + std::to_string(spriteId)
            + " is another decoration's (each decoration needs a sprite of its own: its model is found through it)";
    }

    return {};
}

bool appendContentModDecorationSpriteFrames(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<std::vector<std::string>> &rows,
    SpriteFrameTable &spriteFrameTable,
    std::string &errorMessage)
{
    errorMessage.clear();
    const std::vector<Engine::PrivateModRoot> &mods = assetFileSystem.installedContentOptions().privateMods;

    if (mods.empty())
    {
        return true;
    }

    std::string yaml = "sprites:\n";
    bool any = false;

    for (const std::vector<std::string> &row : rows)
    {
        const std::string name = toLowerCopy(trimmedCell(row, 1));
        const std::string sprite = trimmedCell(row, 12);
        const bool modRow = decorationNumber(row) && std::any_of(mods.begin(), mods.end(),
            [&name](const Engine::PrivateModRoot &mod) { return name.starts_with(toLowerCopy(mod.id) + "_"); });

        if (!modRow || sprite.empty() || sprite.size() > 5
            || !std::all_of(sprite.begin(), sprite.end(),
                [](unsigned char character) { return std::isdigit(character) != 0; }))
        {
            continue;
        }

        const uint32_t spriteId = uint32_t(std::stoul(sprite));

        if (spriteId == 0 || spriteId > std::numeric_limits<uint16_t>::max()
            || spriteFrameTable.getFrame(uint16_t(spriteId), 0) != nullptr)
        {
            continue;
        }

        yaml += "- sprite_id: " + std::to_string(spriteId) + "\n  sprite_name: " + name
            + "\n  frames:\n  - {texture_name: pending, frame_length_raw: 0, flags: [First], scale: 1.0}\n";
        any = true;
    }

    std::string loadError;

    if (any && !spriteFrameTable.loadFromYaml(yaml, loadError, true))
    {
        errorMessage = "the content mods' decoration sprites: " + loadError;
        return false;
    }

    return true;
}
}
