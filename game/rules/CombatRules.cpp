#include "game/rules/CombatRules.h"

#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/CombatLog.h"
#include "game/gameplay/GameplayMonsterSpawn.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/rules/BossAffixes.h"
#include "game/rules/DoomfallAffixes.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/tables/SpellTable.h"

#include <algorithm>
#include <cmath>
#include <functional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
// The stages go to the combat trace and to the combat log while either is on; with both off nothing is recorded.
template <typename Hit>
int runRecorded(const DamagePipeline<Hit> &pipeline, Hit &hit, bool onCharacter)
{
    CombatLog *pLog = boundCombatLog();
    const bool logging = pLog != nullptr && pLog->recording();

    if (!gameplayCombatTraceEnabled() && !logging)
    {
        return pipeline.run(hit);
    }

    std::vector<DamageStageRecord> record;
    const int amount = pipeline.run(hit, &record);

    if (logging)
    {
        pLog->recordStages(onCharacter, amount, record);
    }

    if (gameplayCombatTraceEnabled())
    {
        std::string line = std::string("damage_stages target=") + (onCharacter ? "character" : "monster");

        for (const DamageStageRecord &stage : record)
        {
            line += " " + stage.stage + "=" + std::to_string(stage.before) + "->" + std::to_string(stage.after);
        }

        gameplayCombatTraceWrite(line);
    }

    return amount;
}
}

void summonBossFamilyMember(
    IGameplayWorldRuntime &world, const GameplayRuntimeActorState &summonerState,
    const GameplayWorldPoint &partyFeet, std::mt19937 &rng)
{
    if (summonerState.monsterId <= 0)
    {
        return;
    }

    const MawMonsterFamily family = mawMonsterFamily(world.monsterTable(), summonerState.monsterId);
    const int16_t monsterId =
        int16_t(std::uniform_real_distribution<double>(0, 1)(rng) < 0.75 ? family.row(1) : family.row(2));
    // Halfway to the party, at MAW's summon speed 350.
    GameplayMonsterSpawnRequest request;
    request.monsterId = monsterId;
    request.x = (summonerState.preciseX + partyFeet.x) / 2;
    request.y = (summonerState.preciseY + partyFeet.y) / 2;
    request.z = (summonerState.preciseZ + partyFeet.z) / 2;
    request.radius = 1.0f;
    request.moveSpeed = 350;
    request.seed = rng();
    world.spawnMonsters(request);
}

CombatRules::CombatRules()
{
    // Doomfall's bosses (Standard only): what never reaches the resistances.
    m_damageToMonster.add("boss-wards", applyDoomfallWards);
    m_damageToMonster.add(
        "resistance",
        [](MonsterDamageHit &hit)
        {
            hit.amount = hit.weaponElements
                ? GameMechanics::resolveMonsterIncomingWeaponDamage(
                      hit.amount,
                      hit.type,
                      *hit.weaponElements,
                      hit.resistances,
                      hit.hourOfPowerResistanceBonus,
                      *hit.pRng)
                : GameMechanics::resolveMonsterIncomingDamage(
                      hit.amount,
                      hit.type,
                      hit.resistance,
                      hit.hourOfPowerResistanceBonus,
                      *hit.pRng);
        });
    // Arcane Mark: a party spell deals the mark's percent more after the resistance.
    m_damageToMonster.add(
        "arcane-mark",
        [](MonsterDamageHit &hit)
        {
            if (hit.spellDamageTakenPercent > 0 && hit.missileSpellId != 0 && hit.amount > 0)
            {
                hit.amount = int(std::lround(double(hit.amount) * (1.0 + hit.spellDamageTakenPercent / 100.0)));
            }
        });

    m_damageToMonster.add("boss-affixes", applyAdamantite);
    m_damageToCharacter.add(
        "boss-affixes",
        [](CharacterDamageHit &hit)
        {
            if (!hit.monsterAttack || hit.attackerFacts.bossAffix == 0)
            {
                return;
            }

            if (hit.attackerMaxHp > 0 && mawHasBossAffix(hit.attackerFacts, MawBossAffix::Berserker))
            {
                const double factor = mawBerserkerDamageMultiplier(hit.attackerCurrentHp, hit.attackerMaxHp);
                hit.amount = int(std::round(hit.amount * factor));
            }

            if (mawHasBossAffix(hit.attackerFacts, MawBossAffix::Exploding))
            {
                hit.amount /= 2;
            }

            applyDoomfallBlow(hit);
        });

    // A character with half missile damage (a Shield effect) takes half of a physical missile.
    m_damageToCharacter.add(
        "missile-shield",
        [](CharacterDamageHit &hit)
        {
            if (hit.monsterAttack && hit.physicalProjectile && hit.pCharacter->halfMissileDamage)
            {
                hit.amount = GameMechanics::resolveShieldedPhysicalProjectileDamage(hit.amount);
            }
        });
    m_damageToCharacter.add(
        "physical-taken",
        [](CharacterDamageHit &hit)
        {
            if (hit.monsterAttack && hit.type == CombatDamageType::Physical)
            {
                hit.amount = std::max(0, static_cast<int>(std::round(
                    static_cast<float>(hit.amount) * hit.pCharacter->physicalDamageTakenMultiplier)));
            }
        });
    m_damageToCharacter.add(
        "resistance-and-armor",
        [](CharacterDamageHit &hit)
        {
            hit.amount = GameMechanics::resolveCharacterIncomingDamage(
                *hit.pCharacter,
                hit.pItemTable,
                hit.pStandardItemEnchantTable,
                hit.pSpecialItemEnchantTable,
                hit.amount,
                hit.type,
                *hit.pRng);
        });
}

