#include "game/rules/maw/MawItemRules.h"
#include "engine/Localization.h"

#include "game/gameplay/GameMechanics.h"
#include "game/items/InventoryBags.h"
#include "game/items/InventoryItemMixingRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemEnchantTables.h"
#include "game/items/ItemGenerator.h"
#include "game/items/ItemRuntime.h"
#include "game/party/LentSkills.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/maw/MawAuras.h"
#include "game/rules/maw/MawBalanceModel.h"
#include "game/rules/maw/MawClassRules.h"
#include "game/rules/maw/MawCombatFormulas.h"
#include "game/rules/maw/MawCombatRules.h"
#include "game/rules/maw/MawPotionRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawSpellRules.h"
#include "game/rules/maw/MawTexts.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/RandomStreams.h"
#include "game/tables/PotionEffectTable.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MapStats.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <limits>
#include <iomanip>
#include <sstream>
#include <string_view>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr int FirstSkillEnchant = 17;
constexpr int LastSkillEnchant = 24;
constexpr int ArmsmasterEnchant = 22;
constexpr int UnarmedEnchant = 24;
constexpr int HitPointsEnchant = 8;
constexpr int SpellPointsEnchant = 9;
constexpr int FirstResistanceEnchant = 11;
constexpr int LastResistanceEnchant = 16;
constexpr double ArtifactChance = 0.005;
constexpr double ShopLevelShare = 0.75;
constexpr double SellShare = 0.4;
constexpr int CelestialLevelCap = 600;
constexpr int MadnessCelestialLevelCap = 1000;
// The inspect popup's lines for what crafting would add.
constexpr uint32_t CraftPreviewColor = 0x8c8c8c;
// A Scatter blaster's bolt (Hesper's Blaster Shotgun fires seven) as a share of the base item's shot, so that a
// point-blank volley stands to one MAW Blaster Rifle shot as Standard's does: measured on one character in both rules
// (DECISIONS H-97, H-100; tests/MawCraftingTests.cpp).
constexpr double ScatterBoltShare = 0.45;

// The specials MAW swaps between a melee and a caster flavour (zzMaw-Items.lua:1267-1295).
constexpr uint16_t AscensionSpecial = 39;
constexpr uint16_t LichSpecial = 40;
constexpr uint16_t DarknessSpecial = 41;
constexpr uint16_t DragonSpecial = 46;
// OpenYAMM's school specials (Standard's 74 and 75) after MAW's class specials 74-80
// (content/special_item_enchants_schools_patch.txt): a skill bonus as MAW's other schools (26-34).
constexpr uint16_t ArcaneMagicSpecial = 81;
constexpr uint16_t SummoningSpecial = 82;
// of Identifying: Identify Item and Identify Monster.
constexpr uint16_t IdentifyingSpecial = 62;
// Those that raise Meditation: of Mana, of The Eclipse, of The Unicorn, of Plenty.
constexpr std::array<uint16_t, 4> MeditationSpecials = {38, 47, 55, 66};

enum class LegendaryAffix : uint16_t
{
    EnchantEcho = 12,
    ResistanceEnchants = 16,
    EnchantDamage = 19,
    Ascension = 25,
    MeleeSkills = 33,
};

// A world's item rows (world.yml idRanges items: MM9's 10000+).
constexpr uint32_t MawWorldItemRows = 10000;

// The rarity an item shows. An equipment item MAW never rolled (placed in a chest, sold in a shop, carried from the
// start) ranks as Common plus one tier per enchantment, as MAW's tooltip colours its name (zzMaw-Items.lua:1722-1749)
// and its loot filter ranks it (IT:933-944): MM6-MM8's weapons and armour (MAW's id ranges, the Blasters included) and
// a world's that MAW gives a base (MM9's, rulesets/maw/worlds/mm9/item_bases.yml).
MawRarity mawShownRarity(const InventoryItem &item, const MawItemData &data)
{
    const MawRarity rarity = MawRarity(item.rulesetFields.lootRarity);
    const uint32_t id = item.objectDescriptionId;
    const bool baseItem = (id >= 1 && id <= 151) || (id >= 803 && id <= 936) || (id >= 1603 && id <= 1736)
        || (id >= MawWorldItemRows && data.baseItem(id) != nullptr);

    if (rarity != MawRarity::None || !baseItem)
    {
        return rarity;
    }

    return MawRarity(1 + (item.standardEnchantId != 0 ? 1 : 0) + (item.specialEnchantId != 0 ? 1 : 0)
        + (item.rulesetFields.secondStandardEnchantId != 0 ? 1 : 0));
}

// The rarity an item's name is coloured by: MAW keeps the tiers from Ancient up and otherwise counts the item's
// enchantments (MawCore/Tooltip.lua:364-391), so an item rolled or crafted Common and enchanted later shows them
// (OY-438). The loot filter keeps ranking by mawShownRarity.
MawRarity mawNameRarity(const InventoryItem &item, const MawItemData &data)
{
    const MawRarity shown = mawShownRarity(item, data);

    if (shown == MawRarity::None || shown >= MawRarity::Ancient)
    {
        return shown;
    }

    return MawRarity(1 + (item.standardEnchantId != 0 ? 1 : 0) + (item.specialEnchantId != 0 ? 1 : 0)
        + (item.rulesetFields.secondStandardEnchantId != 0 ? 1 : 0));
}

bool isSkillEnchant(int type)
{
    return type >= FirstSkillEnchant && type <= LastSkillEnchant;
}

// Specials that give nothing under MAW: Monks', Thieves', the Elemental, Undead and Titan slayers, Assassins',
// Barbarians', of the Storm, of the Ocean. The engine gave them, but MAW sets every item stat and skill bonus from its
// own table, which has no row for them (bonusEffects), turns the engine's item damage and its extra off and rolls the
// blow anew (events.CalcStatBonusByItems, GetSkill, ModifyItemDamage, ItemAdditionalDamage; weapon-recompute, DM:555).
// Identifying (62) is put back.
constexpr std::array<uint16_t, 9> SpecialsWithoutEffect = {60, 61, 63, 64, 65, 67, 68, 69, 70};

// Whether a special enchantment raises a skill under MAW (applyMawSpecial): the magic schools, Meditation, Identify.
bool isSkillSpecial(int type)
{
    return (type >= 26 && type <= 34) || type == ArcaneMagicSpecial || type == SummoningSpecial
        || type == IdentifyingSpecial
        || std::find(MeditationSpecials.begin(), MeditationSpecials.end(), type) != MeditationSpecials.end();
}

// Whether wearing the item raises a skill under MAW: by either base enchantment, by its special one or by nature (a
// world's artifact or set piece, MAW's budget artifacts).
bool raisesSkill(const InventoryItem &item, const ItemDefinition &itemDefinition, const MawItemData &data)
{
    const auto raises = [](const auto &bonus) { return bonus.second > 0; };
    const std::unordered_map<std::string, int> &own = itemDefinition.contentEffect.skillBonuses;

    if (isSkillEnchant(item.standardEnchantId) || isSkillEnchant(item.rulesetFields.secondStandardEnchantId)
        || isSkillSpecial(item.specialEnchantId) || std::any_of(own.begin(), own.end(), raises))
    {
        return true;
    }

    const MawArtifact *pArtifact = data.artifact(itemDefinition.itemId);
    return pArtifact != nullptr
        && (!pArtifact->spellBonus.empty()
            || std::any_of(pArtifact->skills.begin(), pArtifact->skills.end(), raises));
}

bool isResistanceEnchant(int type)
{
    return type >= FirstResistanceEnchant && type <= LastResistanceEnchant;
}

int &resistanceField(CharacterResistanceSet &resistances, int type)
{
    switch (StandardItemEnchantKind(type))
    {
        case StandardItemEnchantKind::AirResistance:
            return resistances.air;
        case StandardItemEnchantKind::WaterResistance:
            return resistances.water;
        case StandardItemEnchantKind::EarthResistance:
            return resistances.earth;
        case StandardItemEnchantKind::MindResistance:
            return resistances.mind;
        case StandardItemEnchantKind::BodyResistance:
            return resistances.body;
        default:
            return resistances.fire;
    }
}

bool isWeapon(const ItemDefinition &itemDefinition)
{
    return itemDefinition.equipStat == "Weapon" || itemDefinition.equipStat == "Weapon2"
        || itemDefinition.equipStat == "Weapon1or2" || itemDefinition.equipStat == "Missile";
}

bool isTwoHanded(const ItemDefinition &itemDefinition)
{
    return itemDefinition.equipStat == "Weapon2";
}

// Hats and crowns read their enchantments 1.5 times stronger: MAW counts every helm without a flat armour bonus (Mod2),
// the Horned Helm's one die of armour included (IT:2728, 4421).
bool isHat(const ItemDefinition &itemDefinition, const MawBaseItem &)
{
    return itemDefinition.equipStat == "Helm" && std::atoi(itemDefinition.mod2.c_str()) == 0;
}

double readSlotMultiplier(const ItemDefinition &itemDefinition, const MawBaseItem &base)
{
    return mawEnchantSlotMultiplier(itemDefinition, base) * (isHat(itemDefinition, base) ? 1.5 : 1);
}

// A worn item's enchantment as MAW reads it (collectEnchant, IT:2722-2750): hit and spell points first grow with their
// power by the slot, then a hat reads it 1.5 times stronger (rounded up), then a resistance gains 10 as the first
// enchantment and is halved on a ring.
int readEnchantment(int type, int power, bool first, const ItemDefinition &itemDefinition, const MawBaseItem &base,
    bool ring)
{
    const double multiplier = readSlotMultiplier(itemDefinition, base);
    const bool vitality = type == HitPointsEnchant || type == SpellPointsEnchant;
    double value = vitality ? mawEnchantReadPower(type, power, first, multiplier, ring) : power;
    value = isHat(itemDefinition, base) ? std::ceil(value * 1.5) : value;
    return vitality ? int(value) : mawEnchantReadPower(type, int(value), first, multiplier, ring);
}

int uniform(std::mt19937 &rng, int low, int high)
{
    return std::uniform_int_distribution<int>(low, high)(rng);
}

double unitDraw(std::mt19937 &rng)
{
    return std::uniform_real_distribution<double>(0.0, 1.0)(rng);
}

// The base enchantment type (RollEnchantType): rings 1-16 (with the resistances), everything else 1-10.
int rollEnchantType(bool ring, std::mt19937 &rng)
{
    return uniform(rng, 1, ring ? LastResistanceEnchant : 10);
}

// get_affix: an entry is picked with weight / (times it was picked + 1), so the rarer ones are favoured.
template <typename Entry, typename Weight>
size_t pickLeastFound(const std::vector<Entry> &entries, Weight weight, std::mt19937 &rng)
{
    std::vector<double> weights;
    weights.reserve(entries.size());

    for (const Entry &entry : entries)
    {
        weights.push_back(weight(entry));
    }

    std::discrete_distribution<size_t> distribution(weights.begin(), weights.end());
    return distribution(rng);
}

struct EquippedSlot
{
    uint32_t itemId = 0;
    const EquippedItemRuntimeState *pState = nullptr;
};

std::array<EquippedSlot, 16> equippedSlots(const Character &character)
{
    const CharacterEquipment &items = character.equipment;
    const CharacterEquipmentRuntimeState &states = character.equipmentRuntime;
    return {{
        {items.offHand, &states.offHand},
        {items.mainHand, &states.mainHand},
        {items.bow, &states.bow},
        {items.armor, &states.armor},
        {items.helm, &states.helm},
        {items.belt, &states.belt},
        {items.cloak, &states.cloak},
        {items.gauntlets, &states.gauntlets},
        {items.boots, &states.boots},
        {items.amulet, &states.amulet},
        {items.ring1, &states.ring1},
        {items.ring2, &states.ring2},
        {items.ring3, &states.ring3},
        {items.ring4, &states.ring4},
        {items.ring5, &states.ring5},
        {items.ring6, &states.ring6},
    }};
}

// Legendary affixes work while equipped and do not stack: the first worn item with the affix carries it.
const EquippedItemRuntimeState *legendaryCarrier(const Character &wearer, LegendaryAffix affix)
{
    for (const EquippedSlot &slot : equippedSlots(wearer))
    {
        if (slot.itemId != 0 && !slot.pState->broken
            && slot.pState->rulesetFields.legendaryAffixId == uint16_t(affix))
        {
            return slot.pState;
        }
    }

    return nullptr;
}

bool wears(const Character &wearer, LegendaryAffix affix)
{
    return legendaryCarrier(wearer, affix) != nullptr;
}

struct MawSpecialStat
{
    int type = 0;
    double modifier = 0;
};

struct MawSpecialStats
{
    uint16_t specialId = 0;
    // A range of enchant types adds unrounded (and is floored here); listed types round each step (IT:2768-2782).
    bool range = false;
    std::vector<MawSpecialStat> stats;
};

MawSpecialStats statRange(uint16_t specialId, int first, int last, double modifier)
{
    MawSpecialStats special = {specialId, true, {}};

    for (int type = first; type <= last; ++type)
    {
        special.stats.push_back({type, modifier});
    }

    return special;
}

// bonusEffects (IT:1772-1799): the stats of each special, by standard enchant type (1-7 the seven stats, 8 HP, 9 SP,
// 10 armour, 11-16 the resistances), before the item-power scale.
const MawSpecialStats *mawSpecialStats(uint16_t specialId)
{
    static const std::vector<MawSpecialStats> Specials = {
        statRange(1, 11, 16, 10),
        statRange(2, 1, 7, 8),
        {39, false, {{2, 25}, {3, 25}}},
        statRange(42, 1, 16, 3),
        {43, false, {{4, 10}, {8, 10}, {10, 10}}},
        {44, false, {{8, 10}}},
        {45, false, {{5, 10}, {6, 10}}},
        {46, false, {{1, 25}}},
        {47, false, {{9, 10}}},
        {48, false, {{4, 15}, {10, 5}}},
        {49, false, {{2, 10}, {7, 10}}},
        {50, false, {{11, 30}}},
        {51, false, {{2, 10}, {6, 10}, {9, 10}}},
        {52, false, {{4, 10}, {5, 10}}},
        {53, false, {{1, 20}, {3, 20}}},
        {54, false, {{4, 15}}},
        {55, false, {{7, 15}}},
        {56, false, {{1, 10}, {4, 10}}},
        {57, false, {{2, 15}, {3, 15}}},
        {74, false, {{3, 20}, {5, 20}}},
        {75, false, {{1, 20}, {2, 20}}},
        {76, false, {{2, 20}, {5, 20}}},
        {77, false, {{1, 15}, {2, 15}, {3, 15}}},
        statRange(78, 11, 14, 20),
        {79, false, {{15, 20}, {16, 20}}},
        statRange(80, 1, 16, 5),
    };
    const auto it = std::find_if(Specials.begin(), Specials.end(),
        [specialId](const MawSpecialStats &special) { return special.specialId == specialId; });
    return it != Specials.end() ? &*it : nullptr;
}

// chargesStatMult: a special's stats are x min(1 + power / 25, 5); a Celestial item's are not held at x5 (DEVIATIONS
// 221).
double mawSpecialStatScale(int itemPower, bool celestial)
{
    const double scale = 1 + itemPower / 25.0;
    return celestial ? scale : std::min(scale, 5.0);
}

// The amount the stat in place `index` of a special gives at an item power (as applyMawSpecial adds it).
int mawSpecialStatAmount(uint16_t specialId, size_t index, int itemPower, bool celestial)
{
    const MawSpecialStats *pStats = mawSpecialStats(specialId);

    if (pStats == nullptr || index >= pStats->stats.size())
    {
        return 0;
    }

    const double amount = pStats->stats[index].modifier * mawSpecialStatScale(itemPower, celestial);
    return int(pStats->range ? std::floor(amount) : mawRound(amount));
}

// MAW's text of a special at an item power (checktext, IT:1835-1890); nothing for the specials that keep the table's.
std::optional<std::string> mawSpecialText(uint16_t specialId, int itemPower, bool celestial)
{
    static constexpr std::array<std::string_view, 9> Schools = {
        Engine::trNoop("Air"), Engine::trNoop("Body"), Engine::trNoop("Dark"), Engine::trNoop("Earth"),
        Engine::trNoop("Fire"), Engine::trNoop("Light"), Engine::trNoop("Mind"), Engine::trNoop("Spirit"),
        Engine::trNoop("Water"),
    };
    const int school = itemPower / 4 + 5;
    const int meditation = itemPower * 3 / 20 + 3;
    // A stat special's line after a space, as MAW writes it: {amount} and {second} its stats, {meditation} its skill.
    const auto plus = [itemPower, celestial, specialId, meditation](std::string_view pattern)
    {
        return " "
            + Engine::tr(pattern,
                {{"amount", mawSpecialStatAmount(specialId, 0, itemPower, celestial)},
                    {"second", mawSpecialStatAmount(specialId, 1, itemPower, celestial)},
                    {"meditation", meditation}});
    };

    if (specialId >= 26 && specialId <= 34)
    {
        return Engine::tr("{school} Magic Skill +{amount}",
            {{"school", Engine::tr(Schools[size_t(specialId - 26)])}, {"amount", school}});
    }

    if (specialId == ArcaneMagicSpecial)
    {
        return Engine::tr("{school} Magic Skill +{amount}", {{"school", Engine::tr("Arcane")}, {"amount", school}});
    }

    if (specialId == SummoningSpecial)
    {
        return Engine::tr("Summoning Skill +{amount}", {{"amount", school}});
    }

    switch (specialId)
    {
        case 1:
            return plus(Engine::trNoop("+{amount} to all Resistances."));
        case 2:
            return plus(Engine::trNoop("+{amount} to all Seven Statistics."));
        // MAW recomputes every monster hit, so the table's half missile damage never acts: Shielding is x0.85 physical
        // damage taken, from one item or more (IT:3405-3418).
        case 36:
            return Engine::tr("Reduces physical damage taken by 15% (does not stack).");
        case 38:
            return Engine::tr("Meditation Skill +{amount}", {{"amount", meditation}});
        case 40:
            return Engine::tr("Leech 10% of magical damage, increases cast speed (does not stack).");
        case 42:
        case 80:
            return plus(Engine::trNoop("+{amount} to Seven Stats, HP, SP, Armor, Resistances."));
        case 43:
            return plus(Engine::trNoop("+{amount} to Endurance, Armor, Hit points."));
        case 44:
            return plus(Engine::trNoop("+{amount} Hit points and Regenerate Hit points over time."));
        case 45:
            return plus(Engine::trNoop("+{amount} Speed and Accuracy."));
        case 47:
            return plus(Engine::trNoop("+{amount} Spell points and Meditation Skill +{meditation}"));
        case 48:
            return plus(Engine::trNoop("+{amount} Endurance and +{second} Armor."));
        case 49:
            return plus(Engine::trNoop("+{amount} Intellect and Luck."));
        case 50:
            return plus(Engine::trNoop("+{amount} Fire Resistance and Regenerate Hit points over time."));
        case 51:
            return plus(Engine::trNoop("+{amount} Spell points, Speed, Intellect."));
        case 52:
            return plus(Engine::trNoop("+{amount} Endurance and Accuracy."));
        case 53:
            return plus(Engine::trNoop("+{amount} Might and Personality."));
        case 54:
            return plus(Engine::trNoop("+{amount} Endurance and Regenerate Hit points over time."));
        case 55:
            return plus(Engine::trNoop("+{amount} Luck and Meditation Skill +{meditation}"));
        case 56:
            return plus(Engine::trNoop("+{amount} Might and Endurance."));
        case 57:
            return plus(Engine::trNoop("+{amount} Intellect and Personality."));
        case 66:
            return Engine::tr("Regenerates Hit Points and Meditation Skill +{amount}", {{"amount", meditation}});
        case 74:
            return plus(Engine::trNoop("+{amount} Personality and Accuracy."));
        case 75:
            return plus(Engine::trNoop("+{amount} Intellect and Might."));
        case 76:
            return plus(Engine::trNoop("+{amount} Intellect and Accuracy."));
        case 77:
            return plus(Engine::trNoop("+{amount} Might, Intellect and Personality."));
        case 78:
            return plus(Engine::trNoop("+{amount} Elemental Resistances."));
        case 79:
            return plus(Engine::trNoop("+{amount} Body and mind Resistances."));
        default:
            return std::nullopt;
    }
}

// An item skill bonus as MAW's GetSkill counts it: at most up to twice the trained skill (S:205-213).
void addCappedSkillBonus(Character &bonuses, const Character &wearer, const std::string &skillName, int amount)
{
    const std::string skill = canonicalSkillName(skillName);
    const CharacterSkill *pSkill = wearer.findSkill(skill);
    const int learned = pSkill != nullptr && pSkill->mastery != SkillMastery::None ? int(pSkill->level) : 0;
    const int room = std::max(0, learned - bonuses.itemSkillBonuses[skill]);

    if (std::min(amount, room) > 0)
    {
        bonuses.itemSkillBonuses[skill] += std::min(amount, room);
    }
}

