#include "game/content/ContentModManifest.h"

#include "engine/AssetFileSystem.h"
#include "engine/ModFileRules.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/LootItemTypeNames.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cctype>
#include <charconv>
#include <exception>
#include <limits>
#include <set>
#include <sstream>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
// Names a mod cannot take: the mods folder's own, the game's owners and the packages it ships. An id of a mounted
// world, ruleset or layer that is not listed here is refused when the selection is resolved.
constexpr std::array<const char *, 24> ReservedModIds = {
    "engine", "worlds", "mods", "game", "openyamm", "self", "world", "ruleset", "rulesets", "layer", "layers",
    "languages", "studio_mods", "standard", "maw", "mm6", "mm7", "mm8", "mm9", "xeen", "hesper", "advanced_classes",
    "rise_of_baa", "summoner",
};

// Domain names as `idRanges` spells them, with the lookup each one reserves numbers in.
constexpr std::array<std::pair<const char *, const char *>, 28> IdDomains = {{
    {"maps", "maps"},
    {"items", "items"},
    {"monsters", "monsters"},
    {"placed_monster_names", "placed_monster_names"},
    // MAW's spelling of the same english/place_mon.txt numbers.
    {"monster_names", "placed_monster_names"},
    {"objects", "objects"},
    {"voices", "voices"},
    {"transitions", "transitions"},
    {"house_movies", "house_movies"},
    {"decorations", "decorations"},
    // The sprite a decoration row names (the decoration sprite table).
    {"sprites", "sprites"},
    {"qbits", "qbits"},
    {"npcs", "npcs"},
    {"npc_topics", "npc_topics"},
    {"npc_texts", "npc_texts"},
    {"npc_greetings", "npc_greetings"},
    {"houses", "houses"},
    {"sounds", "sounds"},
    // A music track's number (the music table, ContentModMedia.h): from 100000 up, above every track the game ships.
    {"music", "music"},
    {"portraits", "portraits"},
    {"vendors", "vendors"},
    {"continents", "continents"},
    {"awards", "awards"},
    {"autonotes", "autonotes"},
    {"roster", "roster"},
    // A player portrait: a character_data row (its face, doll and voice), which a roster row's picture names.
    {"characters", "characters"},
    {"transport_locations", "transport_locations"},
    // A per-character bit of the mod's scripts (ModLuaApi.yml SetPlayerBit).
    {"player_bits", "player_bits"},
}};

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

bool parseWholeNumber(const std::string &text, uint32_t &value)
{
    const char *pEnd = text.data() + text.size();
    const auto parsed = std::from_chars(text.data(), pEnd, value);
    return text.size() <= 10 && parsed.ec == std::errc{} && parsed.ptr == pEnd;
}

// The optional text of `pKey`; false when the key holds something other than text.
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

// Every key of a map is text, known and written once.
bool checkKeys(const YAML::Node &node, const std::set<std::string> &known, const std::string &where,
    std::string &errorMessage)
{
    std::set<std::string> seen;

    for (YAML::const_iterator iterator = node.begin(); iterator != node.end(); ++iterator)
    {
        const std::string key = iterator->first.IsScalar() ? iterator->first.Scalar() : std::string();

        if (!known.contains(key))
        {
            errorMessage = where + " has an unknown key '" + key + "'";
            return false;
        }

        if (!seen.insert(key).second)
        {
            errorMessage = where + " has the key '" + key + "' twice";
            return false;
        }
    }

    return true;
}

bool hasExtension(const std::string &path, std::initializer_list<const char *> extensions)
{
    const std::string lowered = lowerAscii(path);

    return std::any_of(extensions.begin(), extensions.end(),
        [&lowered](const char *pExtension) { return lowered.ends_with(pExtension); });
}

// A manifest path: inside the mod, and not where format 1 keeps files that replace the game's.
bool checkDeclaredPath(const std::string &path, const std::string &what, std::string &errorMessage)
{
    if (!isContainedModPath(path))
    {
        errorMessage = what + " '" + path + "' must be a path inside the mod (forward slashes, no '..')";
        return false;
    }

    const std::string key = contentModPathKey(path);

    if (key.starts_with("engine/") || key.starts_with("worlds/") || key == "mod.yml")
    {
        errorMessage = what + " '" + path + "' lies under engine/ or worlds/: a format 2 mod replaces no game file";
        return false;
    }

    return true;
}
}

std::string ContentModVersion::text() const
{
    return std::to_string(major) + "." + std::to_string(minor) + "." + std::to_string(patch);
}

std::optional<ContentModVersion> parseContentModVersion(const std::string &text)
{
    ContentModVersion version;
    std::array<uint32_t *, 3> parts = {&version.major, &version.minor, &version.patch};
    std::istringstream stream(text);
    std::string part;
    size_t index = 0;

    if (text.empty() || text.back() == '.')
    {
        return std::nullopt;
    }

    while (std::getline(stream, part, '.'))
    {
        if (index >= parts.size() || !parseWholeNumber(part, *parts[index]))
        {
            return std::nullopt;
        }

        ++index;
    }

    return index == 0 ? std::nullopt : std::optional<ContentModVersion>(version);
}

const char *contentModOperationName(ContentModOperation operation)
{
    switch (operation)
    {
        case ContentModOperation::Append:
            return "append";

        case ContentModOperation::Attach:
            return "attach";

        case ContentModOperation::Patch:
            return "patch";
    }

    return "append";
}

bool ContentModRequirement::accepts(const ContentModVersion &version) const
{
    return version >= minimumVersion && (!belowVersion || version < *belowVersion);
}

std::string ContentModRequirement::versionText() const
{
    return belowVersion ? "from " + minimumVersion.text() + " and below " + belowVersion->text()
                        : minimumVersion.text() + " or later";
}

bool ContentModManifest::reaches(const std::string &owner) const
{
    return owner.empty() || owner == id || requiresMod(owner);
}

bool ContentModManifest::isTranslationAddOn() const
{
    return !translationFor.empty();
}

bool ContentModManifest::requiresMod(const std::string &modId) const
{
    return std::any_of(requirements.begin(), requirements.end(),
        [&modId](const ContentModRequirement &requirement) { return requirement.id == modId; });
}

