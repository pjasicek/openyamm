#include "game/content/ContentModMaw.h"

#include "game/content/ContentModManifest.h"
#include "game/rules/BossAffixes.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <array>
#include <cctype>
#include <cmath>
#include <cstdlib>
#include <exception>
#include <limits>
#include <regex>
#include <sstream>
#include <string_view>

namespace OpenYAMM::Game
{
namespace
{
std::string lowerCopy(std::string text)
{
    std::transform(text.begin(), text.end(), text.begin(),
        [](unsigned char character) { return char(std::tolower(character)); });
    return text;
}

std::string trimmedCopy(const std::string &text)
{
    const size_t begin = text.find_first_not_of(" \t\r\n");
    const size_t end = text.find_last_not_of(" \t\r\n");
    return begin == std::string::npos ? std::string() : text.substr(begin, end - begin + 1);
}

int integerOf(const std::string &text)
{
    const std::string trimmed = trimmedCopy(text);
    char *pEnd = nullptr;
    const long value = std::strtol(trimmed.c_str(), &pEnd, 10);
    return pEnd != trimmed.c_str() ? int(value) : 0;
}

bool isOneOf(const std::string &value, std::initializer_list<const char *> names)
{
    const std::string key = lowerCopy(value);
    return std::any_of(names.begin(), names.end(), [&key](const char *pName) { return key == lowerCopy(pName); });
}

bool isWeapon(const ContentModMawItem &item)
{
    return isOneOf(item.equipStat, {"Weapon", "Weapon2", "Weapon1or2", "Missile"});
}

bool isArmour(const ContentModMawItem &item)
{
    return isOneOf(item.equipStat, {"Armor", "Shield", "Helm", "Belt", "Cloak", "Gauntlets", "Boots"});
}

bool isJewellery(const ContentModMawItem &item)
{
    return isOneOf(item.equipStat, {"Ring", "Amulet"});
}

// "3d4": 3 dice of 4 sides; nullopt for anything else.
std::optional<std::pair<int, int>> diceOf(const std::string &text)
{
    const std::string key = lowerCopy(trimmedCopy(text));
    const size_t d = key.find('d');

    const auto digits = [](const std::string &text)
    {
        return !text.empty()
            && std::all_of(text.begin(), text.end(), [](unsigned char c) { return std::isdigit(c) != 0; });
    };

    if (d == std::string::npos || !digits(key.substr(0, d)) || !digits(key.substr(d + 1)))
    {
        return std::nullopt;
    }

    return std::pair<int, int>(std::atoi(key.substr(0, d).c_str()), std::atoi(key.substr(d + 1).c_str()));
}

double averageDamage(const ContentModMawItem &item)
{
    const std::optional<std::pair<int, int>> dice = diceOf(item.mod1);
    return (dice ? dice->first * (dice->second + 1) / 2.0 : 0.0) + integerOf(item.mod2);
}

int diceCount(const ContentModMawItem &item)
{
    const std::optional<std::pair<int, int>> dice = diceOf(item.mod1);
    return dice ? dice->first : 0;
}

int armourClass(const ContentModMawItem &item)
{
    return integerOf(item.mod1) + integerOf(item.mod2);
}

// mawEnchantSlotMultiplier's rule for an item of this slot.
double slotMultiplier(const ContentModMawItem &item, bool twoHanded)
{
    if (isOneOf(item.equipStat, {"Weapon", "Weapon2", "Weapon1or2"}))
    {
        return twoHanded ? 2 : 1;
    }

    if (isOneOf(item.equipStat, {"Missile", "Helm", "Gauntlets", "Boots"}))
    {
        return 1.25;
    }

    return isOneOf(item.equipStat, {"Armor"}) ? 1.5 : isOneOf(item.equipStat, {"Ring"}) ? 0.75 : 1;
}

double rounded(double value)
{
    return std::round(value * 100) / 100;
}

std::string numberText(double value)
{
    std::ostringstream text;
    text << value;
    return text.str();
}

std::string bandText(const std::array<double, 3> &band)
{
    return numberText(band[0]) + "/" + numberText(band[1]) + "/" + numberText(band[2]);
}
}

ContentModMawItem contentModMawItemFromRow(const std::vector<std::string> &row)
{
    const auto cell = [&row](size_t column) { return column < row.size() ? trimmedCopy(row[column]) : std::string(); };
    ContentModMawItem item;
    item.itemId = uint32_t(std::max(0, integerOf(cell(0))));
    item.name = cell(2);
    item.value = integerOf(cell(3));
    item.equipStat = cell(4);
    item.skillGroup = cell(5);
    item.mod1 = cell(6);
    item.mod2 = cell(7);
    item.artifact = lowerCopy(cell(8)) == "artifact";
    item.relic = lowerCopy(cell(8)) == "relic";
    return item;
}

std::vector<ContentModMawBonus> contentModMawBonusesFromEffectRow(const std::vector<std::string> &row)
{
    const auto cell = [&row](size_t column) { return column < row.size() ? trimmedCopy(row[column]) : std::string(); };
    static const std::array<std::pair<size_t, const char *>, 10> Stats = {{{2, "Might"}, {3, "Intellect"},
        {4, "Personality"}, {5, "Endurance"}, {6, "Speed"}, {7, "Accuracy"}, {8, "Luck"}, {9, "HP"}, {10, "SP"},
        {11, "ArmorClass"}}};
    static const std::array<std::pair<size_t, const char *>, 7> Resistances = {{{17, "FireResistance"},
        {18, "AirResistance"}, {19, "WaterResistance"}, {20, "EarthResistance"}, {21, "MindResistance"},
        {22, "BodyResistance"}, {23, "SpiritResistance"}}};
    constexpr size_t AllResistancesColumn = 16;
    constexpr size_t SkillsColumn = 24;
    std::vector<ContentModMawBonus> bonuses;

    for (const auto &[column, pName] : Stats)
    {
        if (const int amount = integerOf(cell(column)); amount != 0)
        {
            bonuses.push_back({pName, amount, false});
        }
    }

    const int all = integerOf(cell(AllResistancesColumn));

    for (const auto &[column, pName] : Resistances)
    {
        const bool spirit = std::string(pName) == "SpiritResistance";

        if (const int amount = integerOf(cell(column)) + (spirit ? 0 : all); amount != 0)
        {
            bonuses.push_back({pName, amount, false});
        }
    }

    std::istringstream skills(cell(SkillsColumn));

    for (std::string entry; std::getline(skills, entry, '|');)
    {
        const size_t colon = entry.find(':');

        if (colon != std::string::npos && integerOf(entry.substr(colon + 1)) != 0)
        {
            bonuses.push_back({trimmedCopy(entry.substr(0, colon)), integerOf(entry.substr(colon + 1)), true});
        }
    }

    return bonuses;
}

std::optional<uint32_t> contentModMawBorrowedItem(const ContentModMawItem &item,
    const std::vector<ContentModMawItem> &bases)
{
    const bool weapon = isWeapon(item);
    const bool armour = isArmour(item);
    const bool jewellery = isJewellery(item);

    if (!weapon && !armour && !jewellery)
    {
        return std::nullopt;
    }

    // Distance, then the tie breaker; the lower id after both.
    const auto distance = [&](const ContentModMawItem &peer)
    {
        if (weapon)
        {
            return std::pair<double, double>(std::abs(averageDamage(peer) - averageDamage(item)),
                std::abs(diceCount(peer) - diceCount(item)));
        }

        if (armour)
        {
            return std::pair<double, double>(std::abs(armourClass(peer) - armourClass(item)),
                std::abs(peer.value - item.value));
        }

        return std::pair<double, double>(std::abs(peer.value - item.value), 0);
    };
    const auto nearest = [&](const auto &accepts) -> std::optional<uint32_t>
    {
        std::optional<uint32_t> best;
        std::pair<double, double> bestDistance;

        for (const ContentModMawItem &peer : bases)
        {
            if (!accepts(peer))
            {
                continue;
            }

            const std::pair<double, double> peerDistance = distance(peer);

            if (!best || peerDistance < bestDistance || (peerDistance == bestDistance && peer.itemId < *best))
            {
                best = peer.itemId;
                bestDistance = peerDistance;
            }
        }

        return best;
    };
    const auto sameSlot = [&](const ContentModMawItem &peer)
    {
        return lowerCopy(peer.equipStat) == lowerCopy(item.equipStat)
            && (jewellery || lowerCopy(peer.skillGroup) == lowerCopy(item.skillGroup));
    };

    if (const std::optional<uint32_t> peer = nearest(sameSlot))
    {
        return peer;
    }

    // A weapon of its skill in another slot (a one-or-two-handed sword takes the swords' bases).
    return weapon ? nearest([&](const ContentModMawItem &peer)
                        { return isWeapon(peer) && lowerCopy(peer.skillGroup) == lowerCopy(item.skillGroup); })
                  : std::nullopt;
}

ContentModMawItemDerivation deriveContentModMawItem(const ContentModMawItem &item,
    const std::vector<ContentModMawBonus> &bonuses, const std::vector<ContentModMawItem> &bases)
{
    ContentModMawItemDerivation derivation;
    const std::string kind = item.relic ? "relic" : "artifact";

    if (!item.artifact && !item.relic)
    {
        if (const std::optional<uint32_t> peer = contentModMawBorrowedItem(item, bases))
        {
            derivation.origin = ContentModMawItemOrigin::Borrowed;
            derivation.borrowedItemId = *peer;
        }

        return derivation;
    }

    if (!isWeapon(item) && !isArmour(item) && !isJewellery(item))
    {
        return derivation;
    }

    derivation.origin = ContentModMawItemOrigin::DerivedArtifact;
    MawArtifact &artifact = derivation.artifact;
    artifact.itemId = item.itemId;
    artifact.dropWeight = 0;

    if (isWeapon(item))
    {
        artifact.base = MawArtifact::Base::Weapon;
        artifact.twoHanded = isOneOf(item.equipStat, {"Weapon2"});
        artifact.diceCount = std::max(1, diceCount(item));
        artifact.rung = 6;

        if (!diceOf(item.mod1))
        {
            derivation.problem = "item " + std::to_string(item.itemId) + ": a weapon " + kind + " needs its damage "
                "dice in mod1 (as 3d4) for MAW, or an entry in the mod's rulesets/maw/items.yml";
        }
    }
    else
    {
        const int armour = std::max(0, armourClass(item));
        artifact.base = isArmour(item) && armour > 0 ? MawArtifact::Base::Armor : MawArtifact::Base::Flat;
        artifact.printedArmorClass = armour;
        artifact.referenceArmorClass = artifact.base == MawArtifact::Base::Armor ? armour : 0;
    }

    artifact.slotMultiplier = slotMultiplier(item, artifact.twoHanded);
    double positive = 0;

    for (const ContentModMawBonus &bonus : bonuses)
    {
        if (bonus.name == "SpiritResistance")
        {
            derivation.problem = "item " + std::to_string(item.itemId) + ": MAW's artifacts have no Spirit "
                "resistance; drop the bonus or give the " + kind + " an entry in the mod's rulesets/maw/items.yml";
        }

        positive += bonus.amount > 0 ? bonus.amount * (bonus.skill ? ContentModMawSkillPointWeight : 1.0) : 0.0;
    }

    if (positive <= 0 && !bonuses.empty() && derivation.problem.empty())
    {
        derivation.problem = "item " + std::to_string(item.itemId) + ": the " + kind + " has only drawbacks, which "
            "MAW scales against its bonuses; give it an entry in the mod's rulesets/maw/items.yml";
    }

    for (const ContentModMawBonus &bonus : bonuses)
    {
        if (positive <= 0 || bonus.name == "SpiritResistance")
        {
            continue;
        }

        const double weight = bonus.amount * (bonus.skill ? ContentModMawSkillPointWeight : 1.0);
        const double coefficient = rounded(ContentModMawArtifactBudget * weight / positive);
        (bonus.skill ? artifact.skills : artifact.stats).emplace_back(bonus.name, coefficient);
    }

    return derivation;
}

std::optional<std::vector<uint32_t>> contentModMawItemFileIds(const std::string &text, std::string &errorMessage)
{
    std::vector<uint32_t> ids;

    try
    {
        const YAML::Node root = YAML::Load(text);

        if (!root.IsMap())
        {
            errorMessage = "must be a map of bases and artifacts";
            return std::nullopt;
        }

        for (const auto &entry : root)
        {
            const std::string key = entry.first.as<std::string>();

            if (key != "bases" && key != "artifacts")
            {
                errorMessage = "'" + key + "' is not for a mod: only bases and artifacts";
                return std::nullopt;
            }

            for (const auto &item : entry.second)
            {
                ids.push_back(item.first.as<uint32_t>());
            }
        }
    }
    catch (const std::exception &exception)
    {
        errorMessage = exception.what();
        return std::nullopt;
    }

    return ids;
}

std::vector<std::string> contentModMawItemProblems(const std::string &path, const std::string &text,
    const std::set<uint32_t> &ownItems, std::vector<uint32_t> &ids)
{
    std::string error;
    const std::optional<std::vector<uint32_t>> read = contentModMawItemFileIds(text, error);

    if (!read)
    {
        return {path + ": " + error};
    }

    ids = *read;
    std::vector<std::string> problems;

    for (const uint32_t id : ids)
    {
        if (!ownItems.contains(id))
        {
            problems.push_back(path + ": item " + std::to_string(id) + " is not one the mod adds: a mod gives MAW "
                "data to its own items only");
        }
    }

    return problems;
}

std::vector<std::string> contentModMawBalanceProblems(const ContentModManifest &mod, const std::string &path,
    const std::string &text, const std::set<uint32_t> &ownMonsters, std::vector<std::string> &maps)
{
    std::vector<std::string> problems;
    const auto ownMonster = [&ownMonsters](int64_t id)
    {
        return id > 0 && id <= int64_t(UINT32_MAX) && ownMonsters.contains(uint32_t(id));
    };

    // What MawMapLevels::loadWorldBalance reads of a map.
    static constexpr std::array<std::string_view, 13> MapKeys = {"band", "madness_level", "natives", "story_bands",
        "story_empty", "completion_exclude", "density", "ranged_free", "horizontal_starter", "madness_start",
        "madness_traps", "excluded_affixes", "reset_unasked"};

    try
    {
        const YAML::Node root = YAML::Load(text);

        if (!root.IsMap())
        {
            return {path + ": must be a map (a world's balance.yml format)"};
        }

        for (const auto &entry : root)
        {
            const std::string key = entry.first.as<std::string>();

            if (key == "maps")
            {
                for (const auto &map : entry.second)
                {
                    const std::string file = lowerCopy(map.first.as<std::string>());
                    const bool own = std::any_of(mod.maps.begin(), mod.maps.end(),
                        [&file](const ContentModMapEntry &candidate)
                        { return candidate.kind == ContentModMapKindNew && candidate.file == file; });
                    maps.push_back(file);

                    if (!own)
                    {
                        problems.push_back(path + ": map " + file + " is not a new map of the mod: a mod levels its "
                            "own maps only");
                    }

                    if (const YAML::Node excluded = map.second["excluded_affixes"])
                    {
                        std::vector<MawBossAffix> affixes;

                        if (const std::string problem = readExcludedBossAffixes(excluded, affixes); !problem.empty())
                        {
                            problems.push_back(path + ": map " + file + ": " + problem);
                        }

                        // v3.29 passes over the key: the affix would come back there without a word.
                        if (mod.apiMajor == 1 && mod.apiMinor < 2)
                        {
                            problems.push_back(path + ": map " + file + ": excluded_affixes needs content API 1.2 or "
                                "later; the mod declares 1." + std::to_string(mod.apiMinor));
                        }
                    }

                    for (const auto &field : map.second)
                    {
                        const std::string name = field.first.as<std::string>();

                        if (std::find(MapKeys.begin(), MapKeys.end(), name) == MapKeys.end())
                        {
                            problems.push_back(path + ": map " + file + ": '" + name + "' is no key of a map "
                                "(docs/modding/RULESETS_MAW.md)");
                        }
                    }
                }
            }
            else if (key == "bosses" || key == "madness_map_level_exclusions")
            {
                const auto checkMonster = [&](int64_t id)
                {
                    if (!ownMonster(id))
                    {
                        problems.push_back(path + ": " + key + " names monster " + std::to_string(id) + ", which is "
                            "not one the mod adds (monster_stats)");
                    }
                };

                for (const auto &row : entry.second)
                {
                    checkMonster(entry.second.IsMap() ? row.first.as<int64_t>() : row.as<int64_t>());
                }
            }
            else if (key != "version" && key != "changelog")
            {
                problems.push_back(path + ": '" + key + "' is not for a mod (it changes MAW's own maps or every "
                    "map): maps, bosses and madness_map_level_exclusions only");
            }
        }
    }
    catch (const std::exception &exception)
    {
        problems.push_back(path + ": " + exception.what());
    }

    return problems;
}

std::vector<std::string> contentModScriptMapMoves(const std::string &script)
{
    static const std::regex Move(R"re(MoveToMap\s*\([^)]*["']([^"']+\.(?:odm|blv))["']\s*\))re",
        std::regex::icase);
    std::vector<std::string> maps;