// A special enchantment's effect under MAW (IT:1458-1476, 1772-1799, 2758-2795). The specials MAW leaves alone keep
// Standard's effect; leech (16, 40, 41), swiftness (41, 59), Shielding (36) and the regeneration specials act where
// they are read (mawLeech, the attack delay, mitigation, regeneration).
void applyMawSpecial(
    Character &bonuses,
    const Character &wearer,
    uint16_t specialId,
    int itemPower,
    bool celestial,
    const SpecialItemEnchantTable *pSpecialTable)
{
    static const std::array<const char *, 9> Schools = {
        "AirMagic", "BodyMagic", "DarkMagic", "EarthMagic", "FireMagic", "LightMagic", "MindMagic", "SpiritMagic",
        "WaterMagic",
    };
    static const std::array<uint16_t, 10> EffectElsewhere = {16, 36, 37, 38, 40, 41, 44, 50, 54, 59};
    bool handled = false;

    if (const MawSpecialStats *pStats = mawSpecialStats(specialId))
    {
        const double scale = mawSpecialStatScale(itemPower, celestial);

        for (const MawSpecialStat &stat : pStats->stats)
        {
            const double amount = stat.modifier * scale;
            ItemEnchantRuntime::applyStandardEnchantBonus(bonuses, StandardItemEnchantKind(stat.type),
                int(pStats->range ? std::floor(amount) : mawRound(amount)));
        }

        handled = true;
    }

    if (specialId >= 26 && specialId <= 34)
    {
        addCappedSkillBonus(bonuses, wearer, Schools[size_t(specialId - 26)], itemPower / 4 + 5);
        handled = true;
    }

    if (specialId == ArcaneMagicSpecial || specialId == SummoningSpecial)
    {
        addCappedSkillBonus(bonuses, wearer, specialId == ArcaneMagicSpecial ? "ArcaneMagic" : "Summoning",
            itemPower / 4 + 5);
        handled = true;
    }

    if (std::find(MeditationSpecials.begin(), MeditationSpecials.end(), specialId) != MeditationSpecials.end())
    {
        addCappedSkillBonus(bonuses, wearer, "Meditation", itemPower * 3 / 20 + 3);
        handled = true;
    }

    const auto immune = [&bonuses](std::initializer_list<CharacterCondition> conditions)
    {
        for (CharacterCondition condition : conditions)
        {
            bonuses.magicalConditionImmunities.set(size_t(condition));
        }
    };

    switch (specialId)
    {
        case 18:
            immune({CharacterCondition::DiseaseWeak, CharacterCondition::DiseaseMedium,
                CharacterCondition::DiseaseSevere, CharacterCondition::Cursed});
            return;
        case 19:
            immune({CharacterCondition::Insane});
            bonuses.manaDrainImmune = true;
            return;
        case 20:
            immune({CharacterCondition::Paralyzed, CharacterCondition::Fear});
            return;
        case 21:
            immune({CharacterCondition::PoisonWeak, CharacterCondition::PoisonMedium,
                CharacterCondition::PoisonSevere, CharacterCondition::Weak});
            return;
        case 22:
            immune({CharacterCondition::Asleep, CharacterCondition::Unconscious});
            return;
        case 23:
            immune({CharacterCondition::Petrified});
            bonuses.agingImmune = true;
            return;
        case 25:
            immune({CharacterCondition::Dead, CharacterCondition::Eradicated});
            return;
        case IdentifyingSpecial:
            addCappedSkillBonus(bonuses, wearer, "IdentifyItem", 3);
            addCappedSkillBonus(bonuses, wearer, "IdentifyMonster", 3);
            return;
        default:
            break;
    }

    if (handled || std::find(EffectElsewhere.begin(), EffectElsewhere.end(), specialId) != EffectElsewhere.end())
    {
        return;
    }

    // Any other special gives no stat or skill (MAW sets every item stat from its own table, IT:2566-2610); only the
    // engine powers MAW keeps still work.
    if (const SpecialItemEnchantEntry *pEntry = pSpecialTable != nullptr ? pSpecialTable->get(specialId) : nullptr;
        pEntry != nullptr
        && (pEntry->kind == SpecialItemEnchantKind::WaterWalking
            || pEntry->kind == SpecialItemEnchantKind::FeatherFalling || pEntry->kind == SpecialItemEnchantKind::Carnage))
    {
        ItemEnchantRuntime::applySpecialEnchantBonus(bonuses, pEntry->kind);
    }
}

// The item's own effects (rare-item powers, the table's effects) as Standard has them, without its enchantments and
// without the engine's vampiric heal and flat regeneration, which MAW turns off (IT:2462-2491, S:1358-1362).
void applyStandardItemEffects(
    const ItemDefinition &itemDefinition,
    const EquippedItemRuntimeState &runtimeState,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    Character &bonuses)
{
    EquippedItemRuntimeState plain = runtimeState;
    plain.standardEnchantId = 0;
    plain.standardEnchantPower = 0;
    plain.specialEnchantId = 0;
    const float vampiricHealFraction = bonuses.vampiricHealFraction;
    const float healthRegenPerSecond = bonuses.healthRegenPerSecond;
    const float spellRegenPerSecond = bonuses.spellRegenPerSecond;
    ItemEnchantRuntime::applyEquippedEnchantEffects(itemDefinition, plain, pStandardTable, pSpecialTable, bonuses);
    bonuses.vampiricHealFraction = vampiricHealFraction;
    bonuses.healthRegenPerSecond = healthRegenPerSecond;
    bonuses.spellRegenPerSecond = spellRegenPerSecond;
}

// The artifact powers a tooltip names: the permanent buffs and the immunities its Standard effects give. Their half
// missile damage (a permanent Shield) is not named: MAW recomputes every monster hit, so it never acts.
std::vector<std::string> artifactPowerLines(
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable)
{
    Character worn;
    applyStandardItemEffects(itemDefinition, EquippedItemRuntimeState{}, pStandardTable, pSpecialTable, worn);
    std::vector<std::string> lines;

    if (worn.waterWalking)
    {
        lines.push_back(Engine::tr("Permanent Water Walk"));
    }

    if (worn.featherFalling)
    {
        lines.push_back(Engine::tr("Permanent Feather Fall for the party"));
    }

    // What a world's artifact gives outside MAW's budgets (Xeen's Dominion). Its Energy resistance is not named: MAW
    // resists Energy with the weakest of the six resistances.
    if (const int percent = itemDefinition.contentEffect.physicalDamageTakenPercent; percent != 0)
    {
        const std::string amount = (percent > 0 ? "+" : "") + std::to_string(percent) + "%";
        lines.push_back(Engine::tr(
            "{stat} {amount}", {{"stat", Engine::tr("Physical damage taken")}, {"amount", amount}}));
    }

    // Poison and disease are one word each to the player.
    struct Immunity
    {
        std::vector<CharacterCondition> conditions;
        std::string_view name;
    };
    const std::array<Immunity, 11> immunities = {{
        {{CharacterCondition::Cursed}, Engine::trNoop("Curse")},
        {{CharacterCondition::Weak}, Engine::trNoop("Weakness")},
        {{CharacterCondition::Asleep}, Engine::trNoop("Sleep")},
        {{CharacterCondition::Fear}, Engine::trNoop("Fear")},
        {{CharacterCondition::Insane}, Engine::trNoop("Insanity")},
        {{CharacterCondition::PoisonWeak, CharacterCondition::PoisonMedium, CharacterCondition::PoisonSevere},
            Engine::trNoop("Poison")},
        {{CharacterCondition::DiseaseWeak, CharacterCondition::DiseaseMedium, CharacterCondition::DiseaseSevere},
            Engine::trNoop("Disease")},
        {{CharacterCondition::Paralyzed}, Engine::trNoop("Paralysis")},
        {{CharacterCondition::Petrified}, Engine::trcNoop("condition", "Stone")},
        {{CharacterCondition::Dead}, Engine::trNoop("Death")},
        {{CharacterCondition::Eradicated}, Engine::trNoop("Eradication")},
    }};
    std::vector<std::string> names;

    for (const Immunity &immunity : immunities)
    {
        if (std::any_of(immunity.conditions.begin(), immunity.conditions.end(),
                [&worn](CharacterCondition condition)
                { return worn.magicalConditionImmunities.test(size_t(condition)); }))
        {
            names.push_back(Engine::localize(immunity.name, "condition"));
        }
    }

    if (!names.empty())
    {
        // In the order of the names as shown.
        std::sort(names.begin(), names.end());
        std::string conditions = names.front();

        for (size_t index = 1; index < names.size(); ++index)
        {
            conditions += ", " + names[index];
        }

        lines.push_back(Engine::tr("Immune to {conditions}", {{"conditions", conditions}}));
    }

    return lines;
}
}

bool mawWearsLegendaryAffix(const Character &character, int affixId)
{
    return wears(character, LegendaryAffix(affixId));
}

int mawWornSpecialCount(const Character &character, std::initializer_list<uint16_t> specialIds)
{
    int count = 0;

    for (const EquippedSlot &slot : equippedSlots(character))
    {
        if (slot.itemId != 0 && !slot.pState->broken
            && std::find(specialIds.begin(), specialIds.end(), slot.pState->specialEnchantId) != specialIds.end())
        {
            ++count;
        }
    }

    return count;
}

double mawArtifactAttackDelayMultiplier(const MawRules &rules, const Character &character)
{
    double multiplier = 1;

    for (const EquippedSlot &slot : equippedSlots(character))
    {
        if (const MawArtifact *pArtifact = slot.itemId != 0 && !slot.pState->broken
                ? rules.itemData().artifact(slot.itemId)
                : nullptr)
        {
            multiplier *= pArtifact->attackDelayMultiplier;
        }
    }

    return multiplier;
}

int mawWornItemCount(const Character &character, std::initializer_list<uint32_t> itemIds)
{
    int count = 0;

    for (const EquippedSlot &slot : equippedSlots(character))
    {
        if (slot.itemId != 0 && !slot.pState->broken
            && std::find(itemIds.begin(), itemIds.end(), slot.itemId) != itemIds.end())
        {
            ++count;
        }
    }

    return count;
}

bool mawIsHalberd(const ItemDefinition &itemDefinition)
{
    static constexpr std::array<uint32_t, 12> Halberds = {46, 47, 48, 49, 50, 507, 838, 839, 840, 1638, 1639, 1640};
    return std::find(Halberds.begin(), Halberds.end(), itemDefinition.itemId) != Halberds.end()
        || itemDefinition.hasContentFlag("Halberd");
}

std::string mawWeaponSkill(const Character &character, const ItemDefinition &itemDefinition)
{
    const std::string skill = canonicalSkillName(itemDefinition.skillGroup);

    // A class whose blasters shoot as bows (the Marksman's maw_blaster, ClassWeapons.h) trains them on its skill.
    if (skill == "Blaster")
    {
        const ClassMawBlaster *pBlaster = ClassWeapons::mawBlaster(character);
        return pBlaster != nullptr ? pBlaster->skill : skill;
    }

    if (skill != "Spear" || !mawIsHalberd(itemDefinition))
    {
        return skill;
    }

    const auto held = [&character](const char *pSkill)
    {
        const CharacterSkill *pState = character.findSkill(pSkill);
        const int level = (pState != nullptr ? int(pState->level) : 0) + character.skillBonus(pSkill);
        return std::pair(level, pState != nullptr ? int(pState->mastery) : 0);
    };
    const std::pair<int, int> spear = held("Spear");
    const std::pair<int, int> axe = held("Axe");
    return axe > spear ? "Axe" : "Spear";
}

bool mawRegenerationArtifact(uint32_t itemId, bool spellPoints)
{
    static constexpr std::array<uint32_t, 6> HealthArtifacts = {509, 520, 1337, 1331, 1335, 2027};
    static constexpr std::array<uint32_t, 7> SpellArtifacts = {513, 1334, 1331, 2024, 2032, 2033, 2034};
    return spellPoints ? std::find(SpellArtifacts.begin(), SpellArtifacts.end(), itemId) != SpellArtifacts.end()
                       : std::find(HealthArtifacts.begin(), HealthArtifacts.end(), itemId) != HealthArtifacts.end();
}

namespace
{
// A world's artifact that regenerates by its own effect row (MM9's Green Man, Xeen's Silverbough) counts as MAW's
// regeneration artifacts do, the flat rate being dropped as MAW drops every item's (applyStandardItemEffects).
bool itemRegenerates(const ItemDefinition &itemDefinition, bool spellPoints)
{
    const ItemContentEffect &effect = itemDefinition.contentEffect;
    return mawRegenerationArtifact(itemDefinition.itemId, spellPoints)
        || (spellPoints ? effect.spellRegenPerSecond : effect.healthRegenPerSecond) > 0.0f;
}

// Ethric's Staff, and a world's artifact that drains its wearer by its own effect row (Xeen's Marrow).
bool itemDrainsHealth(const ItemDefinition &itemDefinition)
{
    return itemDefinition.itemId == 1317 || itemDefinition.contentEffect.healthRegenPerSecond < 0.0f;
}
}

int mawWornDrainingArtifacts(const MawRules &rules, const Character &character)
{
    const ItemTable *pItemTable = rules.itemTable();

    if (pItemTable == nullptr)
    {
        return mawWornItemCount(character, {1317});
    }

    int count = 0;

    for (const EquippedSlot &slot : equippedSlots(character))
    {
        const ItemDefinition *pItem = slot.itemId != 0 ? pItemTable->get(slot.itemId) : nullptr;

        if (pItem != nullptr && !slot.pState->broken && itemDrainsHealth(*pItem))
        {
            ++count;
        }
    }

    return count;
}

int mawWornRegenerationArtifacts(const MawRules &rules, const Character &character, bool spellPoints)
{
    const ItemTable *pItemTable = rules.itemTable();
    int count = 0;

    for (const EquippedSlot &slot : equippedSlots(character))
    {
        if (slot.itemId == 0 || slot.pState->broken)
        {
            continue;
        }

        const ItemDefinition *pItem = pItemTable != nullptr ? pItemTable->get(slot.itemId) : nullptr;

        if (pItem != nullptr ? itemRegenerates(*pItem, spellPoints) : mawRegenerationArtifact(slot.itemId, spellPoints))
        {
            ++count;
        }
    }

    return count;
}

namespace
{

// The words items.yml gives an artifact's on-hit damage kind and the monsters it hurts more, translated where the
// tooltip names them; Fire, Air and the other schools are marked with mawSpecialText's.
[[maybe_unused]] constexpr std::array<std::string_view, 9> ArtifactHitWords = {Engine::trNoop("Physical"),
    Engine::trNoop("Elements"), Engine::trNoop("Poison"),
    Engine::trNoop("Ogre"), Engine::trNoop("Dragon"), Engine::trNoop("Demon"), Engine::trNoop("Elemental"),
    Engine::trNoop("Elf"), Engine::trNoop("Undead")};

// The skill a skill enchantment raises; MAW reads enchant 18 as Repair (STDITEMS says Stealing).
std::string enchantSkillName(int type)
{
    static const std::array<const char *, 8> Skills = {
        "Alchemy", "RepairItem", "DisarmTraps", "IdentifyItem", "IdentifyMonster",
        "Armsmaster", "Armsmaster", "Unarmed",
    };
    return isSkillEnchant(type) ? Skills[size_t(type - FirstSkillEnchant)] : std::string();
}

int learnedSkillLevel(const Character &character, const std::string &skill)
{
    const CharacterSkill *pSkill = character.findSkill(skill);
    return pSkill != nullptr && pSkill->mastery != SkillMastery::None ? int(pSkill->level) : 0;
}

void addPrimaryStat(Character &bonuses, int type, int amount)
{
    switch (type)
    {
        case 1:
            bonuses.magicalBonuses.might += amount;
            break;
        case 2:
            bonuses.magicalBonuses.intellect += amount;
            break;
        case 3:
            bonuses.magicalBonuses.personality += amount;
            break;
        case 5:
            bonuses.magicalBonuses.accuracy += amount;
            break;
        default:
            break;
    }
}

// Adds a base enchantment of standard enchant id `type` to `bonuses`; skills only up to the wearer's own level
// (the total is capped at twice the trained skill, so an untrained skill gets nothing).
void addBaseEnchant(Character &bonuses, const Character &wearer, int type, int amount, bool echo)
{
    if (amount <= 0)
    {
        return;
    }

    if (isSkillEnchant(type))
    {
        const std::string skill = enchantSkillName(type);
        const int room = std::max(0, learnedSkillLevel(wearer, skill) - bonuses.itemSkillBonuses[skill]);

        if (std::min(amount, room) > 0)
        {
            bonuses.itemSkillBonuses[skill] += std::min(amount, room);
        }

        return;
    }

    ItemEnchantRuntime::applyStandardEnchantBonus(bonuses, StandardItemEnchantKind(type), amount);

    // Legendary 12: Might and Accuracy give 40 % of themselves to Intellect and Personality, and the other way round.
    if (echo)
    {
        const int share = int(mawRound(amount * 0.4));

        if (type == 1 || type == 5)
        {
            addPrimaryStat(bonuses, 2, share);
            addPrimaryStat(bonuses, 3, share);
        }
        else if (type == 2 || type == 3)
        {
            addPrimaryStat(bonuses, 1, share);
            addPrimaryStat(bonuses, 5, share);
        }
    }
}

std::string formatSpeed(int recovery)
{
    std::ostringstream stream;
    stream << std::fixed << std::setprecision(2) << recovery / 100.0;
    return stream.str();
}

// baseRecovery of zzMAW-Skills.lua by weapon skill; clubs and the rest stay at 100.
int weaponBaseRecovery(const std::string &skill)
{
    static const std::array<std::pair<const char *, int>, 8> Recoveries = {{
        {"Dagger", 60}, {"Sword", 80}, {"Mace", 100}, {"Bow", 100},
        {"Staff", 120}, {"Spear", 120}, {"Axe", 140}, {"Blaster", 40},
    }};

    for (const auto &[name, recovery] : Recoveries)
    {
        if (skill == name)
        {
            return recovery;
        }
    }

    return 100;
}
}

double mawEnchantSlotMultiplier(const ItemDefinition &itemDefinition, const MawBaseItem &base)
{
    const std::string &slot = itemDefinition.equipStat;

    if (slot == "Weapon" || slot == "Weapon2" || slot == "Weapon1or2")
    {
        return base.twoHanded ? 2 : 1;
    }

    if (slot == "Missile" || slot == "Helm" || slot == "Gauntlets" || slot == "Boots")
    {
        return 1.25;
    }

    if (slot == "Armor")
    {
        return 1.5;
    }

    if (slot == "Ring")
    {
        return 0.75;
    }

    return 1;
}

namespace
{
struct TextSpan
{
    size_t begin = 0;
    size_t end = 0;
};

// A text's parenthetical notes: "(...)", or the full-width "（...）" a Chinese translation writes.
std::vector<TextSpan> parentheticalNotes(const std::string &text)
{
    constexpr std::string_view WideOpen = "\xef\xbc\x88";
    constexpr std::string_view WideClose = "\xef\xbc\x89";
    std::vector<TextSpan> notes;
    size_t position = 0;

    while (position < text.size())
    {
        const size_t open = std::min(text.find('(', position), text.find(WideOpen, position));

        if (open == std::string::npos)
        {
            break;
        }

        const size_t narrowClose = text.find(')', open);
        const size_t wideClose = text.find(WideClose, open);
        size_t end = text.size();

        if (narrowClose < wideClose)
        {
            end = narrowClose + 1;
        }
        else if (wideClose != std::string::npos)
        {
            end = wideClose + WideClose.size();
        }

        notes.push_back({open, end});
        position = end;
    }

    return notes;
}

// Takes a note out of the text. The space before it goes too when the end or punctuation follows
// ("... stehlen (Spezialkraft: Vampirismus)." becomes "... stehlen."); otherwise one space stays between its
// neighbours.
void eraseNote(std::string &text, TextSpan note)
{
    const bool closes =
        note.end >= text.size() || std::string_view(".,;:!?").find(text[note.end]) != std::string::npos;

    if (closes)
    {
        while (note.begin > 0 && text[note.begin - 1] == ' ')
        {
            --note.begin;
        }
    }
    else if (note.begin > 0 && text[note.begin - 1] == ' ')
    {
        while (note.end < text.size() && text[note.end] == ' ')
        {
            ++note.end;
        }
    }

    text.erase(note.begin, note.end - note.begin);
}
}

