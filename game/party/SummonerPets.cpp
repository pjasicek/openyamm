#include "game/party/SummonerPets.h"

#include "game/gameplay/GameMechanics.h"
#include "game/party/SpellIds.h"
#include "game/tables/MonsterTable.h"

#include <yaml-cpp/yaml.h>

#include <algorithm>
#include <cmath>
#include <exception>

namespace OpenYAMM::Game
{
namespace
{
constexpr int AnchorLevelCount = 255;
constexpr std::array<const char *, 4> MasteryKeys = {"novice", "expert", "master", "grandmaster"};

size_t masteryIndex(SkillMastery mastery)
{
    switch (mastery)
    {
        case SkillMastery::Expert:
            return 1;
        case SkillMastery::Master:
            return 2;
        case SkillMastery::Grandmaster:
            return 3;
        default:
            return 0;
    }
}

double median(std::vector<double> values)
{
    if (values.empty())
    {
        return 0.0;
    }

    std::sort(values.begin(), values.end());
    const size_t middle = values.size() / 2;
    return values.size() % 2 == 1 ? values[middle] : (values[middle - 1] + values[middle]) / 2.0;
}

bool readNumber(const YAML::Node &node, const char *pKey, double &value, std::string &error)
{
    const YAML::Node field = node[pKey];

    if (!field)
    {
        return true;
    }

    try
    {
        value = field.as<double>();
        return true;
    }
    catch (const std::exception &)
    {
        error = std::string("pets.yml: '") + pKey + "' is not a number";
        return false;
    }
}

bool readNumber(const YAML::Node &node, const char *pKey, float &value, std::string &error)
{
    double number = value;

    if (!readNumber(node, pKey, number, error))
    {
        return false;
    }

    value = float(number);
    return true;
}

// A number per Summoning mastery: {novice, expert, master, grandmaster} (a missing one stays as it was).
bool readMasteryInts(const YAML::Node &node, const char *pKey, std::array<int, 4> &values, std::string &error)
{
    const YAML::Node field = node[pKey];

    if (!field)
    {
        return true;
    }

    if (!field.IsMap())
    {
        error = std::string("pets.yml: '") + pKey + "' is not {novice, expert, master, grandmaster}";
        return false;
    }

    for (size_t index = 0; index < MasteryKeys.size(); ++index)
    {
        double value = values[index];

        if (!readNumber(field, MasteryKeys[index], value, error))
        {
            return false;
        }

        values[index] = int(std::lround(value));
    }

    return true;
}

// A distance that differs indoors and outdoors: {indoor, outdoor}.
bool readPlaces(const YAML::Node &node, const char *pKey, float &indoor, float &outdoor, std::string &error)
{
    const YAML::Node field = node[pKey];

    if (!field)
    {
        return true;
    }

    if (!field.IsMap())
    {
        error = std::string("pets.yml: '") + pKey + "' is not {indoor, outdoor}";
        return false;
    }

    return readNumber(field, "indoor", indoor, error) && readNumber(field, "outdoor", outdoor, error);
}

std::optional<SummonedPetKind> petKindFromKey(const std::string &key)
{
    if (key == "beast")
    {
        return SummonedPetKind::Beast;
    }

    if (key == "fiend")
    {
        return SummonedPetKind::Fiend;
    }

    if (key == "swarm")
    {
        return SummonedPetKind::Swarm;
    }

    if (key == "champion")
    {
        return SummonedPetKind::Champion;
    }

    return std::nullopt;
}

bool readRulesetRow(const YAML::Node &node, SummonerPetRulesetRow &row, std::string &error)
{
    if (!node)
    {
        return true;
    }

    if (!readNumber(node, "reserve_percent", row.reservePercent, error)
        || !readNumber(node, "cooldown_seconds", row.cooldownSeconds, error)
        || !readNumber(node, "hp_scale", row.hpScale, error)
        || !readNumber(node, "damage_scale", row.damageScale, error)
        || !readNumber(node, "armor_scale", row.armorScale, error)
        || !readNumber(node, "beast_min_damage", row.beastMinDamage, error)
        || !readNumber(node, "extra_summoner_share", row.extraSummonerShare, error))
    {
        return false;
    }

    if (row.extraSummonerShare < 0.0 || row.extraSummonerShare > 1.0)
    {
        error = "pets.yml: 'extra_summoner_share' is not between 0 and 1";
        return false;
    }

    if (const YAML::Node minLevel = node["anchor_min_level"])
    {
        double level = 0.0;

        if (!readNumber(node, "anchor_min_level", level, error) || level < 1.0 || level > AnchorLevelCount)
        {
            error = error.empty() ? "pets.yml: 'anchor_min_level' is not a level from 1" : error;
            return false;
        }

        row.anchorMinLevel = int(level);
    }

    if (node["skill_percent"])
    {
        double skillPercent = 0.0;

        if (!readNumber(node, "skill_percent", skillPercent, error))
        {
            return false;
        }

        row.skillPercent = skillPercent;
    }

    if (const YAML::Node shares = node["kind_damage_share"])
    {
        for (const auto &entry : shares)
        {
            const std::string key = entry.first.as<std::string>();
            const std::optional<SummonedPetKind> kind = petKindFromKey(key);
            double share = 0.0;

            if (!kind || (*kind != SummonedPetKind::Beast && *kind != SummonedPetKind::Fiend)
                || !readNumber(shares, key.c_str(), share, error) || share <= 0.0)
            {
                error = error.empty() ? "pets.yml: 'kind_damage_share' takes beast and fiend, above 0" : error;
                return false;
            }

            (*kind == SummonedPetKind::Beast ? row.beastDamageShare : row.fiendDamageShare) = share;
        }
    }

    if (node["mastery_resistance"])
    {
        std::array<int, 4> resistance = {};

        if (!readMasteryInts(node, "mastery_resistance", resistance, error))
        {
            return false;
        }

        row.masteryResistance = resistance;
    }

    if (const YAML::Node points = node["level_scale"])
    {
        for (const YAML::Node &point : points)
        {
            if (!point.IsSequence() || point.size() != 2)
            {
                error = "pets.yml: 'level_scale' is not a list of [level, factor]";
                return false;
            }

            try
            {
                const int level = point[0].as<int>();
                const double factor = point[1].as<double>();

                if (level < 1 || factor <= 0.0 || (!row.levelScale.empty() && level <= row.levelScale.back().first))
                {
                    error = "pets.yml: 'level_scale' needs rising levels from 1 and factors above 0";
                    return false;
                }

                row.levelScale.emplace_back(level, factor);
            }
            catch (const std::exception &)
            {
                error = "pets.yml: 'level_scale' is not a list of [level, factor]";
                return false;
            }
        }
    }

    return true;
}

}

const char *petModeName(PetMode mode)
{
    switch (mode)
    {
        case PetMode::Stay:
            return "stay";
        case PetMode::Follow:
            return "follow";
        case PetMode::Aggressive:
            return "aggressive";
        default:
            return "defend";
    }
}

SummonedPetKind summonedPetKindForSpell(uint32_t spellId)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::SummonBeast:
            return SummonedPetKind::Beast;
        case SpellId::SummonFiend:
            return SummonedPetKind::Fiend;
        default:
            return SummonedPetKind::None;
    }
}

