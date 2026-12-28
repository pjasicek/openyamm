#include "core/Mods.h"

#include "core/CanonicalYaml.h"
#include "core/EventFlow.h"
#include "core/Ops.h"
#include "core/IndoorBuild.h"
#include "core/MapExport.h"
#include "core/MapLoad.h"
#include "core/OutdoorBuild.h"
#include "core/OutdoorGrid.h"
#include "core/OutdoorModelCopies.h"
#include "core/Project.h"
#include "core/Schema.h"
#include "core/SketchRead.h"
#include "core/StagedMods.h"
#include "core/ZipWriter.h"
#include "engine/ImageAssetLoader.h"
#include "engine/ModFileRules.h"
#include "engine/TextCatalog.h"
#include "engine/TextTable.h"
#include "engine/render/CookedTextureHeader.h"
#include "engine/update/Sha256.h"
#include "game/content/ContentModCharacters.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModInstaller.h"
#include "game/content/ContentModBehaviors.h"
#include "game/content/ContentModManifest.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModMaw.h"
#include "game/content/ContentModMedia.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModSurfaces.h"
#include "game/content/ContentModTableCatalog.h"
#include "game/data/MapScriptSources.h"
#include "game/events/ModLuaApi.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/indoor/IndoorMapData.h"
#include "game/maps/ActorModelBindingCheck.h"
#include "game/maps/IndoorSceneYml.h"
#include "game/maps/OutdoorSceneYml.h"
#include "game/maps/UndefinedMapItems.h"
#include "game/outdoor/OutdoorDecorationMeshCollision.h"
#include "game/outdoor/OutdoorMapData.h"

#include <cgltf/cgltf.h>
#include <lodepng.h>
#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <bit>
#include <cctype>
#include <charconv>
#include <cmath>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <optional>
#include <map>
#include <memory>
#include <set>
#include <sstream>
#include <tuple>

namespace OpenYAMM::Studio
{
namespace
{
const char *RegistryName = "studio_mods.yml";
const char *CopiesName = "studio_mods";

struct TableText
{
    std::vector<std::string> lines;
    std::string newline = "\n";
    bool finalNewline = true;
};

TableText splitTable(const std::string &text)
{
    TableText table;
    table.newline = text.find("\r\n") != std::string::npos ? "\r\n" : "\n";
    table.finalNewline = !text.empty() && text.back() == '\n';
    std::string line;
    std::istringstream stream(text);

    while (std::getline(stream, line))
    {
        if (!line.empty() && line.back() == '\r')
        {
            line.pop_back();
        }

        table.lines.push_back(line);
    }

    return table;
}

std::string joinTable(const TableText &table)
{
    std::string text;

    for (size_t index = 0; index < table.lines.size(); ++index)
    {
        text += table.lines[index];

        if (index + 1 < table.lines.size() || table.finalNewline)
        {
            text += table.newline;
        }
    }

    return text;
}

std::string lowerCopy(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

std::string trimmedCopy(const std::string &text)
{
    const size_t begin = text.find_first_not_of(" \t\r\n");
    return begin == std::string::npos ? std::string() : text.substr(begin, text.find_last_not_of(" \t\r\n") - begin + 1);
}

std::vector<std::string> cellsOf(const std::string &line)
{
    std::vector<std::string> cells;
    size_t begin = 0;

    while (true)
    {
        const size_t tab = line.find('\t', begin);
        cells.push_back(line.substr(begin, tab == std::string::npos ? std::string::npos : tab - begin));

        if (tab == std::string::npos)
        {
            return cells;
        }

        begin = tab + 1;
    }
}

std::string keyOf(const std::string &line)
{
    std::string key = cellsOf(line).front();
    const size_t first = key.find_first_not_of(" \"");
    const size_t last = key.find_last_not_of(" \"");
    return first == std::string::npos ? std::string() : key.substr(first, last - first + 1);
}

std::string joinCells(const std::vector<std::string> &cells)
{
    std::string line;

    for (size_t index = 0; index < cells.size(); ++index)
    {
        line += (index == 0 ? "" : "\t") + cells[index];
    }

    return line;
}

bool readText(const std::filesystem::path &path, std::string &text)
{
    return readTextFile(path, text);
}

bool copyTree(const std::filesystem::path &from, const std::filesystem::path &to, std::vector<std::string> &files,
    const std::filesystem::path &relativeTo, std::string &errorMessage)
{
    std::error_code error;

    if (!std::filesystem::is_directory(from, error))
    {
        return true;
    }

    std::vector<std::filesystem::path> sources;

    for (std::filesystem::recursive_directory_iterator entry(from, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_regular_file())
        {
            sources.push_back(entry->path());
        }
    }

    std::sort(sources.begin(), sources.end());

    for (const std::filesystem::path &source : sources)
    {
        const std::filesystem::path target = to / source.lexically_relative(from);
        std::filesystem::create_directories(target.parent_path(), error);
        std::filesystem::copy_file(source, target, std::filesystem::copy_options::overwrite_existing, error);

        if (error)
        {
            errorMessage = "could not copy " + source.generic_string() + ": " + error.message();
            return false;
        }

        files.push_back(target.lexically_relative(relativeTo).generic_string());
    }

    return true;
}

YAML::Node readYaml(const std::filesystem::path &path)
{
    std::string text;

    if (!readText(path, text))
    {
        return YAML::Node();
    }

    try
    {
        return YAML::Load(text);
    }
    catch (const std::exception &)
    {
        return YAML::Node();
    }
}

bool writeYaml(const std::filesystem::path &path, const YAML::Node &node, const char *pSchema,
    std::string &errorMessage)
{
    const std::string text = pSchema != nullptr ? writeCanonicalYaml(node, SchemaSet::builtIn(), pSchema)
                                                : writeCanonicalYaml(node);
    return writeTextFileAtomically(path, text, errorMessage);
}

// The registry of merged installs: the mods in installation order, each with its files and whether it is on.
struct Registry
{
    YAML::Node document;

    static Registry load(const std::filesystem::path &modsRoot)
    {
        Registry registry;
        registry.document = readYaml(modsRoot / RegistryName);

        if (!registry.document.IsDefined() || !registry.document.IsMap())
        {
            registry.document = YAML::Node(YAML::NodeType::Map);
            registry.document["format"] = 1;
            registry.document["mods"] = YAML::Node(YAML::NodeType::Sequence);
        }

        return registry;
    }
};

// Composes every table the enabled merged mods change, from the asset root's own and each mod's rows in order.
bool composeTables(const std::filesystem::path &modsRoot, const std::filesystem::path &assetRoot,
    const std::set<std::string> &tables, const Registry &registry, ModInstallResult &result,
    std::string &errorMessage)
{
    for (const std::string &table : tables)
    {
        std::string text;

        // A development root's table (a player's install keeps it in its packages, which the native core does not
        // open yet: S6_PLAN.md, what remains).
        if (!readText(assetRoot / "engine" / "data_tables" / table, text))
        {
            errorMessage = "the asset root has no engine/data_tables/" + table + " (a development root is needed)";
            return false;
        }

        bool changed = false;

        for (const YAML::Node &mod : registry.document["mods"])
        {
            if (mod["enabled"] && mod["enabled"].Scalar() == "false")
            {
                continue;
            }

            const std::filesystem::path copy = modsRoot / CopiesName / mod["id"].Scalar();
            const YAML::Node manifest = readYaml(copy / "mod.yml");

            for (const YAML::Node &entry : childOf(manifest, "tables"))
            {
                if (textOf(entry, "table", "") != table)
                {
                    continue;
                }

                std::string overrideText;
                std::string appendText;

                if (entry["override"])
                {
                    readText(copy / entry["override"].Scalar(), overrideText);
                }

                if (entry["append"])
                {
                    readText(copy / entry["append"].Scalar(), appendText);
                }

                text = applyTableRows(text, overrideText, appendText);
                changed = true;
            }
        }

        const std::filesystem::path target = modsRoot / "engine" / "data_tables" / table;
        std::error_code error;

        if (changed)
        {
            std::filesystem::create_directories(target.parent_path(), error);

            if (!writeTextFileAtomically(target, text, errorMessage))
            {
                return false;
            }

            result.tables.push_back("engine/data_tables/" + table);
        }
        else
        {
            std::filesystem::remove(target, error);
        }
    }

    return true;
}

std::set<std::string> tablesOfMods(const std::filesystem::path &modsRoot, const Registry &registry)
{
    std::set<std::string> tables;

    for (const YAML::Node &mod : registry.document["mods"])
    {
        for (const YAML::Node &entry : childOf(readYaml(modsRoot / CopiesName / mod["id"].Scalar() / "mod.yml"),
                 "tables"))
        {
            tables.insert(textOf(entry, "table", ""));
        }
    }

    return tables;
}
}

namespace
{
// A manifest's `idRanges.maps` (world.yml and mod.yml share the form: {begin, end}).
std::optional<std::array<int, 2>> mapRangeOf(const YAML::Node &manifest)
{
    const YAML::Node maps = childOf(childOf(manifest, "idRanges"), "maps");

    if (!maps.IsDefined() || !childOf(maps, "begin").IsDefined() || !childOf(maps, "end").IsDefined())
    {
        return std::nullopt;
    }

    try
    {
        return std::array<int, 2>{maps["begin"].as<int>(), maps["end"].as<int>()};
    }
    catch (const YAML::Exception &)
    {
        return std::nullopt;
    }
}

// The mod's numbers and range as members of its list entry.
void writeModNumbers(JsonWriter &writer, const YAML::Node &manifest)
{
    writer.key("map_numbers");
    writer.beginArray();

    for (const YAML::Node &number : childOf(manifest, "map_numbers"))
    {
        writer.value(number.as<int>());
    }

    writer.endArray();

    if (const std::optional<std::array<int, 2>> range = mapRangeOf(manifest))
    {
        writer.key("map_range");
        writer.beginArray();
        writer.value((*range)[0]);
        writer.value((*range)[1]);
        writer.endArray();
    }
}

// Every mod manifest a mods folder holds: its merged installs' copies, its named installs and packed mods.
std::vector<YAML::Node> manifestsIn(const std::filesystem::path &modsRoot)
{
    std::vector<YAML::Node> manifests;
    std::error_code error;

    if (modsRoot.empty() || !std::filesystem::is_directory(modsRoot, error))
    {
        return manifests;
    }

    for (const std::filesystem::path &folder : {modsRoot, modsRoot / CopiesName})
    {
        std::vector<std::filesystem::path> found;

        for (std::filesystem::directory_iterator entry(folder, error), end; !error && entry != end;
             entry.increment(error))
        {
            if (entry->is_directory() && std::filesystem::exists(entry->path() / "mod.yml"))
            {
                found.push_back(entry->path());
            }
        }

        std::sort(found.begin(), found.end());

        for (const std::filesystem::path &path : found)
        {
            const YAML::Node manifest = readYaml(path / "mod.yml");

            if (manifest.IsDefined() && manifest.IsMap())
            {
                manifests.push_back(manifest);
            }
        }
    }

    return manifests;
}

// The map numbers of a map_stats table's rows (the first cell of each row that is a number).
void tableNumbers(const std::string &text, std::set<int> &numbers)
{
    for (const std::string &line : splitTable(text).lines)
    {
        const std::string key = keyOf(line);

        if (!key.empty() && key.size() < 9 && key.find_first_not_of("0123456789") == std::string::npos)
        {
            numbers.insert(std::stoi(key));
        }
    }
}

// Defined with the content mod checks below.
std::vector<Game::ContentModManifest> contentModsIn(const std::filesystem::path &modsRoot, const std::string &skipId,
    std::vector<std::string> &warnings);
}

bool proposeMapNumber(const MapNumberRequest &request, MapNumberProposal &proposal, std::string &errorMessage)
{
    const std::vector<YAML::Node> manifests = manifestsIn(request.modsRoot);
    const YAML::Node world = request.world.empty() ? YAML::Node()
        : readYaml(request.assetRoot / "worlds" / request.world / "world.yml");
    const std::optional<std::array<int, 2>> worldRange = mapRangeOf(world);

    if (!request.mod.empty())
    {
        const std::vector<YAML::Node>::const_iterator mod = std::find_if(manifests.begin(), manifests.end(),
            [&request](const YAML::Node &manifest) { return textOf(manifest, "id", "") == request.mod; });

        if (mod == manifests.end())
        {
            errorMessage = "no mod " + request.mod + " in the mods folder";
            return false;
        }

        const std::optional<std::array<int, 2>> range = mapRangeOf(*mod);

        if (!range)
        {
            errorMessage = "the mod " + request.mod + " declares no map numbers (mod.yml idRanges.maps: oymap mod ids "
                "<mod folder> maps adds a block)";
            return false;
        }

        proposal.range = *range;
        proposal.from = "mod:" + request.mod;
    }
    else if (worldRange)
    {
        proposal.range = *worldRange;
        proposal.from = "world:" + request.world;
    }
    else
    {
        proposal.range = StudioMapNumbers;
        proposal.from = "studio";
    }

    // Declared ranges that overlap: two mods, or a mod and the world (the game's rule for world and ruleset ranges).
    std::vector<std::pair<std::string, std::array<int, 2>>> declared;

    if (worldRange)
    {
        declared.emplace_back("the world " + request.world, *worldRange);
    }

    std::set<std::string> seen;

    for (const YAML::Node &manifest : manifests)
    {
        const std::string id = textOf(manifest, "id", "");

        if (const std::optional<std::array<int, 2>> range = mapRangeOf(manifest); range && seen.insert(id).second)
        {
            declared.emplace_back("the mod " + id, *range);
        }
    }

    for (size_t first = 0; first < declared.size(); ++first)
    {
        for (size_t second = first + 1; second < declared.size(); ++second)
        {
            if (declared[first].second[0] <= declared[second].second[1]
                && declared[second].second[0] <= declared[first].second[1])
            {
                proposal.warnings.push_back(declared[first].first + "'s map numbers (" + std::to_string(
                    declared[first].second[0]) + " to " + std::to_string(declared[first].second[1]) + ") overlap "
                    + declared[second].first + "'s (" + std::to_string(declared[second].second[0]) + " to "
                    + std::to_string(declared[second].second[1]) + ")");
            }
        }
    }

    std::set<int> taken;
    std::string text;

    if (readText(request.assetRoot / "engine" / "data_tables" / "map_stats.txt", text))
    {
        tableNumbers(text, taken);
    }

    if (!request.modsRoot.empty() && readText(request.modsRoot / "engine" / "data_tables" / "map_stats.txt", text))
    {
        tableNumbers(text, taken);
    }

    for (const YAML::Node &manifest : manifests)
    {
        for (const YAML::Node &number : childOf(manifest, "map_numbers"))
        {
            taken.insert(number.as<int>());
        }
    }

    // A content mod (format 2) has no `map_numbers`: its new maps' numbers are the ids of its map_stats records
    // (tables/maps.yml once packed), as the game's reader claims them. The asked mod's own packed maps count too.
    for (const Game::ContentModManifest &mod : contentModsIn(request.modsRoot, {}, proposal.warnings))
    {
        for (const Game::ContentIdClaim &claim : Game::contentModFixedClaims(mod))
        {
            if (claim.domain == "maps")
            {
                taken.insert(int(claim.id));
            }
        }
    }

    for (const std::filesystem::path &root : request.projects)
    {
        const YAML::Node card = readYaml(root / "project.yml");
        const YAML::Node id = childOf(childOf(card, "map_stats"), "id");

        if (id.IsDefined() && id.IsScalar() && textOf(card, "base", "").empty())
        {
            try
            {
                taken.insert(id.as<int>());
            }
            catch (const YAML::Exception &)
            {
            }
        }
    }

    for (const int number : taken)
    {
        if (number >= proposal.range[0] && number <= proposal.range[1])
        {
            proposal.taken.push_back(number);
        }
    }

    for (int number = proposal.range[0]; number <= proposal.range[1]; ++number)
    {
        if (!taken.contains(number))
        {
            proposal.number = number;
            return true;
        }
    }

    errorMessage = "every map number from " + std::to_string(proposal.range[0]) + " to "
        + std::to_string(proposal.range[1]) + " (" + proposal.from + ") is taken";
    return false;
}

std::string applyTableRows(const std::string &baseText, const std::string &overrideText, const std::string &appendText)
{
    TableText table = splitTable(baseText);

    for (const std::string &line : splitTable(overrideText).lines)
    {
        const std::vector<std::string> cells = cellsOf(line);

        if (cells.size() < 3 || cells[0] == "key" || cells[1].empty() || cells[1][0] != '#')
        {
            continue;
        }

        const size_t column = static_cast<size_t>(std::stoul(cells[1].substr(1)));

        for (std::string &row : table.lines)
        {
            if (keyOf(row) == cells[0])
            {
                std::vector<std::string> rowCells = cellsOf(row);
                rowCells.resize(std::max(rowCells.size(), column + 1));
                rowCells[column] = cells[2];
                row = joinCells(rowCells);
                break;
            }
        }
    }

    for (const std::string &line : splitTable(appendText).lines)
    {
        if (line.empty())
        {
            continue;
        }

        // A row whose key the table has already (a mod installed twice) replaces it.
        const std::string key = keyOf(line);
        const std::vector<std::string>::iterator known = std::find_if(table.lines.begin(), table.lines.end(),
            [&key](const std::string &row) { return !key.empty() && keyOf(row) == key; });

        if (known != table.lines.end())
        {
            *known = line;
        }
        else
        {
            // After the last row with content (tables may end in blank lines).
            size_t at = table.lines.size();

            while (at > 0 && table.lines[at - 1].find_first_not_of(" \t") == std::string::npos)
            {
                --at;
            }

            table.lines.insert(table.lines.begin() + static_cast<std::ptrdiff_t>(at), line);
        }
    }

    return joinTable(table);
}

void diffTableRows(const std::string &baseText, const std::string &changedText, std::string &overrideText,
    std::string &appendText)
{
    const TableText base = splitTable(baseText);
    std::map<std::string, std::string> baseRows;

    for (const std::string &line : base.lines)
    {
        baseRows.emplace(keyOf(line), line);
    }

    overrideText.clear();
    appendText.clear();

    for (const std::string &line : splitTable(changedText).lines)
    {
        const std::string key = keyOf(line);
        const std::map<std::string, std::string>::const_iterator known = baseRows.find(key);

        if (known == baseRows.end())
        {
            appendText += line + "\n";
            continue;
        }

        if (known->second == line || key.empty())
        {
            continue;
        }

        const std::vector<std::string> before = cellsOf(known->second);
        const std::vector<std::string> after = cellsOf(line);

        for (size_t column = 1; column < after.size(); ++column)
        {
            if (column >= before.size() || before[column] != after[column])
            {
                overrideText += (overrideText.empty() ? "key\tcolumn\tvalue\n" : "") + key + "\t#"
                    + std::to_string(column) + "\t" + after[column] + "\n";
            }
        }
    }
}

namespace
{
// A project of a mod built (when the request asks) and installed into `projectStage` as the game's packages lay it
// out (worlds/<w>/..., engine/data_tables/...). `card` is its project.yml and `buildJson` its build record.
bool stageModProject(const ModPackRequest &request, const std::filesystem::path &projectRoot,
    const std::filesystem::path &stage, YAML::Node &card, std::filesystem::path &projectStage, std::string &buildJson,
    std::string &errorMessage)
{
    Project project;
    std::vector<ProjectIssue> issues;

    if (!loadProject(projectRoot, project, issues) || hasErrors(issues))
    {
        errorMessage = projectRoot.generic_string() + " does not read as a project";
        return false;
    }

    card = project.document("project.yml");
    const std::filesystem::path build = request.builds.empty() ? project.root / "build"
                                                               : request.builds / textOf(card, "id", "map");

    if (request.build)
    {
        BuildOptions options;
        options.outputDirectory = build;
        options.assetRoot = request.assetRoot;
        options.mountRoot = request.mount;
        BuildResult built;

        if (!buildProject(project, options, built))
        {
            size_t errors = 0;
            std::string first;

            for (const ProjectIssue &issue : built.issues)
            {
                errors += issue.isError() ? 1 : 0;
                first = first.empty() && issue.isError() ? issue.file + " " + issue.path + ": " + issue.message
                                                         : first;
            }

            errorMessage = textOf(card, "id", "") + " does not build (" + std::to_string(errors) + " error(s)"
                + (first.empty() ? std::string() : ", the first: " + first) + ")";
            return false;
        }

        // Into the mount, so that the next project's arrivals and names find this one.
        std::vector<std::string> mounted;

        if (!request.mount.empty()
            && !installBuildIntoMount(project, build, request.mount, request.assetRoot, mounted, errorMessage))
        {
            errorMessage = textOf(card, "id", "") + " does not install into the mount: " + errorMessage;
            return false;
        }
    }

    if (!readText(build / "build.json", buildJson))
    {
        errorMessage = textOf(card, "id", "") + " has no build in " + build.generic_string()
            + ": oymap build it first";
        return false;
    }

    projectStage = stage / textOf(card, "id", "map");
    std::vector<std::string> installed;
    return installBuildIntoMount(project, build, projectStage, request.assetRoot, installed, errorMessage);
}

// A folder that is removed when it goes out of scope.
struct ScratchFolder
{
    std::filesystem::path path;

