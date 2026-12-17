#include "game/party/SkillData.h"

#include "engine/Localization.h"

#include <algorithm>
#include <array>
#include <cctype>
#include <string_view>
#include <unordered_map>

namespace OpenYAMM::Game
{
namespace
{
std::string trimCopy(const std::string &value)
{
    size_t start = 0;

    while (start < value.size() && std::isspace(static_cast<unsigned char>(value[start])))
    {
        ++start;
    }

    size_t end = value.size();

    while (end > start && std::isspace(static_cast<unsigned char>(value[end - 1])))
    {
        --end;
    }

    return value.substr(start, end - start);
}

std::string canonicalLookupKey(const std::string &value)
{
    const std::string trimmed = trimCopy(value);
    std::string result;

    for (unsigned char character : trimmed)
    {
        if (std::isalnum(character))
        {
            result.push_back(static_cast<char>(std::tolower(character)));
        }
    }

    return result;
}

// Skill ids are positions in this list. The 40 classic skills keep their MMerge ids (teacher topics name skills by
// id); the technology skills are appended from FirstTechnologySkillId and never renumber the classic ones, and the
// ruleset skills follow from FirstRulesetSkillId.
const std::array<std::string, 57> CanonicalSkillNames = {
    "Staff",
    "Sword",
    "Dagger",
    "Axe",
    "Spear",
    "Bow",
    "Mace",
    "Blaster",
    "Shield",
    "LeatherArmor",
    "ChainArmor",
    "PlateArmor",
    "FireMagic",
    "AirMagic",
    "WaterMagic",
    "EarthMagic",
    "SpiritMagic",
    "MindMagic",
    "BodyMagic",
    "LightMagic",
    "DarkMagic",
    "DarkElfAbility",
    "VampireAbility",
    "DragonAbility",
    "IdentifyItem",
    "Merchant",
    "RepairItem",
    "Bodybuilding",
    "Meditation",
    "Perception",
    "Regeneration",
    "DisarmTraps",
    "Dodging",
    "Unarmed",
    "IdentifyMonster",
    "Armsmaster",
    "Stealing",
    "Alchemy",
    "Learning",
    "Throwing",
    "EnergyGuns",
    "EnergyBlades",
    "ShieldTech",
    "Hacking",
    "Cover",
    "ManaShield",
    "Enlightenment",
    "Retaliation",
    "Implants",
    "ArcaneMagic",
    "Summoning",
    "Fury",
    "Runes",
    "Hellfire",
    "Void",
    "Brood",
    "Dominion",
};

const std::vector<std::string> WeaponSheetSkillNames = {
    "Axe", "Bow", "Throwing", "Dagger", "Mace", "Spear", "Staff", "Sword", "Unarmed", "Blaster",
};

// The racial abilities are cast like spells and follow the schools, as in MM8; the class ability pages (Fury, Runes)
// follow them.
const std::vector<std::string> MagicSheetSkillNames = {
    "FireMagic", "AirMagic", "WaterMagic", "EarthMagic", "SpiritMagic", "MindMagic", "BodyMagic", "LightMagic",
    "DarkMagic", "ArcaneMagic", "Summoning", "DarkElfAbility", "VampireAbility", "DragonAbility", "Fury", "Runes",
    "Hellfire", "Void", "Brood", "Dominion",
};

// A ruleset's Cover, Retaliation and Mana Shield follow the armour skills, as in MAW (zzMAW-Skills.lua:2185-2214).
const std::vector<std::string> ArmorSheetSkillNames = {
    "LeatherArmor", "ChainArmor", "PlateArmor", "Shield", "Dodging", "Cover", "Retaliation", "ManaShield",
};

const std::vector<std::string> MiscSheetSkillNames = {
    "Alchemy", "Armsmaster", "Bodybuilding", "IdentifyItem", "IdentifyMonster", "Learning", "DisarmTraps",
    "Meditation", "Merchant", "Perception", "RepairItem", "Stealing",
};

// The Misc group while a world provides implants (implantsAvailable).
const std::vector<std::string> MiscSheetSkillNamesWithImplants = {
    "Alchemy", "Armsmaster", "Bodybuilding", "IdentifyItem", "IdentifyMonster", "Learning", "DisarmTraps",
    "Meditation", "Merchant", "Perception", "RepairItem", "Stealing", "Implants",
};

const std::vector<std::string> TechnologySheetSkillNames = {
    "EnergyGuns", "EnergyBlades", "ShieldTech", "Hacking",
};

// Names of MMerge's scripts and tables for classes whose canonical name differs (compared as canonicalLookupKey).
const std::unordered_map<std::string, std::string> ClassAliases = {
    {"cleric2", "Priest"},
    {"priestoflight", "PriestLight"},
    {"priestofthelight", "PriestLight"},
    {"priestofdark", "PriestDark"},
    {"priestofthedark", "PriestDark"},
    {"darkelf2", "Patriarch"},
    {"dragon2", "GreatWyrm"},
    {"knight2", "Champion"},
    {"minotaur2", "MinotaurLord"},
    {"troll2", "WarTroll"},
    {"vampire2", "Nosferatu"},
    {"necromancer2", "Lich"},
};

const std::unordered_map<std::string, std::string> SkillAliases = {
    {"thrown", "Throwing"},
    {"throwingweapon", "Throwing"},
    {"throwingweapons", "Throwing"},
    {"leather", "LeatherArmor"},
    {"chain", "ChainArmor"},
    {"plate", "PlateArmor"},
    {"fire", "FireMagic"},
    {"air", "AirMagic"},
    {"water", "WaterMagic"},
    {"earth", "EarthMagic"},
    {"spirit", "SpiritMagic"},
    {"mind", "MindMagic"},
    {"body", "BodyMagic"},
    {"light", "LightMagic"},
    {"dark", "DarkMagic"},
    {"darkelf", "DarkElfAbility"},
    {"vampire", "VampireAbility"},
    {"dragon", "DragonAbility"},
    {"iditem", "IdentifyItem"},
    {"identifyitem", "IdentifyItem"},
    {"repair", "RepairItem"},
    {"repairitem", "RepairItem"},
    {"bbuilding", "Bodybuilding"},
    {"bodybuilding", "Bodybuilding"},
    {"meditate", "Meditation"},
    {"meditation", "Meditation"},
    {"disarm", "DisarmTraps"},
    {"disarmtrap", "DisarmTraps"},
    {"disarmtraps", "DisarmTraps"},
    {"identmon", "IdentifyMonster"},
    {"identifymonster", "IdentifyMonster"},
    {"lightmagic", "LightMagic"},
    {"darkmagic", "DarkMagic"},
    {"arcane", "ArcaneMagic"},
    {"summoningmagic", "Summoning"},
    {"cybernetics", "Implants"},
    {"hellfiremagic", "Hellfire"},
    {"voidmagic", "Void"},
    {"broodmagic", "Brood"},
    {"dominionmagic", "Dominion"},
};

const std::unordered_map<std::string, std::string_view> DisplaySkillNames = {
    {"Throwing", Engine::trNoop("Throwing Weapons")},
    {"LeatherArmor", Engine::trNoop("Leather Armor")},
    {"ChainArmor", Engine::trNoop("Chain Armor")},
    {"PlateArmor", Engine::trNoop("Plate Armor")},
    {"FireMagic", Engine::trNoop("Fire Magic")},
    {"AirMagic", Engine::trNoop("Air Magic")},
    {"WaterMagic", Engine::trNoop("Water Magic")},
    {"EarthMagic", Engine::trNoop("Earth Magic")},
    {"SpiritMagic", Engine::trNoop("Spirit Magic")},
    {"MindMagic", Engine::trNoop("Mind Magic")},
    {"BodyMagic", Engine::trNoop("Body Magic")},
    {"LightMagic", Engine::trNoop("Light Magic")},
    {"DarkMagic", Engine::trNoop("Dark Magic")},
    {"ArcaneMagic", Engine::trNoop("Arcane Magic")},
    {"DarkElfAbility", Engine::trNoop("Dark Elf Ability")},
    {"VampireAbility", Engine::trNoop("Vampire Ability")},
    {"DragonAbility", Engine::trNoop("Dragon Ability")},
    {"IdentifyItem", Engine::trNoop("Identify Item")},
    {"RepairItem", Engine::trNoop("Repair Item")},
    {"Bodybuilding", Engine::trNoop("Body Building")},
    {"IdentifyMonster", Engine::trNoop("Identify Monster")},
    {"DisarmTraps", Engine::trNoop("Disarm Traps")},
    {"EnergyGuns", Engine::trNoop("Energy Guns")},
    {"EnergyBlades", Engine::trNoop("Energy Blades")},
    {"ShieldTech", Engine::trNoop("Shield Tech")},
    {"ManaShield", Engine::trNoop("Mana Shield")},
    // Shown under their own names; listed so that the extractor finds them (no table names them).
    {"Enlightenment", Engine::trNoop("Enlightenment")},
    {"Retaliation", Engine::trNoop("Retaliation")},
    {"Implants", Engine::trNoop("Implants")},
    {"Summoning", Engine::trNoop("Summoning")},
    {"Fury", Engine::trNoop("Fury")},
    {"Runes", Engine::trNoop("Runes")},
    {"Hellfire", Engine::trNoop("Hellfire")},
    {"Void", Engine::trNoop("Void")},
    {"Brood", Engine::trNoop("Brood")},
    {"Dominion", Engine::trNoop("Dominion")},
};

std::map<std::string, std::string> RulesetDisplaySkillNames;

// Set once per data load (GameDataLoader): a mounted world provides the implants table.
bool ImplantsAvailable = false;

// The class registry (registerClasses): the records by id, and every spelling's lookup key (canonicalLookupKey of
// the canonical and the English name) to the canonical name.
std::map<uint32_t, ClassRecord> RegisteredClasses;
std::unordered_map<std::string, std::string> RegisteredClassLookup;
std::unordered_map<std::string, uint32_t> RegisteredClassIds;
// The layer kinds that follow another kind's promotion quests (registerClassPromotionLines).
std::map<uint32_t, uint32_t> RegisteredPromotionLines;

std::unordered_map<std::string, std::string> buildCanonicalSkillLookup()
{
    std::unordered_map<std::string, std::string> lookup = SkillAliases;

    for (const std::string &candidate : CanonicalSkillNames)
    {
        lookup.try_emplace(canonicalLookupKey(candidate), candidate);
    }

    return lookup;
}

const std::unordered_map<std::string, std::string> CanonicalSkillLookup = buildCanonicalSkillLookup();
}

void registerClasses(const std::vector<ClassRecord> &classes)
{
    for (const ClassRecord &record : classes)
    {
        RegisteredClasses[record.id] = record;
    }

    RegisteredClassLookup.clear();
    RegisteredClassIds.clear();

    for (const auto &[id, record] : RegisteredClasses)
    {
        RegisteredClassLookup[canonicalLookupKey(record.name)] = record.name;
        RegisteredClassLookup.try_emplace(canonicalLookupKey(record.displayName), record.name);
        RegisteredClassIds.try_emplace(record.name, id);
    }
}

const ClassRecord *registeredClass(const std::string &className)
{
    const std::unordered_map<std::string, uint32_t>::const_iterator id =
        RegisteredClassIds.find(canonicalClassName(className));
    return id != RegisteredClassIds.end() ? &RegisteredClasses.at(id->second) : nullptr;
}

std::string classNameFromClassExtraName(const std::string &englishName)
{
    const std::unordered_map<std::string, std::string>::const_iterator alias =
        ClassAliases.find(canonicalLookupKey(englishName));

    if (alias != ClassAliases.end())
    {
        return alias->second;
    }

    std::string name;
    bool wordStart = true;

    for (const unsigned char character : trimCopy(englishName))
    {
        if (std::isspace(character) != 0)
        {
            wordStart = true;
            continue;
        }

        name.push_back(wordStart ? char(std::toupper(character)) : char(character));
        wordStart = false;
    }

    return name;
}

std::string canonicalClassName(const std::string &name)
{
    const std::string lookupKey = canonicalLookupKey(name);

    if (lookupKey.empty())
    {
        return {};
    }

    if (const auto alias = ClassAliases.find(lookupKey); alias != ClassAliases.end())
    {
        return alias->second;
    }

    if (const auto registered = RegisteredClassLookup.find(lookupKey); registered != RegisteredClassLookup.end())
    {
        return registered->second;
    }

    return trimCopy(name);
}

std::string canonicalSkillName(const std::string &name)
{
    const std::string lookupKey = canonicalLookupKey(name);

    if (lookupKey.empty())
    {
        return {};
    }

    const std::unordered_map<std::string, std::string>::const_iterator lookupIt = CanonicalSkillLookup.find(lookupKey);

    if (lookupIt != CanonicalSkillLookup.end())
    {
        return lookupIt->second;
    }

    return trimCopy(name);
}

std::string displayClassName(const std::string &className)
{
    const ClassRecord *pRecord = registeredClass(className);
    return pRecord != nullptr ? pRecord->displayName : canonicalClassName(className);
}

std::string displaySkillName(const std::string &skillName)
{
    const std::string canonicalName = canonicalSkillName(skillName);
    const std::map<std::string, std::string>::const_iterator rulesetIt = RulesetDisplaySkillNames.find(canonicalName);

    if (rulesetIt != RulesetDisplaySkillNames.end())
    {
        return rulesetIt->second;
    }
    const std::unordered_map<std::string, std::string_view>::const_iterator displayIt =
        DisplaySkillNames.find(canonicalName);

    if (displayIt != DisplaySkillNames.end())
    {
        return std::string(displayIt->second);
    }

    return canonicalName;
}

void setSkillDisplayNameOverrides(const std::map<std::string, std::string> &displayNames)
{
    RulesetDisplaySkillNames = displayNames;
}

std::string masteryDisplayName(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Normal:
            return std::string(Engine::trNoop("Normal"));
        case SkillMastery::Expert:
            return std::string(Engine::trNoop("Expert"));
        case SkillMastery::Master:
            return std::string(Engine::trNoop("Master"));
        case SkillMastery::Grandmaster:
            return std::string(Engine::trNoop("Grandmaster"));
        default:
            return std::string(Engine::trNoop("None"));
    }
}

