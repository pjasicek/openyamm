#include "game/events/ModLuaApi.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cctype>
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

// Reads the type language of ModLuaApi.yml's header: union := postfix ('|' postfix)*, postfix := primary '?'?,
// primary := name | '{' union '}' | '{' field (',' field)* '}', field := name '?'? ':' union.
class TypeReader
{
public:
    explicit TypeReader(const std::string &text)
        : m_text(text)
    {
    }

    bool read(ModLuaApiType &type, std::string &errorMessage)
    {
        if (!readUnion(type))
        {
            errorMessage = "type '" + m_text + "': " + m_error;
            return false;
        }

        skipSpaces();

        if (m_at != m_text.size())
        {
            errorMessage = "type '" + m_text + "': unexpected '" + m_text.substr(m_at) + "'";
            return false;
        }

        return true;
    }

private:
    void skipSpaces()
    {
        while (m_at < m_text.size() && m_text[m_at] == ' ')
        {
            ++m_at;
        }
    }

    bool take(char character)
    {
        skipSpaces();

        if (m_at < m_text.size() && m_text[m_at] == character)
        {
            ++m_at;
            return true;
        }

        return false;
    }

    std::string readName()
    {
        skipSpaces();
        const size_t begin = m_at;

        while (m_at < m_text.size()
            && (std::isalnum(static_cast<unsigned char>(m_text[m_at])) != 0 || m_text[m_at] == '_'
                || (m_text[m_at] == '.' && m_at > begin)))
        {
            ++m_at;
        }

        return m_text.substr(begin, m_at - begin);
    }

    bool readUnion(ModLuaApiType &type)
    {
        if (!readPostfix(type))
        {
            return false;
        }

        if (!take('|'))
        {
            return true;
        }

        ModLuaApiType alternatives;
        alternatives.kind = ModLuaApiTypeKind::Union;
        alternatives.items.push_back(std::move(type));

        do
        {
            ModLuaApiType next;

            if (!readPostfix(next))
            {
                return false;
            }

            alternatives.items.push_back(std::move(next));
        } while (take('|'));

        type = std::move(alternatives);
        return true;
    }

    bool readPostfix(ModLuaApiType &type)
    {
        if (!readPrimary(type))
        {
            return false;
        }

        type.nilable = take('?');
        return true;
    }

    bool readPrimary(ModLuaApiType &type)
    {
        if (take('{'))
        {
            // A record starts with `name:` or `name?:`.
            const size_t start = m_at;
            const std::string first = readName();
            const bool record = !first.empty() && (take(':') || (take('?') && take(':')));
            m_at = start;

            if (record)
            {
                type.kind = ModLuaApiTypeKind::Record;

                do
                {
                    ModLuaApiField field;
                    field.name = readName();
                    field.optional = take('?');

                    if (field.name.empty() || !take(':') || !readUnion(field.type))
                    {
                        m_error = m_error.empty() ? "a record's field is `name: type`" : m_error;
                        return false;
                    }

                    type.fields.push_back(std::move(field));
                } while (take(','));
            }
            else
            {
                type.kind = ModLuaApiTypeKind::List;
                type.items.emplace_back();

                if (!readUnion(type.items.back()))
                {
                    return false;
                }
            }

            if (!take('}'))
            {
                m_error = "a '{' without its '}'";
                return false;
            }

            return true;
        }

        const std::string name = readName();
        static const std::pair<const char *, ModLuaApiTypeKind> Names[] = {{"any", ModLuaApiTypeKind::Any},
            {"nil", ModLuaApiTypeKind::Nil}, {"integer", ModLuaApiTypeKind::Integer},
            {"number", ModLuaApiTypeKind::Number}, {"string", ModLuaApiTypeKind::String},
            {"boolean", ModLuaApiTypeKind::Boolean}, {"function", ModLuaApiTypeKind::Function},
            {"table", ModLuaApiTypeKind::Table}};

        if (name.empty())
        {
            m_error = "a type name is missing";
            return false;
        }

        for (const auto &[pName, kind] : Names)
        {
            if (name == pName)
            {
                type.kind = kind;
                return true;
            }
        }

        // `selector` or a constant set: an integer with a name.
        type.kind = ModLuaApiTypeKind::Integer;
        type.name = name;
        return true;
    }