CombatRules::CombatRules(NoStages)
{
}

bool CombatRules::monsterAttackLands(const MonsterAttackOnCharacter &attack) const
{
    return GameMechanics::monsterAttackHitsArmorClass(
        attack.armorClass,
        attack.monsterLevel,
        attack.attackBonus,
        *attack.pRng);
}

bool CombatRules::characterEvades(const MonsterAttackOnCharacter &attack) const
{
    if (attack.pAttackerFacts != nullptr && mawHasBossAffix(*attack.pAttackerFacts, MawBossAffix::Skilled))
    {
        return false;
    }

    const bool singlePhysicalMissile =
        !attack.melee && !attack.affectsAllParty && attack.spellId == 0 && attack.type == CombatDamageType::Physical;
    const CharacterSkill *pUnarmed = attack.pCharacter->findSkill("Unarmed");

    if ((!attack.melee && !singlePhysicalMissile)
        || pUnarmed == nullptr
        || pUnarmed->mastery < SkillMastery::Grandmaster)
    {
        return false;
    }

    const int unarmedLevel = int(pUnarmed->level) + attack.pCharacter->skillBonus("Unarmed");

    if (unarmedLevel <= 0)
    {
        return false;
    }

    return std::uniform_int_distribution<int>(1, 100)(*attack.pRng) <= std::min(100, unarmedLevel);
}

namespace
{
// Whether a blow's paralysis takes hold under Standard rules, as in the original (MM8-Rel 0x43828e-0x4382ac): not on a
// monster it holds already, never on one immune to Earth, else 30 chances in 30 + the Earth resistance + a quarter of
// the monster's level.
bool blowParalysisTakesHold(const CharacterAttackOnMonster &context)
{
    constexpr int ImmuneResistance = 200;
    constexpr int BaseChances = 30;

    if (context.targetParalyzed || context.targetEarthResistance >= ImmuneResistance)
    {
        return false;
    }

    if (context.pRng == nullptr)
    {
        return true;
    }

    const int chances = BaseChances + std::max(0, context.targetEarthResistance) + std::max(0, context.targetLevel) / 4;
    return std::uniform_int_distribution<int>(0, chances - 1)(*context.pRng) < BaseChances;
}
}

uint64_t mapActorKey(const std::string &mapName, size_t actorIndex)
{
    return std::hash<std::string>{}(mapName) ^ (uint64_t(actorIndex) << 40);
}