std::vector<std::string> allCanonicalSkillNames()
{
    return {CanonicalSkillNames.begin(), CanonicalSkillNames.end()};
}

std::optional<std::string> skillNameForSkillId(uint32_t skillId)
{
    if (skillId >= CanonicalSkillNames.size())
    {
        return std::nullopt;
    }

    return CanonicalSkillNames[skillId];
}

std::optional<uint32_t> skillIdForSkillName(const std::string &skillName)
{
    const std::string canonicalName = canonicalSkillName(skillName);
    const auto skillIt = std::find(CanonicalSkillNames.begin(), CanonicalSkillNames.end(), canonicalName);

    if (skillIt == CanonicalSkillNames.end())
    {
        return std::nullopt;
    }

    return static_cast<uint32_t>(skillIt - CanonicalSkillNames.begin());
}

bool isTechnologySkill(const std::string &skillName)
{
    const std::optional<uint32_t> skillId = skillIdForSkillName(skillName);
    return skillId && *skillId >= FirstTechnologySkillId && *skillId < FirstRulesetSkillId;
}

bool isRulesetSkill(const std::string &skillName)
{
    const std::optional<uint32_t> skillId = skillIdForSkillName(skillName);
    return skillId && *skillId >= FirstRulesetSkillId && *skillId < ImplantsSkillId;
}

