#include "game/content/ContentModMapAdditions.h"
#include "engine/BoundedYaml.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdlib>
#include <set>

namespace OpenYAMM::Game
{
namespace
{
// World coordinates a map can hold: the outdoor terrain spans -22528 to 22528, indoor maps less.
constexpr int CoordinateLimit = 32767;

std::string lowerAscii(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return static_cast<char>(std::tolower(character)); });
    return text;
}

std::string at(const YAML::Node &node)
{
    return "line " + std::to_string(node.Mark().line + 1) + ": ";
}

// [x, y, z], or [x, y] where `pHasZ` takes it (z then 0, and *pHasZ false).
bool readPosition(const YAML::Node &node, const std::string &what, int &x, int &y, int &z, std::string &errorMessage,
    bool *pHasZ = nullptr)
{
    const bool flat = pHasZ != nullptr && node && node.IsSequence() && node.size() == 2;

    if (!node || !node.IsSequence() || (node.size() != 3 && !flat))
    {
        errorMessage = what + (pHasZ != nullptr ? " is [x, y, z], or [x, y] for the ground's height" : " is [x, y, z]");
        return false;
    }

    int *pValues[3] = {&x, &y, &z};
    z = 0;

    if (pHasZ != nullptr)
    {
        *pHasZ = !flat;
    }

    for (size_t index = 0; index < node.size(); ++index)
    {
        try
        {
            const double value = node[index].as<double>();

            if (!std::isfinite(value) || std::fabs(value) > CoordinateLimit || value != std::floor(value))
            {
                errorMessage = what + " holds whole numbers from -32767 to 32767";
                return false;
            }

            *pValues[index] = static_cast<int>(value);
        }
        catch (const YAML::Exception &)
        {
            errorMessage = what + " holds whole numbers from -32767 to 32767";
            return false;
        }
    }

    return true;
}

bool readFacing(const YAML::Node &node, const std::string &what, int &degrees, std::string &errorMessage)
{
    if (!node)
    {
        degrees = 0;
        return true;
    }

    try
    {
        const double value = node.as<double>();

        if (!std::isfinite(value) || value <= -360.0 || value >= 360.0)
        {
            errorMessage = what + " is degrees above -360 and below 360";
            return false;
        }

        // -90 faces where 270 does.
        degrees = (static_cast<int>(std::lround(value)) % 360 + 360) % 360;
        return true;
    }
    catch (const YAML::Exception &)
    {
        errorMessage = what + " is degrees above -360 and below 360";
        return false;
    }
}

// A whole number or a list of them, each from 1 to `maximum`, different, at most `limit`.
bool readNumbers(const YAML::Node &node, const std::string &what, uint32_t maximum, size_t limit,
    std::vector<uint32_t> &values, std::string &errorMessage)
{
    values.clear();

    if (!node)
    {
        return true;
    }

    const std::string expected = what + " is a QBit or a list of up to " + std::to_string(limit)
        + " different QBits, whole numbers from 1 to " + std::to_string(maximum);
    std::vector<YAML::Node> items;

    if (node.IsSequence())
    {
        for (const YAML::Node &item : node)
        {
            items.push_back(item);
        }
    }
    else
    {
        items.push_back(node);
    }

    if (items.size() > limit)
    {
        errorMessage = expected;
        return false;
    }

    for (const YAML::Node &item : items)
    {
        const std::string text = item.IsScalar() ? item.Scalar() : std::string();

        if (text.empty() || text.size() > 9 || !std::all_of(text.begin(), text.end(),
                [](unsigned char character) { return std::isdigit(character) != 0; }))
        {
            errorMessage = expected;
            return false;
        }

        const uint32_t value = static_cast<uint32_t>(std::stoul(text));

        if (value == 0 || value > maximum || std::find(values.begin(), values.end(), value) != values.end())
        {
            errorMessage = expected;
            return false;
        }

        values.push_back(value);
    }

    return true;
}