void CombatRules::resolveCharacterAttack(CharacterAttackResult &attack, const CharacterAttackOnMonster &context) const
{
    if (attack.hit && attack.mode == CharacterAttackMode::Melee && context.pTargetFacts != nullptr)
    {
        if (context.pRng != nullptr && skilledTargetDodges(*context.pTargetFacts, *context.pRng))
        {
            attack.hit = false;
            attack.damage = 0;
            attack.voiceHook = "attack_miss";
            return;
        }

        if (mawIgnoresCrowdControl(*context.pTargetFacts))
        {
            attack.stunTarget = false;
            attack.paralyzeTarget = false;
            attack.fearTarget = false;
            attack.enrageTarget = false;
        }

        if (attack.paralyzeTarget && !blowParalysisTakesHold(context))
        {
            attack.paralyzeTarget = false;
        }
    }

    // The class's shot passives (the Marksman's Precision and Elemental infusion) on the engine's roll.
    if (context.pCharacter != nullptr && context.pRng != nullptr)
    {
        ClassWeapons::applyShotPassives(*context.pCharacter, attack, *context.pRng);
    }
}

std::optional<PartyBlastFacts> CombatRules::partyBlastFacts(const CharacterSpellCast &) const
{
    return std::nullopt;
}

int CombatRules::rollSpellDamage(const CharacterSpellCast &cast, bool *pCritical) const
{
    if (pCritical != nullptr)
    {
        *pCritical = false;
    }

    const SpellMasteryNumbers numbers = spellNumbersAtMastery(*cast.pSpell, cast.mastery);

    if (cast.skillLevel == 0)
    {
        return std::max(0, numbers.damageBase);
    }

    if (numbers.damageDiceMin == numbers.damageDiceMax)
    {
        return std::max(0, numbers.damageBase + numbers.damageDiceMax * static_cast<int>(cast.skillLevel));
    }

    static thread_local std::mt19937 rng(std::random_device{}());
    std::uniform_int_distribution<int> distribution(numbers.damageDiceMin, numbers.damageDiceMax);
    int damage = numbers.damageBase;

    for (uint32_t rollIndex = 0; rollIndex < cast.skillLevel; ++rollIndex)
    {
        damage += distribution(rng);
    }

    return std::max(0, damage);
}

std::optional<SpellDamagePreview> CombatRules::spellDamagePreview(const CharacterSpellCast &cast) const
{
    // Torch Light and the other spells without damage carry the table's default die of 1; Mass Distortion takes its
    // share of the target instead (spellDamageOnTarget).
    if (cast.pSpell == nullptr
        || (cast.pSpell->damageBase <= 0 && cast.pSpell->damageDiceSides <= 0)
        || cast.pSpell->id == int(SpellId::MassDistortion))
    {
        return std::nullopt;
    }

    const SpellMasteryNumbers numbers = spellNumbersAtMastery(*cast.pSpell, cast.mastery);
    const int skill = int(cast.skillLevel);
    SpellDamagePreview preview;
    preview.minimum = std::max(0, numbers.damageBase + (skill > 0 ? numbers.damageDiceMin * skill : 0));
    preview.maximum = std::max(0, numbers.damageBase + (skill > 0 ? numbers.damageDiceMax * skill : 0));
    preview.average = (preview.minimum + preview.maximum + 1) / 2;
    return preview;
}

bool CombatRules::weaponKindMultiplierApplies() const
{
    return true;
}

bool CombatRules::addsWeaponElementalDamage() const
{
    return true;
}

std::optional<int> CombatRules::worldSpellDamage(const CharacterSpellCast &) const
{
    return std::nullopt;
}

bool CombatRules::usesPartyHitEffects() const
{
    return false;
}

bool CombatRules::callerHalvesWeakMissile(CharacterAttackMode) const
{
    return true;
}

bool CombatRules::monsterShieldHalvesPartyMissile(uint32_t) const
{
    return true;
}

bool CombatRules::lifedrainHealsCasterThird() const
{
    return true;
}

float CombatRules::killRecoveryScale(const Character &) const
{
    return 1.0f;
}

MonsterMissileRules CombatRules::monsterMissileRules(const std::string &) const
{
    return {};
}

int CombatRules::reflectedDamage(const Party &, size_t, int damage, CombatDamageType) const
{
    return damage;
}