void setImplantsAvailable(bool available)
{
    ImplantsAvailable = available;
}

bool implantsAvailable()
{
    return ImplantsAvailable;
}

bool skillAvailable(const std::string &skillName)
{
    return ImplantsAvailable || canonicalSkillName(skillName) != "Implants";
}

bool isTaughtOnlySkill(const std::string &skillName)
{
    return isTechnologySkill(skillName) || canonicalSkillName(skillName) == "Implants";
}

const std::vector<std::string> &skillSheetGroupSkillNames(SkillSheetGroup group)
{
    switch (group)
    {
        case SkillSheetGroup::Weapons:
            return WeaponSheetSkillNames;
        case SkillSheetGroup::Magic:
            return MagicSheetSkillNames;
        case SkillSheetGroup::Armor:
            return ArmorSheetSkillNames;
        case SkillSheetGroup::Misc:
            return ImplantsAvailable ? MiscSheetSkillNamesWithImplants : MiscSheetSkillNames;
        case SkillSheetGroup::Technology:
            return TechnologySheetSkillNames;
    }

    return MiscSheetSkillNames;
}

std::vector<std::string> promotionClassNames(const std::string &className)
{
    const ClassRecord *pRecord = registeredClass(className);
    std::vector<std::string> promotions;

    if (pRecord == nullptr || pRecord->kind == 0)
    {
        return promotions;
    }

    for (const auto &[id, candidate] : RegisteredClasses)
    {
        if (candidate.kind == pRecord->kind && candidate.promotionStep == pRecord->promotionStep + 1)
        {
            promotions.push_back(candidate.name);
        }
    }

    return promotions;
}