    const std::string &m_text;
    size_t m_at = 0;
    std::string m_error;
};

bool readParameter(const YAML::Node &node, bool result, ModLuaApiParameter &parameter, std::string &errorMessage)
{
    if (node.IsScalar() && result)
    {
        parameter.typeText = node.Scalar();
    }
    else if (node.IsMap())
    {
        parameter.name = scalarOr(node, "name");
        parameter.typeText = scalarOr(node, "type");
        parameter.optional = node["optional"].as<bool>(false);
        parameter.defaultValue = scalarOr(node, "default");
        parameter.doc = scalarOr(node, "doc");
    }

    if ((!result && parameter.name.empty()) || parameter.typeText.empty())
    {
        errorMessage = result ? "a result needs a type" : "a parameter needs a name and a type";
        return false;
    }

    if (!parameter.defaultValue.empty() && !parameter.optional)
    {
        errorMessage = "parameter '" + parameter.name + "' has a default but is not optional";
        return false;
    }

    return readModLuaApiType(parameter.typeText, parameter.type, errorMessage);
}

bool readSignature(const YAML::Node &node, ModLuaApiSignature &signature, std::string &errorMessage)
{
    if (!node.IsMap())
    {
        errorMessage = "a call form is a map {params, result, doc}";
        return false;
    }

    signature.doc = scalarOr(node, "doc");

    if (const YAML::Node params = node["params"]; params)
    {
        if (!params.IsSequence())
        {
            errorMessage = "params is a list";
            return false;
        }

        for (const YAML::Node &param : params)
        {
            ModLuaApiParameter parameter;

            if (!readParameter(param, false, parameter, errorMessage))
            {
                return false;
            }

            if (!parameter.optional && !signature.parameters.empty() && signature.parameters.back().optional)
            {
                errorMessage = "parameter '" + parameter.name + "' is required after an optional one";
                return false;
            }

            signature.parameters.push_back(std::move(parameter));
        }
    }

    if (const YAML::Node result = node["result"]; result)
    {
        if (result.IsSequence())
        {
            for (const YAML::Node &value : result)
            {
                ModLuaApiParameter parameter;

                if (!readParameter(value, true, parameter, errorMessage))
                {
                    return false;
                }

                signature.results.push_back(std::move(parameter));
            }
        }
        else
        {
            ModLuaApiParameter parameter;

            if (!readParameter(result, true, parameter, errorMessage))
            {
                return false;
            }

            signature.results.push_back(std::move(parameter));
        }
    }

    return true;
}

// Whether a named integer type is one the contract knows: selector, a value entry (Players) or a const table.
bool knownIntegerName(const ModLuaApi &api, const ModLuaApiType &type, std::string &unknown)
{
    if (type.kind == ModLuaApiTypeKind::Integer && !type.name.empty() && type.name != "selector"
        && !type.name.starts_with("const."))
    {
        const ModLuaApiEntry *pValue = api.find(type.name);

        if (pValue == nullptr || pValue->kind != ModLuaApiKind::Value)
        {
            unknown = type.name;
            return false;
        }
    }

    for (const ModLuaApiType &item : type.items)
    {
        if (!knownIntegerName(api, item, unknown))
        {
            return false;
        }
    }

    for (const ModLuaApiField &field : type.fields)
    {
        if (!knownIntegerName(api, field.type, unknown))
        {
            return false;
        }
    }

    return true;
}