    ~ScratchFolder()
    {
        std::error_code error;

        if (!path.empty())
        {
            std::filesystem::remove_all(path, error);
        }
    }
};

// A mod.yml the folder had before the pack (written by hand): kept as it is, and what it fails to declare of the
// packed files named in a warning, with the line to add.
bool checkKeptManifest(const std::string &text, const std::string &id, ModPackResult &result, bool sky, bool bolster,
    bool navigation)
{
    std::string error;
    const std::optional<Game::ContentModManifest> manifest = Game::parseContentModManifest(text, id, error);

    if (!manifest)
    {
        result.warnings.push_back("mod.yml (kept) does not read as content mod " + id + ": " + error);
        return true;
    }

    for (const PackedMap &map : result.maps)
    {
        const bool declared = std::any_of(manifest->maps.begin(), manifest->maps.end(),
            [&map](const Game::ContentModMapEntry &entry)
            {
                return entry.world == map.world && entry.file == map.file && entry.kind == Game::ContentModMapKindNew;
            });

        if (!declared)
        {
            result.warnings.push_back("mod.yml (kept) does not declare the new map " + map.file + ": add `- {world: "
                + map.world + ", file: " + map.file + ", kind: new}` under maps");
        }

        const Game::ContentModIdRange *pRange = manifest->findIdRange("maps");

        if (pRange == nullptr || map.number < int(pRange->begin) || map.number > int(pRange->end))
        {
            result.warnings.push_back("mod.yml (kept): the map number " + std::to_string(map.number) + " of "
                + map.file + " lies outside its idRanges maps");
        }
    }

    for (const auto &[table, file, wanted] : {std::tuple<const char *, const char *, bool>{"map_stats",
             "tables/maps.yml", true}, {"bolster_maps", "tables/bolster_maps.yml", bolster},
             {"map_navigation", "tables/map_navigation.yml", navigation}})
    {
        const bool declared = std::any_of(manifest->tables.begin(), manifest->tables.end(),
            [&](const Game::ContentModTableEntry &entry)
            {
                return entry.table == table && entry.operation == Game::ContentModOperation::Append
                    && entry.path == file;
            });

        if (wanted && !declared)
        {
            result.warnings.push_back(std::string("mod.yml (kept) does not declare ") + file + ": add `- {table: "
                + table + ", append: " + file + "}` under tables");
        }
    }

    const Game::ContentModBinding *pSky = manifest->findBinding("sky");

    if (sky && (pSky == nullptr || pSky->path != "rendering/sky.yml"))
    {
        result.warnings.push_back("mod.yml (kept) does not bind rendering/sky.yml: add `- {kind: sky, file: "
            "rendering/sky.yml}` under bindings");
    }

    return true;
}

// Every file a format 2 pack writes but mod.yml begins with a line that holds this mark: such a file the next pack
// may overwrite; one without it was written by hand and is kept unless the pack is asked to replace it.
constexpr const char *PackMark = "(oymap mod pack --format 2)";

bool writtenByPack(const std::string &text)
{
    return text.substr(0, text.find('\n')).find("(oymap mod pack") != std::string::npos;
}

bool readBytes(const std::filesystem::path &path, std::string &bytes)
{
    std::ifstream file(path, std::ios::binary);

    if (!file)
    {
        return false;
    }

    std::ostringstream text;
    text << file.rdbuf();
    bytes = text.str();
    return true;
}

// The picture files a terrain material file names (its weights and shore images): every value of it that is a bare
// .png file name.
void namedPictures(const YAML::Node &node, std::set<std::string> &pictures)
{
    if (node.IsScalar())
    {
        const std::string value = node.Scalar();

        if (lowerCopy(value).ends_with(".png") && value.find('/') == std::string::npos)
        {
            pictures.insert(value);
        }
    }
    else if (node.IsSequence())
    {
        for (const YAML::Node &child : node)
        {
            namedPictures(child, pictures);
        }
    }
    else if (node.IsMap())
    {
        for (const auto &child : node)
        {
            namedPictures(child.second, pictures);
        }
    }
}

// An outdoor map's terrain material file (<stem>.yml) and the pictures it names, from the first of `folders` that
// holds it, as copies to assets/terrain_materials/. False with no copies when no folder holds it; false with the
// reason when it names a picture that is not beside it.
bool terrainMaterialCopies(const std::vector<std::filesystem::path> &folders, const std::string &stem,
    std::vector<std::pair<std::filesystem::path, std::string>> &copies, std::string &errorMessage)
{
    std::error_code error;

    for (const std::filesystem::path &folder : folders)
    {
        const std::filesystem::path file = folder / (stem + ".yml");

        if (folder.empty() || !std::filesystem::is_regular_file(file, error))
        {
            continue;
        }

        std::set<std::string> pictures;
        namedPictures(readYaml(file), pictures);
        copies.emplace_back(file, "assets/terrain_materials/" + stem + ".yml");

        for (const std::string &picture : pictures)
        {
            if (!std::filesystem::is_regular_file(folder / picture, error))
            {
                errorMessage = file.generic_string() + " names " + picture + ", which is not beside it";
                return false;
            }

            copies.emplace_back(folder / picture, "assets/terrain_materials/" + picture);
        }

        return true;
    }

    return false;
}

// Defined with the Lua lexer below: the names a chunk declares (locals, functions, parameters, loop variables and the
// globals it assigns), and its calls of a bare global name that neither the chunk nor the mod Lua API has, as
// "<path>:<line>: <name>".
void luaDeclaredNames(const std::string &text, std::set<std::string> &names);
std::vector<std::string> luaCallsOutsideApi(const std::string &path, const std::string &text,
    const std::set<std::string> &declared, bool behavior = false);

// The project word that writes a call the mod Lua API lacks, for the pack's refusal.
std::vector<std::string> behaviorScriptFiles(const std::filesystem::path &folder, const Game::ContentModManifest &mod);
std::string outsideApiHint(const std::string &name)
{
    if (name == "RegisterMonsterDamageHook" || name == "evt.SetHookDamage" || name == "evt.GetHookContext")
    {
        return "an event with `trigger: monster_damage` (and its `set_damage`)";
    }

    return {};
}

// The record of a format 2 pack (ModPackRecordFolder): the SHA-256 of each file it wrote, by its path in the mod.
std::map<std::string, std::string> readPackRecord(const std::filesystem::path &file)
{
    std::map<std::string, std::string> record;
    const YAML::Node files = childOf(readYaml(file), "files");

    if (files.IsMap())
    {
        for (const auto &entry : files)
        {
            if (entry.first.IsScalar() && entry.second.IsScalar())
            {
                record[entry.first.Scalar()] = entry.second.Scalar();
            }
        }
    }

    return record;
}

std::string packRecordText(const std::string &id, const std::map<std::string, std::string> &record)
{
    std::string text = "# What `oymap mod pack --format 2` wrote into " + id + "/: the SHA-256 of each file. A later "
        "pack overwrites a file only\n# while it still has these bytes, so a map script or scene changed by hand "
        "stops the pack. Keep this file in\n# version control with the mod and never edit it.\nformat: 1\nmod: " + id
        + "\nfiles:\n";

    for (const auto &[path, hash] : record)
    {
        text += "  \"" + path + "\": " + hash + "\n";
    }

    return text;
}

// One edge of a mod's new outdoor map that leads to another map (project.yml `neighbours`, kind edge).
struct PackedEdge
{
    std::string side;
    std::string map;
    int days = 0;
    int heading = 0;
    std::optional<std::array<int, 3>> arrival;
    bool oneWay = false;
};

// What a mod's new outdoor map gives its map_navigation row (modder report item 1b): the square the party walks and
// its edges.
struct PackedNavigation
{
    std::string project;
    std::string file;
    std::array<int, 4> bounds = {};
    // The project names its own square (project.yml `bounds`), or its terrain is no classic one (build.json
    // outdoor_bounds): the row is written even without an edge.
    bool boundsGiven = false;
    std::vector<PackedEdge> edges;
};

const char *oppositeSide(const std::string &side)
{
    return side == "north" ? "south" : side == "south" ? "north" : side == "east" ? "west" : "east";
}

// A project's square and edges: project.yml `bounds` ([min_x, max_x, min_y, max_y]) or the build's outdoor_bounds
// (else the classic square, the game's default), and each `neighbours` edge without a span.
PackedNavigation packedNavigationOf(const std::filesystem::path &projectRoot, const std::string &projectId,
    const std::string &file, const std::string &buildJson, std::vector<std::string> &warnings)
{
    PackedNavigation navigation;
    navigation.project = projectId;
    navigation.file = file;
    navigation.bounds = {-OutdoorClassicPartyBounds, OutdoorClassicPartyBounds, -OutdoorClassicPartyBounds,
        OutdoorClassicPartyBounds};
    const YAML::Node project = readYaml(projectRoot / "project.yml");
    const YAML::Node given = childOf(project, "bounds");
    YAML::Node build;

    try
    {
        build = YAML::Load(buildJson);
    }
    catch (const YAML::Exception &)
    {
    }

    const YAML::Node built = childOf(build, "outdoor_bounds");

    for (const YAML::Node &bounds : {built, given})
    {
        if (bounds.IsDefined() && bounds.IsSequence() && bounds.size() == 4)
        {
            for (size_t index = 0; index < 4; ++index)
            {
                navigation.bounds[index] = bounds[index].as<int>(navigation.bounds[index]);
            }

            navigation.boundsGiven = true;
        }
    }

    const YAML::Node neighbours = childOf(project, "neighbours");

    for (size_t index = 0; neighbours.IsDefined() && neighbours.IsSequence() && index < neighbours.size(); ++index)
    {
        const YAML::Node neighbour = neighbours[index];
        const std::string side = textOf(neighbour, "side", "");

        if (textOf(neighbour, "kind", "") != "edge" || side.empty() || textOf(neighbour, "to", "").empty())
        {
            continue;
        }

        if (childOf(neighbour, "span").IsDefined())
        {
            warnings.push_back(projectId + ": neighbour " + textOf(neighbour, "id", "") + " leads from part of the "
                + side + " edge (span): a content mod's map_navigation row leads from a whole edge, so it is not "
                "packed");
            continue;
        }

        PackedEdge edge;
        edge.side = side;
        edge.map = lowerCopy(textOf(neighbour, "to", ""));
        edge.map += edge.map.find('.') == std::string::npos ? ".odm" : "";
        edge.days = childOf(neighbour, "days").as<int>(0);
        edge.heading = int(std::lround(childOf(neighbour, "direction").as<double>(0.0)));
        edge.oneWay = textOf(neighbour, "one_way", "") == "true" || textOf(neighbour, "listed_only", "") == "true";
        const YAML::Node arrival = childOf(neighbour, "arrival");

        if (arrival.IsDefined() && arrival.IsSequence() && arrival.size() == 3)
        {
            edge.arrival = std::array<int, 3>{int(std::lround(arrival[0].as<double>(0.0))),
                int(std::lround(arrival[1].as<double>(0.0))), int(std::lround(arrival[2].as<double>(0.0)))};
        }
        else if (arrival.IsDefined() || childOf(neighbour, "arrival_side").IsDefined())
        {
            warnings.push_back(projectId + ": neighbour " + textOf(neighbour, "id", "") + " arrives by an anchor or "
                "a side, which a content mod's map_navigation row cannot say: the party arrives at " + edge.map
                + "'s start (give `arrival: [x, y, z]` for a point)");
        }

        navigation.edges.push_back(edge);
    }

    return navigation;
}

// A content mod (mod.yml format 2, docs/NAMED_MODS.md "Content mods"): every project a new map. Its files go to
// maps/ (the geometry, the files beside it the game reads, and its event script as maps/<stem>.lua), an outdoor map's
// terrain material files to assets/terrain_materials/, its map_stats and bolster_maps rows to tables/maps.yml and
// tables/bolster_maps.yml as records of the published fields (the game's ContentModTableCatalog descriptors) and an
// outdoor map's sky theme to rendering/sky.yml. Nothing is mounted over a game file, so overlay projects and rows of
// other tables wait for named additions. The mod's other files (mod.yml when it has one, tables written by hand) are
// never touched.
bool packContentMod(const ModPackRequest &request, ModPackResult &result, std::string &errorMessage)
{
    if (!Game::isValidContentModId(request.id))
    {
        errorMessage = "a content mod's id is 1 to " + std::to_string(Game::ContentModIdMaxLength) + " lower case "
            "letters, digits and underscores, from a letter";
        return false;
    }

    if (!Game::parseContentModVersion(request.version))
    {
        errorMessage = "a content mod's version is MAJOR.MINOR.PATCH, such as 1.0.0";
        return false;
    }

    result.folder = request.out / request.id;
    ScratchFolder stage;
    stage.path = (request.builds.empty() ? request.out : request.builds) / (".stage_" + request.id);
    std::error_code error;
    std::filesystem::remove_all(stage.path, error);
    const Game::ContentModTableDescriptor mapStats = Game::mapStatsModTable({});
    std::set<std::string> worlds;
    YAML::Node maps(YAML::NodeType::Sequence);
    YAML::Node records(YAML::NodeType::Sequence);
    const Game::ContentModTableDescriptor bolsterMaps = Game::bolsterMapsModTable();
    YAML::Node bolsterRecords(YAML::NodeType::Sequence);
    // The new outdoor maps' squares and edges, for tables/map_navigation.yml.
    std::vector<PackedNavigation> navigations;
    // What the pack writes, all of it found before anything is written: files copied (from, to) and texts made.
    std::vector<std::pair<std::filesystem::path, std::string>> copies;
    std::vector<std::pair<std::string, std::string>> skyThemes;
    // An outdoor map's models copied from shipped maps (maps/<stem>.model_copies.yml, core/OutdoorModelCopies.h): the
    // one fact of its <stem>.studio.yml, which the pack leaves out, that the release audit needs.
    std::vector<std::pair<std::string, std::string>> modelCopyLists;

    for (const std::filesystem::path &projectRoot : request.projects)
    {
        YAML::Node card;
        std::filesystem::path projectStage;
        std::string buildJson;

        if (!stageModProject(request, projectRoot, stage.path, card, projectStage, buildJson, errorMessage))
        {
            return false;
        }

        const std::string projectId = textOf(card, "id", "");
        const std::string world = textOf(card, "world", "");

        if (!textOf(card, "base", "").empty())
        {
            errorMessage = projectId + " overlays a shipped map: a content mod (format 2) cannot carry an overlay "
                "project yet; pack it as format 1";
            return false;
        }

        if (textOf(card, "kind", "") == "outdoor")
        {
            const std::string copyList = modelCopiesStudioText(studioFileModelCopies(
                readYaml(projectStage / "worlds" / world / "maps" / (lowerCopy(projectId) + ".studio.yml"))));

            if (!copyList.empty())
            {
                modelCopyLists.emplace_back("maps/" + lowerCopy(projectId) + ModelCopiesFileSuffix, copyList);
            }
        }

        const bool outdoor = textOf(card, "kind", "") == "outdoor";
        const std::string stem = lowerCopy(projectId);
        const std::string file = stem + (outdoor ? ".odm" : ".blv");
        const std::filesystem::path worldStage = projectStage / "worlds" / world;
        const size_t firstCopy = copies.size();

        if (!std::filesystem::is_regular_file(worldStage / "maps" / file, error))
        {
            errorMessage = projectId + ": its build has no " + file;
            return false;
        }

        copies.emplace_back(worldStage / "maps" / file, "maps/" + file);

        if (std::filesystem::is_regular_file(worldStage / "events" / "maps" / (stem + ".lua"), error))
        {
            copies.emplace_back(worldStage / "events" / "maps" / (stem + ".lua"), "maps/" + stem + ".lua");
        }

        for (const std::string_view suffix : Game::ContentModMapCompanionSuffixes)
        {
            const std::filesystem::path from = worldStage / "maps" / (stem + std::string(suffix));

            if (suffix != ".lua" && std::filesystem::is_regular_file(from, error))
            {
                copies.emplace_back(from, "maps/" + stem + std::string(suffix));
            }
        }

        // An outdoor map's terrain material file: from its install, else from the mount the material tool wrote.
        if (outdoor)
        {
            const std::vector<std::filesystem::path> folders = {worldStage / "terrain_materials",
                request.mount.empty() ? std::filesystem::path()
                                      : request.mount / "worlds" / world / "terrain_materials"};
            std::string materialError;

            if (!terrainMaterialCopies(folders, stem, copies, materialError))
            {
                if (!materialError.empty())
                {
                    errorMessage = projectId + ": " + materialError;
                    return false;
                }

                result.warnings.push_back(projectId + ": no terrain material file " + stem + ".yml (made by "
                    "openyamm-studio/calibration/outdoor_materials.py <project> --mount <folder>, then packed with "
                    "--mount <folder>): the game draws the map's ground without it");
            }

            // Its minimap (the build's <stem>.png: drawn from the map, or the project's own picture) as one of the
            // mod's icons, which are named for the mod (item 14): <mod>_<stem>.png, which the game looks for when
            // the scene of a mod's new map names no other.
            if (const std::filesystem::path minimap = worldStage / "icons_x2" / (stem + ".png");
                std::filesystem::is_regular_file(minimap, error))
            {
                copies.emplace_back(minimap, "assets/icons_x2/" + request.id + "_" + stem + ".png");
            }

            navigations.push_back(packedNavigationOf(projectRoot, projectId, file, buildJson, result.warnings));

            // Its sky theme (atmosphere.yml sky_theme), the row the install writes into the engine's sky.yml.
            const std::string theme = lowerCopy(textOf(readYaml(projectRoot / "atmosphere.yml"), "sky_theme", ""));

            if (!theme.empty())
            {
                skyThemes.emplace_back(file, theme);
            }
        }

        // What else the install wrote for the map and a content mod cannot carry yet: named in a warning.
        for (std::filesystem::recursive_directory_iterator entry(projectStage, error), end; !error && entry != end;
             entry.increment(error))
        {
            const std::string relative = entry->path().lexically_relative(projectStage).generic_string();
            const bool copied = std::any_of(copies.begin() + std::ptrdiff_t(firstCopy), copies.end(),
                [&entry](const auto &copy) { return copy.first == entry->path(); });

            if (entry->is_regular_file() && !copied && !relative.starts_with("engine/data_tables/")
                && !(relative == "engine/rendering/sky/sky.yml" && outdoor)
                && relative.find(".studio.yml") == std::string::npos
                && relative.find(".bake.json") == std::string::npos)
            {
                result.warnings.push_back(projectId + ": " + relative + " is not packed: a content mod carries a "
                    "map's own files only");
            }
        }

        // Its map_stats row: the one the install added to the asset root's table.
        std::string staged;
        std::string base;
        std::string overrideText;
        std::string appendText;

        if (!readText(projectStage / "engine" / "data_tables" / "map_stats.txt", staged)
            || !readText(request.assetRoot / "engine" / "data_tables" / "map_stats.txt", base))
        {
            errorMessage = projectId + ": its install wrote no map_stats.txt";
            return false;
        }

        diffTableRows(base, staged, overrideText, appendText);

        if (!overrideText.empty())
        {
            result.warnings.push_back(projectId + ": its install changes rows of shipped maps in map_stats; a content "
                "mod patches them by hand (tables/<file>.yml, patch with expect)");
        }

        // A row of a table as a record of its published fields; what has no published field is named in a warning.
        const auto packedRecord = [&](const Game::ContentModTableDescriptor &descriptor,
                                      const std::vector<std::string> &cells)
        {
            YAML::Node record(YAML::NodeType::Map);
            std::set<size_t> published;

            for (const Game::ContentModField &field : descriptor.fields)
            {
                published.insert(field.column);
                const std::string value =
                    field.column < cells.size() ? trimmedCopy(cells[field.column]) : std::string();

                if (field.name == "world")
                {
                    record["world"] = world;
                }
                else if (!value.empty() && (field.identity || field.required || value != field.defaultValue))
                {
                    record[field.name] = value;
                }
            }

            for (size_t column = 0; column < cells.size(); ++column)
            {
                const std::string value = trimmedCopy(cells[column]);

                if (!published.contains(column) && !value.empty() && value != "0" && value != "-")
                {
                    result.warnings.push_back(projectId + ": " + descriptor.table + " column "
                        + std::to_string(column) + " (" + value + ") is no published field and is not packed");
                }
            }

            return record;
        };
        const int mapNumber = childOf(childOf(card, "map_stats"), "id").as<int>(0);

        for (const char *pTable : {"outdoor_travels.txt", "bolster_maps.txt"})
        {
            std::string tableStaged;
            std::string tableBase;
            std::string tableOverride;
            std::string tableAppend;

            if (!readText(projectStage / "engine" / "data_tables" / pTable, tableStaged)
                || !readText(request.assetRoot / "engine" / "data_tables" / pTable, tableBase))
            {
                continue;
            }

            diffTableRows(tableBase, tableStaged, tableOverride, tableAppend);

            // The map's own bolster_maps row (its continent and weather) goes into the mod.
            if (std::string_view(pTable) == "bolster_maps.txt")
            {
                for (const std::string &line : splitTable(tableAppend).lines)
                {
                    const std::vector<std::string> cells = cellsOf(line);

                    if (!cells.empty() && trimmedCopy(cells[0]) == std::to_string(mapNumber))
                    {
                        bolsterRecords.push_back(packedRecord(bolsterMaps, cells));
                    }
                }

                tableAppend.clear();
            }

            // The rows its edges wrote: a mod carries them as its map_navigation rows (below), whose edges lead
            // between its own new maps; an edge to another map is named there.
            if (std::string_view(pTable) == "outdoor_travels.txt" && outdoor)
            {
                continue;
            }

            if (!tableOverride.empty() || !tableAppend.empty())
            {
                result.warnings.push_back(projectId + ": its " + pTable + " rows are not packed: content mods "
                    "cannot change that table yet");
            }
        }

        // Every new map belongs to a continent: a defeat there wakes the party on the continent's death map, and its
        // journal, news and MAW's levels are the continent's. An install that wrote no row for the map (an indoor map
        // without map_stats.bolster) gets a plain one on the project's continent (map_stats.continent, else its
        // world's), its monsters as the tables have them.
        const bool rowWritten = std::any_of(bolsterRecords.begin(), bolsterRecords.end(), [mapNumber](const auto &row)
            { return textOf(row, "number", "") == std::to_string(mapNumber); });

        if (!rowWritten)
        {
            const YAML::Node stats = childOf(card, "map_stats");
            const int continent = childOf(stats, "continent").IsDefined() ? stats["continent"].as<int>(0)
                                                                          : worldContinent(world);
            bolsterRecords.push_back(packedRecord(bolsterMaps, {std::to_string(mapNumber),
                textOf(card, "name", projectId), std::to_string(continent), "0", "-", "-", "-"}));
        }

        for (const YAML::Node &row : bolsterRecords)
        {
            if (textOf(row, "number", "") == std::to_string(mapNumber) && textOf(row, "continent", "0") == "0")
            {
                errorMessage = projectId + ": " + file + " belongs to no continent: set project.yml "
                    "map_stats.continent (1 Jadame, 2 Antagarich, 3 Enroth, 5 Chedian, or a world's own row of "
                    "continent_settings.txt). The game refuses a mod's new map without one: a party defeated there "
                    "would have nowhere to wake";
                return false;
            }
        }

        bool rowFound = false;

        for (const std::string &line : splitTable(appendText).lines)
        {
            const std::vector<std::string> cells = cellsOf(line);

            if (cells.size() <= 2 || lowerCopy(cells[2]) != file)
            {
                continue;
            }

            records.push_back(packedRecord(mapStats, cells));
            rowFound = true;
        }

        if (!rowFound)
        {
            errorMessage = projectId + ": its install added no map_stats row for " + file + " (project.yml map_stats)";
            return false;
        }

        YAML::Node map(YAML::NodeType::Map);
        map["world"] = world;
        map["file"] = file;
        map["kind"] = std::string(Game::ContentModMapKindNew);
        maps.push_back(map);
        worlds.insert(world);
        PackedMap packed;
        packed.file = file;
        packed.world = world;
        packed.kind = "new";
        packed.project = projectId;
        packed.number = mapNumber;
        result.maps.push_back(packed);
    }

    // The map_navigation rows (modder report item 1b): an edge leads only to another of the mod's own new outdoor
    // maps (packed now, or declared by a kept mod.yml), and like the install's travel rows, an edge that is not one way
    // gives the map it leads to the way back on the opposite side unless that side has an edge of its own.
    std::set<std::string> ownOutdoorMaps;

    for (const PackedMap &map : result.maps)
    {
        ownOutdoorMaps.insert(lowerCopy(map.file));
    }

    if (std::string keptText; readText(result.folder / "mod.yml", keptText))
    {
        std::string ignored;

        if (const std::optional<Game::ContentModManifest> kept =
                Game::parseContentModManifest(keptText, request.id, ignored))
        {
            for (const Game::ContentModMapEntry &entry : kept->maps)
            {
                if (entry.kind == Game::ContentModMapKindNew)
                {
                    ownOutdoorMaps.insert(lowerCopy(entry.file));
                }
            }
        }
    }

    std::erase_if(ownOutdoorMaps, [](const std::string &file) { return !file.ends_with(".odm"); });

    for (PackedNavigation &navigation : navigations)
    {
        std::erase_if(navigation.edges, [&](const PackedEdge &edge)
        {
            if (ownOutdoorMaps.contains(edge.map) && edge.map != navigation.file)
            {
                return false;
            }

            result.warnings.push_back(navigation.project + ": its " + edge.side + " edge to " + edge.map + " is not "
                "packed: a content mod's map edges lead only to its own new outdoor maps (lead to a shipped map with "
                "an entrance, a boat or a script's evt.MoveToMap)");
            return true;
        });
    }

    for (const PackedNavigation &navigation : std::vector<PackedNavigation>(navigations))
    {
        for (const PackedEdge &edge : navigation.edges)
        {
            const auto target = std::find_if(navigations.begin(), navigations.end(),
                [&edge](const PackedNavigation &other) { return other.file == edge.map; });

            if (edge.oneWay || target == navigations.end()
                || std::any_of(target->edges.begin(), target->edges.end(),
                    [&edge](const PackedEdge &back) { return back.side == oppositeSide(edge.side); }))
            {
                continue;
            }

            PackedEdge back;
            back.side = oppositeSide(edge.side);
            back.map = navigation.file;
            back.days = edge.days;
            target->edges.push_back(back);
        }
    }

    YAML::Node navigationRecords(YAML::NodeType::Sequence);

    for (const PackedNavigation &navigation : navigations)
    {
        if (!navigation.boundsGiven && navigation.edges.empty())
        {
            continue;
        }

        YAML::Node row(YAML::NodeType::Map);
        row["map"] = navigation.file;
        row["min_x"] = navigation.bounds[0];
        row["max_x"] = navigation.bounds[1];
        row["min_y"] = navigation.bounds[2];
        row["max_y"] = navigation.bounds[3];

        for (const char *pSide : {"north", "south", "east", "west"})
        {
            const auto edge = std::find_if(navigation.edges.begin(), navigation.edges.end(),
                [pSide](const PackedEdge &candidate) { return candidate.side == pSide; });

            if (edge == navigation.edges.end())
            {
                continue;
            }

            const std::string side = pSide;
            row[side + "_map"] = edge->map;
            row[side + "_days"] = edge->days;

            if (edge->heading != 0)
            {
                row[side + "_heading"] = edge->heading;
            }

            if (edge->arrival)
            {
                row[side + "_x"] = (*edge->arrival)[0];
                row[side + "_y"] = (*edge->arrival)[1];
                row[side + "_z"] = (*edge->arrival)[2];
            }
        }

        navigationRecords.push_back(row);
    }

    // The texts it makes.
    std::vector<std::pair<std::string, std::string>> generated;
    YAML::Emitter rowsText;
    rowsText << records;
    generated.emplace_back("tables/maps.yml", "# The map_stats rows of the mod's new maps " + std::string(PackMark)
        + ".\n" + rowsText.c_str() + "\n");

    if (navigationRecords.size() > 0)
    {
        YAML::Emitter navigationText;
        navigationText << navigationRecords;
        generated.emplace_back("tables/map_navigation.yml", "# The map_navigation rows of the mod's new outdoor maps: "
            "the square the party walks and the edges to its other maps " + std::string(PackMark) + ".\n"
            + navigationText.c_str() + "\n");
    }

    if (bolsterRecords.size() > 0)
    {
        YAML::Emitter bolsterText;
        bolsterText << bolsterRecords;
        generated.emplace_back("tables/bolster_maps.yml", "# The bolster_maps rows of the mod's new maps: continent "
            "and weather " + std::string(PackMark) + ".\n" + bolsterText.c_str() + "\n");
    }

    if (!skyThemes.empty())
    {
        // A file in the sky library's format at the engine library's version, whose `maps` the game reads for the
        // mod's own new maps (docs/NAMED_MODS.md, "Sky").
        const std::string version = textOf(readYaml(request.assetRoot / "engine" / "rendering" / "sky" / "sky.yml"),
            "version", "1");
        std::string sky = "# The sky themes of the mod's new outdoor maps " + std::string(PackMark) + ".\nversion: "
            + version + "\nmaps:\n";

        for (const auto &[file, theme] : skyThemes)
        {
            sky += "  " + file + ": " + theme + "\n";
        }

        generated.emplace_back("rendering/sky.yml", sky);
    }

    // Read by `oymap audit` only (never by the game): the audit of the installed map checks each copy face by face.
    for (const auto &[target, list] : modelCopyLists)
    {
        generated.emplace_back(target, "# For `oymap audit` of the installed map " + std::string(PackMark)
            + ", which compares each copy with the shipped model\n# face by face. The game does not read this file.\n"
            + list);
    }

    // Everything the pack writes, with its bytes: the copies, then the texts.
    std::vector<std::pair<std::string, std::string>> outputs;

    for (const auto &[from, to] : copies)
    {
        std::string bytes;

        if (!readBytes(from, bytes))
        {
            errorMessage = "could not read " + from.generic_string();
            return false;
        }

        outputs.emplace_back(to, std::move(bytes));
    }

    const size_t copyCount = outputs.size();
    outputs.insert(outputs.end(), generated.begin(), generated.end());

    // The map scripts against the mod Lua API: the game runs a content mod's scripts in an environment that has
    // nothing else, so a call outside it would fail in play. The mod's own scripts share that environment: a global
    // one of them defines is the map script's to call.
    {
        std::set<std::string> declared;
        std::string manifestText;

        if (readText(result.folder / "mod.yml", manifestText))
        {
            std::string manifestError;

            if (const std::optional<Game::ContentModManifest> kept =
                    Game::parseContentModManifest(manifestText, request.id, manifestError))
            {
                for (const std::string &script : kept->scripts)
                {
                    std::string text;

                    if (readText(result.folder / script, text))
                    {
                        luaDeclaredNames(text, declared);
                    }
                }
            }
        }

        for (size_t index = 0; index < copyCount; ++index)
        {
            if (outputs[index].first.ends_with(".lua"))
            {
                luaDeclaredNames(outputs[index].second, declared);
            }
        }

        std::string outside;
        std::set<std::string> hints;

        for (size_t index = 0; index < copyCount; ++index)
        {
            const auto &[target, text] = outputs[index];

            if (!target.ends_with(".lua"))
            {
                continue;
            }

            std::vector<std::string> calls = Game::modLuaUnknownEvtCalls(target, text);
            const std::vector<std::string> bare = luaCallsOutsideApi(target, text, declared);
            calls.insert(calls.end(), bare.begin(), bare.end());

            for (const std::string &call : calls)
            {
                outside += (outside.empty() ? "" : "; ") + call;

                if (const std::string hint = outsideApiHint(call.substr(call.rfind(' ') + 1)); !hint.empty())
                {
                    hints.insert(hint);
                }
            }
        }

        if (!outside.empty())
        {
            errorMessage = "a map script calls what the mod Lua API lacks (oymap event-functions --mod), so the game "
                "would not run it in a content mod, and nothing is packed: " + outside;

            for (const std::string &hint : hints)
            {
                errorMessage += "; written by " + hint;
            }

            errorMessage += ". Take it out of the project, or do it in the API's terms";
            return false;
        }
    }

    // A file the pack did not write, or that was changed since it did, is kept: the pack is refused before anything
    // is written. A pack's own file is one with the bytes the pack record holds for it; a table or sky file of a pack
    // made before the record existed is known by its first line.
    const std::filesystem::path recordFile = request.out / ModPackRecordFolder / (request.id + ".yml");
    std::map<std::string, std::string> record = readPackRecord(recordFile);
    std::map<std::string, std::string> existingFiles;
    std::string unowned;

    for (size_t index = 0; index < outputs.size(); ++index)
    {
        const auto &[target, bytes] = outputs[index];
        std::string existing;

        if (!readBytes(result.folder / target, existing))
        {
            continue;
        }

        const auto recorded = record.find(target);
        const bool own = recorded != record.end()
            ? recorded->second == Engine::sha256Hex(existing.data(), existing.size())
            : index >= copyCount && writtenByPack(existing);

        if (existing != bytes && !own)
        {
            unowned += (unowned.empty() ? "" : ", ") + target;
        }

        existingFiles[target] = std::move(existing);
    }

    if (!unowned.empty() && !request.replace)
    {
        const std::string recordName = std::string(ModPackRecordFolder) + "/" + request.id + ".yml";
        errorMessage = unowned + (unowned.find(", ") == std::string::npos ? " was" : " were")
            + " not written by oymap mod pack, or changed since: kept, and nothing is packed. "
            + (record.empty() ? "There is no pack record yet (" + recordName + " beside the mod; packs by an older "
                                "oymap kept none): if every file named came from such a pack, pack once with "
                                "--replace. Otherwise a"
                              : "The record " + recordName + " beside the mod holds what the last pack wrote. A")
            + " map's script, scene and table rows come from its project: change the project (wiring.yml, "
            "objects.yml, project.yml), put handlers of your own in a script that mod.yml `scripts:` names, or pack "
            "with --replace to overwrite";
        return false;
    }

    // Written: only what changed, each file replaced by rename.
    std::map<std::string, bool> changedMaps;

    for (const auto &[target, bytes] : outputs)
    {
        const auto existing = existingFiles.find(target);
        const bool same = existing != existingFiles.end() && existing->second == bytes;

        if (!same && !writeTextFileAtomically(result.folder / target, bytes, errorMessage))
        {
            return false;
        }

        if (target.ends_with(".odm") || target.ends_with(".blv"))
        {
            changedMaps[target] = !same;
        }

        record[target] = Engine::sha256Hex(bytes.data(), bytes.size());
        result.files.push_back(target);
    }

    // What an earlier pack wrote and this one does not: the file of a map that left the pack, or was renamed.
    for (auto entry = record.begin(); entry != record.end();)
    {
        const bool packed = std::any_of(outputs.begin(), outputs.end(),
            [&entry](const auto &output) { return output.first == entry->first; });

        if (packed)
        {
            ++entry;
        }
        else if (!std::filesystem::exists(result.folder / entry->first, error))
        {
            entry = record.erase(entry);
        }
        else
        {
            result.warnings.push_back(entry->first + " was written by an earlier pack and no project packs it now: "
                "delete it if its map is gone (a release ZIP holds every file of the folder)");
            ++entry;
        }
    }

    const std::string recordText = packRecordText(request.id, record);
    std::string existingRecord;

    if ((!readText(recordFile, existingRecord) || existingRecord != recordText)
        && !writeTextFileAtomically(recordFile, recordText, errorMessage))
    {
        return false;
    }

    // A companion the pack did not write (a bake made by hand) beside a map that changed may no longer match it.
    for (const auto &[mapFile, changed] : changedMaps)
    {
        const std::string stem = mapFile.substr(0, mapFile.size() - 4);

        for (const std::string_view suffix : Game::ContentModMapCompanionSuffixes)
        {
            const std::string companion = stem + std::string(suffix);

            if (changed && std::filesystem::exists(result.folder / companion, error)
                && std::none_of(copies.begin(), copies.end(),
                    [&companion](const auto &copy) { return copy.second == companion; }))
            {
                result.warnings.push_back(companion + " was not written by this pack and " + mapFile + " changed: it "
                    "may not match the new map (bake it again, or delete it)");
            }
        }
    }

    result.tables = {"map_stats"};

    if (bolsterRecords.size() > 0)
    {
        result.tables.push_back("bolster_maps");
    }

    if (navigationRecords.size() > 0)
    {
        result.tables.push_back("map_navigation");
    }

    std::string manifestText;

    if (readText(result.folder / "mod.yml", manifestText))
    {
        return checkKeptManifest(manifestText, request.id, result, !skyThemes.empty(), bolsterRecords.size() > 0,
            navigationRecords.size() > 0);
    }

    YAML::Node manifest(YAML::NodeType::Map);
    manifest["format"] = 2;
    manifest["id"] = request.id;
    manifest["name"] = request.name.empty() ? request.id : request.name;
    manifest["version"] = request.version;
    manifest["api"] = std::to_string(Game::ContentModApiMajor) + "." + std::to_string(Game::ContentModApiMinor);
    manifest["save_schema"] = 1;

    if (!request.author.empty())
    {
        manifest["author"] = request.author;
    }

    if (!request.description.empty())
    {
        manifest["description"] = request.description;
    }

    for (const std::string &world : worlds)
    {
        manifest["worlds"].push_back(world);
    }

    YAML::Node table(YAML::NodeType::Map);
    table["table"] = "map_stats";
    table["append"] = "tables/maps.yml";
    manifest["tables"].push_back(table);

    if (bolsterRecords.size() > 0)
    {
        YAML::Node bolster(YAML::NodeType::Map);
        bolster["table"] = "bolster_maps";
        bolster["append"] = "tables/bolster_maps.yml";
        manifest["tables"].push_back(bolster);
    }

    if (navigationRecords.size() > 0)
    {
        YAML::Node navigation(YAML::NodeType::Map);
        navigation["table"] = "map_navigation";
        navigation["append"] = "tables/map_navigation.yml";
        manifest["tables"].push_back(navigation);
    }

    manifest["maps"] = maps;

    if (!skyThemes.empty())
    {
        YAML::Node binding(YAML::NodeType::Map);
        binding["kind"] = "sky";
        binding["file"] = "rendering/sky.yml";
        manifest["bindings"].push_back(binding);
    }

    if (request.mapRange)
    {
        manifest["idRanges"]["maps"]["begin"] = (*request.mapRange)[0];
        manifest["idRanges"]["maps"]["end"] = (*request.mapRange)[1];
    }

    if (!writeYaml(result.folder / "mod.yml", manifest, "mod2.schema.json", errorMessage))
    {
        return false;
    }

    // The game's own reader, the final word on what it plays.
    readText(result.folder / "mod.yml", manifestText);

    if (!Game::parseContentModManifest(manifestText, request.id, errorMessage))
    {
        errorMessage = "the packed mod.yml does not read as a content mod: " + errorMessage;
        return false;
    }

    result.files.insert(result.files.begin(), "mod.yml");
    return true;
}
}

bool packMod(const ModPackRequest &request, ModPackResult &result, std::string &errorMessage)
{
    if (request.projects.empty())
    {
        errorMessage = "a mod packs one project or more";
        return false;
    }

    if (request.mapRange && ((*request.mapRange)[0] < 1 || (*request.mapRange)[1] < (*request.mapRange)[0]))
    {
        errorMessage = "a map range is [first, last] with 1 <= first <= last";
        return false;
    }

    if (request.format == 2)
    {
        return packContentMod(request, result, errorMessage);
    }

    if (request.id.empty() || request.id.find_first_not_of("abcdefghijklmnopqrstuvwxyz0123456789_") != std::string::npos)
    {
        errorMessage = "a mod's id is lower case letters, digits and underscores";
        return false;
    }

    result.folder = request.out / request.id;
    const std::filesystem::path stage = request.out / (".stage_" + request.id);
    std::error_code error;
    std::filesystem::remove_all(stage, error);
    std::filesystem::remove_all(result.folder, error);
    std::filesystem::create_directories(result.folder, error);
    YAML::Node manifest(YAML::NodeType::Map);
    manifest["format"] = 1;
    manifest["id"] = request.id;
    manifest["name"] = request.name.empty() ? request.id : request.name;
    manifest["version"] = request.version;

    if (!request.author.empty())
    {
        manifest["author"] = request.author;
    }

    if (!request.description.empty())
    {
        manifest["description"] = request.description;
    }

    std::set<std::string> worlds;
    std::set<std::string> tables;
    YAML::Node maps(YAML::NodeType::Sequence);
    YAML::Node mapNumbers(YAML::NodeType::Sequence);

    for (const std::filesystem::path &projectRoot : request.projects)
    {
        YAML::Node card;
        std::filesystem::path projectStage;
        std::string buildJson;

        if (!stageModProject(request, projectRoot, stage, card, projectStage, buildJson, errorMessage))
        {
            return false;
        }

        const std::string world = textOf(card, "world", "");

        // The worlds' files, without the studio's own link to the project (<stem>.studio.yml).
        std::vector<std::string> files;
        const std::filesystem::path worldsFrom = projectStage / "worlds";

        for (std::filesystem::recursive_directory_iterator entry(worldsFrom, error), end; !error && entry != end;
             entry.increment(error))
        {
            if (entry->is_regular_file() && entry->path().filename().string().find(".studio.yml") == std::string::npos)
            {
                const std::filesystem::path relative = entry->path().lexically_relative(projectStage);
                const std::filesystem::path target = result.folder / relative;
                std::filesystem::create_directories(target.parent_path(), error);
                std::filesystem::copy_file(entry->path(), target, std::filesystem::copy_options::overwrite_existing,
                    error);
                files.push_back(relative.generic_string());
            }
        }

        std::sort(files.begin(), files.end());

        // The engine tables the install changed: their rows only.
        for (const char *pTable : {"map_stats.txt", "outdoor_travels.txt", "bolster_maps.txt"})
        {
            std::string staged;
            std::string base;

            if (!readText(projectStage / "engine" / "data_tables" / pTable, staged)
                || !readText(request.assetRoot / "engine" / "data_tables" / pTable, base))
            {
                continue;
            }

            std::string overrideText;
            std::string appendText;
            diffTableRows(base, staged, overrideText, appendText);

            if (overrideText.empty() && appendText.empty())
            {
                continue;
            }

            // Several projects of one mod: their rows together.
            std::string oldOverride;
            std::string oldAppend;
            readText(result.folder / "tables" / (std::string(pTable) + ".override.txt"), oldOverride);
            readText(result.folder / "tables" / (std::string(pTable) + ".append.txt"), oldAppend);

            if (!overrideText.empty())
            {
                overrideText = oldOverride.empty() ? overrideText : oldOverride + overrideText.substr(
                    overrideText.find('\n') + 1);
                writeTextFileAtomically(result.folder / "tables" / (std::string(pTable) + ".override.txt"),
                    overrideText, errorMessage);
            }

            if (!appendText.empty())
            {
                writeTextFileAtomically(result.folder / "tables" / (std::string(pTable) + ".append.txt"),
                    oldAppend + appendText, errorMessage);
            }

            tables.insert(pTable);
        }

        if (std::filesystem::exists(projectStage / "engine" / "rendering" / "sky" / "sky.yml", error))
        {
            result.warnings.push_back(textOf(card, "id", "") + ": its sky theme (engine/rendering/sky/sky.yml) is "
                "not packed: a mod cannot add a row to it yet");
        }

        YAML::Node map(YAML::NodeType::Map);
        const std::string base = textOf(card, "base", "");
        map["file"] = base.empty() ? textOf(card, "id", "") + (textOf(card, "kind", "") == "outdoor" ? ".odm" : ".blv")
                                   : base;
        map["world"] = world;
        map["kind"] = base.empty() ? "new" : "overlay";
        map["project"] = textOf(card, "id", "");
        const YAML::Node built = YAML::Load(buildJson);

        if (built["source_revision"])
        {
            map["source_revision"] = built["source_revision"].Scalar();
        }

        for (const std::string &file : files)
        {
            map["files"].push_back(file);
        }

        maps.push_back(map);
        worlds.insert(world);
        PackedMap packed;
        packed.file = map["file"].Scalar();
        packed.world = world;
        packed.kind = map["kind"].Scalar();
        packed.project = map["project"].Scalar();

        if (base.empty() && childOf(childOf(card, "map_stats"), "id").IsDefined())
        {
            const int number = childOf(childOf(card, "map_stats"), "id").as<int>();
            mapNumbers.push_back(number);
            packed.number = number;

            if (request.mapRange && (number < (*request.mapRange)[0] || number > (*request.mapRange)[1]))
            {
                result.warnings.push_back(textOf(card, "id", "") + ": its map number " + std::to_string(number)
                    + " lies outside the mod's range " + std::to_string((*request.mapRange)[0]) + " to "
                    + std::to_string((*request.mapRange)[1]) + " (project.yml map_stats.id)");
            }
        }

        result.files.insert(result.files.end(), files.begin(), files.end());
        result.maps.push_back(packed);
    }

    result.tables.assign(tables.begin(), tables.end());

    for (const std::string &world : worlds)
    {
        manifest["worlds"].push_back(world);
    }

    manifest["maps"] = maps;

    for (const std::string &table : tables)
    {
        YAML::Node entry(YAML::NodeType::Map);
        entry["table"] = table;
        std::error_code exists;

        if (std::filesystem::exists(result.folder / "tables" / (table + ".override.txt"), exists))
        {
            entry["override"] = "tables/" + table + ".override.txt";
            result.files.push_back("tables/" + table + ".override.txt");
        }

        if (std::filesystem::exists(result.folder / "tables" / (table + ".append.txt"), exists))
        {
            entry["append"] = "tables/" + table + ".append.txt";
            result.files.push_back("tables/" + table + ".append.txt");
        }

        manifest["tables"].push_back(entry);
    }

    if (mapNumbers.size() > 0)
    {
        manifest["map_numbers"] = mapNumbers;
    }

    if (request.mapRange)
    {
        manifest["idRanges"]["maps"]["begin"] = (*request.mapRange)[0];
        manifest["idRanges"]["maps"]["end"] = (*request.mapRange)[1];
    }

    std::filesystem::remove_all(stage, error);

    if (!writeYaml(result.folder / "mod.yml", manifest, "mod.schema.json", errorMessage))
    {
        return false;
    }

    result.files.insert(result.files.begin(), "mod.yml");
    return true;
}

bool installMod(const std::filesystem::path &modFolder, const std::filesystem::path &modsRoot,
    const std::filesystem::path &assetRoot, const std::string &layout, ModInstallResult &result,
    std::string &errorMessage)
{
    std::error_code error;

    if (layout == "named")
    {
        // The game's installer (docs/NAMED_MODS.md): checked and staged, published by renames, enabled.yml left
        // alone.
        Game::ContentModInstallResult installed;

        if (!Game::installContentMod(modFolder, modsRoot, installed, errorMessage))
        {
            return false;
        }

        for (std::filesystem::recursive_directory_iterator entry(installed.folder, error), end; !error && entry != end;
             entry.increment(error))
        {
            if (entry->is_regular_file())
            {
                result.files.push_back(entry->path().lexically_relative(modsRoot).generic_string());
            }
        }

        std::sort(result.files.begin(), result.files.end());

        if (installed.updated)
        {
            result.warnings.push_back(installed.id + " " + installed.version + " replaces " + installed.id + " "
                + installed.previousVersion + ", which is kept in " + Game::ContentModPreviousFolder + "/"
                + installed.id + " (oymap mod install --rollback " + installed.id + " puts it back)");
        }

        std::string enabledText;
        std::string listError;
        const std::vector<std::string> enabled = readText(modsRoot / Game::EnabledModListFileName, enabledText)
            ? Game::parseEnabledModList(enabledText, listError).value_or(std::vector<std::string>())
            : std::vector<std::string>();

        // The game reads the mods folder once, at its start (docs/NAMED_MODS.md).
        result.warnings.push_back(std::find(enabled.begin(), enabled.end(), installed.id) != enabled.end()
            ? installed.id + " is on in enabled.yml: a running game mounts it at its next start"
            : installed.id + " is off: switch it on with oymap mod enable " + installed.id + " --mods <mods folder> "
                "--layout named (or the game's console: mods enable " + installed.id + ")");
        return true;
    }

    if (layout != "merged")
    {
        errorMessage = "a layout is merged or named";
        return false;
    }

    // A content mod replaces no game file, which is all the merged folder does: refused before anything is copied.
    std::string manifestText;
    std::string formatError;

    if (readText(modFolder / "mod.yml", manifestText)
        && Game::readModManifestFormat(manifestText, formatError) == Game::ContentModManifestFormat)
    {
        errorMessage = "a content mod (format 2) installs with --layout named only: the merged layout replaces the "
            "game's files, which a content mod never does";
        return false;
    }

    const YAML::Node manifest = readYaml(modFolder / "mod.yml");
    const std::string id = textOf(manifest, "id", "");

    if (id.empty())
    {
        errorMessage = modFolder.generic_string() + " has no mod.yml with an id";
        return false;
    }

    std::filesystem::create_directories(modsRoot, error);

    // A copy of the mod beside the record, so it can be switched off and on again.
    const std::filesystem::path copy = modsRoot / CopiesName / id;
    std::vector<std::string> copied;
    std::filesystem::remove_all(copy, error);

    if (!copyTree(modFolder, copy, copied, modsRoot, errorMessage))
    {
        return false;
    }

    Registry registry = Registry::load(modsRoot);
    YAML::Node mods(YAML::NodeType::Sequence);

    for (const YAML::Node &mod : registry.document["mods"])
    {
        if (mod["id"].Scalar() != id)
        {
            mods.push_back(mod);
        }
    }

    // Files another installed mod brings too: the later install wins, as in one merged folder.
    std::set<std::string> others;

    for (const YAML::Node &mod : mods)
    {
        for (const YAML::Node &file : mod["files"])
        {
            others.insert(file.Scalar());
        }
    }

    YAML::Node entry(YAML::NodeType::Map);
    entry["id"] = id;
    entry["version"] = textOf(manifest, "version", "");
    entry["enabled"] = true;

    for (const char *pTree : {"engine", "worlds"})
    {
        std::vector<std::string> files;

        if (!copyTree(modFolder / pTree, modsRoot / pTree, files, modsRoot, errorMessage))
        {
            return false;
        }

        for (const std::string &file : files)
        {
            entry["files"].push_back(file);
            result.files.push_back(file);

            if (others.contains(file))
            {
                result.warnings.push_back(file + " is brought by another installed mod too: " + id + "'s replaces it");
            }
        }
    }

    // A table file in the merged folder that no studio mod composed (copied in by hand, or another tool's) would be
    // overwritten: said, not silently.
    for (const YAML::Node &table : childOf(manifest, "tables"))
    {
        const std::string name = textOf(table, "table", "");
        const std::filesystem::path target = modsRoot / "engine" / "data_tables" / name;
        const std::set<std::string> known = tablesOfMods(modsRoot, registry);

        if (std::filesystem::exists(target, error) && !known.contains(name))
        {
            result.warnings.push_back("mods/engine/data_tables/" + name + " was not composed by the studio: it is "
                "replaced by the asset root's table with the installed mods' rows");
        }
    }

    mods.push_back(entry);
    registry.document["mods"] = mods;

    if (!writeYaml(modsRoot / RegistryName, registry.document, nullptr, errorMessage))
    {
        return false;
    }

    return composeTables(modsRoot, assetRoot, tablesOfMods(modsRoot, registry), registry, result, errorMessage);
}

bool rollbackMod(const std::string &id, const std::filesystem::path &modsRoot, ModInstallResult &result,
    std::string &errorMessage)
{
    if (!Game::rollbackContentMod(modsRoot, id, errorMessage))
    {
        return false;
    }

    result.files.push_back(id + "/");
    result.warnings.push_back(id + " " + textOf(readYaml(modsRoot / id / "mod.yml"), "version", "") + " is back; the "
        "version it replaced is kept in " + Game::ContentModPreviousFolder + "/" + id + " (enabled.yml unchanged)");
    return true;
}

bool setModEnabled(const std::string &id, bool enabled, const std::filesystem::path &modsRoot,
    const std::filesystem::path &assetRoot, const std::string &layout, ModInstallResult &result,
    std::string &errorMessage)
{
    if (layout == "named")
    {
        if (!Game::setNamedModEnabled(modsRoot, id, enabled, errorMessage))
        {
            return false;
        }

        result.files.push_back(Game::EnabledModListFileName);
        result.warnings.push_back(id + (enabled ? " is on" : " is off") + " in enabled.yml: the game reads it at its "
            "next start");
        return true;
    }

    if (layout != "merged")
    {
        errorMessage = "a layout is merged or named";
        return false;
    }

    Registry registry = Registry::load(modsRoot);
    bool found = false;
    std::error_code error;

    for (YAML::Node mod : registry.document["mods"])
    {
        if (mod["id"].Scalar() != id)
        {
            continue;
        }

        found = true;
        mod["enabled"] = enabled;
        const std::filesystem::path copy = modsRoot / CopiesName / id;

        if (enabled)
        {
            YAML::Node files(YAML::NodeType::Sequence);

            for (const char *pTree : {"engine", "worlds"})
            {
                std::vector<std::string> copied;

                if (!copyTree(copy / pTree, modsRoot / pTree, copied, modsRoot, errorMessage))
                {
                    return false;
                }

                for (const std::string &file : copied)
                {
                    files.push_back(file);
                    result.files.push_back(file);
                }
            }

            mod["files"] = files;
        }
        else
        {
            for (const YAML::Node &file : mod["files"])
            {
                std::filesystem::remove(modsRoot / file.Scalar(), error);
                result.files.push_back(file.Scalar());
            }
        }
    }

    if (!found)
    {
        errorMessage = "no mod " + id + " is installed in " + modsRoot.filename().generic_string()
            + " (merged installs only)";
        return false;
    }

    if (!writeYaml(modsRoot / RegistryName, registry.document, nullptr, errorMessage))
    {
        return false;
    }

    return composeTables(modsRoot, assetRoot, tablesOfMods(modsRoot, registry), registry, result, errorMessage);
}

void writeModList(const std::filesystem::path &modsRoot, JsonWriter &writer)
{
    const Registry registry = Registry::load(modsRoot);
    writer.key("merged");
    writer.beginArray();

    for (const YAML::Node &mod : registry.document["mods"])
    {
        const YAML::Node manifest = readYaml(modsRoot / CopiesName / mod["id"].Scalar() / "mod.yml");
        writer.beginObject();
        writer.field("id", mod["id"].Scalar());
        writer.field("name", textOf(manifest, "name", mod["id"].Scalar()));
        writer.field("version", textOf(manifest, "version", ""));
        writer.field("enabled", !(mod["enabled"] && mod["enabled"].Scalar() == "false"));
        writer.field("files", static_cast<uint64_t>(mod["files"] ? mod["files"].size() : 0));
        writeModNumbers(writer, manifest);
        writer.endObject();
    }

    writer.endArray();
    const YAML::Node enabled = readYaml(modsRoot / "enabled.yml");
    std::set<std::string> enabledIds;

    for (const YAML::Node &name : childOf(enabled, "enabled"))
    {
        enabledIds.insert(name.Scalar());
    }

    std::vector<std::string> named;
    std::error_code error;

    for (std::filesystem::directory_iterator entry(modsRoot, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_directory() && std::filesystem::exists(entry->path() / "mod.yml"))
        {
            named.push_back(entry->path().filename().string());
        }
    }

    std::sort(named.begin(), named.end());
    writer.key("named");
    writer.beginArray();

    for (const std::string &id : named)
    {
        const YAML::Node manifest = readYaml(modsRoot / id / "mod.yml");
        writer.beginObject();
        writer.field("id", id);
        writer.field("name", textOf(manifest, "name", id));
        writer.field("version", textOf(manifest, "version", ""));
        writer.field("enabled", enabledIds.contains(id));
        writer.field("maps", static_cast<uint64_t>(childOf(manifest, "maps").IsDefined() ? manifest["maps"].size() : 0));
        writeModNumbers(writer, manifest);
        writer.endObject();
    }

    writer.endArray();
}

namespace
{
// The content mods of a mods folder (no dot folder, no format 1 mod, not `skipId`); a folder that does not read is
// named in `warnings`.
std::vector<Game::ContentModManifest> contentModsIn(const std::filesystem::path &modsRoot, const std::string &skipId,
    std::vector<std::string> &warnings)
{
    std::vector<Game::ContentModManifest> mods;
    std::vector<std::filesystem::path> folders;
    std::error_code error;

    if (modsRoot.empty())
    {
        return mods;
    }

    for (std::filesystem::directory_iterator entry(modsRoot, error), end; !error && entry != end;
         entry.increment(error))
    {
        const std::string name = entry->path().filename().generic_string();

        if (entry->is_directory() && !name.starts_with(".") && name != skipId
            && std::filesystem::is_regular_file(entry->path() / "mod.yml"))
        {
            folders.push_back(entry->path());
        }
    }

    std::sort(folders.begin(), folders.end());

    for (const std::filesystem::path &folder : folders)
    {
        std::string text;
        std::string formatError;

        if (!readText(folder / "mod.yml", text)
            || Game::readModManifestFormat(text, formatError) != Game::ContentModManifestFormat)
        {
            continue;
        }

        std::string readError;
        std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, readError);

        if (!manifest)
        {
            warnings.push_back("the mod " + folder.filename().generic_string() + " in the mods folder does not read: "
                + readError);
            continue;
        }

        mods.push_back(std::move(*manifest));
    }