std::optional<int> CombatRules::spellDamageOnTarget(const CharacterSpellCast &cast, const SpellTargetState &target) const
{
    // Mass Distortion takes 25 % of the target's current hit points plus 2 % per skill point.
    if (cast.pSpell == nullptr || cast.pSpell->id != int(SpellId::MassDistortion))
    {
        return std::nullopt;
    }

    return std::max(1, int(std::round(float(target.currentHp) * (0.25f + 0.02f * float(cast.skillLevel)))));
}

FingerOfDeathOdds CombatRules::fingerOfDeathOdds(uint32_t rank, SkillMastery mastery, int level,
    int darkResistance, const ActorRulesetFacts &) const
{
    if (darkResistance >= 200)
    {
        return {};
    }

    // MM6 checks Dark skill first, then level and Magic resistance. Dark is its counterpart here.
    const int percent = mastery >= SkillMastery::Master ? 5 : mastery == SkillMastery::Expert ? 4 : 3;
    return {std::min(1.0, rank * double(percent) / 100), 30.0 / (30.0 + level + std::max(0, darkResistance))};
}

std::optional<SkillMastery> CombatRules::spellChainMastery(int, SkillMastery) const
{
    return std::nullopt;
}

int CombatRules::environmentDamage(const Party &, size_t, int damage, CombatDamageType, bool, bool) const
{
    return damage;
}

float CombatRules::partyMissileHomingTurnRate() const
{
    return 0.0f;
}

bool CombatRules::bowDisabled() const
{
    return false;
}

float CombatRules::monsterMissileHomingLockRate(uint32_t) const
{
    return 0.0f;
}

std::optional<size_t> CombatRules::monsterAttackTarget(const Party &party, const ActorRulesetFacts &attacker) const
{
    if (!mawHasBossAffix(attacker, MawBossAffix::Fixator))
    {
        return std::nullopt;
    }

    // A Fixator always goes for the conscious member with the lowest maximum HP.
    std::optional<size_t> target;
    int lowestMaxHp = 0;

    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        const Character &member = party.members()[memberIndex];

        if (member.health > 0 && !member.conditions.test(size_t(CharacterCondition::Unconscious))
            && !member.conditions.test(size_t(CharacterCondition::Dead))
            && !member.conditions.test(size_t(CharacterCondition::Petrified))
            && !member.conditions.test(size_t(CharacterCondition::Eradicated))
            && (!target || member.maxHealth < lowestMaxHp))
        {
            target = memberIndex;
            lowestMaxHp = member.maxHealth;
        }
    }

    return target;
}

std::optional<CoverOutcome> CombatRules::coverMonsterAttack(Party &party, const MonsterAttackCover &attack) const
{
    const std::optional<CoverOutcome> cover = rollCover(party, attack);

    if (cover)
    {
        coverTaken(party, cover->memberIndex, *attack.pRng);
    }

    return cover;
}

std::optional<CoverOutcome> CombatRules::rollCover(const Party &, const MonsterAttackCover &) const
{
    return std::nullopt;
}

bool CombatRules::mayCover(const Party &) const
{
    return false;
}

void CombatRules::coverTaken(Party &, size_t, std::mt19937 &) const
{
}

int CombatRules::absorbCharacterDamage(Party &, size_t, int damage) const
{
    return damage;
}

void CombatRules::characterDamaged(Party &, size_t) const
{
}

void CombatRules::monsterHitTaken(Party &, size_t, int) const
{
}

void CombatRules::observeRemoteParty(const Party &, const IGameplayWorldRuntime &, float, float) const
{
}

void CombatRules::updateCombat(Party &, IGameplayWorldRuntime &, float) const
{
}

void CombatRules::characterConditionApplied(Party &, size_t, CharacterCondition) const
{
}

