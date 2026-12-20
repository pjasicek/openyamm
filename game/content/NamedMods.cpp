#include "game/content/NamedMods.h"

#include "engine/ModFileRules.h"
#include "engine/TextTable.h"
#include "engine/update/Sha256.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/content/ContentTableComposer.h"
#include "game/content/RulesetDefinition.h"
#include "game/tables/MapStats.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <exception>
#include <fstream>
#include <iostream>
#include <set>
#include <sstream>
#include <system_error>

namespace OpenYAMM::Game
{
namespace
{
constexpr const char *EngineDataTableRoot = "engine/data_tables/";
constexpr const char *MapsDomain = "maps";

std::string pathText(const std::filesystem::path &path)
{
    const std::u8string text = path.generic_u8string();
    return std::string(text.begin(), text.end());
}

std::optional<std::string> readFileText(const std::filesystem::path &path)
{
    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        return std::nullopt;
    }

    std::ostringstream text;
    text << file.rdbuf();
    return text.str();
}

// A path inside the mod's folder: relative, forward slashes, no `..` and no drive.
bool isContainedRelativePath(const std::string &path)
{
    if (path.empty() || path.front() == '/' || path.find('\\') != std::string::npos
        || path.find(':') != std::string::npos)
    {
        return false;
    }

    std::istringstream parts(path);
    std::string part;

    while (std::getline(parts, part, '/'))
    {
        if (part.empty() || part == "." || part == "..")
        {
            return false;
        }
    }

    return true;
}

bool scalarText(const YAML::Node &node, const char *pKey, std::string &value, std::string &errorMessage)
{
    const YAML::Node child = node[pKey];

    if (!child)
    {
        return true;
    }

    if (!child.IsScalar())
    {
        errorMessage = std::string("'") + pKey + "' must be text";
        return false;
    }

    value = child.Scalar();
    return true;
}

const ContentIdRangeDefinition *findRange(const std::vector<ContentIdRangeDefinition> &ranges, const char *pDomain)
{
    for (const ContentIdRangeDefinition &range : ranges)
    {
        if (range.domain == pDomain)
        {
            return &range;
        }
    }

    return nullptr;
}

bool inRange(const ContentIdRangeDefinition *pRange, uint32_t value)
{
    return pRange != nullptr && pRange->begin <= value && value <= pRange->end;
}

std::string rangeText(const ContentIdRangeDefinition &range)
{
    return std::to_string(range.begin) + "-" + std::to_string(range.end);
}

std::optional<std::vector<std::vector<std::string>>> tableRows(const std::string &text)
{
    const std::optional<Engine::TextTable> table = Engine::TextTable::parseTabSeparated(text);

    if (!table)
    {
        return std::nullopt;
    }

    std::vector<std::vector<std::string>> rows;

    for (size_t rowIndex = 0; rowIndex < table->getRowCount(); ++rowIndex)
    {
        const std::vector<std::string> &row = table->getRow(rowIndex);
        const bool blank = std::all_of(row.begin(), row.end(),
            [](const std::string &cell)
            {
                return cell.find_first_not_of(" \t\r\n") == std::string::npos;
            });

        if (!blank)
        {
            rows.push_back(row);
        }
    }

    return rows;
}

// The reason `mod` cannot be on beside the owners and the mods already on, or empty.
std::string clashReason(
    const NamedModManifest &mod,
    const std::vector<NamedModRangeOwner> &owners,
    const std::vector<const NamedModManifest *> &earlier)
{
    const ContentIdRangeDefinition *pOwnMaps = findRange(mod.idRanges, MapsDomain);

    for (uint32_t number : mod.mapNumbers)
    {
        if (pOwnMaps != nullptr && !inRange(pOwnMaps, number))
        {
            return "map number " + std::to_string(number) + " is outside its own maps range " + rangeText(*pOwnMaps);
        }
    }

    for (const NamedModRangeOwner &owner : owners)
    {
        if (const std::optional<std::string> domain = overlappingContentIdRange(mod.idRanges, owner.ranges))
        {
            return "its " + *domain + " ids overlap those of " + owner.name;
        }

        for (uint32_t number : mod.mapNumbers)
        {
            if (inRange(findRange(owner.ranges, MapsDomain), number))
            {
                return "map number " + std::to_string(number) + " lies in the maps range of " + owner.name;
            }
        }
    }

    for (const NamedModManifest *pOther : earlier)
    {
        if (const std::optional<std::string> domain = overlappingContentIdRange(mod.idRanges, pOther->idRanges))
        {
            return "its " + *domain + " ids overlap those of mod " + pOther->id;
        }

        const ContentIdRangeDefinition *pOtherMaps = findRange(pOther->idRanges, MapsDomain);

        for (uint32_t number : mod.mapNumbers)
        {
            if (inRange(pOtherMaps, number)
                || std::find(pOther->mapNumbers.begin(), pOther->mapNumbers.end(), number) != pOther->mapNumbers.end())
            {
                return "map number " + std::to_string(number) + " belongs to mod " + pOther->id;
            }
        }

        for (uint32_t number : pOther->mapNumbers)
        {
            if (inRange(pOwnMaps, number))
            {
                return "its maps range " + rangeText(*pOwnMaps) + " holds map number " + std::to_string(number)
                    + " of mod " + pOther->id;
            }
        }

        for (const NamedModMap &map : mod.maps)
        {
            for (const NamedModMap &otherMap : pOther->maps)
            {
                if (map.kind == "new" && otherMap.kind == "new" && map.world == otherMap.world
                    && map.file == otherMap.file)
                {
                    return "its new map " + map.file + " is a new map of mod " + pOther->id + " too";
                }
            }
        }
    }

    return {};
}

NamedModEntry *findMutable(NamedModCatalog &catalog, const std::string &id)
{
    for (NamedModEntry &entry : catalog.mods)
    {
        if (entry.id == id)
        {
            return &entry;
        }
    }

    return nullptr;
}

// The first mod On whose rows do not apply to the tables as mounted (each table read, then every mod's rows in order;
// map_stats.txt is parsed as the game parses it), with the reason; nullopt when all apply.
std::optional<std::pair<std::string, std::string>> firstModWithFailingRows(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::vector<NamedModManifest> &mods)
{
    std::set<std::string> tables;

    for (const NamedModManifest &mod : mods)
    {
        for (const NamedModTable &table : mod.tables)
        {
            tables.insert(table.table);
        }
    }

    for (const std::string &table : tables)
    {
        const std::string virtualPath = EngineDataTableRoot + table;
        const std::optional<std::string> text = assetFileSystem.readTextFile(virtualPath);
        const std::optional<Engine::TextTable> parsed = text ? Engine::TextTable::parseTabSeparated(*text)
                                                             : std::nullopt;
        // The table as the game reads it, blank rows included.
        std::vector<std::vector<std::string>> rows;

        for (size_t rowIndex = 0; parsed && rowIndex < parsed->getRowCount(); ++rowIndex)
        {
            rows.push_back(parsed->getRow(rowIndex));
        }

        for (const NamedModManifest &mod : mods)
        {
            bool changed = false;

            for (const NamedModTable &modTable : mod.tables)
            {
                if (modTable.table != table)
                {
                    continue;
                }

                if (!parsed)
                {
                    return std::make_pair(mod.id, table + ": the game has no table " + virtualPath);
                }

                std::string error;

                if (!applyNamedModTable(rows, modTable, error))
                {
                    return std::make_pair(mod.id, table + ": " + error);
                }

                changed = true;
            }

            MapStats mapStats;

            if (changed && table == "map_stats.txt" && !mapStats.loadFromRows(rows))
            {
                return std::make_pair(mod.id, table + ": the table does not load with them (the line above says why)");
            }
        }
    }

    return std::nullopt;
}
}