void registerClassPromotionLines(const std::map<uint32_t, uint32_t> &lines)
{
    RegisteredPromotionLines = lines;
}

const std::map<uint32_t, uint32_t> &registeredClassPromotionLines()
{
    return RegisteredPromotionLines;
}

bool classFollowsLineOf(const std::string &className, const std::string &requiredClassName)
{
    const ClassRecord *pClass = registeredClass(className);
    const ClassRecord *pRequired = registeredClass(requiredClassName);

    if (pClass == nullptr || pRequired == nullptr || pRequired->kind == 0)
    {
        return false;
    }

    const std::map<uint32_t, uint32_t>::const_iterator line = RegisteredPromotionLines.find(pClass->kind);
    return line != RegisteredPromotionLines.end() && line->second == pRequired->kind
        && classTrainingTier(pRequired->name) == 1;
}

std::vector<std::string> classLinesFollowing(const std::string &requiredClassName)
{
    std::vector<std::string> lines;

    for (const auto &[id, candidate] : RegisteredClasses)
    {
        if (classTrainingTier(candidate.name) == 1 && classFollowsLineOf(candidate.name, requiredClassName))
        {
            lines.push_back(candidate.name);
        }
    }

    return lines;
}

int classTrainingTier(const std::string &className)
{
    const ClassRecord *pRecord = registeredClass(className);

    if (pRecord == nullptr || pRecord->kind == 0)
    {
        return 1;
    }

    uint32_t firstStep = pRecord->promotionStep;

    for (const auto &[id, candidate] : RegisteredClasses)
    {
        if (candidate.kind == pRecord->kind)
        {
            firstStep = std::min(firstStep, candidate.promotionStep);
        }
    }

    return int(pRecord->promotionStep - firstStep) + 1;
}

