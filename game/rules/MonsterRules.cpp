#include "game/rules/MonsterRules.h"

#include "engine/Localization.h"

#include "game/tables/MapStats.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
GameplayMonsterBolsterResult MonsterRules::resolveMonster(
    const GameplayBolsterRuntimeContext &context,
    const MonsterTable::MonsterStatsEntry &stats,
    const MonsterEntry *pMonsterEntry) const
{
    GameplayMonsterBolsterResult result = resolveMonsterByRules(context, stats, pMonsterEntry);
    result.maxHp = healthForPlayers(context.playerCount, result.maxHp);
    result.rulesetFacts.maxHp = healthForPlayers(context.playerCount, result.rulesetFacts.maxHp);
    return result;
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
    return resolveGameplayMonsterBolster(context, stats, pMonsterEntry);
}

bool MonsterRules::placeMapMonsters(const GameplayBolsterRuntimeContext &, std::vector<MapMonsterPlacement> &) const
{
    return false;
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

void MonsterRules::updateMonsters(IGameplayWorldRuntime &, float) const
{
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
    // Standard has no extra drops.
    if (context.part == CorpseLootPart::Extras)
    {
        return CorpseLoot{};
    }

    return CorpseLoot{gameplayBolsterLootPrototype(
        context.pStats->loot, context.pStats->hitPoints, context.bolsterRewardMultiplier)};
}

std::optional<RulesetMapProgress> MonsterRules::mapProgress(const IGameplayWorldRuntime &) const
{
    return std::nullopt;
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

std::vector<std::string> MonsterRules::actorBadges(const ActorRulesetFacts &) const
{
    return {};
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

float MonsterRules::actorDrawScale(const ActorRulesetFacts &, bool) const
{
    return 1.0f;
}

bool MonsterRules::makeBoss(ActorRulesetFacts &, uint64_t, uint8_t) const
{
    return false;
}

std::string MonsterRules::actorDisplayName(const ActorRulesetFacts &, const std::string &name) const
{
    return name;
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