void CombatRules::applyMonsterHitEffects(
    Party &party,
    IGameplayWorldRuntime *pWorld,
    size_t memberIndex,
    const ActorRulesetFacts &attacker,
    uint32_t attackerActorId,
    int appliedDamage,
    CombatDamageType type,
    const Party *pStruckParty) const
{
    if (attacker.bossAffix == 0 || party.combatant(memberIndex) == nullptr)
    {
        return;
    }

    static thread_local std::mt19937 rng(std::random_device{}());
    const bool special = !immuneToMonsterSpecialAttacks(*party.combatant(memberIndex));
    std::optional<size_t> attackerIndex;
    GameplayRuntimeActorState attackerState = {};

    const bool needsActor = mawHasBossAffix(attacker, MawBossAffix::Summoner)
        || mawHasBossAffix(attacker, MawBossAffix::Swapper) || mawHasBossAffix(attacker, MawBossAffix::Puller)
        || findDoomfallAffix(attacker.bossAffix) != nullptr;

    for (size_t actorIndex = 0; needsActor && pWorld != nullptr && actorIndex < pWorld->mapActorCount(); ++actorIndex)
    {
        if (pWorld->actorRuntimeState(actorIndex, attackerState) && attackerState.actorId == attackerActorId)
        {
            attackerIndex = actorIndex;
            break;
        }
    }

    // Whose body the blow reached: not the coverer's, who took it for another player.
    const Party *pBodyParty = pStruckParty != nullptr ? pStruckParty : &party;
    const bool ownBodyStruck = pWorld != nullptr && pWorld->party() == pBodyParty;

    applyDoomfallHitEffects(party, attackerIndex ? pWorld : nullptr, memberIndex, attacker, attackerIndex.value_or(0),
        attackerState, type, special, ownBodyStruck, rng);

    // An Omnipotent boss's hit does all of these (Damage.lua:1787-1825).
    // Every physical hit of a Summoner, and 40 % of the others, calls a weaker one of the family (75 % A, 25 % B).
    if (mawHasBossAffix(attacker, MawBossAffix::Summoner) && attackerIndex
        && (type == CombatDamageType::Physical || std::uniform_real_distribution<double>(0, 1)(rng) < 0.4))
    {
        // The party the boss fights, which with several players need not be the local one.
        summonBossFamilyMember(*pWorld, attackerState, pWorld->actorPartyFeet(*attackerIndex), rng);
    }

    // A Venomous, Plagueborn or Fixator boss's condition goes past Protection from Magic, as in MAW, which writes it
    // directly; a member immune to it is spared (DEVIATIONS 10).
    if (mawHasBossAffix(attacker, MawBossAffix::Venomous) && special)
    {
        party.applyMemberCondition(memberIndex, CharacterCondition::PoisonSevere);
    }

    if (mawHasBossAffix(attacker, MawBossAffix::Plagueborn) && special)
    {
        party.applyMemberCondition(memberIndex, CharacterCondition::DiseaseSevere);
    }

    if (mawHasBossAffix(attacker, MawBossAffix::Fixator) && special)
    {
        party.applyMemberCondition(memberIndex, CharacterCondition::Weak);
    }

    if (mawHasBossAffix(attacker, MawBossAffix::Exploding))
    {
        // The halved-off share, split over every member, the target included.
        const int share = appliedDamage / int(std::max<size_t>(1, party.members().size()));

        for (size_t member = 0; member < party.members().size() && share > 0; ++member)
        {
            party.applyDamageToMember(member, share, "", true);
        }
    }

    // A Swapper trades places with the party; a Puller jumps the party at itself (evt.Jump: ZAngle 128 of a 2048-step
    // turn, speed 1000).
    // Both move the body of the party that was struck. In a co-op host's game that is the host's own body only:
    // another player's is its own game's to move, and struck there the host's party is not moved in its place.
    if (mawHasBossAffix(attacker, MawBossAffix::Swapper) && attackerIndex && ownBodyStruck)
    {
        pWorld->swapActorPlaces(*attackerIndex, std::nullopt);
        pWorld->actorRuntimeState(*attackerIndex, attackerState);
    }

    if (mawHasBossAffix(attacker, MawBossAffix::Puller) && attackerIndex && ownBodyStruck)
    {
        constexpr float PullSpeed = 1000.0f;
        constexpr float PullElevation = 128.0f / 2048.0f * 2.0f * 3.14159265f;
        const float heading =
            std::atan2(attackerState.preciseY - pWorld->partyY(), attackerState.preciseX - pWorld->partyX());
        pWorld->launchParty(heading, PullSpeed * std::cos(PullElevation), PullSpeed * std::sin(PullElevation));
    }
}