std::string mawArtifactDescription(const std::string &notes, const std::string &shown)
{
    // Which of the English notes go: the "(Special Powers: ...)" one (a world's artifact: "(Effects: ...)") and a
    // "(...)" that opens the text.
    const std::vector<TextSpan> englishNotes = parentheticalNotes(notes);
    const size_t first = notes.find_first_not_of(" \t\n");
    std::vector<size_t> removed;

    for (size_t index = 0; index < englishNotes.size(); ++index)
    {
        const bool special = notes.compare(englishNotes[index].begin, 8, "(Special") == 0
            || notes.compare(englishNotes[index].begin, 9, "(Effects:") == 0;
        const bool opening = index == 0 && englishNotes[index].begin == first;

        if (special || opening)
        {
            removed.push_back(index);
        }
    }

    // The same notes of the shown text, by their order: a translation words them its own way and may put them
    // elsewhere ("(Wampiryczny) Jeden z ..."), but keeps their number. One that does not is shown whole.
    std::string text = shown;
    const std::vector<TextSpan> shownNotes = parentheticalNotes(text);

    if (shownNotes.size() == englishNotes.size())
    {
        for (auto index = removed.rbegin(); index != removed.rend(); ++index)
        {
            eraseNote(text, shownNotes[*index]);
        }
    }

    const size_t begin = text.find_first_not_of(" \t\n");
    const size_t end = text.find_last_not_of(" \t\n");
    return begin == std::string::npos ? std::string() : text.substr(begin, end - begin + 1);
}

std::string mawEnchantStatName(const StandardItemEnchantTable *pTable, int type)
{
    if (isSkillEnchant(type))
    {
        return Engine::localize(displaySkillName(enchantSkillName(type)), "skill");
    }

    const StandardItemEnchantEntry *pEntry = pTable != nullptr ? pTable->get(uint16_t(type)) : nullptr;
    return pEntry != nullptr ? Engine::localize(pEntry->statName) : std::string();
}

int mawEnchantReadPower(int type, int power, bool first, double slotMultiplier, bool ring)
{
    double value = power;

    if (type == HitPointsEnchant || type == SpellPointsEnchant)
    {
        value = mawRound(value * (1 + std::min(value / 50 / slotMultiplier, 5.0)));
    }
    else if (isResistanceEnchant(type))
    {
        value += first ? 10 : 0;
        value = ring ? value * 100 / 200 : value;
    }

    return int(value);
}

MawItemRules::MawItemRules(MawRules &rules)
    : m_rules(rules)
{
}

bool MawItemRules::rollsRareItem(const ItemGenerationRequest &, Party *, std::mt19937 &) const
{
    // MAW's artifacts come from its own list, rolled on enchantable drops (rollEnchantments).
    return false;
}

namespace
{
constexpr uint32_t FirstSealedBookId = 971;
// The school's skill without "Magic"; the words are translated where a book's text names them (mawSpecialText).
// Arcane (the tenth school, spells 133-143) is sealed into 980, after MAW's nine.
constexpr std::array<const char *, 10> SealedBookSchools = {
    "Fire", "Air", "Water", "Earth", "Spirit", "Mind", "Body", "Light", "Dark", "Arcane"};
constexpr int ArcaneBookSchool = 10;
constexpr int FirstArcaneSpell = 133;
constexpr int LastArcaneSpell = 143;
// The engine's Arcane books: the MM8 (2202-2212), MM7 (2213-2223) and MM6 (2224-2234) copies, in spell order.
constexpr uint32_t FirstArcaneBookId = 2202;
constexpr uint32_t LastArcaneBookId = 2234;

bool isArcaneSpell(int spell)
{
    return spell >= FirstArcaneSpell && spell <= LastArcaneSpell;
}

// The spell a world's book teaches (MM9's 10881+ and each edition of the restored MM6 books).
int worldBookSpell(const ItemDefinition &book)
{
    if (book.equipStat != "Book" || book.mod1.size() < 2 || book.mod1[0] != 'S')
    {
        return 0;
    }

    const int spell = std::atoi(book.mod1.c_str() + 1);
    // The restored books are keyed by spell, regardless of which world's edition dropped.
    if (spell > 0 && spellTierSlot(spell) != uint32_t(spell))
    {
        return spell;
    }
    return book.itemId >= MawWorldItemRows && ((spell >= 1 && spell <= 99) || isArcaneSpell(spell)) ? spell : 0;
}

// The book whose price a spellbook takes: a world's book costs what MAW asks for its own (MM8) book of the same spell,
// which MAW reprices (content/items_patch.txt), so MM9's books are not sold at MM9's lower prices; any other item is
// its own.
const ItemDefinition &pricedBook(const ItemDefinition &book, const ItemTable *pItemTable)
{
    const int spell = worldBookSpell(book);
    uint32_t mawBookId = uint32_t(399 + spell);
    if (isArcaneSpell(spell))
    {
        mawBookId = FirstArcaneBookId + uint32_t(spell - FirstArcaneSpell);
    }
    else if (spell > 0 && spellTierSlot(spell) != uint32_t(spell))
    {
        // The three engine editions already have their own MAW price patches.
        if (book.itemId < MawWorldItemRows)
        {
            return book;
        }

        constexpr uint32_t FirstRestoredBookId = 2246;
        mawBookId = FirstRestoredBookId + uint32_t(spell) - spellIdValue(SpellId::RingOfFire);
    }

    const ItemDefinition *pMawBook = spell > 0 && pItemTable != nullptr ? pItemTable->get(mawBookId) : nullptr;
    return pMawBook != nullptr && pMawBook->equipStat == "Book" && pMawBook->mod1 == book.mod1 ? *pMawBook : book;
}

// The school (1-10) of a spellbook that is sealed when found: the MM8 (400-498), MM7 (1202-1300) and MM6 (1902-2018)
// books, 11 a school (13 for MM6), the Arcane books (2202-2234), and a world's books by their spell; 0 for any other
// item.
int sealableBookSchool(const ItemDefinition &book)
{
    const uint32_t itemId = book.itemId;

    if (const int spell = worldBookSpell(book); spell > 0)
    {
        return isArcaneSpell(spell) ? ArcaneBookSchool : (spellTierSlot(spell) - 1) / 11 + 1;
    }

    if (itemId >= FirstArcaneBookId && itemId <= LastArcaneBookId)
    {
        return ArcaneBookSchool;
    }

    if (itemId >= 400 && itemId <= 498)
    {
        return int(itemId - 399 + 10) / 11;
    }

    if (itemId >= 1202 && itemId <= 1300)
    {
        return int(itemId - 1201 + 10) / 11;
    }

    if (itemId >= 1902 && itemId <= 2018)
    {
        return int(itemId - 1901 + 12) / 13;
    }

    return 0;
}

// The school (1-9) of a sealed spellbook, or 0.
int sealedBookSchool(const InventoryItem &item)
{
    const bool sealed = item.objectDescriptionId >= FirstSealedBookId
        && item.objectDescriptionId < FirstSealedBookId + SealedBookSchools.size()
        && item.rulesetFields.craftState != 0;
    return sealed ? int(item.objectDescriptionId - FirstSealedBookId + 1) : 0;
}

// A spellbook's place in its school, 1 (the first spell) to 11; MM6's thirteen books per school share places with their
// neighbours (getBookTier); a world's book by its spell. 0 for any other item.
int spellbookTier(const ItemDefinition &book)
{
    const uint32_t itemId = book.itemId;

    if (const int spell = worldBookSpell(book); spell > 0)
    {
        return isArcaneSpell(spell) ? spell - FirstArcaneSpell + 1 : (spellTierSlot(spell) - 1) % 11 + 1;
    }

    if (itemId >= FirstArcaneBookId && itemId <= LastArcaneBookId)
    {
        return int(itemId - FirstArcaneBookId) % 11 + 1;
    }

    if (itemId >= 400 && itemId <= 498)
    {
        return int(itemId - 400) % 11 + 1;
    }

    if (itemId >= 1202 && itemId <= 1300)
    {
        return int(itemId - 1202) % 11 + 1;
    }

    if (itemId >= 1902 && itemId <= 2018)
    {
        const int tier = int(itemId - 1902) % 13 + 1;
        return tier > 5 ? tier - 2 : tier > 3 ? tier - 1 : tier;
    }

    return 0;
}

SkillMastery sealedBookMastery(const ItemDefinition &book)
{
    const int difficulty = std::atoi(book.idRepSt.c_str());
    return difficulty >= 15 ? SkillMastery::Grandmaster
        : difficulty >= 10  ? SkillMastery::Master
        : difficulty >= 5   ? SkillMastery::Expert
                            : SkillMastery::Normal;
}
}

void MawItemRules::rollPlainItem(
    InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const ItemGenerationRequest &request) const
{
    if (const int school = sealableBookSchool(itemDefinition);
        school > 0 && request.mode != ItemGenerationMode::Shop)
    {
        item.rulesetFields.craftState = uint16_t(item.objectDescriptionId);
        item.objectDescriptionId = FirstSealedBookId + uint32_t(school - 1);
        return;
    }

    // MM6's herbs (1762-1764) are reagents too (zzAlchemy.lua reagentList).
    if (itemDefinition.equipStat != "Reagent" && itemDefinition.equipStat != "Herb")
    {
        return;
    }

    const MawGameState &state = m_rules.state();
    const double dropLevel = request.dropLevel ? double(*request.dropLevel)
        : request.mode == ItemGenerationMode::Shop ? ShopLevelShare * state.totalLevel()
                                                   : m_rules.mapDropLevel();
    const double divisor = m_rules.lootConfig().austerity ? 8 : 3;
    item.rulesetFields.dropLevel =
        uint16_t(std::clamp(int(mawRound(std::min(dropLevel, state.totalLevel()) / divisor)), 0, 2047));
}

namespace
{
struct MawQuestBoundItem
{
    uint32_t itemId = 0;
    // Any one of these quest bits or awards means its quest is done.
    std::vector<uint32_t> questBits;
    std::vector<uint32_t> awards;
};

const std::vector<MawQuestBoundItem> &mawQuestBoundItems()
{
    static const std::vector<MawQuestBoundItem> Items = {
        {516, {128}, {}},
        {539, {1540, 1541}, {}},
        {540, {1543, 1544}, {}},
        {541, {1545}, {29}},
        {1342, {1564, 1565}, {}},
        {1344, {1586, 1587, 1588, 1589}, {}},
        {2118, {}, {79}},
        {2119, {}, {57}},
    };
    return Items;
}

// The unique items that sell once a game, and the seer bit that would hand them out again (0 for none).
const std::vector<std::pair<uint32_t, uint32_t>> &mawSellOnceItems()
{
    static const std::vector<std::pair<uint32_t, uint32_t>> Items = {
        {516, 0}, {539, 199}, {540, 200}, {541, 201}, {1439, 0}, {2118, 0}, {2119, 0}, {2199, 0},
    };
    return Items;
}
}

bool MawItemRules::riftBound(const InventoryItem &item) const
{
    const MawDimensionData &data = m_rules.dimensionData();
    const uint32_t itemId = item.objectDescriptionId;
    return itemId != 0
        && (itemId == data.portalItemId()
            || (itemId == data.mapItemId() && !m_rules.state().dimensionQuest.done));
}

std::optional<std::string> MawItemRules::sellRefusal(const Party &party, const InventoryItem &item) const
{
    const uint32_t itemId = item.objectDescriptionId;

    if (riftBound(item))
    {
        return Engine::tr("That is bound to you: I cannot take it.");
    }
    const auto once = std::find_if(mawSellOnceItems().begin(), mawSellOnceItems().end(),
        [itemId](const std::pair<uint32_t, uint32_t> &entry) { return entry.first == itemId; });

    if (once != mawSellOnceItems().end() && m_rules.state().soldUniqueItems.contains(itemId))
    {
        return Engine::tr("I have already bought an item like that.");
    }

    const auto quest = std::find_if(mawQuestBoundItems().begin(), mawQuestBoundItems().end(),
        [itemId](const MawQuestBoundItem &entry) { return entry.itemId == itemId; });

    if (quest == mawQuestBoundItems().end())
    {
        return std::nullopt;
    }

    const bool done = std::any_of(quest->questBits.begin(), quest->questBits.end(),
                          [&party](uint32_t bit) { return party.campaign().hasQuestBit(bit); })
        || std::any_of(quest->awards.begin(), quest->awards.end(),
            [&party](uint32_t award) { return party.hasAward(award); });
    return done ? std::nullopt
                : std::optional<std::string>(Engine::tr(
                    "No, no -- you will still need that item. Come back once the task it is for is done."));
}

void MawItemRules::itemSold(Party &party, const InventoryItem &item) const
{
    const uint32_t itemId = item.objectDescriptionId;
    const auto once = std::find_if(mawSellOnceItems().begin(), mawSellOnceItems().end(),
        [itemId](const std::pair<uint32_t, uint32_t> &entry) { return entry.first == itemId; });

    if (once == mawSellOnceItems().end())
    {
        return;
    }

    m_rules.state().soldUniqueItems[itemId] += 1;

    // The seer would hand it out again while this bit is set.
    if (once->second != 0)
    {
        party.campaign().setQuestBit(once->second, false);
    }
}

bool MawItemRules::levelSevenGivesRareItem() const
{
    return false;
}

void MawItemRules::rollEnchantments(
    InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const ItemRollTables &tables,
    const ItemGenerationRequest &request,
    Party *pParty,
    std::mt19937 &rng) const
{
    const MawItemData &data = m_rules.itemData();
    const MawBaseItem *pBase = data.baseItem(itemDefinition.itemId);

    if (pBase == nullptr)
    {
        return;
    }

    MawGameState &state = m_rules.state();
    const MawLootConfig config = m_rules.lootConfig();
    const bool shop = request.mode == ItemGenerationMode::Shop;

    // 0.5 % of the enchantable drops outside shops become an artifact, with bad-luck protection.
    if (!shop && request.allowRareItems && !data.artifacts().empty())
    {
        if (unitDraw(rng) < mawPityChance(ArtifactChance, state.artifactPity))
        {
            const size_t index = pickLeastFound(
                data.artifacts(),
                [&state](const MawArtifact &artifact)
                {
                    const auto it = state.artifactDrops.find(artifact.itemId);
                    return artifact.dropWeight / double(1 + (it != state.artifactDrops.end() ? it->second : 0));
                },
                rng);
            const uint32_t artifactId = data.artifacts()[index].itemId;

            if (tables.items.get(artifactId) != nullptr)
            {
                state.artifactPity = 0;
                ++state.artifactDrops[artifactId];
                item = ItemGenerator::makeInventoryItem(artifactId, tables.items, request.mode);

                if (pParty != nullptr)
                {
                    pParty->campaign().markArtifactItemFound(artifactId);
                }

                return;
            }
        }

        state.artifactPity += 1;
    }

    const double dropLevel = request.dropLevel ? double(*request.dropLevel)
        : shop                                 ? ShopLevelShare * state.totalLevel()
                                               : m_rules.mapDropLevel();
    // Earn MAW's +20 Arena bonus one tier per three cleared levels (roughly 18 monster levels).
    const int arenaBonus = m_rules.currentMap() == "d42.blv" ? std::clamp((m_rules.arenaLevel() - 1) / 3, 0, 20) : 0;
    const MawDimensionRun *pRun = m_rules.dimensionRun(m_rules.currentMap());
    const int tierBonus = (pRun != nullptr ? std::max((int(pRun->power) - 28) / 2, 0) : 0)
        + arenaBonus + (request.upgradedAtCap ? 1 : 0);
    const int grade = std::clamp(request.treasureLevel, 1, 6);
    const int lootTier = mawLootTier(grade, dropLevel, request.boss, request.omnipotent, tierBonus, unitDraw(rng));

    MawRarityRollInputs rarityInputs;
    rarityInputs.lootTier = lootTier;
    rarityInputs.upgradeMultiplier =
        pRun != nullptr ? 1 + mawDimensionStrength(pRun->power, pRun->affixCount()) / 400 : 1;
    rarityInputs.difficulty = config.difficulty;
    rarityInputs.boss = request.boss;
    rarityInputs.shop = shop;
    rarityInputs.noLegendary = config.austerity;
    rarityInputs.omnipotent = request.omnipotent;
    MawRarityPity pity{state.celestialPity, state.legendaryPity, state.primordialPity};
    const MawRarity rarity = mawRollRarity(rarityInputs, pity, rng);

    // Gear nobody found (a mercenary's on offer) does not move the loot's bad-luck counters (audit ROB-2-7).
    if (!request.sparesLuck)
    {
        state.celestialPity = pity.celestial;
        state.legendaryPity = pity.legendary;
        state.primordialPity = pity.primordial;
    }

    rollRarityEnchantments(
        item, itemDefinition, tables, *pBase, lootTier, grade, request.boss, dropLevel, rarity, 0, true, rng);
}

void MawItemRules::rollEnchantmentsAtRarity(
    InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const ItemRollTables &tables,
    int dropLevel,
    MawRarity rarity,
    int legendaryAffix,
    std::mt19937 &rng) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);

    if (pBase == nullptr)
    {
        return;
    }

    constexpr int Grade = 6;
    const int lootTier = mawLootTier(Grade, double(dropLevel), true, false, 0, unitDraw(rng));
    rollRarityEnchantments(item, itemDefinition, tables, *pBase, lootTier, Grade, true, double(dropLevel), rarity,
        legendaryAffix, false, rng);
}

void MawItemRules::rollRarityEnchantments(
    InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const ItemRollTables &tables,
    const MawBaseItem &base,
    int lootTier,
    int grade,
    bool boss,
    double dropLevel,
    MawRarity rarity,
    int legendaryAffix,
    bool countFind,
    std::mt19937 &rng) const
{
    MawGameState &state = m_rules.state();
    const MawLootConfig config = m_rules.lootConfig();
    const MawStrengthRange powerRange = mawItemPowerRange(rarity);
    const int itemPower = mawItemPower(int(dropLevel), rarity, uniform(rng, powerRange.minimum, powerRange.maximum));
    ItemRulesetFields &fields = item.rulesetFields;
    fields.lootRarity = uint8_t(rarity);
    fields.ancientTier = rarity == MawRarity::Ancient ? 1
        : rarity == MawRarity::Primordial || rarity == MawRarity::Celestial ? 2
                                                                            : 0;
    fields.itemPower = uint16_t(itemPower);
    // The stored level is floored, as MAW's bit encoding does (zMaw_ItemBits.lua:160).
    fields.dropLevel = uint16_t(std::clamp(int(std::floor(dropLevel)), 0, 2047));

    const bool ring = itemDefinition.equipStat == "Ring";
    const MawStrengthRange strengthRange = mawEnchantStrengthRange(rarity);
    const auto rollStrength = [&]()
    {
        return mawEnchantStrength(
            lootTier, rarity, uniform(rng, strengthRange.minimum, strengthRange.maximum), config);
    };
    int type1 = 0;
    int strength1 = 0;
    int type2 = 0;
    int strength2 = 0;

    if (rarity >= MawRarity::Uncommon)
    {
        type1 = rollEnchantType(ring, rng);
        strength1 = rollStrength();

        // A tenth of first enchantments raise a skill. Both 22 and 23 now raise Armsmaster.
        if (uniform(rng, 1, 10) == 10)
        {
            type1 = uniform(rng, FirstSkillEnchant, LastSkillEnchant);
            const std::string skill = canonicalSkillName(itemDefinition.skillGroup);

            if (type1 == UnarmedEnchant && isWeapon(itemDefinition) && skill != "Staff" && skill != "Club")
            {
                type1 = ArmsmasterEnchant;
            }
        }
    }

    if (rarity >= MawRarity::Rare)
    {
        type2 = uniform(rng, 1, 10);
        strength2 = rollStrength();

        // The two enchantments differ: the first is rolled again within its group.
        while (type1 == type2)
        {
            type1 = isResistanceEnchant(type1) ? uniform(rng, FirstResistanceEnchant, LastResistanceEnchant)
                                               : uniform(rng, 1, 10);
        }
    }

    const double multiplier = mawEnchantSlotMultiplier(itemDefinition, base);

    if (type1 != 0)
    {
        if (isSkillEnchant(type1))
        {
            strength1 = int(std::ceil(std::max(std::sqrt(double(strength1)), strength1 / 10.0)));
        }

        strength1 = int(std::ceil(strength1 * multiplier));
        item.standardEnchantId = uint16_t(type1);
        item.standardEnchantPower = uint16_t(std::min(strength1, 65535));
    }

    if (type2 != 0)
    {
        strength2 = std::min(int(std::floor(strength2 * multiplier)), 65535);

        // Within one of the first, also a skill enchantment's, it takes the first's strength (IT:1296-1299).
        if (std::abs(strength2 - strength1) <= 1)
        {
            strength2 = strength1;
        }

        fields.secondStandardEnchantId = uint16_t(type2);
        fields.secondStandardEnchantPower = uint16_t(strength2);
    }

    if (rarity >= MawRarity::Legendary && legendaryAffix != 0)
    {
        fields.legendaryAffixId = uint16_t(legendaryAffix);
    }
    else if (rarity >= MawRarity::Legendary)
    {
        std::vector<int> affixes;

        for (int affix = MawFirstLegendaryAffix; affix < MawFirstLegendaryAffix + MawLegendaryAffixCount; ++affix)
        {
            affixes.push_back(affix);
        }

        const size_t index = pickLeastFound(
            affixes,
            [&state](int affix)
            {
                const auto it = state.legendaryAffixDrops.find(uint32_t(affix));
                return 1.0 / (1 + (it != state.legendaryAffixDrops.end() ? it->second : 0));
            },
            rng);
        fields.legendaryAffixId = uint16_t(affixes[index]);

        if (countFind)
        {
            ++state.legendaryAffixDrops[uint32_t(affixes[index])];
        }
    }

    if (rarity >= MawRarity::Epic)
    {
        // The special comes from the pool of the drop's grade (MAW's SPCITEMS level groups); only bosses reach the
        // strongest one.
        const int pool = std::clamp(grade, 3, boss ? 6 : 5);
        const std::optional<uint16_t> special =
            ItemEnchantRuntime::chooseSpecialEnchantId(itemDefinition, tables.specialEnchants, pool, rng);
        uint16_t specialId = special.value_or(0);
        int melee = 0;
        int caster = 0;

        for (int type : {type1, type2})
        {
            melee += type == 1 || type == 5 ? 1 : 0;
            caster += type == 2 || type == 3 ? 1 : 0;
        }

        if (melee > caster)
        {
            specialId = specialId == AscensionSpecial ? DragonSpecial
                : specialId == LichSpecial            ? DarknessSpecial
                                                      : specialId;
        }
        else if (caster > melee)
        {
            specialId = specialId == DragonSpecial ? AscensionSpecial
                : specialId == DarknessSpecial     ? LichSpecial
                                                   : specialId;
        }

        // Legendary 19 strengthens enchantment damage, so its special is one that deals some.
        if (fields.legendaryAffixId == uint16_t(LegendaryAffix::EnchantDamage))
        {
            specialId = specialId == LichSpecial ? AscensionSpecial
                : specialId == DarknessSpecial   ? DragonSpecial
                                                 : specialId;
        }

        item.specialEnchantId = specialId;
    }
}