std::string kindsText(const std::vector<ModLuaValueKind> &arguments)
{
    std::string text;

    for (const ModLuaValueKind kind : arguments)
    {
        text += (text.empty() ? "" : ", ") + std::string(modLuaValueKindName(kind));
    }

    return text;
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
    const std::vector<ModLuaApiEntry> &list = name.starts_with("self:") ? behavior : entries;
    const auto iterator = std::find_if(list.begin(), list.end(),
        [name](const ModLuaApiEntry &entry) { return entry.name == name; });
    return iterator != list.end() ? &*iterator : nullptr;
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
    const auto readEntry = [&names, &errorMessage](const YAML::Node &node, ModLuaApiEntry &entry)
    {
        entry.name = scalarOr(node, "name");
        entry.implementation = scalarOr(node, "impl", entry.name);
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

        if (node["args"] || (node["result"] && !node["signatures"]))
        {
            errorMessage = "entry '" + entry.name + "': arguments and results are in `signatures`";
            return false;
        }

        if (const YAML::Node signatures = node["signatures"]; signatures)
        {
            if (!signatures.IsSequence())
            {
                errorMessage = "entry '" + entry.name + "': signatures is a list of call forms";
                return false;
            }

            for (const YAML::Node &form : signatures)
            {
                ModLuaApiSignature signature;
                std::string problem;

                if (!readSignature(form, signature, problem))
                {
                    errorMessage = "entry '" + entry.name + "': " + problem;
                    return false;
                }

                entry.signatures.push_back(std::move(signature));
            }
        }

        if (entry.signatures.empty() != (entry.kind == ModLuaApiKind::Value))
        {
            errorMessage = "entry '" + entry.name + "': a function has one or more signatures, a value none";
            return false;
        }

        // The arguments the environment checks lie inside a form.
        size_t widest = 0;

        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            widest = std::max(widest, signature.parameters.size());
        }

        for (const int argument : {entry.ownedArgument, entry.selectorArgument, entry.handlerArgument,
                 entry.eventArgument, entry.textArgument})
        {
            if (argument < 0 || static_cast<size_t>(argument) > widest)
            {
                errorMessage = "entry '" + entry.name + "': argument " + std::to_string(argument)
                    + " is past its signatures";
                return false;
            }
        }

        return true;
    };

    for (const YAML::Node &node : root["entries"])
    {
        ModLuaApiEntry entry;

        if (!readEntry(node, entry))
        {
            return false;
        }

        api.entries.push_back(std::move(entry));
    }

    for (const YAML::Node &node : root["behavior"])
    {
        ModLuaApiEntry entry;

        if (!readEntry(node, entry))
        {
            return false;
        }

        if (!entry.name.starts_with("self:")
            || (entry.kind != ModLuaApiKind::Action && entry.kind != ModLuaApiKind::Query))
        {
            errorMessage = "behavior entry '" + entry.name + "' needs a name self:<function> and the kind action or "
                "query";
            return false;
        }

        api.behavior.push_back(std::move(entry));
    }

    const auto knownTypes = [&api, &errorMessage](const ModLuaApiEntry &entry)
    {
        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            for (const std::vector<ModLuaApiParameter> *pList : {&signature.parameters, &signature.results})
            {
                for (const ModLuaApiParameter &parameter : *pList)
                {
                    std::string unknown;

                    if (!knownIntegerName(api, parameter.type, unknown))
                    {
                        errorMessage = "entry '" + entry.name + "': type '" + unknown
                            + "' is neither a base type nor a constant set of the contract";
                        return false;
                    }
                }
            }
        }

        return true;
    };

    return std::all_of(api.entries.begin(), api.entries.end(), knownTypes)
        && std::all_of(api.behavior.begin(), api.behavior.end(), knownTypes);
}

size_t ModLuaApiSignature::requiredCount() const
{
    size_t count = 0;

    for (const ModLuaApiParameter &parameter : parameters)
    {
        count += parameter.optional ? 0 : 1;
    }

    return count;
}

bool readModLuaApiType(const std::string &text, ModLuaApiType &type, std::string &errorMessage)
{
    type = {};
    return TypeReader(text).read(type, errorMessage);
}

std::string modLuaApiTypeText(const ModLuaApiType &type)
{
    std::string text;

    switch (type.kind)
    {
        case ModLuaApiTypeKind::Any: text = "any"; break;
        case ModLuaApiTypeKind::Nil: text = "nil"; break;
        case ModLuaApiTypeKind::Integer: text = type.name.empty() ? "integer" : type.name; break;
        case ModLuaApiTypeKind::Number: text = "number"; break;
        case ModLuaApiTypeKind::String: text = "string"; break;
        case ModLuaApiTypeKind::Boolean: text = "boolean"; break;
        case ModLuaApiTypeKind::Function: text = "function"; break;
        case ModLuaApiTypeKind::Table: text = "table"; break;
        case ModLuaApiTypeKind::List: text = "{" + modLuaApiTypeText(type.items.front()) + "}"; break;
        case ModLuaApiTypeKind::Record:
            text = "{";

            for (const ModLuaApiField &field : type.fields)
            {
                text += (text.size() > 1 ? ", " : "") + field.name + (field.optional ? "?: " : ": ")
                    + modLuaApiTypeText(field.type);
            }

            text += "}";
            break;
        case ModLuaApiTypeKind::Union:
            for (const ModLuaApiType &item : type.items)
            {
                text += (text.empty() ? "" : "|") + modLuaApiTypeText(item);
            }

            if (type.nilable)
            {
                text = "(" + text + ")";
            }

            break;
    }

    return type.nilable ? text + "?" : text;
}