// A whole number from `minimum` to `maximum`.
bool readWholeNumber(const YAML::Node &node, const std::string &what, uint32_t minimum, uint32_t maximum,
    uint32_t &value, std::string &errorMessage)
{
    const std::string text = node && node.IsScalar() ? node.Scalar() : std::string();

    if (text.empty() || text.size() > 9 || !std::all_of(text.begin(), text.end(),
            [](unsigned char character) { return std::isdigit(character) != 0; })
        || std::stoul(text) < minimum || std::stoul(text) > maximum)
    {
        errorMessage = what + " is a whole number from " + std::to_string(minimum) + " to " + std::to_string(maximum);
        return false;
    }

    value = static_cast<uint32_t>(std::stoul(text));
    return true;
}

// The largest item number (items.txt's 16-bit numbers); whether it exists is the loader's check.
constexpr uint32_t ItemMaximum = 65535;

// A chest's items: a list of item numbers, at most ContentModChestItemLimit, the same one more than once if it holds
// more than one.
bool readItemList(const YAML::Node &node, std::vector<uint32_t> &items, std::string &errorMessage)
{
    items.clear();

    if (!node)
    {
        return true;
    }

    const std::string expected = "items is a list of up to " + std::to_string(ContentModChestItemLimit)
        + " item numbers (items.txt), whole numbers from 1 to " + std::to_string(ItemMaximum);

    if (!node.IsSequence() || node.size() > ContentModChestItemLimit)
    {
        errorMessage = expected;
        return false;
    }

    for (const YAML::Node &item : node)
    {
        uint32_t value = 0;

        if (!readWholeNumber(item, "items", 1, ItemMaximum, value, errorMessage))
        {
            errorMessage = expected;
            return false;
        }

        items.push_back(value);
    }

    return true;
}

bool readText(const YAML::Node &node, const std::string &key, std::string &value, std::string &errorMessage)
{
    const YAML::Node child = node[key];

    if (!child)
    {
        value.clear();
        return true;
    }

    if (!child.IsScalar())
    {
        errorMessage = key + " is text";
        return false;
    }

    value = child.Scalar();
    return true;
}

bool hasOnlyKeys(const YAML::Node &node, const std::set<std::string> &keys, std::string &errorMessage)
{
    for (const auto &entry : node)
    {
        const std::string key = entry.first.Scalar();

        if (!keys.contains(key))
        {
            errorMessage = "unknown key '" + key + "'";
            return false;
        }
    }

    return true;
}

bool isLocalKey(const std::string &key)
{
    return !key.empty() && key.size() <= 64 && std::islower(static_cast<unsigned char>(key.front()))
        && std::all_of(key.begin(), key.end(), [](unsigned char character)
            { return std::islower(character) || std::isdigit(character) || character == '_'; });
}

std::string luaString(const std::string &text)
{
    return contentModLuaString(text);
}

// A number from `minimum` to `maximum`, whole or not.
bool readNumber(const YAML::Node &node, const std::string &what, double minimum, double maximum, double &value,
    std::string &errorMessage)
{
    const std::string expected = what + " is a number from " + std::to_string(static_cast<int>(minimum)) + " to "
        + std::to_string(static_cast<int>(maximum));

    try
    {
        value = node.IsScalar() ? node.as<double>() : minimum - 1.0;
    }
    catch (const YAML::Exception &)
    {
        errorMessage = expected;
        return false;
    }

    if (!std::isfinite(value) || value < minimum || value > maximum)
    {
        errorMessage = expected;
        return false;
    }

    return true;
}

bool readFlag(const YAML::Node &node, const std::string &what, bool &value, std::string &errorMessage)
{
    if (!node)
    {
        return true;
    }

    try
    {
        value = node.as<bool>();
        return true;
    }
    catch (const YAML::Exception &)
    {
        errorMessage = what + " is true or false";
        return false;
    }
}

// A sound's name as an ambient sound gives it: lower case letters, digits, underscores and hyphens, in folders of the
// game's audio apart by '/', with no extension.
bool isSoundName(const std::string &name)
{
    return !name.empty() && name.size() <= 96 && name.front() != '/' && name.back() != '/'
        && name.find("//") == std::string::npos
        && std::all_of(name.begin(), name.end(), [](unsigned char character)
            { return std::islower(character) || std::isdigit(character) || character == '_' || character == '-'
                  || character == '/'; });
}