InventoryItem MawItemRules::celestialAtLevel(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    int wearerLevel) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);

    if (pBase == nullptr || MawRarity(item.rulesetFields.lootRarity) != MawRarity::Celestial)
    {
        return item;
    }

    const MawLootConfig config = m_rules.lootConfig();
    const double tier = celestialLevel(wearerLevel) / 11 + 5;
    const double strength =
        mawRound(std::ceil(mawEnchantStrengthCurve(tier, config.austerity) * config.enchantPower) * 1.25
            * mawEnchantSlotMultiplier(itemDefinition, *pBase));
    InventoryItem scaled = item;
    scaled.rulesetFields.itemPower = uint16_t(celestialPower(wearerLevel));
    const auto power = [strength](int type)
    {
        return uint16_t(std::min(isSkillEnchant(type) ? mawRound(strength / 10) : strength, 65535.0));
    };
    scaled.standardEnchantPower = power(item.standardEnchantId);
    scaled.rulesetFields.secondStandardEnchantPower = power(item.rulesetFields.secondStandardEnchantId);
    return scaled;
}

double MawItemRules::celestialLevel(int wearerLevel) const
{
    const bool madness = m_rules.options().challengeMode == RulesetChallengeMode::BeyondMadness;
    const double level = std::min(double(wearerLevel), 1.2 * m_rules.state().totalLevel());
    return std::clamp(level, 0.0, double(madness ? MadnessCelestialLevelCap : CelestialLevelCap));
}

int MawItemRules::celestialPower(int wearerLevel) const
{
    return mawCelestialItemPower(celestialLevel(wearerLevel));
}

std::optional<MawWeaponDamage> MawItemRules::weaponDamage(
    const ItemDefinition &itemDefinition,
    const ItemRulesetFields &fields,
    int wearerLevel) const
{
    const MawItemData &data = m_rules.itemData();
    const double quality = 1 + fields.qualityPercent / 100.0;

    if (const MawArtifact *pArtifact = data.artifact(itemDefinition.itemId))
    {
        // An artifact is a top-rung weapon of its kind at the party's level.
        return pArtifact->base == MawArtifact::Base::Weapon
            ? std::optional<MawWeaponDamage>(mawWeaponDamage(m_rules.state().totalLevel(), pArtifact->twoHanded,
                pArtifact->rung, pArtifact->diceCount, quality * pArtifact->strength))
            : std::nullopt;
    }

    const MawBaseItem *pBase = data.baseItem(itemDefinition.itemId);

    if (pBase == nullptr || pBase->diceCount <= 0)
    {
        return std::nullopt;
    }

    const double bolt = itemDefinition.hasContentFlag("ScatterBlaster") ? ScatterBoltShare : 1;
    const double scale = quality * pBase->strength * bolt;

    if (MawRarity(fields.lootRarity) == MawRarity::Celestial)
    {
        // A Celestial item grows with its wearer at the Primordial rate.
        return mawWeaponDamageAtPower(
            celestialPower(wearerLevel), pBase->twoHanded, pBase->rung, pBase->diceCount, scale);
    }

    return mawWeaponDamage(fields.itemPower * 5.0, pBase->twoHanded, pBase->rung, pBase->diceCount, scale);
}

std::optional<int> MawItemRules::weaponGuardBase(
    const ItemDefinition &itemDefinition,
    const ItemRulesetFields &fields,
    int wearerLevel) const
{
    // The weapon's flat damage row, quality included (GetWeaponDamageRows, MAW 03700aea).
    const std::optional<MawWeaponDamage> damage = weaponDamage(itemDefinition, fields, wearerLevel);
    return damage ? std::optional<int>(int(mawRound(damage->bonus))) : std::nullopt;
}

std::optional<int> MawItemRules::armorClass(
    const ItemDefinition &itemDefinition,
    const ItemRulesetFields &fields,
    int wearerLevel) const
{
    const MawItemData &data = m_rules.itemData();
    const double quality = 1 + fields.qualityPercent / 100.0;

    if (const MawArtifact *pArtifact = data.artifact(itemDefinition.itemId))
    {
        if (pArtifact->base == MawArtifact::Base::Weapon)
        {
            return std::nullopt;
        }

        const int power = pArtifact->base == MawArtifact::Base::Armor
            ? mawItemPowerForLevel(m_rules.state().totalLevel())
            : 0;
        return mawArmorClass(
            pArtifact->printedArmorClass, pArtifact->referenceArmorClass, power, quality * pArtifact->strength);
    }

    const MawBaseItem *pBase = data.baseItem(itemDefinition.itemId);

    if (pBase == nullptr || pBase->diceCount > 0)
    {
        return std::nullopt;
    }

    const int itemPower =
        MawRarity(fields.lootRarity) == MawRarity::Celestial ? celestialPower(wearerLevel) : fields.itemPower;
    return mawArmorClass(pBase->baseArmorClass, pBase->referenceArmorClass, itemPower, quality * pBase->strength);
}

std::optional<ItemBaseStats> MawItemRules::baseStats(
    const ItemDefinition &itemDefinition,
    const ItemRulesetFields &fields,
    int wearerLevel) const
{
    const MawItemData &data = m_rules.itemData();

    if (data.artifact(itemDefinition.itemId) == nullptr && data.baseItem(itemDefinition.itemId) == nullptr)
    {
        return std::nullopt;
    }

    ItemBaseStats stats;

    if (const std::optional<MawWeaponDamage> damage = weaponDamage(itemDefinition, fields, wearerLevel))
    {
        stats.attackBonus = damage->shownBonus;
        stats.minimumDamage = damage->minimum;
        stats.maximumDamage = damage->maximum;
    }

    stats.armorClass = armorClass(itemDefinition, fields, wearerLevel).value_or(0);
    return stats;
}

MawArtifactBonuses MawItemRules::artifactBonuses(
    const MawArtifact &artifact, const ItemDefinition &itemDefinition, const ItemRulesetFields &fields) const
{
    const MawLootConfig config = m_rules.lootConfig();
    const double level = m_rules.state().totalLevel();
    const double lootTier = level / 15 + std::min(1 + level / 15, 6.0);
    const double unit = mawEnchantStrengthCurve(lootTier, config.austerity) * config.enchantPower;
    const bool ring = itemDefinition.equipStat == "Ring";
    const double quality = 1 + fields.qualityPercent / 100.0;
    static const std::array<const char *, 16> StatNames = {
        "Might", "Intellect", "Personality", "Endurance", "Accuracy", "Speed", "Luck", "HP", "SP",
        "ArmorClass", "FireResistance", "AirResistance", "WaterResistance", "EarthResistance",
        "MindResistance", "BodyResistance",
    };
    const auto statType = [](const std::string &name)
    {
        const auto it = std::find(StatNames.begin(), StatNames.end(), name);
        return it != StatNames.end() ? int(it - StatNames.begin()) + 1 : 0;
    };
    MawArtifactBonuses bonuses;

    for (const auto &[name, coefficient] : artifact.stats)
    {
        const int type = statType(name);
        const int amount = int(mawRound(coefficient * unit * artifact.slotMultiplier));
        const int read = mawEnchantReadPower(type, amount, false, artifact.slotMultiplier, ring);
        bonuses.stats.emplace_back(type, read > 0 ? int(mawRound(read * quality)) : read);
    }

    const double skillUnit = std::ceil(std::max(std::sqrt(unit), unit / 10)) * artifact.slotMultiplier;

    for (const auto &[name, coefficient] : artifact.skills)
    {
        bonuses.skills.emplace_back(name, int(mawRound(coefficient * skillUnit)));
    }

    for (const auto &[name, amount] : artifact.flat)
    {
        bonuses.flat.emplace_back(statType(name), int(mawRound(amount)));
    }

    return bonuses;
}

void MawItemRules::applyEquippedEnchantEffects(
    const ItemDefinition &itemDefinition,
    const EquippedItemRuntimeState &runtimeState,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    const Character &wearer,
    Character &bonuses) const
{
    const CharacterStatBonuses before = bonuses.magicalBonuses;
    const auto itemSkill = [&bonuses](const char *pName)
    {
        const auto it = bonuses.itemSkillBonuses.find(pName);
        return it != bonuses.itemSkillBonuses.end() ? it->second : 0;
    };
    const int dodgingBefore = itemSkill("Dodging");
    const int unarmedBefore = itemSkill("Unarmed");
    applyItemEffects(itemDefinition, runtimeState, pStandardTable, pSpecialTable, wearer, bonuses);

    if (!mawIsDragon(wearer))
    {
        return;
    }

    // A dragon-race wearer's items count three times over (zzMaw-Items.lua:3002-3014), in a solo run too (the user
    // reverted the solo run's 2.5 times on 2026-11-15).
    constexpr double extraShares = 2.0;

    // Its Dodging and Unarmed additions too, the dragon's Scales and Fangs, still within twice the trained skill
    // (IT:3003-3015).
    for (const auto &[pName, old] : {std::pair{"Dodging", dodgingBefore}, std::pair{"Unarmed", unarmedBefore}})
    {
        const int added = itemSkill(pName) - old;
        const int room = std::max(0, learnedSkillLevel(wearer, pName) - itemSkill(pName));

        if (added > 0 && room > 0)
        {
            bonuses.itemSkillBonuses[pName] += std::min(int(std::lround(extraShares * added)), room);
        }
    }

    // The items' stats, hit points, armour and resistances.
    CharacterStatBonuses &after = bonuses.magicalBonuses;
    const auto triple = [extraShares](int &value, int old)
    {
        value += int(std::lround(extraShares * (value - old)));
    };

    for (int CharacterStatBonuses::*pField : {&CharacterStatBonuses::might, &CharacterStatBonuses::intellect,
             &CharacterStatBonuses::personality, &CharacterStatBonuses::endurance, &CharacterStatBonuses::speed,
             &CharacterStatBonuses::accuracy, &CharacterStatBonuses::luck, &CharacterStatBonuses::maxHealth,
             &CharacterStatBonuses::maxSpellPoints, &CharacterStatBonuses::armorClass})
    {
        triple(after.*pField, before.*pField);
    }

    for (int CharacterResistanceSet::*pField : {&CharacterResistanceSet::fire, &CharacterResistanceSet::air,
             &CharacterResistanceSet::water, &CharacterResistanceSet::earth, &CharacterResistanceSet::mind,
             &CharacterResistanceSet::body})
    {
        triple(after.resistances.*pField, before.resistances.*pField);
    }
}

void MawItemRules::applyItemEffects(
    const ItemDefinition &itemDefinition,
    const EquippedItemRuntimeState &runtimeState,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    const Character &wearer,
    Character &bonuses) const
{
    if (runtimeState.broken)
    {
        return;
    }

    // Legendaries 25 and 33 share the same twice-trained-rank ceiling as other skill bonuses.
    if (legendaryCarrier(wearer, LegendaryAffix::Ascension) == &runtimeState)
    {
        addCappedSkillBonus(bonuses, wearer, "Learning", 10);
    }

    if (legendaryCarrier(wearer, LegendaryAffix::MeleeSkills) == &runtimeState)
    {
        for (const char *pSkill : {"Staff", "Sword", "Dagger", "Axe", "Spear", "Mace"})
        {
            addCappedSkillBonus(bonuses, wearer, pSkill, 10);
        }
    }

    const MawItemData &data = m_rules.itemData();
    const MawLootConfig config = m_rules.lootConfig();

    if (const MawArtifact *pArtifact = data.artifact(itemDefinition.itemId))
    {
        // The artifact keeps its powers but its stats and skills follow its budget at the party's level.
        const CharacterStatBonuses statsBefore = bonuses.magicalBonuses;
        const std::unordered_map<std::string, int> skillsBefore = bonuses.itemSkillBonuses;
        applyStandardItemEffects(itemDefinition, runtimeState, pStandardTable, pSpecialTable, bonuses);

        // A world's artifact with its own effects (MM9's: MawArtifact::ownEffects) keeps what its item gives whole.
        if (!pArtifact->ownEffects)
        {
            // MAW's buffs for these artifacts (artifactBuffs, zzzMaw_Artifacts.lua:735-749): Excalibur's Bless adds 3
            // attack, not Standard's skill-scaled amount; Galahad's and Pellinore's Stoneskin 20 armour.
            constexpr uint32_t Excalibur = 2023;
            constexpr uint32_t Galahad = 2026;
            constexpr uint32_t Pellinore = 2027;
            const int attackCap = itemDefinition.itemId == Excalibur ? 3 : std::numeric_limits<int>::max();
            const int meleeAttack = statsBefore.meleeAttack
                + std::min(bonuses.magicalBonuses.meleeAttack - statsBefore.meleeAttack, attackCap);
            const int rangedAttack = statsBefore.rangedAttack
                + std::min(bonuses.magicalBonuses.rangedAttack - statsBefore.rangedAttack, attackCap);
            const int meleeDamage = bonuses.magicalBonuses.meleeDamage;
            const int rangedDamage = bonuses.magicalBonuses.rangedDamage;
            bonuses.magicalBonuses = statsBefore;
            bonuses.magicalBonuses.meleeAttack = meleeAttack;
            bonuses.magicalBonuses.rangedAttack = rangedAttack;
            bonuses.magicalBonuses.meleeDamage = meleeDamage;
            bonuses.magicalBonuses.rangedDamage = rangedDamage;
            bonuses.magicalBonuses.armorClass +=
                itemDefinition.itemId == Galahad || itemDefinition.itemId == Pellinore ? 20 : 0;
            bonuses.itemSkillBonuses = skillsBefore;

            // The enchantment a Special artifact is named for (Sun Cloak "of Light Magic", Minotaur's Axe "of Might")
            // acts at item power 0: MAW gives every worn item its own (collectEnchant, collectEquipEffects).
            if (runtimeState.specialEnchantId != 0)
            {
                applyMawSpecial(bonuses, wearer, runtimeState.specialEnchantId, 0, false, pSpecialTable);
            }

            if (runtimeState.standardEnchantId != 0)
            {
                addBaseEnchant(bonuses, wearer, runtimeState.standardEnchantId, runtimeState.standardEnchantPower,
                    wears(wearer, LegendaryAffix::EnchantEcho));
            }
        }

        if (itemDefinition.itemId == 1332)
        {
            bonuses.magicalConditionImmunities.set();
        }

        const MawArtifactBonuses budget = artifactBonuses(*pArtifact, itemDefinition, runtimeState.rulesetFields);

        // The budget's resistances are flat resistances, whole, as its other stats (collectArtifactBonuses, MAW
        // 79c5a83a; until then they were resistance enchantments, the best per element).
        for (const auto &[type, amount] : budget.stats)
        {
            ItemEnchantRuntime::applyStandardEnchantBonus(bonuses, StandardItemEnchantKind(type), amount);
        }

        for (const auto &[type, amount] : budget.flat)
        {
            ItemEnchantRuntime::applyStandardEnchantBonus(bonuses, StandardItemEnchantKind(type), amount);
        }

        for (const auto &[skillName, amount] : budget.skills)
        {
            const std::string name = canonicalSkillName(skillName);
            const int room = std::max(0, learnedSkillLevel(wearer, name) - bonuses.itemSkillBonuses[name]);

            if (std::min(amount, room) > 0)
            {
                bonuses.itemSkillBonuses[name] += std::min(amount, room);
            }
        }

        // Its schools gain half the trained skill, up to twice the skill in all (zzMaw-Items.lua:2587-2611).
        for (const std::string &school : pArtifact->spellBonus)
        {
            addCappedSkillBonus(bonuses, wearer, school, learnedSkillLevel(wearer, school) / 2);
        }

        return;
    }

    const MawBaseItem *pBase = data.baseItem(itemDefinition.itemId);

    const ItemRulesetFields &fields = runtimeState.rulesetFields;
    const bool celestial = MawRarity(fields.lootRarity) == MawRarity::Celestial;
    applyStandardItemEffects(itemDefinition, runtimeState, pStandardTable, pSpecialTable, bonuses);

    if (pBase == nullptr)
    {
        if (const StandardItemEnchantEntry *pEntry = runtimeState.standardEnchantId != 0 && pStandardTable != nullptr
                ? pStandardTable->get(runtimeState.standardEnchantId)
                : nullptr)
        {
            // A skill enchantment (Clanker's Amulet "of Alchemy") at most doubles the trained skill here too: MAW's
            // GetSkill caps every item's.
            addBaseEnchant(bonuses, wearer, int(pEntry->kind), std::max(1, int(runtimeState.standardEnchantPower)),
                wears(wearer, LegendaryAffix::EnchantEcho));
        }

        applyMawSpecial(bonuses, wearer, runtimeState.specialEnchantId, fields.itemPower, celestial, pSpecialTable);
        return;
    }

    // The item's own effects as Standard has them; the enchantments MAW's way.
    applyMawSpecial(bonuses, wearer, runtimeState.specialEnchantId,
        celestial ? celestialPower(int(wearer.level)) : fields.itemPower, celestial, pSpecialTable);

    const bool ring = itemDefinition.equipStat == "Ring";
    const double multiplier = readSlotMultiplier(itemDefinition, *pBase);
    const bool echo = wears(wearer, LegendaryAffix::EnchantEcho);
    const double resistanceMultiplier = wears(wearer, LegendaryAffix::ResistanceEnchants) ? 1.5 : 1;
    int power1 = runtimeState.standardEnchantPower;
    int power2 = fields.secondStandardEnchantPower;

    if (celestial)
    {
        // A Celestial item's enchantments are those of a Primordial one at its wearer's level, past the curve's top.
        InventoryItem stored;
        stored.standardEnchantId = runtimeState.standardEnchantId;
        stored.rulesetFields = fields;
        const InventoryItem scaled = celestialAtLevel(stored, itemDefinition, int(wearer.level));
        power1 = scaled.standardEnchantPower;
        power2 = scaled.rulesetFields.secondStandardEnchantPower;
    }

    const auto applyEnchant = [&](int type, int power, bool first)
    {
        if (type == 0)
        {
            return;
        }

        const double value = readEnchantment(type, power, first, itemDefinition, *pBase, ring);

        // Resistance enchantments stay apart from the resistances: the best per element cuts damage on its own
        // (IT:2740-2750, zzMaw-Stats.lua:1108-1131).
        if (isResistanceEnchant(type))
        {
            int &best = resistanceField(bonuses.itemResistanceEnchants, type);
            best = std::max(best, int(mawRound(value * resistanceMultiplier)));
            return;
        }

        addBaseEnchant(bonuses, wearer, type, int(mawRound(value)), echo);
    };

    applyEnchant(runtimeState.standardEnchantId, power1, true);
    applyEnchant(fields.secondStandardEnchantId, power2, false);
}