const char *modLuaValueKindName(ModLuaValueKind kind)
{
    switch (kind)
    {
        case ModLuaValueKind::Nil: return "nil";
        case ModLuaValueKind::Integer: return "integer";
        case ModLuaValueKind::Number: return "number";
        case ModLuaValueKind::String: return "string";
        case ModLuaValueKind::Boolean: return "boolean";
        case ModLuaValueKind::Function: return "function";
        case ModLuaValueKind::Table: return "table";
        case ModLuaValueKind::Unknown: return "?";
    }

    return "?";
}

bool modLuaApiTypeAccepts(const ModLuaApiType &type, ModLuaValueKind kind)
{
    if (kind == ModLuaValueKind::Unknown || type.kind == ModLuaApiTypeKind::Any)
    {
        return true;
    }

    if (kind == ModLuaValueKind::Nil && (type.nilable || type.kind == ModLuaApiTypeKind::Nil))
    {
        return true;
    }

    switch (type.kind)
    {
        case ModLuaApiTypeKind::Integer: return kind == ModLuaValueKind::Integer;
        case ModLuaApiTypeKind::Number: return kind == ModLuaValueKind::Integer || kind == ModLuaValueKind::Number;
        case ModLuaApiTypeKind::String: return kind == ModLuaValueKind::String;
        case ModLuaApiTypeKind::Boolean: return kind == ModLuaValueKind::Boolean;
        case ModLuaApiTypeKind::Function: return kind == ModLuaValueKind::Function;
        case ModLuaApiTypeKind::Table:
        case ModLuaApiTypeKind::List:
        case ModLuaApiTypeKind::Record: return kind == ModLuaValueKind::Table;
        case ModLuaApiTypeKind::Union:
            return std::any_of(type.items.begin(), type.items.end(),
                [kind](const ModLuaApiType &item) { return modLuaApiTypeAccepts(item, kind); });
        default: return false;
    }
}

const ModLuaApiSignature *modLuaApiMatchSignature(const ModLuaApiEntry &entry,
    const std::vector<ModLuaValueKind> &arguments)
{
    for (const ModLuaApiSignature &signature : entry.signatures)
    {
        const size_t count = std::max(arguments.size(), signature.parameters.size());
        bool fits = true;

        for (size_t index = 0; index < count && fits; ++index)
        {
            if (index >= signature.parameters.size())
            {
                // Past the form's parameters only nils, which Lua cannot tell from none.
                fits = arguments[index] == ModLuaValueKind::Nil;
                continue;
            }

            const ModLuaApiParameter &parameter = signature.parameters[index];
            const ModLuaValueKind kind = index < arguments.size() ? arguments[index] : ModLuaValueKind::Nil;
            fits = (kind == ModLuaValueKind::Nil && parameter.optional) || modLuaApiTypeAccepts(parameter.type, kind);
        }

        if (fits)
        {
            return &signature;
        }
    }

    return nullptr;
}

std::string modLuaApiCallProblem(const ModLuaApiEntry &entry, const std::vector<ModLuaValueKind> &arguments)
{
    if (entry.kind == ModLuaApiKind::Value || modLuaApiMatchSignature(entry, arguments) != nullptr)
    {
        return {};
    }

    std::string problem = entry.name + ": no call form takes (" + kindsText(arguments) + "); "
        + (entry.signatures.size() == 1 ? "its form: " : "its forms: ");

    for (size_t index = 0; index < entry.signatures.size(); ++index)
    {
        problem += (index == 0 ? "" : " | ") + modLuaApiDeclaration(entry, entry.signatures[index]);
    }

    return problem;
}