const ContentModIdRange *ContentModManifest::findIdRange(const std::string &domain) const
{
    const auto range = std::find_if(idRanges.begin(), idRanges.end(),
        [&domain](const ContentModIdRange &candidate) { return candidate.domain == domain; });
    return range != idRanges.end() ? &*range : nullptr;
}

std::optional<uint32_t> ContentModManifest::renumberedId(const std::string &domain, uint32_t id) const
{
    const auto block = std::ranges::find_if(renumbered, [&domain, id](const ContentModRenumbering &entry)
        { return entry.domain == domain && entry.begin <= id && id <= entry.end; });
    return block != renumbered.end() ? std::optional<uint32_t>(block->to + (id - block->begin)) : std::nullopt;
}

const ContentModBinding *ContentModManifest::findBinding(const std::string &kind) const
{
    const auto binding = std::find_if(bindings.begin(), bindings.end(),
        [&kind](const ContentModBinding &candidate) { return candidate.kind == kind; });
    return binding != bindings.end() ? &*binding : nullptr;
}

std::optional<uint32_t> readModManifestFormat(const std::string &yamlText, std::string &errorMessage)
{
    errorMessage.clear();

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root || !root.IsMap())
        {
            errorMessage = "mod.yml must be a map";
            return std::nullopt;
        }

        const YAML::Node format = root["format"];
        uint32_t value = 0;

        if (!format || !format.IsScalar() || !parseWholeNumber(format.Scalar(), value) || value == 0)
        {
            errorMessage = "mod.yml needs a format: 1 or 2";
            return std::nullopt;
        }

        return value;
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("mod.yml: ") + exception.what();
        return std::nullopt;
    }
}

bool isReservedContentModId(const std::string &id)
{
    return std::any_of(ReservedModIds.begin(), ReservedModIds.end(),
        [&id](const char *pReserved) { return id == pReserved; });
}

bool isValidContentModId(const std::string &id)
{
    return !id.empty() && id.size() <= ContentModIdMaxLength && id.front() >= 'a' && id.front() <= 'z'
        && !isReservedContentModId(id) && std::all_of(id.begin(), id.end(),
            [](char character)
            {
                return (character >= 'a' && character <= 'z') || (character >= '0' && character <= '9')
                    || character == '_';
            });
}

bool isContainedModPath(const std::string &path)
{
    if (path.empty() || path.size() > 240 || path.front() == '/' || path.back() == '/'
        || path.find_first_of("\\:") != std::string::npos
        || std::any_of(path.begin(), path.end(), [](unsigned char character) { return character < 0x20; }))
    {
        return false;
    }

    std::istringstream parts(path);
    std::string part;

    while (std::getline(parts, part, '/'))
    {
        if (part.empty() || part == "." || part == ".." || part.back() == ' ' || part.back() == '.')
        {
            return false;
        }
    }

    return true;
}

std::string contentModPathKey(const std::string &path)
{
    return lowerAscii(path);
}

std::optional<std::string> contentModTranslationLanguage(const std::string &path)
{
    static const std::string Prefix = "languages/";
    static const std::string Suffix = "/text/mod.po";

    if (!path.starts_with(Prefix) || !path.ends_with(Suffix) || path.size() <= Prefix.size() + Suffix.size())
    {
        return std::nullopt;
    }

    const std::string language = path.substr(Prefix.size(), path.size() - Prefix.size() - Suffix.size());
    const bool plain = language.size() <= 16
        && std::isalpha(static_cast<unsigned char>(language.front())) != 0
        && std::all_of(language.begin(), language.end(), [](unsigned char character)
            { return std::isalnum(character) != 0 || character == '_' || character == '-'; });
    return plain ? std::optional<std::string>(language) : std::nullopt;
}

std::string contentModTranslationPath(const std::string &language)
{
    return "languages/" + language + "/text/mod.po";
}

std::optional<std::string> canonicalContentIdDomain(const std::string &domain)
{
    for (const auto &[pName, pLookup] : IdDomains)
    {
        if (domain == pName)
        {
            return std::string(pLookup);
        }
    }

    return std::nullopt;
}

namespace
{
// `renumbered`, once the api, compatible_from and the id ranges are read.
bool parseContentModRenumbering(const YAML::Node &node, ContentModManifest &manifest, std::string &errorMessage)
{
    const std::string domain = ContentModRenumberedDomain;
    const std::string where = "renumbered." + domain;

    if (manifest.apiMajor != 1 || manifest.apiMinor < 3)
    {
        errorMessage = "renumbered requires api 1.3";
        return false;
    }

    if (!manifest.compatibleFrom)
    {
        errorMessage = "renumbered needs compatible_from: only saves of the releases it covers are renumbered";
        return false;
    }

    if (!node.IsMap() || node.size() != 1 || !node[domain] || !node[domain].IsSequence() || node[domain].size() == 0
        || node[domain].size() > 32)
    {
        errorMessage = "renumbered needs {" + domain + ": [{begin, end, to}]}: only NPC topics can be renumbered";
        return false;
    }

    const ContentModIdRange *pRange = manifest.findIdRange(domain);

    for (const YAML::Node &entry : node[domain])
    {
        ContentModRenumbering block;
        block.domain = domain;

        if (!entry.IsMap() || !checkKeys(entry, {"begin", "end", "to"}, "each of '" + where + "'", errorMessage)
            || !entry["begin"] || !entry["end"] || !entry["to"] || !entry["begin"].IsScalar()
            || !entry["end"].IsScalar() || !entry["to"].IsScalar()
            || !parseWholeNumber(entry["begin"].Scalar(), block.begin)
            || !parseWholeNumber(entry["end"].Scalar(), block.end)
            || !parseWholeNumber(entry["to"].Scalar(), block.to) || block.begin == 0 || block.begin > block.end)
        {
            errorMessage = !errorMessage.empty() ? errorMessage
                : where + " needs {begin, end, to}: the old block and what its first number is now, whole numbers "
                    "from 1, begin not above end";
            return false;
        }

        const std::string name = where + " " + std::to_string(block.begin) + "-" + std::to_string(block.end);

        if (pRange == nullptr || block.to < pRange->begin || block.to > pRange->end
            || block.end - block.begin > pRange->end - block.to)
        {
            errorMessage = name + " must end up inside the mod's own idRanges." + domain;
            return false;
        }

        // A number that is both old and new could not be told apart in a save.
        if (block.begin <= pRange->end && pRange->begin <= block.end)
        {
            errorMessage = name + " overlaps the mod's idRanges." + domain + ": move the whole block clear of the old "
                "numbers";
            return false;
        }

        if (std::ranges::any_of(manifest.renumbered, [&block](const ContentModRenumbering &other)
                { return other.begin <= block.end && block.begin <= other.end; }))
        {
            errorMessage = name + " overlaps another block of 'renumbered'";
            return false;
        }

        manifest.renumbered.push_back(std::move(block));
    }

    return true;
}
}

