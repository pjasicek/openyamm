#include "game/rules/MonsterRules.h"

#include "engine/Localization.h"

#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/rules/ExperienceRules.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/DoomfallAffixes.h"
#include "game/rules/RandomStreams.h"
#include "game/tables/MapStats.h"

#include <algorithm>
#include <cctype>
#include <cmath>
#include <limits>
#include <map>

namespace OpenYAMM::Game
{
namespace
{
void scaleMonster(GameplayMonsterBolsterResult &result, const DoomfallDifficultyFactors &factors)
{
    const auto scale = [](double value, double factor)
    {
        return int(std::clamp(std::round(value * factor), double(std::numeric_limits<int>::min()),
            double(std::numeric_limits<int>::max())));
    };
    const auto scaleAttack = [&](int rolls, int &sides, int &bonus)
    {
        // Scale the mean of each die once. Scaling both the count and sides would square the multiplier.
        if (rolls > 0 && sides > 0)
        {
            sides = std::max(1, scale(sides + 1.0, factors.damage) - 1);
        }
        bonus = scale(bonus, factors.damage);
    };
    const auto scaleSkill = [&](uint32_t skill)
    {
        return skill == 0 ? 0u : uint32_t(std::clamp(std::round(skill * factors.spell), 1.0, double(UINT32_MAX)));
    };

    result.maxHp = std::max(1, scale(result.maxHp, factors.health));
    if (result.rulesetFacts.maxHp > 0)
    {
        result.rulesetFacts.maxHp = result.maxHp;
    }
    result.moveSpeed = uint16_t(std::min(65535, scale(result.moveSpeed, factors.speed)));
    result.calmMoveSpeed = uint16_t(std::min(65535, scale(result.calmMoveSpeed, factors.speed)));
    scaleAttack(result.attack1DamageDiceRolls, result.attack1DamageDiceSides, result.attack1DamageBonus);
    scaleAttack(result.attack2DamageDiceRolls, result.attack2DamageDiceSides, result.attack2DamageBonus);
    result.rulesetFacts.attack1Damage *= float(factors.damage);
    result.rulesetFacts.attack2Damage *= float(factors.damage);
    result.spell1SkillLevel = scaleSkill(result.spell1SkillLevel);
    result.spell2SkillLevel = scaleSkill(result.spell2SkillLevel);
}

// A placed monster's own numbers raise the ones its row and the bolster gave it, and never lower them: against a strong
// party the bolster can pass them. The facts keep the hit points, so that a save tells the monster's wounds from the
// time before it had them.
void applyPlacedNumbers(GameplayMonsterBolsterResult &result, const MonsterTable::PlacedMonsterNumbers &own)
{
    result.maxHp = std::max(result.maxHp, own.hitPoints);
    result.rulesetFacts.maxHp = result.maxHp;
    result.rulesetFacts.level = std::max(result.rulesetFacts.level, own.level);
    result.armorClass = std::max(result.armorClass, own.armorClass);
    const int rolls = own.damage.diceRolls;
    const int sides = own.damage.diceSides;
    const int bonus = own.damage.bonus;

    if (rolls * (sides + 1) + 2 * bonus
        <= result.attack1DamageDiceRolls * (result.attack1DamageDiceSides + 1) + 2 * result.attack1DamageBonus)
    {
        return;
    }

    result.attack1DamageDiceRolls = rolls;
    result.attack1DamageDiceSides = sides;
    result.attack1DamageBonus = bonus;
    result.attack1MissileType = own.missileType;
}
}

GameplayMonsterBolsterResult MonsterRules::resolveMonster(
    const GameplayBolsterRuntimeContext &context,
    const MonsterTable::MonsterStatsEntry &stats,
    const MonsterEntry *pMonsterEntry) const
{
    GameplayMonsterBolsterResult result = resolveMonsterByRules(context, stats, pMonsterEntry);
    result.maxHp = healthForPlayers(context.playerCount, result.maxHp);
    result.rulesetFacts.maxHp = healthForPlayers(context.playerCount, result.rulesetFacts.maxHp);
    if (context.pParty != nullptr && context.pParty->doomfall().difficulty != 2)
    {
        scaleMonster(result, context.pParty->doomfall().factors());
    }
    return result;
}

void MonsterRules::limitGuardStrength(GameplayMonsterBolsterResult &guard, int baseLevel,
    GameplayBolsterRuntimeContext context, std::span<const int16_t> opponents) const
{
    if (!context.pMonsterTable || opponents.empty())
    {
        return;
    }

    // Resolve each distinct troop type once at the map's current difficulty, without the guard's unique/boss rolls.
    context.pExistingFacts = nullptr;
    context.uniqueNameId = 0;
    std::map<int16_t, int> counts;
    for (int16_t id : opponents)
    {
        ++counts[id];
    }

    int count = 0;
    double hp = 0;
    double armor = 0;
    double damage = 0;
    double level = 0;
    const auto meanDamage = [](int rolls, int sides, int bonus)
    {
        return rolls * (sides + 1.0) / 2 + bonus;
    };
    for (const auto &[id, weight] : counts)
    {
        const MonsterTable::MonsterStatsEntry *pStats = context.pMonsterTable->findStatsById(id);
        if (!pStats)
        {
            continue;
        }
        const GameplayMonsterBolsterResult troop =
            resolveMonster(context, *pStats, context.pMonsterTable->findById(id));
        const ActorRulesetFacts &facts = troop.rulesetFacts;
        count += weight;
        hp += double(troop.maxHp) * weight;
        armor += double(troop.armorClass) * weight;
        level += double(facts.level > 0 ? facts.level : pStats->level) * weight;
        damage += weight * (facts.attack1Damage > 0 ? facts.attack1Damage
            : meanDamage(troop.attack1DamageDiceRolls, troop.attack1DamageDiceSides, troop.attack1DamageBonus));
    }
    if (count == 0)
    {
        return;
    }

    // Guards can hold off a soldier, but leave the advantage to the occupying force.
    guard.maxHp = std::min(guard.maxHp, int(std::round(hp / count)));
    guard.armorClass = std::min(guard.armorClass, int(std::round(armor / count)));
    const int levelLimit = std::max(1, int(std::round(level / count)));
    const double damageLimit = std::max(1.0, 0.75 * damage / count);
    const auto limitAttack = [&](int &rolls, int &sides, int &bonus, float &baseDamage)
    {
        // Standard rolls dice. MAW also reads the undivided base directly for monster-versus-monster blows.
        baseDamage = std::min(baseDamage, float(damageLimit));
        if (meanDamage(rolls, sides, bonus) > damageLimit)
        {
            rolls = 1;
            sides = std::max(1, int(damageLimit));
            bonus = int(damageLimit - (sides + 1.0) / 2);
        }
    };
    ActorRulesetFacts &facts = guard.rulesetFacts;
    facts.maxHp = guard.maxHp;
    facts.level = std::min(facts.level > 0 ? facts.level : baseLevel, levelLimit);
    facts.familyLevel = std::min(facts.familyLevel, levelLimit);
    limitAttack(guard.attack1DamageDiceRolls, guard.attack1DamageDiceSides, guard.attack1DamageBonus,
        facts.attack1Damage);
    limitAttack(guard.attack2DamageDiceRolls, guard.attack2DamageDiceSides, guard.attack2DamageBonus,
        facts.attack2Damage);
    guard.spell1SkillLevel = std::min(guard.spell1SkillLevel, uint32_t(levelLimit));
    guard.spell2SkillLevel = std::min(guard.spell2SkillLevel, uint32_t(levelLimit));
}

float MonsterRules::playerHealthFactor(size_t playerCount)
{
    // None since 2026-11-21 (the user's decision): MAW's own multiplayer does not change monster health by the
    // number of players (its getMonsterHealth reads level, difficulty and boss multipliers only), and neither does
    // this game. It was half as much again per extra player. The sizing stays in place for a number to be tried.
    constexpr float HealthPerExtraPlayer = 0.0f;
    return 1.0f + HealthPerExtraPlayer * float(std::max<size_t>(1, playerCount) - 1);
}

int MonsterRules::healthForPlayers(size_t playerCount, int maxHp)
{
    // Rounded up, so that healthWithoutPlayers gives the ruleset's own number back.
    const float factor = playerHealthFactor(playerCount);
    return factor != 1.0f ? int(std::ceil(float(maxHp) * factor)) : maxHp;
}

int MonsterRules::healthWithoutPlayers(size_t playerCount, int maxHp)
{
    const float factor = playerHealthFactor(playerCount);
    return factor != 1.0f ? int(std::lround(float(maxHp) / factor)) : maxHp;
}

GameplayMonsterBolsterResult MonsterRules::resolveMonsterByRules(
    const GameplayBolsterRuntimeContext &context,
    const MonsterTable::MonsterStatsEntry &stats,
    const MonsterEntry *pMonsterEntry) const
{
    GameplayMonsterBolsterResult result = resolveGameplayMonsterBolster(context, stats, pMonsterEntry);

    if (context.pMonsterTable != nullptr)
    {
        if (const MonsterTable::PlacedMonsterNumbers *pOwn = context.pMonsterTable->placedNumbers(context.uniqueNameId))
        {
            applyPlacedNumbers(result, *pOwn);

            // A script's summon under such a name keeps the health it asked for (applySpawnRules).
            if (context.pExistingFacts != nullptr && context.pExistingFacts->bossAffix == 0)
            {
                result.rulesetFacts.bossHealthMultiplier = context.pExistingFacts->bossHealthMultiplier;
                scaleMonster(result, {result.rulesetFacts.bossHealthMultiplier, 1, 1, 1});
            }
        }
    }

    if (context.pExistingFacts != nullptr && context.pExistingFacts->bossAffix != 0)
    {
        result.rulesetFacts = *context.pExistingFacts;
        result.rulesetFacts.maxHp = result.maxHp;
        applyBossAbilities(result, result.rulesetFacts);
        scaleMonster(result,
            {result.rulesetFacts.bossHealthMultiplier, result.rulesetFacts.bossDamageMultiplier, 1, 1});
    }

    return result;
}

bool MonsterRules::placeMapMonsters(
    const GameplayBolsterRuntimeContext &context, std::vector<MapMonsterPlacement> &monsters) const
{
    if (context.pParty == nullptr || context.pParty->doomfall().bosses == 0 || context.pMap == nullptr)
    {
        return false;
    }

    const uint64_t map = randomNameKey(context.pMap->fileName);
    const uint64_t selection = randomStreamKey(context.visitSeed, RandomDomain::BossSelect, map);
    const std::vector<size_t> chosen =
        doomfallBosses(context, monsters, context.pParty->doomfall().bosses, selection);

    for (size_t index : chosen)
    {
        MapMonsterPlacement &monster = monsters[index];
        monster.pFacts->level = std::max(1, monster.pStats->level);
        makeBoss(*monster.pFacts, randomStreamKey(context.visitSeed, RandomDomain::BossStats, map, 0, index), 0);
    }

    return !chosen.empty();
}

void MonsterRules::adjustMapEncounters(MapStatsEntry &) const
{
}

void MonsterRules::enterMap(MapStatsEntry &, MonsterTable &) const
{
}

uint64_t MonsterRules::mapAssetVariant(const std::string &) const
{
    return 0;
}

char MonsterRules::spawnTier(const MapStatsEntry &, char tier, uint32_t) const
{
    return tier;
}

std::optional<RulesTopicReply> MonsterRules::rulesTopic(
    const std::string &, Party &, const IGameplayWorldRuntime *) const
{
    return std::nullopt;
}

void MonsterRules::updateMonsters(IGameplayWorldRuntime &world, float deltaSeconds) const
{
    if (world.party() == nullptr)
    {
        return;
    }

    const bool bosses = world.party()->doomfall().bosses != 0;

    if (bosses)
    {
        world.bossRuntime().updateHatching(world, randomNameKey(world.mapName()));
        world.bossRuntime().updateAuras(world, deltaSeconds);
        world.bossRuntime().updateDoomfall(world, deltaSeconds);
    }

    // Also back to full speed when the bosses are switched off beside a Mudguard.
    world.party()->setRulesMovementMultiplier(bosses && world.bossRuntime().mudNearby() ? 0.5f : 1.0f);
}

std::vector<std::pair<std::string, std::string>> MonsterRules::liveMapInstances() const
{
    return {};
}

MapInstanceExit MonsterRules::mapInstanceExit(const std::string &, bool sameMap, const std::string &) const
{
    MapInstanceExit exit;
    exit.kind = sameMap ? MapInstanceExit::Kind::Stay : MapInstanceExit::Kind::Leave;
    return exit;
}

std::optional<std::string> MonsterRules::mapTravelRefusal() const
{
    return std::nullopt;
}

std::optional<std::string> MonsterRules::lloydsBeaconRefusal() const
{
    return std::nullopt;
}

std::string MonsterRules::teleportBlockedText(bool) const
{
    return Engine::tr("Can't teleport now");
}

bool MonsterRules::teleportBlockedNearEnemies() const
{
    return false;
}

bool MonsterRules::savesCanCostFood() const
{
    return false;
}

int MonsterRules::saveFoodCost(const std::string &, bool, bool, bool) const
{
    return 0;
}

LootWithoutCorpse MonsterRules::lootWithoutCorpse(const CorpseLootContext &) const
{
    return {};
}

bool MonsterRules::keepsDeathDrop(const ItemDefinition &, std::mt19937 &) const
{
    return true;
}

CorpseLoot MonsterRules::corpseLoot(const CorpseLootContext &context) const
{
    CorpseLoot result;

    if (context.part != CorpseLootPart::Extras)
    {
        result.loot = gameplayBolsterLootPrototype(
            context.pStats->loot, context.pStats->hitPoints, context.bolsterRewardMultiplier);

        if (context.pFacts != nullptr && context.pFacts->bossAffix != 0)
        {
            result.boss = true;
            result.loot.goldDiceRolls *= 3;
            result.loot.itemChance = 100;
            const int grade = context.pMap != nullptr ? context.pMap->treasureLevel : result.loot.itemLevel;
            result.loot.itemLevel = std::clamp(std::max(result.loot.itemLevel, grade + 1), 1, 6);
            result.loot.itemKind = MonsterTable::LootItemKind::Any;
        }
    }

    return result;
}

std::optional<RulesetMapProgress> MonsterRules::mapProgress(const IGameplayWorldRuntime &world) const
{
    MapKillProgress kills;

    if (!world.mapKillProgress(kills) || kills.countedMonsters <= 0)
    {
        return std::nullopt;
    }

    // The Arena's bouts are no map to clear.
    std::string mapFileName = kills.mapFileName;
    std::transform(mapFileName.begin(), mapFileName.end(), mapFileName.begin(),
        [](unsigned char character) { return char(std::tolower(character)); });

    if (mapFileName == "d42.blv")
    {
        return std::nullopt;
    }

    // MAW's threshold (mawMapCompletion): every counted monster, one in a hundred spared per full hundred, the hidden
    // ones not counted. Clearing pays nothing here: it only opens the gather key's loot-all
    // (GameplayActionController::gatherLoot; Tyrkys on Discord, 2026-12-18).
    RulesetMapProgress result;
    const int counted = kills.countedMonsters;
    const double share = std::min(1.0, double(kills.slainMonsters) / counted);
    result.requiredShare = std::pow(0.99, counted / 100);
    result.complete = share >= result.requiredShare;
    result.percent = result.complete ? 100.0 : std::round(share * 1000 / result.requiredShare) / 10;
    result.slain = std::min(kills.slainMonsters, counted);
    result.counted = counted;
    result.needed = int(std::ceil(result.requiredShare * counted - 1e-9));
    result.hidden = kills.hiddenMonsters;
    result.reward = Engine::tr("loot it all at once");
    return result;
}

bool MonsterRules::countsForMapCompletion(const MapStatsEntry &, const MonsterTable::MonsterStatsEntry &) const
{
    return true;
}

double MonsterRules::packDensityFactor(const MapStatsEntry &) const
{
    return 1;
}

bool MonsterRules::keepsUsedBarrelsThroughRefill() const
{
    return false;
}

bool MonsterRules::monstersFlee() const
{
    return true;
}

bool MonsterRules::reputationCounts() const
{
    return true;
}

void MonsterRules::leaveMap(IGameplayWorldRuntime &) const
{
}

void MonsterRules::decorationRaisedStats(const std::string &, uint8_t, uint8_t) const
{
}

void MonsterRules::decorationsRenumbered(const std::string &, std::span<const int16_t>) const
{
}

uint32_t MonsterRules::bountyReward(const MonsterTable::MonsterStatsEntry &stats) const
{
    return uint32_t(std::max(0, stats.level) * 100);
}

std::optional<std::string> MonsterRules::bountyRefusal(const IGameplayWorldRuntime &) const
{
    return std::nullopt;
}

std::optional<std::string> MonsterRules::bountyRefusalForMap(const std::string &, const std::string &) const
{
    return std::nullopt;
}

std::optional<int16_t> MonsterRules::bountyTargetMonster(const MonsterTable &, uint32_t) const
{
    return std::nullopt;
}

std::optional<BountyTarget> MonsterRules::spawnBountyTarget(IGameplayWorldRuntime &, float, float, float, uint32_t) const
{
    return std::nullopt;
}

bool MonsterRules::bountyKillCounts(const ActorRulesetFacts &) const
{
    return true;
}

bool MonsterRules::bountyKillCountsElsewhere() const
{
    return true;
}

std::string MonsterRules::petRulesetRow() const
{
    return "standard";
}

std::optional<SummonedPetAnchor> MonsterRules::petAnchor(int, int) const
{
    return std::nullopt;
}

bool MonsterRules::bountyCancelledByOtherKill() const
{
    return false;
}

void MonsterRules::bountyClaimed() const
{
}

bool MonsterRules::hasProgressTab() const
{
    return false;
}

std::optional<RulesetProgressSummary> MonsterRules::progressSummary(const RulesetProgressQuery &) const
{
    return std::nullopt;
}

size_t MonsterRules::arenaMinimumTypes() const
{
    return 0;
}

bool MonsterRules::allowsHitReaction(uint64_t, bool, float) const
{
    return true;
}

int MonsterRules::arenaWinGold(int reward) const
{
    return reward;
}

int MonsterRules::arenaDrawLevel(
    const MonsterTable::MonsterStatsEntry &stats, const MonsterTable &, const MapStatsEntry &) const
{
    return stats.level;
}

int16_t MonsterRules::arenaWaveMonster(int, const MonsterTable &) const
{
    return 0;
}

RulesetScriptInfo MonsterRules::scriptInfo(uint32_t) const
{
    return {};
}

int MonsterRules::mapRespawnDays(const MapStatsEntry &map) const
{
    return map.respawnIntervalDays;
}

std::optional<std::string> MonsterRules::mapResetOffer(const std::string &) const
{
    return std::nullopt;
}

std::optional<std::string> MonsterRules::mapResetRefusal(const std::string &) const
{
    return std::nullopt;
}

void MonsterRules::resetMap(const std::string &) const
{
}

bool MonsterRules::mapRefillForced(const std::string &) const
{
    return false;
}

void MonsterRules::mapLoaded(const std::string &, bool) const
{
}

std::string MonsterRules::actorDisplayName(const ActorRulesetFacts &facts, const std::string &name) const
{
    const std::string named =
        facts.bossAffix != 0 ? bossAffixName(facts.bossAffix) + " " + name : name;
    return facts.risen ? "Resurrected " + named : named;
}

float MonsterRules::actorDrawScale(const ActorRulesetFacts &facts, bool indoor) const
{
    if (facts.bossAffix == 0)
    {
        return 1.0f;
    }

    const float scale = indoor ? 1.4f : 2.0f;
    const DoomfallAffixEntry *pDoomfall = findDoomfallAffix(facts.bossAffix);
    const bool larger = facts.bossAffix == uint8_t(MawBossAffix::Omnipotent)
        || (pDoomfall != nullptr && pDoomfall->elite());
    return larger ? scale + (scale - 1) * 0.5f : scale;
}

std::vector<std::string> MonsterRules::actorBadges(const ActorRulesetFacts &facts) const
{
    if (facts.bossAffix == 0)
    {
        return {};
    }

    // The special bosses and the elites show the skull alone, and so do the affixes without badge art: the art is for
    // MAW's first fourteen, and for Doomfall's powers of the same name.
    const std::string name = bossAffixName(facts.bossAffix);

    for (uint8_t affix = 1; omnipotentCovers(MawBossAffix(affix)); ++affix)
    {
        if (mawBossAffixName(MawBossAffix(affix)) == name)
        {
            std::string icon = name;
            std::transform(
                icon.begin(), icon.end(), icon.begin(), [](unsigned char c) { return char(std::tolower(c)); });
            return {"maw_boss_skull", "maw_boss_" + icon};
        }
    }

    return {"maw_boss_skull"};
}

std::vector<std::string> healthBarBadges(const MonsterRules &rules, const ActorRulesetFacts &facts, bool bossModifier)
{
    std::vector<std::string> badges = rules.actorBadges(facts);

    if (badges.empty() && bossModifier)
    {
        badges.emplace_back("maw_boss_skull");
    }

    return badges;
}

bool MonsterRules::makeBoss(ActorRulesetFacts &facts, uint64_t seed, uint8_t forcedAffix) const
{
    // A MAW affix is only ever asked for: the Broodlings of a boss from before Standard rolled Doomfall's.
    if (forcedAffix > uint8_t(MawBossAffix::Skilled) && findDoomfallAffix(forcedAffix) == nullptr)
    {
        return false;
    }

    RandomStream affix(randomStreamKey(seed, RandomDomain::BossAffix));
    const uint8_t chosen = forcedAffix != 0 ? forcedAffix : uint8_t(rollDoomfallAffix(affix));
    rollBossAffix(facts, seed, chosen, facts.level, false, 0, affix);

    if (const DoomfallAffixEntry *pDoomfall = findDoomfallAffix(chosen))
    {
        facts.bossHealthMultiplier *= pDoomfall->healthMultiplier;
    }
    return true;
}

std::string MonsterRules::monsterResistanceText(int resistance, const ActorRulesetFacts &) const
{
    return resistance >= 200 ? Engine::tr("Imm") : std::to_string(resistance);
}

std::optional<MonsterInspectNumbers> MonsterRules::inspectNumbers(const MonsterInspectQuery &) const
{
    return std::nullopt;
}

std::optional<std::pair<OpenBounty, std::string>> MonsterRules::bountyElsewhere(const std::vector<OpenBounty> &) const
{
    return std::nullopt;
}
}