uint32_t summonSpellForPetKind(SummonedPetKind kind)
{
    switch (kind)
    {
        case SummonedPetKind::Beast:
            return spellIdValue(SpellId::SummonBeast);
        case SummonedPetKind::Fiend:
            return spellIdValue(SpellId::SummonFiend);
        default:
            return 0;
    }
}

size_t summonerPetCap(SkillMastery mastery)
{
    return mastery >= SkillMastery::Expert ? 2 : 1;
}

SummonedPetKind petRole(const SummonedPet &pet)
{
    return isCalledPet(pet.kind) ? pet.kind : pet.role;
}

bool isCalledPet(SummonedPetKind kind)
{
    return kind == SummonedPetKind::Beast || kind == SummonedPetKind::Fiend;
}

void advanceSummonedPetTimers(std::vector<SummonedPet> &pets, float seconds)
{
    if (seconds <= 0.0f)
    {
        return;
    }

    for (SummonedPet &pet : pets)
    {
        if (pet.currentHp > 0 && pet.currentHp < pet.maxHp && !pet.killRequested)
        {
            pet.pendingRegen = std::min(double(pet.maxHp), pet.pendingRegen + pet.regenPerSecond * seconds);
        }
        else
        {
            pet.pendingRegen = 0.0;
        }

        if (pet.wardSeconds > 0.0f)
        {
            pet.wardSeconds = std::max(0.0f, pet.wardSeconds - seconds);

            if (pet.wardSeconds <= 0.0f)
            {
                pet.wardHp = 0;
                pet.wardToBody = true;
            }
        }

        if (pet.empowerSeconds > 0.0f)
        {
            pet.empowerSeconds = std::max(0.0f, pet.empowerSeconds - seconds);
            pet.empowerPercent = pet.empowerSeconds > 0.0f ? pet.empowerPercent : 0;
        }

        if (pet.remainingSeconds > 0.0f)
        {
            pet.remainingSeconds = std::max(0.0f, pet.remainingSeconds - seconds);
        }

        pet.bulwarkSeconds = std::max(0.0f, pet.bulwarkSeconds - seconds);
    }

    // A timed pet whose time ran out goes; its body, no longer claimed, vanishes (SummonerPetRuntime).
    std::erase_if(pets,
        [](const SummonedPet &pet) { return !isCalledPet(pet.kind) && pet.remainingSeconds <= 0.0f; });
}