// An ambient_sound's own keys; `at` and `id` are read already.
bool readAmbientSound(const YAML::Node &node, ContentModMapAddition &addition, std::string &errorMessage)
{
    if (!addition.decoration.empty() || !addition.monster.empty() || !addition.hint.empty() || node["to"]
        || node["facing"] || node["on_killed"])
    {
        errorMessage = "an ambient_sound names its sound, and no decoration, monster, hint, to, facing or on_killed";
        return false;
    }

    if (!readText(node, "sound", addition.sound, errorMessage))
    {
        return false;
    }

    addition.sound = lowerAscii(addition.sound);

    if (!isSoundName(addition.sound))
    {
        errorMessage = "sound names a sound without its extension: the mod's own (<mod>_surf) or the game's, lower "
            "case letters, digits, underscores and hyphens, its folders apart by /";
        return false;
    }

    uint32_t radius = 0;
    double innerRadius = 0.0;
    double volume = 1.0;

    if (!readWholeNumber(node["radius"], "radius", ContentModAmbientSoundRadiusMinimum,
            ContentModAmbientSoundRadiusLimit, radius, errorMessage)
        || (node["inner_radius"] && !readNumber(node["inner_radius"], "inner_radius", 0.0, radius - 1.0, innerRadius,
            errorMessage))
        || (node["volume"] && !readNumber(node["volume"], "volume", 0.0, 1.0, volume, errorMessage))
        || !readFlag(node["loop"], "loop", addition.loop, errorMessage)
        || !readFlag(node["day_only"], "day_only", addition.dayOnly, errorMessage)
        || !readFlag(node["night_only"], "night_only", addition.nightOnly, errorMessage))
    {
        errorMessage = errorMessage.starts_with("radius") ? errorMessage + " (how far the sound is heard)"
                                                          : errorMessage;
        return false;
    }

    if (addition.dayOnly && addition.nightOnly)
    {
        errorMessage = "a sound is day_only or night_only, not both";
        return false;
    }

    if (const YAML::Node waitNode = node["wait"])
    {
        double waitMin = 0.0;
        double waitMax = 0.0;
        const double limit = ContentModAmbientSoundWaitLimit;

        if (!waitNode.IsSequence() || waitNode.size() != 2
            || !readNumber(waitNode[0], "wait", 0.0, limit, waitMin, errorMessage)
            || !readNumber(waitNode[1], "wait", 0.0, limit, waitMax, errorMessage) || waitMax < waitMin)
        {
            errorMessage = "wait is [least, most] seconds, from 0 to " + std::to_string(ContentModAmbientSoundWaitLimit)
                + ", the least not above the most";
            return false;
        }

        addition.waitMinSeconds = static_cast<float>(waitMin);
        addition.waitMaxSeconds = static_cast<float>(waitMax);
    }

    addition.radius = static_cast<int>(radius);
    addition.innerRadius = static_cast<int>(std::lround(innerRadius));
    addition.volume = static_cast<float>(volume);
    return true;
}

// The largest QBit a kill may name (the quests table's limit); whether it is the mod's own is the selection's check.
constexpr uint32_t KillQBitMaximum = 999999;
// The largest house a door may enter (the houses table's limit).
constexpr uint32_t HouseMaximum = 65535;

std::string eventGuard(const std::string &mod, const std::string &event, const std::string &what)
{
    return "if evt.map[" + event + "] ~= nil then\n    error(" + luaString("content mod " + mod
        + ": the map's own script has event " + event + ", which the game gives the mods' " + what) + ")\nend\n";
}