ItemWield MawItemRules::wield(const Character &character, const ItemDefinition &itemDefinition) const
{
    ItemWield wield = ItemRules::wield(character, itemDefinition);
    const std::string skill = canonicalSkillName(itemDefinition.skillGroup);
    const CharacterSkill *pAxe = character.findSkill("Axe");
    const SkillMastery axe = pAxe != nullptr ? pAxe->mastery : SkillMastery::None;
    constexpr uint32_t Minotaur = 3;
    constexpr uint32_t Dwarf = 9;
    constexpr uint32_t Lizardfolk = 11;

    if (skill == "Sword" && mawClassLine(character.className) == "seraphim")
    {
        wield.twoHanded = false;
        wield.offHand = false;
    }
    else if ((skill == "Axe" || mawIsHalberd(itemDefinition))
        && (character.raceId == Dwarf || character.raceId == Minotaur))
    {
        if (!wield.twoHanded)
        {
            wield.offHand = axe >= SkillMastery::Expert;
        }
        else if (character.raceId == Minotaur)
        {
            wield.twoHanded = false;
            wield.offHand = axe >= SkillMastery::Master;
        }
    }
    else if (skill == "Spear" && character.raceId == Lizardfolk)
    {
        // The Lizardfolk's answer to the Minotaur's axes: a spear in each hand from Expert, and a halberd held in one
        // hand (and so in either) from Master. GameMechanics::resolveCharacterEquipPlan lets such a spear pair with
        // a main-hand spear below Master, which otherwise needs both hands.
        const CharacterSkill *pSpear = character.findSkill("Spear");
        const SkillMastery spear = pSpear != nullptr ? pSpear->mastery : SkillMastery::None;

        if (!wield.twoHanded)
        {
            wield.offHand = spear >= SkillMastery::Expert;
        }
        else if (spear >= SkillMastery::Master)
        {
            wield.twoHanded = false;
            wield.offHand = true;
        }
    }

    // The class's own weapon rules (the Barbarian's two-handers, the Jarl's off-hand mace) over the race rules above.
    ClassWeapons::applyWield(character, itemDefinition, wield);
    return wield;
}

std::string MawItemRules::weaponSkill(const Character &character, const ItemDefinition &itemDefinition) const
{
    return mawWeaponSkill(character, itemDefinition);
}

int MawItemRules::levelRequirement(const ItemDefinition &itemDefinition, const ItemRulesetFields &fields) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);

    if (pBase == nullptr)
    {
        return 0;
    }

    if (MawRarity(fields.lootRarity) == MawRarity::Celestial)
    {
        return 1;
    }

    const MawModelConfig config = mawModelConfig(m_rules.options(), 5);
    MawLevelRequirementRules rules;
    rules.nightmare = config.difficulty >= 6;
    rules.doom = config.doomMode;
    rules.insanity = config.insanityMode;
    return mawLevelRequirement(fields.dropLevel, pBase->rung, rules);
}

double MawItemRules::fullValue(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const MawBaseItem &,
    const SpecialItemEnchantTable *pSpecialTable) const
{
    MawValueInputs inputs;
    inputs.baseValue = itemDefinition.value;
    inputs.itemPower = item.rulesetFields.itemPower;
    inputs.enchant1Type = item.standardEnchantId;
    inputs.enchant1Strength = item.standardEnchantPower;
    inputs.enchant2Type = item.rulesetFields.secondStandardEnchantId;
    inputs.enchant2Strength = item.rulesetFields.secondStandardEnchantPower;
    inputs.legendary = item.rulesetFields.legendaryAffixId != 0;

    if (item.specialEnchantId != 0 && pSpecialTable != nullptr)
    {
        if (const SpecialItemEnchantEntry *pEntry = pSpecialTable->get(item.specialEnchantId))
        {
            inputs.specialValue = pEntry->priceModifier.amount;
            inputs.specialScales = mawSpecialStats(item.specialEnchantId) != nullptr;
        }
    }

    return mawItemValue(inputs);
}

int MawItemRules::itemValue(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    int minimumValue) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);

    // A sealed spellbook is worth its book.
    if (const ItemDefinition *pBook = sealedBookSchool(item) > 0 && m_rules.itemTable() != nullptr
                ? m_rules.itemTable()->get(item.rulesetFields.craftState)
                : nullptr;
        pBook != nullptr)
    {
        InventoryItem book = item;
        book.objectDescriptionId = pBook->itemId;
        book.rulesetFields.craftState = 0;
        return ItemRules::itemValue(
            book, pricedBook(*pBook, m_rules.itemTable()), pStandardTable, pSpecialTable, minimumValue);
    }

    if (worldBookSpell(itemDefinition) > 0)
    {
        return ItemRules::itemValue(
            item, pricedBook(itemDefinition, m_rules.itemTable()), pStandardTable, pSpecialTable, minimumValue);
    }

    if (pBase == nullptr || item.temporaryBonusRemainingSeconds > 0.0f)
    {
        return ItemRules::itemValue(item, itemDefinition, pStandardTable, pSpecialTable, minimumValue);
    }

    return std::max(minimumValue, mawRoundPrice(fullValue(item, itemDefinition, *pBase, pSpecialTable) * SellShare));
}

int MawItemRules::shopBuyValue(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);
    const MawCraftingData &crafting = m_rules.craftingData();

    // Road to Insanity: spellbooks cost 5, 10 or 20 times as much in shops from the 5th, 8th and 11th of their school
    // (zzMaw-Items.lua:2306-2324).
    if (const int tier = spellbookTier(itemDefinition);
        tier > 0 && mawModelConfig(m_rules.options(), 5).insanityMode)
    {
        const int multiplier = tier == 11 ? 20 : tier >= 8 ? 10 : tier >= 5 ? 5 : 1;
        return ItemRules::shopBuyValue(item, itemDefinition, pStandardTable, pSpecialTable) * multiplier;
    }

    // Crafting materials have buy prices of their own (reagentPrices).
    if (const int tier = crafting.gemTier(itemDefinition.itemId); tier > 0)
    {
        return crafting.gemShopPrice(tier);
    }

    if (const MawCraftMaterial *pMaterial = crafting.material(itemDefinition.itemId);
        pMaterial != nullptr && pMaterial->shopPrice > 0)
    {
        return pMaterial->shopPrice;
    }

    if (pBase == nullptr)
    {
        return ItemRules::shopBuyValue(item, itemDefinition, pStandardTable, pSpecialTable);
    }

    const int enchantCount = (item.standardEnchantId != 0 ? 1 : 0)
        + (item.rulesetFields.secondStandardEnchantId != 0 ? 1 : 0) + (item.specialEnchantId != 0 ? 1 : 0);
    const MawRarity rarity = MawRarity(item.rulesetFields.lootRarity);
    const bool ancientTier = rarity == MawRarity::Ancient || rarity == MawRarity::Primordial;
    return std::max(1, mawRoundPrice(mawShopBuyValue(
        fullValue(item, itemDefinition, *pBase, pSpecialTable), enchantCount, ancientTier)));
}

std::string MawItemRules::displayName(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable) const
{
    // Austerity renames the potions it takes out of the recipes, without blocking them (zzAlchemy.lua:22-36).
    const uint32_t itemId = itemDefinition.itemId;

    if (m_rules.options().challengeMode == RulesetChallengeMode::Austerity
        && ((itemId >= 232 && itemId <= 237) || (itemId >= 252 && itemId <= 256) || (itemId >= 261 && itemId <= 263)))
    {
        return Engine::tr("Potion Deleted in Austerity");
    }

    // A dimension map is named after its map (Tooltip.lua tooltipMapLevel).
    if (const MapStatsEntry *pMap = dimensionMapTarget(item))
    {
        return Engine::tr("{map} Map", {{"map", Engine::localize(pMap->name)}});
    }

    // The dimensional portal is named after the rift's map.
    if (const MapStatsEntry *pMap = openRiftMap(itemId))
    {
        return Engine::tr("Portal to the rift in {map}", {{"map", Engine::localize(pMap->name)}});
    }

    if (m_rules.itemData().baseItem(itemDefinition.itemId) == nullptr)
    {
        return ItemRules::displayName(item, itemDefinition, pStandardTable, pSpecialTable);
    }

    // The special's name wins over the base enchantment's suffix.
    InventoryItem named = item;

    if (named.specialEnchantId != 0)
    {
        named.standardEnchantId = 0;
    }

    std::string name = ItemRuntime::identifiedDisplayName(named, itemDefinition, pStandardTable, pSpecialTable);
    const MawRarity rarity = MawRarity(item.rulesetFields.lootRarity);

    if (rarity >= MawRarity::Ancient)
    {
        name = Engine::tr("{rarity} {item}", {{"rarity", Engine::tr(mawRarityName(rarity))}, {"item", name}});
    }

    return name;
}

std::string MawItemRules::specialText(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    const Character *pViewer) const
{
    // An artifact named for a special enchantment (Sun Cloak "of Light Magic") tells what it gives at item power 0, the
    // damage ones at the party's level (applyItemEffects, weaponLevelDamage).
    const MawArtifact *pArtifact = m_rules.itemData().artifact(itemDefinition.itemId);
    const bool namedArtifact = pArtifact != nullptr && !pArtifact->ownEffects && item.specialEnchantId != 0;

    if (!namedArtifact && m_rules.itemData().baseItem(itemDefinition.itemId) == nullptr)
    {
        return ItemInspectLine::enchantment(item, pStandardTable, pSpecialTable).text;
    }

    // Carnage tells the least share of the shot each monster of a crowd takes: 40 %, less on the denser difficulties;
    // a lone monster takes it whole (checktext[3], MAW 96daa328).
    if (const SpecialItemEnchantEntry *pEntry =
            pSpecialTable != nullptr ? pSpecialTable->get(item.specialEnchantId) : nullptr;
        pEntry != nullptr && pEntry->kind == SpecialItemEnchantKind::Carnage)
    {
        const double share = MawCarnageDamageMultiplier
            * mawDensityAreaMultiplier(mawModelConfig(m_rules.options(), 5).difficulty) * 100;
        std::ostringstream percent;
        percent << mawRound(share * 10) / 10;
        return Engine::tr(
            "Explosive Impact! (full damage to a single target, split among more targets, at least {percent}% each)",
            {{"percent", percent.str()}});
    }

    // A damage enchantment shows the range it rolls at the item's level; stat, school and Meditation specials their
    // numbers at the item's power (checktext, IT:1801-1890).
    const int itemPower = namedArtifact ? 0 : item.rulesetFields.itemPower;
    const bool celestial = !namedArtifact && MawRarity(item.rulesetFields.lootRarity) == MawRarity::Celestial;

    if (const MawDamageEnchant *pEnchant = mawDamageEnchant(item.specialEnchantId))
    {
        MawBalanceModel &model = m_rules.model(1);
        const double damageLevel = namedArtifact ? m_rules.state().totalLevel() : itemPower * 5.0;
        const double levelDamage = pEnchant->spellOnly && !model.config().austerity
            ? model.spellHit(damageLevel) * MawBalanceModel::SpellEnchantShare
                * (isTwoHanded(itemDefinition) ? 2 : 1)
            : model.weaponLevelDamage(damageLevel, isTwoHanded(itemDefinition), 0, celestial);
        const MawEnchantRange range = mawEnchantDamageRange(levelDamage,
            pEnchant->minimum, pEnchant->maximum, pEnchant->coefficient, isTwoHanded(itemDefinition));
        // The viewer's Legendary 19 is in the range (GetLegendary19Mult, IT:1817-1826).
        const double legendary = pViewer != nullptr && mawWearsLegendaryAffix(*pViewer, 19) ? 1.5 : 1;
        const int low = int(std::floor(range.minimum * legendary));
        const int high = int(std::floor(range.maximum * legendary));
        const std::string amount = std::to_string(low) + (high != low ? "-" + std::to_string(high) : std::string());
        const std::string_view kind = pEnchant->type == CombatDamageType::Water ? Engine::trNoop("Cold")
            : pEnchant->type == CombatDamageType::Air                         ? Engine::trNoop("Electrical")
            : pEnchant->type == CombatDamageType::Body                        ? Engine::trNoop("Body")
                                                                               : Engine::trNoop("Fire");

        if (pEnchant->spellOnly)
        {
            return Engine::tr("Adds {amount} to spell damage and +{intellect} Intellect and personality.",
                {{"amount", amount}, {"intellect", mawSpecialStatAmount(39, 0, itemPower, celestial)}});
        }

        if (pEnchant->weaponOnly)
        {
            return Engine::tr(itemDefinition.equipStat == "Missile"
                    ? "Adds {amount} points of Fire damage to Bow attacks and +{might} Might."
                    : "Adds {amount} points of Fire damage to Melee attacks and +{might} Might.",
                {{"amount", amount}, {"might", mawSpecialStatAmount(46, 0, itemPower, celestial)}});
        }

        return Engine::tr("Adds {amount} points of {kind} damage.", {{"amount", amount}, {"kind", Engine::tr(kind)}});
    }

    if (const std::optional<std::string> text = mawSpecialText(item.specialEnchantId, itemPower, celestial))
    {
        return *text;
    }

    // Shadow's Mask "Thieves'" and Lady Carmine's Dagger "Assassins'" among them: no promise of what they do not give.
    if (std::find(SpecialsWithoutEffect.begin(), SpecialsWithoutEffect.end(), item.specialEnchantId)
        != SpecialsWithoutEffect.end())
    {
        return {};
    }

    InventoryItem special = item;
    special.standardEnchantId = 0;
    return ItemInspectLine::enchantment(special, pStandardTable, pSpecialTable).text;
}

bool MawItemRules::inventorySearch() const
{
    return true;
}

std::optional<uint32_t> MawItemRules::nameColor(const InventoryItem &item) const
{
    switch (mawNameRarity(item, m_rules.itemData()))
    {
        case MawRarity::Uncommon:
            return SingleEnchantColor;
        case MawRarity::Rare:
            return DoubleEnchantColor;
        case MawRarity::Epic:
            return 0xa335ee;
        case MawRarity::Ancient:
            return 0xff8000;
        case MawRarity::Primordial:
            return 0xff3232;
        case MawRarity::Legendary:
            return 0xffff1e;
        case MawRarity::Celestial:
            return 0x78f0ff;
        default:
            return std::nullopt;
    }
}

ItemInspectLine MawItemRules::enchantLine(
    int type,
    int power,
    bool first,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const Character *pViewer) const
{
    const MawBaseItem *pBase = m_rules.itemData().baseItem(itemDefinition.itemId);
    const std::string stat = mawEnchantStatName(pStandardTable, type);

    if (pBase == nullptr)
    {
        return ItemInspectLine::statLine(
            Engine::tr("{stat} +{amount}", {{"stat", stat}, {"amount", power}}), stat, type);
    }

    const bool ring = itemDefinition.equipStat == "Ring";

    // A resistance shows the share of damage it stops: (roll + 10, half on rings) as 1 - 1 / (1 + p / 100), the
    // viewer's Legendary 16 in it (resistancePercent, Tooltip.lua:20-22, 262-293).
    if (isResistanceEnchant(type))
    {
        double points = isHat(itemDefinition, *pBase) ? std::ceil(power * 1.5) : power;
        points *= pViewer != nullptr && mawWearsLegendaryAffix(*pViewer, 16) ? 1.5 : 1;
        points = (points + 10) * (ring ? 0.5 : 1);
        const double percent = mawRound((1 - 1 / (points / 100 + 1)) * 1000) / 10;
        std::ostringstream text;
        text << percent;
        return ItemInspectLine::statLine(
            Engine::tr("{stat} +{percent}%", {{"stat", stat}, {"percent", text.str()}}), stat, type);
    }

    const int shown = readEnchantment(type, power, first, itemDefinition, *pBase, ring);
    return ItemInspectLine::statLine(Engine::tr("{stat} +{amount}", {{"stat", stat}, {"amount", shown}}), stat, type);
}