    for (std::sregex_iterator match(script.begin(), script.end(), Move), end; match != end; ++match)
    {
        const std::string file = lowerCopy((*match)[1].str());

        if (std::find(maps.begin(), maps.end(), file) == maps.end())
        {
            maps.push_back(file);
        }
    }

    return maps;
}

std::vector<ContentModMawMapDerivation> deriveContentModMawMaps(const std::vector<std::string> &maps,
    const std::function<std::optional<ContentModMawMapLevel>(const std::string &)> &listed,
    const std::vector<ContentModMawArrival> &arrivals, const std::string &starterMap)
{
    const auto sum = [](const ContentModMawMapLevel &level) { return level.band[0] + level.band[1] + level.band[2]; };
    std::set<std::string> visiting;

    // The lowest level of the maps leading to `map`, and the map it comes from.
    const std::function<std::optional<std::pair<ContentModMawMapLevel, std::string>>(const std::string &)> resolve =
        [&](const std::string &map) -> std::optional<std::pair<ContentModMawMapLevel, std::string>>
    {
        std::optional<std::pair<ContentModMawMapLevel, std::string>> best;
        visiting.insert(map);

        for (const ContentModMawArrival &arrival : arrivals)
        {
            const std::string from = lowerCopy(arrival.from);

            if (lowerCopy(arrival.to) != map || visiting.contains(from))
            {
                continue;
            }

            std::optional<ContentModMawMapLevel> level = listed(from);

            if (!level && std::find(maps.begin(), maps.end(), from) != maps.end())
            {
                if (const auto through = resolve(from))
                {
                    level = through->first;
                }
            }

            if (level && (!best || sum(*level) < sum(best->first) || (sum(*level) == sum(best->first)
                && from < best->second)))
            {
                best = std::pair(*level, from);
            }
        }

        visiting.erase(map);
        return best;
    };

    std::vector<ContentModMawMapDerivation> derived;

    for (const std::string &map : maps)
    {
        ContentModMawMapDerivation derivation;
        derivation.map = lowerCopy(map);

        if (const auto reached = resolve(derivation.map))
        {
            derivation.level = reached->first;
            derivation.from = reached->second;
        }
        else
        {
            derivation.starterMap = lowerCopy(starterMap);
            derivation.level = listed(derivation.starterMap).value_or(ContentModMawMapLevel{});
        }

        derived.push_back(derivation);
    }

    return derived;
}