std::string killHookLua(const ContentModKillCredit &credit)
{
    const std::string event = std::to_string(credit.eventId);
    std::string text = "\n-- content mod " + credit.mod + ": " + credit.label + " (killed)\n"
        + eventGuard(credit.mod, event, "kill credits") + "RegisterMonsterKilledHook(" + event + ", "
        + luaString("content mod " + credit.mod + ": " + credit.label + " killed") + ", function(context)\n"
        "    if context.group ~= " + std::to_string(credit.group) + " or not context.byParty then\n"
        "        return\n    end\n";

    if (credit.wholeGroup)
    {
        text += "    if not evt.CheckMonstersKilled(ActorKillCheck.Group, " + std::to_string(credit.group)
            + ", 0, false) then\n        return\n    end\n";
    }

    for (const uint32_t qbit : credit.action.setQBits)
    {
        text += "    SetQBit(QBit(" + std::to_string(qbit) + "))\n";
    }

    for (const uint32_t qbit : credit.action.clearQBits)
    {
        text += "    ClearQBit(QBit(" + std::to_string(qbit) + "))\n";
    }

    return text + "end)\n";
}
}

int contentModYawUnits(int degrees)
{
    const int units = static_cast<int>(std::lround(degrees * 2048.0 / 360.0)) % 2048;
    return (units + 2048) % 2048;
}

int contentModFacingDegrees(int degrees)
{
    return ((degrees % 360) + 360) % 360;
}

bool contentModHasMapAdditions(const std::vector<ContentModMapAdditionSet> &sets)
{
    return std::any_of(sets.begin(), sets.end(),
        [](const ContentModMapAdditionSet &set) { return !set.additions.empty(); });
}

bool contentModMapAdditionNeedsEvent(const ContentModMapAddition &addition)
{
    return addition.travel.has_value() || addition.house != 0 || addition.onKilled.has_value()
        || addition.kind == ContentModMapAdditionChest;
}

std::vector<std::array<int, 2>> contentModAdditionPoints(const ContentModMapAddition &addition)
{
    std::vector<std::array<int, 2>> points = {{addition.x, addition.y}};

    if (addition.kind != ContentModMapAdditionSpawn)
    {
        return points;
    }

    const uint32_t others = addition.count > 1 ? addition.count - 1 : 0;

    for (uint32_t index = 0; index < others; ++index)
    {
        const double angle = 2.0 * 3.14159265358979323846 * index / others;
        points.push_back({addition.x + static_cast<int>(std::lround(std::cos(angle) * addition.radius)),
            addition.y + static_cast<int>(std::lround(std::sin(angle) * addition.radius))});
    }

    return points;
}

char contentModSpawnTier(const std::string &mod, const std::string &additionId, size_t index)
{
    // FNV-1a: the same on every platform, unlike the standard library's distributions.
    uint32_t hash = 2166136261u;

    for (const unsigned char character : mod + "/" + additionId + "/" + std::to_string(index))
    {
        hash = (hash ^ character) * 16777619u;
    }

    const uint32_t tenth = hash % 10;
    return tenth < 6 ? 'A' : (tenth < 9 ? 'B' : 'C');
}

std::string contentModMapAdditionHintContext(const std::string &mapFile, const std::string &additionId)
{
    return "map_addition:" + mapFile.substr(0, mapFile.find('.')) + "/" + additionId + ".hint";
}

std::vector<std::string> numberContentModMapAdditions(std::vector<ContentModMapAdditionSet> &sets)
{
    std::vector<std::string> problems;
    uint32_t nextEvent = ContentModMapEventFirst;
    uint32_t nextGroup = ContentModMapGroupFirst;

    for (ContentModMapAdditionSet &set : sets)
    {
        set.eventIds.assign(set.additions.size(), 0);
        set.groupIds.assign(set.additions.size(), 0);

        for (size_t index = 0; index < set.additions.size(); ++index)
        {
            const ContentModMapAddition &addition = set.additions[index];
            const std::string where = set.mod + " addition " + addition.id + " (line "
                + std::to_string(addition.line) + "): ";

            if (contentModMapAdditionNeedsEvent(addition))
            {
                if (nextEvent > ContentModMapEventLast)
                {
                    problems.push_back(where + "the mods add more entrances and kill credits to the map than the "
                        "game has event numbers for");
                }
                else
                {
                    set.eventIds[index] = static_cast<uint16_t>(nextEvent++);
                }
            }

            if (addition.onKilled)
            {
                if (nextGroup > ContentModMapGroupLast)
                {
                    problems.push_back(where + "the mods add more actors with on_killed to the map than the game "
                        "has groups for");
                }
                else
                {
                    set.groupIds[index] = nextGroup++;
                }
            }
        }
    }

    return problems;
}