    return mods;
}

// The mods `mod` requires, transitively, each before the mods that need it; `missing` gets what is not available. A
// translation add-on requires the mod it translates (translation_for), which the game turns on before it.
std::vector<Game::ContentModManifest> requiredModsOf(const Game::ContentModManifest &mod,
    const std::vector<Game::ContentModManifest> &available, std::vector<std::string> &missing)
{
    std::vector<Game::ContentModManifest> ordered;
    std::set<std::string> visited = {mod.id};
    const std::function<void(const Game::ContentModManifest &)> visit = [&](const Game::ContentModManifest &needer)
    {
        std::vector<std::pair<std::string, std::string>> needed;

        for (const Game::ContentModRequirement &requirement : needer.requirements)
        {
            needed.emplace_back(requirement.id, requirement.id + " " + requirement.versionText());
        }

        if (needer.isTranslationAddOn())
        {
            needed.emplace_back(needer.translationFor, needer.translationFor + " (the mod it translates)");
        }

        for (const auto &[id, described] : needed)
        {
            if (!visited.insert(id).second)
            {
                continue;
            }

            const auto found = std::find_if(available.begin(), available.end(),
                [&id](const Game::ContentModManifest &other) { return other.id == id; });

            if (found == available.end())
            {
                missing.push_back(described);
                continue;
            }

            visit(*found);
            ordered.push_back(*found);
        }
    };
    visit(mod);
    return ordered;
}

// A manifest's `idRanges` block ({domain: {begin, end}}) as reservations of `owner`.
void reserveRanges(const YAML::Node &manifest, const std::string &owner,
    std::vector<Game::ContentIdReservation> &reservations)
{
    const YAML::Node ranges = childOf(manifest, "idRanges");

    if (!ranges.IsMap())
    {
        return;
    }

    for (const auto &range : ranges)
    {
        try
        {
            reservations.push_back(Game::contentIdReservation(owner, range.first.Scalar(),
                range.second["begin"].as<uint32_t>(), range.second["end"].as<uint32_t>()));
        }
        catch (const YAML::Exception &)
        {
        }
    }
}

std::vector<std::string> subfolderNames(const std::filesystem::path &folder, const char *pManifest)
{
    std::vector<std::string> names;
    std::error_code error;

    for (std::filesystem::directory_iterator entry(folder, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_directory() && std::filesystem::is_regular_file(entry->path() / pManifest))
        {
            names.push_back(entry->path().filename().generic_string());
        }
    }

    std::sort(names.begin(), names.end());
    return names;
}

// What the game resolves a selection against, read from an asset root: its worlds (world.yml idRanges and `qbits`),
// rulesets (ruleset.yml), layers (layer.yml) and the numbers its own records hold (collectContentShippedIds), as
// collectNamedModResolveContext reads them from the mounted game. False with the reason when a table that exists
// does not parse.
bool selectionContextOf(const std::filesystem::path &assetRoot, Game::ContentModSelectionContext &context,
    std::string &errorMessage)
{
    context = {};

    for (const std::string &world : subfolderNames(assetRoot / "worlds", "world.yml"))
    {
        const YAML::Node manifest = readYaml(assetRoot / "worlds" / world / "world.yml");
        context.worlds.push_back(world);
        context.packageIds.push_back(world);
        reserveRanges(manifest, "world " + world, context.reservations);

        // As the game's collectNamedModResolveContext: a range also keeps its numbers in the lookup of each numbered
        // table a contribution in it adds rows to (Xeen's `transport` under transport_locations, its `npc_topics`
        // under npc_texts).
        const YAML::Node contributions = childOf(manifest, "tableContributions");

        for (size_t index = 0; contributions.IsSequence() && index < contributions.size(); ++index)
        {
            const Game::ContentModTableDescriptor *pTable =
                Game::findContentModTableOfWorldFile(textOf(contributions[index], "path", ""));
            const YAML::Node range =
                childOf(childOf(manifest, "idRanges"), textOf(contributions[index], "idDomain", ""));

            if (pTable == nullptr || !range.IsMap())
            {
                continue;
            }

            try
            {
                const Game::ContentIdReservation lookup = Game::contentIdReservation("world " + world,
                    pTable->idDomain, range["begin"].as<uint32_t>(), range["end"].as<uint32_t>());
                const bool known = std::any_of(context.reservations.begin(), context.reservations.end(),
                    [&lookup](const Game::ContentIdReservation &reservation)
                    {
                        return reservation.owner == lookup.owner && reservation.domain == lookup.domain
                            && reservation.begin == lookup.begin && reservation.end == lookup.end;
                    });

                if (!known)
                {
                    context.reservations.push_back(lookup);
                }
            }
            catch (const YAML::Exception &)
            {
            }
        }

        const YAML::Node qbits = childOf(manifest, "qbits");

        if (qbits.IsMap() && !childOf(childOf(manifest, "idRanges"), "qbits").IsDefined())
        {
            try
            {
                context.reservations.push_back(Game::contentIdReservation("world " + world, "qbits",
                    qbits["begin"].as<uint32_t>(), qbits["end"].as<uint32_t>()));
            }
            catch (const YAML::Exception &)
            {
            }
        }
    }

    for (const auto &[pFolder, pManifest, pOwner] : {std::tuple<const char *, const char *, const char *>{"rulesets",
             "ruleset.yml", "ruleset "}, {"layers", "layer.yml", "layer "}})
    {
        for (const std::string &id : subfolderNames(assetRoot / "engine" / pFolder, pManifest))
        {
            context.packageIds.push_back(id);
            reserveRanges(readYaml(assetRoot / "engine" / pFolder / id / pManifest), pOwner + id,
                context.reservations);
        }
    }

    const auto readText = [&assetRoot](const std::string &path) -> std::optional<std::string>
    {
        std::string text;
        std::error_code error;

        if (!std::filesystem::is_regular_file(assetRoot / path, error) || !readTextFile(assetRoot / path, text))
        {
            return std::nullopt;
        }

        return text;
    };

    if (!Game::collectContentShippedIds(readText, context.reservations, errorMessage))
    {
        errorMessage = "the game's own records: " + errorMessage;
        return false;
    }

    return true;
}

// The text of each row Engine::TextTable::parseTabSeparated reads from `contents` (its line break included), split
// the way it splits them: a quoted cell may span lines, and a leading quote opens one only when it closes before the
// next tab.
std::vector<std::string> rawRows(const std::string &contents)
{
    std::vector<std::string> rows;
    size_t rowBegin = 0;
    bool cellEmpty = true;
    bool quoted = false;

    for (size_t index = 0; index < contents.size(); ++index)
    {
        const char character = contents[index];

        if (character == '"')
        {
            if (quoted && index + 1 < contents.size() && contents[index + 1] == '"')
            {
                cellEmpty = false;
                ++index;
                continue;
            }

            if (quoted)
            {
                quoted = false;
                continue;
            }

            // As hasClosingQuoteBeforeTab: it opens a quoted cell when a quote that is not doubled comes before a tab.
            size_t at = index + 1;

            while (cellEmpty && at < contents.size() && contents[at] != '\t')
            {
                if (contents[at] == '"' && (at + 1 >= contents.size() || contents[at + 1] != '"'))
                {
                    break;
                }

                at += contents[at] == '"' ? 2 : 1;
            }

            quoted = cellEmpty && at < contents.size() && contents[at] == '"';
            cellEmpty = cellEmpty && quoted;
            continue;
        }

        if (character == '\r')
        {
            continue;
        }

        if (character == '\t' && !quoted)
        {
            cellEmpty = true;
        }
        else if (character == '\n' && !quoted)
        {
            rows.push_back(contents.substr(rowBegin, index + 1 - rowBegin));
            rowBegin = index + 1;
            cellEmpty = true;
        }
        else
        {
            cellEmpty = false;
        }
    }

    if (rowBegin < contents.size() && contents.find_first_not_of('\r', rowBegin) != std::string::npos)
    {
        rows.push_back(contents.substr(rowBegin));
    }

    return rows;
}

// The tables the mods' records compose into, as the game composes them on an asset root's own rows.
struct ComposedTables
{
    // An engine table's rows by its file (sourcePath), with its line ending.
    std::map<std::string, std::vector<Game::ContentModRow>> files;
    std::map<std::string, std::string> newlines;
    // Each file as it was: its rows, the text of each (rawRows), and the row each composed row was (none: added).
    std::map<std::string, std::vector<Game::ContentModRow>> originalRows;
    std::map<std::string, std::vector<std::string>> originalTexts;
    std::map<std::string, std::vector<std::optional<size_t>>> origins;
    // A mod's own table (no file of the game: hand_ins, item_effects, kill_credits) by its logical name.
    std::map<std::string, std::vector<Game::ContentModRow>> own;
    std::map<std::string, Game::ContentModTableProvenance> provenance;
    // Every diagnostic of a table that did not compose.
    std::vector<std::string> problems;
};

// The (world, file) pairs of the maps the mm6, mm7 and mm8 folders of an asset root hold.
std::vector<std::pair<std::string, std::string>> shippedMapFiles(const std::filesystem::path &assetRoot)
{
    std::vector<std::pair<std::string, std::string>> files;
    std::error_code error;

    for (const char *pWorld : {"mm6", "mm7", "mm8"})
    {
        for (std::filesystem::directory_iterator entry(assetRoot / "worlds" / pWorld / "maps", error), end;
             !error && entry != end; entry.increment(error))
        {
            if (entry->is_regular_file())
            {
                files.emplace_back(pWorld, entry->path().filename().generic_string());
            }
        }
    }

    return files;
}

bool composeModTables(const std::filesystem::path &assetRoot, const std::vector<Game::ContentModManifest> &mods,
    ComposedTables &composed, std::string &errorMessage)
{
    // Stage and pot also compose without running selection. A catalog walk alone skips unknown table names.
    for (const Game::ContentModManifest &mod : mods)
    {
        if (const std::string problem = Game::contentModTableProblem(mod); !problem.empty())
        {
            composed.problems.push_back(mod.id + ": " + problem);
        }
    }

    const std::vector<std::pair<std::string, std::string>> mapFiles = shippedMapFiles(assetRoot);

    for (const std::string &table : Game::contentModTableNames())
    {
        const std::vector<Game::ContentModTableContribution> contributions =
            Game::contentModTableContributions(mods, table);

        if (contributions.empty())
        {
            continue;
        }

        const Game::ContentModTableDescriptor descriptor = table == "map_stats" ? Game::mapStatsModTable(mapFiles)
                                                                                : *Game::findContentModTable(table);
        std::vector<Game::ContentModRow> *pRows = &composed.own[table];

        if (!descriptor.sourcePath.empty())
        {
            pRows = &composed.files[descriptor.sourcePath];
            std::string text;

            if (pRows->empty())
            {
                const std::optional<Engine::TextTable> parsed =
                    readText(assetRoot / descriptor.sourcePath, text) ? Engine::TextTable::parseTabSeparated(text)
                                                                      : std::nullopt;

                if (!parsed)
                {
                    errorMessage = "the asset root has no " + descriptor.sourcePath + " (a development root is needed)";
                    return false;
                }

                for (size_t index = 0; index < parsed->getRowCount(); ++index)
                {
                    pRows->push_back(parsed->getRow(index));
                    composed.origins[descriptor.sourcePath].push_back(index);
                }

                composed.newlines[descriptor.sourcePath] = text.find("\r\n") != std::string::npos ? "\r\n" : "\n";
                composed.originalRows[descriptor.sourcePath] = *pRows;
                composed.originalTexts[descriptor.sourcePath] = rawRows(text);
            }
        }

        // A house_rules table (the routes, the shops' stock, guilds, training halls, Arcomage) is a section of
        // house_rules.txt: its title row ("Boats", "Weapon shops Standart") up to the next title, as the game cuts it.
        size_t begin = 0;
        size_t end = pRows->size();
        const auto houseRules = std::find_if(Game::ContentModHouseRuleSections.begin(),
            Game::ContentModHouseRuleSections.end(),
            [&table](const Game::ContentModHouseRuleSection &section) { return table == section.table; });

        if (houseRules != Game::ContentModHouseRuleSections.end())
        {
            const std::string title = houseRules->section;
            const auto isTitle = [](const Game::ContentModRow &row)
            {
                return !row.empty() && !trimmedCopy(row[0]).empty()
                    && trimmedCopy(row[0]).find_first_not_of("0123456789") != std::string::npos;
            };
            const auto first = std::find_if(pRows->begin(), pRows->end(),
                [&title](const Game::ContentModRow &row) { return !row.empty() && trimmedCopy(row[0]) == title; });

            if (first == pRows->end())
            {
                composed.problems.push_back(table + ": house_rules.txt has no " + title + " section");
                continue;
            }

            begin = size_t(first - pRows->begin());
            end = size_t(std::find_if(std::next(first), pRows->end(), isTitle) - pRows->begin());
        }

        std::vector<Game::ContentModRow> section(pRows->begin() + std::ptrdiff_t(begin),
            pRows->begin() + std::ptrdiff_t(end));
        Game::ContentModTableProvenance provenance;
        std::vector<Game::ContentModDiagnostic> diagnostics;

        if (!Game::composeContentModTable(descriptor, contributions, section, provenance, diagnostics))
        {
            for (const Game::ContentModDiagnostic &diagnostic : diagnostics)
            {
                composed.problems.push_back(diagnostic.text());
            }

            continue;
        }

        // The composition changes rows in place and adds rows after them.
        if (!descriptor.sourcePath.empty())
        {
            std::vector<std::optional<size_t>> &origins = composed.origins[descriptor.sourcePath];
            std::vector<std::optional<size_t>> sectionOrigins(section.size());

            for (size_t index = 0; index < section.size() && index < end - begin; ++index)
            {
                sectionOrigins[index] = origins[begin + index];
            }

            origins.erase(origins.begin() + std::ptrdiff_t(begin), origins.begin() + std::ptrdiff_t(end));
            origins.insert(origins.begin() + std::ptrdiff_t(begin), sectionOrigins.begin(), sectionOrigins.end());
        }

        pRows->erase(pRows->begin() + std::ptrdiff_t(begin), pRows->begin() + std::ptrdiff_t(end));
        pRows->insert(pRows->begin() + std::ptrdiff_t(begin), section.begin(), section.end());
        composed.provenance[table] = std::move(provenance);
    }

    return true;
}

// One text of a translation template.
struct ModText
{
    std::string context;
    std::string english;
    std::vector<std::string> references;
};

void addModText(std::vector<ModText> &texts, const std::string &context, const std::string &english,
    const std::string &reference)
{
    if (english.empty())
    {
        return;
    }

    const auto known = std::find_if(texts.begin(), texts.end(),
        [&](const ModText &text) { return text.context == context && text.english == english; });

    if (known != texts.end())
    {
        known->references.push_back(reference);
        return;
    }

    texts.push_back({context, english, {reference}});
}

struct LuaToken
{
    // name, string, symbol.
    char kind = 0;
    std::string text;
    int line = 1;
};

// The level of a long bracket at `at` ("[[" is 0, "[==[" is 2), or -1 when none opens there.
int longBracketLevel(const std::string &source, size_t at)
{
    if (at >= source.size() || source[at] != '[')
    {
        return -1;
    }

    size_t index = at + 1;

    while (index < source.size() && source[index] == '=')
    {
        ++index;
    }

    return index < source.size() && source[index] == '[' ? int(index - at - 1) : -1;
}

// Lua source as names, string literals (their values) and single-character symbols, comments and numbers left out:
// enough to find the literal arguments of a call, without running anything.
std::vector<LuaToken> lexLua(const std::string &source)
{
    std::vector<LuaToken> tokens;
    int line = 1;
    size_t at = 0;
    const auto countLines = [&](size_t from, size_t to)
    {
        line += int(std::count(source.begin() + std::ptrdiff_t(from), source.begin() + std::ptrdiff_t(to), '\n'));
    };
    // A long bracket's body from `at` (on its opening '['), the position after its closing one.
    const auto longBody = [&](int level, std::string &body)
    {
        const size_t open = at + size_t(level) + 2;
        const std::string close = "]" + std::string(size_t(level), '=') + "]";
        const size_t closeAt = source.find(close, open);
        const size_t stop = closeAt == std::string::npos ? source.size() : closeAt;
        body = source.substr(open, stop - open);

        if (body.starts_with("\r\n"))
        {
            body.erase(0, 2);
        }
        else if (body.starts_with("\n"))
        {
            body.erase(0, 1);
        }

        countLines(at, stop);
        at = closeAt == std::string::npos ? source.size() : stop + close.size();
    };

    while (at < source.size())
    {
        const unsigned char character = static_cast<unsigned char>(source[at]);

        if (character == '\n')
        {
            ++line;
            ++at;
        }
        else if (std::isspace(character))
        {
            ++at;
        }
        else if (source.compare(at, 2, "--") == 0)
        {
            at += 2;
            const int level = longBracketLevel(source, at);
            std::string ignored;

            if (level >= 0)
            {
                longBody(level, ignored);
            }
            else
            {
                at = std::min(source.find('\n', at), source.size());
            }
        }
        else if (longBracketLevel(source, at) >= 0)
        {
            LuaToken token{'s', {}, line};
            longBody(longBracketLevel(source, at), token.text);
            tokens.push_back(token);
        }
        else if (character == '"' || character == '\'')
        {
            LuaToken token{'s', {}, line};
            ++at;

            while (at < source.size() && source[at] != char(character) && source[at] != '\n')
            {
                if (source[at] != '\\' || at + 1 >= source.size())
                {
                    token.text += source[at++];
                    continue;
                }

                const char escape = source[at + 1];
                at += 2;
                const std::string simple = "abfnrtv\\\"'";
                const std::string values = "\a\b\f\n\r\t\v\\\"'";

                if (simple.find(escape) != std::string::npos)
                {
                    token.text += values[simple.find(escape)];
                }
                else if (escape == '\n')
                {
                    token.text += '\n';
                    ++line;
                }
                else if (escape == 'z')
                {
                    while (at < source.size() && std::isspace(static_cast<unsigned char>(source[at])))
                    {
                        line += source[at++] == '\n' ? 1 : 0;
                    }
                }
                else if (escape == 'x' && at + 2 <= source.size())
                {
                    token.text += char(std::stoi(source.substr(at, 2), nullptr, 16));
                    at += 2;
                }
                else if (std::isdigit(static_cast<unsigned char>(escape)))
                {
                    size_t digits = 1;

                    while (digits < 3 && at < source.size() && std::isdigit(static_cast<unsigned char>(source[at])))
                    {
                        ++digits;
                        ++at;
                    }

                    token.text += char(std::stoi(source.substr(at - digits + 1 - 1, digits)));
                }
                else
                {
                    token.text += escape;
                }
            }

            ++at;
            tokens.push_back(token);
        }
        else if (std::isalpha(character) || character == '_')
        {
            const size_t begin = at;

            while (at < source.size() && (std::isalnum(static_cast<unsigned char>(source[at])) || source[at] == '_'))
            {
                ++at;
            }

            tokens.push_back({'n', source.substr(begin, at - begin), line});
        }
        else if (std::isdigit(character))
        {
            const size_t begin = at;

            while (at < source.size() && (std::isalnum(static_cast<unsigned char>(source[at])) || source[at] == '.'))
            {
                ++at;
            }

            // (Its text, so that a call's check tells an integer from a fraction.)
            tokens.push_back({'0', source.substr(begin, at - begin), line});
        }
        else
        {
            tokens.push_back({'p', std::string(1, char(character)), line});
            ++at;
        }
    }

    return tokens;
}

bool isLuaKeyword(const std::string &name)
{
    static const std::set<std::string> Keywords = {"and", "break", "do", "else", "elseif", "end", "false", "for",
        "function", "goto", "if", "in", "local", "nil", "not", "or", "repeat", "return", "then", "true", "until",
        "while"};
    return Keywords.contains(name);
}

void luaDeclaredNames(const std::string &text, std::set<std::string> &names)
{
    const std::vector<LuaToken> tokens = lexLua(text);
    const auto isName = [&tokens](size_t at)
    {
        return at < tokens.size() && tokens[at].kind == 'n' && !isLuaKeyword(tokens[at].text);
    };
    const auto isSymbol = [&tokens](size_t at, char symbol)
    {
        return at < tokens.size() && tokens[at].kind == 'p' && tokens[at].text[0] == symbol;
    };
    // The names of a list `a, b, c` from `at`; the position after it.
    const auto nameList = [&](size_t at)
    {
        while (isName(at))
        {
            names.insert(tokens[at].text);
            ++at;

            // A local's attribute: `local x <const>`.
            if (isSymbol(at, '<') && isSymbol(at + 2, '>'))
            {
                at += 3;
            }

            if (!isSymbol(at, ','))
            {
                break;
            }

            ++at;
        }

        return at;
    };

    for (size_t index = 0; index < tokens.size(); ++index)
    {
        const LuaToken &token = tokens[index];

        if (token.kind != 'n')
        {
            continue;
        }

        if (token.text == "function")
        {
            // `function name(...)`, `function a.b:c(...)` (the table `a`), `function(...)`: the name, then parameters.
            size_t at = index + 1;

            if (isName(at))
            {
                names.insert(tokens[at].text);
                ++at;

                while ((isSymbol(at, '.') || isSymbol(at, ':')) && isName(at + 1))
                {
                    at += 2;
                }
            }

            if (isSymbol(at, '('))
            {
                nameList(at + 1);
            }
        }
        else if (token.text == "local" || token.text == "for")
        {
            nameList(index + (token.text == "local" && index + 1 < tokens.size()
                && tokens[index + 1].kind == 'n' && tokens[index + 1].text == "function" ? 2 : 1));
        }
        else if (isName(index) && isSymbol(index + 1, '=') && !isSymbol(index + 2, '=')
            && (index == 0 || !(isSymbol(index - 1, '.') || isSymbol(index - 1, ':') || isSymbol(index - 1, '=')
                || isSymbol(index - 1, '<') || isSymbol(index - 1, '>') || isSymbol(index - 1, '~'))))
        {
            // A global the chunk assigns (`helper = function ... end`); a table constructor's `key = value` names a
            // field, which no bare call can mean, so listing it costs nothing.
            names.insert(token.text);
        }
    }
}

// `behavior`: an actor behaviour's script, which has the library, Behavior and `self` alone.
std::vector<std::string> luaCallsOutsideApi(const std::string &path, const std::string &text,
    const std::set<std::string> &declared, bool behavior)
{
    std::vector<std::string> calls;
    const std::vector<LuaToken> tokens = lexLua(text);
    const Game::ModLuaApi &api = Game::modLuaApi();

    // A table of the API: an entry's own name (DoorAction) or the start of one (evt, mod).
    const auto apiTable = [&api](const std::string &name)
    {
        return api.find(name) != nullptr || std::any_of(api.entries.begin(), api.entries.end(),
            [&name](const Game::ModLuaApiEntry &entry)
            {
                return entry.name.starts_with(name + ".");
            });
    };

    for (size_t index = 0; index + 1 < tokens.size(); ++index)
    {
        const LuaToken &token = tokens[index];
        const LuaToken &next = tokens[index + 1];
        // A call: the name, then `(`, a string or a table.
        const bool called = next.kind == 's' || (next.kind == 'p' && (next.text == "(" || next.text == "{"));
        // A table read: the name, then `.`, `:` or `[` (`Season.Winter` reads a table the mod's environment lacks,
        // which fails in play as a call outside the API does).
        const bool indexed = next.kind == 'p' && (next.text == "." || next.text == ":" || next.text == "[");
        const bool member = index > 0 && tokens[index - 1].kind == 'p'
            && (tokens[index - 1].text == "." || tokens[index - 1].text == ":");
        const bool defined = index > 0 && tokens[index - 1].kind == 'n' && tokens[index - 1].text == "function";

        if (token.kind != 'n' || !(called || indexed) || member || defined || isLuaKeyword(token.text)
            || declared.contains(token.text) || token.text == "self"
            || (behavior ? token.text == "Behavior"
                         : (called && api.find(token.text) != nullptr) || (indexed && apiTable(token.text)))
            || std::find(api.library.begin(), api.library.end(), token.text) != api.library.end())
        {
            continue;
        }

        calls.push_back(path + ":" + std::to_string(token.line) + ": " + token.text);
    }

    return calls;
}

// The position after the `end` of the function whose `function` stands at `at`.
size_t luaFunctionEnd(const std::vector<LuaToken> &tokens, size_t at)
{
    int blocks = 1;

    for (++at; at < tokens.size() && blocks > 0; ++at)
    {
        const LuaToken &body = tokens[at];
        const bool opens = body.kind == 'n' && (body.text == "function" || body.text == "do"
            || body.text == "then" || body.text == "repeat");
        const bool closes = body.kind == 'n' && (body.text == "end" || body.text == "until");
        // `while ... do`, `for ... do` open once (their `do`); `elseif ... then` opens nothing new.
        const bool elseIf = body.kind == 'n' && body.text == "elseif";
        blocks += opens ? 1 : 0;
        blocks -= closes ? 1 : 0;
        blocks -= elseIf ? 1 : 0;
    }

    return at;
}

// Split a call at its own commas, skipping those inside a handler or a nested expression.
bool luaArguments(const std::vector<LuaToken> &tokens, size_t at, std::vector<std::vector<LuaToken>> &arguments)
{
    if (tokens[at].kind == 's')
    {
        arguments.push_back({tokens[at]});
    }
    else if (tokens[at].kind == 'p' && tokens[at].text == "{")
    {
        // f{...}: one table.
        arguments.push_back({tokens[at], LuaToken{'p', "}", tokens[at].line}});
    }
    else if (tokens[at].kind == 'p' && tokens[at].text == "(")
    {
        int depth = 0;
        bool closed = false;

        for (size_t inner = at + 1; inner < tokens.size(); ++inner)
        {
            const LuaToken &part = tokens[inner];
            const bool symbol = part.kind == 'p';

            if (symbol && (part.text == "(" || part.text == "{" || part.text == "["))
            {
                ++depth;
            }
            else if (symbol && (part.text == ")" || part.text == "}" || part.text == "]"))
            {
                if (depth-- == 0)
                {
                    closed = true;
                    break;
                }
            }
            else if (part.kind == 'n' && part.text == "function")
            {
                // A function's body holds commas and calls of its own: up to its `end`.
                const size_t end = luaFunctionEnd(tokens, inner);

                if (arguments.empty())
                {
                    arguments.emplace_back();
                }

                arguments.back().insert(arguments.back().end(), tokens.begin() + std::ptrdiff_t(inner),
                    tokens.begin() + std::ptrdiff_t(end));
                inner = end - 1;
                continue;
            }
            else if (symbol && part.text == "," && depth == 0)
            {
                arguments.emplace_back();
                continue;
            }

            if (arguments.empty())
            {
                arguments.emplace_back();
            }

            arguments.back().push_back(part);
        }

        if (!closed)
        {
            return false;
        }
    }
    else
    {
        return false;
    }

    return true;
}

// The kinds of a call's arguments as far as their text tells; nothing when the last may be several values.
std::optional<std::vector<Game::ModLuaValueKind>> luaArgumentKinds(const std::vector<std::vector<LuaToken>> &arguments)
{
    // The last argument may be several values: a call or `...`.
    if (!arguments.empty() && !arguments.back().empty())
    {
        const std::vector<LuaToken> &last = arguments.back();
        const bool vararg = last.size() >= 3 && last[last.size() - 1].kind == 'p' && last[last.size() - 1].text == "."
            && last[last.size() - 2].text == "." && last[last.size() - 3].text == ".";
        const bool call = last.back().kind == 'p' && last.back().text == ")";

        if (vararg || call)
        {
            return std::nullopt;
        }
    }

    std::vector<Game::ModLuaValueKind> kinds;

    for (const std::vector<LuaToken> &argument : arguments)
    {
        Game::ModLuaValueKind kind = Game::ModLuaValueKind::Unknown;
        const bool negative = argument.size() == 2 && argument[0].kind == 'p' && argument[0].text == "-";
        const LuaToken *pOnly = argument.size() == 1 ? &argument[0] : negative ? &argument[1] : nullptr;

        if (pOnly != nullptr && pOnly->kind == '0')
        {
            const std::string &number = pOnly->text;
            const bool hex = number.size() > 1 && (number[1] == 'x' || number[1] == 'X');
            const double value = std::strtod(number.c_str(), nullptr);
            kind = hex || value == std::floor(value) ? Game::ModLuaValueKind::Integer
                                                     : Game::ModLuaValueKind::Number;
        }
        else if (argument.size() == 1 && pOnly->kind == 's')
        {
            kind = Game::ModLuaValueKind::String;
        }
        else if (argument.size() == 1 && pOnly->kind == 'n' && (pOnly->text == "true" || pOnly->text == "false"))
        {
            kind = Game::ModLuaValueKind::Boolean;
        }
        else if (argument.size() == 1 && pOnly->kind == 'n' && pOnly->text == "nil")
        {
            kind = Game::ModLuaValueKind::Nil;
        }
        else if (!argument.empty() && argument.front().kind == 'n' && argument.front().text == "function"
            && argument.back().kind == 'n' && argument.back().text == "end")
        {
            kind = Game::ModLuaValueKind::Function;
        }
        else if (argument.size() >= 2 && argument.front().kind == 'p' && argument.front().text == "{"
            && argument.back().kind == 'p' && argument.back().text == "}")
        {
            // A table constructor as the whole argument (not `{...}[1]` or `{} .. x`).
            int depth = 0;
            bool whole = true;

            for (size_t part = 0; part < argument.size(); ++part)
            {
                const bool open = argument[part].kind == 'p'
                    && (argument[part].text == "{" || argument[part].text == "(" || argument[part].text == "[");
                const bool close = argument[part].kind == 'p'
                    && (argument[part].text == "}" || argument[part].text == ")" || argument[part].text == "]");
                depth += open ? 1 : close ? -1 : 0;
                whole = whole && (depth > 0 || part + 1 == argument.size());
            }

            kind = whole ? Game::ModLuaValueKind::Table : Game::ModLuaValueKind::Unknown;
        }

        kinds.push_back(kind);
    }

    return kinds;
}

// A call of a mod Lua API function in a script.
struct LuaApiCall
{
    int line = 0;
    // Its name and its `(` (or its one string or table) among the script's tokens.
    size_t position = 0;
    size_t open = 0;
    const Game::ModLuaApiEntry *pEntry = nullptr;
    std::vector<std::vector<LuaToken>> arguments;