// MM8's own class ids, which its event scripts use where the class tables have no row of that id.
std::optional<uint32_t> mm8ClassIdForClassName(const std::string &className)
{
    const std::string canonicalName = canonicalClassName(className);

    if (canonicalName == "Necromancer")
    {
        return 0;
    }

    if (canonicalName == "Lich")
    {
        return 1;
    }

    if (canonicalName == "Cleric")
    {
        return 2;
    }

    if (canonicalName == "Priest")
    {
        return 3;
    }

    if (canonicalName == "Knight")
    {
        return 4;
    }

    if (canonicalName == "Champion")
    {
        return 5;
    }

    if (canonicalName == "Troll")
    {
        return 6;
    }

    if (canonicalName == "WarTroll")
    {
        return 7;
    }

    if (canonicalName == "Minotaur")
    {
        return 8;
    }

    if (canonicalName == "MinotaurLord")
    {
        return 9;
    }

    if (canonicalName == "DarkElf")
    {
        return 10;
    }

    if (canonicalName == "Patriarch")
    {
        return 11;
    }

    if (canonicalName == "Vampire")
    {
        return 12;
    }

    if (canonicalName == "Nosferatu")
    {
        return 13;
    }

    if (canonicalName == "Dragon")
    {
        return 14;
    }

    if (canonicalName == "GreatWyrm")
    {
        return 15;
    }

    return std::nullopt;
}

std::optional<std::string> classNameForMm8ClassId(uint32_t classId)
{
    switch (classId)
    {
        case 0: return "Necromancer";
        case 1: return "Lich";
        case 2: return "Cleric";
        case 3: return "Priest";
        case 4: return "Knight";
        case 5: return "Champion";
        case 6: return "Troll";
        case 7: return "WarTroll";
        case 8: return "Minotaur";
        case 9: return "MinotaurLord";
        case 10: return "DarkElf";
        case 11: return "Patriarch";
        case 12: return "Vampire";
        case 13: return "Nosferatu";
        case 14: return "Dragon";
        case 15: return "GreatWyrm";
        default: break;
    }

    return std::nullopt;
}

SkillMastery parseSkillMasteryToken(const std::string &token)
{
    const std::string trimmed = trimCopy(token);

    if (trimmed == "B")
    {
        return SkillMastery::Normal;
    }

    if (trimmed == "E")
    {
        return SkillMastery::Expert;
    }

    if (trimmed == "M")
    {
        return SkillMastery::Master;
    }

    if (trimmed == "G")
    {
        return SkillMastery::Grandmaster;
    }

    return SkillMastery::None;
}

StartingSkillAvailability parseStartingSkillAvailabilityToken(const std::string &token)
{
    const std::string trimmed = trimCopy(token);

    if (trimmed == "C")
    {
        return StartingSkillAvailability::CanLearn;
    }

    if (trimmed == "F")
    {
        return StartingSkillAvailability::HasByDefault;
    }

    return StartingSkillAvailability::None;
}
}