std::string contentModLuaString(const std::string &text)
{
    std::string quoted = "\"";

    for (const unsigned char character : text)
    {
        if (character == '"' || character == '\\')
        {
            quoted += '\\';
            quoted += static_cast<char>(character);
        }
        else if (character < 0x20 || character == 0x7f)
        {
            // Three digits always: Lua reads up to three, so "\10" before a digit would take it too.
            const std::string digits = std::to_string(character);
            quoted += "\\" + std::string(3 - digits.size(), '0') + digits;
        }
        else
        {
            quoted += static_cast<char>(character);
        }
    }

    return quoted + "\"";
}

std::optional<std::vector<ContentModMapAddition>> parseContentModMapAdditions(
    const std::string &text, std::string &errorMessage)
{
    YAML::Node root;

    try
    {
        root = Engine::loadBoundedYaml(text);
    }
    catch (const YAML::Exception &exception)
    {
        errorMessage = "line " + std::to_string(exception.mark.line + 1) + ": " + exception.msg;
        return std::nullopt;
    }

    if (!root.IsSequence())
    {
        errorMessage = "the file is a list of additions";
        return std::nullopt;
    }

    if (root.size() > ContentModMapAdditionLimit)
    {
        errorMessage = "a mod makes at most " + std::to_string(ContentModMapAdditionLimit) + " additions to one map";
        return std::nullopt;
    }

    std::vector<ContentModMapAddition> additions;
    std::set<std::string> ids;

    for (const YAML::Node &node : root)
    {
        ContentModMapAddition addition;
        addition.line = node.Mark().line + 1;
        std::string problem;

        if (!node.IsMap()
            || !hasOnlyKeys(node, {"id", "add", "decoration", "monster", "at", "facing", "hint", "to", "on_killed",
                    "items", "level", "random_slots", "trapped", "item", "count", "radius", "sound", "inner_radius",
                    "volume", "loop", "wait", "day_only", "night_only"}, problem)
            || !readText(node, "id", addition.id, problem) || !readText(node, "add", addition.kind, problem)
            || !readText(node, "decoration", addition.decoration, problem)
            || !readText(node, "monster", addition.monster, problem)
            || !readText(node, "hint", addition.hint, problem)
            || !readPosition(node["at"], "at", addition.x, addition.y, addition.z, problem, &addition.hasZ)
            || !readFacing(node["facing"], "facing", addition.facingDegrees, problem))
        {
            errorMessage = at(node) + (problem.empty() ? "each addition is a map of id, add, what it adds and at"
                                                       : problem);
            return std::nullopt;
        }

        if (!isLocalKey(addition.id))
        {
            errorMessage = at(node) + "id is lower case letters, digits and underscores, from a letter";
            return std::nullopt;
        }

        if (!ids.insert(addition.id).second)
        {
            errorMessage = at(node) + "the id '" + addition.id + "' is used twice";
            return std::nullopt;
        }

        const std::string &kind = addition.kind;
        const bool isActor = kind == ContentModMapAdditionActor;
        const bool isSpawn = kind == ContentModMapAdditionSpawn;
        const bool isChest = kind == ContentModMapAdditionChest;
        const bool isItem = kind == ContentModMapAdditionItem;

        const bool isSound = kind == ContentModMapAdditionAmbientSound;

        if (kind != ContentModMapAdditionDecoration && kind != ContentModMapAdditionEntrance && !isActor && !isChest
            && !isItem && !isSpawn && !isSound)
        {
            errorMessage = at(node) + "add is decoration, entrance, actor, chest, item, spawn or ambient_sound";
            return std::nullopt;
        }

        // The keys only some kinds take.
        const std::vector<std::pair<std::string, std::string>> ownKeys = {{"items", ContentModMapAdditionChest},
            {"level", ContentModMapAdditionChest}, {"random_slots", ContentModMapAdditionChest},
            {"trapped", ContentModMapAdditionChest}, {"item", ContentModMapAdditionItem},
            {"count", ContentModMapAdditionSpawn}, {"sound", ContentModMapAdditionAmbientSound},
            {"inner_radius", ContentModMapAdditionAmbientSound}, {"volume", ContentModMapAdditionAmbientSound},
            {"loop", ContentModMapAdditionAmbientSound}, {"wait", ContentModMapAdditionAmbientSound},
            {"day_only", ContentModMapAdditionAmbientSound}, {"night_only", ContentModMapAdditionAmbientSound}};

        for (const auto &[key, owner] : ownKeys)
        {
            if (node[key] && kind != owner)
            {
                errorMessage = at(node) + key + " belongs to " + (owner == ContentModMapAdditionAmbientSound
                    ? std::string("an ") : std::string("a ")) + owner;
                return std::nullopt;
            }
        }

        if (node["radius"] && !isSpawn && !isSound)
        {
            errorMessage = at(node) + "radius belongs to a spawn or an ambient_sound";
            return std::nullopt;
        }

        if (isSound)
        {
            if (!readAmbientSound(node, addition, problem))
            {
                errorMessage = at(node) + problem;
                return std::nullopt;
            }

            additions.push_back(std::move(addition));
            continue;
        }

        const YAML::Node travelNode = node["to"];
        const YAML::Node killedNode = node["on_killed"];

        if (isActor || isSpawn)
        {
            if (addition.monster.empty() || !addition.decoration.empty() || travelNode || !addition.hint.empty())
            {
                errorMessage = at(node) + (isActor ? "an actor names its monster (monster_data.txt picture)"
                                                   : "a spawn names its monster (a picture or a family)")
                    + ", and no decoration, hint or to";
                return std::nullopt;
            }

            if (isSpawn)
            {
                uint32_t radius = ContentModSpawnDefaultRadius;

                if ((node["count"] && !readWholeNumber(node["count"], "count", 1, ContentModSpawnCountLimit,
                        addition.count, problem))
                    || (node["radius"] && !readWholeNumber(node["radius"], "radius", 0, ContentModSpawnRadiusLimit,
                        radius, problem)))
                {
                    errorMessage = at(node) + problem;
                    return std::nullopt;
                }

                addition.radius = static_cast<int>(radius);
            }

            if (killedNode)
            {
                ContentModKillAction action;

                if (!killedNode.IsMap() || !hasOnlyKeys(killedNode, {"set_qbits", "clear_qbits"}, problem)
                    || !readNumbers(killedNode["set_qbits"], "set_qbits", KillQBitMaximum, ContentModKillQBitLimit,
                        action.setQBits, problem)
                    || !readNumbers(killedNode["clear_qbits"], "clear_qbits", KillQBitMaximum,
                        ContentModKillQBitLimit, action.clearQBits, problem))
                {
                    errorMessage = at(node) + "on_killed: "
                        + (problem.empty() ? "is {set_qbits, clear_qbits}" : problem);
                    return std::nullopt;
                }

                if (action.setQBits.empty() && action.clearQBits.empty())
                {
                    errorMessage = at(node) + "on_killed: names the QBits to set or clear";
                    return std::nullopt;
                }

                addition.onKilled = std::move(action);
            }

            additions.push_back(std::move(addition));
            continue;
        }

        if (killedNode)
        {
            errorMessage = at(node) + "on_killed belongs to an actor or a spawn";
            return std::nullopt;
        }

        if (isItem)
        {
            uint32_t item = 0;

            if (!addition.decoration.empty() || !addition.monster.empty() || !addition.hint.empty() || travelNode
                || node["facing"])
            {
                errorMessage = at(node) + "an item names its item (items.txt number), and no decoration, monster, "
                    "hint, to or facing";
                return std::nullopt;
            }

            if (!readWholeNumber(node["item"], "item", 1, ItemMaximum, item, problem))
            {
                errorMessage = at(node) + problem + " (the items.txt number of what lies there)";
                return std::nullopt;
            }

            addition.items = {item};
            additions.push_back(std::move(addition));
            continue;
        }

        if (addition.decoration.empty() || !addition.monster.empty())
        {
            errorMessage = at(node) + "decoration names a decoration of the game by its internal name";
            return std::nullopt;
        }

        if (kind == ContentModMapAdditionDecoration)
        {
            if (travelNode || !addition.hint.empty())
            {
                errorMessage = at(node) + "a decoration has no hint and no to: make it an entrance";
                return std::nullopt;
            }

            additions.push_back(std::move(addition));
            continue;
        }

        if (addition.hint.size() > 128)
        {
            errorMessage = at(node) + "a hint has up to 128 characters";
            return std::nullopt;
        }

        if (isChest)
        {
            uint32_t level = 0;
            addition.hint = addition.hint.empty() ? "Chest" : addition.hint;

            if (travelNode)
            {
                errorMessage = at(node) + "a chest has no to: make it an entrance";
                return std::nullopt;
            }

            if (!readItemList(node["items"], addition.items, problem)
                || (node["level"] && !readWholeNumber(node["level"], "level", 1, ContentModChestLevelLimit, level,
                    problem))
                || (node["random_slots"] && !readWholeNumber(node["random_slots"], "random_slots", 1, 10,
                    addition.randomSlots, problem)))
            {
                errorMessage = at(node) + problem;
                return std::nullopt;
            }

            addition.treasureLevel = static_cast<int>(level);

            if (node["random_slots"] && level == 0)
            {
                errorMessage = at(node) + "random_slots needs a level: the treasure level its items roll at";
                return std::nullopt;
            }

            addition.randomSlots = level != 0 && addition.randomSlots == 0 ? 1 : addition.randomSlots;

            if (node["trapped"])
            {
                try
                {
                    addition.trapped = node["trapped"].as<bool>();
                }
                catch (const YAML::Exception &)
                {
                    errorMessage = at(node) + "trapped is true or false";
                    return std::nullopt;
                }
            }

            if (addition.items.empty() && level == 0)
            {
                errorMessage = at(node) + "a chest holds items, random items of a level, or both";
                return std::nullopt;
            }

            additions.push_back(std::move(addition));
            continue;
        }

        if (addition.hint.empty())
        {
            errorMessage = at(node) + "an entrance needs a hint of up to 128 characters";
            return std::nullopt;
        }

        if (travelNode && travelNode.IsMap() && travelNode["house"])
        {
            uint32_t house = 0;
            const std::string houseText = travelNode["house"].IsScalar() ? travelNode["house"].Scalar() : "";

            if (!hasOnlyKeys(travelNode, {"house"}, problem))
            {
                errorMessage = at(node) + "to: a house entrance names only its house: " + problem;
                return std::nullopt;
            }

            if (!houseText.empty() && houseText.size() <= 9 && std::all_of(houseText.begin(), houseText.end(),
                    [](unsigned char character) { return std::isdigit(character) != 0; }))
            {
                house = static_cast<uint32_t>(std::stoul(houseText));
            }

            if (house == 0 || house > HouseMaximum)
            {
                errorMessage = at(node) + "to.house is a house's number (house_data), from 1 to "
                    + std::to_string(HouseMaximum);
                return std::nullopt;
            }

            addition.house = house;
            additions.push_back(std::move(addition));
            continue;
        }

        ContentModMapTravel travel;

        if (!travelNode || !travelNode.IsMap() || !hasOnlyKeys(travelNode, {"map", "at", "facing"}, problem)
            || !readText(travelNode, "map", travel.map, problem)
            || !readPosition(travelNode["at"], "to.at", travel.x, travel.y, travel.z, problem)
            || !readFacing(travelNode["facing"], "to.facing", travel.facingDegrees, problem))
        {
            errorMessage = at(node) + (problem.empty() ? "an entrance needs to: {map, at, facing} or to: {house}"
                                                       : "to: " + problem);
            return std::nullopt;
        }

        travel.map = lowerAscii(travel.map);

        if (travel.map.size() < 5 || (!travel.map.ends_with(".odm") && !travel.map.ends_with(".blv"))
            || travel.map.find('/') != std::string::npos)
        {
            errorMessage = at(node) + "to.map is a map's file name, .odm or .blv";
            return std::nullopt;
        }

        // An outdoor map's terrain; an indoor destination's sector is checked against the map (bindContentModMaps).
        const int limit = ContentModOutdoorTerrainLimit;

        if (travel.map.ends_with(".odm") && (std::abs(travel.x) > limit || std::abs(travel.y) > limit))
        {
            errorMessage = at(node) + "to.at lies outside the terrain: an outdoor map's x and y are from -"
                + std::to_string(limit) + " to " + std::to_string(limit);
            return std::nullopt;
        }

        addition.travel = travel;
        additions.push_back(std::move(addition));
    }

    return additions;
}