std::optional<ContentModManifest> parseContentModManifest(
    const std::string &yamlText,
    const std::string &folderName,
    std::string &errorMessage)
{
    errorMessage.clear();
    ContentModManifest manifest;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root || !root.IsMap())
        {
            errorMessage = "mod.yml must be a map";
            return std::nullopt;
        }

        static const std::set<std::string> KnownKeys = {"format", "id", "name", "version", "api", "save_schema",
            "author", "description", "worlds", "requires", "tables", "maps", "scripts", "idRanges", "bindings",
            "translation_for", "writes_qbits", "aliases", "lua_api", "compatible_from", "map_state_revisions",
            "settings", "endings", "replaces_events", "defeats", "allow_add_to_save", "allow_remove_from_save",
            "renumbered"};

        if (!checkKeys(root, KnownKeys, "mod.yml", errorMessage))
        {
            return std::nullopt;
        }

        uint32_t format = 0;

        if (!root["format"] || !root["format"].IsScalar() || !parseWholeNumber(root["format"].Scalar(), format)
            || format != ContentModManifestFormat)
        {
            errorMessage = "mod.yml needs format: " + std::to_string(ContentModManifestFormat);
            return std::nullopt;
        }

        std::string api;
        std::string saveSchema;

        if (!scalarText(root, "id", manifest.id, errorMessage) || !scalarText(root, "name", manifest.name, errorMessage)
            || !scalarText(root, "version", manifest.versionText, errorMessage)
            || !scalarText(root, "api", api, errorMessage)
            || !scalarText(root, "save_schema", saveSchema, errorMessage)
            || !scalarText(root, "author", manifest.author, errorMessage)
            || !scalarText(root, "description", manifest.description, errorMessage)
            || !scalarText(root, "translation_for", manifest.translationFor, errorMessage))
        {
            return std::nullopt;
        }

        if (!isValidContentModId(manifest.id) || manifest.id != folderName)
        {
            errorMessage = "id '" + manifest.id + "' must be lower case letters, digits and underscores starting with "
                "a letter, not a name the game keeps (engine, worlds, a shipped world or ruleset), and the name of its "
                "folder '" + folderName + "'";
            return std::nullopt;
        }

        if (manifest.name.empty())
        {
            errorMessage = "mod.yml needs a name";
            return std::nullopt;
        }

        const std::optional<ContentModVersion> version = parseContentModVersion(manifest.versionText);

        if (!version)
        {
            errorMessage = "version '" + manifest.versionText + "' must be numbers separated by dots, as \"1.0.0\"";
            return std::nullopt;
        }

        manifest.version = *version;
        const std::optional<ContentModVersion> apiVersion = parseContentModVersion(api);

        if (!apiVersion || apiVersion->patch != 0 || std::count(api.begin(), api.end(), '.') != 1)
        {
            errorMessage = "mod.yml needs api: \"<major>.<minor>\", as \"" + std::to_string(ContentModApiMajor) + "."
                + std::to_string(ContentModApiMinor) + "\"";
            return std::nullopt;
        }

        manifest.apiMajor = apiVersion->major;
        manifest.apiMinor = apiVersion->minor;

        if (root["translation_for"] && !isValidContentModId(manifest.translationFor))
        {
            errorMessage = "translation_for '" + manifest.translationFor + "' is no mod id";
            return std::nullopt;
        }

        if (manifest.translationFor == manifest.id)
        {
            errorMessage = "translation_for names the mod itself";
            return std::nullopt;
        }

        if (manifest.isTranslationAddOn())
        {
            // A translation add-on is its manifest and PO files: it declares nothing the game plays or saves.
            for (const char *pKey :
                {"save_schema", "worlds", "requires", "tables", "maps", "scripts", "idRanges", "bindings",
                    "writes_qbits", "aliases", "lua_api", "compatible_from", "map_state_revisions",
                    "settings", "endings", "replaces_events", "defeats", "allow_add_to_save",
                    "allow_remove_from_save", "renumbered"})
            {
                if (root[pKey])
                {
                    errorMessage = std::string("a translation add-on (translation_for) cannot declare '") + pKey + "'";
                    return std::nullopt;
                }
            }
        }
        else if (!parseWholeNumber(saveSchema, manifest.saveSchema) || manifest.saveSchema == 0)
        {
            errorMessage = "mod.yml needs save_schema: a whole number from 1";
            return std::nullopt;
        }

        if ((root["compatible_from"] || root["map_state_revisions"])
            && (manifest.apiMajor != 1 || manifest.apiMinor < 1))
        {
            errorMessage = "compatible_from and map_state_revisions require api 1.1";
            return std::nullopt;
        }

        if (root["replaces_events"] && (manifest.apiMajor != 1 || manifest.apiMinor < 1))
        {
            errorMessage = "replaces_events requires api 1.1";
            return std::nullopt;
        }

        if ((root["settings"] || root["endings"]) && (manifest.apiMajor != 1 || manifest.apiMinor < 1))
        {
            errorMessage = "settings and endings require api 1.1";
            return std::nullopt;
        }

        if (root["defeats"] && (manifest.apiMajor != 1 || manifest.apiMinor < 3))
        {
            errorMessage = "defeats requires api 1.3";
            return std::nullopt;
        }

        for (const auto &[pKey, pAllowed] : {std::pair("allow_add_to_save", &manifest.allowAddToSave),
                 std::pair("allow_remove_from_save", &manifest.allowRemoveFromSave)})
        {
            const YAML::Node allowed = root[pKey];

            if (!allowed)
            {
                continue;
            }

            if (manifest.apiMajor != 1 || manifest.apiMinor < 3)
            {
                errorMessage = std::string(pKey) + " requires api 1.3";
                return std::nullopt;
            }

            if (!allowed.IsScalar() || (allowed.Scalar() != "true" && allowed.Scalar() != "false"))
            {
                errorMessage = std::string(pKey) + " must be true or false";
                return std::nullopt;
            }

            *pAllowed = allowed.Scalar() == "true";
        }

        if (const YAML::Node floor = root["compatible_from"])
        {
            manifest.compatibleFrom = parseContentModVersion(floor.IsScalar() ? floor.Scalar() : "");
            if (!manifest.compatibleFrom || *manifest.compatibleFrom >= manifest.version)
            {
                errorMessage = "compatible_from must be a dotted version older than this release";
                return std::nullopt;
            }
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
                const std::string worldId = world.IsScalar() ? world.Scalar() : std::string();

                if (worldId.empty() || worldId != lowerAscii(worldId)
                    || std::find(manifest.worlds.begin(), manifest.worlds.end(), worldId) != manifest.worlds.end())
                {
                    errorMessage = "'worlds' must list different world ids in lower case";
                    return std::nullopt;
                }

                manifest.worlds.push_back(worldId);
            }
        }

        if (const YAML::Node requirements = root["requires"])
        {
            if (!requirements.IsSequence())
            {
                errorMessage = "'requires' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &node : requirements)
            {
                ContentModRequirement requirement;
                std::string minimum;
                std::string below;

                if (!node.IsMap() || !checkKeys(node, {"mod", "version", "below"}, "each of 'requires'", errorMessage)
                    || !scalarText(node, "mod", requirement.id, errorMessage)
                    || !scalarText(node, "version", minimum, errorMessage)
                    || !scalarText(node, "below", below, errorMessage))
                {
                    errorMessage = errorMessage.empty() ? "each of 'requires' needs a mod and a version" : errorMessage;
                    return std::nullopt;
                }

                const std::optional<ContentModVersion> minimumVersion = parseContentModVersion(minimum);

                if (!isValidContentModId(requirement.id) || requirement.id == manifest.id || !minimumVersion
                    || manifest.requiresMod(requirement.id))
                {
                    errorMessage = "each of 'requires' needs another mod's id, once, and the least version of it, as "
                        "{mod: other_mod, version: \"1.0.0\"}";
                    return std::nullopt;
                }

                requirement.minimumVersion = *minimumVersion;

                // The upper bound is the first version that no longer fits: it lies above the least one.
                if (node["below"])
                {
                    requirement.belowVersion = parseContentModVersion(below);

                    if (!requirement.belowVersion || *requirement.belowVersion <= requirement.minimumVersion)
                    {
                        errorMessage = "requires " + requirement.id + ": below '" + below + "' must be a version "
                            "above its version '" + minimum + "' (the first version that no longer fits), as "
                            "{mod: other_mod, version: \"1.2.0\", below: \"2.0.0\"}";
                        return std::nullopt;
                    }
                }

                manifest.requirements.push_back(std::move(requirement));
            }
        }

        // Files the manifest names, by the key a case-insensitive file system gives them: each is declared once.
        std::set<std::string> declaredPaths;
        const auto declarePath = [&declaredPaths, &errorMessage](const std::string &path, const std::string &what)
        {
            if (!checkDeclaredPath(path, what, errorMessage))
            {
                return false;
            }

            if (!declaredPaths.insert(contentModPathKey(path)).second)
            {
                errorMessage = what + " '" + path + "' is declared twice";
                return false;
            }

            return true;
        };

        if (const YAML::Node tables = root["tables"])
        {
            if (!tables.IsSequence())
            {
                errorMessage = "'tables' must be a list";
                return std::nullopt;
            }

            std::set<std::pair<std::string, ContentModOperation>> seen;

            for (const YAML::Node &node : tables)
            {
                ContentModTableEntry table;

                if (!node.IsMap() || !scalarText(node, "table", table.table, errorMessage) || table.table.empty())
                {
                    errorMessage = "each of 'tables' needs a table and one of append, attach or patch";
                    return std::nullopt;
                }

                // Format 1's operations and whole-file replacement have no format 2 form: said by name.
                for (const char *pLegacy : {"override", "replace", "append_columns", "delete", "remove"})
                {
                    if (node[pLegacy])
                    {
                        errorMessage = "table '" + table.table + "': format 2 has no '" + pLegacy
                            + "' operation (its operations are append, attach and patch)";
                        return std::nullopt;
                    }
                }

                if (!checkKeys(node, {"table", "append", "attach", "patch"}, "table '" + table.table + "'",
                        errorMessage))
                {
                    return std::nullopt;
                }

                size_t operationCount = 0;

                for (const auto &[pKey, operation] : {std::pair{"append", ContentModOperation::Append},
                         std::pair{"attach", ContentModOperation::Attach},
                         std::pair{"patch", ContentModOperation::Patch}})
                {
                    if (!node[pKey])
                    {
                        continue;
                    }

                    if (!scalarText(node, pKey, table.path, errorMessage))
                    {
                        return std::nullopt;
                    }

                    table.operation = operation;
                    ++operationCount;
                }

                if (operationCount != 1)
                {
                    errorMessage = "table '" + table.table + "' needs exactly one of append, attach or patch";
                    return std::nullopt;
                }

                // A logical table name, never a file of engine/data_tables.
                if (table.table != lowerAscii(table.table) || table.table.find_first_of("./\\ ") != std::string::npos)
                {
                    errorMessage = "table '" + table.table + "' must be a table's name, as map_stats (not a file name)";
                    return std::nullopt;
                }

                if (!declarePath(table.path, "table file"))
                {
                    return std::nullopt;
                }

                if (!hasExtension(table.path, {".yml", ".yaml"}))
                {
                    errorMessage = "table file '" + table.path + "' must be a .yml file";
                    return std::nullopt;
                }

                if (!seen.emplace(table.table, table.operation).second)
                {
                    errorMessage = "table '" + table.table + "' has two " + contentModOperationName(table.operation)
                        + " files: keep one";
                    return std::nullopt;
                }

                manifest.tables.push_back(std::move(table));
            }
        }

        if (const YAML::Node maps = root["maps"])
        {
            if (!maps.IsSequence())
            {
                errorMessage = "'maps' must be a list";
                return std::nullopt;
            }

            // The game finds a map by its file name alone (map_stats), so one entry per file, whatever its world: two
            // overlays of one map would number their additions apart and clash.
            std::set<std::string> seen;

            for (const YAML::Node &node : maps)
            {
                ContentModMapEntry map;

                if (!node.IsMap() || !checkKeys(node, {"world", "file", "kind", "operations"}, "each of 'maps'",
                        errorMessage)
                    || !scalarText(node, "world", map.world, errorMessage)
                    || !scalarText(node, "file", map.file, errorMessage)
                    || !scalarText(node, "kind", map.kind, errorMessage)
                    || !scalarText(node, "operations", map.operationsPath, errorMessage))
                {
                    errorMessage = errorMessage.empty() ? "each of 'maps' needs a world, a file and a kind"
                                                        : errorMessage;
                    return std::nullopt;
                }

                map.file = lowerAscii(map.file);

                if (map.world.empty() || map.world != lowerAscii(map.world) || !isContainedModPath(map.file)
                    || map.file.find('/') != std::string::npos || !hasExtension(map.file, {".blv", ".odm"})
                    || (map.kind != ContentModMapKindNew && map.kind != ContentModMapKindOverlay))
                {
                    errorMessage = "each of 'maps' needs a world, a .blv or .odm file name and a kind new or overlay";
                    return std::nullopt;
                }

                if ((map.kind == ContentModMapKindOverlay) != !map.operationsPath.empty())
                {
                    errorMessage = "map '" + map.file + "': an overlay needs its operations file, and a new map has "
                        "none";
                    return std::nullopt;
                }

                if (!map.operationsPath.empty()
                    && (!declarePath(map.operationsPath, "map operations file")
                        || !hasExtension(map.operationsPath, {".yml", ".yaml"})))
                {
                    errorMessage = errorMessage.empty()
                        ? "map operations file '" + map.operationsPath + "' must be a .yml file" : errorMessage;
                    return std::nullopt;
                }

                if (!seen.insert(map.file).second)
                {
                    errorMessage = "map '" + map.file + "' is declared twice: a mod has one entry per map, and one "
                        "operations file for all it adds to a map";
                    return std::nullopt;
                }

                // A new map's file names it in the folder; no other declaration may take that path.
                if (map.kind == ContentModMapKindNew && !declarePath(contentModMapFilePath(map.file), "map"))
                {
                    return std::nullopt;
                }

                manifest.maps.push_back(std::move(map));
            }
        }

        if (const YAML::Node scripts = root["scripts"])
        {
            if (!scripts.IsSequence())
            {
                errorMessage = "'scripts' must be a list";
                return std::nullopt;
            }

            for (const YAML::Node &node : scripts)
            {
                // A path runs on every map; {file, map} only on that map.
                std::string path = node.IsScalar() ? node.Scalar() : std::string();
                std::string map;

                if (node.IsMap() && (!checkKeys(node, {"file", "map"}, "each of 'scripts'", errorMessage)
                                     || !scalarText(node, "file", path, errorMessage)
                                     || !scalarText(node, "map", map, errorMessage) || path.empty() || map.empty()))
                {
                    errorMessage = errorMessage.empty() ? "each of 'scripts' is a path or {file, map}" : errorMessage;
                    return std::nullopt;
                }

                if (!map.empty() && !hasExtension(map, {".odm", ".blv"}))
                {
                    errorMessage = "script '" + path + "' names the map '" + map + "': give its .odm or .blv file";
                    return std::nullopt;
                }

                if (!declarePath(path, "script"))
                {
                    return std::nullopt;
                }

                if (!hasExtension(path, {".lua"}))
                {
                    errorMessage = "script '" + path + "' must be a .lua file";
                    return std::nullopt;
                }

                manifest.scripts.push_back(path);
                manifest.scriptMaps.push_back(lowerAscii(map));
            }
        }

        if (const YAML::Node revisions = root["map_state_revisions"])
        {
            if (!revisions.IsMap())
            {
                errorMessage = "map_state_revisions must be a map of filenames to positive revisions";
                return std::nullopt;
            }
            for (const auto &entry : revisions)
            {
                const std::string file = entry.first.IsScalar() ? entry.first.Scalar() : "";
                uint32_t revision = 0;
                if (file.empty() || (std::ranges::find(manifest.maps, file, &ContentModMapEntry::file)
                        == manifest.maps.end()
                        && std::ranges::find(manifest.scriptMaps, file) == manifest.scriptMaps.end())
                    || !entry.second.IsScalar() || !parseWholeNumber(entry.second.Scalar(), revision) || revision == 0
                    || !manifest.mapStateRevisions.emplace(file, revision).second)
                {
                    errorMessage = "map_state_revisions needs a unique map from maps or scripts and a positive "
                        "revision for '" + file + "'";
                    return std::nullopt;
                }
            }
        }

        if (const YAML::Node ranges = root["idRanges"])
        {
            if (!ranges.IsMap())
            {
                errorMessage = "'idRanges' must be a map of domains";
                return std::nullopt;
            }

            std::set<std::string> lookups;

            for (YAML::const_iterator iterator = ranges.begin(); iterator != ranges.end(); ++iterator)
            {
                const std::string domain = iterator->first.IsScalar() ? iterator->first.Scalar() : std::string();
                const std::optional<std::string> lookup = canonicalContentIdDomain(domain);
                const YAML::Node &range = iterator->second;
                ContentModIdRange idRange;

                if (!lookup)
                {
                    errorMessage = "idRanges names the domain '" + domain + "', which this game does not know";
                    return std::nullopt;
                }

                if (!range.IsMap() || !checkKeys(range, {"begin", "end"}, "idRanges." + domain, errorMessage)
                    || !range["begin"] || !range["end"] || !range["begin"].IsScalar() || !range["end"].IsScalar()
                    || !parseWholeNumber(range["begin"].Scalar(), idRange.begin)
                    || !parseWholeNumber(range["end"].Scalar(), idRange.end) || idRange.begin == 0
                    || idRange.begin > idRange.end)
                {
                    errorMessage = "idRanges." + domain + " needs {begin, end}: whole numbers from 1, begin not above "
                        "end";
                    return std::nullopt;
                }

                if (!lookups.insert(*lookup).second)
                {
                    errorMessage = "idRanges declares the " + *lookup + " ids twice";
                    return std::nullopt;
                }

                idRange.domain = *lookup;
                manifest.idRanges.push_back(std::move(idRange));
            }
        }

        if (const YAML::Node renumbered = root["renumbered"];
            renumbered && !parseContentModRenumbering(renumbered, manifest, errorMessage))
        {
            return std::nullopt;
        }

        if (const YAML::Node bindings = root["bindings"])
        {
            if (!bindings.IsSequence())
            {
                errorMessage = "'bindings' must be a list of {kind, file}";
                return std::nullopt;
            }

            for (const YAML::Node &node : bindings)
            {
                ContentModBinding binding;

                if (!node.IsMap() || !checkKeys(node, {"kind", "file"}, "each of 'bindings'", errorMessage)
                    || !scalarText(node, "kind", binding.kind, errorMessage)
                    || !scalarText(node, "file", binding.path, errorMessage) || binding.kind.empty())
                {
                    errorMessage = errorMessage.empty() ? "each of 'bindings' needs a kind and a file" : errorMessage;
                    return std::nullopt;
                }

                if (std::find(ContentModBindingKinds.begin(), ContentModBindingKinds.end(), binding.kind)
                    == ContentModBindingKinds.end())
                {
                    std::string kinds;

                    for (const std::string_view kind : ContentModBindingKinds)
                    {
                        kinds += (kinds.empty() ? "" : ", ") + std::string(kind);
                    }

                    errorMessage = "bindings names the kind '" + binding.kind + "', which this game does not know ("
                        + kinds + ")";
                    return std::nullopt;
                }

                if (manifest.findBinding(binding.kind) != nullptr)
                {
                    errorMessage = "bindings has two " + binding.kind + " files: keep one";
                    return std::nullopt;
                }

                if (!declarePath(binding.path, "binding file"))
                {
                    return std::nullopt;
                }

                if (!hasExtension(binding.path, {".yml", ".yaml"}))
                {
                    errorMessage = "binding file '" + binding.path + "' must be a .yml file";
                    return std::nullopt;
                }

                manifest.bindings.push_back(std::move(binding));
            }
        }

        if (const YAML::Node writes = root["writes_qbits"])
        {
            if (!writes.IsSequence())
            {
                errorMessage = "'writes_qbits' must be a list of {qbit, reason}";
                return std::nullopt;
            }

            const ContentModIdRange *pOwn = manifest.findIdRange("qbits");

            for (const YAML::Node &node : writes)
            {
                ContentModQBitWrite write;
                std::string qbit;

                if (!node.IsMap() || !checkKeys(node, {"qbit", "reason"}, "each of 'writes_qbits'", errorMessage)
                    || !scalarText(node, "qbit", qbit, errorMessage)
                    || !scalarText(node, "reason", write.reason, errorMessage) || !parseWholeNumber(qbit, write.qbit)
                    || write.qbit == 0 || write.reason.empty())
                {
                    errorMessage = "each of 'writes_qbits' needs a qbit (a whole number from 1) and the reason its "
                        "scripts write it";
                    return std::nullopt;
                }

                if (pOwn != nullptr && write.qbit >= pOwn->begin && write.qbit <= pOwn->end)
                {
                    errorMessage = "writes_qbits names " + qbit + ", which is in the mod's own qbits range: list "
                        "only QBits of the game or of another mod";
                    return std::nullopt;
                }

                manifest.writesQBits.push_back(std::move(write));
            }
        }

        if (const YAML::Node replacements = root["replaces_events"])
        {
            if (!replacements.IsSequence())
            {
                errorMessage = "'replaces_events' must be a list of {map, event, reason}";
                return std::nullopt;
            }

            for (const YAML::Node &node : replacements)
            {
                ContentModEventReplacement replacement;
                std::string event;
                uint32_t eventId = 0;

                if (!node.IsMap()
                    || !checkKeys(node, {"map", "event", "reason", "supersedes", "expect"},
                        "each of 'replaces_events'", errorMessage)
                    || !scalarText(node, "map", replacement.map, errorMessage)
                    || !scalarText(node, "event", event, errorMessage)
                    || !scalarText(node, "reason", replacement.reason, errorMessage)
                    || !scalarText(node, "supersedes", replacement.supersedes, errorMessage)
                    || !scalarText(node, "expect", replacement.expect, errorMessage)
                    || !hasExtension(replacement.map, {".odm", ".blv"}) || !parseWholeNumber(event, eventId)
                    || eventId == 0 || eventId >= ContentModMapEventFirst || replacement.reason.empty())
                {
                    errorMessage = !errorMessage.empty() ? errorMessage
                        : "each of 'replaces_events' needs a map (its .odm or .blv file), an event (1-"
                            + std::to_string(ContentModMapEventFirst - 1) + ") and the reason it is replaced";
                    return std::nullopt;
                }

                if (!replacement.expect.empty() && (replacement.expect.size() != 8
                        || replacement.expect.find_first_not_of("0123456789abcdef") != std::string::npos))
                {
                    errorMessage = "replaces_events: expect is the event's fingerprint from oymap mod check, eight of "
                        "0-9 and a-f in quotes";
                    return std::nullopt;
                }

                replacement.map = lowerAscii(replacement.map);
                replacement.event = static_cast<uint16_t>(eventId);
                const std::string name = "replaces_events: event " + event + " of " + replacement.map;

                if (std::ranges::any_of(manifest.maps, [&replacement](const ContentModMapEntry &map)
                        { return map.kind == ContentModMapKindNew && map.file == replacement.map; }))
                {
                    errorMessage = name + " is on a map the mod adds: change its own script";
                    return std::nullopt;
                }

                if (std::ranges::any_of(manifest.replacesEvents,
                        [&replacement](const ContentModEventReplacement &other)
                        { return other.map == replacement.map && other.event == replacement.event; }))
                {
                    errorMessage = name + " is listed twice";
                    return std::nullopt;
                }

                if (!replacement.supersedes.empty() && !manifest.requiresMod(replacement.supersedes))
                {
                    errorMessage = name + " supersedes " + replacement.supersedes
                        + ", which 'requires' does not name";
                    return std::nullopt;
                }

                manifest.replacesEvents.push_back(std::move(replacement));
            }
        }

        for (const std::string section : {"settings", "endings"})
        {
            const YAML::Node entries = root[section];
            if (!entries)
            {
                continue;
            }
            if (!entries.IsSequence() || entries.size() > 32)
            {
                errorMessage = section + " needs a list of at most 32 entries";
                return std::nullopt;
            }
            std::set<std::string> ids;
            for (const YAML::Node &entry : entries)
            {
                std::string id;
                if (!entry.IsMap() || !scalarText(entry, "id", id, errorMessage) || !isValidContentModId(id)
                    || !ids.insert(id).second)
                {
                    errorMessage = section + " needs distinct ids in the same form as a mod id";
                    return std::nullopt;
                }
                if (section == "endings")
                {
                    ContentModEnding ending;
                    ending.id = id;
                    std::string video = "false";
                    if (!checkKeys(entry, {"id", "headline", "text", "video"}, section, errorMessage)
                        || !scalarText(entry, "headline", ending.headline, errorMessage)
                        || !scalarText(entry, "text", ending.text, errorMessage)
                        || !scalarText(entry, "video", video, errorMessage) || (video != "true" && video != "false")
                        || ending.headline.empty() || ending.headline.size() > 120 || ending.text.size() > 2048)
                    {
                        errorMessage = "invalid ending " + id + " (headline, optional text and video flag)";
                        return std::nullopt;
                    }
                    ending.video = video == "true";
                    manifest.endings.push_back(std::move(ending));
                    continue;
                }

                ContentModSetting setting;
                setting.id = id;
                std::string type;
                std::string initial = "0";
                uint32_t value = 0;
                if (!checkKeys(entry, {"id", "name", "type", "default", "max", "choices", "types"}, section,
                        errorMessage)
                    || !scalarText(entry, "name", setting.name, errorMessage) || setting.name.empty()
                    || setting.name.size() > 80 || !scalarText(entry, "type", type, errorMessage)
                    || !scalarText(entry, "default", initial, errorMessage) || !parseWholeNumber(initial, value)
                    || bool(entry["max"]) != (type == "integer") || bool(entry["choices"]) != (type == "choice")
                    || bool(entry["types"]) != (type == "loot"))
                {
                    errorMessage = "invalid setting " + id + " (name, type, optional default and type-specific fields)";
                    return std::nullopt;
                }
                if (type == "integer")
                {
                    uint32_t maximum = 0;
                    if (!entry["max"].IsScalar() || !parseWholeNumber(entry["max"].Scalar(), maximum)
                        || maximum < 1 || maximum > 100)
                    {
                        errorMessage = "integer setting " + id + " needs max from 1 to 100";
                        return std::nullopt;
                    }
                    setting.maximum = int(maximum);
                }
                else if (type == "choice" || type == "loot")
                {
                    const YAML::Node options = entry[type == "choice" ? "choices" : "types"];
                    if (!options.IsSequence() || options.size() < (type == "choice" ? 2u : 1u) || options.size() > 32)
                    {
                        errorMessage = "invalid option list for " + id;
                        return std::nullopt;
                    }
                    for (const YAML::Node &option : options)
                    {
                        if (!option.IsScalar() || option.Scalar().empty() || option.Scalar().size() > 64)
                        {
                            errorMessage = "invalid option for " + id;
                            return std::nullopt;
                        }
                        if (type == "choice")
                        {
                            setting.choices.push_back(option.Scalar());
                            continue;
                        }
                        const auto it = std::ranges::find(LootItemTypeNames, option.Scalar());
                        if (it == LootItemTypeNames.end() || value != 0)
                        {
                            errorMessage = "unknown loot type or non-zero loot default for " + id;
                            return std::nullopt;
                        }
                        setting.lootTypes |= 1u << (it - LootItemTypeNames.begin());
                    }
                    setting.maximum = type == "choice" ? int(setting.choices.size()) - 1 : 2;
                }
                else if (type != "toggle")
                {
                    errorMessage = "unknown setting type for " + id;
                    return std::nullopt;
                }
                if (value > uint32_t(setting.maximum))
                {
                    errorMessage = "setting default out of range for " + id;
                    return std::nullopt;
                }
                setting.initial = int(value);
                if (type == "integer" && setting.maximum == 1)
                {
                    setting.choices = {"0", "1"};
                }
                manifest.settings.push_back(std::move(setting));
            }
        }

        if (const YAML::Node defeats = root["defeats"];
            defeats && !parseContentModDefeats(defeats, manifest, errorMessage))
        {
            return std::nullopt;
        }

        if (const YAML::Node aliases = root["aliases"])
        {
            if (!aliases.IsMap())
            {
                errorMessage = "'aliases' must be a map of id domains to {name: number}";
                return std::nullopt;
            }

            for (YAML::const_iterator domain = aliases.begin(); domain != aliases.end(); ++domain)
            {
                const std::string domainName = domain->first.IsScalar() ? domain->first.Scalar() : std::string();
                const std::optional<std::string> lookup = canonicalContentIdDomain(domainName);
                const ContentModIdRange *pRange = lookup ? manifest.findIdRange(*lookup) : nullptr;

                if (pRange == nullptr || !domain->second.IsMap())
                {
                    errorMessage = "aliases." + domainName + " needs a domain the mod has an idRanges entry for, "
                        "holding {name: number}";
                    return std::nullopt;
                }

                for (YAML::const_iterator entry = domain->second.begin(); entry != domain->second.end(); ++entry)
                {
                    ContentModAlias alias;
                    alias.domain = *lookup;
                    alias.name = entry->first.IsScalar() ? entry->first.Scalar() : std::string();
                    const bool named = !alias.name.empty()
                        && std::all_of(alias.name.begin(), alias.name.end(), [](unsigned char character)
                            {
                                return std::islower(character) != 0 || std::isdigit(character) != 0
                                    || character == '_';
                            });

                    if (!named || !entry->second.IsScalar() || !parseWholeNumber(entry->second.Scalar(), alias.value)
                        || alias.value < pRange->begin || alias.value > pRange->end)
                    {
                        errorMessage = "aliases." + domainName + "." + alias.name + " needs a name of lower case "
                            "letters, digits and underscores and a number of the mod's " + *lookup + " range";
                        return std::nullopt;
                    }

                    manifest.aliases.push_back(std::move(alias));
                }
            }
        }

        if (const YAML::Node luaApi = root["lua_api"])
        {
            std::string luaVersion;
            const std::optional<ContentModVersion> parsed = luaApi.IsMap()
                && checkKeys(luaApi, {"version", "features"}, "lua_api", errorMessage)
                && scalarText(luaApi, "version", luaVersion, errorMessage)
                ? parseContentModVersion(luaVersion) : std::nullopt;

            if (!parsed || parsed->patch != 0 || std::count(luaVersion.begin(), luaVersion.end(), '.') != 1)
            {
                errorMessage = errorMessage.empty()
                    ? "lua_api needs version: \"<major>.<minor>\", the mod Lua API its scripts were written for (as \""
                        + std::to_string(ContentModApiMajor) + "." + std::to_string(ContentModApiMinor)
                        + "\"), and may list features: {<feature>: <revision>}"
                    : errorMessage;
                return std::nullopt;
            }

            manifest.luaApi.declared = true;
            manifest.luaApi.major = parsed->major;
            manifest.luaApi.minor = parsed->minor;

            if (const YAML::Node features = luaApi["features"])
            {
                if (!features.IsMap())
                {
                    errorMessage = "lua_api.features must be a map of feature to revision, as {observers: 1}";
                    return std::nullopt;
                }

                for (YAML::const_iterator feature = features.begin(); feature != features.end(); ++feature)
                {
                    ContentModLuaFeature required;
                    required.name = feature->first.IsScalar() ? feature->first.Scalar() : std::string();
                    const bool named = !required.name.empty()
                        && std::all_of(required.name.begin(), required.name.end(), [](unsigned char character)
                            {
                                return std::islower(character) != 0 || std::isdigit(character) != 0
                                    || character == '_';
                            });
                    const bool repeated = std::any_of(manifest.luaApi.features.begin(),
                        manifest.luaApi.features.end(),
                        [&required](const ContentModLuaFeature &other) { return other.name == required.name; });

                    if (!named || repeated || !feature->second.IsScalar()
                        || !parseWholeNumber(feature->second.Scalar(), required.revision) || required.revision == 0)
                    {
                        errorMessage = "lua_api.features." + required.name + " needs a feature's name, once, and "
                            "the least revision of it the scripts need (a whole number from 1)";
                        return std::nullopt;
                    }

                    manifest.luaApi.features.push_back(std::move(required));
                }
            }
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = std::string("mod.yml: ") + exception.what();
        return std::nullopt;
    }

    return manifest;
}

