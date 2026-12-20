#include "game/events/ModLuaApi.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <charconv>
#include <iostream>
#include <regex>
#include <set>
#include <sstream>

namespace OpenYAMM::Game
{
extern const char *const ModLuaApiContractText;

namespace
{
bool readKind(const std::string &text, ModLuaApiKind &kind)
{
    static const std::pair<const char *, ModLuaApiKind> Kinds[] = {{"register", ModLuaApiKind::Register},
        {"action", ModLuaApiKind::Action}, {"draw", ModLuaApiKind::Draw}, {"query", ModLuaApiKind::Query},
        {"pure", ModLuaApiKind::Pure}, {"text", ModLuaApiKind::Text}, {"value", ModLuaApiKind::Value}};

    for (const auto &[pName, value] : Kinds)
    {
        if (text == pName)
        {
            kind = value;
            return true;
        }
    }

    return false;
}

std::string scalarOr(const YAML::Node &node, const char *pKey, const std::string &fallback = {})
{
    const YAML::Node value = node[pKey];
    return value && value.IsScalar() ? value.Scalar() : fallback;
}

// The lines of a Lua text with comments blanked, so that a commented-out call is not read as one.
std::vector<std::string> codeLines(const std::string &text)
{
    std::vector<std::string> lines;
    std::istringstream stream(text);
    bool inBlockComment = false;

    for (std::string line; std::getline(stream, line);)
    {
        std::string code;
        size_t at = 0;

        while (at < line.size())
        {
            if (inBlockComment)
            {
                const size_t end = line.find("]]", at);

                if (end == std::string::npos)
                {
                    at = line.size();
                    break;
                }

                inBlockComment = false;
                at = end + 2;
                continue;
            }

            const size_t comment = line.find("--", at);

            if (comment == std::string::npos)
            {
                code += line.substr(at);
                break;
            }

            code += line.substr(at, comment - at);

            if (line.compare(comment, 4, "--[[") == 0)
            {
                inBlockComment = true;
                at = comment + 4;
                continue;
            }

            break;
        }

        lines.push_back(std::move(code));
    }

    return lines;
}
}

const ModLuaApiEntry *ModLuaApi::find(std::string_view name) const
{
    const auto iterator = std::find_if(entries.begin(), entries.end(),
        [name](const ModLuaApiEntry &entry) { return entry.name == name; });
    return iterator != entries.end() ? &*iterator : nullptr;
}

bool readModLuaApi(const std::string &yamlText, ModLuaApi &api, std::string &errorMessage)
{
    api = {};
    YAML::Node root;

    try
    {
        root = YAML::Load(yamlText);
    }
    catch (const YAML::Exception &exception)
    {
        errorMessage = std::string("the contract is no YAML: ") + exception.what();
        return false;
    }

    if (!root.IsMap() || !root["entries"] || !root["entries"].IsSequence())
    {
        errorMessage = "the contract needs `entries`";
        return false;
    }

    api.version = scalarOr(root, "api");

    if (const YAML::Node library = root["library"]; library && library.IsSequence())
    {
        for (const YAML::Node &name : library)
        {
            api.library.push_back(name.Scalar());
        }
    }

    if (const YAML::Node features = root["features"]; features && features.IsSequence())
    {
        for (const YAML::Node &feature : features)
        {
            api.features.push_back({scalarOr(feature, "name"), feature["revision"].as<uint32_t>(0)});
        }
    }

    std::set<std::string> names;

    for (const YAML::Node &node : root["entries"])
    {
        ModLuaApiEntry entry;
        entry.name = scalarOr(node, "name");
        entry.implementation = scalarOr(node, "impl", entry.name);
        entry.arguments = scalarOr(node, "args");
        entry.result = scalarOr(node, "result");
        entry.since = scalarOr(node, "since");
        entry.stability = scalarOr(node, "stability");
        entry.doc = scalarOr(node, "doc");
        entry.queued = node["queued"].as<bool>(false);
        entry.passesOwner = node["owner"].as<bool>(false);
        entry.ownMapOnly = node["own_map"].as<bool>(false);
        entry.spread = node["spread"].as<bool>(false);
        entry.predicate = node["predicate"].as<bool>(false);
        entry.handlerMayBeNil = node["handler_nil"].as<bool>(false);
        entry.ownedDomain = scalarOr(node, "owned");
        entry.ownedArgument = node["owned_arg"].as<int>(0);
        entry.eventTable = scalarOr(node, "events");
        entry.selectorArgument = node["selector"].as<int>(0);
        entry.handlerArgument = node["handler"].as<int>(0);
        entry.eventArgument = node["event"].as<int>(0);
        entry.textArgument = node["text"].as<int>(0);
        const std::string scope = scalarOr(node, "scope");
        entry.scope = scope == "map" ? ModLuaApiScope::Map
            : scope == "global"      ? ModLuaApiScope::Global
                                     : ModLuaApiScope::Any;

        if (entry.name.empty() || !readKind(scalarOr(node, "kind"), entry.kind) || entry.since.empty()
            || (!scope.empty() && entry.scope == ModLuaApiScope::Any))
        {
            errorMessage = "entry '" + entry.name + "' needs a name, a kind, a since and a known scope";
            return false;
        }

        if ((entry.ownedArgument != 0) != !entry.ownedDomain.empty()
            || (entry.eventArgument != 0) != !entry.eventTable.empty())
        {
            errorMessage = "entry '" + entry.name + "' needs owned with owned_arg and event with events";
            return false;
        }

        if (!names.insert(entry.name).second)
        {
            errorMessage = "entry '" + entry.name + "' is listed twice";
            return false;
        }

        api.entries.push_back(std::move(entry));
    }

    return true;
}

const ModLuaApi &modLuaApi()
{
    static const ModLuaApi Api = []
    {
        ModLuaApi api;
        std::string errorMessage;

        if (!readModLuaApi(ModLuaApiContractText, api, errorMessage))
        {
            std::cerr << "Mod Lua API: game/events/ModLuaApi.yml: " << errorMessage << '\n';
        }

        return api;
    }();
    return Api;
}

const char *modLuaApiKindName(ModLuaApiKind kind)
{
    switch (kind)
    {
        case ModLuaApiKind::Register: return "register";
        case ModLuaApiKind::Action: return "action";
        case ModLuaApiKind::Draw: return "draw";
        case ModLuaApiKind::Query: return "query";
        case ModLuaApiKind::Pure: return "pure";
        case ModLuaApiKind::Text: return "text";
        case ModLuaApiKind::Value: return "value";
    }

    return "query";
}

std::string modLuaApiReference()
{
    const ModLuaApi &api = modLuaApi();
    std::ostringstream text;
    text << "Mod Lua API " << api.version << " (game/events/ModLuaApi.yml): what a content mod's script may call.\n"
         << "Kinds: register (top level only), action and draw (handlers, not predicates), query (handlers and "
            "predicates), pure, text and value (anywhere).\n\nLua library:";

    for (const std::string &name : api.library)
    {
        text << ' ' << name;
    }

    text << "\nFeatures (mod.supports):";

    for (const ModLuaApiFeature &feature : api.features)
    {
        text << ' ' << feature.name << ' ' << feature.revision;
    }

    text << "\n";

    for (const ModLuaApiEntry &entry : api.entries)
    {
        text << "\n" << entry.name;

        if (entry.kind != ModLuaApiKind::Value)
        {
            text << "(" << entry.arguments << ")";
        }

        if (!entry.result.empty())
        {
            text << " -> " << entry.result;
        }

        text << "  [" << modLuaApiKindName(entry.kind)
             << (entry.scope == ModLuaApiScope::Map ? ", map scripts" : "")
             << (entry.scope == ModLuaApiScope::Global ? ", global scripts" : "")
             << (entry.ownMapOnly ? ", the mod's own maps" : "") << ", since " << entry.since << ", "
             << entry.stability << "]\n    " << entry.doc << "\n";
    }

    return text.str();
}

bool ModLuaOwner::owns(std::string_view domain, uint32_t id) const
{
    const auto iterator = ownedRanges.find(std::string(domain));

    if (iterator == ownedRanges.end())
    {
        return false;
    }

    return std::any_of(iterator->second.begin(), iterator->second.end(),
        [id](const std::pair<uint32_t, uint32_t> &range) { return range.first <= id && id <= range.second; });
}

std::string ModLuaChunk::chunkName() const
{
    return "@mods/" + (owner != nullptr ? owner->modId : std::string("?")) + "/" + path;
}

std::vector<std::string> modLuaOwnedWriteProblems(const ModLuaChunk &chunk)
{
    static const std::regex QBitWrite(R"(\b(SetQuestBit|ClearQuestBit)\s*\(\s*(\d+)\s*\))");
    static const std::regex PlayerBitWrite(
        R"(\b(SetPlayerBit|ClearPlayerBit)\s*\(\s*(?:PlayerBit\s*\(\s*(\d+)\s*\)|(\d+))\s*\))");
    std::vector<std::string> problems;
    const std::vector<std::string> lines = codeLines(chunk.text);
    // Whether the owner may write the literal number of a domain; a number past 32 bits is no one's.
    const auto owned = [&chunk](const std::string &domain, const std::string &number)
    {
        uint64_t value = 0;
        const auto [pEnd, error] = std::from_chars(number.data(), number.data() + number.size(), value);
        return error == std::errc() && value <= 0xFFFFFFFFull && chunk.owner != nullptr
            && chunk.owner->owns(domain, static_cast<uint32_t>(value));
    };

    for (size_t index = 0; index < lines.size(); ++index)
    {
        const std::string where = chunk.chunkName().substr(1) + ":" + std::to_string(index + 1) + ": ";

        for (std::sregex_iterator match(lines[index].begin(), lines[index].end(), QBitWrite), end; match != end;
             ++match)
        {
            const std::string qbit = (*match)[2].str();

            if (!owned("qbits", qbit))
            {
                problems.push_back(where + (*match)[1].str() + "(" + qbit + ") writes a QBit that is "
                    "not the mod's: use its own qbits range, a required mod's, or name the QBit with a reason in "
                    "mod.yml writes_qbits");
            }
        }

        for (std::sregex_iterator match(lines[index].begin(), lines[index].end(), PlayerBitWrite), end;
             match != end; ++match)
        {
            const std::string number = (*match)[2].matched ? (*match)[2].str() : (*match)[3].str();

            if (!owned("player_bits", number))
            {
                problems.push_back(where + (*match)[1].str() + "(" + number + ") writes a player bit that is not the "
                    "mod's: declare idRanges player_bits (20000-65535) and use a bit of it, or a required mod's");
            }
        }
    }

    return problems;
}

std::vector<std::string> modLuaUnknownEvtCalls(const std::string &path, const std::string &text)
{
    static const std::regex Call(R"(\bevt\.([A-Za-z_][A-Za-z0-9_]*))");
    std::vector<std::string> unknown;
    const std::vector<std::string> lines = codeLines(text);

    for (size_t index = 0; index < lines.size(); ++index)
    {
        for (std::sregex_iterator match(lines[index].begin(), lines[index].end(), Call), end; match != end; ++match)
        {
            const std::string name = "evt." + (*match)[1].str();

            if (modLuaApi().find(name) == nullptr)
            {
                unknown.push_back(path + ":" + std::to_string(index + 1) + ": " + name);
            }
        }
    }

    return unknown;
}
}