std::string contentModMapAdditionsLua(const std::vector<ContentModMapAdditionSet> &sets, uint32_t firstChest)
{
    std::string text;
    uint32_t nextChest = firstChest;

    for (const ContentModMapAdditionSet &set : sets)
    {
        for (size_t index = 0; index < set.additions.size(); ++index)
        {
            const ContentModMapAddition &addition = set.additions[index];
            const uint16_t eventId = index < set.eventIds.size() ? set.eventIds[index] : 0;
            // Every chest takes the next of the map's chests, as the map load numbers them.
            const uint32_t chest = addition.kind == ContentModMapAdditionChest ? nextChest++ : 0;

            if (eventId == 0)
            {
                continue;
            }

            if (addition.onKilled)
            {
                const uint32_t group = index < set.groupIds.size() ? set.groupIds[index] : 0;

                if (group != 0)
                {
                    ContentModKillCredit credit = {set.mod, addition.id, eventId, group, *addition.onKilled};
                    credit.wholeGroup = addition.kind == ContentModMapAdditionSpawn;
                    text += killHookLua(credit);
                }

                continue;
            }

            std::string action;

            if (addition.travel)
            {
                const ContentModMapTravel &travel = *addition.travel;
                action = "evt.MoveToMap(" + std::to_string(travel.x) + ", " + std::to_string(travel.y) + ", "
                    + std::to_string(travel.z) + ", " + std::to_string(contentModYawUnits(travel.facingDegrees))
                    + ", 0, 0, 0, 0, " + luaString(travel.map) + ")";
            }
            else if (addition.house != 0)
            {
                action = "evt.EnterHouse(" + std::to_string(addition.house) + ")";
            }
            else if (addition.kind == ContentModMapAdditionChest)
            {
                action = "evt.OpenChest(" + std::to_string(chest) + ")";
            }
            else
            {
                continue;
            }

            // The hint in the interface language, from the mod's catalogue when it has one. The program's metadata
            // keeps the English; its owner and context (oymap mod pot's msgctxt) let the hover text translate when
            // shown, so a language switch reaches it too.
            const std::string event = std::to_string(eventId);
            const std::string context = luaString(contentModMapAdditionHintContext(set.map, addition.id));
            const std::string hint =
                "_ModText(" + luaString(set.mod) + ", " + context + ", " + luaString(addition.hint) + ")";
            text += "\n-- content mod " + set.mod + ": " + addition.id + "\n"
                + eventGuard(set.mod, event, addition.kind == ContentModMapAdditionChest ? "chests" : "entrances")
                + "RegisterEvent(" + event + ", " + hint + ", function()\n    " + action + "\nend, " + hint + ")\n"
                + "do\n    local meta = evt.meta.map\n    meta.owners = meta.owners or {}\n    meta.owners[" + event
                + "] = " + luaString(set.mod) + "\n    meta.textContexts = meta.textContexts or {}\n"
                "    meta.textContexts[" + event + "] = {title = " + context + ", hint = " + context + "}\nend\n";
        }
    }

    return text;
}

std::string contentModKillCreditsLua(const std::vector<ContentModKillCredit> &credits)
{
    std::string text;

    for (const ContentModKillCredit &credit : credits)
    {
        if (credit.eventId != 0 && credit.group != 0)
        {
            text += killHookLua(credit);
        }
    }

    return text;
}
}