std::string contentModMawItemText(const ContentModMawItemDerivation &derivation, const std::string &borrowedName)
{
    if (!derivation.problem.empty())
    {
        return "MAW: refused: " + derivation.problem;
    }

    switch (derivation.origin)
    {
        case ContentModMawItemOrigin::Explicit:
            return "MAW: explicit";
        case ContentModMawItemOrigin::Borrowed:
            return "MAW: derived from " + std::to_string(derivation.borrowedItemId)
                + (borrowedName.empty() ? std::string() : " (" + borrowedName + ")");
        case ContentModMawItemOrigin::DerivedArtifact:
        {
            const MawArtifact &artifact = derivation.artifact;
            std::string text = "MAW: derived artifact, ";
            text += artifact.base == MawArtifact::Base::Weapon ? "weapon of " + std::to_string(artifact.diceCount)
                    + " dice" + (artifact.twoHanded ? ", two-handed" : "")
                : artifact.base == MawArtifact::Base::Armor ? "armour " + std::to_string(artifact.printedArmorClass)
                                                             : std::string("flat");
            std::string budget;

            for (const auto &[name, coefficient] : artifact.stats)
            {
                budget += (budget.empty() ? "" : ", ") + name + " " + numberText(coefficient);
            }

            for (const auto &[name, coefficient] : artifact.skills)
            {
                budget += (budget.empty() ? "" : ", ") + name + " " + numberText(coefficient);
            }

            return text + (budget.empty() ? std::string() : "; budget " + budget);
        }
        case ContentModMawItemOrigin::None:
            break;
    }

    return "MAW: plays its Standard row";
}

std::string contentModMawMapText(const ContentModMawMapDerivation &derivation)
{
    const std::string band = bandText(derivation.level.band)
        + (derivation.level.madnessLevel > 0 ? ", madness " + std::to_string(derivation.level.madnessLevel) : "");

    if (!derivation.from.empty())
    {
        return "MAW: derived from " + derivation.from + " (" + band + ")";
    }

    return "MAW: the start map's band, " + derivation.starterMap + " (" + band + "): nothing leads to it";
}
}