std::optional<SummonerPetTable> SummonerPetTable::parse(const std::string &yamlText, std::string &error)
{
    SummonerPetTable table;

    try
    {
        const YAML::Node root = YAML::Load(yamlText);

        if (!root || !root.IsMap())
        {
            error = "pets.yml: not a map";
            return std::nullopt;
        }

        if (!readNumber(root, "follow_distance", table.followDistance, error)
            || !readNumber(root, "guard_distance", table.guardDistance, error)
            || !readNumber(root, "guard_size_share", table.guardSizeShare, error)
            || !readNumber(root, "guard_angle", table.guardAngleDegrees, error)
            || !readNumber(root, "view_clear_angle", table.viewClearDegrees, error)
            || !readPlaces(root, "engage_radius", table.engageRadiusIndoor, table.engageRadiusOutdoor, error)
            || !readPlaces(root, "guard_radius", table.guardRadiusIndoor, table.guardRadiusOutdoor, error)
            || !readPlaces(root, "leash", table.leashIndoor, table.leashOutdoor, error)
            || !readPlaces(root, "aggressive_engage_radius", table.aggressiveEngageRadiusIndoor,
                table.aggressiveEngageRadiusOutdoor, error)
            || !readPlaces(root, "aggressive_leash", table.aggressiveLeashIndoor, table.aggressiveLeashOutdoor, error)
            || !readNumber(root, "stay_reach", table.stayReach, error)
            || !readNumber(root, "fiend_range", table.fiendRange, error)
            || !readNumber(root, "fight_slack", table.fightSlack, error)
            || !readNumber(root, "melee_reach", table.meleeReach, error)
            || !readNumber(root, "threat_memory_seconds", table.threatMemorySeconds, error)
            || !readNumber(root, "recall_cooldown_seconds", table.recallCooldownSeconds, error)
            || !readNumber(root, "taunt_reach", table.tauntReach, error)
            || !readNumber(root, "teleport_distance", table.teleportDistance, error)
            || !readNumber(root, "stuck_seconds", table.stuckSeconds, error)
            || !readNumber(root, "melee_reach_height", table.meleeReachHeight, error)
            || !readNumber(root, "skill_percent", table.skillPercent, error)
            || !readNumber(root, "stat_divisor", table.statDivisor, error)
            || !readNumber(root, "grandmaster_pair_share", table.grandmasterPairShare, error))
        {
            return std::nullopt;
        }

        if (const YAML::Node steps = root["mastery_step"])
        {
            for (size_t index = 0; index < MasteryKeys.size(); ++index)
            {
                if (!readNumber(steps, MasteryKeys[index], table.masteryStep[index], error))
                {
                    return std::nullopt;
                }
            }
        }

        if (!readMasteryInts(root, "mastery_resistance", table.masteryResistance, error))
        {
            return std::nullopt;
        }

        if (const YAML::Node faces = root["hud_faces"])
        {
            for (const auto &entry : faces)
            {
                table.hudFaces[int16_t(entry.first.as<int>())] = entry.second.as<std::string>();
            }
        }

        if (const YAML::Node kinds = root["kinds"])
        {
            for (const auto &entry : kinds)
            {
                const std::string key = entry.first.as<std::string>();
                const std::optional<SummonedPetKind> kind = petKindFromKey(key);

                if (!kind)
                {
                    error = "pets.yml: unknown kind '" + key + "'";
                    return std::nullopt;
                }

                SummonerPetKindRow row;
                row.kind = *kind;
                const YAML::Node node = entry.second;
                double spellId = 0.0;

                if (!readNumber(node, "spell", spellId, error)
                    || !readNumber(node, "hp_share", row.hpShare, error)
                    || !readNumber(node, "damage_share", row.damageShare, error)
                    || !readNumber(node, "armor_share", row.armorShare, error))
                {
                    return std::nullopt;
                }

                row.spellId = uint32_t(spellId);

                if (const YAML::Node pool = node["pool"])
                {
                    for (size_t index = 0; index < MasteryKeys.size(); ++index)
                    {
                        double monsterId = 0.0;

                        if (!readNumber(pool, MasteryKeys[index], monsterId, error))
                        {
                            return std::nullopt;
                        }

                        row.pool[index] = int16_t(monsterId);
                    }
                }

                table.kinds.push_back(row);
            }
        }

        if (const YAML::Node rulesets = root["rulesets"])
        {
            if (!readRulesetRow(rulesets["standard"], table.standard, error)
                || !readRulesetRow(rulesets["maw"], table.maw, error))
            {
                return std::nullopt;
            }
        }

        if (const YAML::Node champion = root["champion"])
        {
            double beast = 0.0;
            double fiend = 0.0;

            if (!readNumber(champion, "beast", beast, error) || !readNumber(champion, "fiend", fiend, error))
            {
                return std::nullopt;
            }

            table.championBeast = int16_t(beast);
            table.championFiend = int16_t(fiend);
        }
    }
    catch (const std::exception &exception)
    {
        error = std::string("pets.yml: ") + exception.what();
        return std::nullopt;
    }

    return table;
}