std::optional<std::string> CombatRules::partyHitStatusText(const PartyHitStatus &) const
{
    return std::nullopt;
}

bool CombatRules::blocksMonsterCondition(const Party &, CharacterCondition) const
{
    return false;
}

bool CombatRules::piercesConditionSave(const Party &) const
{
    return false;
}

bool CombatRules::immuneToMonsterSpecialAttacks(const Character &) const
{
    return false;
}

bool CombatRules::autoRepairs(const Party &, const ItemDefinition &) const
{
    return false;
}

bool CombatRules::harmsFriendlyActors() const
{
    return true;
}

bool CombatRules::harmsPets() const
{
    return false;
}

bool CombatRules::deflectsPartyHit(IGameplayWorldRuntime &world, size_t actorIndex) const
{
    GameplayActorRulesView boss = {};

    if (!world.actorRulesView(actorIndex, boss) || !mawHasBossAffix(boss.rulesetFacts, MawBossAffix::Swapper))
    {
        return false;
    }

    // MAW swaps with every active monster on the map; ours are those in the party's engagement range.
    bool swapped = false;

    for (size_t otherIndex = 0; otherIndex < world.mapActorCount(); ++otherIndex)
    {
        GameplayRuntimeActorState other = {};

        if (otherIndex == actorIndex || !world.actorRuntimeState(otherIndex, other) || other.isDead
            || other.currentHp <= 0 || other.isInvisible || !other.hostileToParty || other.rulesetFacts.bossAffix != 0
            || std::hypot(other.preciseX - world.partyX(), other.preciseY - world.partyY())
                > world.partyEngagementRange())
        {
            continue;
        }

        swapped = world.swapActorPlaces(actorIndex, otherIndex) || swapped;
    }

    return swapped;
}

float CombatRules::mistFormPhysicalShare() const
{
    return 0.0f;
}

std::optional<float> CombatRules::turnBasedWalkLimit() const
{
    return std::nullopt;
}

int CombatRules::turnBasedMinimumRecoveryTicks() const
{
    return 30;
}

float CombatRules::reviveRecoverySeconds(CharacterCondition) const
{
    return 0.0f;
}

CombatDamageType CombatRules::partySpellDamageType(uint32_t, CombatDamageType tableType) const
{
    return tableType;
}

void CombatRules::applyPartyHitEffects(Party &party, const PartyHitOnMonster &hit) const
{
    if (hit.damage <= 0 || hit.pTarget == nullptr || hit.pTarget->bossAffix == 0)
    {
        return;
    }

    // A Regenerating boss counts the party's damage as a share of its health: it regenerates once hit, slower the
    // more it took. MAW counts hits (Damage.lua:944-954, FCOR-2-6); here a blow of 1 % weakens it as one hit did there
    // (DEVIATIONS 201). Any blow counts at least a hundredth of a percent, so the first one starts the regeneration.
    if (mawHasBossAffix(*hit.pTarget, MawBossAffix::Regenerating) && hit.pWorld != nullptr && hit.targetActorIndex)
    {
        // Its health on the map (with the co-op players' share), as its regeneration reads it.
        GameplayRuntimeActorState target = {};
        const int maxHp =
            hit.pWorld->actorRuntimeState(*hit.targetActorIndex, target) ? target.maxHp : hit.pTarget->maxHp;
        const double share = double(hit.damage) / double(std::max(1, maxHp));
        ActorHitMarks marks;
        marks.regeneratingDamage = uint16_t(std::clamp(std::lround(share * 10000.0), 1L, 10000L));
        hit.pWorld->addActorHitMarks(*hit.targetActorIndex, marks);
    }

    const MawBossAffix reflect =
        hit.type == CombatDamageType::Physical ? MawBossAffix::Thorn : MawBossAffix::Reflecting;

    const DoomfallAffix doomfallReflect =
        hit.type == CombatDamageType::Physical ? DoomfallAffix::Thorn : DoomfallAffix::Reflecting;
    applyDoomfallStruckEffects(party, hit);

    if (mawHasBossAffix(*hit.pTarget, reflect) || doomfallHasAffix(*hit.pTarget, doomfallReflect))
    {
        const int returned = reflectedDamage(party, hit.memberIndex, hit.damage, hit.type);

        if (returned > 0)
        {
            party.applyDamageToMember(hit.memberIndex, returned, "");
        }
    }
}