    // The argument when it is one string literal.
    const std::string *literal(size_t index) const
    {
        return index < arguments.size() && arguments[index].size() == 1 && arguments[index][0].kind == 's'
            ? &arguments[index][0].text : nullptr;
    }
};

// The calls of the mod Lua API's functions whose arguments fit none of the function's call forms (the L item of the
// modder's report): their count, and the kind of each argument that is a literal (a number, a string, true or false,
// nil, a table constructor, a function); any other expression fits every type. The game checks the same with the
// same rule (Game::modLuaApiCallProblem) when the call runs; this finds it before. A call whose last argument may be
// several values (another call, `...`) is left out. As "<path>:<line>: <the game's message>".
// In an actor behaviour's script (`behavior`) the calls are self:<function>, and one the contract lacks is named too.
// `pCalls` receives every call of the API found.
std::vector<std::string> luaCallSignatureProblems(const std::string &path, const std::string &text,
    const std::set<std::string> &declared, bool behavior = false, std::vector<LuaApiCall> *pCalls = nullptr)
{
    std::vector<std::string> problems;
    const std::vector<LuaToken> tokens = lexLua(text);
    const Game::ModLuaApi &api = Game::modLuaApi();
    const auto isSymbol = [&tokens](size_t at, const char *pText)
    {
        return at < tokens.size() && tokens[at].kind == 'p' && tokens[at].text == pText;
    };

    for (size_t index = 0; index + 1 < tokens.size(); ++index)
    {
        const LuaToken &token = tokens[index];

        if (token.kind != 'n' || isLuaKeyword(token.text))
        {
            continue;
        }

        // The name called: `Name` (not a field, not shadowed by the script's own), or `table.Name` of the API.
        const bool member = index > 0 && (isSymbol(index - 1, ".") || isSymbol(index - 1, ":"));
        const bool defined = index > 0 && tokens[index - 1].kind == 'n' && tokens[index - 1].text == "function";
        std::string name = token.text;
        size_t at = index + 1;

        if (member || defined)
        {
            continue;
        }

        if (behavior)
        {
            if (name != "self" || !isSymbol(at, ":") || at + 1 >= tokens.size() || tokens[at + 1].kind != 'n')
            {
                continue;
            }

            name += ":" + tokens[at + 1].text;
            at += 2;

            if (api.find(name) == nullptr)
            {
                problems.push_back(path + ":" + std::to_string(token.line) + ": " + name
                    + " is no function of a mod's actor behaviour (oymap event-functions --mod)");
                continue;
            }
        }
        else if (isSymbol(at, ".") && at + 1 < tokens.size() && tokens[at + 1].kind == 'n')
        {
            name += "." + tokens[at + 1].text;
            at += 2;
        }
        else if (declared.contains(name))
        {
            continue;
        }

        const Game::ModLuaApiEntry *pEntry = api.find(name);

        if (pEntry == nullptr || pEntry->signatures.empty() || at >= tokens.size())
        {
            continue;
        }

        std::vector<std::vector<LuaToken>> arguments;

        if (!luaArguments(tokens, at, arguments))
        {
            continue;
        }

        const std::optional<std::vector<Game::ModLuaValueKind>> kinds = luaArgumentKinds(arguments);

        if (pCalls != nullptr)
        {
            pCalls->push_back({token.line, index, at, pEntry, std::move(arguments)});
        }

        if (!kinds)
        {
            continue;
        }

        if (const std::string problem = Game::modLuaApiCallProblem(*pEntry, *kinds); !problem.empty())
        {
            problems.push_back(path + ":" + std::to_string(token.line) + ": " + problem);
        }
    }

    return problems;
}

// The `function` of a handler given by its plain name: where the script binds the name once, as that function. A name
// bound again (a parameter, a loop's or a local variable, a field of a table) may be something else at the call.
std::optional<size_t> luaNamedFunction(const std::vector<LuaToken> &tokens, const std::string &name)
{
    const auto is = [&tokens](size_t at, char kind, const std::string &value)
    {
        return at < tokens.size() && tokens[at].kind == kind && tokens[at].text == value;
    };
    std::vector<size_t> functions;
    size_t bindings = 0;
    // The names of a list from `at`: `a, b` of a `local`, a `for` or a parameter list.
    const auto countNames = [&](size_t at)
    {
        for (; at < tokens.size() && tokens[at].kind == 'n' && !isLuaKeyword(tokens[at].text); at += 2)
        {
            // `name =` is counted where it is assigned.
            bindings += tokens[at].text == name && !is(at + 1, 'p', "=") ? 1 : 0;

            if (!is(at + 1, 'p', ","))
            {
                break;
            }
        }
    };

    for (size_t at = 0; at < tokens.size(); ++at)
    {
        if (is(at, 'n', "function"))
        {
            if (is(at + 1, 'n', name) && is(at + 2, 'p', "("))
            {
                functions.push_back(at);
                ++bindings;
            }

            size_t open = at + 1;

            while (open < tokens.size() && !is(open, 'p', "("))
            {
                ++open;
            }

            countNames(open + 1);
        }
        else if (is(at, 'n', "for") || (is(at, 'n', "local") && !is(at + 1, 'n', "function")))
        {
            countNames(at + 1);
        }
        else if (is(at, 'n', name) && is(at + 1, 'p', "=") && !is(at + 2, 'p', "="))
        {
            ++bindings;
            const bool field = at > 0 && tokens[at - 1].kind == 'p'
                && std::string("{,;.").find(tokens[at - 1].text) != std::string::npos;

            if (!field && is(at + 2, 'n', "function"))
            {
                functions.push_back(at + 2);
            }
        }
    }

    return bindings == 1 && functions.size() == 1 ? std::optional<size_t>(functions.front()) : std::nullopt;
}

// The calls a handler may never make, which the game refuses only when the handler runs: a gameplay observer's
// (mod.on "damage_applied", ...) and a predicate's (RegisterCanShowTopic, mod.modify). Read in a handler written in the
// call, or named there and defined once in the script. A function inside the handler may be kept for a later event, and
// what a function it calls does shows in play alone: neither is read. As "<path>:<line>: ...", by line.
std::vector<std::string> luaHandlerCallProblems(const std::string &path, const std::string &text,
    const std::vector<LuaApiCall> &calls)
{
    std::set<std::pair<int, std::string>> problems;
    const std::vector<LuaToken> tokens = lexLua(text);
    const auto is = [&tokens](size_t at, char kind, const std::string &value)
    {
        return at < tokens.size() && tokens[at].kind == kind && tokens[at].text == value;
    };

    for (const LuaApiCall &call : calls)
    {
        const std::string *pFirst = call.literal(0);
        const bool observer =
            call.pEntry->name == "mod.on" && pFirst != nullptr && Game::modLuaGameplayObserver(*pFirst);
        const size_t handler = size_t(call.pEntry->handlerArgument);

        if (!(observer || call.pEntry->predicate) || handler == 0 || call.arguments.size() < handler
            || call.arguments[handler - 1].empty())
        {
            continue;
        }

        // Where the handler's `function` stands.
        const std::vector<LuaToken> &argument = call.arguments[handler - 1];
        std::optional<size_t> begin;

        if (argument.front().kind == 'n' && argument.front().text == "function")
        {
            begin = call.open + 1;

            for (size_t index = 0; index + 1 < handler; ++index)
            {
                *begin += call.arguments[index].size() + 1;
            }
        }
        else if (argument.size() == 1 && argument.front().kind == 'n')
        {
            begin = luaNamedFunction(tokens, argument.front().text);
        }

        if (!begin)
        {
            continue;
        }

        const std::string where = observer ? "a gameplay observer (mod.on \"" + *pFirst + "\")"
                                           : "the handler of " + call.pEntry->name + ", which only reads";
        const size_t end = luaFunctionEnd(tokens, *begin);

        for (size_t at = *begin + 1; at < end; ++at)
        {
            if (is(at, 'n', "function"))
            {
                at = luaFunctionEnd(tokens, at) - 1;
                continue;
            }

            const auto inner = std::ranges::find(calls, at, &LuaApiCall::position);
            std::string refused;

            if (inner != calls.end())
            {
                const bool allowed = observer ? Game::modLuaGameplayObserverMayCall(*inner->pEntry)
                                              : Game::modLuaPredicateMayCall(*inner->pEntry);
                refused = allowed ? std::string() : inner->pEntry->name;
            }
            else if (is(at, 'n', "math") && is(at + 1, 'p', ".") && is(at + 3, 'p', "(")
                && (is(at + 2, 'n', "random") || is(at + 2, 'n', "randomseed")))
            {
                refused = "math." + tokens[at + 2].text;
            }

            if (!refused.empty())
            {
                problems.insert({tokens[at].line, refused + " is unavailable in " + where});
            }
        }
    }

    std::vector<std::string> lines;

    for (const auto &[line, problem] : problems)
    {
        lines.push_back(path + ":" + std::to_string(line) + ": " + problem);
    }

    return lines;
}

// What a call names that mod.yml does not have, and what the mod's `api` is too old for: the game finds the first only
// when the handler runs, and a game that has just that `api` lacks the second. As "<path>:<line>: ...".
std::vector<std::string> luaCallManifestProblems(const std::string &path, const std::vector<LuaApiCall> &calls,
    const Game::ContentModManifest &mod, std::vector<std::string> &warnings)
{
    static const std::map<std::string, std::string> AliasDomains = {
        {"mod.item", "items"}, {"mod.qbit", "qbits"}, {"mod.npc", "npcs"}};
    // The payload fields a filter can match (`api.on`); the gameplay observers refuse an unknown one themselves.
    static const std::map<std::string, std::set<std::string>> ObserverFields = {
        {"map_enter", {"map", "cause"}}, {"map_leave", {"map"}},
        {"monster_killed", {"map", "monster", "actor", "group", "byParty"}}, {"dialogue_topic", {"map", "topic"}},
        {"time_of_day", {"map", "hour", "minute"}}};
    std::vector<std::string> problems;
    std::set<std::string> tooNew;
    // A script that asks mod.supports may call a newer function behind it (LUA.md).
    const bool asksSupport = std::ranges::any_of(calls,
        [](const LuaApiCall &call) { return call.pEntry->name == "mod.supports"; });

    for (const LuaApiCall &call : calls)
    {
        const std::string &name = call.pEntry->name;
        const std::string where = path + ":" + std::to_string(call.line) + ": ";
        const std::string *pFirst = call.literal(0);
        const bool newObserver = name == "mod.on" && pFirst != nullptr && Game::modLuaGameplayObserver(*pFirst);
        const std::string used = newObserver ? "mod.on(\"" + *pFirst + "\")" : name;

        // The API version that added it: "1.<minor>".
        const std::string since = newObserver ? "1.1" : call.pEntry->since;
        const uint32_t sinceMinor = uint32_t(std::strtoul(since.c_str() + std::min(since.find('.') + 1, since.size()),
            nullptr, 10));

        if (mod.apiMajor == 1 && mod.apiMinor < sinceMinor && tooNew.insert(used).second)
        {
            const std::string needs = where + used + " needs api: \"" + since + "\" in mod.yml, which says "
                + std::to_string(mod.apiMajor) + "." + std::to_string(mod.apiMinor);

            if (asksSupport)
            {
                warnings.push_back(needs + ": call it only where mod.supports says the game has it");
            }
            else
            {
                problems.push_back(needs);
            }
        }

        const auto aliasDomain = AliasDomains.find(name);
        const std::string *pName = name == "mod.ref" ? call.literal(1) : pFirst;
        const std::string domain = aliasDomain != AliasDomains.end() ? aliasDomain->second
            : name == "mod.ref" && pFirst != nullptr ? *pFirst : std::string();

        // "<mod>:<name>" reads a required mod's, which the game checks.
        if (!domain.empty() && pName != nullptr && pName->find(':') == std::string::npos
            && std::ranges::none_of(mod.aliases, [&domain, pName](const Game::ContentModAlias &alias)
                { return alias.domain == domain && alias.name == *pName; }))
        {
            problems.push_back(where + "mod.yml aliases has no " + domain + " named '" + *pName + "'");
        }

        if (name == "mod.setting" && pFirst != nullptr
            && std::ranges::find(mod.settings, *pFirst, &Game::ContentModSetting::id) == mod.settings.end())
        {
            problems.push_back(where + "mod.yml settings has no '" + *pFirst + "'");
        }

        if (name == "mod.ending" && pFirst != nullptr
            && std::ranges::find(mod.endings, *pFirst, &Game::ContentModEnding::id) == mod.endings.end())
        {
            problems.push_back(where + "mod.yml endings has no '" + *pFirst + "'");
        }

        if ((name != "mod.on" && name != "mod.modify") || pFirst == nullptr || call.arguments.size() < 2)
        {
            continue;
        }

        const auto fields = name == "mod.on" ? ObserverFields.find(*pFirst) : ObserverFields.end();

        // The keys of the filter's table constructor: a name before a single `=` in its outer braces.
        const std::vector<LuaToken> &filter = call.arguments[1];
        int depth = 0;

        for (size_t index = 0; index + 2 < filter.size(); ++index)
        {
            const LuaToken &token = filter[index];
            const auto symbol = [&filter](size_t at, const char *pText)
            {
                return filter[at].kind == 'p' && filter[at].text == pText;
            };
            depth += symbol(index, "{") || symbol(index, "(") ? 1 : symbol(index, "}") || symbol(index, ")") ? -1 : 0;

            if (depth != 1 || token.kind != 'n' || index == 0
                || !(symbol(index - 1, "{") || symbol(index - 1, ",") || symbol(index - 1, ";"))
                || !symbol(index + 1, "=") || symbol(index + 2, "="))
            {
                continue;
            }

            if (fields != ObserverFields.end() && !fields->second.contains(token.text))
            {
                problems.push_back(where + "mod.on: " + *pFirst + " has no field '" + token.text
                    + "', so the handler never runs");
            }

            // The name the game shows for a map matches nothing (ModLuaSandbox's mapFilter).
            if (token.text == "map" && filter[index + 2].kind == 's')
            {
                const std::string map = lowerCopy(filter[index + 2].text);

                if (!map.ends_with(".odm") && !map.ends_with(".blv"))
                {
                    problems.push_back(where + name + ": " + *pFirst + ": map is the map's file name, such as "
                        "out09.odm, not " + filter[index + 2].text + ", so the handler never runs");
                }
            }
        }
    }

    return problems;
}

// The texts of `_ModText(owner, context, text)` and `tr(text)` calls whose arguments are string literals; a call with
// another argument is named in `warnings`, since its text cannot be known without running the script. Also the
// literal texts the mod Lua API shows through the mod's catalogue (its `text` arguments: evt.StatusText, ...) and the
// titles and hints of RegisterEvent and RegisterGlobalEvent, without a context.
void luaTexts(const std::string &file, const std::string &source, std::vector<ModText> &texts,
    std::vector<std::string> &warnings)
{
    const std::vector<LuaToken> tokens = lexLua(source);
    const auto isPunctuation = [&tokens](size_t at, const char *pText)
    {
        return tokens[at].kind == 'p' && tokens[at].text == pText;
    };

    for (size_t index = 0; index < tokens.size(); ++index)
    {
        const LuaToken &name = tokens[index];
        const bool method = index > 0 && (isPunctuation(index - 1, ".") || isPunctuation(index - 1, ":"));
        // evt.StatusText: a name of a table of the API (no deeper path).
        const bool qualified = method && index > 1 && isPunctuation(index - 1, ".") && tokens[index - 2].kind == 'n'
            && (index < 3 || !(isPunctuation(index - 3, ".") || isPunctuation(index - 3, ":")));
        // self:say in an actor behaviour.
        const bool selfCall = method && index > 1 && isPunctuation(index - 1, ":") && tokens[index - 2].kind == 'n'
            && tokens[index - 2].text == "self";
        const std::string callName = qualified ? tokens[index - 2].text + "." + name.text
            : selfCall ? "self:" + name.text : name.text;
        const Game::ModLuaApiEntry *pEntry =
            method && !qualified && !selfCall ? nullptr : Game::modLuaApi().find(callName);
        const bool registers = (!method || qualified) && pEntry != nullptr && pEntry->eventArgument != 0;
        const bool shown = pEntry != nullptr && pEntry->textArgument != 0 && callName != "tr";

        if (name.kind != 'n' || index + 1 >= tokens.size()
            || (((name.text != "_ModText" && name.text != "tr") || method) && !registers && !shown))
        {
            continue;
        }

        std::vector<std::vector<LuaToken>> arguments;

        if (!luaArguments(tokens, index + 1, arguments))
        {
            continue;
        }

        const auto literal = [&arguments](size_t at) -> const LuaToken *
        {
            return at < arguments.size() && arguments[at].size() == 1 && arguments[at][0].kind == 's'
                ? &arguments[at][0] : nullptr;
        };
        const std::string reference = file + ":" + std::to_string(name.line);

        // A text an API call shows, or an event's title and hint: only its literals (a tr() inside is read itself).
        if (registers || shown)
        {
            const std::vector<Game::ModLuaApiParameter> &parameters = pEntry->signatures.front().parameters;

            for (size_t at = 0; at < parameters.size(); ++at)
            {
                if (at + 1 != pEntry->textArgument
                    && !(registers && (parameters[at].name == "title" || parameters[at].name == "hint")))
                {
                    continue;
                }

                if (const LuaToken *pLiteral = literal(at); pLiteral != nullptr && !pLiteral->text.empty())
                {
                    addModText(texts, std::string(), pLiteral->text, reference);
                }
            }

            continue;
        }

        const bool modText = name.text == "_ModText";
        const LuaToken *pContext = modText ? literal(1) : nullptr;
        const LuaToken *pText = literal(modText ? 2 : 0);

        if (pText == nullptr || (modText && pContext == nullptr))
        {
            warnings.push_back(reference + ": " + name.text + " with a text that is no string literal is not in the "
                "template (one literal sentence with {placeholders} can be translated)");
            continue;
        }

        addModText(texts, pContext != nullptr ? pContext->text : std::string(), pText->text, reference);
    }
}

// The Lua files of the mod's actor behaviours; none when its behaviors file does not read (the check says why).
std::vector<std::string> behaviorScriptFiles(const std::filesystem::path &folder, const Game::ContentModManifest &mod)
{
    const Game::ContentModBinding *pBinding = mod.findBinding("behaviors");
    std::vector<std::string> files;
    std::string text;
    std::string error;

    if (pBinding != nullptr && readText(folder / pBinding->path, text))
    {
        const std::optional<Game::ContentModBehaviors> behaviors = Game::parseContentModBehaviors(text, mod, error);

        for (const Game::ContentModBehaviors::Script &script :
             behaviors ? behaviors->scripts : std::vector<Game::ContentModBehaviors::Script>())
        {
            if (std::ranges::find(files, script.path) == files.end())
            {
                files.push_back(script.path);
            }
        }
    }

    return files;
}

// Every text of a content mod to translate, in the order of its files.
void collectModTexts(const std::filesystem::path &folder, const Game::ContentModManifest &mod,
    const ComposedTables &composed, std::vector<ModText> &texts, std::vector<std::string> &warnings)
{
    for (const Game::ContentModSetting &setting : mod.settings)
    {
        addModText(texts, "setting:" + setting.id, setting.name, "mod.yml");
        for (const std::string &choice : setting.choices)
        {
            addModText(texts, "setting:" + setting.id, choice, "mod.yml");
        }
    }
    for (const Game::ContentModEnding &ending : mod.endings)
    {
        addModText(texts, "ending:" + ending.id, ending.headline, "mod.yml");
        addModText(texts, "ending:" + ending.id, ending.text, "mod.yml");
    }
    for (const Game::ContentModTableEntry &entry : mod.tables)
    {
        const auto provenance = composed.provenance.find(entry.table);

        if (provenance == composed.provenance.end())
        {
            continue;
        }

        for (const Game::ContentModFieldOrigin &field : provenance->second.fields)
        {
            if (field.display && field.source.mod == mod.id && field.source.file == entry.path)
            {
                addModText(texts, field.textContext, field.value,
                    field.source.file + ":" + std::to_string(field.source.line));
            }
        }
    }

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        std::string error;
        const std::optional<std::vector<Game::ContentModMapAddition>> additions = map.kind == Game::ContentModMapKindNew
            ? std::nullopt : Game::parseContentModMapAdditions(map.operationsText, error);
        const std::string stem = map.file.substr(0, map.file.find('.'));

        for (const Game::ContentModMapAddition &addition :
             additions.value_or(std::vector<Game::ContentModMapAddition>()))
        {
            addModText(texts, "map_addition:" + stem + "/" + addition.id + ".hint", addition.hint,
                map.operationsPath + ":" + std::to_string(addition.line));
        }
    }

    // The mod's Lua: its scripts and its new maps' own scripts.
    std::vector<std::string> scripts = mod.scripts;

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        for (const std::string &file : map.files)
        {
            if (file.ends_with(".lua"))
            {
                scripts.push_back(file);
            }
        }
    }

    const std::vector<std::string> behaviorScripts = behaviorScriptFiles(folder, mod);
    scripts.insert(scripts.end(), behaviorScripts.begin(), behaviorScripts.end());

    for (const std::string &script : scripts)
    {
        std::string source;

        if (readText(folder / script, source))
        {
            luaTexts(script, source, texts, warnings);
        }
    }
}

// The texts a mod's catalogues translate: its own (collectModTexts), or for a translation add-on those of the mod it
// translates, read from that mod's folder in `modsRoot` (an add-on holds no texts of its own: the game refuses its
// tables, maps and scripts). `composed`: the tables of `required` and the mod. False, with nothing collected, when
// the add-on's target is not among `required`.
bool translatedModTexts(const std::filesystem::path &folder, const Game::ContentModManifest &mod,
    const std::vector<Game::ContentModManifest> &required, const std::filesystem::path &modsRoot,
    const ComposedTables &composed, std::vector<ModText> &texts, std::vector<std::string> &warnings)
{
    if (!mod.isTranslationAddOn())
    {
        collectModTexts(folder, mod, composed, texts, warnings);
        return true;
    }

    const auto target = std::find_if(required.begin(), required.end(),
        [&mod](const Game::ContentModManifest &candidate) { return candidate.id == mod.translationFor; });

    if (target == required.end())
    {
        return false;
    }

    collectModTexts(modsRoot / target->id, *target, composed, texts, warnings);
    return true;
}

std::string poQuoted(const std::string &text)
{
    std::string escaped;

    for (const char character : text)
    {
        switch (character)
        {
        case '\\': escaped += "\\\\"; break;
        case '"': escaped += "\\\""; break;
        case '\t': escaped += "\\t"; break;
        case '\r': escaped += "\\r"; break;
        case '\f': escaped += "\\f"; break;
        case '\n': escaped += "\\n\n"; break;
        default: escaped += character;
        }
    }

    // As tools/l10n.py writes it: one line, or an empty first line and a line per line of the text.
    std::vector<std::string> pieces;
    std::istringstream lines(escaped);
    std::string piece;

    while (std::getline(lines, piece))
    {
        pieces.push_back(piece);
    }

    if (pieces.size() <= 1 && escaped.size() < 70)
    {
        return "\"" + (pieces.empty() ? std::string() : pieces[0]) + "\"";
    }

    std::string quoted = "\"\"";

    for (const std::string &line : pieces)
    {
        quoted += "\n\"" + line + "\"";
    }

    return quoted;
}

void writeStringList(JsonWriter &writer, const char *pKey, const std::vector<std::string> &values)
{
    writer.key(pKey);
    writer.beginArray();

    for (const std::string &value : values)
    {
        writer.value(value);
    }

    writer.endArray();
}

// A composed table file as tab-separated text the game's reader reads back the same (Engine::TextTable): a row the
// composition left as it was keeps its text byte for byte; in a row it changed or added, a cell with a line break or
// a leading quote is quoted.
std::string tableText(const ComposedTables &composed, const std::string &sourcePath)
{
    const std::vector<Game::ContentModRow> &rows = composed.files.at(sourcePath);
    const std::vector<std::optional<size_t>> &origins = composed.origins.at(sourcePath);
    const std::vector<Game::ContentModRow> &originalRows = composed.originalRows.at(sourcePath);
    const std::vector<std::string> &originalTexts = composed.originalTexts.at(sourcePath);
    const std::string &newline = composed.newlines.at(sourcePath);
    const bool rawRowsMatch = originalTexts.size() == originalRows.size();
    std::string text;

    for (size_t rowIndex = 0; rowIndex < rows.size(); ++rowIndex)
    {
        const Game::ContentModRow &row = rows[rowIndex];

        if (!text.empty() && text.back() != '\n')
        {
            text += newline;
        }

        if (rawRowsMatch && rowIndex < origins.size() && origins[rowIndex]
            && originalRows[*origins[rowIndex]] == row)
        {
            text += originalTexts[*origins[rowIndex]];
            continue;
        }

        for (size_t index = 0; index < row.size(); ++index)
        {
            const std::string &cell = row[index];
            text += index == 0 ? "" : "\t";

            if (cell.find('\n') != std::string::npos || cell.starts_with("\""))
            {
                std::string quoted;

                for (const char character : cell)
                {
                    quoted += character == '"' ? std::string("\"\"") : std::string(1, character);
                }

                text += "\"" + quoted + "\"";
            }
            else
            {
                text += cell;
            }
        }

        text += newline;
    }

    return text;
}

// An engine table's rows: the composed ones when a mod touched it, else the asset root's.
std::vector<Game::ContentModRow> engineTableRows(const std::filesystem::path &assetRoot,
    const ComposedTables &composed, const std::string &sourcePath)
{
    if (const auto found = composed.files.find(sourcePath); found != composed.files.end())
    {
        return found->second;
    }

    std::string text;
    const std::optional<Engine::TextTable> parsed =
        readText(assetRoot / sourcePath, text) ? Engine::TextTable::parseTabSeparated(text) : std::nullopt;
    std::vector<Game::ContentModRow> rows;

    for (size_t index = 0; parsed && index < parsed->getRowCount(); ++index)
    {
        rows.push_back(parsed->getRow(index));
    }

    return rows;
}

std::string cellOf(const Game::ContentModRow &row, size_t column)
{
    return column < row.size() ? trimmedCopy(row[column]) : std::string();
}

// The mod under MAW (Game::ContentModMaw.h, as GameDataLoader::applyContentModMaw does it in a game): its MAW files
// checked, and each of its items and new maps with where MAW's data for it comes from (report.maw).
void checkModUnderMaw(const std::filesystem::path &assetRoot, const std::filesystem::path &folder,
    const Game::ContentModManifest &mod, const ComposedTables &composed, ModCheckReport &report)
{
    const std::filesystem::path mawRoot = assetRoot / "engine" / "rulesets" / "maw";
    std::set<uint32_t> bases;
    std::map<std::string, Game::ContentModMawMapLevel> levels;

    try
    {
        for (const auto &entry : YAML::LoadFile((mawRoot / "data" / "items.yml").string())["bases"])
        {
            bases.insert(entry.first.as<uint32_t>());
        }

        const YAML::Node mapLevels = YAML::LoadFile((mawRoot / "data" / "map_levels.yml").string());

        for (const auto &entry : mapLevels["bands"])
        {
            levels[lowerCopy(entry.first.as<std::string>())].band = {entry.second[0].as<double>(),
                entry.second[1].as<double>(), entry.second[2].as<double>()};
        }

        for (const auto &entry : mapLevels["madness"]["levels"])
        {
            levels[lowerCopy(entry.first.as<std::string>())].madnessLevel = entry.second.as<int>();
        }

        std::error_code error;

        for (const auto &world : std::filesystem::directory_iterator(mawRoot / "worlds", error))
        {
            if (!std::filesystem::exists(world.path() / "balance.yml"))
            {
                continue;
            }

            for (const auto &entry : YAML::LoadFile((world.path() / "balance.yml").string())["maps"])
            {
                if (entry.second["band"])
                {
                    Game::ContentModMawMapLevel &level = levels[lowerCopy(entry.first.as<std::string>())];
                    level.band = {entry.second["band"][0].as<double>(), entry.second["band"][1].as<double>(),
                        entry.second["band"][2].as<double>()};
                    level.madnessLevel = entry.second["madness_level"].as<int>(0);
                }
            }
        }
    }
    catch (const std::exception &exception)
    {
        report.warnings.push_back("MAW: its data could not be read from the asset root, so the mod was not checked "
            "under MAW: " + std::string(exception.what()));
        return;
    }

    // Its items: the mod's own rows of items.txt and their item_effects.
    const std::vector<Game::ContentModRow> itemRows =
        engineTableRows(assetRoot, composed, "engine/data_tables/items.txt");
    std::set<uint32_t> ownItems;
    const auto itemsProvenance = composed.provenance.find("items");
    const Game::ContentModTableDescriptor *pItems = Game::findContentModTable("items");
    std::vector<Game::ContentModMawItem> peers;
    std::map<uint32_t, Game::ContentModMawItem> items;

    for (const Game::ContentModRow &row : itemRows)
    {
        const Game::ContentModMawItem item = Game::contentModMawItemFromRow(row);
        const std::string package = lowerCopy(cellOf(row, 17));
        const std::optional<Game::ContentModRowIdentity> identity =
            pItems != nullptr ? pItems->identify(row) : std::nullopt;
        const Game::ContentModRecordOrigin *pOrigin = identity && itemsProvenance != composed.provenance.end()
            ? itemsProvenance->second.findRecord(identity->key) : nullptr;

        if (item.itemId != 0 && pOrigin != nullptr && pOrigin->source.mod == mod.id)
        {
            ownItems.insert(item.itemId);
        }

        if (item.itemId != 0 && ownItems.contains(item.itemId))
        {
            items[item.itemId] = item;
        }
        else if (item.itemId != 0 && bases.contains(item.itemId) && (package.empty() || package == "engine"))
        {
            peers.push_back(item);
        }
    }

    std::map<uint32_t, std::vector<Game::ContentModMawBonus>> bonuses;

    if (const auto effects = composed.own.find("item_effects"); effects != composed.own.end())
    {
        for (const Game::ContentModRow &row : effects->second)
        {
            bonuses[uint32_t(std::strtoul(cellOf(row, 0).c_str(), nullptr, 10))] =
                Game::contentModMawBonusesFromEffectRow(row);
        }
    }

    // Its own monsters (monster_stats records), which a maw_balance file may name.
    std::set<uint32_t> ownMonsters;

    if (const auto stats = composed.provenance.find("monster_stats"); stats != composed.provenance.end())
    {
        for (const Game::ContentModRecordOrigin &record : stats->second.records)
        {
            const std::optional<uint32_t> number = Game::contentModMonsterNumber(record.key);

            if (number && record.source.mod == mod.id)
            {
                ownMonsters.insert(*number);
            }
        }
    }

    // Its own MAW files.
    std::set<uint32_t> explicitItems;
    std::set<std::string> explicitMaps;

    for (const char *pKind : {"maw_items", "maw_balance"})
    {
        const Game::ContentModBinding *pBinding = mod.findBinding(pKind);
        std::string text;

        if (pBinding == nullptr)
        {
            continue;
        }

        if (!readText(folder / pBinding->path, text))
        {
            report.problems.push_back(pBinding->path + ": the " + std::string(pKind) + " file could not be read");
            continue;
        }

        std::vector<uint32_t> ids;
        std::vector<std::string> maps;
        const std::vector<std::string> problems = std::string(pKind) == "maw_items"
            ? Game::contentModMawItemProblems(pBinding->path, text, ownItems, ids)
            : Game::contentModMawBalanceProblems(mod, pBinding->path, text, ownMonsters, maps);
        report.problems.insert(report.problems.end(), problems.begin(), problems.end());
        explicitItems.insert(ids.begin(), ids.end());
        explicitMaps.insert(maps.begin(), maps.end());

        for (const std::string &map : maps)
        {
            try
            {
                const YAML::Node entry = YAML::Load(text)["maps"][map];

                if (entry && entry["band"])
                {
                    levels[map].band = {entry["band"][0].as<double>(), entry["band"][1].as<double>(),
                        entry["band"][2].as<double>()};
                    levels[map].madnessLevel = entry["madness_level"].as<int>(0);
                }
                else
                {
                    report.problems.push_back(pBinding->path + ": map " + map + " needs its band ([low, mid, high])");
                }
            }
            catch (const std::exception &exception)
            {
                report.problems.push_back(pBinding->path + ": map " + map + ": " + exception.what());
            }
        }
    }

    for (const auto &[itemId, item] : items)
    {
        Game::ContentModMawItemDerivation derivation;
        derivation.origin = Game::ContentModMawItemOrigin::Explicit;

        if (!explicitItems.contains(itemId))
        {
            derivation = Game::deriveContentModMawItem(item, bonuses[itemId], peers);
        }

        std::string borrowedName;

        for (const Game::ContentModMawItem &peer : peers)
        {
            borrowedName = peer.itemId == derivation.borrowedItemId ? peer.name : borrowedName;
        }

        if (!derivation.problem.empty())
        {
            report.problems.push_back("under MAW: " + derivation.problem);
        }

        report.maw.push_back("item " + std::to_string(itemId) + " " + item.name + ": "
            + Game::contentModMawItemText(derivation, borrowedName));
    }

    // Its new maps: the ways in (its map additions, its maps' scripts, the boats and stables that go there).
    std::vector<Game::ContentModMawArrival> arrivals;

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        std::string error;
        const std::optional<std::vector<Game::ContentModMapAddition>> additions = map.kind == Game::ContentModMapKindNew
            ? std::nullopt : Game::parseContentModMapAdditions(map.operationsText, error);

        for (size_t index = 0; additions && index < additions->size(); ++index)
        {
            if ((*additions)[index].travel)
            {
                arrivals.push_back({map.file, (*additions)[index].travel->map});
            }
        }

        std::string script;

        if (map.kind == Game::ContentModMapKindNew
            && readText(folder / Game::contentModMapFilePath(map.file.substr(0, map.file.rfind('.')) + ".lua"), script))
        {
            for (const std::string &to : Game::contentModScriptMapMoves(script))
            {
                arrivals.push_back({map.file, to});
            }
        }
    }

    // A route: house_rules' Boats or Stables row N, of the houses of that type numbered N, to transport locations.
    std::map<uint32_t, std::string> mapFiles;
    std::map<uint32_t, std::string> locationMaps;

    for (const Game::ContentModRow &row : engineTableRows(assetRoot, composed, "engine/data_tables/map_stats.txt"))
    {
        mapFiles[uint32_t(std::strtoul(cellOf(row, 0).c_str(), nullptr, 10))] = lowerCopy(cellOf(row, 2));
    }

    // Its `scripts:` (modder report item 13), as GameDataLoader::applyContentModMaw reads them: a script bound to a
    // map leads from that map; a global one (an NPC's topic that sends the party to a new map) from the map of each
    // house where an NPC that offers one of the mod's own topics (its idRanges npc_topics) stands.
    {
        std::optional<std::set<std::string>> topicMaps;
        const auto mapsOfTopics = [&]() -> const std::set<std::string> &
        {
            if (topicMaps)
            {
                return *topicMaps;
            }

            topicMaps.emplace();
            const Game::ContentModIdRange *pTopics = mod.findIdRange("npc_topics");
            std::map<uint32_t, uint32_t> houseMaps;

            for (const Game::ContentModRow &house :
                engineTableRows(assetRoot, composed, "engine/data_tables/house_data.txt"))
            {
                houseMaps[uint32_t(std::strtoul(cellOf(house, 0).c_str(), nullptr, 10))] =
                    uint32_t(std::strtoul(cellOf(house, 3).c_str(), nullptr, 10));
            }

            for (const Game::ContentModRow &npc : engineTableRows(assetRoot, composed, "engine/data_tables/npc.txt"))
            {
                const uint32_t house = uint32_t(std::strtoul(cellOf(npc, 6).c_str(), nullptr, 10));
                bool offers = false;

                for (size_t column = 10; column <= 15 && pTopics != nullptr; ++column)
                {
                    const uint32_t topic = uint32_t(std::strtoul(cellOf(npc, column).c_str(), nullptr, 10));
                    offers = offers || (topic >= pTopics->begin && topic <= pTopics->end);
                }

                const auto houseMap = houseMaps.find(house);
                const auto mapFile = houseMap != houseMaps.end() ? mapFiles.find(houseMap->second) : mapFiles.end();

                if (offers && house != 0 && mapFile != mapFiles.end())
                {
                    topicMaps->insert(mapFile->second);
                }
            }

            return *topicMaps;
        };

        for (size_t index = 0; index < mod.scripts.size(); ++index)
        {
            std::string script;

            if (!readText(folder / mod.scripts[index], script))
            {
                continue;
            }

            const std::vector<std::string> moves = Game::contentModScriptMapMoves(script);
            const std::string boundMap = index < mod.scriptMaps.size() ? mod.scriptMaps[index] : std::string();

            if (moves.empty())
            {
                continue;
            }

            for (const std::string &from : boundMap.empty() ? mapsOfTopics() : std::set<std::string>{boundMap})
            {
                for (const std::string &to : moves)
                {
                    arrivals.push_back({from, to});
                }
            }
        }
    }

    for (const Game::ContentModRow &row :
        engineTableRows(assetRoot, composed, "engine/data_tables/transport_locations.txt"))
    {
        locationMaps[uint32_t(std::strtoul(cellOf(row, 0).c_str(), nullptr, 10))] = lowerCopy(cellOf(row, 1));
    }

    const std::vector<Game::ContentModRow> houses =
        engineTableRows(assetRoot, composed, "engine/data_tables/house_data.txt");
    std::string section;

    for (const Game::ContentModRow &row : engineTableRows(assetRoot, composed, "engine/data_tables/house_rules.txt"))
    {
        const std::string first = cellOf(row, 0);

        if (!first.empty() && first.find_first_not_of("0123456789") != std::string::npos)
        {
            section = first;
            continue;
        }

        if ((section != "Boats" && section != "Stables") || first.empty())
        {
            continue;
        }

        for (size_t column = 1; column < row.size(); ++column)
        {
            const auto location = locationMaps.find(uint32_t(std::strtoul(cellOf(row, column).c_str(), nullptr, 10)));

            for (const Game::ContentModRow &house : houses)
            {
                if (location != locationMaps.end() && cellOf(house, 2) == section && cellOf(house, 1) == first
                    && mapFiles.contains(uint32_t(std::strtoul(cellOf(house, 3).c_str(), nullptr, 10))))
                {
                    arrivals.push_back(
                        {mapFiles[uint32_t(std::strtoul(cellOf(house, 3).c_str(), nullptr, 10))], location->second});
                }
            }
        }
    }

    const auto listed = [&levels](const std::string &map) -> std::optional<Game::ContentModMawMapLevel>
    {
        const auto found = levels.find(lowerCopy(map));
        return found != levels.end() ? std::optional(found->second) : std::nullopt;
    };

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        if (map.kind != Game::ContentModMapKindNew)
        {
            continue;
        }

        if (explicitMaps.contains(map.file))
        {
            report.maw.push_back("map " + map.file + ": MAW: explicit");
            continue;
        }

        std::vector<std::string> unlisted;

        for (const Game::ContentModMapEntry &other : mod.maps)
        {
            if (other.kind == Game::ContentModMapKindNew && !explicitMaps.contains(other.file))
            {
                unlisted.push_back(other.file);
            }
        }

        std::string starter;

        try
        {
            starter = YAML::LoadFile((assetRoot / "worlds" / map.world / "world.yml").string())["start"]["map"]
                          .as<std::string>("");
        }
        catch (const std::exception &)
        {
        }

        for (const Game::ContentModMawMapDerivation &derived :
            Game::deriveContentModMawMaps(unlisted, listed, arrivals, starter))
        {
            if (derived.map != map.file)
            {
                continue;
            }

            report.maw.push_back("map " + map.file + ": " + Game::contentModMawMapText(derived));

            if (derived.from.empty())
            {
                // The mod's own balance file (its maw_balance binding), never the ruleset's file in the game.
                const Game::ContentModBinding *pBalance = mod.findBinding("maw_balance");
                report.warnings.push_back("under MAW, " + map.file + " has no way in from a map MAW levels (a map "
                    "addition's entrance, a boat or stable route, or a MoveToMap in the mod's Lua, its scripts' NPC "
                    "topics included): it takes the band of the start map, " + derived.starterMap + ". Give it a band "
                    + (pBalance != nullptr
                        ? "under `maps:` in the mod's " + pBalance->path + " (its maw_balance binding)"
                        : std::string("in a MAW balance file of the mod's own: add rulesets/maw/balance.yml with "
                            "`maps: {") + map.file + ": {band: [low, mid, high]}}` and bind it in mod.yml with `- "
                            "{kind: maw_balance, file: rulesets/maw/balance.yml}` (docs/modding/RULESETS_MAW.md)"));
            }
        }
    }
}

std::optional<std::array<uint32_t, 2>> pngSize(const std::string &bytes);

// What the cook check compares of a cooked texture's header (engine/render/CookedTexture.cpp: fifteen little-endian
// u64 fields).
struct CookedTextureFields
{
    uint64_t codec = 0;
    uint64_t semantic = 0;
    uint64_t alphaCutoff = 0;
    uint64_t width = 0;
    uint64_t height = 0;
    uint64_t levels = 0;
    uint64_t sourceHash = 0;
};

std::optional<CookedTextureFields> readCookedTextureFields(const std::filesystem::path &path)
{
    std::ifstream stream(path, std::ios::binary);
    std::array<uint64_t, 15> fields = {};

    if (!stream.read(reinterpret_cast<char *>(fields.data()), sizeof(fields))
        || fields[0] != Engine::CookedTextureMagic || fields[1] != Engine::CookedTextureVersion)
    {
        return std::nullopt;
    }

    if (path.parent_path().filename() == "textures_x4" || path.parent_path().filename() == "textures_x2")
    {
        stream.seekg(0, std::ios::end);
        if (!fields[11] || !stream || uint64_t(stream.tellg()) - sizeof(fields) != fields[11])
        {
            return std::nullopt;
        }
    }
    return CookedTextureFields{fields[2], fields[3], fields[4], fields[5], fields[6], fields[7], fields[8]};
}

// Codec ids (engine/render/TextureBlockCodec.h) of each profile: desktop BC7, BC4, BC5, BC1; Android ETC2 RGBA, EAC
// R, EAC RG, ETC2 RGB, ASTC 4x4.
bool isDesktopCodec(uint64_t codec)
{
    return codec == 1 || codec == 2 || codec == 3 || codec == 7;
}

bool isAndroidCodec(uint64_t codec)
{
    return codec == 4 || codec == 5 || codec == 6 || codec == 8 || codec == 9;
}

// Every .oytex below `root`, by its lower case path relative to it.
std::map<std::string, std::filesystem::path> cookedTexturesBelow(const std::filesystem::path &root)
{
    std::map<std::string, std::filesystem::path> files;
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(root, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_regular_file() && lowerCopy(entry->path().extension().generic_string()) == ".oytex")
        {
            files[lowerCopy(entry->path().lexically_relative(root).generic_string())] = entry->path();
        }
    }

    return files;
}

// tools/cook_mod.py's (and tools/cook_ui_textures.py's) face set rule: <prefix>01.png ... <prefix>NN.png, at least
// FaceSetMinimumFrames frames of one size numbered from 01. By set name (the prefix without a trailing '-'), the frame
// files in order.
constexpr size_t FaceSetMinimumFrames = 40;

std::map<std::string, std::vector<std::filesystem::path>> portraitFaceSets(const std::filesystem::path &icons)
{
    std::map<std::string, std::map<int, std::filesystem::path>> groups;
    std::error_code error;

    for (std::filesystem::directory_iterator entry(icons, error), end; !error && entry != end; entry.increment(error))
    {
        const std::string stem = lowerCopy(entry->path().stem().generic_string());
        const size_t length = stem.size();

        if (!entry->is_regular_file() || lowerCopy(entry->path().extension().generic_string()) != ".png"
            || length < 3 || !std::isdigit(static_cast<unsigned char>(stem[length - 1]))
            || !std::isdigit(static_cast<unsigned char>(stem[length - 2]))
            || std::isdigit(static_cast<unsigned char>(stem[length - 3])))
        {
            continue;
        }

        groups[stem.substr(0, length - 2)][std::stoi(stem.substr(length - 2))] = entry->path();
    }

    std::map<std::string, std::vector<std::filesystem::path>> sets;

    for (const auto &[prefix, frames] : groups)
    {
        if (frames.size() < FaceSetMinimumFrames || frames.begin()->first != 1
            || frames.rbegin()->first != static_cast<int>(frames.size()))
        {
            continue;
        }

        std::vector<std::filesystem::path> ordered;
        std::set<std::array<uint32_t, 2>> sizes;

        for (const auto &[number, path] : frames)
        {
            std::string bytes;
            const std::optional<std::array<uint32_t, 2>> size = readBytes(path, bytes) ? pngSize(bytes)
                                                                                         : std::nullopt;
            sizes.insert(size.value_or(std::array<uint32_t, 2>{0, 0}));
            ordered.push_back(path);
        }

        if (sizes.size() == 1 && (*sizes.begin())[0] != 0)
        {
            std::string set = prefix;

            if (set.ends_with('-'))
            {
                set.pop_back();
            }

            sets[set] = ordered;
        }
    }

    return sets;
}