std::vector<ItemInspectLine> MawItemRules::inspectLines(
    const InventoryItem &storedItem,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable,
    const Character *pViewer,
    bool craftPreview) const
{
    // A Celestial item reads at the viewer's level (Tooltip.lua:205).
    const InventoryItem item =
        pViewer != nullptr ? celestialAtLevel(storedItem, itemDefinition, int(pViewer->level)) : storedItem;
    std::vector<ItemInspectLine> lines;
    const MawItemData &data = m_rules.itemData();
    const MawBaseItem *pBase = data.baseItem(itemDefinition.itemId);
    const ItemRulesetFields &fields = item.rulesetFields;
    // The special has no "Special:" label and sits under the stats (Discord, 2026-11-14).
    const std::string special = specialText(item, itemDefinition, pStandardTable, pSpecialTable, pViewer);

    // A dimension map: its level, what its affixes add to loot and density, then the affixes, the locked ones grey.
    if (const MapStatsEntry *pMap = dimensionMapTarget(item))
    {
        const MawDimensionData &dimension = m_rules.dimensionData();
        const MawDimensionMap map = MawDimensionMap::fromFields(fields);
        const double strength = mawDimensionStrength(map.power, map.activeAffixCount());
        lines.push_back({Engine::tr("Map Level: {level}",
                             {{"level", mawDimensionMapLevel(map.power, m_rules.mapLevels().band(pMap->fileName))}}),
            0xffffff});
        lines.push_back({Engine::tr("+{percent}% craft items drop chances",
                             {{"percent", int(mawRound(strength / 8 * 1.5))}}),
            0x007fff});
        lines.push_back({Engine::tr("+{percent}% item quality", {{"percent", int(mawRound(strength / 4))}}), 0x007fff});
        lines.push_back(
            {Engine::tr("+{percent}% monster density", {{"percent", int(mawRound(strength / 3))}}), 0x007fff});
        const std::array<uint8_t, 4> active = map.activeAffixes();

        for (size_t slot = 0; slot < map.affixes.size(); ++slot)
        {
            if (map.affixes[slot] != 0)
            {
                lines.push_back({"- " + dimension.affixLine(map.affixes[slot], map.power),
                    active[slot] != 0 ? 0xffff99u : 0x646464u});
            }
        }

        return lines;
    }

    // The dimensional portal: the open rift's level, how far the party is, and the affixes in force.
    if (const MapStatsEntry *pMap = openRiftMap(itemDefinition.itemId))
    {
        const MawDimensionRun &run = m_rules.rift()->second;
        const MawDimensionData &dimension = m_rules.dimensionData();
        lines.push_back({Engine::tr("Map Level: {level}",
                             {{"level", mawDimensionMapLevel(run.power, m_rules.mapLevels().band(pMap->fileName))}}),
            0xffffff});
        lines.push_back({run.completed ? Engine::tr("Cleared")
                             : run.counted > 0 ? Engine::tr("Slain {slain} of {counted}",
                                                     {{"slain", run.slain}, {"counted", run.counted}})
                             : run.entering ? Engine::tr("The rift is open; you have not entered it yet")
                             : Engine::tr("Nothing slain yet"),
            run.completed ? 0x00ff00u : 0xffffffu});

        for (uint8_t affix : run.affixes)
        {
            if (affix != 0)
            {
                lines.push_back({"- " + dimension.affixLine(affix, run.power), 0xffff99u});
            }
        }

        return lines;
    }

    // A reagent's power from its item level (Tooltip.lua:135-138).
    if ((itemDefinition.equipStat == "Reagent" || itemDefinition.equipStat == "Herb") && fields.dropLevel > 0)
    {
        const int power =
            mawReagentBasePower(InventoryItemMixingRuntime::reagentPower(itemDefinition), fields.dropLevel);
        lines.push_back({Engine::tr("Power: {power}", {{"power", power}}), 0xffffff});
        return lines;
    }

    // The Endless Potion: how many drinks it adds (zzAlchemy.lua:744-748).
    if (const MawCraftMaterial *pMaterial = m_rules.craftingData().material(itemDefinition.itemId);
        pMaterial != nullptr && pMaterial->operation == MawCraftOperation::AddPotionCharges && fields.craftState > 0)
    {
        lines.push_back({Engine::trn("Adds {count} drink", "Adds {count} drinks", uint64_t(fields.craftState),
                             {{"count", int(fields.craftState)}}),
            0xffff1e});
        return lines;
    }

    // An artifact shows what it gives at the party's level, then its powers (Tooltip.lua:495-534, Artifacts.lua
    // BonusesOf, zzzMaw_Artifacts.lua MawArtifactOnHitText; audit FITM-2-5).
    if (const MawArtifact *pArtifact = data.artifact(itemDefinition.itemId))
    {
        const MawArtifactBonuses bonuses = artifactBonuses(*pArtifact, itemDefinition, fields);

        if (!special.empty())
        {
            lines.push_back({special, 0xffffff});
        }

        // Stat names in their colours, a loss red (tooltipArtifactScaling).
        for (const std::vector<std::pair<int, int>> *pStats : {&bonuses.stats, &bonuses.flat})
        {
            for (const auto &[type, amount] : *pStats)
            {
                const std::string stat = mawEnchantStatName(pStandardTable, type);

                // MAW's immunity value reads as such (Tooltip.lua tooltipArtifactScaling).
                if (amount >= 65000)
                {
                    lines.push_back(ItemInspectLine::statLine(
                        Engine::tr("{stat}: Immune", {{"stat", stat}}), stat, type));
                }
                else if (amount != 0)
                {
                    lines.push_back(ItemInspectLine::statLine(
                        Engine::tr(amount > 0 ? "{stat} +{amount}" : "{stat} {amount}",
                            {{"stat", stat}, {"amount", amount}}),
                        stat, type, amount > 0 ? 0xffffffu : 0xff6464u));
                }
            }
        }

        for (const auto &[skill, amount] : bonuses.skills)
        {
            if (amount != 0)
            {
                const std::string name = Engine::localize(displaySkillName(skill), "skill");
                lines.push_back(ItemInspectLine::statLine(
                    Engine::tr(amount > 0 ? "{stat} +{amount}" : "{stat} {amount}",
                        {{"stat", name}, {"amount", amount}}),
                    name, FirstSkillEnchant, amount > 0 ? 0xffffffu : 0xff6464u));
            }
        }

        const std::optional<std::pair<int, int>> hit = pViewer != nullptr && pArtifact->onHitDamage > 0
            ? mawArtifactHitOnWeapon(m_rules, *pViewer, itemDefinition, item)
            : std::nullopt;

        // A zero damage coefficient denotes a pure on-hit effect.
        if (!pArtifact->onHitType.empty() && pArtifact->onHitDamage <= 0)
        {
            lines.push_back({Engine::tr(pArtifact->onHitSlow ? "Slows its target on hit" : "Vampiric"), 0xffbe5a});
        }
        else if (!pArtifact->onHitType.empty() && hit)
        {
            // The range in the viewer's hands, as a blow rolls it (Discord, 2026-11-10: "Physical damage on hit" said
            // nothing of how much).
            lines.push_back(
                {Engine::tr(pArtifact->onHitSlow ? "Adds {minimum}-{maximum} {kind} damage to every hit, slows"
                                                 : "Adds {minimum}-{maximum} {kind} damage to every hit",
                     {{"minimum", hit->first}, {"maximum", hit->second}, {"kind", Engine::tr(pArtifact->onHitType)}}),
                    0xffbe5a});
        }
        else if (!pArtifact->onHitType.empty())
        {
            lines.push_back({Engine::tr(pArtifact->onHitSlow ? "{kind} damage on hit, slows" : "{kind} damage on hit",
                                 {{"kind", Engine::tr(pArtifact->onHitType)}}),
                0xffbe5a});
        }

        for (const auto &[kind, factor] : pArtifact->onHitVersus)
        {
            std::ostringstream text;
            text << factor;
            lines.push_back(
                {Engine::tr("x{factor} damage vs {kind}", {{"factor", text.str()}, {"kind", Engine::tr(kind)}}),
                    0xffbe5a});
        }

        for (const std::string &school : pArtifact->spellBonus)
        {
            lines.push_back(
                {Engine::tr("+50% skill in {skill}", {{"skill", Engine::localize(displaySkillName(school), "skill")}}),
                    0x96c8ff});
        }

        // Its lasting powers (MawArtifactOnHitText, zzzMaw_Artifacts.lua:410-460): read off what wearing it does.
        switch (itemDefinition.itemId)
        {
            case 528:
                lines.push_back({Engine::tr("Ignores physical resistance"), 0xffbe5a});
                break;
            case 534:
                lines.push_back({Engine::tr("Permanent Protection from Magic for the party"), 0xffbe5a});
                break;
            case 536:
                lines.push_back({Engine::tr("Permanent Fate for the party"), 0xffbe5a});
                break;
            case 1324:
                lines.push_back({Engine::tr("Sets maximum Hit Points to 1"), 0xff3232});
                break;
            case 1332:
                lines.push_back({Engine::tr("Immune to all status effects"), 0xffbe5a});
                break;
        }

        for (const std::string &power : artifactPowerLines(itemDefinition, pStandardTable, pSpecialTable))
        {
            lines.push_back({power, 0x96c8ff});
        }

        if (itemRegenerates(itemDefinition, false))
        {
            lines.push_back({Engine::tr("Regenerates Hit Points"), 0x96c8ff});
        }

        if (itemRegenerates(itemDefinition, true))
        {
            lines.push_back({Engine::tr("Regenerates Spell Points"), 0x96c8ff});
        }

        if (itemDrainsHealth(itemDefinition))
        {
            lines.push_back({Engine::tr("Drains Hit Points"), 0xff3232});
        }

        if (pArtifact->attackDelayMultiplier < 1)
        {
            lines.push_back({Engine::tr("Swift"), 0x96c8ff});
        }

        // Who may wear it (artifactWearReq), red when the viewer may not.
        if (const std::optional<std::string> requirement = ItemRuntime::wearRequirementText(itemDefinition))
        {
            const bool barred = pViewer != nullptr
                && (!ItemRuntime::characterMeetsClassRestriction(*pViewer, itemDefinition)
                    || !ItemRuntime::characterMeetsRaceRestriction(*pViewer, itemDefinition));
            lines.push_back({*requirement, barred ? 0xff3232u : 0xffbe5au});
        }

        const int artifactLevel = int(mawRound(m_rules.state().totalLevel()));
        lines.push_back({Engine::tr("Artifact level: {level}", {{"level", artifactLevel}}), 0x78f0ff});
        return lines;
    }

    if (pBase == nullptr)
    {
        if (!special.empty())
        {
            lines.push_back({special, 0xffffff});
        }

        return lines;
    }

    // As MAW's tooltip: the quality bonus, the base enchantments with their stats in colour, the special, the
    // legendary affix (Discord, 2026-11-14).
    if (fields.qualityPercent > 0)
    {
        lines.push_back({Engine::tr("Quality bonus: +{percent}%", {{"percent", fields.qualityPercent}}), 0xffbe5a});
    }

    // What crafting would add next, in grey where the real line would stand (MAW's Alt view, Tooltip.lua:295-350,
    // 434-474): the Hourglass's second enchantment above the first, Enchant Item's stat on an item without any, the
    // Eye of Void's special, and below the item level the bonus power against the Crafting Cube's cap for the viewer
    // (MAW shows its hard cap of 255).
    // The same steps the Workbench previews, from the item's own craft stream.
    MawCraftingRules::Forecast forecast;

    if (craftPreview && item.identified)
    {
        CraftingContext craftingContext;
        craftingContext.pItemTable = m_rules.itemTable();
        craftingContext.pStandardEnchantTable = pStandardTable;
        craftingContext.pSpecialEnchantTable = pSpecialTable;
        craftingContext.ownerLevel = pViewer != nullptr ? int(pViewer->level) : 1;
        const MapStatsEntry *pMap =
            m_rules.mapTable() != nullptr ? m_rules.mapTable()->findByFileName(m_rules.currentMap()) : nullptr;
        craftingContext.worldId = pMap != nullptr ? pMap->worldId : std::string();
        forecast = m_rules.craftingRules().forecast(storedItem, craftingContext);
    }

    const auto addPreview = [&lines](ItemInspectLine line)
    {
        line.color = CraftPreviewColor;
        line.accentLength = 0;
        lines.push_back(std::move(line));
    };

    if (item.identified)
    {
        const auto addEnchant = [&](int type, int power, bool first)
        {
            if (type != 0)
            {
                lines.push_back(enchantLine(type, power, first, itemDefinition, pStandardTable, pViewer));
            }
        };

        if (forecast.secondEnchant)
        {
            const ItemRulesetFields &crafted = forecast.secondEnchant->rulesetFields;
            addPreview(enchantLine(crafted.secondStandardEnchantId, crafted.secondStandardEnchantPower, false,
                itemDefinition, pStandardTable, pViewer));
        }

        if (forecast.firstEnchant)
        {
            // The stat alone: its strength is the potion's.
            addPreview({Engine::tr("{stat} +X",
                {{"stat", mawEnchantStatName(pStandardTable, forecast.firstEnchant->standardEnchantId)}})});
        }

        addEnchant(fields.secondStandardEnchantId, fields.secondStandardEnchantPower, false);
        addEnchant(item.standardEnchantId, item.standardEnchantPower, true);
    }

    if (!special.empty())
    {
        lines.push_back({special, 0xffffff});
    }
    else if (forecast.special)
    {
        addPreview({specialText(*forecast.special, itemDefinition, pStandardTable, pSpecialTable, pViewer)});
    }

    if (item.identified)
    {
        if (fields.legendaryAffixId != 0)
        {
            lines.push_back({Engine::localize(data.legendaryAffixText(fields.legendaryAffixId)), 0xffff1e});
            const int nearby = m_rules.nearbyMonsters();

            // Legendaries 21 and 22 with the monsters near the party now (Tooltip.lua:399-422).
            if (fields.legendaryAffixId == 21)
            {
                const int bonus = std::min(nearby * 5, 100);
                lines.push_back({Engine::tr("Current bonus Damage: {percent}%", {{"percent", bonus}}), 0xffff1e});
            }
            else if (fields.legendaryAffixId == 22)
            {
                std::ostringstream text;
                text << mawRound(std::min(1 - std::pow(0.97, nearby), 0.5) * 10000) / 100;
                lines.push_back({Engine::tr("Current Reduction: {percent}%", {{"percent", text.str()}}), 0xffff1e});
            }
        }

        if (MawRarity(fields.lootRarity) == MawRarity::Celestial)
        {
            const bool madness = m_rules.options().challengeMode == RulesetChallengeMode::BeyondMadness;
            lines.push_back({Engine::tr("Grows with its wearer up to level {level}",
                                 {{"level", madness ? MadnessCelestialLevelCap : CelestialLevelCap}}),
                0x78f0ff});
        }
    }

    if (isWeapon(itemDefinition))
    {
        // A halberd's pace is that of the skill the viewer would wield it with (Tooltip.lua:709-716).
        std::string skill = pViewer != nullptr ? mawWeaponSkill(*pViewer, itemDefinition)
                                               : canonicalSkillName(itemDefinition.skillGroup);

        // A class blaster paces as the bow it shoots as (ClassMawBlaster::paceSkill).
        if (const ClassMawBlaster *pPaced = pViewer != nullptr ? ClassWeapons::mawBlaster(*pViewer) : nullptr;
            pPaced != nullptr && canonicalSkillName(itemDefinition.skillGroup) == "Blaster")
        {
            skill = pPaced->paceSkill();
        }

        const bool twoHanded = pBase->twoHanded;
        int recovery = mawItemRecovery(weaponBaseRecovery(skill), fields.itemPower * 5, twoHanded);

        // A class whose blasters shoot as bows (the Marksman's): one bolt from Master, quicker by the divisor.
        if (const ClassMawBlaster *pClassBlaster = pViewer != nullptr ? ClassWeapons::mawBlaster(*pViewer) : nullptr;
            pClassBlaster != nullptr && canonicalSkillName(itemDefinition.skillGroup) == "Blaster"
            && pViewer->findSkill(pClassBlaster->skill) != nullptr
            && pViewer->findSkill(pClassBlaster->skill)->mastery >= SkillMastery::Master)
        {
            recovery = int(mawRound(recovery / double(pClassBlaster->masterDelayDivisor)));
        }

        lines.push_back({Engine::tr("Attack speed: {speed}", {{"speed", formatSpeed(recovery)}}), 0xffffff});
    }

    // The held auras on a weapon in the viewer's hands (tooltipFireAura).
    if (isWeapon(itemDefinition) && pViewer != nullptr)
    {
        if (const std::optional<MawAuraSource> fire = m_rules.memberAura(4, *pViewer))
        {
            static constexpr std::array<std::string_view, 5> Names = {
                "", Engine::trNoop("Fire"), Engine::trNoop("Flame"), Engine::trNoop("Inferno"), Engine::trNoop("Hell")};
            const std::string_view aura = Names[size_t(std::clamp(int(fire->mastery), 0, 4))];
            const int damage = mawFireAuraOnWeapon(m_rules, *pViewer, itemDefinition, item);
            lines.push_back({Engine::tr("{aura} Aura: adds {damage} Fire Damage to any attack",
                                 {{"aura", aura.empty() ? std::string() : Engine::tr(aura)}, {"damage", damage}}),
                0xffff99});
        }

        if (m_rules.memberAura(91, *pViewer))
        {
            lines.push_back({Engine::tr("Vampiric Aura: damage done will restore player HP."), 0xffff99});
        }
    }

    lines.push_back({Engine::tr("Item level: {level}", {{"level", fields.itemPower * 5}}), 0xc8c8c8});

    if (craftPreview && item.identified)
    {
        // The cap only while the Crafting Cube can still raise the power for this viewer ("7/1" would read as an
        // error on an item found above the viewer's level).
        addPreview({forecast.powerCap > fields.itemPower
            ? Engine::tr("Item Bonus Power: {power}/{cap}",
                  {{"power", int64_t(fields.itemPower)}, {"cap", int64_t(forecast.powerCap)}})
            : Engine::tr("Item Bonus Power: {power}", {{"power", int64_t(fields.itemPower)}})});
    }

    const int requiredLevel = levelRequirement(itemDefinition, fields);

    if (requiredLevel > 1)
    {
        const bool tooLow = pViewer != nullptr && int(pViewer->level) < requiredLevel;
        lines.push_back(
            {Engine::tr("Level required: {level}", {{"level", requiredLevel}}), tooLow ? 0xff3232u : 0xffffffu});
    }

    return lines;
}

bool MawItemRules::previewsCrafting() const
{
    return true;
}

std::optional<int> MawItemRules::merchantValue(const Character &member) const
{
    const CharacterSkill *pSkill = member.findSkill("Merchant");
    const int mastery = pSkill != nullptr ? int(pSkill->mastery) : 0;
    const int level = pSkill != nullptr ? int(pSkill->level) + member.skillBonus("Merchant") : 0;
    // The member's Glamour adds mastery x power; a Grandmaster Glamour trades at cost.
    const int glamour = member.glamourMastery == SkillMastery::Grandmaster
        ? 100
        : int(member.glamourMastery) * member.glamourPower;
    const int total = level * mastery + std::max(0, member.merchantBonus - member.glamourPower) + glamour;
    const int value = total > 0 && (mastery == int(SkillMastery::Grandmaster) || total >= 45) ? 100 : total;
    return std::min(7 + value, 100);
}

namespace
{
// MM6-MM8's magic shops (wands, jewellery) sell MAW's crafting materials; alchemists sell potions and reagents only
// (user, 2026-11-13). MM9's "Magic" vendors sell spellbooks only, and its apothecaries (rings, amulets, potions,
// scrolls) take the magic shop's place.
bool magicShop(const HouseEntry &house)
{
    return house.type == "Magic Shop" && house.vendorStockProfile == VendorStockProfile::None;
}

bool sellsCraftingMaterials(const HouseEntry &house)
{
    return magicShop(house) || house.type == "Apothecary Shop";
}

// The same goods apart from where they lie and how many there are.
bool sameStackKind(const InventoryItem &left, const InventoryItem &right)
{
    InventoryItem a = left;
    InventoryItem b = right;
    a.gridX = b.gridX = a.gridY = b.gridY = 0;
    a.quantity = b.quantity = 1;
    return a == b;
}

// How many of an item an alchemist stocks in one stack: reagents 10-20, the basic potions (red, blue, yellow) 8-12,
// the potions mixed from two of them (orange, purple, green) 5-8, the higher ones (layered, white) 1-3; nothing for
// the permanent potions (black, and the white Essences and Potion of Doom, 272-279) and empty bottles, which stay single
// (user, 2026-11-14).
std::optional<std::pair<uint32_t, uint32_t>> alchemistStackSize(const ItemDefinition &definition)
{
    constexpr uint32_t FirstEssenceItemId = 272;
    constexpr uint32_t PotionOfDoomItemId = 279;

    if (definition.equipStat == "Reagent" || definition.equipStat == "Herb")
    {
        return std::pair<uint32_t, uint32_t>{10, 20};
    }

    const std::string &colour = definition.unidentifiedName;
    const bool permanent = colour == "Black Potion"
        || (definition.itemId >= FirstEssenceItemId && definition.itemId <= PotionOfDoomItemId);

    if (definition.equipStat != "Bottle" || colour == "Potion Bottle" || permanent)
    {
        return std::nullopt;
    }

    if (colour == "Red Potion" || colour == "Blue Potion" || colour == "Yellow Potion")
    {
        return std::pair<uint32_t, uint32_t>{8, 12};
    }

    if (colour == "Orange Potion" || colour == "Purple Potion" || colour == "Green Potion")
    {
        return std::pair<uint32_t, uint32_t>{5, 8};
    }

    return std::pair<uint32_t, uint32_t>{1, 3};
}

// Alchemists (MM9: apothecaries) stock reagents and potions by the stack: one stack per kind, a repeated kind's slot
// left empty; a stack sells one item at a time.
void stackShopConsumables(
    std::vector<InventoryItem> &stock,
    const HouseEntry &house,
    const ItemTable &itemTable,
    std::mt19937 &rng)
{
    if (house.type != "Alchemist" && house.vendorStockProfile != VendorStockProfile::Mm9Apothecary)
    {
        return;
    }

    for (size_t index = 0; index < stock.size(); ++index)
    {
        InventoryItem &item = stock[index];
        const ItemDefinition *pDefinition = itemTable.get(item.objectDescriptionId);
        const std::optional<std::pair<uint32_t, uint32_t>> size =
            pDefinition != nullptr ? alchemistStackSize(*pDefinition) : std::nullopt;

        if (!size)
        {
            continue;
        }

        const auto earlier = std::find_if(stock.begin(), stock.begin() + index,
            [&item](const InventoryItem &other) { return sameStackKind(other, item); });

        if (earlier != stock.begin() + index)
        {
            item = {};
            continue;
        }

        item.quantity = std::uniform_int_distribution<uint32_t>(size->first, size->second)(rng);
    }
}
}

bool MawItemRules::rollsFixedShopStock() const
{
    return true;
}

std::optional<int> MawItemRules::shopRerollCost(const Party &, const HouseEntry &house) const
{
    if (house.type != "Weapon Shop" && house.type != "Armor Shop" && !magicShop(house))
    {
        return std::nullopt;
    }

    // MMMerge's continents: Jadame (MM8) 1, Antagarich (MM7) 2, Enroth (MM6) 3; MAW's Chedian (MM9) 5 and the World
    // of Xeen 6 (its Darkside's 7 shares the bank).
    const uint32_t continent = house.worldId == "mm7" ? 2
        : house.worldId == "mm6"                       ? 3
        : house.worldId == "mm9"                       ? 5
        : house.worldId == "xeen"                      ? 6
                                                       : 1;
    const MawGameState &state = m_rules.state();
    const double ownLevel = state.levelOn(continent);
    const double partyLevel = state.totalLevel() - std::min(ownLevel / 2, 54.0);
    const int strength = std::min(int(ownLevel / 18) + 2, 5);
    const int tier = int(std::floor(std::max(0.0, partyLevel) / 15)) + strength;
    return tier * tier * 250;
}

void MawItemRules::adjustShopStock(
    std::vector<InventoryItem> &stock,
    const HouseEntry &house,
    const Party &party,
    const ItemTable &itemTable,
    std::mt19937 &rng) const
{
    // Stacked first: a stack the crafting materials below replace becomes a single item.
    stackShopConsumables(stock, house, itemTable, rng);
    const MawCraftingData &crafting = m_rules.craftingData();

    if (!sellsCraftingMaterials(house) || crafting.gemTiers() <= 0
        || m_rules.lootConfig().austerity)
    {
        return;
    }

    std::vector<uint32_t> specials;
    std::vector<int> weights;

    for (const auto &[itemId, material] : crafting.materials())
    {
        if (material.shopWeight > 0)
        {
            specials.push_back(itemId);
        }
    }

    std::sort(specials.begin(), specials.end());

    for (uint32_t itemId : specials)
    {
        weights.push_back(crafting.material(itemId)->shopWeight);
    }

    const double specialChance =
        std::min(std::pow(std::max(0, party.gold()) / crafting.shopSpecialGold(), 0.7), 1.0);
    const std::vector<double> &bonusWeights = crafting.shopGemTierBonusWeights();
    const double bankedLevel = m_rules.state().totalLevel();

    for (InventoryItem &item : stock)
    {
        const ItemDefinition *pDefinition = itemTable.get(item.objectDescriptionId);

        if (pDefinition == nullptr || ItemEnchantRuntime::categoryForItem(*pDefinition) != ItemEnchantCategory::None)
        {
            continue;
        }

        if (pDefinition->equipStat != "Gem" && unitDraw(rng) >= crafting.shopReplaceChance())
        {
            continue;
        }

        uint32_t replacement = 0;

        if (!specials.empty() && unitDraw(rng) < specialChance)
        {
            std::discrete_distribution<size_t> pick(weights.begin(), weights.end());
            replacement = specials[pick(rng)];
        }
        else
        {
            std::discrete_distribution<size_t> bonus(bonusWeights.begin(), bonusWeights.end());
            const int tier = 1 + int(std::floor(crafting.gemLevel(bankedLevel) / 25)) + int(bonus(rng));
            replacement = crafting.droppedGem(bankedLevel, tier);
        }

        if (itemTable.get(replacement) != nullptr)
        {
            item = ItemGenerator::makeInventoryItem(replacement, itemTable, ItemGenerationMode::Shop);
        }
    }
}