std::optional<int> CombatRules::characterAttackRecoveryTicks(
    const Character &,
    CharacterAttackMode,
    const ItemTable &,
    const StandardItemEnchantTable *,
    const SpecialItemEnchantTable *) const
{
    return std::nullopt;
}

bool CombatRules::characterMissileHits(const CharacterMissileOnMonster &missile) const
{
    return GameMechanics::characterRangedAttackHitsArmorClass(
               missile.targetArmorClass, missile.attackBonus, missile.targetDistance, *missile.pRng)
        && !skilledTargetDodges(missile.targetFacts, *missile.pRng);
}

int CombatRules::damageToMonster(MonsterDamageHit &hit) const
{
    return runRecorded(m_damageToMonster, hit, false);
}

int CombatRules::damageToCharacter(CharacterDamageHit &hit) const
{
    return runRecorded(m_damageToCharacter, hit, true);
}

const DamagePipeline<MonsterDamageHit> &CombatRules::damageToMonsterStages() const
{
    return m_damageToMonster;
}

const DamagePipeline<CharacterDamageHit> &CombatRules::damageToCharacterStages() const
{
    return m_damageToCharacter;
}

int resolveDamageToMonster(
    const CombatRules &rules,
    int damage,
    CombatDamageType type,
    int resistance,
    int hourOfPowerResistanceBonus,
    std::mt19937 &rng,
    const ActorRulesetFacts &targetFacts,
    const ActorRulesetFacts &attackerFacts,
    const PartyMissileSource &missileSource,
    double *pWeaponShare)
{
    MonsterDamageHit hit = {};

    if (missileSource.pAttacker != nullptr)
    {
        hit.pMissileAttacker = missileSource.pAttacker;
        hit.missileSpellId = missileSource.spellId;
        hit.pItemTable = missileSource.pItemTable;
        hit.targetCurrentHp = missileSource.targetCurrentHp;
        hit.resistances = missileSource.resistances;
        hit.weaponElements = missileSource.weaponElements;
        hit.missileFlightDistance = missileSource.flightDistance;
        hit.blastMonsters = missileSource.blastMonsters;
        hit.carnageArrow = missileSource.carnageArrow;
        hit.carnageTargets = missileSource.carnageTargets;
        hit.targetKindFlags = missileSource.targetKindFlags;
        hit.partyCount = missileSource.partyCount;
        hit.pParty = missileSource.pParty;
        hit.attackerMemberIndex = missileSource.attackerMemberIndex;
        hit.targetEdgeDistance = missileSource.targetEdgeDistance;
        hit.spellDamageTakenPercent = missileSource.spellId != 0 ? missileSource.arcane.spellDamageTakenPercent : 0;
    }

    // Spell Reaver: the nine magic resistances count half, whoever's hit it is (Arcane's average of them too).
    if (missileSource.arcane.magicResistancesHalved)
    {
        if (type != CombatDamageType::Physical && type != CombatDamageType::Energy
            && type != CombatDamageType::Irresistible)
        {
            resistance = ArcaneSpell::reavedResistance(resistance);
        }

        for (int *pResistance : {&hit.resistances.fire, &hit.resistances.air, &hit.resistances.water,
                 &hit.resistances.earth, &hit.resistances.spirit, &hit.resistances.mind, &hit.resistances.body,
                 &hit.resistances.light, &hit.resistances.dark})
        {
            *pResistance = ArcaneSpell::reavedResistance(*pResistance);
        }
    }

    hit.amount = damage + missileSource.addedElementalDamage;
    hit.type = type;
    hit.resistance = resistance;
    hit.hourOfPowerResistanceBonus = hourOfPowerResistanceBonus;
    hit.targetFacts = targetFacts;
    hit.attackerFacts = attackerFacts;
    hit.pRng = &rng;
    const int result = rules.damageToMonster(hit);

    if (pWeaponShare != nullptr)
    {
        *pWeaponShare = hit.weaponShare;
    }

    return result;
}
}