// The cook check (tools/cook_mod.py; docs/modding/TEXTURES_AND_PROPS.md "Cooking"). Refused: a cooked texture in
// assets/ without its Android counterpart in cooked/android/assets/ or the other way round (a half cook: Android
// samples no BC texture, desktop no ETC2 or ASTC one), a pair cooked from different sources or for different uses, a
// texture in the other profile's place, a cooked GLB's missing texture, a face atlas without its manifest or older
// than its frames (stale). Noted, never refused: a GLB with PNG textures and a portrait
// set without its atlas, with what they cost. Nothing is noted for single icons, paperdoll layers, terrain images or
// listing pictures, which the game's own packs keep as PNG too.
void checkModCook(const std::filesystem::path &folder, ModCheckReport &report)
{
    const std::filesystem::path assets = folder / Game::ContentModAssetFolder;
    const std::filesystem::path android = folder / std::string(Engine::ModAndroidOverlayFolder)
        / Game::ContentModAssetFolder;
    const std::string overlay = std::string(Engine::ModAndroidOverlayFolder) + "/assets/";
    const std::string cookCommand = "tools/cook_mod.py " + folder.generic_string();
    const std::map<std::string, std::filesystem::path> desktopFiles = cookedTexturesBelow(assets);
    const std::map<std::string, std::filesystem::path> androidFiles = cookedTexturesBelow(android);
    std::map<std::string, CookedTextureFields> desktopFields;
    std::map<std::string, CookedTextureFields> androidFields;

    for (const auto &[profile, files, fields, where] :
         {std::tuple{"desktop", &desktopFiles, &desktopFields, std::string("assets/")},
             std::tuple{"android", &androidFiles, &androidFields, overlay}})
    {
        const bool desktop = std::string(profile) == "desktop";

        for (const auto &[key, path] : *files)
        {
            const std::optional<CookedTextureFields> header = readCookedTextureFields(path);
            const std::string name = where + key;

            if (!header)
            {
                report.problems.push_back(name + ": not a cooked texture of version "
                    + std::to_string(Engine::CookedTextureVersion) + " (cook it again: " + cookCommand + ")");
            }
            else if (desktop ? !isDesktopCodec(header->codec) : !isAndroidCodec(header->codec))
            {
                report.problems.push_back(name + ": cooked for the " + (desktop ? "Android" : "desktop")
                    + " profile, in the " + profile + " profile's place");
            }
            else
            {
                (*fields)[key] = *header;
            }
        }
    }

    std::set<std::string> mobileKeys;
    for (const auto &[key, path] : desktopFiles)
    {
        const std::string mobileKey = Engine::modMobileTexturePath(key);
        mobileKeys.insert(mobileKey);
        const auto counterpart = androidFields.find(mobileKey);

        if (!androidFiles.contains(mobileKey))
        {
            report.problems.push_back("assets/" + key + ": no Android counterpart in " + overlay
                + " (a half cook: Android samples no desktop BC texture; cook both profiles: " + cookCommand + ")");
        }
        else if (desktopFields.contains(key) && counterpart != androidFields.end())
        {
            const CookedTextureFields &first = desktopFields[key];
            const CookedTextureFields &second = counterpart->second;

            if (key.starts_with("textures_x4/") && (first.codec != 1 || second.codec != 9 || first.semantic != 1
                || first.width < 8 || first.height < 8 || first.width > 8192 || first.height > 8192
                || !std::has_single_bit(first.width) || !std::has_single_bit(first.height)
                || first.width / 2 != second.width || first.height / 2 != second.height
                || first.levels != uint64_t(std::bit_width(std::max(first.width, first.height)))
                || first.levels - 1 != second.levels))
            {
                report.problems.push_back("assets/" + key + ": expected x4 BC7 and half-size x2 ASTC with full "
                    "mip chains (cook again: " + cookCommand + ")");
            }

            if (first.sourceHash != second.sourceHash || first.semantic != second.semantic
                || first.alphaCutoff != second.alphaCutoff || (first.levels > 1) != (second.levels > 1))
            {
                report.problems.push_back("assets/" + key + ": its Android counterpart was cooked from another source "
                    "or for another use (a stale cook: " + cookCommand + ")");
            }
        }
    }

    for (const auto &[key, path] : androidFiles)
    {
        if (!mobileKeys.contains(key))
        {
            report.problems.push_back(overlay + key + ": no desktop counterpart in assets/ (a half cook; cook both "
                "profiles: " + cookCommand + ")");
        }
    }

    // Models: a cooked GLB's textures are present; PNG textures in a GLB are noted.
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(assets, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (!entry->is_regular_file() || lowerCopy(entry->path().extension().generic_string()) != ".glb")
        {
            continue;
        }

        const std::string name = entry->path().lexically_relative(folder).generic_string();
        std::string bytes;
        cgltf_options options = {};
        cgltf_data *pData = nullptr;

        if (!readBytes(entry->path(), bytes)
            || cgltf_parse(&options, bytes.data(), bytes.size(), &pData) != cgltf_result_success)
        {
            report.problems.push_back(name + ": not a glTF binary the game reads");
            continue;
        }

        const std::unique_ptr<cgltf_data, void (*)(cgltf_data *)> data(pData, cgltf_free);
        size_t embedded = 0;
        double texels = 0.0;

        for (cgltf_size index = 0; index < data->images_count; ++index)
        {
            const cgltf_image &image = data->images[index];

            if (image.buffer_view != nullptr)
            {
                const cgltf_buffer_view &view = *image.buffer_view;
                ++embedded;

                if (view.buffer == &data->buffers[0] && view.buffer->uri == nullptr && data->bin != nullptr
                    && view.offset + view.size <= data->bin_size)
                {
                    const char *pImage = static_cast<const char *>(data->bin) + view.offset;
                    const std::optional<std::array<uint32_t, 2>> size =
                        pngSize(std::string(pImage, std::min<size_t>(view.size, 64)));
                    texels += size ? double((*size)[0]) * (*size)[1] : 0.0;
                }
            }
            else if (image.uri != nullptr)
            {
                const std::string uri = image.uri;
                const std::filesystem::path texture = entry->path().parent_path() / uri;
                const std::string key =
                    lowerCopy(texture.lexically_relative(assets).lexically_normal().generic_string());

                if (uri.find(':') != std::string::npos || !desktopFiles.contains(key))
                {
                    report.problems.push_back(name + ": its texture " + uri + " is missing (cook it again)");
                }
            }
        }

        if (embedded != 0)
        {
            const auto mebibytes = [](double bytes)
            {
                std::ostringstream text;
                text.setf(std::ios::fixed);
                text.precision(1);
                text << bytes / (1024.0 * 1024.0);
                return text.str();
            };
            report.notes.push_back(name + ": " + std::to_string(embedded)
                + (embedded == 1 ? " PNG texture in the GLB (" : " PNG textures in the GLB (")
                + mebibytes(double(bytes.size())) + " MiB), about " + mebibytes(texels * 4.0 * 4.0 / 3.0)
                + " MiB of GPU memory as RGBA8 with mips, a quarter to an eighth of that cooked; cook it: "
                "tools/install_model.py --mod " + folder.generic_string()
                + " <source.glb> (docs/modding/TEXTURES_AND_PROPS.md \"Cooking\")");
        }
    }

    // Portrait face sets: atlased and current, or noted.
    const std::filesystem::path icons = assets / "icons_x2";

    for (const auto &[set, frames] : portraitFaceSets(icons))
    {
        const std::string atlas = "icons_x2/faces_" + set + ".oytex";
        std::string manifestText;

        if (!desktopFiles.contains(atlas) || !readText(icons / ("faces_" + set + ".yml"), manifestText))
        {
            std::string bytes;
            const std::optional<std::array<uint32_t, 2>> size = readBytes(frames.front(), bytes) ? pngSize(bytes)
                                                                                                  : std::nullopt;
            const uint32_t width = size ? (*size)[0] : 0;
            const uint32_t height = size ? (*size)[1] : 0;
            report.notes.push_back(frames.front().lexically_relative(folder).generic_string() + " ...: "
                + std::to_string(frames.size()) + " portrait frames of " + std::to_string(width) + "x"
                + std::to_string(height) + " without a face atlas (each loads as its own RGBA8 texture, "
                + std::to_string(width * height * 4 / 1024) + " KiB); cook them: " + cookCommand);
            continue;
        }

        std::vector<std::string> names;
        std::string combined;

        for (const std::filesystem::path &frame : frames)
        {
            std::string bytes;
            readBytes(frame, bytes);
            names.push_back(lowerCopy(frame.stem().generic_string()));
            combined += Engine::sha256Hex(bytes.data(), bytes.size());
        }

        const uint64_t source = std::stoull(Engine::sha256Hex(combined.data(), combined.size()).substr(0, 16),
            nullptr, 16);
        const auto header = desktopFields.find(atlas);

        if (Game::contentModFaceAtlasFrames(manifestText) != names
            || (header != desktopFields.end() && header->second.sourceHash != source))
        {
            report.problems.push_back("assets/" + atlas + ": older than its frames (a stale cook: " + cookCommand
                + ")");
        }
    }

    // A PNG omitted from the ZIP and save fingerprint must match its cook. Releases have no source PNG.
    {
        std::map<std::string, std::string> files;

        for (std::filesystem::recursive_directory_iterator entry(folder, error), end; !error && entry != end;
             entry.increment(error))
        {
            if (entry->is_regular_file())
            {
                const std::string file = entry->path().lexically_relative(folder).generic_string();
                files[Game::contentModPathKey(file)] = file;
            }
        }

        error.clear();
        std::vector<std::string> paths;

        for (const auto &[key, file] : files)
        {
            paths.push_back(file);
            if ((!key.ends_with(".png") && !key.ends_with(".oytex"))
                || (!key.starts_with("assets/bitmaps/") && !key.starts_with("assets/textures/")
                    && !key.starts_with("assets/textures_x1/") && !key.starts_with("assets/textures_x2/")
                    && !key.starts_with("assets/textures_x4/")))
            {
                continue;
            }
            if (!Game::isContentModSurface(key) || key != file)
            {
                report.problems.push_back(file + ": put lower-case PNG masters directly in assets/textures_x4/");
            }
            else if (key.ends_with(".png") && !files.contains(key.substr(0, key.size() - 4) + ".oytex"))
            {
                report.problems.push_back(file + ": missing surface cook (run " + cookCommand + ")");
            }
        }

        const auto readFolderText = [&folder](const std::string &file)
        {
            std::string text;
            return readText(folder / file, text) ? text : std::string();
        };

        for (const std::string &key :
            Game::contentModCookedSourcesLeftOut(readFolderText("mod.yml"), paths, readFolderText))
        {
            const auto file = files.find(key);
            std::string bytes;

            if (file == files.end() || !readBytes(folder / file->second, bytes))
            {
                continue;
            }

            const std::string combined = Engine::sha256Hex(bytes.data(), bytes.size());
            // Surface jobs hash the PNG directly. UI jobs hash a list of frame digests, even for one page.
            const std::string hash = key.starts_with("assets/textures_x4/") ? combined
                : Engine::sha256Hex(combined.data(), combined.size());
            const uint64_t source = std::stoull(hash.substr(0, 16), nullptr, 16);
            const std::string page = key.substr(7, key.size() - 11) + ".oytex";
            const auto header = desktopFields.find(page);

            if (header != desktopFields.end() && header->second.sourceHash != source)
            {
                report.problems.push_back("assets/" + page + ": older than its picture " + file->second
                    + ", which oymap mod zip leaves out (a stale cook: " + cookCommand + ")");
            }
        }
    }

    // A face atlas manifest needs its atlas (the HUD reads both).
    for (std::filesystem::directory_iterator entry(icons, error), end; !error && entry != end; entry.increment(error))
    {
        const std::string file = lowerCopy(entry->path().filename().generic_string());

        if (file.starts_with("faces_") && file.ends_with(".yml")
            && !desktopFiles.contains("icons_x2/" + file.substr(0, file.size() - 4) + ".oytex"))
        {
            report.problems.push_back("assets/icons_x2/" + file + ": its atlas "
                + file.substr(0, file.size() - 4) + ".oytex is missing (cook it: " + cookCommand + ")");
        }
    }
}

// The models of its monsters (mod.yml bindings, actor_models) by the rules the game refuses the mod or fails the map
// by (ActorModelManifest::load and checkBindingFiles, ActorModelBindingCheck.h).
void checkModActorModels(const ModCheckRequest &request, const std::filesystem::path &folder,
    const Game::ContentModManifest &mod, const ComposedTables &composed, ModCheckReport &report)
{
    const Game::ContentModBinding *pBinding = mod.findBinding("actor_models");
    std::string text;

    // A file that is not there is the game's check, as the other bindings' are.
    if (pBinding == nullptr || !readBytes(folder / pBinding->path, text))
    {
        return;
    }

    // Its own monsters: each descriptor's internal name in lower case, as the monster table looks it up.
    std::set<std::string> ownNumbers;
    std::set<std::string> ownDescriptors;

    if (const auto origins = composed.provenance.find("monster_descriptors"); origins != composed.provenance.end())
    {
        for (const Game::ContentModRecordOrigin &origin : origins->second.records)
        {
            const std::optional<uint32_t> number = Game::contentModMonsterNumber(origin.key);

            if (number && origin.source.mod == mod.id)
            {
                ownNumbers.insert(std::to_string(*number));
            }
        }
    }

    for (const Game::ContentModRow &row :
        engineTableRows(request.assetRoot, composed, "engine/data_tables/monster_descriptors.txt"))
    {
        if (ownNumbers.contains(cellOf(row, 0)))
        {
            ownDescriptors.insert(lowerCopy(cellOf(row, Game::ContentModMonsterInternalNameColumn)));
        }
    }

    // What each picture's monster does (MonsterTable::findStatsByPictureName).
    std::map<std::string, Game::ActorModelMonster> monsters;

    for (const Game::ContentModRow &row :
        engineTableRows(request.assetRoot, composed, "engine/data_tables/monster_data.txt"))
    {
        if (const std::string picture = lowerCopy(cellOf(row, 2)); ownDescriptors.contains(picture))
        {
            monsters[picture] = Game::actorModelMonsterOfRow(row);
        }
    }

    // The file at a path below a folder in any letter case, as the game's file system finds it.
    const auto fileIgnoringCase = [](std::filesystem::path base, const std::string &path)
    {
        for (const std::filesystem::path &part : std::filesystem::path(path))
        {
            std::filesystem::path found = base / part;
            std::error_code ignored;

            if (!std::filesystem::exists(found, ignored))
            {
                for (const std::filesystem::directory_entry &entry : std::filesystem::directory_iterator(base, ignored))
                {
                    if (lowerCopy(entry.path().filename().string()) == lowerCopy(part.string()))
                    {
                        found = entry.path();
                        break;
                    }
                }
            }

            base = found;
        }

        return base;
    };

    // A model file's names, read once.
    std::map<std::string, std::optional<Game::ActorModelNames>> models;
    const auto modelNames = [&](const YAML::Node &node, const std::string &what) -> const Game::ActorModelNames *
    {
        const std::string model = node["model"].as<std::string>("");
        std::string error;

        if (model.empty())
        {
            report.problems.push_back(what + "a binding and each attachment need a model");
            return nullptr;
        }

        if (!Game::resolveContentModAssetPath(mod.id, model, error))
        {
            report.problems.push_back(what + error);
            return nullptr;
        }

        const auto [entry, added] = models.try_emplace(model);

        if (added)
        {
            const std::filesystem::path file =
                fileIgnoringCase(model.starts_with("assets/") ? folder : request.assetRoot, model);
            std::string bytes;

            if (!readBytes(file, bytes))
            {
                error = "cannot be read";
            }
            else
            {
                entry->second = Game::readActorModelNames(
                    std::span<const uint8_t>(reinterpret_cast<const uint8_t *>(bytes.data()), bytes.size()), error);
            }

            if (!entry->second)
            {
                report.problems.push_back(what + model + ": " + error);
            }
        }

        if (!entry->second)
        {
            return nullptr;
        }

        const std::string skin = node["skin"].as<std::string>("");

        if (!skin.empty() && std::ranges::find(entry->second->skins, skin) == entry->second->skins.end())
        {
            report.problems.push_back(what + model + ": no skin (material variant) " + skin);
        }

        return &*entry->second;
    };

    try
    {
        const YAML::Node document = YAML::Load(text);

        if (!document.IsMap() || !document["actors"].IsSequence())
        {
            report.problems.push_back(pBinding->path + ": it needs an actors list");
            return;
        }

        if (const std::string problem = Game::actorModelTimingProblem(document); !problem.empty())
        {
            report.problems.push_back(pBinding->path + ": " + problem);
        }

        std::set<std::string> bound;

        for (const YAML::Node &entry : document["actors"])
        {
            const std::string descriptor = entry["descriptor"].as<std::string>("");
            const std::string what = pBinding->path + ": " + descriptor + ": ";

            if (!ownDescriptors.contains(lowerCopy(descriptor)))
            {
                report.problems.push_back(what + "it is not a monster the mod adds (monster_descriptors): a mod binds "
                    "models to its own monsters only");
                continue;
            }

            if (!bound.insert(lowerCopy(descriptor)).second)
            {
                report.problems.push_back(what + "it is bound twice");
            }

            for (const std::string &problem :
                {Game::modActorModelEntryProblem(entry), Game::actorModelTimingProblem(entry)})
            {
                if (!problem.empty())
                {
                    report.problems.push_back(what + problem);
                }
            }

            if (!entry["scale"])
            {
                report.problems.push_back(what + "a binding needs a positive scale");
            }

            const auto monster = monsters.find(lowerCopy(descriptor));

            if (const std::string problem = Game::actorModelRoleProblem(
                    entry, monster != monsters.end() ? monster->second : Game::ActorModelMonster());
                !problem.empty())
            {
                report.problems.push_back(what + problem);
            }

            if (const Game::ActorModelNames *pNames = modelNames(entry, what))
            {
                const std::string problem = Game::actorModelClipProblem(entry, [pNames](const std::string &clip)
                    { return std::ranges::find(pNames->clips, clip) != pNames->clips.end(); });

                if (!problem.empty())
                {
                    report.problems.push_back(what + problem);
                }
            }

            for (const YAML::Node &attachment : entry["attachments"])
            {
                modelNames(attachment, what);
            }
        }
    }
    catch (const YAML::Exception &exception)
    {
        report.problems.push_back(pBinding->path + ": " + exception.what());
    }
}

// Its music tracks, its maps' loading pictures and the sounds its map additions place (docs/modding/AUDIO.md), by
// the game's rules (Game::bindContentModMedia, ContentModMedia.h): a track's number, name and MP3 file, a map's
// music_track that names a mod's track, a picture's map and icon, an ambient sound's name.
void checkModMedia(const ModCheckRequest &request, const std::filesystem::path &folder,
    const Game::ContentModManifest &mod, const std::vector<Game::ContentModManifest> &selected,
    const Game::ContentModSelectionContext &context, ComposedTables &composed, ModCheckReport &report)
{
    std::error_code error;
    const auto exists = [&error](const std::filesystem::path &path)
    {
        return std::filesystem::is_regular_file(path, error);
    };
    // A file of the game in engine/<folder> or worlds/<any>/<folder>.
    const auto gameHas = [&](const std::string &relative)
    {
        if (exists(request.assetRoot / "engine" / relative))
        {
            return true;
        }

        for (std::filesystem::directory_iterator world(request.assetRoot / "worlds", error), end;
             !error && world != end; world.increment(error))
        {
            if (exists(world->path() / relative))
            {
                return true;
            }
        }

        error.clear();
        return false;
    };
    const auto findMod = [&selected](const std::string &id) -> const Game::ContentModManifest *
    {
        const auto found = std::find_if(selected.begin(), selected.end(),
            [&id](const Game::ContentModManifest &candidate) { return candidate.id == id; });
        return found != selected.end() ? &*found : nullptr;
    };

    const auto gameHasId = [&](const std::string &domain, uint32_t id)
    {
        return std::any_of(context.reservations.begin(), context.reservations.end(),
            [&](const Game::ContentIdReservation &range)
            { return range.domain == domain && range.begin <= id && id <= range.end; });
    };
    const auto shipped = shippedMapFiles(request.assetRoot);
    const auto links = Game::contentModLinkProblems(selected, gameHasId,
        [&](const std::string &file)
        {
            return std::any_of(shipped.begin(), shipped.end(), [&](const auto &map) { return map.second == file; });
        },
        [&](const std::string &stem)
        {
            return gameHas("videos/Houses/" + stem + ".ogv") || gameHas("videos/legacy/" + stem + ".ogv")
                || gameHas("videos/Transitions/" + stem + ".ogv");
        });
    report.problems.insert(report.problems.end(), links.begin(), links.end());
    const std::vector<std::string> defeats = Game::contentModDefeatProblems(selected,
        [&](const std::string &file)
        {
            return std::any_of(shipped.begin(), shipped.end(), [&](const auto &map) { return map.second == file; });
        },
        [&](const std::string &stem)
        {
            std::error_code listError;

            for (std::filesystem::directory_iterator world(request.assetRoot / "worlds", listError), end;
                 !listError && world != end; world.increment(listError))
            {
                std::error_code movieError;

                for (std::filesystem::directory_iterator movie(world->path() / "videos" / "Cutscenes", movieError),
                     last; !movieError && movie != last; movie.increment(movieError))
                {
                    if (lowerCopy(movie->path().filename().string()) == stem + ".ogv")
                    {
                        return true;
                    }
                }
            }

            return false;
        });
    report.problems.insert(report.problems.end(), defeats.begin(), defeats.end());

    // Its tracks.
    std::map<uint32_t, std::string> trackOwners;
    std::set<std::string> ownTrackFiles;

    if (composed.own.contains("music") && composed.provenance.contains("music"))
    {
        for (const Game::ContentModMusicTrack &track :
            Game::contentModMusicTracks(composed.own["music"], composed.provenance["music"]))
        {
            trackOwners[track.track] = track.mod;

            if (track.mod != mod.id)
            {
                continue;
            }

            ownTrackFiles.insert(track.name + ".mp3");

            const std::filesystem::path file = folder / Game::contentModMusicFile(track.name);
            std::string bytes;
            const bool fileExists = readBytes(file, bytes);
            const std::string problem = Game::contentModMusicProblem(mod.findIdRange("music"), track, fileExists,
                gameHas("music/" + std::to_string(track.track) + ".mp3"));

            if (!problem.empty())
            {
                report.problems.push_back(track.where + ": " + problem);
            }
            else if (bytes.size() > Engine::ModMusicFileSizeLimit)
            {
                report.problems.push_back(Game::contentModMusicFile(track.name) + " is larger than "
                    + std::to_string(Engine::ModMusicFileSizeLimit / (1024 * 1024)) + " MiB, the most a track may be");
            }
            else if (!Game::contentModMusicLooksLikeMp3(bytes))
            {
                report.problems.push_back(Game::contentModMusicFile(track.name) + " is no MP3 (MPEG audio layer III) "
                    "file: the game plays a mod's tracks as MP3 only");
            }
        }
    }

    // An MP3 in assets/music/ no row names.
    for (std::filesystem::directory_iterator entry(folder / "assets" / "music", error), end; !error && entry != end;
         entry.increment(error))
    {
        if (!ownTrackFiles.contains(lowerCopy(entry->path().filename().string())))
        {
            report.warnings.push_back("assets/music/" + entry->path().filename().string() + " is no track of the "
                "mod's music table: the game never plays it");
        }
    }

    error.clear();

    // The maps that play a mod's track: the mod's own new maps, or the maps of a mod that requires the track's.
    const std::string mapStatsFile = "engine/data_tables/map_stats.txt";

    if (composed.provenance.contains("map_stats") && composed.files.contains(mapStatsFile))
    {
        const Game::ContentModTableProvenance &provenance = composed.provenance["map_stats"];
        const Game::ContentModTableDescriptor descriptor = Game::mapStatsModTable(shippedMapFiles(request.assetRoot));
        const auto musicField = std::find_if(descriptor.fields.begin(), descriptor.fields.end(),
            [](const Game::ContentModField &field) { return field.name == "music_track"; });

        for (const Game::ContentModRow &row : composed.files[mapStatsFile])
        {
            const std::optional<Game::ContentModRowIdentity> identity = descriptor.identify(row);

            if (!identity || musicField == descriptor.fields.end() || row.size() <= musicField->column
                || row.size() <= 2)
            {
                continue;
            }

            uint32_t track = 0;
            const std::string text = trimmedCopy(row[musicField->column]);
            const std::from_chars_result parsed = std::from_chars(text.data(), text.data() + text.size(), track);
            const Game::ContentModRecordOrigin *pRecord = provenance.findRecord(identity->key);
            const std::string fieldOwner = provenance.fieldOwner(identity->key, "music_track");
            const std::string mapOwner = pRecord != nullptr ? pRecord->source.mod : std::string();

            // This mod's rows and its patches only: another mod's are that mod's check.
            if (parsed.ec != std::errc() || track < Game::ContentModMusicFirstTrack
                || (mapOwner != mod.id && fieldOwner != mod.id))
            {
                continue;
            }

            const auto owner = trackOwners.find(track);
            const std::string trackOwner = owner != trackOwners.end() ? owner->second : std::string();
            const Game::ContentModManifest *pMapMod = findMod(mapOwner);
            const bool mayUse = pMapMod != nullptr && (trackOwner == mapOwner || pMapMod->requiresMod(trackOwner));
            const std::string problem = Game::contentModMapMusicProblem(lowerCopy(trimmedCopy(row[2])), mapOwner,
                track, trackOwner, mayUse);

            if (!problem.empty())
            {
                report.problems.push_back(problem);
            }
        }
    }

    // The game's icon lookup is case insensitive, checks both tiers and prefers shipped files.
    std::map<std::string, std::string> iconOwners;
    Game::ContentModSurfaces surfaces;
    std::set<std::string> availableSurfaces;
    const auto shippedSurface = [&](const std::string &stem)
    {
        for (const char *pTier : Game::ContentModSurfaceFolders)
        {
            const std::string base = std::string(pTier).substr(7) + "/" + stem;
            if (gameHas(base + ".png") || gameHas(base + ".oytex") || gameHas(base + ".bmp")
                || gameHas(base + ".pcx"))
            {
                return true;
            }
        }
        return false;
    };
    std::set<std::string> pngIcons;
    for (const Game::ContentModManifest &owner : selected)
    {
        const std::filesystem::path root = owner.id == mod.id ? folder : request.modsRoot / owner.id;
        {
            for (std::filesystem::directory_iterator entry(root / "assets/textures_x4", error), end;
                 !error && entry != end;
                 entry.increment(error))
            {
                const std::string file = entry->path().lexically_relative(root).generic_string();
                const std::string key = Game::contentModPathKey(file);
                if (!entry->is_regular_file() || !Game::isContentModSurface(key))
                {
                    continue;
                }
                std::array<uint8_t, Engine::CookedTextureHeaderBytes> header;
                std::ifstream input(entry->path(), std::ios::binary);
                input.read(reinterpret_cast<char *>(header.data()), header.size());
                const std::string problem = surfaces.add(owner.id, key,
                    std::span(header).first(size_t(input.gcount())));
                const std::string stem = lowerCopy(entry->path().stem().string());
                if (!problem.empty())
                {
                    report.problems.push_back(owner.id + " " + file + ": " + problem);
                }
                else if (shippedSurface(stem))
                {
                    report.problems.push_back(file + ": the game already has a surface named " + stem);
                }
                else if (mod.reaches(owner.id))
                {
                    availableSurfaces.insert(stem);
                }
            }
            error.clear();
        }
        for (const char *pFolder : {"assets/icons", "assets/icons_x2"})
        {
            for (std::filesystem::directory_iterator entry(root / pFolder, error), end; !error && entry != end;
                 entry.increment(error))
            {
                const std::filesystem::path &path = entry->path();
                const std::string extension = lowerCopy(path.extension().string());
                if (!entry->is_regular_file() || (extension != ".png" && extension != ".oytex"))
                {
                    continue;
                }

                const std::string stem = lowerCopy(path.stem().string());
                const auto [known, added] = iconOwners.emplace(stem, owner.id);
                if (extension == ".png")
                {
                    pngIcons.insert(stem);
                }
                if (owner.id != mod.id)
                {
                    continue;
                }

                const std::string file = path.lexically_relative(folder).generic_string();
                const bool atlas = stem.starts_with("faces_" + mod.id + "_") && extension == ".oytex";
                const std::string problem = Game::contentModIconNameProblem(mod, stem);
                if (!atlas && !problem.empty())
                {
                    report.problems.push_back(file + ": " + problem);
                }
                else if (!added && known->second != mod.id)
                {
                    report.problems.push_back(file + ": mod " + known->second + " already has an icon named " + stem);
                }
                else if (gameHas("icons_x2/" + stem + ".png") || gameHas("icons/" + stem + ".png")
                    || gameHas("icons_x2/" + stem + ".oytex") || gameHas("icons/" + stem + ".oytex"))
                {
                    report.problems.push_back(file + ": the game has an icon named " + stem
                        + ": a mod adds icons, it never replaces one");
                }
                else if (extension == ".png")
                {
                    std::array<uint8_t, 33> header;
                    std::ifstream input(path, std::ios::binary);
                    if (!input.read(reinterpret_cast<char *>(header.data()), header.size())
                        || header[0] != 0x89 || !Engine::readImageDimensions(header))
                    {
                        report.problems.push_back(file + ": invalid PNG header");
                    }
                }
            }
            error.clear();
        }
    }

    // Check the packed faces too. A texture can disappear between building a project and zipping it.
    // Only private names are in scope here. Liquids and animation names need no file of their own.
    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        if (map.kind != Game::ContentModMapKindNew)
        {
            continue;
        }
        std::vector<uint8_t> bytes;
        std::string readError;
        if (!readFileBytes(folder / Game::contentModMapFilePath(map.file), bytes, readError))
        {
            continue;
        }
        std::set<std::string> names;
        if (lowerCopy(map.file).ends_with(".blv"))
        {
            if (const auto indoor = Game::IndoorMapDataLoader().loadFromBytes(bytes))
            {
                for (const Game::IndoorFace &face : indoor->faces)
                {
                    names.insert(lowerCopy(face.textureName));
                }
            }
        }
        else if (const auto outdoor = Game::OutdoorMapDataLoader().loadFromBytes(bytes))
        {
            for (const Game::OutdoorBModel &model : outdoor->bmodels)
            {
                for (const Game::OutdoorBModelFace &face : model.faces)
                {
                    names.insert(lowerCopy(face.textureName));
                }
            }
        }
        for (const std::string &name : names)
        {
            if ((name.starts_with(mod.id + "_") || name.starts_with(mod.id.substr(0, 4) + "_"))
                && !availableSurfaces.contains(name) && !shippedSurface(name))
            {
                report.problems.push_back("maps/" + map.file + ": missing face texture " + name
                    + " in assets/textures_x4/");
            }
        }
    }

    const auto iconOwner = [&](const std::string &name, bool allowCooked) -> std::optional<std::string>
    {
        if (name.find_first_of("/\\") != std::string::npos)
        {
            return std::nullopt;
        }
        const auto found = iconOwners.find(name);
        if (found != iconOwners.end() && (allowCooked || pngIcons.contains(name)))
        {
            return found->second;
        }
        if (gameHas("icons_x2/" + name + ".png") || gameHas("icons/" + name + ".png"))
        {
            return std::string();
        }
        return std::nullopt;
    };

    if (const auto houses = composed.provenance.find("houses"); houses != composed.provenance.end())
    {
        std::set<std::pair<std::string, uint32_t>> rules;
        std::string section;
        for (const Game::ContentModRow &row :
            engineTableRows(request.assetRoot, composed, "engine/data_tables/house_rules.txt"))
        {
            const std::string first = cellOf(row, 0);
            if (first.find_first_not_of("0123456789") != std::string::npos)
            {
                section = first;
            }
            else if (!first.empty())
            {
                rules.emplace(section, std::strtoul(first.c_str(), nullptr, 10));
            }
        }

        const auto hasRule = [&rules](const std::string &name, uint32_t id) { return rules.contains({name, id}); };
        const auto writers = houses->second.writersOf({"type", "type_index", "map", "price_multiplier"});
        const Game::ContentModTableDescriptor &descriptor = *Game::findContentModTable("houses");
        for (const Game::ContentModRow &row : composed.files.at(descriptor.sourcePath))
        {
            const auto id = descriptor.identify(row);
            const auto writer = id ? writers.find(id->key) : writers.end();
            if (writer != writers.end() && writer->second.mod == mod.id)
            {
                const auto number = [&row](size_t column)
                {
                    return uint32_t(std::strtoul(cellOf(row, column).c_str(), nullptr, 10));
                };
                Game::checkContentModHouseRules(writer->second, number(0), cellOf(row, 2), number(1), number(3),
                    std::strtof(cellOf(row, 12).c_str(), nullptr), hasRule, report.problems);
            }
        }
    }

    // An item patch can change a shipped item's picture. A house still belongs to the mod that added the house.
    for (const std::string table : {"items", "houses"})
    {
        if (!composed.provenance.contains(table))
        {
            continue;
        }
        const Game::ContentModTableDescriptor &descriptor = *Game::findContentModTable(table);
        const size_t column = descriptor.findField("picture")->column;
        const auto writers = composed.provenance.at(table).writersOf({"picture"});
        for (const Game::ContentModRow &row : composed.files.at(descriptor.sourcePath))
        {
            const std::optional<Game::ContentModRowIdentity> id = descriptor.identify(row);
            const auto writer = id ? writers.find(id->key) : writers.end();
            if (writer == writers.end() || writer->second.mod != mod.id)
            {
                continue;
            }

            std::string picture = cellOf(row, column);
            const std::string where = writer->second.text() + ": " + id->key + ": ";
            if (table == "houses")
            {
                if (!picture.empty())
                {
                    const std::string problem = Game::contentModPictureProblem(mod.id, picture,
                        iconOwner(picture, true));
                    if (!problem.empty())
                    {
                        report.problems.push_back(where + problem);
                    }
                }
                continue;
            }

            picture = lowerCopy(picture);
            if (picture.ends_with(".png") || picture.ends_with(".bmp") || picture.ends_with(".pcx"))
            {
                picture.resize(picture.size() - 4);
            }
            const std::optional<std::string> owner = iconOwner(picture, false);
            if (!owner || !mod.reaches(*owner))
            {
                report.problems.push_back(where + "picture " + picture
                    + " needs a PNG icon of the game, this mod or a required mod (assets/icons_x2/"
                    + picture + ".png)");
            }
        }
    }

    // Its loading pictures: each for one of its own new maps, an icon of its own, at most so many per map.
    if (composed.own.contains("loading_pictures") && composed.provenance.contains("loading_pictures"))
    {
        std::map<std::string, size_t> perMap;

        for (const Game::ContentModLoadingPicture &picture :
            Game::contentModLoadingPictures(composed.own["loading_pictures"], composed.provenance["loading_pictures"]))
        {
            if (picture.mod != mod.id)
            {
                continue;
            }

            const std::string where = picture.where + ": loading_pictures " + picture.map + ": ";
            const bool ownMap = std::any_of(mod.maps.begin(), mod.maps.end(), [&picture](const auto &map)
                { return map.kind == Game::ContentModMapKindNew && lowerCopy(map.file) == picture.map; });
            const std::string problem = Game::contentModPictureProblem(mod.id, picture.picture,
                iconOwner(picture.picture, true));

            if (!ownMap)
            {
                report.problems.push_back(where + "the map is not one of the mod's own new maps (maps: kind new)");
            }
            else if (!problem.empty())
            {
                report.problems.push_back(where + problem);
            }
            else if (++perMap[picture.map] > Game::ContentModLoadingPicturesPerMap)
            {
                report.problems.push_back(where + "a map has at most "
                    + std::to_string(Game::ContentModLoadingPicturesPerMap) + " loading pictures");
            }
        }
    }

    // The sounds its map additions place: a sound of its own or of a mod it requires (a sounds row), or the game's.
    std::map<std::string, std::string> modSounds;
    const std::string soundsFile = "engine/data_tables/sounds.txt";

    if (composed.provenance.contains("sounds") && composed.files.contains(soundsFile))
    {
        const Game::ContentModTableDescriptor descriptor = Game::soundsModTable();

        for (const Game::ContentModRow &row : composed.files[soundsFile])
        {
            const std::optional<Game::ContentModRowIdentity> identity = descriptor.identify(row);
            const Game::ContentModRecordOrigin *pRecord =
                identity ? composed.provenance["sounds"].findRecord(identity->key) : nullptr;

            if (pRecord != nullptr && !pRecord->source.mod.empty() && row.size() > Game::ContentModSoundNameColumn)
            {
                const std::string name = lowerCopy(trimmedCopy(row[Game::ContentModSoundNameColumn]));
                modSounds[name] = pRecord->source.mod;

                // Its own sounds as the game takes them (GameDataLoader's sounds binding): number, name and the
                // clip assets/audio/<name>.wav in the mod.
                const std::optional<uint32_t> number = Game::contentModSoundNumber(identity->key);

                if (pRecord->source.mod != mod.id || !number)
                {
                    continue;
                }

                const std::string positional = row.size() > Game::ContentModSoundPositionalColumn
                    ? row[Game::ContentModSoundPositionalColumn] : std::string();
                const std::string problem = Game::contentModSoundProblem(mod.findIdRange("sounds"), mod.id, *number,
                    name, positional, exists(folder / "assets" / "audio" / (name + ".wav")),
                    gameHas("audio/" + name + ".wav"));

                if (!problem.empty())
                {
                    report.problems.push_back(pRecord->source.file + ":" + std::to_string(pRecord->source.line) + ": "
                        + problem);
                }
            }
        }
    }

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        std::string parseError;
        const std::optional<std::vector<Game::ContentModMapAddition>> additions = map.kind == Game::ContentModMapKindNew
            ? std::nullopt : Game::parseContentModMapAdditions(map.operationsText, parseError);

        for (size_t index = 0; additions && index < additions->size(); ++index)
        {
            const Game::ContentModMapAddition &addition = (*additions)[index];

            if (addition.kind != Game::ContentModMapAdditionAmbientSound)
            {
                continue;
            }

            const auto found = modSounds.find(addition.sound);
            const std::optional<std::string> owner =
                found != modSounds.end() ? std::optional<std::string>(found->second) : std::nullopt;
            const std::string problem = Game::contentModAmbientSoundProblem(addition.sound, owner,
                owner && mod.reaches(*owner), gameHas("audio/" + addition.sound + ".wav"));

            if (!problem.empty())
            {
                report.problems.push_back(map.operationsPath + ":" + std::to_string(addition.line) + ": " + problem);
            }
        }
    }

    // Its new outdoor maps' minimaps (modder report items 9 and 14), as the game finds them: the scene's
    // minimap_texture, which must be an icon of the mod's own, else <mod>_<stem>. Without one the HUD's disc stays dark.
    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        const std::string file = lowerCopy(map.file);

        if (map.kind != Game::ContentModMapKindNew || !file.ends_with(".odm"))
        {
            continue;
        }

        const std::string stem = file.substr(0, file.rfind('.'));
        const std::string named =
            textOf(readYaml(folder / Game::contentModMapFilePath(stem + ".scene.yml")), "minimap_texture", "");

        if (const std::string problem = Game::contentModMinimapProblem(mod, named); !problem.empty())
        {
            report.problems.push_back("maps/" + stem + ".scene.yml: " + problem);
            continue;
        }

        const std::string picture = named.empty() ? Game::contentModMinimapName(mod.id, file) : lowerCopy(named);

        if (iconOwner(picture, true) != mod.id)
        {
            report.warnings.push_back("maps/" + file + ": no minimap picture icons_x2/" + picture + ".png in the mod "
                "(assets/icons_x2/), so the HUD's map disc stays dark there. `oymap mod pack` packs the "
                "one its build draws (or the project's own: project.yml `minimap`); docs/modding/MAPS.md, "
                "\"Minimap\"");
        }
    }
}
}

bool ModCheckReport::clean() const
{
    return problems.empty() && conflicts.empty();
}