const MapStatsEntry *MawItemRules::dimensionMapTarget(const InventoryItem &item) const
{
    const uint32_t mapItemId = m_rules.dimensionData().mapItemId();

    if (mapItemId == 0 || item.objectDescriptionId != mapItemId || m_rules.mapTable() == nullptr)
    {
        return nullptr;
    }

    return m_rules.mapTable()->findById(item.rulesetFields.dimensionMapId);
}

const MapStatsEntry *MawItemRules::openRiftMap(uint32_t itemId) const
{
    const uint32_t portalItemId = m_rules.dimensionData().portalItemId();
    const std::pair<const std::string, MawDimensionRun> *pRift = m_rules.rift();
    return portalItemId != 0 && itemId == portalItemId && pRift != nullptr && m_rules.mapTable() != nullptr
        ? m_rules.mapTable()->findByFileName(pRift->first)
        : nullptr;
}

std::optional<TravelItemUse> MawItemRules::planTravelItem(
    const Party &, const InventoryItem &item, const TravelItemOrigin &from) const
{
    return travelItemUse(nullptr, item, from);
}

std::optional<TravelItemUse> MawItemRules::useTravelItem(
    Party &party, const InventoryItem &item, const TravelItemOrigin &from) const
{
    return travelItemUse(&party, item, from);
}

std::optional<TravelItemUse> MawItemRules::travelItemUse(
    Party *pParty, const InventoryItem &item, const TravelItemOrigin &from) const
{
    // Without a party this is the plan: where the item would lead, and nothing changes.
    const bool forGood = pParty != nullptr;
    const MawDimensionData &data = m_rules.dimensionData();
    MawGameState &state = m_rules.state();
    std::pair<const std::string, MawDimensionRun> *pRift = m_rules.rift();
    const auto riftMap = [this](const std::string &fileName)
    {
        return m_rules.mapTable() != nullptr ? m_rules.mapTable()->findByFileName(fileName) : nullptr;
    };

    // The dimensional portal: into the open rift, or out of it to where the party came from.
    if (data.portalItemId() != 0 && item.objectDescriptionId == data.portalItemId())
    {
        TravelItemUse use;
        use.consumed = false;
        const MapStatsEntry *pRiftMap = pRift != nullptr ? riftMap(pRift->first) : nullptr;

        if (pRiftMap == nullptr)
        {
            // Nothing to lead to: the item goes.
            use.consumed = true;
            use.refusal = Engine::tr("The rift it led to is gone.");
            return use;
        }

        MawDimensionRun &run = pRift->second;

        if (!m_rules.inRift())
        {
            if (forGood)
            {
                run.originMapFileName = m_rules.currentMap();
                run.originX = from.x;
                run.originY = from.y;
                run.originZ = from.z;
            }

            use.mapFileName = pRiftMap->fileName;
            use.instanceId = MawRiftInstanceId;
            return use;
        }

        if (run.originMapFileName.empty())
        {
            use.refusal = Engine::tr("The portal does not know the way back: leave the rift by its own way out.");
            return use;
        }

        use.mapFileName = run.originMapFileName;
        use.useMapStartPosition = false;
        use.x = run.originX;
        use.y = run.originY;
        use.z = run.originZ;
        return use;
    }

    const MapStatsEntry *pMap = dimensionMapTarget(item);

    if (pMap == nullptr)
    {
        return std::nullopt;
    }

    TravelItemUse use;

    // One rift at a time. While the Dimensional Maps quest runs, only its giver closes an unfinished rift; after
    // it, opening the next map gives the open rift up (the user, 2026-11-17). A cleared rift simply gives way.
    if (pRift != nullptr && !pRift->second.completed && !state.dimensionQuest.done)
    {
        const MapStatsEntry *pOpen = riftMap(pRift->first);
        use.refusal = Engine::tr("The rift in {map} is still open. Clear it, or ask the one who gave you its map to "
                                 "close it.",
            {{"map", pOpen != nullptr ? Engine::localize(pOpen->name) : pRift->first}});
        return use;
    }

    use.mapFileName = pMap->fileName;
    use.instanceId = MawRiftInstanceId;

    if (!forGood)
    {
        return use;
    }

    // Seeded by the map's own fields, so the same map always brings the same families (UseMouseItem).
    const MawDimensionMap map = MawDimensionMap::fromFields(item.rulesetFields);
    const ItemRulesetFields &fields = item.rulesetFields;
    RandomStream stream(randomStreamKey(m_rules.randomRootSeed(), RandomDomain::Dimension, map.mapId,
        uint64_t(fields.dimensionAffixes[0]) | uint64_t(fields.dimensionAffixes[1]) << 8
            | uint64_t(fields.dimensionAffixes[2]) << 16 | uint64_t(fields.dimensionAffixes[3]) << 24,
        uint64_t(map.power) | uint64_t(map.activeSlots) << 8));
    std::string mapFileName = pMap->fileName;
    std::transform(mapFileName.begin(), mapFileName.end(), mapFileName.begin(),
        [](unsigned char character) { return char(std::tolower(character)); });
    const std::vector<int16_t> &families = data.families(!m_rules.outdoorMap(mapFileName));
    MawDimensionRun run;
    run.affixes = map.activeAffixes();
    run.power = map.power;
    run.entering = true;
    run.originMapFileName = m_rules.currentMap();
    run.originX = from.x;
    run.originY = from.y;
    run.originZ = from.z;

    // Opened from inside the rift it replaces: the way out of the new one is the old one's.
    if (m_rules.inRift())
    {
        run.originMapFileName = pRift->second.originMapFileName;
        run.originX = pRift->second.originX;
        run.originY = pRift->second.originY;
        run.originZ = pRift->second.originZ;
    }

    for (int16_t &family : run.families)
    {
        family = families[stream.uniform(0, uint32_t(families.size() - 1))];
    }

    const MawDimensionQuest &quest = state.dimensionQuest;

    if (quest.mapGiven && !quest.cleared)
    {
        run.questTier = quest.tierLevel;
    }

    state.dimensionRuns.clear();
    state.dimensionRuns[mapFileName] = run;

    // The portal: one, whichever rift is open (it reads the rift, not a copy of the map).
    const uint32_t portalItemId = data.portalItemId();
    const ItemTable *pItemTable = pParty->itemTable();

    if (portalItemId != 0 && pItemTable != nullptr && pItemTable->get(portalItemId) != nullptr
        && pParty->inventoryItemCount(portalItemId) <= 0)
    {
        pParty->tryGrantInventoryItem(
            ItemGenerator::makeInventoryItem(portalItemId, *pItemTable, ItemGenerationMode::Generic));
    }

    return use;
}

const RulesetLootFilter *MawItemRules::lootFilter() const
{
    return &m_rules.options().preferences.lootFilter;
}

std::optional<LootFilterFacts> MawItemRules::lootFilterFacts(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition) const
{
    // Items without a price (the blasters, Wetsuit, quest artifacts) are never filtered; MAW's chest filter sold the
    // Control Center's blasters for nothing (DEVIATIONS 182). Nor are quest items MAW prices (Ebonest, the Lich Jar),
    // flagged QuestItem in items.txt: a weapons filter turned Ebonest into 20,000 gold in its chest. Nor the scrolls a
    // quest asks for: Strict sold the Cure Disease scrolls placed on Dagger Wound for the Yellow Fever quest.
    if (itemDefinition.value <= 0 || sparedByLootFilter(itemDefinition))
    {
        return std::nullopt;
    }

    // Crafting gems, cubes and the other Workbench materials carry the Gem stat but are no gems to sell: never
    // filtered, and Sell trash never picks them.
    if (m_rules.gameRules().crafting.isMaterial(item))
    {
        return std::nullopt;
    }

    const std::string &stat = itemDefinition.equipStat;
    LootFilterFacts facts;

    if (stat == "Weapon" || stat == "Weapon2" || stat == "Weapon1or2" || stat == "Missile")
    {
        facts.group = LootFilterGroup::Weapons;
    }
    else if (stat == "Armor" || stat == "Shield" || stat == "Helm" || stat == "Belt" || stat == "Cloak"
        || stat == "Gauntlets" || stat == "Boots")
    {
        facts.group = LootFilterGroup::Armour;
    }
    else if (stat == "Ring" || stat == "Amulet")
    {
        facts.group = LootFilterGroup::Jewellery;
    }
    else if (stat == "WeaponW")
    {
        facts.kind = RulesetLootKind::Wands;
    }
    else if (stat == "Sscroll")
    {
        facts.kind = RulesetLootKind::Scrolls;
    }
    else if (stat == "Bottle")
    {
        facts.kind = RulesetLootKind::Potions;
    }
    else if (stat == "Reagent" || stat == "Herb")
    {
        facts.kind = RulesetLootKind::Reagents;
    }
    else if (stat == "Gem")
    {
        facts.kind = RulesetLootKind::Gems;
    }
    else
    {
        // Spellbooks, quest items, letters and the rest are never filtered.
        return std::nullopt;
    }

    facts.type = lootItemType(stat, itemDefinition.skillGroup);
    const MawRarity rarity = mawShownRarity(item, m_rules.itemData());
    facts.rarity = std::min(int(rarity), LootFilterRarityCount);
    facts.itemLevel = item.rulesetFields.dropLevel;
    facts.alwaysKept = rarity >= MawRarity::Legendary || item.rulesetFields.legendaryAffixId != 0
        || itemDefinition.rarity == ItemRarity::Artifact || itemDefinition.rarity == ItemRarity::Relic;
    facts.skillBonus = facts.group.has_value() && raisesSkill(item, itemDefinition, m_rules.itemData());
    return facts;
}

RecentLootDrops *MawItemRules::recentLootDrops() const
{
    return &m_recentLootDrops;
}

int MawItemRules::filteredLootGold(
    const InventoryItem &item,
    const ItemDefinition &itemDefinition,
    const StandardItemEnchantTable *pStandardTable,
    const SpecialItemEnchantTable *pSpecialTable) const
{
    return itemValue(item, itemDefinition, pStandardTable, pSpecialTable, 0);
}

std::optional<uint32_t> MawItemRules::chestGoldAmount(int pileSize, std::mt19937 &rng) const
{
    const MapStats *pMapTable = m_rules.mapTable();
    const MapStatsEntry *pMap = pMapTable != nullptr ? pMapTable->findByFileName(m_rules.currentMap()) : nullptr;

    if (pMap == nullptr)
    {
        return std::nullopt;
    }

    // 10 x (the band's mean + the map's bolster) x 1, 2 or 4 by the pile's size x 0.66-1.32 (IT:903-927).
    const std::array<double, 3> band = m_rules.mapLevels().band(m_rules.currentMap());
    const double mapLevel = (band[0] + band[1] + band[2]) / 3;
    const double sizeFactor = pileSize <= 0 ? 1 : pileSize == 1 ? 2 : 4;
    const double draw = std::uniform_real_distribution<double>(0.66, 1.32)(rng);
    return uint32_t(std::max(1.0, 10 * (mapLevel + m_rules.mapBolster(*pMap)) * sizeFactor * draw));
}

uint32_t MawItemRules::placedItemId(uint32_t itemId, std::mt19937 &rng) const
{
    // MAW removed these potions; a map that places one gets a random black potion (IT:4449-4465).
    if (itemId >= 264 && itemId <= 289)
    {
        return uint32_t(std::uniform_int_distribution<int>(252, 263)(rng));
    }

    return itemId;
}

int MawItemRules::bagCount(const Party &party) const
{
    // Four bags a character (the user's inventory design of 2026-10-25), and five tabs of four for a party of one
    // (user, 2026-11-04; MAW has five bags, and five tabs of five alone: DEVIATIONS 141). A member who joins someone
    // keeps the other tabs' items until alone again.
    return party.members().size() == 1 ? 5 * InventoryBags::TabBags : InventoryBags::TabBags;
}

std::optional<LootGathering> MawItemRules::lootGathering() const
{
    return LootGathering{30, 30};
}

std::optional<WorldItemSpotting> MawItemRules::worldItemSpotting() const
{
    // The user's radii (2026-11-17): what the party walks past is found, and the gather key on a completed map takes it.
    return WorldItemSpotting{1200.0f, 1000.0f};
}

bool MawItemRules::gathersItem(const InventoryItem &item) const
{
    constexpr uint32_t DimensionMapItemId = 290;
    return (item.objectDescriptionId >= 1041 && item.objectDescriptionId <= 1070)
        || m_rules.craftingData().gemTier(item.objectDescriptionId) > 0
        || item.objectDescriptionId == DimensionMapItemId;
}

bool MawItemRules::hasPouches() const
{
    return true;
}

std::optional<ItemPouch> MawItemRules::pouch(const ItemDefinition &definition) const
{
    // A dimension map is a Workbench target (the Eye, the Hourglass, the Emerald and the Cube work on it): with the
    // materials, not with the quest items its worthless row would put it among (the Workbench does not look there).
    const uint32_t mapItemId = m_rules.dimensionData().mapItemId();
    // The Endless Potion is no crafting material: it lies with the potions it refills (zzzMaw_CraftingBag.lua:2).
    constexpr uint32_t EndlessPotionItemId = 1069;

    if (definition.itemId == EndlessPotionItemId)
    {
        return ItemPouch::Alchemy;
    }

    if ((definition.itemId >= 1041 && definition.itemId <= 1070)
        || m_rules.craftingData().gemTier(definition.itemId) > 0 || (mapItemId != 0 && definition.itemId == mapItemId))
    {
        return ItemPouch::Crafting;
    }

    return alchemyOrQuestPouch(definition);
}

std::optional<std::string> MawItemRules::chestOpenRefusal(const Party &party, int mapLock) const
{
    if (!mawModelConfig(m_rules.options(), 5).doomMode)
    {
        return std::nullopt;
    }

    const int required = mapLock >= 4 ? mapLock * 2 : mapLock;

    for (const Character &member : party.members())
    {
        const CharacterSkill *pSkill = member.findSkill("DisarmTraps");
        const int mastery = pSkill != nullptr ? int(pSkill->mastery) : 0;
        const int level = (pSkill != nullptr ? int(pSkill->level) : 0) + member.skillBonus("DisarmTraps");

        if (mastery >= int(SkillMastery::Grandmaster) || level * mastery >= required)
        {
            return std::nullopt;
        }
    }

    return Engine::tr("Not enough disarm skill");
}

std::optional<std::string> MawItemRules::wearRefusal(const InventoryItem &item) const
{
    return mawModelConfig(m_rules.options(), 5).doomMode && !item.identified
        ? std::optional<std::string>(Engine::tr("Identify the item first"))
        : std::nullopt;
}

float MawItemRules::shopServiceMultiplier(const ItemDefinition &itemDefinition, bool identify, float houseMultiplier) const
{
    if (!mawModelConfig(m_rules.options(), 5).doomMode)
    {
        return houseMultiplier;
    }

    const int difficulty = std::atoi(itemDefinition.idRepSt.c_str());
    return identify ? float(difficulty * difficulty) : 5.0f;
}

namespace
{
MawAusterityMerchant austerityMerchantFactors(const Character &member)
{
    static constexpr std::array<double, 5> ServiceDiscount = {0, 0.2, 0.3, 0.4, 0.5};
    static constexpr std::array<double, 5> SaleMultiplier = {1, 1.15, 1.5, 2, 2.5};
    MawAusterityMerchant factors;
    const CharacterSkill *pSkill = member.findSkill("Merchant");
    const int mastery = pSkill != nullptr ? std::min(int(pSkill->mastery), 4) : 0;
    const int level = pSkill != nullptr ? int(pSkill->level) + member.skillBonus("Merchant") : 0;

    if (mastery > 0 && level > 0)
    {
        factors.service = (1 - ServiceDiscount[size_t(mastery)]) * std::pow(0.99, level);
        factors.sale = SaleMultiplier[size_t(mastery)] * std::pow(1.01, level);
    }

    return factors;
}
}

MawAusterityMerchant mawAusterityMerchantFactors(const Party &party)
{
    MawAusterityMerchant factors;
    const auto countMerchant = [&factors](const Character &member)
    {
        const MawAusterityMerchant own = austerityMerchantFactors(member);
        factors.service = std::min(factors.service, own.service);
        factors.sale = std::max(factors.sale, own.sale);
    };

    for (const Character &member : party.members())
    {
        countMerchant(member);
    }

    if (const Character *pLent = party.lentSkillMember(SharedSkill::ServiceMerchant))
    {
        countMerchant(*pLent);
    }

    return factors;
}

int MawItemRules::shopServiceMerchantValue(const Character &member) const
{
    const CharacterSkill *pSkill = member.findSkill("Merchant");

    if (m_rules.options().challengeMode != RulesetChallengeMode::Austerity || pSkill == nullptr || pSkill->level == 0)
    {
        return 0;
    }

    const MawAusterityMerchant factors = austerityMerchantFactors(member);
    return int(std::min(1000.0 * factors.sale / factors.service, 1e9));
}

std::optional<int> MawItemRules::shopServicePrice(const Party &party, const HouseEntry &, bool) const
{
    if (m_rules.options().challengeMode != RulesetChallengeMode::Austerity)
    {
        return std::nullopt;
    }

    // The same flat price for identifying and repairing, whatever the item (servicePrice).
    const double level = std::max(1.0, m_rules.state().totalLevel());
    const double price = std::floor(std::pow(level, 1.75) * mawAusterityMerchantFactors(party).service + 0.5);
    return int(std::clamp(price, 1.0, double(std::numeric_limits<int>::max())));
}

std::optional<int> MawItemRules::shopSellPrice(const Party &party, const HouseEntry &house, int itemValue) const
{
    if (m_rules.options().challengeMode != RulesetChallengeMode::Austerity)
    {
        return std::nullopt;
    }

    // The engine's value / (Val + 2) with Merchant at 0, Val set to (house + 2) / sale - 2 and at least -1 (valFor).
    const double sale = mawAusterityMerchantFactors(party).sale;
    const double divisor = std::max(double(house.priceMultiplier + 2.0f) / sale, 1.0);
    return std::min(itemValue, int(double(itemValue) / divisor));
}

double mawRepairIdentifyChance(int expertise, double itemLevel)
{
    return 2.0 * expertise / (2.0 * expertise + itemLevel);
}

bool mawCountsRepairIdentifyFailures(const InventoryItem &item, const ItemDefinition &definition)
{
    const ItemRulesetFields &fields = item.rulesetFields;
    return !ItemRuntime::isArtifact(definition)
        && (fields.ancientTier != 0 || fields.legendaryAffixId != 0
            || MawRarity(fields.lootRarity) == MawRarity::Celestial || fields.dropLevel != 0
            || fields.qualityPercent != 0);
}

double mawRepairIdentifyItemLevel(const InventoryItem &item, const ItemDefinition &definition, double totalLevel)
{
    const double total = std::max(totalLevel, 1.0);

    if (ItemRuntime::isArtifact(definition))
    {
        return total;
    }

    double level = item.rulesetFields.dropLevel;
    level = level > 0 ? level : item.rulesetFields.itemPower * 5.0;
    level = level > 0 ? level : total;
    return std::max(level, 1.0);
}

double mawIdentifyRollLevel(
    const InventoryItem &item, const ItemDefinition &definition, double totalLevel, int failures)
{
    const double level =
        mawRepairIdentifyItemLevel(item, definition, totalLevel) * std::pow(MawIdentifyLevelGrowth, failures);
    return ItemRuntime::isArtifact(definition) ? level * MawArtifactIdentifyLevelMultiplier : level;
}

uint64_t mawRepairIdentifyItemKey(const InventoryItem &item)
{
    uint64_t hash = 1469598103934665603ull;
    const auto mix = [&hash](uint64_t value)
    {
        hash ^= value;
        hash *= 1099511628211ull;
    };
    const ItemRulesetFields &fields = item.rulesetFields;
    mix(item.objectDescriptionId);
    mix(item.standardEnchantId);
    mix(item.standardEnchantPower);
    mix(item.specialEnchantId);
    mix(item.artifactId);
    mix(item.maxCharges);
    mix(fields.secondStandardEnchantId);
    mix(fields.secondStandardEnchantPower);
    mix(fields.legendaryAffixId);
    mix(fields.itemPower);
    mix(fields.dropLevel);
    mix(fields.craftSeed);
    return hash;
}