std::string modLuaApiDeclaration(const ModLuaApiEntry &entry, const ModLuaApiSignature &signature)
{
    std::string text = entry.name + "(";

    for (size_t index = 0; index < signature.parameters.size(); ++index)
    {
        const ModLuaApiParameter &parameter = signature.parameters[index];
        text += (index == 0 ? "" : ", ") + parameter.name + (parameter.optional ? "?: " : ": ")
            + modLuaApiTypeText(parameter.type) + (parameter.defaultValue.empty() ? "" : " = " + parameter.defaultValue);
    }

    text += ")";

    for (size_t index = 0; index < signature.results.size(); ++index)
    {
        const ModLuaApiParameter &result = signature.results[index];
        text += (index == 0 ? " -> " : ", ") + (result.name.empty() ? "" : result.name + ": ")
            + modLuaApiTypeText(result.type);
    }

    return text;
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

bool modLuaGameplayObserver(std::string_view observer)
{
    return observer == "equipment_changed" || observer == "spell_cast" || observer == "damage_applied"
        || observer == "event_completed";
}

bool modLuaGameplayObserverMayCall(const ModLuaApiEntry &entry)
{
    if (entry.kind == ModLuaApiKind::Action)
    {
        static constexpr std::array<std::string_view, 6> Allowed = {
            "mod.set", "mod.mapSet", "evt.SetQuestBit", "evt.ClearQuestBit", "evt.StatusText", "evt.PlaySound"};
        return std::find(Allowed.begin(), Allowed.end(), entry.name) != Allowed.end();
    }

    return entry.kind != ModLuaApiKind::Draw && entry.kind != ModLuaApiKind::Register;
}

bool modLuaPredicateMayCall(const ModLuaApiEntry &entry)
{
    return entry.kind != ModLuaApiKind::Register && entry.kind != ModLuaApiKind::Action
        && entry.kind != ModLuaApiKind::Draw;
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

    text << "Types: integer, number, string, boolean, function, table, any; selector (MapVar(n), Gold, ...); a constant "
            "set (Players, DoorAction, const.Damage): one of its integers; {T} a list; {a: T, b?: T} a table with "
            "those fields; T? T or nil; A|B either. name?: an optional argument (= its default).\n";

    const auto describe = [&text](const ModLuaApiEntry &entry)
    {
        text << "\n";

        if (entry.kind == ModLuaApiKind::Value)
        {
            text << entry.name << "\n";
        }

        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            text << modLuaApiDeclaration(entry, signature) << "\n";

            if (!signature.doc.empty())
            {
                text << "    -- " << signature.doc << "\n";
            }
        }

        text << "    [" << modLuaApiKindName(entry.kind) << (entry.scope == ModLuaApiScope::Map ? ", map scripts" : "")
             << (entry.scope == ModLuaApiScope::Global ? ", global scripts" : "")
             << (entry.ownMapOnly ? ", the mod's own maps" : "") << ", since " << entry.since << ", "
             << entry.stability << "] " << entry.doc << "\n";

        // Each parameter's meaning once, under its name.
        std::set<std::string> described;

        for (const ModLuaApiSignature &signature : entry.signatures)
        {
            for (const ModLuaApiParameter &parameter : signature.parameters)
            {
                if (!parameter.doc.empty() && described.insert(parameter.name + "\n" + parameter.doc).second)
                {
                    text << "    " << parameter.name << ": " << parameter.doc << "\n";
                }
            }
        }
    };

    for (const ModLuaApiEntry &entry : api.entries)
    {
        describe(entry);
    }

    text << "\nActor behaviours (mod.yml bindings: behaviors): the functions of `self` in a handler. A behaviour script "
            "has the Lua library above, Behavior and these, and none of the functions above.\n";

    for (const ModLuaApiEntry &entry : api.behavior)
    {
        describe(entry);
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
    static const std::regex NpcCall(
        R"(\bevt\.(MoveNPC|SpeakNPC|SetNPCGreeting|SetNPCTopic)\s*\(\s*(\d+)\s*[,)])");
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

        for (std::sregex_iterator match(lines[index].begin(), lines[index].end(), NpcCall), end; match != end;
             ++match)
        {
            const std::string npc = (*match)[2].str();

            if (!owned("npcs", npc))
            {
                problems.push_back(where + "evt." + (*match)[1].str() + "(" + npc + ") needs an NPC in the mod's "
                    "npcs range or a required mod's");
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