std::optional<NamedModManifest> parseNamedModManifest(
    const std::string &yamlText,
    const std::string &folderName,
    std::string &errorMessage)
{
    errorMessage.clear();
    NamedModManifest manifest;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root || !root.IsMap())
        {
            errorMessage = "mod.yml must be a map";
            return std::nullopt;
        }

        static const std::set<std::string> KnownKeys = {"format", "id", "name", "version", "author", "description",
            "worlds", "maps", "tables", "map_numbers", "idRanges"};

        for (YAML::const_iterator iterator = root.begin(); iterator != root.end(); ++iterator)
        {
            if (!iterator->first.IsScalar() || !KnownKeys.contains(iterator->first.Scalar()))
            {
                errorMessage = "mod.yml has an unknown key '" + iterator->first.as<std::string>("") + "'";
                return std::nullopt;
            }
        }

        if (!root["format"] || !root["format"].IsScalar() || root["format"].as<int>(0) != NamedModManifestFormat)
        {
            errorMessage = "mod.yml needs format: " + std::to_string(NamedModManifestFormat);
            return std::nullopt;
        }

        if (!scalarText(root, "id", manifest.id, errorMessage) || !scalarText(root, "name", manifest.name, errorMessage)
            || !scalarText(root, "version", manifest.version, errorMessage)
            || !scalarText(root, "author", manifest.author, errorMessage)
            || !scalarText(root, "description", manifest.description, errorMessage))
        {
            return std::nullopt;
        }

        if (!isValidNamedModId(manifest.id) || manifest.id != folderName)
        {
            errorMessage = "id '" + manifest.id + "' must be lower case letters, digits and underscores, not engine "
                "or worlds, and the name of its folder '" + folderName + "'";
            return std::nullopt;
        }

        if (manifest.name.empty() || manifest.version.empty())
        {
            errorMessage = "mod.yml needs a name and a version";
            return std::nullopt;
        }

        if (const YAML::Node worlds = root["worlds"])
        {
            if (!worlds.IsSequence())
            {
                errorMessage = "'worlds' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &world : worlds)
            {
                if (!world.IsScalar() || world.Scalar().empty())
                {
                    errorMessage = "'worlds' must list world ids";
                    return std::nullopt;
                }

                manifest.worlds.push_back(world.Scalar());
            }
        }

        if (const YAML::Node maps = root["maps"])
        {
            if (!maps.IsSequence())
            {
                errorMessage = "'maps' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &mapNode : maps)
            {
                NamedModMap map;

                if (!mapNode.IsMap() || !scalarText(mapNode, "file", map.file, errorMessage)
                    || !scalarText(mapNode, "world", map.world, errorMessage)
                    || !scalarText(mapNode, "kind", map.kind, errorMessage))
                {
                    errorMessage = "each of 'maps' needs a file, a world and a kind";
                    return std::nullopt;
                }

                if (map.file.empty() || map.world.empty() || (map.kind != "new" && map.kind != "overlay"))
                {
                    errorMessage = "each of 'maps' needs a file, a world and a kind new or overlay";
                    return std::nullopt;
                }

                std::transform(map.file.begin(), map.file.end(), map.file.begin(),
                    [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
                manifest.maps.push_back(std::move(map));
            }
        }

        if (const YAML::Node tables = root["tables"])
        {
            if (!tables.IsSequence())
            {
                errorMessage = "'tables' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &tableNode : tables)
            {
                NamedModTable table;

                if (!tableNode.IsMap() || !scalarText(tableNode, "table", table.table, errorMessage)
                    || !scalarText(tableNode, "override", table.overridePath, errorMessage)
                    || !scalarText(tableNode, "append", table.appendPath, errorMessage))
                {
                    errorMessage = "each of 'tables' needs a table and its override or append file";
                    return std::nullopt;
                }

                if (!isContainedRelativePath(table.table) || (table.overridePath.empty() && table.appendPath.empty())
                    || (!table.overridePath.empty() && !isContainedRelativePath(table.overridePath))
                    || (!table.appendPath.empty() && !isContainedRelativePath(table.appendPath)))
                {
                    errorMessage = "table '" + table.table + "' needs an override or append file inside the mod";
                    return std::nullopt;
                }

                manifest.tables.push_back(std::move(table));
            }
        }

        if (const YAML::Node numbers = root["map_numbers"])
        {
            if (!numbers.IsSequence())
            {
                errorMessage = "'map_numbers' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &numberNode : numbers)
            {
                const int number = numberNode.IsScalar() ? numberNode.as<int>(0) : 0;

                if (number < 1 || std::find(manifest.mapNumbers.begin(), manifest.mapNumbers.end(),
                                      static_cast<uint32_t>(number)) != manifest.mapNumbers.end())
                {
                    errorMessage = "'map_numbers' must list different numbers from 1";
                    return std::nullopt;
                }

                manifest.mapNumbers.push_back(static_cast<uint32_t>(number));
            }
        }

        if (!parseContentIdRanges(root["idRanges"], "mod.yml", manifest.idRanges, errorMessage))
        {
            return std::nullopt;
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("mod.yml: ") + exception.what();
        return std::nullopt;
    }

    return manifest;
}

const NamedModEntry *NamedModCatalog::find(const std::string &id) const
{
    for (const NamedModEntry &entry : mods)
    {
        if (entry.id == id)
        {
            return &entry;
        }
    }

    return nullptr;
}

std::vector<NamedModManifest> NamedModCatalog::mountedManifests() const
{
    std::vector<NamedModManifest> manifests;

    for (const std::string &id : mountOrder)
    {
        const NamedModEntry *pEntry = find(id);

        if (pEntry != nullptr && pEntry->manifest)
        {
            manifests.push_back(*pEntry->manifest);
        }
    }

    return manifests;
}

std::vector<ContentModManifest> NamedModCatalog::contentManifests() const
{
    std::vector<ContentModManifest> manifests;

    for (const std::string &id : contentOrder)
    {
        const NamedModEntry *pEntry = find(id);

        if (pEntry != nullptr && pEntry->contentManifest)
        {
            manifests.push_back(*pEntry->contentManifest);
        }
    }

    return manifests;
}

std::vector<ContentModManifest> NamedModCatalog::translationManifests() const
{
    std::vector<ContentModManifest> manifests;

    for (const std::string &id : translationOrder)
    {
        const NamedModEntry *pEntry = find(id);

        if (pEntry != nullptr && pEntry->contentManifest)
        {
            manifests.push_back(*pEntry->contentManifest);
        }
    }

    return manifests;
}

std::vector<Engine::PrivateModRoot> NamedModCatalog::privateRoots() const
{
    std::vector<Engine::PrivateModRoot> roots;

    for (const std::vector<std::string> *pOrder : {&contentOrder, &translationOrder})
    {
        for (const std::string &id : *pOrder)
        {
            const NamedModEntry *pEntry = find(id);

            if (pEntry == nullptr || !pEntry->contentManifest)
            {
                continue;
            }

            ContentModServedFiles served = contentModServedFiles(*pEntry->contentManifest);
            Engine::PrivateModRoot root;
            root.id = id;
            root.files = std::move(served.files);
            root.directories = std::move(served.directories);
            roots.push_back(std::move(root));
        }
    }

    return roots;
}

NamedModCatalog readNamedModCatalog(const std::filesystem::path &modsRoot)
{
    NamedModCatalog catalog;
    catalog.modsRoot = modsRoot;
    std::error_code error;

    if (modsRoot.empty() || !std::filesystem::is_directory(modsRoot, error))
    {
        return catalog;
    }

    const std::filesystem::path enabledPath = modsRoot / EnabledModListFileName;

    if (std::filesystem::is_regular_file(enabledPath, error))
    {
        const std::optional<std::string> text = readFileText(enabledPath);
        std::optional<std::vector<std::string>> ids = text ? parseEnabledModList(*text, catalog.enabledListError)
                                                           : std::nullopt;

        if (!text)
        {
            catalog.enabledListError = "enabled.yml cannot be read";
        }

        if (ids)
        {
            catalog.enabledIds = std::move(*ids);
        }
    }

    for (std::filesystem::directory_iterator entry(modsRoot, error), end; !error && entry != end;
         entry.increment(error))
    {
        std::error_code typeError;
        const std::filesystem::path manifestPath = entry->path() / NamedModManifestFileName;

        // The installer's staging and previous folders (ContentModInstaller.h), and any other dot folder, hold no mod.
        if (pathText(entry->path().filename()).starts_with(".") || !entry->is_directory(typeError)
            || !std::filesystem::is_regular_file(manifestPath, typeError))
        {
            continue;
        }

        NamedModEntry mod;
        mod.id = pathText(entry->path().filename());
        const std::optional<std::string> text = readFileText(manifestPath);
        std::string manifestError = "mod.yml cannot be read";
        const std::optional<uint32_t> format = text ? readModManifestFormat(*text, manifestError) : std::nullopt;
        mod.format = format.value_or(0);
        // A mod the list does not name is off: its manifest alone lists it, and its files wait until it is on.
        mod.metadataOnly =
            std::find(catalog.enabledIds.begin(), catalog.enabledIds.end(), mod.id) == catalog.enabledIds.end();

        if (format == ContentModManifestFormat)
        {
            mod.contentManifest = mod.metadataOnly ? parseContentModManifest(*text, mod.id, manifestError)
                                                   : readContentModFolder(entry->path(), *text, mod.id, manifestError);

            if (!mod.contentManifest)
            {
                mod.reason = manifestError;
                mod.code = ContentModProblemCode::Manifest;
            }

            catalog.mods.push_back(std::move(mod));
            continue;
        }

        if (format && *format != NamedModManifestFormat)
        {
            manifestError = "mod.yml has format " + std::to_string(*format) + "; this game reads formats 1 and 2";
        }
        else if (format)
        {
            mod.manifest = parseNamedModManifest(*text, mod.id, manifestError);
        }

        for (size_t index = 0; mod.manifest && !mod.metadataOnly && index < mod.manifest->tables.size(); ++index)
        {
            NamedModTable &table = mod.manifest->tables[index];

            for (const auto &[pPath, pText] : {std::pair{&table.overridePath, &table.overrideText},
                     std::pair{&table.appendPath, &table.appendText}})
            {
                if (pPath->empty())
                {
                    continue;
                }

                const std::optional<std::string> rowsText = readFileText(entry->path() / *pPath);

                if (!rowsText)
                {
                    manifestError = "its table file " + *pPath + " cannot be read";
                    mod.manifest.reset();
                    break;
                }

                *pText = *rowsText;
            }
        }

        if (!mod.manifest)
        {
            mod.reason = manifestError;
            mod.code = ContentModProblemCode::Manifest;
        }

        catalog.mods.push_back(std::move(mod));
    }

    std::sort(catalog.mods.begin(), catalog.mods.end(),
        [](const NamedModEntry &left, const NamedModEntry &right) { return left.id < right.id; });
    return catalog;
}

bool collectNamedModResolveContext(
    const Engine::AssetFileSystem &assetFileSystem,
    NamedModResolveContext &context,
    std::string &errorMessage)
{
    std::vector<WorldManifest> worlds;

    if (!loadMountedWorldManifests(assetFileSystem, worlds, errorMessage))
    {
        return false;
    }

    context.worlds = std::vector<std::string>();

    for (const WorldManifest &world : worlds)
    {
        std::vector<ContentIdRangeDefinition> ranges = world.idRanges;

        // world.yml's own `qbits` block reserves like an idRanges entry (MM9's 90000-99999), bits no journal row
        // names included.
        if (world.qbits.declared && findRange(ranges, "qbits") == nullptr)
        {
            ranges.push_back({"qbits", world.qbits.begin, world.qbits.end});
        }

        // A range also keeps its numbers in the lookup of each numbered table a contribution in it adds rows to, as the
        // game finds them: Xeen's `transport` under transport_locations, its `npc_topics` under npc_texts too (its
        // npc_topic_text.txt rows are numbered there).
        for (const TableContributionDefinition &contribution : world.tableContributions)
        {
            const ContentModTableDescriptor *pTable = findContentModTableOfWorldFile(contribution.path);
            const ContentIdRangeDefinition *pRange = findRange(world.idRanges, contribution.idDomain.c_str());

            if (pTable == nullptr || pRange == nullptr)
            {
                continue;
            }

            const ContentIdRangeDefinition lookupRange{pTable->idDomain, pRange->begin, pRange->end};
            const bool known = std::any_of(ranges.begin(), ranges.end(),
                [&lookupRange](const ContentIdRangeDefinition &range)
                {
                    return canonicalContentIdDomain(range.domain).value_or(range.domain) == lookupRange.domain
                        && range.begin == lookupRange.begin && range.end == lookupRange.end;
                });

            if (!known)
            {
                ranges.push_back(lookupRange);
            }
        }

        context.owners.push_back({"world " + world.id, std::move(ranges)});
        context.worlds->push_back(world.id);
        context.packageIds.push_back(world.id);
    }

    std::vector<RulesetDefinition> rulesets;

    if (!loadAvailableRulesets(assetFileSystem, rulesets, errorMessage))
    {
        return false;
    }

    for (const RulesetDefinition &ruleset : rulesets)
    {
        context.packageIds.push_back(ruleset.id);

        if (!ruleset.idRanges.empty())
        {
            context.owners.push_back({"ruleset " + ruleset.id, ruleset.idRanges});
        }
    }

    // Every layer package, whether it is always on or a scenario's: a mod must be playable under each.
    for (const std::string &layerId : assetFileSystem.enumerate(LayersRoot))
    {
        const std::optional<std::string> text =
            assetFileSystem.readTextFile(layerPackageRoot(layerId) + "layer.yml");

        if (!text)
        {
            continue;
        }

        const std::optional<LayerDefinition> layer = parseLayerDefinition(*text, layerId, errorMessage);

        if (!layer)
        {
            errorMessage = "layer " + layerId + ": " + errorMessage;
            return false;
        }

        context.packageIds.push_back(layer->id);

        if (!layer->idRanges.empty())
        {
            context.owners.push_back({"layer " + layer->id, layer->idRanges});
        }
    }

    // The game's own records: no mod's range may hold one.
    return collectContentShippedIds(
        [&assetFileSystem](const std::string &path) { return assetFileSystem.readTextFile(path); },
        context.shippedIds, errorMessage);
}

void resolveNamedMods(NamedModCatalog &catalog, const NamedModResolveContext &context)
{
    const std::vector<NamedModRangeOwner> &owners = context.owners;
    catalog.missingIds.clear();
    catalog.mountOrder.clear();
    catalog.contentOrder.clear();
    catalog.translationOrder.clear();
    catalog.contentClaims.clear();
    catalog.contentSelectionProblem.clear();
    std::vector<const NamedModManifest *> accepted;
    std::vector<ContentModManifest> contentCandidates;

    for (NamedModEntry &entry : catalog.mods)
    {
        entry.state = NamedModState::Off;

        if (entry.manifest || entry.contentManifest)
        {
            entry.reason.clear();
            entry.code.clear();
            entry.args.clear();
        }
    }

    for (const std::string &id : catalog.enabledIds)
    {
        NamedModEntry *pEntry = findMutable(catalog, id);

        if (pEntry == nullptr)
        {
            catalog.missingIds.push_back(id);
            continue;
        }

        pEntry->state = NamedModState::Refused;

        // Listed after the folder was read: its files were not read, so it cannot be checked until the next read.
        if (pEntry->metadataOnly)
        {
            pEntry->reason = "it was off when the mods folder was read; it is read and checked at the next start";
            pEntry->code = ContentModProblemCode::Manifest;
            continue;
        }

        if (pEntry->contentManifest)
        {
            // Decided together below, once the format 1 mods that are on are known.
            contentCandidates.push_back(*pEntry->contentManifest);
            continue;
        }

        if (!pEntry->manifest)
        {
            continue;
        }

        pEntry->reason = clashReason(*pEntry->manifest, owners, accepted);
        pEntry->code = pEntry->reason.empty() ? std::string() : std::string(ContentModProblemCode::Ids);

        if (pEntry->reason.empty())
        {
            pEntry->state = NamedModState::On;
            catalog.mountOrder.push_back(id);
            accepted.push_back(&*pEntry->manifest);
        }
    }

    if (contentCandidates.empty())
    {
        return;
    }

    // The content mods against every number that is spoken for: the owners' ranges, and the ranges and map numbers
    // of the format 1 mods that are on. Their rows are in the tables the content mods compose into as well.
    ContentModSelectionContext selectionContext;
    selectionContext.worldsKnown = context.worlds.has_value();
    selectionContext.worlds = context.worlds.value_or(std::vector<std::string>());
    selectionContext.packageIds = context.packageIds;

    for (const NamedModRangeOwner &owner : owners)
    {
        for (const ContentIdRangeDefinition &range : owner.ranges)
        {
            selectionContext.reservations.push_back(
                contentIdReservation(owner.name, range.domain, range.begin, range.end));
        }
    }

    for (const NamedModManifest *pOverlay : accepted)
    {
        for (const ContentIdRangeDefinition &range : pOverlay->idRanges)
        {
            selectionContext.reservations.push_back(
                contentIdReservation("mod " + pOverlay->id, range.domain, range.begin, range.end));
        }

        for (uint32_t number : pOverlay->mapNumbers)
        {
            selectionContext.reservations.push_back(
                contentIdReservation("mod " + pOverlay->id, MapsDomain, number, number));
        }
    }

    // After the owners and the mods, so that a clash names the declared block before the file its rows are in.
    selectionContext.reservations.insert(selectionContext.reservations.end(), context.shippedIds.begin(),
        context.shippedIds.end());

    for (const NamedModEntry &entry : catalog.mods)
    {
        if (entry.manifest)
        {
            selectionContext.overlayModIds.push_back(entry.id);
        }
        else if (entry.contentManifest
            && std::find(catalog.enabledIds.begin(), catalog.enabledIds.end(), entry.id) == catalog.enabledIds.end())
        {
            selectionContext.installedOffIds.push_back(entry.id);
        }
    }

    const ContentModSelection selection = resolveContentModSelection(contentCandidates, selectionContext);
    catalog.contentOrder = selection.gameplay;
    catalog.translationOrder = selection.translations;
    catalog.contentClaims = selection.claims;

    for (const std::vector<std::string> *pOn : {&selection.gameplay, &selection.translations})
    {
        for (const std::string &id : *pOn)
        {
            findMutable(catalog, id)->state = NamedModState::On;
        }
    }

    for (const ContentModRefusal &refusal : selection.refused)
    {
        NamedModEntry *pEntry = findMutable(catalog, refusal.id);
        pEntry->reason = refusal.reason;
        pEntry->code = refusal.code;
        pEntry->args = refusal.args;
    }

    for (const ContentModRefusal &waiting : selection.inactive)
    {
        NamedModEntry *pEntry = findMutable(catalog, waiting.id);
        pEntry->state = NamedModState::Waiting;
        pEntry->reason = waiting.reason;
        pEntry->code = waiting.code;
        pEntry->args = waiting.args;
    }
}

std::optional<std::string> contentModGameplayFingerprint(
    const Engine::AssetFileSystem &assetFileSystem,
    const std::string &modId,
    const std::string &manifestText)
{
    // As the folder holds them: on Android too, so a save's fingerprint is the same on every platform.
    return contentModGameplayFingerprint(manifestText, assetFileSystem.privateModFiles(modId),
        [&assetFileSystem, &modId](const std::string &file)
        { return assetFileSystem.readPrivateModFile(modId, file); });
}

std::optional<std::string> contentModGameplayFingerprint(
    const std::string &manifestText,
    const std::vector<std::string> &served,
    const std::function<std::optional<std::vector<uint8_t>>(const std::string &file)> &readFile)
{
    std::vector<std::string> files;
    const auto readText = [&readFile](const std::string &file)
    {
        const std::optional<std::vector<uint8_t>> bytes = readFile(file);
        return bytes ? std::string(bytes->begin(), bytes->end()) : std::string();
    };
    // Portrait frames a face atlas holds and loading pictures' PNGs a cooked page replaces: a release ZIP leaves them
    // out (`oymap mod zip`), and the atlas's and the page's bytes count.
    const std::set<std::string> atlasFrames = contentModFaceAtlasFramesLeftOut(served, readText);
    const std::set<std::string> pageSources = contentModCookedLoadingPicturesLeftOut(manifestText, served, readText);

    for (const std::string &file : served)
    {
        const std::string key = contentModPathKey(file);

        if (!contentModTranslationLanguage(key) && !atlasFrames.contains(key) && !pageSources.contains(key))
        {
            files.push_back(file);
        }
    }

    std::sort(files.begin(), files.end(), [](const std::string &left, const std::string &right)
    {
        return contentModPathKey(left) < contentModPathKey(right);
    });
    Engine::Sha256 digest;
    // Each part as its name, its size and its bytes, so that no two different contents read alike.
    const auto add = [&digest](const std::string &name, const void *pData, size_t size)
    {
        const std::string header = name + '\n' + std::to_string(size) + '\n';
        digest.update(header.data(), header.size());
        digest.update(pData, size);
    };
    add(NamedModManifestFileName, manifestText.data(), manifestText.size());

    for (const std::string &file : files)
    {
        const std::optional<std::vector<uint8_t>> bytes = readFile(file);

        if (!bytes)
        {
            return std::nullopt;
        }

        add(contentModPathKey(file), bytes->data(), bytes->size());
    }

    return digest.finishHex();
}

void refuseContentModSelection(NamedModCatalog &catalog, const std::string &reason)
{
    for (const std::string &id : std::vector<std::string>(catalog.contentOrder))
    {
        refuseNamedMod(catalog, id, reason, ContentModProblemCode::Selection);
    }

    for (const std::string &id : std::vector<std::string>(catalog.translationOrder))
    {
        if (NamedModEntry *pEntry = findMutable(catalog, id))
        {
            pEntry->state = NamedModState::Waiting;
            pEntry->reason = "the mod it translates is not on";
            pEntry->code = ContentModProblemCode::WaitsRefused;
            pEntry->args = {{"mod", pEntry->contentManifest ? pEntry->contentManifest->translationFor : std::string()}};
        }
    }

    catalog.translationOrder.clear();
    catalog.contentClaims.clear();
    catalog.contentSelectionProblem = reason;
}

void refuseNamedMod(NamedModCatalog &catalog, const std::string &id, const std::string &reason, const char *pCode)
{
    if (NamedModEntry *pEntry = findMutable(catalog, id))
    {
        pEntry->state = NamedModState::Refused;
        pEntry->reason = reason;
        pEntry->code = pCode;
        pEntry->args.clear();
    }

    std::erase(catalog.mountOrder, id);
    std::erase(catalog.contentOrder, id);
}

bool applyNamedModTable(
    std::vector<std::vector<std::string>> &rows,
    const NamedModTable &table,
    std::string &errorMessage)
{
    std::vector<std::vector<std::string>> composed = rows;

    if (!table.overrideText.empty())
    {
        const std::optional<std::vector<std::vector<std::string>>> patchRows = tableRows(table.overrideText);

        if (!patchRows || !applyTableCellOverrides(composed, *patchRows, 0, 0, errorMessage))
        {
            errorMessage = table.overridePath + ": " + (patchRows ? errorMessage : "not a tab-separated table");
            return false;
        }
    }

    if (!table.appendText.empty())
    {
        const std::optional<std::vector<std::vector<std::string>>> appendRows = tableRows(table.appendText);

        if (!appendRows || !appendTableRows(composed, *appendRows, 0, 0, errorMessage))
        {
            errorMessage = table.appendPath + ": " + (appendRows ? errorMessage : "not a tab-separated table");
            return false;
        }
    }

    rows = std::move(composed);
    return true;
}

void applyNamedModTables(
    std::vector<std::vector<std::string>> &rows,
    const std::vector<NamedModManifest> &mods,
    const std::string &tableVirtualPath,
    std::vector<std::string> &errors)
{
    if (!tableVirtualPath.starts_with(EngineDataTableRoot))
    {
        return;
    }

    const std::string table = tableVirtualPath.substr(std::string(EngineDataTableRoot).size());

    for (const NamedModManifest &mod : mods)
    {
        for (const NamedModTable &modTable : mod.tables)
        {
            std::string error;

            if (modTable.table == table && !applyNamedModTable(rows, modTable, error))
            {
                errors.push_back(mod.id + ": " + error);
            }
        }
    }
}

bool mountNamedMods(Engine::AssetFileSystem &assetFileSystem, NamedModCatalog &catalog)
{
    catalog = readNamedModCatalog(assetFileSystem.installedContentOptions().modsRoot);

    if (!catalog.enabledListError.empty())
    {
        std::cerr << "Mods: " << pathText(catalog.modsRoot / EnabledModListFileName) << " is ignored, no named mod "
                  << "is on: " << catalog.enabledListError << '\n';
    }

    NamedModResolveContext context;

    if (!catalog.enabledIds.empty())
    {
        std::string error;

        if (!collectNamedModResolveContext(assetFileSystem, context, error))
        {
            // Without the worlds' ranges no mod can be checked: none mounts.
            std::cerr << "Mods: no named mod is on, the worlds', rulesets' and layers' id ranges cannot be read: "
                      << error << '\n';
            catalog.enabledIds.clear();
        }
    }

    resolveNamedMods(catalog, context);

    for (const std::string &id : catalog.missingIds)
    {
        std::cerr << "Mods: enabled.yml lists " << id << ", which is not installed\n";
    }

    for (const NamedModEntry &entry : catalog.mods)
    {
        if (entry.state == NamedModState::Refused)
        {
            std::cerr << "Mods: " << entry.id << " is refused: " << entry.reason << '\n';
        }
        else if (entry.state == NamedModState::Waiting)
        {
            std::cout << "Mods: " << entry.id << " waits: " << entry.reason << '\n';
        }
        else if (entry.state == NamedModState::Off)
        {
            std::cout << "Mods: " << entry.id << " is installed and off (not in enabled.yml)\n";
        }
    }

    // A refused mod's rows leave the tables and its files the mounts, so the others are checked again without it.
    while (true)
    {
        if (!assetFileSystem.setNamedMods(catalog.mountOrder))
        {
            std::cerr << "Mods: the named mods could not be mounted\n";
            return false;
        }

        const std::optional<std::pair<std::string, std::string>> failing =
            firstModWithFailingRows(assetFileSystem, catalog.mountedManifests());

        if (!failing)
        {
            break;
        }

        std::cerr << "Mods: " << failing->first << " is refused: its rows of " << failing->second << '\n';
        refuseNamedMod(catalog, failing->first, "its rows of " + failing->second);
    }

    for (const std::string &id : catalog.mountOrder)
    {
        const NamedModEntry *pEntry = catalog.find(id);
        std::cout << "Mods: " << id << " " << pEntry->manifest->version << " is on (" << pEntry->manifest->name
                  << ")\n";
    }

    // The content mods' folders, private: their declared files and nothing else, never over a game file. A folder
    // that changed since it was read puts the whole selection aside, so that no game starts with part of it.
    if (!assetFileSystem.setPrivateMods(catalog.privateRoots()))
    {
        refuseContentModSelection(catalog, "a content mod's folder could not be mounted (the log names the file)");
        std::cerr << "Mods: no content mod is on: " << catalog.contentSelectionProblem << '\n';

        if (!assetFileSystem.setPrivateMods({}))
        {
            return false;
        }
    }

    // What a save records of each: the bytes as mounted.
    for (const std::string &id : std::vector<std::string>(catalog.contentOrder))
    {
        const std::optional<std::string> manifestText = readFileText(catalog.modsRoot / id / NamedModManifestFileName);
        const std::optional<std::string> fingerprint = manifestText
            ? contentModGameplayFingerprint(assetFileSystem, id, *manifestText) : std::nullopt;

        if (!fingerprint)
        {
            refuseContentModSelection(catalog, "the files of content mod " + id + " could not be read");
            std::cerr << "Mods: no content mod is on: " << catalog.contentSelectionProblem << '\n';
            return assetFileSystem.setPrivateMods({});
        }

        findMutable(catalog, id)->contentManifest->gameplayFingerprint = *fingerprint;
    }

    for (const std::vector<std::string> *pOrder : {&catalog.contentOrder, &catalog.translationOrder})
    {
        for (const std::string &id : *pOrder)
        {
            const ContentModManifest &manifest = *catalog.find(id)->contentManifest;
            std::cout << "Mods: " << id << " " << manifest.versionText << " is on (" << manifest.name
                      << (manifest.isTranslationAddOn() ? ", translation of " + manifest.translationFor : "")
                      << ")\n";
        }
    }

    return true;
}
}