namespace
{
// The skill x mastery, items included, of every member who is up (not dead, eradicated, stoned, paralysed, unconscious
// or asleep) and has the skill (rollers, zzzzzzMaw_RepairIdentify.lua:97-115).
// A skill another player's party lends is one roller more.
std::vector<int> repairIdentifyRollers(const Party &party, SharedSkill skill)
{
    const std::string &skillName = sharedSkillName(skill);
    std::vector<int> rollers;
    const auto addRoller = [&rollers, &skillName](const Character &member)
    {
        const CharacterSkill *pSkill = member.findSkill(skillName);
        const int level = (pSkill != nullptr ? int(pSkill->level) : 0) + member.skillBonus(skillName);
        const int expertise = level * int(pSkill != nullptr ? pSkill->mastery : SkillMastery::None);

        if (GameMechanics::canAct(member) && expertise > 0)
        {
            rollers.push_back(expertise);
        }
    };

    for (const Character &member : party.members())
    {
        addRoller(member);
    }

    if (const Character *pLent = party.lentSkillMember(skill))
    {
        addRoller(*pLent);
    }

    return rollers;
}

// Every roller rolls; one success is enough (anySuccess, :117-125).
bool repairIdentifySucceeds(const std::vector<int> &rollers, double itemLevel, RandomStream &stream)
{
    bool success = false;

    for (const int expertise : rollers)
    {
        const double draw = double(stream() >> 11) * 0x1.0p-53;
        success = draw < mawRepairIdentifyChance(expertise, itemLevel) || success;
    }

    return success;
}

struct RepairIdentifyRollers
{
    std::vector<int> repairers;
    std::vector<int> identifiers;
    double totalLevel = 1;
};

// One item's rolls on a tick (R.tickItem, :141-188). Returns whether a later tick may still change it.
bool rollRepairIdentifyItem(
    const Party &party,
    InventoryItem &item,
    const ItemDefinition &definition,
    const RepairIdentifyRollers &rollers,
    RandomStream &stream,
    std::vector<std::string> &messages)
{
    const bool counted = mawCountsRepairIdentifyFailures(item, definition);
    int repairs = counted ? item.rulesetFields.failedRepairs : 0;
    int identifies = counted ? item.rulesetFields.failedIdentifies : 0;

    if (item.broken)
    {
        if (repairs < MawMaxFailedRepairs && !rollers.repairers.empty())
        {
            const double level = mawRepairIdentifyItemLevel(item, definition, rollers.totalLevel)
                * std::pow(MawRepairLevelGrowth, repairs);

            if (repairIdentifySucceeds(rollers.repairers, level, stream))
            {
                item.broken = false;
                repairs = 0;
                messages.push_back(
                    Engine::tr("Repaired {item}.", {{"item", ItemRuntime::displayName(item, definition)}}));
            }
            else if (counted && ++repairs >= MawMaxFailedRepairs)
            {
                messages.push_back(Engine::tr("{item} can't be repaired by your party: take it to a shop",
                    {{"item", ItemRuntime::displayName(item, definition)}}));
            }
        }
    }
    else
    {
        // Mended some other way (a shop).
        repairs = 0;
    }

    // An identify hireling identifies everything (identifyHireling, :127-134); under Austerity the click check is true
    // for hirelings alone.
    const bool unidentified = !item.identified && ItemRuntime::requiresIdentification(definition);
    const bool hireling = unidentified && party.canIdentifyItem(definition);

    if (unidentified && (hireling || (identifies < MawMaxFailedIdentifies && !rollers.identifiers.empty())))
    {
        if (hireling
            || repairIdentifySucceeds(rollers.identifiers,
                mawIdentifyRollLevel(item, definition, rollers.totalLevel, identifies), stream))
        {
            item.identified = true;
            messages.push_back(
                Engine::tr("Identified {item}.", {{"item", ItemRuntime::displayName(item, definition)}}));
        }
        else if (counted && ++identifies >= MawMaxFailedIdentifies)
        {
            messages.push_back(Engine::tr("{item} can't be identified by your party: take it to a shop",
                {{"item", ItemRuntime::displayName(item, definition)}}));
        }
    }

    if (counted)
    {
        item.rulesetFields.failedRepairs = uint8_t(repairs);
        item.rulesetFields.failedIdentifies = uint8_t(identifies);
    }

    return (item.broken && repairs < MawMaxFailedRepairs && !rollers.repairers.empty())
        || (!item.identified && ItemRuntime::requiresIdentification(definition)
            && identifies < MawMaxFailedIdentifies && !rollers.identifiers.empty());
}
}

bool MawItemRules::skillClicksRepairAndIdentify() const
{
    return m_rules.options().challengeMode != RulesetChallengeMode::Austerity;
}

std::optional<bool> MawItemRules::identifyOutsideBags(
    const Party &party,
    InventoryItem &item,
    const ItemDefinition &definition,
    std::string &statusText) const
{
    if (m_rules.options().challengeMode != RulesetChallengeMode::Austerity)
    {
        return std::nullopt;
    }

    const bool counted = mawCountsRepairIdentifyFailures(item, definition);
    const uint64_t key = mawRepairIdentifyItemKey(item);
    statusText = Engine::tr("Identify Failed");

    if (item.identified || (counted && item.rulesetFields.failedIdentifies > 0)
        || (!counted && m_identifyTriedOutsideBags.contains(key)))
    {
        return false;
    }

    // An identify hireling always identifies; without one, nobody with the skill uses up nothing.
    const std::vector<int> identifiers = repairIdentifyRollers(party, SharedSkill::IdentifyItem);
    bool identified = party.canIdentifyItem(definition);

    if (!identified && identifiers.empty())
    {
        return false;
    }

    // The try draws from the item's own stream: the same item tried again after a load fares the same.
    RandomStream stream(randomStreamKey(m_rules.randomRootSeed(), RandomDomain::RepairIdentify, 2, key));
    identified = identified
        || repairIdentifySucceeds(identifiers,
            mawIdentifyRollLevel(item, definition, m_rules.state().totalLevel(), 0), stream);

    if (identified)
    {
        item.identified = true;
        statusText = Engine::tr("Identified {item}.", {{"item", ItemRuntime::displayName(item, definition)}});
        return true;
    }

    if (counted)
    {
        item.rulesetFields.failedIdentifies = 1;
    }
    else
    {
        m_identifyTriedOutsideBags.insert(key);
    }

    statusText = Engine::tr("Couldn't identify {item}: take it or leave it",
        {{"item", ItemRuntime::displayName(item, definition)}});
    return false;
}

std::vector<std::string> MawItemRules::rollRepairIdentify(Party &party, uint64_t firstTick, uint64_t ticks) const
{
    std::vector<std::string> messages;
    const ItemTable *pItemTable = m_rules.itemTable();

    if (m_rules.options().challengeMode != RulesetChallengeMode::Austerity || pItemTable == nullptr)
    {
        return messages;
    }

    RepairIdentifyRollers rollers;
    rollers.repairers = repairIdentifyRollers(party, SharedSkill::RepairItem);
    rollers.identifiers = repairIdentifyRollers(party, SharedSkill::IdentifyItem);
    rollers.totalLevel = m_rules.state().totalLevel();
    bool wornRepaired = false;

    for (uint64_t tick = firstTick; tick - firstTick < ticks; ++tick)
    {
        RandomStream stream(randomStreamKey(m_rules.randomRootSeed(), RandomDomain::RepairIdentify, 1, tick));
        bool pending = false;
        const auto roll = [&](InventoryItem &item)
        {
            const ItemDefinition *pDefinition =
                item.objectDescriptionId != 0 ? pItemTable->get(item.objectDescriptionId) : nullptr;

            if (pDefinition != nullptr)
            {
                pending = rollRepairIdentifyItem(party, item, *pDefinition, rollers, stream, messages) || pending;
            }
        };

        // The event fires for each member still alive, over the bags (all of them, not only the open one) and what
        // the member wears.
        for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
        {
            Character &member = *party.member(memberIndex);

            if (member.conditions.test(size_t(CharacterCondition::Dead))
                || member.conditions.test(size_t(CharacterCondition::Petrified))
                || member.conditions.test(size_t(CharacterCondition::Eradicated)))
            {
                continue;
            }

            for (InventoryItem &item : member.inventory)
            {
                roll(item);
            }

            for (auto &[bag, items] : member.rulesetState.storedBags)
            {
                for (InventoryItem &item : items)
                {
                    roll(item);
                }
            }

            for (uint8_t slot = 0; slot <= uint8_t(EquipmentSlot::Ring6); ++slot)
            {
                std::optional<InventoryItem> worn = party.equippedItem(memberIndex, EquipmentSlot(slot));
                EquippedItemRuntimeState *pState = party.equippedItemRuntimeMutable(memberIndex, EquipmentSlot(slot));

                if (!worn || pState == nullptr)
                {
                    continue;
                }

                roll(*worn);
                wornRepaired = wornRepaired || (pState->broken && !worn->broken);
                pState->broken = worn->broken;
                pState->identified = worn->identified;
                pState->rulesetFields = worn->rulesetFields;
            }
        }

        // The party's pouches hold what MAW keeps in the bags (the quest pouch's items need neither).
        for (const ItemPouch pouch : {ItemPouch::Crafting, ItemPouch::Alchemy, ItemPouch::Loot})
        {
            for (InventoryItem &item : party.pouchItemsMutable(pouch))
            {
                roll(item);
            }
        }

        if (!pending)
        {
            break;
        }
    }

    if (wornRepaired)
    {
        party.rebuildMagicalBonusesFromBuffs();
    }

    return messages;
}

bool MawItemRules::openSealedItem(InventoryItem &item, const Character &reader) const
{
    const int school = sealedBookSchool(item);
    const ItemTable *pItemTable = m_rules.itemTable();
    const ItemDefinition *pBook =
        school > 0 && pItemTable != nullptr ? pItemTable->get(item.rulesetFields.craftState) : nullptr;

    if (pBook == nullptr)
    {
        return false;
    }

    const CharacterSkill *pSkill = reader.findSkill(std::string(SealedBookSchools[school - 1]) + "Magic");

    if (pSkill == nullptr || pSkill->mastery < sealedBookMastery(*pBook))
    {
        return false;
    }

    item.objectDescriptionId = pBook->itemId;
    item.rulesetFields.craftState = 0;
    return true;
}

std::vector<ItemInspectLine> MawItemRules::comparisonLines(
    const Party &party,
    size_t memberIndex,
    const InventoryItem &item,
    const ItemDefinition &itemDefinition) const
{
    static constexpr std::array<const char *, 13> Wearable = {
        "Weapon", "Weapon2", "Weapon1or2", "Missile", "Armor", "Shield", "Helm", "Belt", "Cloak", "Gauntlets", "Boots",
        "Ring", "Amulet"};
    const Character *pMember = party.member(memberIndex);

    const bool comparable = std::find(Wearable.begin(), Wearable.end(), itemDefinition.equipStat) != Wearable.end();

    // A wand's blows are no weapon's numbers: it gets the refusal alone.
    if (pMember == nullptr || party.itemTable() == nullptr || (!comparable && itemDefinition.equipStat != "WeaponW"))
    {
        return {};
    }

    // Why it would not go on, in place of numbers it cannot give (DEVIATIONS).
    if (const std::optional<std::string> refusal = party.wearRefusal(memberIndex, item))
    {
        return {ItemInspectLine{.text = *refusal, .color = 0xff0000u}};
    }

    if (!comparable)
    {
        return {};
    }

    const std::optional<CharacterEquipPlan> plan =
        GameMechanics::resolveEitherHandEquipPlan(*pMember, itemDefinition, party.itemTable(), nullptr);

    // A level too low is already said by the popup's red "Level required".
    if (!plan || int(pMember->level) < levelRequirement(itemDefinition, item.rulesetFields))
    {
        return {};
    }

    // The party's numbers as worn and with the item worn instead: two copies of it, rebuilt alike. What the item
    // pushes out of another slot (a two-hander the shield, a shield the two-hander, the Marksman's other ranged weapon)
    // comes off in the trial too.
    Party baseline = party;
    Party trial = party;

    for (const std::optional<EquipmentSlot> &slot :
        {plan->displacedSlot, ClassWeapons::excludedSlot(*pMember, itemDefinition, party.itemTable())})
    {
        if (slot && *slot != plan->targetSlot)
        {
            trial.forceEquippedItem(memberIndex, *slot, InventoryItem{});
        }
    }

    trial.forceEquippedItem(memberIndex, plan->targetSlot, item);

    baseline.refreshAfterGearChange(memberIndex);
    const int partyCount = int(party.members().size());
    std::optional<MawClassBlasterShot> shot;
    // Gear works through the party's auras too (a staff's resistance, Herondale's Lost Shield, the Lucky Hat), which
    // the rules keep for the party in play: each copy's own for its numbers, and the party's put back after them.
    const auto report = [&](Party &source)
    {
        const MawPartyRuntime kept = m_rules.partyRuntime();
        m_rules.spellRules().updateAuras(source, 0.0f);
        const Character &wearer = *source.member(memberIndex);
        const MawPowerReport numbers = mawPowerReport(m_rules, wearer, *source.itemTable(),
            source.standardItemEnchantTable(), source.specialItemEnchantTable(), partyCount);
        shot = mawClassBlasterShot(m_rules, wearer, *source.itemTable(), source.standardItemEnchantTable(),
            source.specialItemEnchantTable());
        m_rules.partyRuntime() = kept;
        return numbers;
    };
    const MawPowerReport before = report(baseline);
    const MawPowerReport after = report(trial);
    const double powerBefore = std::max({before.melee, before.ranged, before.spell});
    const double powerAfter = std::max({after.melee, after.ranged, after.spell});
    std::vector<ItemInspectLine> lines;
    const auto addLine = [&lines](std::string_view name, double before, double after)
    {
        const double change = before > 0 ? mawRound((after / before - 1) * 10000) / 100 : 0;

        if (change == 0)
        {
            return;
        }

        std::ostringstream text;
        text << (change > 0 ? "+" : "") << change;
        lines.push_back({Engine::tr("{name}: {change}%", {{"name", Engine::tr(name)}, {"change", text.str()}}),
            change > 0 ? 0x00ff00u : 0xff0000u});
    };
    addLine(Engine::trNoop("Power"), powerBefore, powerAfter);
    addLine(Engine::trNoop("Vitality"), before.vitality, after.vitality);

    // A blaster in the hands of a class that shoots it as a bow (the Marksman's): the shot it would fire (the trial's,
    // reported last).
    if (shot)
    {
        lines.push_back({Engine::tr("Your shot: {minimum}-{maximum} damage, recovery {recovery}",
                             {{"minimum", shot->minimum}, {"maximum", shot->maximum},
                                 {"recovery", formatSpeed(shot->delay)}}),
            0xffffff});
    }

    return lines;
}

std::optional<std::string> MawItemRules::itemDescription(const InventoryItem &item, const Character *pViewer) const
{
    const ItemTable *pItemTable = m_rules.itemTable();

    if (const int school = sealedBookSchool(item); school > 0 && pItemTable != nullptr)
    {
        const ItemDefinition *pSealed = pItemTable->get(item.objectDescriptionId);
        const ItemDefinition *pBook = pItemTable->get(item.rulesetFields.craftState);

        if (pSealed != nullptr && pBook != nullptr)
        {
            static constexpr std::array<std::string_view, 5> MasteryNames = {"", Engine::trNoop("Novice"),
                Engine::trNoop("Expert"), Engine::trNoop("Master"), Engine::trNoop("Grandmaster")};
            const std::string_view mastery = MasteryNames[size_t(sealedBookMastery(*pBook))];
            return Engine::localize(pSealed->notes) + "\n\n\f63488"
                + Engine::tr("You need at least {mastery} skill in {school} Magic to open the book",
                    {{"mastery", mastery.empty() ? std::string() : Engine::tr(mastery)},
                        {"school", Engine::tr(SealedBookSchools[school - 1])}})
                + "\f00000";
        }
    }

    // An artifact's description without MMMerge's "(Special Powers: ...)" numbers and leading "(...)" summary, which
    // MAW's popup replaces with its own lines (Tooltip.lua:495-534, audit FITM-2-5). An artifact with its own effects
    // has no such lines: its "(Effects: ...)" note stays.
    if (const MawArtifact *pArtifact = m_rules.itemData().artifact(item.objectDescriptionId);
        pItemTable != nullptr && pArtifact != nullptr && !pArtifact->ownEffects)
    {
        if (const ItemDefinition *pDefinition = pItemTable->get(item.objectDescriptionId))
        {
            // Looked up whole, then cut: the translations are of the whole text.
            return mawArtifactDescription(pDefinition->notes, ItemRuntime::localizedDescription(*pDefinition));
        }
    }

    const std::string *pText = m_rules.textData().findItemText(item.objectDescriptionId);

    if (pText == nullptr)
    {
        return m_rules.gameRules().crafting.materialDescription(item);
    }

    constexpr int PowerCap = 500;
    const int power = std::min(int(item.standardEnchantPower), PowerCap);
    const PotionRules &potions = m_rules.gameRules().potions;
    // A potion's copy of an aura: the buff's percent, the stat percent (Day of the Gods' wider one), the flat value.
    const auto auraPercent = [power](uint32_t spellId)
    {
        return mawRound(mawBuffMultiplier(int(spellId), mawPotionAuraSkill(spellId, power)) * 1000) / 10;
    };
    const int step = power / 50;
    const int bestStep = pViewer != nullptr && pViewer->rulesetState.potionSteps.contains(item.objectDescriptionId)
        ? pViewer->rulesetState.potionSteps.at(item.objectDescriptionId)
        : 0;
    const std::unordered_map<std::string, double> values = {
        {"heal_small", mawRound(20 + potions.estimatedPool(PotionPool::HitPoints, power) * 0.25)},
        {"mana_small", mawRound(10 + potions.estimatedPool(PotionPool::SpellPoints, power) * 0.25)},
        {"heal_large", mawRound(50 + potions.estimatedPool(PotionPool::HitPoints, power) * 0.35)},
        {"mana_large", mawRound(50 + potions.estimatedPool(PotionPool::SpellPoints, power) * 0.35)},
        {"haste", auraPercent(5)},
        {"heroism", auraPercent(51)},
        {"shield", auraPercent(17)},
        {"stat", mawRound(mawAuraStatPercent(mawPotionAuraSkill(46, power), false))},
        {"stat_light", mawRound(mawAuraStatPercent(mawPotionAuraSkill(83, power), true))},
        {"protection", mawRound(mawAuraFlat(20, 2, mawPotionAuraLevel(power), mawPotionAuraSkill(85, power) / 1.4))},
        {"meditation", std::ceil(std::sqrt(power) / 1.5) + 1},
        {"step", step},
        {"skill_points", 5 * step * step + 15 * step},
        {"best_step", bestStep},
        {"best_skill_points", 5 * bestStep * bestStep + 15 * bestStep},
    };
    return mawFillText(*pText, values);
}

void MawItemRules::trimMercenaryItem(InventoryItem &item, std::mt19937 &rng) const
{
    // A mercenary's gear is plain: MAW clears the bits that hold its rarity, legendary affix, Celestial status, drop
    // level and quality (BonusExpireTime = 0, NPCMercenaries.lua:348; SKL-4).
    item.rulesetFields.lootRarity = 0;
    item.rulesetFields.ancientTier = 0;
    item.rulesetFields.legendaryAffixId = 0;
    item.rulesetFields.dropLevel = 0;
    item.rulesetFields.qualityPercent = 0;
    // The same field holds the repair and identify failures (zzzzzzMaw_RepairIdentify.lua:21-22).
    item.rulesetFields.failedRepairs = 0;
    item.rulesetFields.failedIdentifies = 0;

    if (item.specialEnchantId == 0 || item.rulesetFields.secondStandardEnchantId == 0)
    {
        return;
    }

    if (std::uniform_real_distribution<double>(0.0, 1.0)(rng) < 0.5)
    {
        item.specialEnchantId = 0;
    }
    else
    {
        item.rulesetFields.secondStandardEnchantId = 0;
        item.rulesetFields.secondStandardEnchantPower = 0;
    }
}

bool MawItemRules::canDropToWorld(const InventoryItem &item, const ItemDefinition &definition) const
{
    if (m_rules.options().challengeMode == RulesetChallengeMode::BeyondMadness
        && m_rules.dimensionData().mapItemId() != 0 && item.objectDescriptionId == m_rules.dimensionData().mapItemId())
    {
        return false;
    }

    if (riftBound(item))
    {
        return false;
    }

    return ItemRules::canDropToWorld(item, definition);
}
}