namespace
{
void checkSaveCompatibility(const ModCheckRequest &request, const Game::ContentModManifest &mod,
    const std::vector<Game::ContentModManifest> &others, ModCheckReport &report)
{
    std::string error;
    const auto old = readContentModAt(request.against, error);
    if (!old || old->id != mod.id || old->saveSchema != mod.saveSchema || !mod.compatibleFrom
        || old->version < *mod.compatibleFrom || old->version >= mod.version)
    {
        report.problems.push_back(old ? "--against needs an earlier release covered by compatible_from and save_schema"
                                      : "--against: " + error);
        return;
    }

    // A source checkout keeps the projects alongside mods/. Release ZIPs have no Studio locks.
    const auto modsRoot = [](std::filesystem::path folder)
    {
        folder = folder.lexically_normal();
        return folder.has_filename() ? folder.parent_path() : folder.parent_path().parent_path();
    };
    const auto oldRoot = modsRoot(request.against);
    const auto newRoot = modsRoot(request.modFolder);
    if (oldRoot.filename() == "mods" && newRoot.filename() == "mods")
    {
        const auto previous = oldRoot.parent_path() / "studio";
        const auto current = newRoot.parent_path() / "studio";
        std::error_code ec;
        for (std::filesystem::directory_iterator project(previous, ec), end; !ec && project != end;
             project.increment(ec))
        {
            const auto file = project->path().filename() / "ids.lock.yml";
            std::string before;
            std::string after;
            if (readText(previous / file, before))
            {
                readText(current / file, after);
                for (const std::string &change : lockDifferences(before, after))
                {
                    if (!change.ends_with(" added"))
                    {
                        report.problems.push_back(file.generic_string() + ": " + change);
                    }
                }
            }
        }
    }

    for (const Game::ContentModIdRange &range : old->idRanges)
    {
        const auto *pNow = mod.findIdRange(range.domain);
        // Below, each record of a block that moved must have its new number.
        const bool moved = std::ranges::any_of(mod.renumbered, [&range](const Game::ContentModRenumbering &block)
            { return block.domain == range.domain && block.begin <= range.end && range.begin <= block.end; });
        if (!moved && (!pNow || pNow->begin > range.begin || pNow->end < range.end))
        {
            report.problems.push_back("keep the reserved " + range.domain + " range from " + old->versionText);
        }
    }
    std::set<std::pair<std::string, uint32_t>> claims;
    for (const Game::ContentIdClaim &claim : Game::contentModFixedClaims(mod))
    {
        claims.emplace(claim.domain, claim.id);
    }
    for (const Game::ContentIdClaim &claim : Game::contentModFixedClaims(*old))
    {
        const uint32_t now = mod.renumberedId(claim.domain, claim.id).value_or(claim.id);
        if (!claims.contains({claim.domain, now}))
        {
            report.problems.push_back("restore " + claim.domain + " " + std::to_string(claim.id)
                + " owned by " + old->id
                + (now != claim.id ? ": `renumbered` makes it " + std::to_string(now) + ", which is no record" : ""));
        }
    }

    const auto mapIds = [&](const Game::ContentModManifest &release)
    {
        std::map<std::string, std::string> ids;
        for (const Game::ContentModTableEntry &table : release.tables)
        {
            if (table.table != "map_stats" || table.operation != Game::ContentModOperation::Append)
            {
                continue;
            }
            std::vector<Game::ContentModRecord> records;
            if (!Game::parseContentModRecords(table.text, table.operation, release.id, table.path, records, error))
            {
                report.problems.push_back(error);
            }
            for (const Game::ContentModRecord &record : records)
            {
                std::map<std::string, std::string> fields;
                for (const auto &field : record.values)
                {
                    fields[field.field] = field.value;
                }
                ids[fields["file"]] = fields["world"] + "/" + fields["number"];
            }
        }
        return ids;
    };
    const auto current = mapIds(mod);
    for (const auto &[file, id] : mapIds(*old))
    {
        if (!current.contains(file) || current.at(file) != id)
        {
            report.problems.push_back("keep map " + file + " at " + id);
        }
    }

    const auto revision = [](const Game::ContentModManifest &release, const std::string &map)
    {
        const auto it = release.mapStateRevisions.find(map);
        return it == release.mapStateRevisions.end() ? 1u : it->second;
    };
    for (const auto &[map, value] : old->mapStateRevisions)
    {
        if (revision(mod, map) < value)
        {
            report.problems.push_back(map + ": dropped map_state_revisions value " + std::to_string(value));
        }
    }

    const auto changed = [&](const std::string &file)
    {
        std::string before;
        std::string after;
        return !readText(request.against / file, before) || !readText(request.modFolder / file, after)
            || before != after;
    };
    if (mod.scripts != old->scripts || mod.scriptMaps != old->scriptMaps || std::ranges::any_of(mod.scripts, changed))
    {
        report.warnings.push_back("review changed Lua, observer registration order, saved timers and quest rewards");
    }
    const std::vector<std::string> behaviors = behaviorScriptFiles(request.modFolder, mod);
    if (behaviors != behaviorScriptFiles(request.against, *old) || std::ranges::any_of(behaviors, changed))
    {
        report.warnings.push_back("review changed actor behaviours: saved maps keep their state (s), timers and wards");
    }
    for (const auto &alias : old->aliases)
    {
        if (std::ranges::none_of(mod.aliases, [&](const auto &now)
            { return alias.domain == now.domain && alias.name == now.name && alias.value == now.value; }))
        {
            report.warnings.push_back("review changed alias " + alias.domain + "/" + alias.name);
        }
    }

    for (const auto &[map, value] : mod.mapStateRevisions)
    {
        if (value > revision(*old, map)
            && std::ranges::find(old->maps, map, &Game::ContentModMapEntry::file) == old->maps.end())
        {
            report.warnings.push_back(map + ": local state resets. Check saved scripts and one-time rewards");
        }
    }
    const auto placements = [&](const Game::ContentModMapEntry &map)
    {
        std::vector<Game::ContentModMapAddition> result;
        if (!map.operationsPath.empty())
        {
            auto operations = Game::parseContentModMapAdditions(map.operationsText, error);
            if (!operations)
            {
                report.problems.push_back(error);
                return result;
            }
            result = std::move(*operations);
            std::erase_if(result, [](const auto &op) { return op.kind == Game::ContentModMapAdditionAmbientSound; });
        }
        return result;
    };
    const auto warnReset = [&](const std::string &file)
    {
        std::string warning = file + " can reset. Review layout, ids.lock.yml and one-time rewards";
        for (const auto &other : others)
        {
            if (std::ranges::find(other.maps, file, &Game::ContentModMapEntry::file) != other.maps.end()
                || std::ranges::find(other.scriptMaps, file) != other.scriptMaps.end())
            {
                warning += ", shared with " + other.id;
            }
        }
        report.warnings.push_back(warning);
    };
    for (const auto &map : mod.maps)
    {
        if (map.kind == Game::ContentModMapKindOverlay
            && std::ranges::find(old->maps, map.file, &Game::ContentModMapEntry::file) == old->maps.end()
            && !placements(map).empty())
        {
            warnReset(map.file);
        }
    }
    for (const auto &map : old->maps)
    {
        const auto now = std::ranges::find(mod.maps, map.file, &Game::ContentModMapEntry::file);
        if (now == mod.maps.end() || now->world != map.world || now->kind != map.kind)
        {
            report.problems.push_back("missing or reassigned map " + map.file);
            continue;
        }
        const auto before = placements(map);
        const auto after = placements(*now);
        const bool bindings = !std::ranges::equal(before, after, [](const auto &a, const auto &b)
            {
                return a.id == b.id && a.kind == b.kind && a.monster == b.monster && a.count == b.count
                    && a.onKilled.has_value() == b.onKilled.has_value();
            });
        const bool layout = !std::ranges::equal(before, after, [](const auto &a, const auto &b)
            {
                return a.decoration == b.decoration && a.x == b.x && a.y == b.y && a.z == b.z && a.hasZ == b.hasZ
                    && a.radius == b.radius && a.facingDegrees == b.facingDegrees;
            });
        for (const auto &op : before)
        {
            const auto match = std::ranges::find(after, op.id, &Game::ContentModMapAddition::id);
            if (op.onKilled && match != after.end() && match->onKilled
                && (op.onKilled->setQBits != match->onKilled->setQBits
                    || op.onKilled->clearQBits != match->onKilled->clearQBits))
            {
                report.warnings.push_back(map.file + ": review changed quest credit for " + op.id);
            }
        }
        const bool reset = revision(mod, map.file) > revision(*old, map.file);
        if (bindings && !reset)
        {
            report.problems.push_back(map.file + ": placements changed. Raise map_state_revisions for older saves");
        }
        if (bindings || layout || reset || map.files != now->files || std::ranges::any_of(map.files, changed))
        {
            warnReset(map.file);
        }
    }
}

// The mod's replaces_events on one map: what the player loses where the script leaves mod.original() out, an event the
// map no longer has or that changed since, and an entry no script uses. Warnings: the game plays the mod regardless.
// `scripted`: a script runs on the map. Its program is null when the scripts do not load, a problem of its own.
void checkEventReplacements(const std::vector<Game::ContentModManifest> &manifests, const std::string &map,
    const std::string &shippedScript, bool scripted, const std::optional<Game::ScriptedEventProgram> &program,
    ModCheckReport &report)
{
    const Game::ContentModManifest &mod = manifests.back();
    std::string flowJson;

    for (const Game::ContentModEventReplacement &replacement : mod.replacesEvents)
    {
        if (replacement.map != map)
        {
            continue;
        }

        const std::string name = "replaces_events: event " + std::to_string(replacement.event) + " of " + map;

        const bool unused = !scripted || (program && !program->replacedEvents().contains(replacement.event));

        if (unused)
        {
            report.warnings.push_back(name + " is replaced by no script (mod.replaceEvent in one bound to the map)");
        }

        if (!replacement.supersedes.empty())
        {
            const auto superseded =
                std::ranges::find(manifests, replacement.supersedes, &Game::ContentModManifest::id);

            if (superseded != manifests.end() && std::ranges::none_of(superseded->replacesEvents,
                    [&replacement](const Game::ContentModEventReplacement &other)
                    { return other.map == replacement.map && other.event == replacement.event; }))
            {
                report.warnings.push_back(name + " supersedes " + replacement.supersedes
                    + ", which does not replace that event");
            }
        }

        std::string error;

        if (flowJson.empty())
        {
            LoadedMap shipped;
            shipped.fullScriptSource = shippedScript;

            if (!exploreEventHandlers(shipped, flowJson, error))
            {
                report.warnings.push_back(name + " could not be compared with the game's: " + error);
                return;
            }
        }

        const std::optional<EventFlowSummary> summary = summarizeEventFlow(flowJson, replacement.event);

        if (!summary)
        {
            report.warnings.push_back(name + " is no event the map has: nothing is replaced");
            continue;
        }

        const std::string title = summary->title.empty() ? std::string() : " (\"" + summary->title + "\")";

        if (!unused && !summary->lasting.empty())
        {
            constexpr size_t ShownEffects = 12;
            std::string effects;

            for (size_t index = 0; index < std::min(summary->lasting.size(), ShownEffects); ++index)
            {
                effects += (index != 0 ? ", " : "") + summary->lasting[index];
            }

            if (summary->lasting.size() > ShownEffects)
            {
                effects += " and " + std::to_string(summary->lasting.size() - ShownEffects) + " more";
            }

            report.warnings.push_back(name + title + " does this in the game: " + effects
                + "; it happens only where the script calls mod.original() or does it itself");
        }

        if (replacement.expect.empty())
        {
            report.notes.push_back(name + title + ": add expect: \"" + summary->fingerprint
                + "\" to its entry, and this check says when a game update changes the event");
        }
        else if (replacement.expect != summary->fingerprint)
        {
            report.warnings.push_back(name + title + " is not the event the mod was written for (expect "
                + replacement.expect + ", now " + summary->fingerprint + "): check the script against `oymap flow "
                + map + " --event " + std::to_string(replacement.event) + "`, then write the new value");
        }
    }
}

// The events the game itself generates for the mods' topics and hand-ins (Game::contentModTopicsLua).
std::string generatedTopicsLua(ComposedTables &composed)
{
    const Game::ContentModTableDescriptor *pTopics = Game::findContentModTable("npc_topics");
    std::vector<Game::ContentModHandIn> handIns;
    std::string error;

    if (composed.own.contains("hand_ins") && composed.provenance.contains("hand_ins"))
    {
        // A row that does not read is reported by the check of the hand-ins.
        Game::readContentModHandIns(composed.own["hand_ins"], composed.provenance["hand_ins"], handIns, error);
    }

    if (pTopics == nullptr || !composed.provenance.contains("npc_topics"))
    {
        return {};
    }

    const Game::ContentModField *pText = pTopics->findField("text");
    std::map<std::string, const Game::ContentModRow *> rows;

    for (const Game::ContentModRow &row : composed.files[pTopics->sourcePath])
    {
        if (const std::optional<Game::ContentModRowIdentity> identity = pTopics->identify(row))
        {
            rows.emplace(identity->key, &row);
        }
    }

    std::vector<Game::ContentModTopicLine> lines;

    for (const Game::ContentModRecordOrigin &record : composed.provenance["npc_topics"].records)
    {
        const auto row = rows.find(record.key);
        Game::ContentModTopicLine line;
        line.mod = record.source.mod;
        line.topic = static_cast<uint32_t>(std::strtoul(record.key.c_str() + record.key.rfind('/') + 1, nullptr, 10));
        const std::string answer = row != rows.end() && pText != nullptr && pText->column < row->second->size()
            ? (*row->second)[pText->column] : std::string();
        // The answer's number stands for its text: only whether the topic speaks matters here.
        line.text = std::strtoul(answer.c_str(), nullptr, 10) != 0 ? answer : std::string();
        lines.push_back(std::move(line));
    }

    return Game::contentModTopicsLua(lines, handIns);
}

// The events the game itself generates on a map for the mods' additions and kill credits
// (GameDataLoader::contentModMapLua).
std::string generatedMapLua(
    const std::vector<Game::ContentModManifest> &manifests, ComposedTables &composed, const std::string &map)
{
    std::vector<Game::ContentModMapAdditionSet> sets;
    std::string error;

    for (const Game::ContentModManifest &manifest : manifests)
    {
        for (const Game::ContentModMapEntry &entry : manifest.maps)
        {
            if (entry.kind == Game::ContentModMapKindNew || lowerCopy(entry.file) != map)
            {
                continue;
            }

            if (const std::optional<std::vector<Game::ContentModMapAddition>> additions =
                    Game::parseContentModMapAdditions(entry.operationsText, error))
            {
                Game::ContentModMapAdditionSet &set = sets.emplace_back();
                set.mod = manifest.id;
                set.map = map;
                set.additions = *additions;
                set.decorationIds.assign(additions->size(), 0);
                set.monsterIds.assign(additions->size(), 0);
            }
        }
    }

    Game::numberContentModMapAdditions(sets);
    uint32_t nextEvent = Game::ContentModMapEventFirst;

    for (const Game::ContentModMapAdditionSet &set : sets)
    {
        for (const uint16_t eventId : set.eventIds)
        {
            nextEvent = std::max<uint32_t>(nextEvent, eventId + 1u);
        }
    }

    std::vector<Game::ContentModKillCredit> credits;

    for (const Game::ContentModRow &row : composed.own["kill_credits"])
    {
        if (row.size() > Game::ContentModKillCreditGroupColumn
            && lowerCopy(row[Game::ContentModKillCreditMapColumn]) == map && nextEvent <= Game::ContentModMapEventLast)
        {
            Game::ContentModKillCredit &credit = credits.emplace_back();
            credit.mod = manifests.back().id;
            credit.label = map;
            credit.group = static_cast<uint32_t>(
                std::strtoul(row[Game::ContentModKillCreditGroupColumn].c_str(), nullptr, 10));
            credit.eventId = static_cast<uint16_t>(nextEvent++);
        }
    }

    return Game::contentModMapAdditionsLua(sets) + Game::contentModKillCreditsLua(credits);
}

// The scripts of the mod and of the mods it requires (`mods`, the checked mod last) run beside the game's own and the
// events it generates for the mods, as the game builds a map's and the global program before play
// (GameDataLoader::checkContentModPrograms), under Standard and under each ruleset with scripts of its own there: an
// event number the map or another script already has, or a script that fails as it registers, refuses the mod.
void checkModScriptPrograms(const std::filesystem::path &assetRoot, const std::vector<StagedContentMod> &mods,
    ComposedTables &composed, ModCheckReport &report)
{
    const std::string &modId = mods.back().manifest.id;
    const std::vector<Game::ContentModManifest> manifests = manifestsOf(mods);
    const Game::ContentModFileReader reader = contentModFolderReader(mods);
    // The mod's maps and those its scripts are bound to, by the world each is in: a mod's `maps` entry says it, a
    // shipped map is in one of the worlds' folders.
    std::map<std::string, std::string> worldOfMap;

    for (const Game::ContentModManifest &manifest : manifests)
    {
        for (const Game::ContentModMapEntry &map : manifest.maps)
        {
            worldOfMap.emplace(map.file, map.world);
        }
    }

    const std::vector<std::string> &scriptMaps = mods.back().manifest.scriptMaps;
    std::set<std::string> maps(scriptMaps.begin(), scriptMaps.end());
    const bool globalScript = maps.erase("") != 0;

    for (const Game::ContentModMapEntry &map : mods.back().manifest.maps)
    {
        maps.insert(map.file);
    }

    for (const Game::ContentModEventReplacement &replacement : mods.back().manifest.replacesEvents)
    {
        maps.insert(replacement.map);
    }

    std::map<std::string, std::vector<std::string>> mapsByWorld;

    for (const std::string &map : maps)
    {
        std::string world = worldOfMap.contains(map) ? worldOfMap[map] : std::string();
        std::error_code error;

        for (std::filesystem::directory_iterator folder(assetRoot / "worlds", error), end;
             world.empty() && !error && folder != end; folder.increment(error))
        {
            std::error_code fileError;

            if (std::filesystem::is_regular_file(folder->path() / "maps" / map, fileError))
            {
                world = folder->path().filename().string();
            }
        }

        if (!world.empty())
        {
            mapsByWorld[world].push_back(map);
        }
        else if (std::ranges::find(scriptMaps, map) != scriptMaps.end())
        {
            report.problems.push_back("a script runs on " + map + ", which is no map of the game, of the mod or of a "
                "mod it requires");
        }
        else if (std::ranges::any_of(mods.back().manifest.replacesEvents,
                     [&map](const Game::ContentModEventReplacement &replacement) { return replacement.map == map; }))
        {
            report.warnings.push_back("replaces_events names " + map + ", a map no world of the game has");
        }
    }

    // A save may go on without the mod unless it says otherwise, and what it did to the game's own quests stays done.
    if (const Game::ContentModManifest &own = mods.back().manifest;
        !own.allowRemoveFromSave && (!own.replacesEvents.empty() || !own.writesQBits.empty()))
    {
        report.warnings.push_back("the mod changes the game's quests (replaces_events or writes_qbits), and a save can "
            "go on without it: say allow_remove_from_save: false if that would leave a quest stuck, or true if not");
    }

    const auto addErrors = [&](const std::vector<std::string> &modErrors, const std::string &place)
    {
        for (const std::string &modError : modErrors)
        {
            // "Mod <id>: mods/<id>/<file>:<line>: ..." as the game logs it; the report names the file in the mod.
            const std::string prefix = "Mod " + modId + ": ";
            std::string problem = modError.starts_with(prefix) ? modError.substr(prefix.size()) : modError;
            const std::string folder = "mods/" + modId + "/";
            problem = problem.starts_with(folder) ? problem.substr(folder.size()) : problem;
            // The line the check of the text named already.
            const size_t line = problem.find(".lua:");
            const size_t lineEnd = line != std::string::npos ? problem.find(": ", line) : line;
            const std::string where = lineEnd != std::string::npos ? problem.substr(0, lineEnd + 1) : problem;

            if (std::none_of(report.problems.begin(), report.problems.end(),
                    [&where](const std::string &known) { return known.starts_with(where); }))
            {
                report.problems.push_back(problem + " (" + place + ")");
            }
        }
    };

    if (globalScript && mapsByWorld.empty())
    {
        mapsByWorld[manifests.back().worlds.empty() ? "mm8" : manifests.back().worlds.front()];
    }

    // The rulesets' packages, as rulesetPackageRoot gives them: "" is Standard, which has none.
    std::vector<std::string> rulesetRoots = {""};
    std::error_code rulesetError;

    for (std::filesystem::directory_iterator folder(assetRoot / "engine/rulesets", rulesetError), end;
         !rulesetError && folder != end; folder.increment(rulesetError))
    {
        rulesetRoots.push_back("engine/rulesets/" + folder->path().filename().string() + "/");
    }

    const std::string topicsLua = generatedTopicsLua(composed);
    bool globalChecked = !globalScript;

    for (const auto &[world, files] : mapsByWorld)
    {
        AssetSession session;
        std::string error;

        if (!session.open(assetRoot, world, error))
        {
            continue;
        }

        std::string path;
        const std::optional<std::string> support =
            Game::readFirstExistingText(session.files(), Game::buildLuaSupportPathCandidates(), path);
        const std::optional<std::string> worldCommon = Game::readExistingTexts(session.files(),
            Game::buildLuaWorldCommonPathCandidates(session.files(), world), path);
        // `script` with its overlays when the game has one, then the mods' scripts.
        const auto check = [&](const std::string &script, Game::ScriptedEventScope scope,
            const std::vector<Game::ModLuaChunk> &chunks, const std::string &place)
            -> std::optional<Game::ScriptedEventProgram>
        {
            if (chunks.empty())
            {
                return std::nullopt;
            }

            std::string scriptError;
            std::vector<std::string> modErrors;
            std::optional<Game::ScriptedEventProgram> program = Game::ScriptedEventProgram::loadFromLuaText(
                Game::prependLuaSupport(support, worldCommon, script), "@" + place, scope, chunks, scriptError,
                modErrors);
            addErrors(modErrors, place);
            return program;
        };
        const auto rulesetName = [](const std::string &root)
        {
            return root.empty() ? std::string() : " under the ruleset " + std::filesystem::path(root).parent_path().filename().string();
        };
        // A script that cannot be read is named by the check of the mod's files.
        std::vector<std::string> readProblems;

        if (!globalChecked)
        {
            const std::optional<std::string> script = Game::readFirstExistingText(
                session.files(), Game::buildLuaScriptPathCandidates("Global", true), path);
            const std::vector<Game::ModLuaChunk> chunks =
                Game::contentModGlobalScriptChunks(reader, manifests, readProblems);
            std::set<std::string> checkedScripts;

            for (const std::string &root : rulesetRoots)
            {
                const std::string text =
                    script ? Game::appendLuaGlobalScriptOverlays(session.files(), root, *script, path) : std::string();

                if (checkedScripts.insert(text).second)
                {
                    check(text + topicsLua, Game::ScriptedEventScope::Global, chunks,
                        "beside the game's global events" + rulesetName(root));
                }
            }

            globalChecked = true;
        }

        for (const std::string &map : files)
        {
            const std::string owner = contentOwnerOfMap(mods, world, map);
            const std::string stem = Game::mapScriptBaseName(map);
            const std::optional<std::string> script = !owner.empty() ? std::nullopt
                : Game::readFirstExistingText(
                      session.files(), Game::buildLuaScriptPathCandidates(stem, false), path);
            const std::string generated = generatedMapLua(manifests, composed, map);
            const std::vector<Game::ModLuaChunk> chunks =
                Game::contentModMapScriptChunks(reader, manifests, map, owner, readProblems);
            std::set<std::string> checkedScripts;

            for (const std::string &root : rulesetRoots)
            {
                const std::string mapScript =
                    script ? Game::appendLuaScriptOverlays(session.files(), stem, root, *script, path) : std::string();

                if (!checkedScripts.insert(mapScript).second)
                {
                    continue;
                }

                const std::optional<Game::ScriptedEventProgram> program = check(mapScript + generated,
                    Game::ScriptedEventScope::Map, chunks, "beside the events of " + map + rulesetName(root));

                if (root.empty())
                {
                    checkEventReplacements(manifests, map, Game::prependLuaSupport(support, worldCommon, mapScript),
                        !chunks.empty(), program, report);
                }
            }
        }
    }
}
}

// Every item number the game has with the mod on: its composed items table and the worlds' own.
std::set<uint32_t> definedItems(const std::filesystem::path &assetRoot, const ComposedTables &composed)
{
    std::set<uint32_t> defined;
    const auto add = [&defined](const Game::ContentModRow &row)
    {
        const std::string cell = cellOf(row, 0);
        uint32_t number = 0;
        const auto [pEnd, result] = std::from_chars(cell.data(), cell.data() + cell.size(), number);

        if (result == std::errc() && pEnd == cell.data() + cell.size() && number != 0)
        {
            defined.insert(number);
        }
    };

    for (const Game::ContentModRow &row : engineTableRows(assetRoot, composed, "engine/data_tables/items.txt"))
    {
        add(row);
    }

    std::error_code error;

    for (std::filesystem::directory_iterator entry(assetRoot / "worlds", error), end; !error && entry != end;
         entry.increment(error))
    {
        std::string text;

        if (const std::optional<Engine::TextTable> table = readText(entry->path() / "data_tables" / "items.txt", text)
                ? Engine::TextTable::parseTabSeparated(text) : std::nullopt)
        {
            for (size_t index = 0; index < table->getRowCount(); ++index)
            {
                add(table->getRow(index));
            }
        }
    }

    return defined;
}

// The items a mod's new map names in its scene file, as the game reads it: one that no items table defines is left out
// when the map loads, so the player never finds it.
void checkNewMapItems(const std::filesystem::path &folder, const Game::ContentModMapEntry &map,
    const Game::ItemDefinedCheck &isDefined, ModCheckReport &report)
{
    const std::filesystem::path mapFile(lowerCopy(map.file));
    const std::string sceneFile = Game::contentModMapFilePath(mapFile.stem().string() + ".scene.yml");
    std::string text;

    if (!readText(folder / sceneFile, text))
    {
        return;
    }

    std::string error;
    std::vector<Game::UndefinedMapItem> undefined;
    const auto collect = [&](const auto &scene)
    {
        if (!scene)
        {
            report.problems.push_back(sceneFile + ": " + error);
            return;
        }

        undefined = Game::undefinedAuthoredMapItems(scene->initialState.actors, scene->initialState.spriteObjects,
            scene->initialState.chests, scene->itemSources, isDefined);
    };

    if (mapFile.extension() == ".odm")
    {
        collect(Game::OutdoorSceneYmlLoader().loadFromText(text, error));
    }
    else
    {
        collect(Game::IndoorSceneYmlLoader().loadFromText(text, error));
    }

    for (const Game::UndefinedMapItem &item : undefined)
    {
        report.problems.push_back(sceneFile + ": " + item.holder + " item " + std::to_string(item.itemId)
            + ", which neither the game nor the mod has (items.txt)");
    }
}