std::vector<std::string> declaredContentModFiles(const ContentModManifest &manifest)
{
    std::vector<std::string> files;

    for (const ContentModTableEntry &table : manifest.tables)
    {
        files.push_back(table.path);
    }

    for (const ContentModMapEntry &map : manifest.maps)
    {
        if (!map.operationsPath.empty())
        {
            files.push_back(map.operationsPath);
        }

        files.insert(files.end(), map.files.begin(), map.files.end());
    }

    files.insert(files.end(), manifest.scripts.begin(), manifest.scripts.end());
    for (const ContentModEnding &ending : manifest.endings)
    {
        files.push_back("assets/endings/" + ending.id + ".png");
        if (ending.video)
        {
            files.push_back("assets/videos/" + ending.id + ".ogv");
        }
    }

    for (const ContentModDefeat &defeat : manifest.defeats)
    {
        if (defeat.hasOwnVideo())
        {
            files.push_back(*defeat.video);
        }
    }

    for (const ContentModBinding &binding : manifest.bindings)
    {
        files.push_back(binding.path);
    }

    // A path named twice (a new map's companion maps/<stem>.lua that is also a script) is one file: its first name.
    std::set<std::string> keys;
    std::erase_if(files, [&keys](const std::string &file) { return !keys.insert(contentModPathKey(file)).second; });
    return files;
}