const SummonerPetKindRow *SummonerPetTable::kindRow(SummonedPetKind kind) const
{
    const auto found = std::find_if(kinds.begin(), kinds.end(),
        [kind](const SummonerPetKindRow &row) { return row.kind == kind; });
    return found != kinds.end() ? &*found : nullptr;
}

int16_t SummonerPetTable::lowestPoolMonster(SummonedPetKind kind) const
{
    const SummonerPetKindRow *pRow = kindRow(kind);

    if (pRow == nullptr)
    {
        return 0;
    }

    const auto found = std::find_if(pRow->pool.begin(), pRow->pool.end(), [](int16_t id) { return id != 0; });
    return found != pRow->pool.end() ? *found : 0;
}

int16_t SummonerPetTable::championMonster(SummonedPetKind role) const
{
    return role == SummonedPetKind::Fiend ? championFiend : role == SummonedPetKind::Beast ? championBeast : 0;
}

double SummonerPetRulesetRow::levelFactor(int level) const
{
    if (levelScale.empty())
    {
        return 1.0;
    }

    if (level <= levelScale.front().first)
    {
        return levelScale.front().second;
    }

    for (size_t index = 1; index < levelScale.size(); ++index)
    {
        const std::pair<int, double> &low = levelScale[index - 1];
        const std::pair<int, double> &high = levelScale[index];

        if (level <= high.first)
        {
            const double t = std::log(double(level) / low.first) / std::log(double(high.first) / low.first);
            return std::exp(std::log(low.second) + t * (std::log(high.second) - std::log(low.second)));
        }
    }

    return levelScale.back().second;
}

double SummonerPetRulesetRow::damageShare(const SummonerPetKindRow &kindRow) const
{
    if (kindRow.kind == SummonedPetKind::Beast && beastDamageShare)
    {
        return *beastDamageShare;
    }

    if (kindRow.kind == SummonedPetKind::Fiend && fiendDamageShare)
    {
        return *fiendDamageShare;
    }

    return kindRow.damageShare;
}

double SummonerPetRulesetRow::summonerShare(int summoners) const
{
    const int count = std::max(1, summoners);
    return (1.0 + (count - 1) * extraSummonerShare) / count;
}