bool checkContentMod(const ModCheckRequest &request, ModCheckReport &report, std::string &errorMessage)
{
    report = ModCheckReport();
    std::filesystem::path folder = request.modFolder;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    report.id = folder.filename().generic_string();
    std::string readError;
    const std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, readError);

    if (!manifest)
    {
        report.problems.push_back(readError);
        return true;
    }

    const Game::ContentModManifest &mod = *manifest;
    report.name = mod.name;
    report.version = mod.versionText;
    report.languages = mod.translationLanguages;
    report.worlds = mod.worlds;

    // A file the game does not serve: neither declared nor in assets/ or a translation's folder (the listing and
    // read-me files are the registry's).
    const std::vector<std::string> declared = Game::declaredContentModFiles(mod);
    std::set<std::string> videos;
    for (const Game::ContentModEnding &ending : mod.endings)
    {
        const std::string picture = "assets/endings/" + ending.id + ".png";
        std::string png;
        const auto size = readBytes(folder / picture, png) ? pngSize(png) : std::nullopt;
        std::vector<uint8_t> pixels;
        unsigned width = 0;
        unsigned height = 0;
        if (!size || (*size)[0] > Engine::CookedTextureSizeLimit || (*size)[1] > Engine::CookedTextureSizeLimit
            || lodepng::decode(pixels, width, height, reinterpret_cast<const uint8_t *>(png.data()), png.size()))
        {
            report.problems.push_back(picture + " needs a valid PNG ending picture");
        }
        if (ending.video)
        {
            videos.insert("assets/videos/" + ending.id + ".ogv");
        }
    }
    for (const Game::ContentModDefeat &defeat : mod.defeats)
    {
        if (defeat.hasOwnVideo())
        {
            videos.insert(*defeat.video);
        }
    }
    for (const std::string &file : videos)
    {
        std::string bytes;
        if (!readBytes(folder / file, bytes)
            || !Engine::validModVideo({reinterpret_cast<const uint8_t *>(bytes.data()), bytes.size()}))
        {
            report.problems.push_back(file + " needs a single Ogg Theora video with optional Vorbis audio");
        }
    }
    // Studio's own file beside a new map, for the audit of the installed map (core/OutdoorModelCopies.h).
    std::set<std::string> studioFiles;

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        if (map.kind == Game::ContentModMapKindNew)
        {
            studioFiles.insert(Game::contentModPathKey("maps/" + std::filesystem::path(map.file).stem().string()
                + ModelCopiesFileSuffix));
        }
    }

    std::error_code walkError;

    for (std::filesystem::recursive_directory_iterator entry(folder, walkError), end; !walkError && entry != end;
         entry.increment(walkError))
    {
        const std::string file = entry->path().lexically_relative(folder).generic_string();
        const std::string key = Game::contentModPathKey(file);

        const bool served = key == "mod.yml" || studioFiles.contains(key)
            || key.starts_with(std::string(Game::ContentModAssetFolder) + "/")
            || key.starts_with(std::string(Engine::ModAndroidOverlayFolder) + "/")
            || Game::contentModTranslationLanguage(key).has_value() || key == "listing.yml"
            || key.starts_with("listing/") || key.ends_with(".md")
            || std::any_of(declared.begin(), declared.end(),
                [&key](const std::string &path) { return Game::contentModPathKey(path) == key; });

        if (!entry->is_regular_file())
        {
            continue;
        }

        const bool image = key.ends_with(".png") || key.ends_with(".oytex");
        const bool iconFolder = key.starts_with("assets/icons/") || key.starts_with("assets/icons_x2/");
        if (image && (key.starts_with("assets/icons_x4/")
            || (iconFolder && std::count(key.begin(), key.end(), '/') > 2)))
        {
            report.warnings.push_back(file + ": the icon lookup reads files directly in assets/icons_x2/ "
                "or assets/icons/.");
        }
        else if (key.starts_with("assets/data_tables/")
            && std::find(declared.begin(), declared.end(), file) == declared.end())
        {
            report.warnings.push_back(file + ": format 2 only composes tables declared in mod.yml. "
                "See oymap mod tables.");
        }
        else if (!served)
        {
            report.warnings.push_back(file + " is not declared in mod.yml: the game does not serve it");
        }
    }

    for (const Game::ContentModIdRange &range : mod.idRanges)
    {
        report.owns.push_back(range.domain + " " + std::to_string(range.begin) + "-" + std::to_string(range.end));
    }

    // What the installer and the selection refuse.
    for (const std::string &problem : {Game::contentModFolderFileProblem(folder), Game::contentModApiProblem(mod)})
    {
        if (!problem.empty())
        {
            report.problems.push_back(problem);
        }
    }

    // Its cooked textures (both profiles, nothing stale) and what is left uncooked.
    checkModCook(folder, report);

    // Its Lua against the mod Lua API (game/events/ModLuaApi.yml): QBits written by number that are not the mod's,
    // which the game refuses, and evt functions outside the contract, which fail when the handler runs.
    // Whether the scripts register beside the game's own is checkModScriptPrograms, below.
    {
        std::vector<std::pair<std::string, bool>> scripts;

        for (const std::string &script : mod.scripts)
        {
            scripts.emplace_back(script, false);
        }

        for (const Game::ContentModMapEntry &map : mod.maps)
        {
            for (const std::string &file : map.files)
            {
                if (file.ends_with(".lua"))
                {
                    scripts.emplace_back(file, true);
                }
            }
        }

        Game::ModLuaOwner owner;
        owner.modId = mod.id;

        for (const Game::ContentModIdRange &range : mod.idRanges)
        {
            owner.ownedRanges[range.domain].emplace_back(range.begin, range.end);
        }

        for (const Game::ContentModQBitWrite &write : mod.writesQBits)
        {
            owner.ownedRanges["qbits"].emplace_back(write.qbit, write.qbit);
        }

        // The ranges of the mods it requires are checked by the game, which has them.
        const bool requiresMods = !mod.requirements.empty();
        const std::shared_ptr<const Game::ModLuaOwner> pOwner = std::make_shared<Game::ModLuaOwner>(owner);
        // The mod's scripts share one environment: a global one of them defines is every other's to call.
        std::set<std::string> declared;

        for (const auto &[script, ownMap] : scripts)
        {
            std::string text;

            if (readText(folder / script, text))
            {
                luaDeclaredNames(text, declared);
            }
        }

        for (const auto &[script, ownMap] : scripts)
        {
            Game::ModLuaChunk chunk;
            chunk.owner = pOwner;
            chunk.path = script;
            chunk.ownMap = ownMap;

            if (!readText(folder / script, chunk.text))
            {
                continue;
            }

            for (const std::string &problem : Game::modLuaOwnedWriteProblems(chunk))
            {
                (requiresMods ? report.warnings : report.problems).push_back(problem);
            }

            std::vector<std::string> outside = Game::modLuaUnknownEvtCalls(script, chunk.text);
            const std::vector<std::string> bare = luaCallsOutsideApi(script, chunk.text, declared);
            outside.insert(outside.end(), bare.begin(), bare.end());

            for (const std::string &call : outside)
            {
                report.problems.push_back(call + " is not in the mod Lua API (oymap event-functions --mod)");
            }

            // Calls whose arguments fit none of the function's forms: the game raises the same error when they run.
            std::vector<LuaApiCall> calls;

            for (const std::string &problem : luaCallSignatureProblems(script, chunk.text, declared, false, &calls))
            {
                report.problems.push_back(problem);
            }

            for (const std::string &problem : luaHandlerCallProblems(script, chunk.text, calls))
            {
                report.problems.push_back(problem);
            }

            for (const std::string &problem : luaCallManifestProblems(script, calls, mod, report.warnings))
            {
                report.problems.push_back(problem);
            }
        }
    }

    // Its actor behaviours, loaded as the game loads them, then the calls in their handlers.
    if (mod.findBinding("behaviors") != nullptr)
    {
        const auto readFile = [](const std::filesystem::path &file) -> std::optional<std::string>
        {
            std::string text;
            return readText(file, text) ? std::optional<std::string>(text) : std::nullopt;
        };
        const std::optional<std::string> library = readFile(request.assetRoot / "engine/behaviors/behavior.lua");

        if (!library)
        {
            errorMessage = "the asset root has no engine/behaviors/behavior.lua";
            return false;
        }

        for (const std::string &problem : Game::contentModBehaviorProblems(mod,
                 [&readFile, &folder](const std::string &path) { return readFile(folder / path); }, *library))
        {
            report.problems.push_back(problem);
        }

        for (const std::string &script : behaviorScriptFiles(folder, mod))
        {
            const std::string text = readFile(folder / script).value_or(std::string());
            std::set<std::string> declared;
            luaDeclaredNames(text, declared);

            for (const std::string &call : luaCallsOutsideApi(script, text, declared, true))
            {
                report.problems.push_back(call + " is not there for an actor behaviour, which has the Lua library, "
                    "Behavior and self (oymap event-functions --mod)");
            }

            for (const std::string &problem : luaCallSignatureProblems(script, text, declared, true))
            {
                report.problems.push_back(problem);
            }
        }
    }

    // The mods it requires, from the mods folder, in the order they go on before it.
    const std::vector<Game::ContentModManifest> others = contentModsIn(request.modsRoot, mod.id, report.warnings);
    if (!request.against.empty())
    {
        checkSaveCompatibility(request, mod, others, report);
    }
    std::vector<std::string> missing;
    const std::vector<Game::ContentModManifest> required = requiredModsOf(mod, others, missing);

    for (const std::string &absent : missing)
    {
        // `absent` is the id with what is required of it ("saltwatch 1.2.0").
        const std::string id = absent.substr(0, absent.find(' '));
        std::error_code error;
        const bool present = !request.modsRoot.empty()
            && std::filesystem::is_regular_file(request.modsRoot / id / "mod.yml", error);
        report.problems.push_back("it requires " + absent
            + (present ? ", whose folder in the mods folder does not read as a content mod (its warning says why)"
                : ", which is not in the mods folder")
            + (request.modsRoot.empty() ? " (give the folder that holds it with --mods)" : ""));
    }

    for (const Game::ContentModManifest &requiredMod : required)
    {
        report.requiredMods.push_back(requiredMod.id);

        // A translation add-on plays wherever the mod it translates does.
        if (mod.isTranslationAddOn() && requiredMod.id == mod.translationFor)
        {
            report.worlds = requiredMod.worlds;
        }
    }

    // The selection the game makes of it with the mods it requires: worlds, API, numbers, owned records.
    Game::ContentModSelectionContext context;

    if (!selectionContextOf(request.assetRoot, context, errorMessage))
    {
        return false;
    }

    std::vector<Game::ContentModManifest> selected = required;
    selected.push_back(mod);
    const Game::ContentModSelection selection = Game::resolveContentModSelection(selected, context);

    for (const Game::ContentModRefusal &refusal : selection.refused)
    {
        report.problems.push_back(refusal.id == mod.id ? refusal.reason
                                                       : "the mod it requires, " + refusal.id + ", is refused: "
                                                             + refusal.reason);
    }

    std::vector<StagedContentMod> scripted;

    for (const Game::ContentModManifest &requiredMod : required)
    {
        scripted.push_back({requiredMod, request.modsRoot / requiredMod.id});
    }

    scripted.push_back({mod, folder});
    std::map<std::string, std::string> claimed;

    for (const Game::ContentIdClaim &claim : selection.claims)
    {
        if (claim.mod == mod.id)
        {
            std::string &ids = claimed[claim.domain];
            ids += (ids.empty() ? "" : ", ") + std::to_string(claim.id);
        }
    }

    for (const auto &[domain, ids] : claimed)
    {
        report.owns.push_back(domain + " records " + ids);
    }

    // A declared range nothing uses: the game keeps every number of it from every other mod, so two mods that merely
    // declared the same empty block cannot be on together. Only where use can be seen: the lookups whose numbers are
    // records' ids, less those a script may take numbers from when the mod has Lua. A refused mod claims nothing, so
    // its use is not known.
    if (std::none_of(selection.refused.begin(), selection.refused.end(),
            [&mod](const Game::ContentModRefusal &refusal) { return refusal.id == mod.id; }))
    {
        std::set<std::string> recordDomains;

        for (const std::string &table : Game::contentModTableNames())
        {
            const Game::ContentModTableDescriptor *pDescriptor = Game::findContentModTable(table);

            if (pDescriptor != nullptr && !pDescriptor->idDomain.empty() && !pDescriptor->idField.empty())
            {
                recordDomains.insert(pDescriptor->idDomain);
            }
        }

        const bool hasLua = !mod.scripts.empty() || !mod.maps.empty();
        const auto hasTable = [&mod](const char *pTable)
        {
            return std::any_of(mod.tables.begin(), mod.tables.end(),
                [pTable](const Game::ContentModTableEntry &entry) { return entry.table == pTable; });
        };

        for (const Game::ContentModIdRange &range : mod.idRanges)
        {
            const bool used = claimed.contains(range.domain)
                || std::any_of(mod.aliases.begin(), mod.aliases.end(),
                    [&range](const Game::ContentModAlias &alias) { return alias.domain == range.domain; });
            const bool scripted = range.domain == "qbits" || range.domain == "npc_topics";
            // QBits are also set by hand-ins, kill credits and map additions, which name them without a record.
            const bool named = range.domain == "qbits" && (hasTable("hand_ins") || hasTable("kill_credits"));

            if (recordDomains.contains(range.domain) && !used && !named && !(scripted && hasLua))
            {
                report.warnings.push_back("idRanges." + range.domain + " " + std::to_string(range.begin) + "-"
                    + std::to_string(range.end) + " is declared, but the mod has no record with a number in it: the "
                    "game keeps a declared range from every other mod even while it is empty, so leave it out until "
                    "the mod needs it (oymap mod ids adds a block then)");
            }
        }
    }

    // Against the registry's allocation list: another published mod's numbers that this mod's overlap. Advice before
    // the first release, when numbers can still change; the game refuses the pair only when both are on.
    if (!request.allocations.empty())
    {
        std::string text;
        std::string allocationError;
        std::vector<ModAllocation> allocations;

        if (!readBytes(request.allocations, text))
        {
            allocationError = "no file " + request.allocations.generic_string();
        }
        else
        {
            readModAllocations(text, allocations, allocationError);
        }

        if (!allocationError.empty())
        {
            report.notes.push_back("the registry's allocation list could not be read (" + allocationError
                + "): the mod's numbers were not compared with other published mods'");
        }

        std::vector<uint32_t> ownMaps;

        for (const Game::ContentIdClaim &claim : selection.claims)
        {
            if (claim.mod == mod.id && claim.domain == "maps")
            {
                ownMaps.push_back(claim.id);
            }
        }

        for (const ModAllocation &other : allocations)
        {
            if (other.mod == mod.id)
            {
                continue;
            }

            for (const Game::ContentModIdRange &range : mod.idRanges)
            {
                const std::string mine = "idRanges." + range.domain + " " + std::to_string(range.begin) + "-"
                    + std::to_string(range.end);

                for (const auto &[lookup, begin, end] : other.ranges)
                {
                    if (lookup == range.domain && range.begin <= end && begin <= range.end)
                    {
                        report.warnings.push_back(mine + " overlaps " + other.mod + "'s published "
                            + std::to_string(begin) + "-" + std::to_string(end) + " (the registry's allocation "
                            "list): the two mods could not be on together; before the first release take another "
                            "block (oymap mod ids) and renumber the records");
                    }
                }

                for (const uint32_t number : other.maps)
                {
                    if (range.domain == "maps" && number >= range.begin && number <= range.end
                        && std::find(ownMaps.begin(), ownMaps.end(), number) == ownMaps.end())
                    {
                        report.warnings.push_back(mine + " holds " + other.mod + "'s published map number "
                            + std::to_string(number) + " (the registry's allocation list)");
                    }
                }
            }

            for (const uint32_t number : ownMaps)
            {
                const bool taken = std::find(other.maps.begin(), other.maps.end(), number) != other.maps.end();
                const bool inside = std::any_of(other.ranges.begin(), other.ranges.end(), [number](const auto &range)
                    { return std::get<0>(range) == "maps" && number >= std::get<1>(range)
                          && number <= std::get<2>(range); });

                if (taken || inside)
                {
                    report.warnings.push_back("map number " + std::to_string(number) + (taken ? " is " : " lies in ")
                        + other.mod + "'s published map " + (taken ? "number" : "numbers") + " (the registry's "
                        "allocation list): give the map another number before the first release (oymap mod "
                        "map-number)");
                }
            }
        }
    }

    // Its records composed into the asset root's tables.
    ComposedTables composed;

    if (!composeModTables(request.assetRoot, selected, composed, errorMessage))
    {
        return false;
    }

    checkModScriptPrograms(request.assetRoot, scripted, composed, report);

    for (const std::string &problem : composed.problems)
    {
        const std::string prefix = mod.id + ": ";
        const std::string message = problem.starts_with(prefix) ? problem.substr(prefix.size()) : problem;
        if (std::find(report.problems.begin(), report.problems.end(), message) == report.problems.end())
        {
            report.problems.push_back(message);
        }
    }

    for (const Game::ContentModTableEntry &entry : mod.tables)
    {
        ModCheckContribution contribution;
        contribution.table = entry.table;
        contribution.operation = Game::contentModOperationName(entry.operation);
        contribution.file = entry.path;
        const auto provenance = composed.provenance.find(entry.table);

        if (provenance != composed.provenance.end())
        {
            for (const Game::ContentModRecordOrigin &record : provenance->second.records)
            {
                contribution.records += record.source.mod == mod.id && record.source.file == entry.path ? 1 : 0;
            }

            for (const Game::ContentModFieldOrigin &field : provenance->second.fields)
            {
                contribution.fields += field.source.mod == mod.id && field.source.file == entry.path ? 1 : 0;
            }
        }

        report.contributions.push_back(contribution);
    }

    if (composed.own.contains("hand_ins") && composed.provenance.contains("hand_ins"))
    {
        std::vector<Game::ContentModHandIn> handIns;
        std::string handInError;

        if (!Game::readContentModHandIns(composed.own["hand_ins"], composed.provenance["hand_ins"], handIns,
                handInError))
        {
            report.problems.push_back(handInError);
        }
    }

    // Its portraits and adventurers, as the game checks them (Game::contentModCharacterProblems).
    {
        std::vector<Game::ContentModHandIn> handIns;
        std::string handInError;

        if (composed.own.contains("hand_ins") && composed.provenance.contains("hand_ins"))
        {
            Game::readContentModHandIns(composed.own["hand_ins"], composed.provenance["hand_ins"], handIns,
                handInError);
        }

        const bool recruits = std::any_of(handIns.begin(), handIns.end(),
            [](const Game::ContentModHandIn &handIn) { return handIn.recruit != 0; });

        if (recruits || composed.provenance.contains("character_data") || composed.provenance.contains("roster"))
        {
            const auto rowsOf = [&](const std::string &sourcePath)
            {
                std::vector<Game::ContentModRow> rows = composed.files[sourcePath];
                std::string text;

                if (rows.empty() && readText(request.assetRoot / sourcePath, text))
                {
                    if (const std::optional<Engine::TextTable> parsed = Engine::TextTable::parseTabSeparated(text))
                    {
                        for (size_t index = 0; index < parsed->getRowCount(); ++index)
                        {
                            rows.push_back(parsed->getRow(index));
                        }
                    }
                }

                return rows;
            };
            // The checked mod's icons are in its folder, a required mod's in the mods folder.
            const auto modIconExists = [&](const std::string &modId, const std::string &icon)
            {
                const std::filesystem::path root = modId == mod.id ? folder : request.modsRoot / modId;
                std::error_code error;
                const std::string manifest = Game::contentModFaceAtlasManifestName(icon);
                std::string text;
                // A portrait frame its face atlas lists counts too: a release leaves those PNGs out.
                const std::vector<std::string> frames = !manifest.empty()
                        && readText(root / "assets" / "icons_x2" / manifest, text)
                    ? Game::contentModFaceAtlasFrames(text)
                    : std::vector<std::string>();
                return std::filesystem::exists(root / "assets" / "icons_x2" / (icon + ".png"), error)
                    || std::filesystem::exists(root / "assets" / "icons" / (icon + ".png"), error)
                    || std::find(frames.begin(), frames.end(), lowerCopy(icon)) != frames.end();
            };
            std::vector<std::string> characterWarnings;
            const std::vector<std::string> characterProblems = Game::contentModCharacterProblems(
                rowsOf("engine/data_tables/character_data.txt"), composed.provenance["character_data"],
                rowsOf("engine/data_tables/roster.txt"), composed.provenance["roster"], handIns, modIconExists,
                characterWarnings);
            report.problems.insert(report.problems.end(), characterProblems.begin(), characterProblems.end());
            // A portrait of another mod is there only while that mod is on: the picture's writer requires it.
            const std::vector<std::string> ownerProblems = Game::contentModRosterPictureOwnerProblems(
                rowsOf("engine/data_tables/roster.txt"), composed.provenance["roster"],
                composed.provenance["character_data"], [&selected](const std::string &writer, const std::string &owner)
                {
                    const auto found = std::find_if(selected.begin(), selected.end(),
                        [&writer](const Game::ContentModManifest &candidate) { return candidate.id == writer; });
                    return found != selected.end() && found->reaches(owner);
                });
            report.problems.insert(report.problems.end(), ownerProblems.begin(), ownerProblems.end());
            report.warnings.insert(report.warnings.end(), characterWarnings.begin(), characterWarnings.end());
        }
    }

    // Its music, loading pictures and the sounds its map additions place, as the game checks them
    // (Game::bindContentModMedia's rules in ContentModMedia.h).
    checkModMedia(request, folder, mod, selected, context, composed, report);

    checkModActorModels(request, folder, mod, composed, report);

    // Decorations solid by their model's collision mesh (`collision: mesh`, outdoor maps): the cooked model carries
    // one within the caps (OutdoorDecorationMeshCollision.h). Polygons per decoration name, for the per-map cap.
    std::map<std::string, size_t> meshCollisionPolygons;

    for (const Game::ContentModBinding &binding : mod.bindings)
    {
        if (binding.kind != "decoration_models" && binding.kind != "indoor_decoration_models")
        {
            continue;
        }

        // A binding at another path is the game's check (the file each kind is read from).
        std::string text;

        if (!readBytes(folder / binding.path, text))
        {
            continue;
        }

        try
        {
            const YAML::Node document = YAML::Load(text);

            for (const YAML::Node &entry : document["decorations"])
            {
                const std::string collision = entry["collision"].as<std::string>("");
                const std::string name = lowerCopy(entry["name"].as<std::string>(""));
                const std::string what = binding.path + ": decoration '" + name + "': ";

                if (collision != "mesh")
                {
                    if (!collision.empty() && collision != "model")
                    {
                        report.problems.push_back(what + "collision must be model or mesh, not " + collision);
                    }

                    continue;
                }

                if (binding.kind == "indoor_decoration_models")
                {
                    report.problems.push_back(what + "collision: mesh is for outdoor maps (decoration_models) only");
                    continue;
                }

                if (entry["mount"].as<std::string>("ground") != "ground" || entry["swing"])
                {
                    report.problems.push_back(what + "collision: mesh needs a model standing still on the ground "
                        "(no mount: wall, no swing)");
                    continue;
                }

                const std::string model = entry["model"].as<std::string>("");
                const std::filesystem::path modelFile = model.starts_with("assets/") ? folder / model
                    : request.assetRoot / model;
                std::string bytes;
                std::string error;

                if (!readBytes(modelFile, bytes))
                {
                    report.problems.push_back(what + "collision: mesh: " + model + " cannot be read");
                    continue;
                }

                const std::optional<Game::DecorationCollisionMesh> mesh = Game::readDecorationCollisionMesh(
                    std::span<const uint8_t>(reinterpret_cast<const uint8_t *>(bytes.data()), bytes.size()), error);

                if (!mesh)
                {
                    report.problems.push_back(what + "collision: mesh: " + model + ": " + error);
                    continue;
                }

                meshCollisionPolygons[name] = mesh->polygons.size();
            }
        }
        catch (const YAML::Exception &exception)
        {
            report.problems.push_back(binding.path + ": " + exception.what());
        }
    }

    // The maps it brings, adds to and patches. A map is the game's, the mod's own, or a new map of a mod it requires
    // (the whole dependency set: the game mounts those before this mod's additions and entrances are read).
    const std::vector<std::pair<std::string, std::string>> shipped = shippedMapFiles(request.assetRoot);
    const auto requiredModOfMap = [&required](const std::string &world,
                                      const std::string &file) -> const Game::ContentModManifest *
    {
        const std::string key = lowerCopy(file);

        for (const Game::ContentModManifest &requiredMod : required)
        {
            for (const Game::ContentModMapEntry &map : requiredMod.maps)
            {
                if (map.kind == Game::ContentModMapKindNew && lowerCopy(map.file) == key
                    && (world.empty() || map.world == world))
                {
                    return &requiredMod;
                }
            }
        }

        return nullptr;
    };
    const auto isMap = [&](const std::string &file)
    {
        const std::string key = lowerCopy(file);
        return std::any_of(shipped.begin(), shipped.end(),
                   [&key](const auto &map) { return lowerCopy(map.second) == key; })
            || std::any_of(mod.maps.begin(), mod.maps.end(), [&key](const Game::ContentModMapEntry &map)
                { return map.kind == Game::ContentModMapKindNew && map.file == key; })
            || requiredModOfMap({}, key) != nullptr;
    };

    // A new map's scene file (<stem>.scene.yml) beside it: the game takes other mods' additions to a mod's map only
    // when it has one.
    const auto hasSceneFile = [](const Game::ContentModMapEntry &map)
    {
        const std::string scene = "maps/" + lowerCopy(std::filesystem::path(map.file).stem().string()) + ".scene.yml";
        return std::any_of(map.files.begin(), map.files.end(),
            [&scene](const std::string &file) { return lowerCopy(file) == scene; });
    };

    const std::set<uint32_t> items = definedItems(request.assetRoot, composed);
    const Game::ItemDefinedCheck itemDefined = [&items](uint32_t itemId) { return items.contains(itemId); };

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        ModCheckMap checked{map.world, map.file, map.kind == Game::ContentModMapKindNew ? "new" : "overlay", 0};

        if (map.kind == Game::ContentModMapKindNew)
        {
            checkNewMapItems(folder, map, itemDefined, report);
        }

        if (map.kind == Game::ContentModMapKindNew && !hasSceneFile(map))
        {
            report.warnings.push_back("maps/" + map.file + " has no " + std::filesystem::path(map.file).stem().string()
                + ".scene.yml beside it: no other mod can add to it (oymap build writes one; copy it with the map)");
        }

        if (map.kind != Game::ContentModMapKindNew)
        {
            std::string error;
            const std::optional<std::vector<Game::ContentModMapAddition>> additions =
                Game::parseContentModMapAdditions(map.operationsText, error);

            const Game::ContentModManifest *pMapOwner = requiredModOfMap(map.world, map.file);
            checked.ofMod = pMapOwner != nullptr ? pMapOwner->id : std::string();

            if (!std::filesystem::exists(request.assetRoot / "worlds" / map.world / "maps" / map.file)
                && pMapOwner == nullptr)
            {
                report.problems.push_back(map.operationsPath + ": world " + map.world + " has no map " + map.file
                    + " (neither the game's nor a new map of a mod this one requires)");
            }

            if (pMapOwner != nullptr)
            {
                const auto owned = std::find_if(pMapOwner->maps.begin(), pMapOwner->maps.end(),
                    [&map](const Game::ContentModMapEntry &entry)
                    {
                        return entry.kind == Game::ContentModMapKindNew
                            && lowerCopy(entry.file) == lowerCopy(map.file);
                    });

                if (owned != pMapOwner->maps.end() && !hasSceneFile(*owned))
                {
                    report.problems.push_back(map.operationsPath + ": " + pMapOwner->id + "'s " + map.file
                        + " comes without its scene file, and the game takes no additions to a map without one");
                }
            }

            if (!additions)
            {
                report.problems.push_back(map.operationsPath + ": " + error);
            }
            else
            {
                checked.additions = additions->size();
                std::vector<Game::ContentModMapAdditionSet> sets(1);
                sets[0].mod = mod.id;
                sets[0].additions = *additions;
                sets[0].decorationIds.assign(additions->size(), 0);
                sets[0].monsterIds.assign(additions->size(), 0);

                for (const std::string &problem : Game::numberContentModMapAdditions(sets))
                {
                    report.problems.push_back(map.operationsPath + ": " + problem);
                }

                size_t collisionPolygons = 0;

                for (const Game::ContentModMapAddition &addition : *additions)
                {
                    const auto meshCollision = meshCollisionPolygons.find(lowerCopy(addition.decoration));

                    if (meshCollision != meshCollisionPolygons.end())
                    {
                        collisionPolygons += meshCollision->second;
                    }

                    for (const uint32_t itemId : addition.items)
                    {
                        if (!itemDefined(itemId))
                        {
                            report.problems.push_back(map.operationsPath + ":" + std::to_string(addition.line) + ": "
                                + addition.id + " names item " + std::to_string(itemId) + ", which neither the game "
                                "nor the mod has (items.txt)");
                        }
                    }

                    if (addition.travel && !isMap(addition.travel->map))
                    {
                        report.problems.push_back(map.operationsPath + ":" + std::to_string(addition.line) + ": "
                            + addition.id + " leads to " + addition.travel->map + ", which neither the game nor the "
                            "mod has");
                    }
                }

                if (collisionPolygons > Game::DecorationCollisionMaxPolygonsPerMap)
                {
                    report.problems.push_back(map.operationsPath + ": its decorations with collision: mesh place "
                        + std::to_string(collisionPolygons) + " collision polygons, more than "
                        + std::to_string(Game::DecorationCollisionMaxPolygonsPerMap) + " on one map");
                }
            }
        }

        report.maps.push_back(checked);
    }

    // Every new map belongs to a continent (GameDataLoader::checkContentBolsterMaps): its bolster_maps row's, else its
    // world's, the continent of the world's start map (releases packed before 2026-12-20 have no row for their
    // dungeons), noted. Refused when neither gives one, or the continent has no continent_settings row: the
    // engine's and the worlds' own.
    std::set<std::string> continents;
    std::vector<std::filesystem::path> continentTables = {
        request.assetRoot / "engine" / "data_tables" / "continent_settings.txt"};
    std::error_code worldsError;

    for (std::filesystem::directory_iterator entry(request.assetRoot / "worlds", worldsError), end;
         !worldsError && entry != end; entry.increment(worldsError))
    {
        continentTables.push_back(entry->path() / "data_tables" / "continent_settings.txt");
    }

    for (const std::filesystem::path &path : continentTables)
    {
        std::string text;

        if (const std::optional<Engine::TextTable> table =
                readText(path, text) ? Engine::TextTable::parseTabSeparated(text) : std::nullopt)
        {
            for (size_t index = 0; index < table->getRowCount(); ++index)
            {
                if (!table->getRow(index).empty())
                {
                    continents.insert(trimmedCopy(table->getRow(index)[0]));
                }
            }
        }
    }

    // A map's number by its file, and a number's continent: the composed tables, else the game's own bolster_maps.
    const auto numberOfMap = [&composed](const std::string &file)
    {
        std::string number;

        for (const Game::ContentModRow &row : composed.files["engine/data_tables/map_stats.txt"])
        {
            if (row.size() > 2 && lowerCopy(trimmedCopy(row[2])) == lowerCopy(file))
            {
                number = trimmedCopy(row[0]);
            }
        }

        return number;
    };
    std::vector<Game::ContentModRow> bolsterRows = composed.files["engine/data_tables/bolster_maps.txt"];

    if (bolsterRows.empty())
    {
        std::string text;

        if (const std::optional<Engine::TextTable> table =
                readText(request.assetRoot / "engine" / "data_tables" / "bolster_maps.txt", text)
                ? Engine::TextTable::parseTabSeparated(text) : std::nullopt)
        {
            for (size_t index = 0; index < table->getRowCount(); ++index)
            {
                bolsterRows.push_back(table->getRow(index));
            }
        }
    }

    const auto continentOfNumber = [&bolsterRows](const std::string &number)
    {
        std::string continent;

        for (const Game::ContentModRow &row : bolsterRows)
        {
            if (row.size() > 2 && trimmedCopy(row[0]) == number)
            {
                continent = trimmedCopy(row[2]);
            }
        }

        return continent;
    };

    for (const Game::ContentModMapEntry &map : mod.maps)
    {
        if (map.kind != Game::ContentModMapKindNew)
        {
            continue;
        }

        const std::string number = numberOfMap(map.file);

        if (number.empty())
        {
            continue;
        }

        std::string continent = continentOfNumber(number);

        if (continent.empty() || continent == "0")
        {
            const std::string start = textOf(childOf(readYaml(request.assetRoot / "worlds" / map.world / "world.yml"),
                "start"), "map");
            const std::string startNumber = start.empty() ? std::string() : numberOfMap(start);
            continent = startNumber.empty() ? std::string() : continentOfNumber(startNumber);

            if (!continent.empty() && continent != "0")
            {
                report.warnings.push_back(mod.id + ": its new map " + map.file + " has no bolster_maps row with a "
                    "continent: it is on its world's, " + continent + " (that of " + start + "). oymap mod pack "
                    "writes the row");
            }
        }

        if (continent.empty() || continent == "0")
        {
            report.problems.push_back(Game::contentModMapWithoutContinentProblem(mod.id, map.file, std::stoi(number)));
        }
        else if (!continents.contains(continent))
        {
            report.problems.push_back(mod.id + ": its new map " + map.file + " is on continent " + continent
                + ", which continent_settings has no row for");
        }
    }

    // A shipped map whose row it patches.
    if (composed.provenance.contains("map_stats"))
    {
        const Game::ContentModTableProvenance &provenance = composed.provenance["map_stats"];
        const Game::ContentModTableDescriptor descriptor = Game::mapStatsModTable(shipped);

        for (const Game::ContentModFieldOrigin &field : provenance.fields)
        {
            if (field.source.mod != mod.id || provenance.findRecord(field.key) != nullptr)
            {
                continue;
            }

            for (const Game::ContentModRow &row : composed.files["engine/data_tables/map_stats.txt"])
            {
                const std::optional<Game::ContentModRowIdentity> identity = descriptor.identify(row);

                if (!identity || identity->key != field.key || row.size() <= 2)
                {
                    continue;
                }

                const std::string file = lowerCopy(trimmedCopy(row[2]));
                const std::string world = field.key.starts_with("world.")
                    ? field.key.substr(6, field.key.find('.', 6) - 6) : std::string();

                if (std::none_of(report.maps.begin(), report.maps.end(),
                        [&file](const ModCheckMap &map) { return map.file == file; }))
                {
                    report.maps.push_back({world, file, "patched", 0});
                }
            }
        }
    }

    // Under the MAW ruleset, whichever ruleset a game plays it in.
    checkModUnderMaw(request.assetRoot, folder, mod, composed, report);

    // Its catalogues: each must parse, and keep its English's placeholders and codes.
    // An add-on's against the texts of the mod it translates; without that mod (a problem above) nothing is stale.
    std::vector<ModText> texts;
    std::vector<std::string> textWarnings;
    const bool textsKnown = translatedModTexts(folder, mod, required, request.modsRoot, composed, texts, textWarnings);

    if (!mod.isTranslationAddOn())
    {
        report.warnings.insert(report.warnings.end(), textWarnings.begin(), textWarnings.end());
    }

    for (const std::string &language : mod.translationLanguages)
    {
        const std::string path = Game::contentModTranslationPath(language);
        std::string text;
        std::string poError;
        readText(folder / path, text);
        const std::optional<Engine::PoFile> catalogue = Engine::parsePoFile(text, poError);

        if (!catalogue)
        {
            report.problems.push_back(path + ": " + poError);
            continue;
        }

        for (const Engine::PoEntry &entry : catalogue->entries)
        {
            const std::string where = path + ":" + std::to_string(entry.line) + ": ";

            for (size_t form = 0; form < entry.translations.size(); ++form)
            {
                const std::string &english = form > 0 && !entry.englishPlural.empty() ? entry.englishPlural
                                                                                       : entry.english;
                const std::string mismatch = entry.translations[form].empty() || entry.fuzzy
                    ? std::string() : Engine::translationMismatch(english, entry.translations[form]);

                if (!mismatch.empty())
                {
                    report.problems.push_back(where + mismatch);
                }
            }

            if (textsKnown && std::none_of(texts.begin(), texts.end(), [&entry](const ModText &modText)
                    { return modText.context == entry.context && modText.english == entry.english; }))
            {
                report.warnings.push_back(where + "translates a text " + (mod.isTranslationAddOn()
                    ? "the mod it translates, " + mod.translationFor + ", does not have" : std::string("the mod does "
                    "not have")) + " (stale; tools/l10n.py update --mod refreshes it)");
            }
        }
    }

    // Each other content mod of the mods folder on before it: what the game would refuse of the pair.
    for (const Game::ContentModManifest &other : others)
    {
        if (other.isTranslationAddOn() || std::find(report.requiredMods.begin(), report.requiredMods.end(), other.id)
                != report.requiredMods.end() || other.requiresMod(mod.id) || !report.problems.empty())
        {
            continue;
        }

        std::vector<Game::ContentModManifest> pair = required;
        pair.push_back(other);
        pair.push_back(mod);
        const Game::ContentModSelection both = Game::resolveContentModSelection(pair, context);

        if (both.findRefusal(other.id) != nullptr)
        {
            report.warnings.push_back("not checked against " + other.id + ", which the game refuses on its own: "
                + both.findRefusal(other.id)->reason);
            continue;
        }

        if (const Game::ContentModRefusal *pRefusal = both.findRefusal(mod.id))
        {
            report.conflicts.push_back(other.id + ": " + pRefusal->reason);
            continue;
        }

        ComposedTables together;

        if (!composeModTables(request.assetRoot, pair, together, errorMessage))
        {
            return false;
        }

        for (const std::string &problem : together.problems)
        {
            report.conflicts.push_back(other.id + ": " + problem);
        }
    }

    return true;
}

void writeModCheckReport(const ModCheckReport &report, JsonWriter &writer)
{
    writer.field("id", report.id);
    writer.field("name", report.name);
    writer.field("version", report.version);
    writer.field("clean", report.clean());
    writeStringList(writer, "requires", report.requiredMods);
    writeStringList(writer, "problems", report.problems);
    writeStringList(writer, "conflicts", report.conflicts);
    writeStringList(writer, "warnings", report.warnings);
    writeStringList(writer, "notes", report.notes);
    writer.key("contributions");
    writer.beginArray();

    for (const ModCheckContribution &contribution : report.contributions)
    {
        writer.beginObject();
        writer.field("table", contribution.table);
        writer.field("operation", contribution.operation);
        writer.field("file", contribution.file);
        writer.field("records", uint64_t(contribution.records));
        writer.field("fields", uint64_t(contribution.fields));
        writer.endObject();
    }

    writer.endArray();
    writeStringList(writer, "owns", report.owns);
    writer.key("maps");
    writer.beginArray();

    for (const ModCheckMap &map : report.maps)
    {
        writer.beginObject();
        writer.field("world", map.world);
        writer.field("file", map.file);
        writer.field("kind", map.kind);
        writer.field("additions", uint64_t(map.additions));

        if (!map.ofMod.empty())
        {
            writer.field("of_mod", map.ofMod);
        }

        writer.endObject();
    }

    writer.endArray();
    writeStringList(writer, "maw", report.maw);
    writeStringList(writer, "languages", report.languages);
    writeStringList(writer, "worlds", report.worlds);
}

namespace
{
std::filesystem::path absoluteModFolder(const std::filesystem::path &modFolder)
{
    std::error_code error;
    std::filesystem::path folder = std::filesystem::absolute(modFolder, error).lexically_normal();

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    return folder;
}

// The folder a mod's required mods are read from: the mods folder given, else the folder that holds the mod.
std::filesystem::path requiredModsRoot(const std::filesystem::path &modFolder, const std::filesystem::path &modsRoot)
{
    std::filesystem::path folder = modFolder;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    return modsRoot.empty() ? folder.parent_path() : modsRoot;
}

std::string checkScenarioEnabledText(const ModCheckReport &report)
{
    std::string enabled;

    for (const std::string &id : report.requiredMods)
    {
        enabled += id + ", ";
    }

    return "format: 1\nenabled: [" + enabled + report.id + "]\n";
}
}

std::string modCheckScenario(const ModCheckReport &report, const std::filesystem::path &modFolder,
    const std::filesystem::path &modsRoot, const std::filesystem::path &fixture)
{
    std::error_code error;
    const std::filesystem::path folder = absoluteModFolder(modFolder);
    const std::filesystem::path required =
        std::filesystem::absolute(requiredModsRoot(modFolder, modsRoot), error).lexically_normal();
    // A world it plays in, and a new game on a map of the game it changes (else at the world's own start).
    const std::string world = !report.worlds.empty() ? report.worlds.front()
        : report.maps.empty()                        ? std::string("mm6")
                                                     : report.maps.front().world;
    const auto shipped = std::find_if(report.maps.begin(), report.maps.end(), [&world](const ModCheckMap &map)
        { return map.kind != "new" && map.ofMod.empty() && map.world == world; });
    const std::string start = shipped == report.maps.end() ? std::string("{}")
                                                           : "{start_map: " + shipped->file + "}";
    const std::string modsLine = "  - console: {line: mods, expect_contains: \"" + report.id + " " + report.version
        + ": on, content mod\"}\n";
    std::string text = "# The headless game check of content mod " + report.id + " " + report.version + ", written by "
        "oymap mod check --scenario\n# (tests/scenarios/mods/check_template.yml is its example). The run's mods "
        "folder holds the mod and the mods it\n# requires and nothing else: the game copies each folder under "
        "`extra` beside the fixture, whose enabled.yml turns\n# them on in order. A new game, each map the mod "
        "brings or changes loaded, a save, its load, and the mod and\n# the map checked again.\nid: mods.check."
        + report.id + "\ntitle: \"Content mod " + report.id + " " + report.version
        + ": on, every map it touches loads, a save loads\"\nworld: " + world + "\nmode: faithful\n"
        "tags: [mods, check]\nmods:\n  fixture: \"" + std::filesystem::absolute(fixture, error).lexically_normal()
        .generic_string() + "\"\n  extra:\n";

    for (const std::string &id : report.requiredMods)
    {
        text += "    - \"" + (required / id).generic_string() + "\"\n";
    }

    text += "    - \"" + folder.generic_string() + "\"\nsteps:\n  - new_game_flow: " + start
        + "\n  - advance_runtime: {seconds: 0.5}\n" + modsLine;

    for (const ModCheckMap &map : report.maps)
    {
        text += "  - load_map: {map: " + map.file + "}\n  - advance_runtime: {seconds: 0.5}\n  - assert: {map: "
            + map.file + "}\n";
    }

    // A save with the mods in its record, loaded again: the game compares each mod's version and bytes.
    text += "  - save_game: {name: mod_check}\n  - load_game: {name: mod_check}\n  - advance_runtime: {seconds: 0.5}\n"
        + modsLine;

    if (!report.maps.empty())
    {
        text += "  - assert: {map: " + report.maps.back().file + "}\n";
    }

    return text;
}

bool writeModCheckScenario(const ModCheckReport &report, const std::filesystem::path &modFolder,
    const std::filesystem::path &modsRoot, const std::filesystem::path &scenarioFile, std::string &errorMessage)
{
    std::filesystem::path fixture = scenarioFile;
    fixture.replace_extension();
    fixture += "_mods";
    std::error_code error;

    for (std::filesystem::directory_iterator entry(fixture, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->path().filename() != "enabled.yml")
        {
            errorMessage = fixture.generic_string() + ", the scenario's fixture folder, holds "
                + entry->path().filename().generic_string() + ": the run would copy it in as a mod; delete the "
                "folder or give --scenario another file name";
            return false;
        }
    }

    return writeTextFileAtomically(fixture / "enabled.yml", checkScenarioEnabledText(report), errorMessage)
        && writeTextFileAtomically(scenarioFile,
            modCheckScenario(report, modFolder, modsRoot, fixture), errorMessage);
}

bool stageContentMod(const std::filesystem::path &modFolder, const std::filesystem::path &assetRoot,
    const std::filesystem::path &mount, std::vector<std::string> &tables, std::vector<std::string> &warnings,
    std::string &errorMessage, const std::filesystem::path &modsRoot)
{
    const std::optional<Game::ContentModManifest> manifest = readContentModAt(modFolder, errorMessage);

    if (!manifest)
    {
        return false;
    }

    // The mods it requires, from the mods folder given, else from the folder that holds it.
    const std::filesystem::path requiredRoot = requiredModsRoot(modFolder, modsRoot);
    std::vector<std::string> missing;
    std::vector<Game::ContentModManifest> selected =
        requiredModsOf(*manifest, contentModsIn(requiredRoot, manifest->id, warnings), missing);

    if (!missing.empty())
    {
        errorMessage = "it requires " + missing.front() + ", which is not in " + requiredRoot.string()
            + (modsRoot.empty() ? " beside it (give the folder that holds it with --mods)" : "");
        return false;
    }

    selected.push_back(*manifest);
    ComposedTables composed;

    if (!composeModTables(assetRoot, selected, composed, errorMessage))
    {
        return false;
    }

    if (!composed.problems.empty())
    {
        errorMessage = "its records do not compose: " + composed.problems.front() + " (oymap mod check lists every "
            "problem)";
        return false;
    }

    for (const auto &entry : composed.files)
    {
        const std::string &sourcePath = entry.first;

        if (!writeTextFileAtomically(mount / sourcePath, tableText(composed, sourcePath), errorMessage))
        {
            return false;
        }

        tables.push_back(sourcePath);
    }

    // Which mods the tables hold, for what Map Studio reads from their folders (core/StagedMods.h).
    std::vector<std::filesystem::path> folders;

    for (const Game::ContentModManifest &required : selected)
    {
        folders.push_back(required.id == manifest->id ? modFolder : requiredRoot / required.id);
    }

    if (!writeTextFileAtomically(mount / StagedModsFileName, stagedModsRecordText(folders), errorMessage))
    {
        return false;
    }

    tables.push_back(StagedModsFileName);
    return true;
}

// The mod whose maps/ folder holds `mapFile`, after the mods it requires (read from beside it), in the game's order.
std::vector<StagedContentMod> contentModsOfMapFile(const std::filesystem::path &mapFile,
    std::vector<std::string> &warnings)
{
    std::error_code error;
    const std::filesystem::path maps = std::filesystem::absolute(mapFile, error).lexically_normal().parent_path();
    const std::filesystem::path folder = maps.parent_path();
    std::vector<StagedContentMod> mods;

    if (maps.filename() != "maps" || !std::filesystem::is_regular_file(folder / "mod.yml", error))
    {
        return mods;
    }

    std::string readError;
    const std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, readError);

    if (!manifest)
    {
        warnings.push_back("the map's mod " + folder.generic_string() + " does not read: " + readError);
        return mods;
    }

    const std::filesystem::path requiredRoot = requiredModsRoot(folder, {});
    std::vector<std::string> missing;

    for (Game::ContentModManifest &required :
        requiredModsOf(*manifest, contentModsIn(requiredRoot, manifest->id, warnings), missing))
    {
        const std::filesystem::path requiredFolder = requiredRoot / required.id;
        mods.push_back({std::move(required), requiredFolder});
    }

    for (const std::string &id : missing)
    {
        warnings.push_back("the map's mod " + manifest->id + " requires " + id + ", which is not beside it in "
            + requiredRoot.generic_string());
    }

    mods.push_back({*manifest, folder});
    return mods;
}

bool contentModPot(const std::filesystem::path &modFolder, const std::filesystem::path &assetRoot, std::string &pot,
    std::vector<std::string> &warnings, std::string &errorMessage, const std::filesystem::path &modsRoot)
{
    const std::optional<Game::ContentModManifest> manifest = readContentModAt(modFolder, errorMessage);

    if (!manifest)
    {
        return false;
    }

    std::filesystem::path folder = modFolder;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    // The mods it requires (a translation add-on: the mod it translates, whose texts are the add-on's template).
    const std::filesystem::path requiredRoot = requiredModsRoot(modFolder, modsRoot);
    std::vector<std::string> missing;
    std::vector<Game::ContentModManifest> required = requiredModsOf(*manifest,
        contentModsIn(requiredRoot, manifest->id, warnings), missing);

    if (!missing.empty())
    {
        errorMessage = "it requires " + missing.front() + ", which is not in " + requiredRoot.string()
            + (modsRoot.empty() ? " beside it (give the folder that holds it with --mods)" : "");
        return false;
    }

    std::vector<Game::ContentModManifest> selected = required;
    selected.push_back(*manifest);
    ComposedTables composed;

    if (!composeModTables(assetRoot, selected, composed, errorMessage))
    {
        return false;
    }

    if (!composed.problems.empty())
    {
        errorMessage = "its records do not compose: " + composed.problems.front() + " (oymap mod check lists every "
            "problem)";
        return false;
    }

    std::vector<ModText> texts;
    translatedModTexts(folder, *manifest, required, requiredRoot, composed, texts, warnings);
    const std::string texted = manifest->isTranslationAddOn()
        ? manifest->translationFor + " (translated by the add-on " + manifest->id + " " + manifest->versionText + ")"
        : manifest->id + " " + manifest->versionText;
    pot = "# The texts of content mod " + texted + " to translate (oymap mod pot). A translation is\n"
        "# languages/<language>/text/mod.po in the mod's folder: tools/l10n.py update --mod <folder> <language>.\n"
        "msgid \"\"\nmsgstr \"\"\n\"Project-Id-Version: " + manifest->id + " "
        + manifest->versionText + "\\n\"\n\"MIME-Version: 1.0\\n\"\n\"Content-Type: text/plain; charset=UTF-8\\n\"\n"
        "\"Content-Transfer-Encoding: 8bit\\n\"\n";

    for (const ModText &text : texts)
    {
        pot += "\n";

        for (size_t start = 0; start < text.references.size(); start += 3)
        {
            std::string line = "#:";

            for (size_t index = start; index < std::min(start + 3, text.references.size()); ++index)
            {
                line += " " + text.references[index];
            }

            pot += line + "\n";
        }

        if (!text.context.empty())
        {
            pot += "msgctxt " + poQuoted(text.context) + "\n";
        }

        pot += "msgid " + poQuoted(text.english) + "\nmsgstr \"\"\n";
    }

    return true;
}

// The bands for mods' numbers sit above every block the game's worlds, rulesets and layers keep today (2026-12-20)
// and inside what each lookup can hold (Game::contentIdLimits).
const std::array<ModIdBand, 23> ModIdBands = {{
    {"maps", 20000, 32699, 10, 1, 0},
    {"qbits", 200000, 999999, 100, 1, 0},
    {"npcs", 20000, 32699, 50, 1, 0},
    {"npc_topics", 20000, 39999, 50, 1, 0},
    {"npc_texts", 20000, 39999, 50, 1, 0},
    {"houses", 20000, 39999, 20, 1, 0},
    {"items", 20000, 59999, 100, 1, 0},
    {"transport_locations", 1000, 9999, 10, 1, 0},
    {"monsters", 15001, 32700, 30, 3, 1},
    {"decorations", 10000, 29999, 20, 1, 0},
    {"sprites", 30000, 59999, 20, 1, 0},
    {"sounds", 30000, 49999, 20, 1, 0},
    {"music", 100000, 999999, 10, 1, 0},
    {"roster", 1000, 9999, 10, 1, 0},
    {"characters", 10000, 29999, 10, 1, 0},
    {"player_bits", 20000, 65535, 20, 1, 0},
    {"awards", 20000, 59999, 20, 1, 0},
    {"autonotes", 20000, 59999, 20, 1, 0},
    {"npc_greetings", 20000, 59999, 20, 1, 0},
    {"transitions", 20000, 59999, 20, 1, 0},
    {"house_movies", 20000, 59999, 10, 1, 0},
    {"objects", 20000, 32699, 10, 1, 0},
    {"voices", 200, 999, 2, 1, 0},
}};