ContentModServedFiles contentModServedFiles(const ContentModManifest &manifest)
{
    ContentModServedFiles served;

    if (!manifest.isTranslationAddOn())
    {
        served.directories = {ContentModAssetFolder, std::string(Engine::ModAndroidOverlayFolder)};
    }

    std::set<std::string> keys;
    const auto inServedFolder = [&served](const std::string &key)
    {
        return std::any_of(served.directories.begin(), served.directories.end(),
            [&key](const std::string &directory) { return key.starts_with(contentModPathKey(directory) + "/"); });
    };
    std::vector<std::string> named = declaredContentModFiles(manifest);

    for (const std::string &language : manifest.translationLanguages)
    {
        named.push_back(contentModTranslationPath(language));
    }

    for (const std::string &file : named)
    {
        const std::string key = contentModPathKey(file);

        if (!inServedFolder(key) && keys.insert(key).second)
        {
            served.files.push_back(file);
        }
    }

    return served;
}

std::optional<std::string> resolveContentModAssetPath(
    const std::string &modId,
    const std::string &path,
    std::string &errorMessage)
{
    errorMessage.clear();

    if (!isContainedModPath(path))
    {
        errorMessage = "'" + path + "' is no path a mod can name: write assets/... for the mod's own file, or "
            "engine/... or worlds/... for a file of the game (forward slashes, no '..', not absolute)";
        return std::nullopt;
    }

    const std::string assetPrefix = std::string(ContentModAssetFolder) + "/";

    if (path.starts_with(assetPrefix))
    {
        return Engine::AssetFileSystem::privateModPath(modId, path);
    }

    if (path.starts_with("engine/") || path.starts_with("worlds/"))
    {
        return path;
    }

    errorMessage = "'" + path + "' lies outside the mod's " + assetPrefix + " folder: a mod's art is under "
        + assetPrefix + ", and a file of the game is named from engine/ or worlds/";
    return std::nullopt;
}

std::string contentModMapFilePath(const std::string &fileName)
{
    return "maps/" + lowerAscii(fileName);
}

std::string contentModApiProblem(const ContentModManifest &manifest)
{
    const std::string wanted = std::to_string(manifest.apiMajor) + "." + std::to_string(manifest.apiMinor);
    const std::string provided = std::to_string(ContentModApiMajor) + "." + std::to_string(ContentModApiMinor);

    if (manifest.apiMajor != ContentModApiMajor)
    {
        return "it needs content API " + wanted + " and this game provides " + provided
            + (manifest.apiMajor > ContentModApiMajor ? ": update the game" : ": the mod needs a release for this API");
    }

    if (manifest.apiMinor > ContentModApiMinor)
    {
        return "it needs content API " + wanted + " and this game provides " + provided + ": update the game";
    }

    return {};
}
}