const SummonerPetRulesetRow &SummonerPetTable::rulesetRow(const std::string &rulesetRow) const
{
    return rulesetRow == "maw" ? maw : standard;
}

int petBodyResistance(int rowResistance, const PetBodyNumbers &body, CombatDamageType type)
{
    if (type == CombatDamageType::Energy || type == CombatDamageType::Irresistible)
    {
        return rowResistance;
    }

    int bonus = body.resistanceBonus;
    if (type >= CombatDamageType::Fire && type <= CombatDamageType::Body)
    {
        bonus += body.resistanceBuffs[int(type) - int(CombatDamageType::Fire)];
    }
    else if (type == CombatDamageType::Arcane)
    {
        int total = 0;
        for (int resistance : body.resistanceBuffs)
        {
            total += resistance;
        }
        bonus += total / 9;
    }
    return petBodyResistance(rowResistance, bonus);
}

int SummonerPetTable::resistanceBonus(const std::string &rulesetRowId, SkillMastery mastery) const
{
    if (mastery == SkillMastery::None)
    {
        return 0;
    }

    const SummonerPetRulesetRow &row = rulesetRow(rulesetRowId);
    return std::max(0, row.masteryResistance.value_or(masteryResistance)[masteryIndex(mastery)]);
}

std::string SummonerPetTable::hudFace(int16_t monsterId) const
{
    const auto found = hudFaces.find(monsterId);
    return found != hudFaces.end() ? found->second : std::string();
}

int16_t SummonerPetTable::poolMonster(SummonedPetKind kind, SkillMastery mastery) const
{
    const SummonerPetKindRow *pRow = kindRow(kind);

    if (pRow == nullptr || mastery == SkillMastery::None)
    {
        return 0;
    }

    for (size_t index = masteryIndex(mastery) + 1; index-- > 0;)
    {
        if (pRow->pool[index] != 0)
        {
            return pRow->pool[index];
        }
    }

    return 0;
}

SummonedPetAnchor SummonerPetTable::standardAnchor(const MonsterTable &monsterTable, int level) const
{
    if (m_pAnchorTable != &monsterTable || m_standardAnchors.empty())
    {
        m_standardAnchors = buildStandardPetAnchors(monsterTable);
        m_pAnchorTable = &monsterTable;
    }

    if (m_standardAnchors.empty())
    {
        return {};
    }

    const size_t index = size_t(std::clamp(std::max(level, standard.anchorMinLevel), 1, AnchorLevelCount) - 1);
    return m_standardAnchors[std::min(index, m_standardAnchors.size() - 1)];
}

std::vector<SummonedPetAnchor> buildStandardPetAnchors(const MonsterTable &monsterTable)
{
    struct Sample
    {
        int level = 0;
        double hp = 0.0;
        double damage = 0.0;
        double armorClass = 0.0;
    };

    std::vector<Sample> samples;
    int topLevel = 0;

    for (const auto &[id, stats] : monsterTable.statsEntries())
    {
        static_cast<void>(id);
        const MonsterTable::MonsterStatsEntry::DamageProfile &attack = stats.attack1Damage;
        const double averageBlow =
            attack.diceRolls * (attack.diceSides + 1) / 2.0 + attack.bonus;

        if (stats.level <= 0 || stats.hitPoints <= 0 || averageBlow <= 0.0)
        {
            continue;
        }

        const double recoveryTicks = std::max(stats.recovery, 30);
        samples.push_back({stats.level, double(stats.hitPoints), averageBlow * 100.0 / recoveryTicks,
            double(std::max(stats.armorClass, 0))});
        topLevel = std::max(topLevel, stats.level);
    }

    std::vector<SummonedPetAnchor> anchors;

    if (samples.empty())
    {
        return anchors;
    }

    const auto bandAround = [&samples](int level)
    {
        const int halfWidth = std::max(1, level / 10);
        std::vector<double> hp;
        std::vector<double> damage;
        std::vector<double> armor;

        for (const Sample &sample : samples)
        {
            if (std::abs(sample.level - level) <= halfWidth)
            {
                hp.push_back(sample.hp);
                damage.push_back(sample.damage);
                armor.push_back(sample.armorClass);
            }
        }

        if (hp.empty())
        {
            return std::optional<SummonedPetAnchor>();
        }

        return std::optional<SummonedPetAnchor>(SummonedPetAnchor{median(hp), median(damage), median(armor)});
    };

    // The band of the strongest monsters, which levels above them grow from.
    std::optional<SummonedPetAnchor> topBand;
    int topBandLevel = topLevel;

    while (!topBand && topBandLevel > 0)
    {
        topBand = bandAround(topBandLevel);
        topBandLevel -= topBand ? 0 : 1;
    }

    anchors.reserve(AnchorLevelCount);
    SummonedPetAnchor previous = {};

    for (int level = 1; level <= AnchorLevelCount; ++level)
    {
        if (level > topBandLevel && topBand)
        {
            const double growth = double(level) / double(std::max(1, topBandLevel));
            anchors.push_back({topBand->hp * growth, topBand->damage * growth, topBand->armorClass});
            continue;
        }

        // A level no monster stands near keeps the band below it.
        const std::optional<SummonedPetAnchor> band = bandAround(level);
        previous = band.value_or(previous);
        anchors.push_back(previous);
    }

    // Levels below the weakest monsters take the first band there is.
    const auto firstFilled = std::find_if(anchors.begin(), anchors.end(),
        [](const SummonedPetAnchor &anchor) { return anchor.hp > 0.0; });

    if (firstFilled != anchors.end())
    {
        std::fill(anchors.begin(), firstFilled, *firstFilled);
    }

    return anchors;
}