namespace
{
uint32_t fnv1a(const std::string &text)
{
    uint32_t hash = 2166136261u;

    for (const char character : text)
    {
        hash = (hash ^ static_cast<uint8_t>(character)) * 16777619u;
    }

    return hash;
}

std::string replaceAll(std::string text, const std::string &from, const std::string &to)
{
    for (size_t at = text.find(from); at != std::string::npos; at = text.find(from, at + to.size()))
    {
        text.replace(at, from.size(), to);
    }

    return text;
}

// "my_mod" as "My Mod".
std::string displayNameOf(const std::string &id)
{
    std::string name;
    bool wordStart = true;

    for (const char character : id)
    {
        if (character == '_')
        {
            name += ' ';
            wordStart = true;
            continue;
        }

        name += wordStart ? static_cast<char>(std::toupper(static_cast<unsigned char>(character))) : character;
        wordStart = false;
    }

    return name;
}

std::string yamlQuoted(const std::string &text)
{
    return "\"" + replaceAll(replaceAll(text, "\\", "\\\\"), "\"", "\\\"") + "\"";
}

constexpr const char *ScaffoldAgents = R"(# @NAME@: an OpenYAMM content mod

The OpenYAMM core checkout is `@CORE@` (relative paths from this folder; set `OPENYAMM` if it is elsewhere, or
clone https://github.com/pjasicek/openyamm there). Before any work read `@CORE@/docs/modding/README.md`, the modding
root, and follow it.

- `mods/@ID@/`: the mod players install (`mod.yml`, `listing.yml`, `maps/`, `tables/`, `assets/`).
- `studio/<project>/`: Map Studio projects, built into the mod by `bash pack.sh`; `bash bake.sh <project>` bakes a
  map's lighting into `studio/<project>/bake/`, from where `pack.sh` takes it; `source/`: art sources.
- `tests/@ID@.yml`: the mod's scenario. `output/` and `dist/` are build output: never commit them.
)";

constexpr const char *ScaffoldReadme = R"(# @NAME@

A content mod for [OpenYAMM](https://github.com/pjasicek/openyamm) in @WORLDNAME@'s world.

## Install

Download `@ID@-<version>.zip` from this repository's releases and unpack it into the `mods` folder of your OpenYAMM
user data folder, so that `mods/@ID@/mod.yml` exists. Switch it on in the game's Mods screen (or add `@ID@` to
`mods/enabled.yml`) and start a new game. A save made with the mod loads only with it.

## Build

The layout is the one in OpenYAMM's modding guide (`docs/modding/README.md`), with the OpenYAMM repository
checked out beside this one: `bash pack.sh` builds the Map Studio projects under `studio/` into `mods/@ID@/`, and
`oymap mod zip mods/@ID@ --out dist` makes the release ZIP.

For dungeon and outdoor building faces, add one x4 PNG per texture to `mods/@ID@/assets/textures_x4/`.
Use the filename without `.png` in Studio. See `docs/modding/TEXTURES_AND_PROPS.md` for naming and sizes.
Run `bash pack.sh` after edits. It cooks both desktop and mobile textures. The ZIP omits the master.
)";

constexpr const char *ScaffoldIgnore = R"(/output/
/dist/
studio/*/build/
studio/*/.oymap/
/.cook/
__pycache__/
)";

constexpr const char *ScaffoldAttributes =
    R"(# A save records a fingerprint of the mod's files, byte for byte, and the registry pins a release ZIP's SHA-256:
# Git must never convert line endings in the mod (core.autocrlf on Windows would), nor in the projects and bakes its
# maps are built from. The scripts stay LF so that bash runs them from any checkout.
/mods/** -text
/studio/** -text
*.sh text eol=lf
)";

constexpr const char *ScaffoldEnabled = R"(format: 1
enabled: [@ID@]
)";

constexpr const char *ScaffoldListing =
    R"(# How the mod presents itself on the game's Mods screen and in the mod registry. Plain text, no Markdown.
# Rules: openyamm-studio/schema/listing.schema.json in the OpenYAMM repository. preview: a 1280x720 PNG taken in the
# game with the HUD off, saved as listing/preview.png; gallery: up to 8 more, each {image, caption}.
summary: "@NAME@: one plain sentence on what the mod adds."
description: |
  What the mod is, in a short paragraph of plain text.

  What it adds and how a player reaches it. It needs @WORLDNAME@'s world.
adds:
  - "One line for each thing the mod adds"
tags: [quest]
preview: listing/preview.png
)";

constexpr const char *ScaffoldScenario =
    R"(# The mod's headless check: the mod on in a new game of its world. Add steps that play what the mod
# adds (tests/scenarios/README.md, "Mods", in the OpenYAMM repository). Keep the version below equal to mod.yml's:
# set the release's version in mod.yml and here first, then run the final checks on exactly what is released.
# From the OpenYAMM checkout, with this file's absolute path (with --user-data the game enters that folder before
# it opens a relative one):
#   ./build/game/openyamm --headless-run-scenario <absolute path of this file> --scenario-no-color
id: mods.@ID@
title: "@NAME@: the mod is on in a new game"
world: @WORLD@
mode: faithful
tags: [mods]
mods:
  fixture: ../mods
steps:
  - new_game_flow: {start_map: @START@}
  - advance_runtime: {seconds: 0.5}
  - console: {line: mods, expect_contains: "@ID@ 0.1.0: on, content mod"}
)";

constexpr const char *ScaffoldPack = R"SH(#!/usr/bin/env bash
# Builds the mod's Map Studio projects (studio/<project>/) and packs them into mods/@ID@/ with
# `oymap mod pack --format 2`: each map with its scene, script and companions (maps/), the maps' map_stats and
# bolster_maps rows (tables/maps.yml, tables/bolster_maps.yml), an outdoor map's terrain materials and sky theme.
# mod.yml and the tables written by hand are kept; the pack names what mod.yml fails to declare. Builds go to output/
# (git-ignored). Written by `oymap mod new`; docs/modding/README.md in the OpenYAMM repository explains it.
#
#   bash pack.sh
#
# OPENYAMM=<core checkout> says where the core is (default: @CORE@, from this folder when relative). Needs Map Studio
# built there (openyamm-studio/build.sh), python3 with PyYAML, NumPy and Pillow (and SciPy for an outdoor project) and,
# once the mod has art to cook, the core's texture cooker (cmake --build build --target
# openyamm_model_texture_cook).
set -euo pipefail

# The projects under studio/, in build order: a project whose arrivals name another project's entrance comes after it.
projects=()

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
core="${OPENYAMM:-@CORE@}"
[[ "$core" == /* ]] || core="$here/$core"
core="$(cd "$core" && pwd)"
id=@ID@
oy="$core/openyamm-studio/build/oymap"
assets="$core/assets_dev"
mod="$here/mods/$id"
out="$here/output"
builds="$out/builds"
mount="$out/mount"

if [[ ! -x "$oy" ]]; then
    echo "pack.sh: $oy is missing: build Map Studio first ($core/openyamm-studio/build.sh)" >&2
    exit 1
fi

# Add only PNG masters for dungeon and building faces in assets/textures_x4/. The cooker makes both
# desktop and mobile textures, including installed models, portrait sets and loading pictures.
python3 "$core/tools/cook_mod.py" "$mod"

if (( ${#projects[@]} == 0 )); then
    echo "pack.sh: no projects listed (projects=(...) at the top of pack.sh): nothing to pack"
    exit 0
fi

mkdir -p "$builds" "$mount"

# The mod's own records (its monsters, NPCs, items, placed monster names) composed into the mount's tables, where the
# builds look names up.
"$oy" mod stage "$mod" --assets "$assets" --mount "$mount" > /dev/null

# Each project is validated, built into output/builds/<project id>/ and installed into the mount, where the next
# project finds its entrances; an outdoor project's terrain materials are made from its build.
dirs=()
for project in "${projects[@]}"; do
    dir="$here/studio/$project"
    pid="$(sed -n 's/^id:[[:space:]]*//p' "$dir/project.yml" | head -n 1 | tr -d "\"' ")"
    "$oy" validate "$dir" --assets "$assets" --mount "$mount"
    "$oy" build "$dir" --assets "$assets" --mount "$mount" --out "$builds/$pid"
    "$oy" install "$dir" --build "$builds/$pid" --mount "$mount" --assets "$assets"
    if grep -q '^kind:[[:space:]]*outdoor' "$dir/project.yml"; then
        python3 "$core/openyamm-studio/calibration/outdoor_materials.py" "$dir" --mount "$mount" \
            --build "$builds/$pid" --preview "$out/${pid}_materials.png"
    fi
    dirs+=("$dir")
done

"$oy" mod pack "${dirs[@]}" --format 2 --id "$id" --assets "$assets" --builds "$builds" --mount "$mount" \
    --out "$here/mods"

# A map's bake is made with Blender, never here: bake.sh makes it (MAPS.md "Lighting") and keeps it as a source in
# studio/<project>/bake/ (<map>.lighting, .bake.json and an outdoor map's .lamps and .landshade).
# tools/lighting/mod_bakes.py checks each against the hashes of everything it was baked from (the packed map and scene,
# the recipe, the lamps, the game's textures, sprites and models): a fresh bake goes into maps/, a stale one comes out
# (its map plays unbaked). A map is checked whenever its bake source or the mod's copy exists, so that deleting the
# source also takes the copy out of the mod rather than shipping lighting of an older map.
stale=()
for project in "${projects[@]}"; do
    stem="$(sed -n 's/^id:[[:space:]]*//p' "$here/studio/$project/project.yml" | head -n 1 | tr -d "\"' " \
        | tr '[:upper:]' '[:lower:]')"
    lighting="$here/studio/$project/bake/$stem.lighting"
    if [[ -e "$lighting" || -e "$mod/maps/$stem.lighting" ]]; then
        if ! python3 "$core/tools/lighting/mod_bakes.py" --mod "$mod" --assets "$assets" "$lighting"; then
            stale+=("$project")
        fi
    fi
done

echo "packed into $mod; check it: $oy mod check $mod --assets $assets --mods $here/mods"
if (( ${#stale[@]} > 0 )); then
    echo "pack.sh: a lighting bake is stale or missing; its map plays unbaked until it is baked again. Bake it" \
        "(Blender with Cycles and the game built: MAPS.md \"Lighting\"), then run pack.sh again:" >&2
    printf '  bash bake.sh %s\n' "${stale[@]}" >&2
    exit 1
fi
)SH";

constexpr const char *ScaffoldBake = R"SH(#!/usr/bin/env bash
# Bakes the lighting of one of the mod's maps with Blender and keeps the bake as a source beside its project, in
# studio/<project>/bake/ (<map>.lighting, its recipe <map>.bake.json, an outdoor map's .lamps and .landshade), where
# pack.sh checks it against the packed map and copies it into mods/@ID@/maps/. Written by `oymap mod new`;
# docs/modding/MAPS.md "Lighting" in the OpenYAMM repository explains the bake and its profile.
#
#   bash bake.sh <project> [baker arguments]      # --samples 16 for a draft
#
# <project> is a folder under studio/ with its bake profile, lighting.json. Run pack.sh first: the bake is made of the
# build it leaves in output/builds/<project id>/, installed into a private asset root (a hard-link copy of the core's
# assets_dev named `assets`, with the core's assets_source linked beside it for the original textures), so this folder
# must be on the core's file system. Then run pack.sh again: it copies the bake into the mod.
#
# OPENYAMM=<core checkout> says where the core is (default: @CORE@, from this folder when relative). Needs Blender with
# Cycles (`blender` on PATH, or BLENDER=<path>) and, in the core, Map Studio and the game built (build/game/openyamm:
# the baker asks it for the decoration placements and lights). HEAVY=<cap GB> runs Blender through the core's
# tools/heavy.sh (a memory guard, Linux with systemd only; 16 is our cap for a bake). Each run leaves its stage in
# output/bake-<project>.XXXXXX/ (the bake's reports and passes are in its bake/ folder): delete it when done.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
core="${OPENYAMM:-@CORE@}"
[[ "$core" == /* ]] || core="$here/$core"
core="$(cd "$core" && pwd)"
oy="$core/openyamm-studio/build/oymap"
out="$here/output"
blender="${BLENDER:-blender}"

project="${1:-}"
if [[ -z "$project" ]]; then
    echo "usage: bash bake.sh <project> [baker arguments]   (<project>: a folder under studio/)" >&2
    exit 2
fi
shift
studio="$here/studio/$project"
if [[ ! -f "$studio/project.yml" ]]; then
    echo "bake.sh: studio/$project/project.yml is missing: name a Map Studio project under studio/" >&2
    exit 2
fi

# The project's card: its id is the map's stem, its kind the map's type and baker.
card() {
    sed -n "s/^$1:[[:space:]]*//p" "$studio/project.yml" | head -n 1 | tr -d "\"' "
}
stem="$(card id)"
world="$(card world)"
if [[ "$(card kind)" == outdoor ]]; then
    ext=odm
    baker=bake_outdoor.py
else
    ext=blv
    baker=bake_indoor.py
fi
build="$out/builds/$stem"

if [[ ! -f "$studio/lighting.json" ]]; then
    echo "bake.sh: studio/$project/lighting.json is missing: write the map's bake profile (MAPS.md \"Lighting\")" >&2
    exit 1
fi
if [[ ! -f "$build/$stem.$ext" ]]; then
    echo "bake.sh: $build/$stem.$ext is missing: run pack.sh first" >&2
    exit 1
fi
if [[ ! -x "$oy" ]]; then
    echo "bake.sh: $oy is missing: build Map Studio first ($core/openyamm-studio/build.sh)" >&2
    exit 1
fi
if [[ ! -x "$core/build/game/openyamm" ]]; then
    echo "bake.sh: $core/build/game/openyamm is missing: build the game first" >&2
    exit 1
fi

heavy=()
if [[ -n "${HEAVY:-}" ]]; then
    heavy=("$core/tools/heavy.sh" "$HEAVY")
fi

# The private asset root. `cp -al` shares every file with the core's assets_dev by hard link: the install below writes
# new files and replaces table files by rename, never in place.
stage="$(mktemp -d "$out/bake-$project.XXXXXX")"
ln -s "$core/assets_source" "$stage/assets_source"
cp -al "$core/assets_dev" "$stage/assets"
# The game reads the desktop cook for scene export. Blender reads the x4 PNG for lighting.
faces="$here/mods/@ID@/assets/textures_x4"
if [[ -d "$faces" ]]; then
    cp -al "$faces" "$stage/assets/engine/"
fi
"$oy" install "$studio" --build "$build" --root "$stage/assets"

${heavy[@]+"${heavy[@]}"} "$blender" --background --factory-startup --python-exit-code 1 \
    --python "$core/tools/lighting/$baker" -- --assets "$stage/assets" --profile "$studio/lighting.json" \
    --output "$stage/bake" "$@"

files=("$stem.lighting" "$stem.bake.json")
if [[ $ext == odm ]]; then
    # The decoration lights summed into pages over the bake (bake_lamps.py), read from the bake as installed.
    cp "$stage/bake/$stem.lighting" "$stage/bake/$stem.bake.json" "$stage/assets/worlds/$world/maps/"
    python3 "$core/tools/lighting/bake_lamps.py" --installed "$stage/assets/worlds/$world/maps/$stem.lighting" \
        --assets "$stage/assets" --output "$stage/bake"
    for companion in lamps landshade; do
        if [[ -f "$stage/bake/$stem.$companion" ]]; then
            files+=("$stem.$companion")
        fi
    done
fi

# Keep the bake: each file as a new file, then a rename; a companion the new bake did not make goes.
mkdir -p "$studio/bake"
for file in "${files[@]}"; do
    cp "$stage/bake/$file" "$studio/bake/.$file.new"
    mv "$studio/bake/.$file.new" "$studio/bake/$file"
done
for companion in lamps landshade; do
    if [[ -f "$studio/bake/$stem.$companion" && ! -f "$stage/bake/$stem.$companion" ]]; then
        rm "$studio/bake/$stem.$companion"
    fi
done

echo "baked: ${files[*]} in $studio/bake/"
echo "stage (reports in its bake/ folder; delete it when done): $stage"
echo "now run pack.sh: it copies the bake into the mod's maps/"
)SH";

struct WorldStart
{
    const char *pWorld;
    const char *pName;
    const char *pStartMap;
};

constexpr std::array<WorldStart, 3> ScaffoldWorlds = {{
    {"mm6", "Might and Magic VI", "oute3.odm"},
    {"mm7", "Might and Magic VII", "7out01.odm"},
    {"mm8", "Might and Magic VIII", "out01.odm"},
}};

bool rangesOverlap(uint32_t begin, uint32_t end, uint32_t otherBegin, uint32_t otherEnd)
{
    return begin <= otherEnd && otherBegin <= end;
}

// Width and height of a PNG from its IHDR chunk, or nullopt when the bytes are no PNG.
std::optional<std::array<uint32_t, 2>> pngSize(const std::string &bytes)
{
    static const std::string Signature = "\x89PNG\r\n\x1a\n";

    if (bytes.size() < 24 || bytes.compare(0, Signature.size(), Signature) != 0 || bytes.compare(12, 4, "IHDR") != 0)
    {
        return std::nullopt;
    }

    const auto bigEndian = [&bytes](size_t at)
    {
        return static_cast<uint32_t>(static_cast<uint8_t>(bytes[at])) << 24
            | static_cast<uint32_t>(static_cast<uint8_t>(bytes[at + 1])) << 16
            | static_cast<uint32_t>(static_cast<uint8_t>(bytes[at + 2])) << 8
            | static_cast<uint32_t>(static_cast<uint8_t>(bytes[at + 3]));
    };
    return std::array<uint32_t, 2>{bigEndian(16), bigEndian(20)};
}

// The registry's rules for a listing image (openyamm-mods tools/registry_lib.py): PNG, 16:9, within the size range,
// at most 8 MiB.
std::string listingImageProblem(const std::filesystem::path &folder, const std::string &path, uint32_t minimumWidth,
    const std::string &what)
{
    std::string bytes;

    if (!readBytes(folder / path, bytes))
    {
        return "listing.yml: " + what + " " + path + " is missing";
    }

    if (bytes.size() > 8u * 1024u * 1024u)
    {
        return "listing.yml: " + what + " " + path + " is over 8 MiB";
    }

    const std::optional<std::array<uint32_t, 2>> size = pngSize(bytes);

    if (!size)
    {
        return "listing.yml: " + what + " " + path + " is not a PNG file";
    }

    const uint32_t width = (*size)[0];
    const uint32_t height = (*size)[1];
    const std::string text = std::to_string(width) + "x" + std::to_string(height);

    if (width < minimumWidth || width > 1920 || height < minimumWidth * 9 / 16 || height > 1080)
    {
        return "listing.yml: " + what + " " + path + " is " + text + "; it must be from "
            + std::to_string(minimumWidth) + "x" + std::to_string(minimumWidth * 9 / 16) + " to 1920x1080";
    }

    if (std::abs(static_cast<double>(width) / height - 16.0 / 9.0) > 0.01)
    {
        return "listing.yml: " + what + " " + path + " is " + text + ", not 16:9";
    }

    return {};
}

// The listing's problems as the registry's CI finds them (schema, images), or empty; `warnings` gets unused images.
std::string listingProblem(const std::filesystem::path &folder, std::vector<std::string> &warnings)
{
    std::string text;

    if (!readText(folder / "listing.yml", text))
    {
        warnings.push_back("no listing.yml: the Mods screen and the mod registry show a mod from it "
                           "(docs/modding/README.md, \"The listing\")");
        return {};
    }

    YAML::Node listing;

    try
    {
        listing = YAML::Load(text);
    }
    catch (const YAML::Exception &exception)
    {
        return std::string("listing.yml: ") + exception.what();
    }

    const std::vector<SchemaIssue> issues = SchemaSet::builtIn().validate(listing, "listing.schema.json");

    if (!issues.empty())
    {
        std::string problem = "listing.yml does not match listing.schema.json:";

        for (const SchemaIssue &issue : issues)
        {
            problem += " " + (issue.path.empty() ? std::string("(top)") : issue.path) + ": " + issue.message + ";";
        }

        problem.pop_back();
        return problem;
    }

    std::set<std::string> used = {listing["preview"].Scalar()};

    if (const std::string problem = listingImageProblem(folder, listing["preview"].Scalar(), 1280, "preview");
        !problem.empty())
    {
        return problem;
    }

    if (const YAML::Node gallery = listing["gallery"]; gallery.IsSequence())
    {
        for (size_t index = 0; index < gallery.size(); ++index)
        {
            const std::string image = gallery[index]["image"].Scalar();
            used.insert(image);

            if (const std::string problem = listingImageProblem(folder, image, 960,
                    "gallery image " + std::to_string(index + 1));
                !problem.empty())
            {
                return problem;
            }
        }
    }

    std::error_code error;

    for (std::filesystem::directory_iterator entry(folder / "listing", error), end; !error && entry != end;
         entry.increment(error))
    {
        const std::string path = "listing/" + entry->path().filename().generic_string();

        if (entry->is_regular_file() && !used.contains(path))
        {
            warnings.push_back(path + " is not used by listing.yml; the registry warns about it");
        }
    }

    return {};
}
}

bool readModAllocations(const std::string &text, std::vector<ModAllocation> &allocations, std::string &errorMessage)
{
    allocations.clear();

    try
    {
        // JSON is read as YAML's flow form.
        const YAML::Node document = YAML::Load(text);

        if (!document.IsMap() || document["format"].as<int>(0) != 1 || !document["mods"].IsMap())
        {
            errorMessage = "it is no allocation list of format 1 ({\"format\": 1, \"mods\": {...}})";
            return false;
        }

        for (const auto &entry : document["mods"])
        {
            ModAllocation allocation;
            allocation.mod = entry.first.as<std::string>();
            const YAML::Node ranges = entry.second["ranges"];
            const YAML::Node maps = entry.second["maps"];

            if (ranges.IsMap())
            {
                for (const auto &lookup : ranges)
                {
                    for (const YAML::Node &span : lookup.second)
                    {
                        allocation.ranges.emplace_back(lookup.first.as<std::string>(), span[0].as<uint32_t>(),
                            span[1].as<uint32_t>());
                    }
                }
            }

            if (maps.IsSequence())
            {
                for (const YAML::Node &number : maps)
                {
                    allocation.maps.push_back(number.as<uint32_t>());
                }
            }

            allocations.push_back(std::move(allocation));
        }
    }
    catch (const YAML::Exception &exception)
    {
        allocations.clear();
        errorMessage = std::string("it does not read: ") + exception.what();
        return false;
    }

    return true;
}

bool proposeModIdRanges(const ModIdRequest &request, std::vector<ModIdBlock> &blocks, std::vector<std::string> &notes,
    std::string &errorMessage)
{
    blocks.clear();
    Game::ContentModSelectionContext context;

    if (!selectionContextOf(request.assetRoot, context, errorMessage))
    {
        return false;
    }

    std::vector<std::string> warnings;
    const std::vector<Game::ContentModManifest> others = contentModsIn(request.modsRoot, request.id, warnings);
    std::vector<ModAllocation> allocations;

    if (!request.allocations.empty())
    {
        std::string text;
        std::string allocationError = "no file " + request.allocations.generic_string();

        if (!readBytes(request.allocations, text) || !readModAllocations(text, allocations, allocationError))
        {
            notes.push_back("the registry's allocation list could not be read (" + allocationError
                + "): the blocks were chosen without it");
        }
    }

    const uint32_t hash = fnv1a(request.id);

    for (const std::string &wanted : request.domains)
    {
        const auto band = std::find_if(ModIdBands.begin(), ModIdBands.end(),
            [&wanted](const ModIdBand &candidate) { return wanted == candidate.pDomain; });

        if (band == ModIdBands.end())
        {
            std::string known;

            for (const ModIdBand &candidate : ModIdBands)
            {
                known += std::string(known.empty() ? "" : ", ") + candidate.pDomain;
            }

            errorMessage = "no block can be proposed for '" + wanted + "': the domains with a band for mods are "
                + known + " (another domain's numbers are chosen by hand, clear of the game's: docs/NAMED_MODS.md)";
            return false;
        }

        if (std::any_of(blocks.begin(), blocks.end(),
                [&wanted](const ModIdBlock &block) { return block.domain == wanted; }))
        {
            continue;
        }

        const std::string domain = Game::contentIdReservation(request.id, band->pDomain, 0, 0).domain;
        const uint32_t first = band->first + (band->alignment + band->alignmentOffset - band->first % band->alignment)
            % band->alignment;
        const uint32_t count = (band->last - first + 1) / band->block;
        bool found = false;

        for (uint32_t attempt = 0; attempt < count && !found; ++attempt)
        {
            const uint32_t begin = first + ((hash + attempt) % count) * band->block;
            const uint32_t end = begin + band->block - 1;
            const bool reserved = std::any_of(context.reservations.begin(), context.reservations.end(),
                [&](const Game::ContentIdReservation &reservation)
                {
                    return reservation.domain == domain
                        && rangesOverlap(begin, end, reservation.begin, reservation.end);
                });
            const bool taken = std::any_of(others.begin(), others.end(), [&](const Game::ContentModManifest &other)
                {
                    return std::any_of(other.idRanges.begin(), other.idRanges.end(),
                        [&](const Game::ContentModIdRange &range)
                        {
                            return Game::contentIdReservation(other.id, range.domain, 0, 0).domain == domain
                                && rangesOverlap(begin, end, range.begin, range.end);
                        });
                });
            // Another mod's published numbers: its ranges of the lookup, and for maps its map numbers.
            const bool published = std::any_of(allocations.begin(), allocations.end(),
                [&](const ModAllocation &other)
                {
                    return other.mod != request.id
                        && (std::any_of(other.ranges.begin(), other.ranges.end(), [&](const auto &range)
                               { return std::get<0>(range) == domain
                                     && rangesOverlap(begin, end, std::get<1>(range), std::get<2>(range)); })
                            || (domain == "maps" && std::any_of(other.maps.begin(), other.maps.end(),
                                   [&](uint32_t number) { return number >= begin && number <= end; })));
                });

            if (!reserved && !taken && !published)
            {
                blocks.push_back({band->pDomain, begin, end});
                found = true;
            }
        }

        if (!found)
        {
            errorMessage = std::string("no free block of ") + band->pDomain + " numbers is left in "
                + std::to_string(band->first) + "-" + std::to_string(band->last);
            return false;
        }
    }

    return true;
}

bool addModIdRanges(const ModIdsRequest &request, ModIdsResult &result, std::string &errorMessage)
{
    result = ModIdsResult();
    std::filesystem::path folder = request.modFolder;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    const std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, errorMessage);

    if (!manifest)
    {
        return false;
    }

    ModIdRequest proposal;
    proposal.id = manifest->id;
    proposal.assetRoot = request.assetRoot;
    proposal.modsRoot = request.modsRoot;
    proposal.allocations = request.allocations;

    for (const std::string &domain : request.domains)
    {
        const std::string lookup = Game::contentIdReservation(manifest->id, domain, 0, 0).domain;

        if (const Game::ContentModIdRange *pRange = manifest->findIdRange(lookup))
        {
            result.notes.push_back("mod.yml declares " + domain + " already (" + std::to_string(pRange->begin) + "-"
                + std::to_string(pRange->end) + "): kept");
            continue;
        }

        proposal.domains.push_back(domain);
    }

    if (!proposeModIdRanges(proposal, result.blocks, result.notes, errorMessage))
    {
        return false;
    }

    if (result.blocks.empty() || request.dryRun)
    {
        return true;
    }

    // The new lines go under the file's `idRanges:` key, after its last entry; the rest of the text stays as written.
    std::string text;
    readText(folder / "mod.yml", text);
    std::vector<std::string> lines;
    std::istringstream stream(text);

    for (std::string line; std::getline(stream, line);)
    {
        lines.push_back(line);
    }

    const auto key = std::find_if(lines.begin(), lines.end(),
        [](const std::string &line) { return line.starts_with("idRanges:"); });
    std::string indent = "  ";
    std::string added;
    size_t insertAt = lines.size();
    bool foldable = true;

    if (key != lines.end())
    {
        std::string rest = trimmedCopy(key->substr(9));
        rest = trimmedCopy(rest.substr(0, rest.find('#')));
        foldable = rest.empty() || rest == "{}";
        size_t last = size_t(key - lines.begin());

        for (size_t index = last + 1; index < lines.size(); ++index)
        {
            const std::string &line = lines[index];
            const bool indented = line.starts_with(" ") || line.starts_with("\t");

            if (!indented && !trimmedCopy(line).empty() && !line.starts_with("#"))
            {
                break;
            }

            if (indented && !trimmedCopy(line).empty() && !trimmedCopy(line).starts_with("#"))
            {
                if (last == size_t(key - lines.begin()))
                {
                    indent = line.substr(0, line.find_first_not_of(" \t"));
                }

                last = index;
            }
        }

        *key = "idRanges:";
        insertAt = last + 1;
    }
    else
    {
        lines.push_back("idRanges:");
        insertAt = lines.size();
    }

    std::vector<std::string> newLines;

    for (const ModIdBlock &block : result.blocks)
    {
        newLines.push_back(indent + block.domain + ": {begin: " + std::to_string(block.begin) + ", end: "
            + std::to_string(block.end) + "}");
        added += "\n  " + newLines.back().substr(indent.size());
    }

    lines.insert(lines.begin() + std::ptrdiff_t(insertAt), newLines.begin(), newLines.end());
    std::string edited;

    for (const std::string &line : lines)
    {
        edited += line + "\n";
    }

    std::string parseError;
    const std::optional<Game::ContentModManifest> reread = foldable
        ? Game::parseContentModManifest(edited, manifest->id, parseError) : std::nullopt;
    const bool allThere = reread && std::all_of(result.blocks.begin(), result.blocks.end(),
        [&](const ModIdBlock &block)
        {
            const Game::ContentModIdRange *pRange =
                reread->findIdRange(Game::contentIdReservation(manifest->id, block.domain, 0, 0).domain);
            return pRange != nullptr && pRange->begin == block.begin && pRange->end == block.end;
        });

    if (!allThere)
    {
        errorMessage = "mod.yml's idRanges is not written one domain a line, so the lines were not added"
            + (parseError.empty() ? std::string() : " (" + parseError + ")") + ": add under idRanges by hand:" + added;
        return false;
    }

    return writeTextFileAtomically(folder / "mod.yml", edited, errorMessage);
}

bool scaffoldMod(const ModScaffoldRequest &request, ModScaffoldResult &result, std::string &errorMessage)
{
    result = ModScaffoldResult();

    if (!Game::isValidNamedModId(request.id) || request.id.size() > Game::ContentModIdMaxLength
        || !std::isalpha(static_cast<unsigned char>(request.id.front())))
    {
        errorMessage = "a mod id is a lower case letter, then lower case letters, digits and underscores, at most "
            + std::to_string(Game::ContentModIdMaxLength) + " characters: '" + request.id + "'";
        return false;
    }

    const auto world = std::find_if(ScaffoldWorlds.begin(), ScaffoldWorlds.end(),
        [&request](const WorldStart &start) { return request.world == start.pWorld; });

    if (world == ScaffoldWorlds.end())
    {
        errorMessage = "--world is mm6, mm7 or mm8";
        return false;
    }

    std::error_code error;
    const std::filesystem::path folder = std::filesystem::weakly_canonical(std::filesystem::absolute(request.folder));
    const std::filesystem::path core =
        std::filesystem::weakly_canonical(std::filesystem::absolute(request.assetRoot)).parent_path();

    if (std::filesystem::exists(folder) && !std::filesystem::is_empty(folder, error))
    {
        errorMessage = folder.generic_string() + " exists and is not empty";
        return false;
    }

    const std::string inside = folder.lexically_relative(core).generic_string();

    if (!inside.empty() && !inside.starts_with(".."))
    {
        errorMessage = "make the mod's repository outside the OpenYAMM checkout " + core.generic_string()
            + ", beside it (--dir ../" + request.id + ")";
        return false;
    }

    if (!std::filesystem::is_regular_file(request.assetRoot / "worlds" / request.world / "world.yml"))
    {
        errorMessage = "the asset root " + request.assetRoot.generic_string() + " has no world " + request.world;
        return false;
    }

    ModIdRequest proposal;
    proposal.id = request.id;
    proposal.assetRoot = request.assetRoot;
    proposal.modsRoot = request.modsRoot;
    proposal.domains = request.domains;
    proposal.allocations = request.allocations;

    if (!proposeModIdRanges(proposal, result.blocks, result.notes, errorMessage))
    {
        return false;
    }

    // Relative when the two folders share more than the file system's root (side by side: ../openyamm).
    const auto firstDifference = std::mismatch(core.begin(), core.end(), folder.begin(), folder.end()).first;
    const bool shareParent = std::distance(core.begin(), firstDifference) > 1;
    result.corePath = !request.corePath.empty() ? request.corePath
        : shareParent                           ? core.lexically_relative(folder).generic_string()
                                                : core.generic_string();
    const std::string name = request.name.empty() ? displayNameOf(request.id) : request.name;
    const auto fill = [&](const std::string &text)
    {
        std::string filled = replaceAll(text, "@ID@", request.id);
        filled = replaceAll(filled, "@NAME@", name);
        filled = replaceAll(filled, "@WORLDNAME@", world->pName);
        filled = replaceAll(filled, "@WORLD@", world->pWorld);
        filled = replaceAll(filled, "@START@", world->pStartMap);
        return replaceAll(filled, "@CORE@", result.corePath);
    };

    std::string manifest = "# " + name
        + " (format: docs/NAMED_MODS.md, \"Content mods\", in the OpenYAMM repository).\n"
        "# idRanges: the numbers the mod's records take, one block a domain, clear of the game's and of other mods'.\n"
        "# A declared block is kept from every other mod even while empty: add a domain when its first record needs\n"
        "# it, with `oymap mod ids mods/" + request.id
        + " <domain>` (docs/modding/README.md, \"The flow\", step 1).\n"
        "format: 2\nid: " + request.id + "\nname: " + yamlQuoted(name) + "\nversion: \"0.1.0\"\napi: \"1.0\"\n"
        "save_schema: 1\n";

    if (!request.author.empty())
    {
        manifest += "author: " + yamlQuoted(request.author) + "\n";
    }

    manifest += "description: " + yamlQuoted(name + ", a content mod for " + world->pName + ".") + "\nworlds: ["
        + request.world + "]\nidRanges:" + (result.blocks.empty() ? " {}\n" : "\n");

    for (const ModIdBlock &block : result.blocks)
    {
        manifest += "  " + block.domain + ": {begin: " + std::to_string(block.begin) + ", end: "
            + std::to_string(block.end) + "}\n";
    }

    manifest += "tables: []\nmaps: []\n";
    const std::vector<std::pair<std::string, std::string>> files = {
        {"AGENTS.md", fill(ScaffoldAgents)},
        {"CLAUDE.md", "@AGENTS.md\n"},
        {"README.md", fill(ScaffoldReadme)},
        {".gitignore", ScaffoldIgnore},
        {".gitattributes", ScaffoldAttributes},
        {"pack.sh", fill(ScaffoldPack)},
        {"bake.sh", fill(ScaffoldBake)},
        {"mods/enabled.yml", fill(ScaffoldEnabled)},
        {"mods/" + request.id + "/mod.yml", manifest},
        {"mods/" + request.id + "/listing.yml", fill(ScaffoldListing)},
        {"tests/" + request.id + ".yml", fill(ScaffoldScenario)},
    };

    for (const auto &[path, text] : files)
    {
        std::filesystem::create_directories((folder / path).parent_path(), error);

        if (!writeTextFileAtomically(folder / path, text, errorMessage))
        {
            return false;
        }

        result.files.push_back(path);
    }

    for (const char *pScript : {"pack.sh", "bake.sh"})
    {
        std::filesystem::permissions(folder / pScript,
            std::filesystem::perms::owner_exec | std::filesystem::perms::group_exec
                | std::filesystem::perms::others_exec,
            std::filesystem::perm_options::add, error);
    }

    return true;
}

bool zipMod(const std::filesystem::path &modFolder, const std::filesystem::path &out, ModZipResult &result,
    std::string &errorMessage, uintmax_t maxBytes)
{
    result = ModZipResult();
    std::filesystem::path folder = modFolder;

    if (folder.filename().empty())
    {
        folder = folder.parent_path();
    }

    // The installer's file checks and the game's reader (readContentModFolder), with the folder named after the id.
    const std::optional<Game::ContentModManifest> manifest = readContentModAt(folder, errorMessage);

    if (!manifest)
    {
        return false;
    }

    result.id = manifest->id;
    result.version = manifest->versionText;

    if (const std::string problem = Game::contentModTableProblem(*manifest); !problem.empty())
    {
        errorMessage = problem;
        return false;
    }

    if (const std::string problem = listingProblem(folder, result.warnings); !problem.empty())
    {
        errorMessage = problem;
        return false;
    }

    // Apply the same cook checks as `oymap mod check` before dropping source images.
    ModCheckReport cook;
    checkModCook(folder, cook);

    if (!cook.problems.empty())
    {
        errorMessage = cook.problems.front() + (cook.problems.size() > 1 ? " (and " + std::to_string(
            cook.problems.size() - 1) + " more: oymap mod check)" : std::string());
        return false;
    }

    std::vector<std::string> paths;
    std::error_code error;

    for (std::filesystem::recursive_directory_iterator entry(folder, error), end; !error && entry != end;
         entry.increment(error))
    {
        if (entry->is_regular_file() && entry->path().filename() != ".DS_Store")
        {
            paths.push_back(entry->path().lexically_relative(folder).generic_string());
        }
    }

    if (error)
    {
        errorMessage = folder.generic_string() + ": " + error.message();
        return false;
    }

    // Keep portrait frame 01 for menus. Omit the remaining atlas frames and the source PNGs of cooked
    // loading pictures and map faces. The gameplay fingerprint leaves out the same files.
    const auto readFolderText = [&folder](const std::string &file)
    {
        std::string text;
        return readText(folder / file, text) ? text : std::string();
    };
    const std::set<std::string> atlasFrames = Game::contentModFaceAtlasFramesLeftOut(paths, readFolderText);
    const std::set<std::string> cookedSources =
        Game::contentModCookedSourcesLeftOut(readFolderText("mod.yml"), paths, readFolderText);
    std::erase_if(paths, [&atlasFrames, &cookedSources](const std::string &path)
        {
            const std::string key = Game::contentModPathKey(path);
            return atlasFrames.contains(key) || cookedSources.contains(key);
        });
    std::sort(paths.begin(), paths.end());
    std::vector<ZipEntry> entries;

    for (const std::string &path : paths)
    {
        ZipEntry entry;
        entry.name = result.id + "/" + path;

        if (!readBytes(folder / path, entry.data))
        {
            errorMessage = "cannot read " + (folder / path).generic_string();
            return false;
        }

        entries.push_back(std::move(entry));
    }

    std::string archive;

    if (!buildZipArchive(entries, archive, errorMessage))
    {
        return false;
    }

    if (archive.size() > maxBytes)
    {
        errorMessage = "the archive would be " + std::to_string(archive.size()) + " bytes, over the "
            + std::to_string(maxBytes) + " the mod registry takes: nothing was written";
        return false;
    }

    const std::filesystem::path target = out.extension() == ".zip"
        ? out
        : (out.empty() ? std::filesystem::current_path() : out) / (result.id + "-" + result.version + ".zip");

    if (!target.parent_path().empty())
    {
        std::filesystem::create_directories(target.parent_path(), error);
    }

    if (!writeTextFileAtomically(target, archive, errorMessage))
    {
        return false;
    }

    result.file = target;
    result.fileCount = entries.size();
    result.bytes = archive.size();
    result.sha256 = Engine::sha256Hex(archive.data(), archive.size());
    return true;
}

std::vector<std::string> modScriptOutsideApi(const std::string &path, const std::string &text)
{
    std::set<std::string> declared;
    luaDeclaredNames(text, declared);
    std::vector<std::string> outside = Game::modLuaUnknownEvtCalls(path, text);
    const std::vector<std::string> bare = luaCallsOutsideApi(path, text, declared);
    outside.insert(outside.end(), bare.begin(), bare.end());
    return outside;
}

std::vector<std::string> modScriptCallProblems(const std::string &path, const std::string &text)
{
    std::set<std::string> declared;
    luaDeclaredNames(text, declared);
    return luaCallSignatureProblems(path, text, declared);
}
}