PetNumbers computePetNumbers(const SummonerPetTable &table, const PetScalingInput &input)
{
    PetNumbers numbers;
    const SummonerPetKindRow *pRow = table.kindRow(input.kind);

    if (pRow == nullptr)
    {
        return numbers;
    }

    const SummonerPetRulesetRow &rules = table.rulesetRow(input.maw ? "maw" : "standard");
    const double pairShare = input.pair ? table.grandmasterPairShare : 1.0;
    const double step =
        table.masteryStep[masteryIndex(input.mastery)] * pairShare * rules.levelFactor(input.summonerLevel);
    // Several Summoners in the party share the strength of one and a part (HP and damage, not armour).
    const double stacking = rules.summonerShare(input.summoners);
    const double skill =
        1.0 + rules.skillPercent.value_or(table.skillPercent) / 100.0 * std::max(0, input.skillLevel);
    const double stats = petStatFactor(table, input.maw, input.intellect, input.personality);
    const double hp = pRow->hpShare * rules.hpScale * input.anchor.hp * step * stacking * skill * stats;
    double damage = rules.damageShare(*pRow) * rules.damageScale * input.anchor.damage
        * step * stacking * skill * std::max(0.1, input.recoveryScale);

    if (input.kind == SummonedPetKind::Beast && !input.timed)
    {
        damage = std::max(damage, rules.beastMinDamage * stacking);
    }

    numbers.maxHp = std::max(1, int(std::lround(hp)));
    numbers.damage = std::max(1, int(std::lround(damage * stats)));
    numbers.armorClass = std::max(0, int(std::lround(
        pRow->armorShare * rules.armorScale * input.anchor.armorClass * step * skill * stats)));
    // A separate cut also covers monster missiles. A resistance of 200 would grant outright immunity.
    const int training = 15 * int(masteryIndex(input.mastery)) + 2 * std::clamp(input.skillLevel, 0, 15);
    numbers.protectionPercent = std::min(90, training + int(std::lround(40.0 * (stats - 1.0))));
    numbers.regenPerSecond = numbers.maxHp * std::min(0.02, 0.008 * stats);
    return numbers;
}

double petStatFactor(const SummonerPetTable &table, bool maw, int intellect, int personality)
{
    const int total = std::max(0, intellect) + std::max(0, personality);
    const double early = 0.01 * std::min(total, 50) + 0.003 * std::clamp(total - 50, 0, 100);
    const int extra = std::max(0, total - 150);
    const double late = maw ? extra / std::max(1.0, table.statDivisor)
        : (GameMechanics::primaryStatBonus(total) - GameMechanics::primaryStatBonus(std::min(total, 150))) / 100.0;
    return 1.0 + early + late;
}
}
