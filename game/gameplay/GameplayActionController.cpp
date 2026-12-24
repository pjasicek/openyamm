#include "game/gameplay/GameplayActionController.h"
#include "engine/Localization.h"

#include "game/audio/GameAudioSystem.h"
#include "game/gameplay/ClassAbilityCasts.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/gameplay/GameplayActorHitFeedback.h"
#include "game/gameplay/GameplayFxService.h"
#include "game/gameplay/GameplayProjectileService.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/GameplayItemService.h"
#include "game/gameplay/GameplaySpellService.h"
#include "game/gameplay/MeleeContactEffects.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/items/InventoryItemUseRuntime.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/PotionUpkeep.h"
#include "game/mm9/Mm9HirelingCombat.h"
#include "game/mm9/Mm9HirelingTable.h"
#include "game/party/PartySpellSystem.h"
#include "game/party/SkillData.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellIds.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/gameplay/SummoningSpellCasts.h"
#include "game/party/SpellSchool.h"
#include "game/party/WorldSpells.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/CombatRules.h"
#include "game/rules/SpellRules.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/StringUtils.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/MonsterProjectileTable.h"
#include "game/tables/MonsterTable.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <limits>
#include <random>

namespace OpenYAMM::Game
{
namespace
{
constexpr float CharacterMeleeAttackDistance = 407.2f;
constexpr float CharacterRangedAttackDistance = 5120.0f;
constexpr float DragonBreathSourceHeight = 96.0f;
constexpr float PartyMemberProjectileLateralSpacing = 28.0f;
constexpr float ProjectileRightVectorEpsilon = 0.0001f;
constexpr float MeleeContactNormalEpsilon = 0.0001f;
// A blow below this fraction of the target's maximum HP glances; at or above the crushing fraction (or a kill or
// critical damage) it crushes.
constexpr float MeleeGlancingDamageFraction = 0.06f;
constexpr float MeleeCrushingDamageFraction = 0.3f;
// The camera kick on a critical or killing melee blow, about 1.5 degrees.
constexpr float MeleeCameraKickRadians = 0.026f;
// A solo dragon's breath: its source this far in front of the eye on the ray through the mouth on screen (inside the
// party's collision radius, so it never starts beyond a wall), and the view's upward kick as it leaves, about 2 degrees.
constexpr float BreathCameraKickRadians = 0.035f;
// Fireball's explosion, where a Carnage arrow or a BlastBlaster shot strikes (unless its world missile names another).
constexpr uint32_t FireballExplosionObjectId = 1051;

void resetQuickCastRepeatState(GameplayScreenState::QuickSpellState &quickSpellState)
{
    quickSpellState.castRepeatCooldownSeconds = 0.0f;
    quickSpellState.castLatch = false;
    quickSpellState.castRepeating = false;
    quickSpellState.readyMemberAvailableWhileHeld = false;
}

float distanceBetween(
    const GameplayActionController::WorldPoint &left,
    const GameplayActionController::WorldPoint &right)
{
    const float deltaX = left.x - right.x;
    const float deltaY = left.y - right.y;
    const float deltaZ = left.z - right.z;
    return std::sqrt(deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ);
}

float actorDistanceFromParty(
    const GameplayActionController::PartyAttackActorFacts &actor,
    const GameplayActionController::WorldPoint &partyPosition)
{
    return std::max(0.0f, distanceBetween(actor.position, partyPosition) - static_cast<float>(actor.radius));
}

GameplayActionController::WorldPoint actorRangedTargetPoint(
    const GameplayActionController::PartyAttackActorFacts &actor)
{
    return GameplayActionController::WorldPoint{
        .x = actor.position.x,
        .y = actor.position.y,
        .z = actor.position.z + actor.targetHeight,
    };
}

GameplayWorldPoint toRuntimeWorldPoint(const GameplayActionController::WorldPoint &point)
{
    return GameplayWorldPoint{
        .x = point.x,
        .y = point.y,
        .z = point.z,
    };
}

struct MeleeContact
{
    GameplayActionController::WorldPoint point = {};
    GameplayActionController::WorldPoint normal = {};
};

// Where the blow lands: the crosshair hit on the target, else the world's visual contact point, else the target's body
// surface facing the party. The normal points outward from the target's centre.
std::optional<MeleeContact> resolveMeleeContact(
    const GameplayActionController::PartyAttackConfig &config,
    const GameplayActionController::PartyAttackActorFacts &target)
{
    const GameplayActionController::WorldPoint center = {
        .x = target.position.x,
        .y = target.position.y,
        .z = target.position.z + static_cast<float>(target.height) * 0.5f,
    };
    const GameplayActionController::WorldPoint sourceNormal = {
        .x = config.rangedSource.x - center.x,
        .y = config.rangedSource.y - center.y,
        .z = config.rangedSource.z - center.z,
    };
    GameplayActionController::WorldPoint normal = sourceNormal;
    GameplayActionController::WorldPoint contact = center;
    bool resolvedVisualContact = false;
    if (config.directTargetActorIndex == target.actorIndex && config.directTargetHitPoint)
    {
        contact = *config.directTargetHitPoint;
        resolvedVisualContact = true;
    }
    else if (config.pWorldRuntime != nullptr)
    {
        const std::optional<GameplayWorldPoint> fallbackContact =
            config.pWorldRuntime->partyAttackActorContactPoint(target.actorIndex, config.fallbackQuery);
        if (fallbackContact)
        {
            contact = {fallbackContact->x, fallbackContact->y, fallbackContact->z};
            resolvedVisualContact = true;
        }
    }

    if (resolvedVisualContact)
    {
        normal = {
            .x = contact.x - center.x,
            .y = contact.y - center.y,
            .z = contact.z - center.z,
        };
    }

    float normalLength = std::sqrt(normal.x * normal.x + normal.y * normal.y + normal.z * normal.z);
    if (!std::isfinite(normalLength) || normalLength <= MeleeContactNormalEpsilon)
    {
        normal = sourceNormal;
        normalLength = std::sqrt(normal.x * normal.x + normal.y * normal.y + normal.z * normal.z);
    }
    if (!std::isfinite(normalLength) || normalLength <= MeleeContactNormalEpsilon)
    {
        return std::nullopt;
    }
    normal.x /= normalLength;
    normal.y /= normalLength;
    normal.z /= normalLength;

    if (!resolvedVisualContact)
    {
        const float contactRadius = std::max(1.0f, static_cast<float>(target.radius));
        contact.x += normal.x * contactRadius;
        contact.y += normal.y * contactRadius;
        contact.z += normal.z * contactRadius;
    }

    return MeleeContact{contact, normal};
}

// The struck material's contact effect (blood, sparks, chips, drops) on the contact point, out of the body, more of it
// for a harder blow. Blood and gore follow the blood setting, the rest the hit effects setting.
void queueMeleeContactParticles(
    const GameplayActionController::PartyAttackConfig &config,
    const GameplayActionController::PartyAttackActorFacts &target,
    const MeleeContact &contact,
    MeleeHitStrength strength)
{
    if (config.pRuntime == nullptr || config.pMonsterTable == nullptr)
    {
        return;
    }

    const MonsterTable::MeleeHitMaterial *pMaterial = config.pMonsterTable->findMeleeHitMaterial(target.monsterId);
    const GameSettings &settings = config.pRuntime->settingsSnapshot();

    if (pMaterial == nullptr
        || pMaterial->contactEffectId.empty()
        || !(pMaterial->blood ? settings.meleeHitBloodEffects : settings.meleeHitEffects))
    {
        return;
    }

    config.pRuntime->fxService().queueSurfaceEffect(
        meleeContactEffectVariant(pMaterial->contactEffectId, strength),
        {contact.point.x, contact.point.y, contact.point.z},
        {contact.normal.x, contact.normal.y, contact.normal.z},
        meleeContactParticleScale(static_cast<float>(target.height)));
}

MeleeHitStrength resolveMeleeHitStrength(
    const GameplayActionController::PartyAttackActorFacts &target,
    const CharacterAttackResult &attack,
    int appliedDamage,
    bool killed)
{
    const float damageFraction = target.maxHp > 0
        ? static_cast<float>(appliedDamage) / static_cast<float>(target.maxHp) : 1.0f;

    if (killed || attack.criticalDamage || damageFraction >= MeleeCrushingDamageFraction)
    {
        return MeleeHitStrength::Crushing;
    }

    return damageFraction < MeleeGlancingDamageFraction ? MeleeHitStrength::Glancing : MeleeHitStrength::Normal;
}

// Where and how the attacker's blow is drawn over the contact point: the weapon's class and element, from the
// attacker's side of the party; `runeAccents` adds the runes burning on the blow (ClassAbilityLooks::runeAccents).
// Empty when the blow cannot face the camera.
std::optional<MeleeContactEffectPlacement> placeMeleeBlow(
    const GameplayActionController::PartyAttackConfig &config,
    const Character &attacker,
    size_t attackerIndex,
    const GameplayActionController::PartyAttackActorFacts &target,
    const MeleeContact &contact,
    MeleeHitStrength strength,
    bool missed,
    const ElementalDamageBonuses &runeAccents = {})
{
    const ItemDefinition *pWeapon = config.pItemTable != nullptr && attacker.equipment.mainHand != 0
            && !attacker.equipmentRuntime.mainHand.broken
        ? config.pItemTable->get(attacker.equipment.mainHand) : nullptr;
    std::mt19937 rng(config.randomSeed
        ^ static_cast<uint32_t>((target.actorIndex + 1) * 2246822519u)
        ^ static_cast<uint32_t>((attackerIndex + 1) * 3266489917u));
    std::uniform_real_distribution<float> variation(-1.0f, 1.0f);

    MeleeContactEffectInput input;
    // A dragon (who holds no weapon) rakes with its claws (docs/solo_action/DRAGON.md).
    input.weaponClass = gameRulesFor(config.pParty).classes.isDragon(attacker)
        ? MeleeWeaponClass::Claw
        : meleeWeaponClassForSkill(canonicalSkillName(pWeapon != nullptr ? pWeapon->skillGroup : "Unarmed"));
    input.strength = strength;
    input.missed = missed;
    ElementalDamageBonuses weaponElements = ItemEnchantRuntime::characterAttackElementalDamageRange(
        attacker,
        CharacterAttackMode::Melee,
        config.pItemTable,
        config.pSpecialItemEnchantTable).maximum;
    weaponElements += ItemEnchantRuntime::characterWeaponDamageElements(
        attacker, CharacterAttackMode::Melee, config.pItemTable);
    weaponElements += runeAccents;
    input.elements = meleeWeaponElementsFor(weaponElements);
    input.contact = {contact.point.x, contact.point.y, contact.point.z};
    input.viewer = {config.rangedSource.x, config.rangedSource.y, config.rangedSource.z};

    // The camera from the attack's view matrix (bx column-major rows: right, up, back; translation in 12 to 14).
    const std::array<float, 16> &view = config.fallbackQuery.viewMatrix;
    const std::array<float, 3> cameraRight = {view[0], view[4], view[8]};
    const std::array<float, 3> cameraUp = {view[1], view[5], view[9]};
    const std::array<float, 3> cameraBack = {view[2], view[6], view[10]};

    if (std::abs(cameraRight[0] * cameraRight[0] + cameraRight[1] * cameraRight[1] + cameraRight[2] * cameraRight[2]
            - 1.0f) < 0.01f)
    {
        for (size_t axis = 0; axis < 3; ++axis)
        {
            input.viewer[axis] =
                -(view[12] * cameraRight[axis] + view[13] * cameraUp[axis] + view[14] * cameraBack[axis]);
        }
        input.screenRight = cameraRight;
        input.screenUp = cameraUp;
    }
    input.memberIndex = attackerIndex;
    input.memberCount = config.pParty != nullptr ? config.pParty->memberCount() : 1;
    input.targetHeight = static_cast<float>(target.height);
    input.twoHanded = pWeapon != nullptr
        && (pWeapon->equipStat == "Weapon2" || (pWeapon->equipStat == "Weapon1or2" && attacker.equipment.offHand == 0));
    input.variation = variation(rng);
    input.blowDirection = config.blowScreenDirection;
    return buildMeleeContactEffect(input);
}

// The blow's effect and its element accents, when hit effects are on.
void queueMeleeBlowEffects(
    const GameplayActionController::PartyAttackConfig &config,
    const MeleeContactEffectPlacement &placement)
{
    if (config.pRuntime == nullptr || !config.pRuntime->settingsSnapshot().meleeHitEffects)
    {
        return;
    }

    GameplayFxService &fxService = config.pRuntime->fxService();
    fxService.queueWorldEffect(placement.effectId, placement.position, placement.rotation, placement.scale);

    for (const std::string &accentEffectId : placement.accentEffectIds)
    {
        fxService.queueWorldEffect(accentEffectId, placement.position, placement.rotation, placement.scale);
    }
}

// A small turn of the view along a critical or killing blow, when the camera kick is on.
void kickCameraAlongMeleeBlow(
    const GameplayActionController::PartyAttackConfig &config,
    const MeleeContactEffectPlacement &placement)
{
    if (config.pRuntime == nullptr
        || config.pWorldRuntime == nullptr
        || !config.pRuntime->settingsSnapshot().meleeCameraKick)
    {
        return;
    }

    config.pWorldRuntime->actorHitFeedback().triggerCameraKick(
        placement.blowScreenDirection[0],
        placement.blowScreenDirection[1],
        MeleeCameraKickRadians);
}

// Impact sound of the struck material, then an optional flash and a hitstop on the target, scaled by the blow's
// strength.
void presentMeleeHitFeedback(
    const GameplayActionController::PartyAttackConfig &config,
    const GameplayActionController::PartyAttackActorFacts &target,
    const MeleeContact &contact,
    MeleeHitStrength strength)
{
    if (config.pRuntime == nullptr
        || config.pWorldRuntime == nullptr
        || !config.pRuntime->settingsSnapshot().meleeHitFeedback)
    {
        return;
    }

    const MonsterTable::MeleeHitMaterial *pMaterial =
        config.pMonsterTable != nullptr ? config.pMonsterTable->findMeleeHitMaterial(target.monsterId) : nullptr;
    GameAudioSystem *pAudioSystem = config.pRuntime->audioSystem();

    if (pMaterial != nullptr && pAudioSystem != nullptr)
    {
        const std::string &soundPath = pMaterial->impactSoundPaths[static_cast<size_t>(strength)];

        if (!soundPath.empty())
        {
            pAudioSystem->playAssetInstance(
                soundPath,
                GameAudioSystem::PlaybackGroup::World,
                GameAudioSystem::WorldPosition{contact.point.x, contact.point.y, contact.point.z},
                false);
        }
    }

    struct HitFeedbackTuning
    {
        float flashSeconds;
        float flashPeak;
        float hitstopSeconds;
    };
    static constexpr std::array<HitFeedbackTuning, 3> TuningByStrength = {{
        {0.07f, 0.12f, 0.0f},
        {0.09f, 0.18f, 0.05f},
        {0.12f, 0.25f, 0.09f},
    }};
    const HitFeedbackTuning &tuning = TuningByStrength[static_cast<size_t>(strength)];
    const bool flash = config.pRuntime->settingsSnapshot().meleeHitFlash;
    config.pWorldRuntime->actorHitFeedback().trigger(
        target.actorIndex,
        flash ? tuning.flashSeconds : 0.0f,
        flash ? tuning.flashPeak : 0.0f,
        tuning.hitstopSeconds);
}

float partyMemberProjectileLateralOffset(size_t memberIndex, size_t memberCount)
{
    if (memberCount <= 1 || memberIndex >= memberCount)
    {
        return 0.0f;
    }

    const float centerIndex = (static_cast<float>(memberCount) - 1.0f) * 0.5f;
    return (centerIndex - static_cast<float>(memberIndex)) * PartyMemberProjectileLateralSpacing;
}

GameplayActionController::WorldPoint offsetPartyProjectileSourceForMember(
    const GameplayActionController::PartyAttackConfig &config,
    const GameplayActionController::WorldPoint &target,
    size_t memberIndex,
    size_t memberCount)
{
    const float lateralOffset = partyMemberProjectileLateralOffset(memberIndex, memberCount);

    if (lateralOffset == 0.0f)
    {
        return config.rangedSource;
    }

    float rightX = config.rangedRight.x;
    float rightY = config.rangedRight.y;
    float rightZ = config.rangedRight.z;
    float rightLength = std::sqrt(rightX * rightX + rightY * rightY + rightZ * rightZ);

    if (rightLength <= ProjectileRightVectorEpsilon)
    {
        const float forwardX = target.x - config.rangedSource.x;
        const float forwardY = target.y - config.rangedSource.y;
        const float forwardLength = std::sqrt(forwardX * forwardX + forwardY * forwardY);

        if (forwardLength <= ProjectileRightVectorEpsilon)
        {
            return config.rangedSource;
        }

        rightX = -forwardY / forwardLength;
        rightY = forwardX / forwardLength;
        rightZ = 0.0f;
        rightLength = 1.0f;
    }

    GameplayActionController::WorldPoint source = config.rangedSource;
    source.x += rightX / rightLength * lateralOffset;
    source.y += rightY / rightLength * lateralOffset;
    source.z += rightZ / rightLength * lateralOffset;
    return source;
}

GameplayActionController::WorldPoint dragonBreathSourcePoint(
    const GameplayActionController::WorldPoint &rangedSource,
    const GameplayActionController::PartyAttackConfig &config)
{
    GameplayActionController::WorldPoint source = rangedSource;
    source.z = std::min(source.z, config.partyPosition.z + DragonBreathSourceHeight);
    return source;
}

// What the dragon's rules note for its breath's blast on a party (CombatRules::partyBlastFacts), as a cast spell's.
std::optional<PartyBlastFacts> dragonBreathBlastFacts(
    const Party &party,
    const Character &attacker,
    const SpellTable *pSpellTable,
    const CharacterAttackResult &attack)
{
    const SpellEntry *pSpell = pSpellTable != nullptr ? pSpellTable->findById(attack.spellId) : nullptr;

    if (pSpell == nullptr)
    {
        return std::nullopt;
    }

    CharacterSpellCast cast = {};
    cast.pCaster = &attacker;
    cast.pItemTable = party.itemTable();
    cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    cast.pSpell = pSpell;
    cast.mastery = static_cast<SkillMastery>(attack.skillMastery);
    cast.skillLevel = attack.skillLevel;
    cast.partyCount = int(std::max<size_t>(1, party.members().size()));
    return party.rules().combat.partyBlastFacts(cast);
}

CharacterAttackMode choosePartyAttackMode(
    const CharacterAttackProfile &profile,
    bool targetInMeleeRange,
    bool eyeUnderWater)
{
    // A dragon bites a target in melee range and breathes at anything further.
    if (profile.hasDragonBreath && profile.rangedAttackBonus.has_value() && !targetInMeleeRange)
    {
        return CharacterAttackMode::DragonBreath;
    }

    if (profile.hasBlaster && profile.rangedAttackBonus.has_value())
    {
        return CharacterAttackMode::Blaster;
    }

    if (profile.hasWand && profile.rangedAttackBonus.has_value())
    {
        return CharacterAttackMode::Wand;
    }

    if (targetInMeleeRange)
    {
        return CharacterAttackMode::Melee;
    }

    // No bow, crossbow or thrown weapon is fired with the eye under a scene water volume (MM9 object.lto 0x100b3ede).
    if (profile.hasBow && profile.rangedAttackBonus.has_value() && !eyeUnderWater)
    {
        return CharacterAttackMode::Bow;
    }

    return CharacterAttackMode::Melee;
}

// Energy Blades Grandmaster: the hit may cut a raised shield to a share of what is left before it lands
// (MonsterShieldTable::overloadRules). Only rolls against a raised shield, so other targets keep their dice.
void tryOverloadActorShield(const GameplayActionController::PartyAttackConfig &config, size_t actorIndex,
    std::mt19937 &rng, std::optional<float> chance = std::nullopt)
{
    GameplayActorShields *pShields = config.pWorldRuntime->actorShields();

    if (pShields == nullptr || pShields->table() == nullptr || pShields->shieldPoints(actorIndex) <= 0.0f)
    {
        return;
    }

    const ShieldOverloadRules &rules = pShields->table()->overloadRules();

    if (std::uniform_real_distribution<float>(0.0f, 1.0f)(rng) < chance.value_or(rules.chance))
    {
        pShields->cutRaisedShield(actorIndex, rules.remainingFraction);
    }
}

CharacterAttackResult buildUntargetedMeleeAttack(const CharacterAttackProfile &profile)
{
    CharacterAttackResult attack = {};
    attack.mode = CharacterAttackMode::Melee;
    attack.canAttack = true;
    attack.hit = false;
    attack.attackBonus = profile.meleeAttackBonus;
    attack.recoverySeconds = profile.meleeRecoverySeconds;
    attack.shieldTier = profile.meleeShieldTier;
    attack.attackSoundHook = "melee_swing";
    attack.voiceHook = "attack";
    return attack;
}

CharacterAttackResult buildWorldObjectMeleeAttack(
    const CharacterAttackProfile &profile,
    float targetDistance,
    std::mt19937 &rng)
{
    CharacterAttackResult attack = buildUntargetedMeleeAttack(profile);
    attack.hit = true;
    attack.damageType = CombatDamageType::Physical;
    attack.targetDistance = std::max(0.0f, targetDistance);
    const int minimumDamage = std::max(1, profile.meleeMinDamage);
    const int maximumDamage = std::max(minimumDamage, profile.meleeMaxDamage);
    std::uniform_int_distribution<int> damageDistribution(minimumDamage, maximumDamage);
    attack.damage = damageDistribution(rng);
    return attack;
}

CharacterAttackResult buildRangedReleaseAttack(
    CharacterAttackMode mode,
    const CharacterAttackProfile &profile,
    std::mt19937 &rng)
{
    CharacterAttackResult attack = {};
    attack.mode = mode;
    attack.canAttack = profile.rangedAttackBonus.has_value();
    attack.hit = false;
    attack.resolvesOnImpact = true;
    attack.attackBonus = profile.rangedAttackBonus.value_or(profile.meleeAttackBonus);
    attack.recoverySeconds = profile.rangedRecoverySeconds;
    attack.skillLevel = profile.rangedSkillLevel;
    attack.skillMastery = profile.rangedSkillMastery;
    attack.projectileCount = profile.rangedProjectileCount;
    attack.projectileSpreadArcRadians = profile.rangedSpreadArcRadians;
    attack.spellId = profile.rangedSpellId;
    attack.shieldTier = profile.rangedShieldTier;
    attack.attackSoundHook = "wand_cast";

    if (mode == CharacterAttackMode::Bow)
    {
        attack.attackSoundHook = "bow_shot";
    }
    else if (mode == CharacterAttackMode::Blaster)
    {
        attack.attackSoundHook = attack.projectileSpreadArcRadians > 0.0f ? "blaster_scatter_shot" : "blaster_shot";
        attack.damageType = CombatDamageType::Irresistible;
    }
    else if (mode == CharacterAttackMode::DragonBreath)
    {
        attack.damageType = CombatDamageType::Irresistible;
    }

    attack.voiceHook = "attack";

    if (attack.canAttack)
    {
        attack.minimumDamage = profile.rangedMinDamage;
        attack.maximumDamage = std::max(profile.rangedMinDamage, profile.rangedMaxDamage);
        attack.damage = std::uniform_int_distribution<int>(attack.minimumDamage, attack.maximumDamage)(rng);
    }

    return attack;
}

// requireLineOfSight false: the actor was already found in sight (a solo run's talent blow: collectTalentTargets also
// takes a monster whose middle a door frame hides when its side is in view).
std::optional<GameplayActionController::PartyAttackActorFacts> resolveUsableActorTarget(
    const GameplayActionController::PartyAttackConfig &config,
    std::optional<size_t> actorIndex,
    bool requireLineOfSight = true)
{
    if (!actorIndex || config.pWorldRuntime == nullptr)
    {
        return std::nullopt;
    }

    const std::optional<GameplayPartyAttackActorFacts> actor =
        config.pWorldRuntime->partyAttackActorFacts(*actorIndex, false);

    if (!actor || !GameplayActionController::isPartyAttackActorTargetable(*actor)
        || (requireLineOfSight && !actor->lineOfSightToParty))
    {
        return std::nullopt;
    }

    return GameplayActionController::PartyAttackActorFacts{
        .actorIndex = actor->actorIndex,
        .monsterId = actor->monsterId,
        .displayName = actor->displayName,
        .position = {
            .x = actor->position.x,
            .y = actor->position.y,
            .z = actor->position.z,
        },
        .radius = actor->radius,
        .height = actor->height,
        .targetHeight = actor->targetHeight,
        .currentHp = actor->currentHp,
        .maxHp = actor->maxHp,
        .effectiveArmorClass = actor->effectiveArmorClass,
        .hourOfPowerPower = actor->hourOfPowerPower,
        .rulesetFacts = actor->rulesetFacts,
        .isDead = actor->isDead,
        .isInvisible = actor->isInvisible,
        .hostileToParty = actor->hostileToParty,
        .visibleForFallback = actor->visibleForFallback,
        .lineOfSightToParty = actor->lineOfSightToParty,
    };
}

std::optional<GameplayActionController::PartyAttackActorFacts> chooseFallbackRangedTarget(
    const GameplayActionController::PartyAttackConfig &config)
{
    if (config.pWorldRuntime == nullptr)
    {
        return std::nullopt;
    }

    const std::vector<GameplayPartyAttackActorFacts> actors =
        config.pWorldRuntime->collectPartyAttackFallbackActors(config.fallbackQuery);
    float bestDistance = std::numeric_limits<float>::max();
    std::optional<GameplayActionController::PartyAttackActorFacts> bestActor;

    for (const GameplayPartyAttackActorFacts &actor : actors)
    {
        if (!GameplayActionController::isPartyAttackFallbackCandidate(actor))
        {
            continue;
        }

        const GameplayActionController::PartyAttackActorFacts actionActor{
            .actorIndex = actor.actorIndex,
            .monsterId = actor.monsterId,
            .displayName = actor.displayName,
            .position = {
                .x = actor.position.x,
                .y = actor.position.y,
                .z = actor.position.z,
            },
            .radius = actor.radius,
            .height = actor.height,
            .targetHeight = actor.targetHeight,
            .currentHp = actor.currentHp,
            .maxHp = actor.maxHp,
            .effectiveArmorClass = actor.effectiveArmorClass,
            .hourOfPowerPower = actor.hourOfPowerPower,
            .rulesetFacts = actor.rulesetFacts,
            .isDead = actor.isDead,
            .isInvisible = actor.isInvisible,
            .hostileToParty = actor.hostileToParty,
            .visibleForFallback = actor.visibleForFallback,
            .lineOfSightToParty = actor.lineOfSightToParty,
        };
        const float distance = actorDistanceFromParty(actionActor, config.partyPosition);

        if (distance > CharacterRangedAttackDistance)
        {
            continue;
        }

        if (distance < bestDistance)
        {
            bestDistance = distance;
            bestActor = actionActor;
        }
    }

    return bestActor;
}

// The world missile an attacker's equipped gun fires (monster_projectiles.yml party), the main hand's first.
std::optional<PartyGunMissile> resolvePartyGunMissile(
    const GameplayActionController::PartyAttackConfig &config,
    const Character &attacker,
    const CharacterAttackResult &attack)
{
    if (attack.mode != CharacterAttackMode::Blaster || config.pMonsterProjectileTable == nullptr)
    {
        return std::nullopt;
    }

    for (const uint32_t itemId : {attacker.equipment.mainHand, attacker.equipment.bow})
    {
        if (const std::optional<PartyGunMissile> gun = config.pMonsterProjectileTable->findPartyGun(itemId))
        {
            return gun;
        }
    }

    return std::nullopt;
}

void playPartyAttackSound(
    const GameplayActionController::PartyAttackConfig &config,
    const Character &attacker,
    const CharacterAttackResult &attack)
{
    if (config.pRuntime == nullptr)
    {
        return;
    }

    if (attack.attackSoundHook == "wand_cast" && attack.spellId > 0)
    {
        return;
    }

    SoundId soundId = SoundId::SwingBlunt01;

    if (attack.attackSoundHook == "bow_shot")
    {
        soundId = SoundId::ShootBow;
    }
    else if (const std::optional<PartyGunMissile> gun = resolvePartyGunMissile(config, attacker, attack);
             gun && gun->shotSoundId != 0)
    {
        if (GameAudioSystem *pAudioSystem = config.pRuntime->audioSystem())
        {
            pAudioSystem->playSound(
                gun->shotSoundId,
                GameAudioSystem::PlaybackGroup::World,
                GameAudioSystem::WorldPosition{config.rangedSource.x, config.rangedSource.y, config.rangedSource.z});
        }

        return;
    }
    else if (attack.attackSoundHook == "blaster_shot")
    {
        soundId = SoundId::ShootBlaster;
    }
    else if (attack.attackSoundHook == "blaster_scatter_shot")
    {
        soundId = SoundId::ShootBlasterScatter;
    }
    else
    {
        soundId = GameMechanics::resolveCharacterAttackSoundId(attacker, config.pItemTable, attack.mode);
    }

    GameAudioSystem *pAudioSystem = config.pRuntime->audioSystem();

    if (pAudioSystem == nullptr)
    {
        return;
    }

    pAudioSystem->playCommonSound(
        soundId,
        GameAudioSystem::PlaybackGroup::World,
        GameAudioSystem::WorldPosition{config.rangedSource.x, config.rangedSource.y, config.rangedSource.z});
}

// The blow's damage after the monster's resistances; `elementalDamage` gets what its enchantments and auras added.
int resolveMeleeAppliedDamage(
    const GameplayActionController::PartyAttackConfig &config,
    const Character &attacker,
    const GameplayActionController::PartyAttackActorFacts &target,
    const CharacterAttackResult &attack,
    std::mt19937 &rng,
    int &elementalDamage)
{
    elementalDamage = 0;
    int appliedDamage = attack.damage;

    if (config.pMonsterTable == nullptr)
    {
        return appliedDamage;
    }

    const MonsterTable::MonsterStatsEntry *pStats = config.pMonsterTable->findStatsById(target.monsterId);

    if (pStats == nullptr)
    {
        return appliedDamage;
    }

    const int multiplier = gameRulesFor(config.pParty).combat.weaponKindMultiplierApplies()
        ? ItemEnchantRuntime::characterAttackDamageMultiplierAgainstMonster(
              attacker,
              CharacterAttackMode::Melee,
              config.pItemTable,
              config.pSpecialItemEnchantTable,
              pStats->kindFlags)
        : 1;
    // The weapons' elemental enchantments roll for each blow and join it; a weapon's poison share is already in it.
    // Each part is resisted by its own element. A ruleset that builds its blows' elements itself supplies them.
    ElementalDamageBonuses additionalDamage = {};

    if (!attack.rulesWeaponElements && gameRulesFor(config.pParty).combat.addsWeaponElementalDamage())
    {
        const ElementalDamageBonuses enchantDamage = ItemEnchantRuntime::rollCharacterAttackElementalDamage(
            attacker,
            CharacterAttackMode::Melee,
            config.pItemTable,
            config.pSpecialItemEnchantTable,
            rng);
        appliedDamage += enchantDamage.total();
        additionalDamage = enchantDamage;
        additionalDamage += ItemEnchantRuntime::characterWeaponDamageElements(
            attacker, CharacterAttackMode::Melee, config.pItemTable);
    }

    additionalDamage.fire *= multiplier;
    additionalDamage.air *= multiplier;
    additionalDamage.water *= multiplier;
    additionalDamage.earth *= multiplier;
    additionalDamage.body *= multiplier;
    additionalDamage.light *= multiplier;
    additionalDamage.dark *= multiplier;
    additionalDamage.fire += attack.rulesElementalDamage.fire;
    additionalDamage.air += attack.rulesElementalDamage.air;
    additionalDamage.water += attack.rulesElementalDamage.water;
    additionalDamage.earth += attack.rulesElementalDamage.earth;
    additionalDamage.body += attack.rulesElementalDamage.body;
    additionalDamage.light += attack.rulesElementalDamage.light;
    additionalDamage.dark += attack.rulesElementalDamage.dark;
    elementalDamage = additionalDamage.total();

    // A world enchantment's bonus against its monsters (Hesper's Kreegan-bane).
    if (attacker.meleeWeaponEnchant.bonusAgainst(target.monsterId))
    {
        appliedDamage += appliedDamage * attacker.meleeWeaponEnchant.bonusDamagePercent / 100;
    }

    MonsterDamageHit hit = {};
    hit.amount = appliedDamage * multiplier;
    // Rules whose hit holds its elements (Standard: the base is the rest) count the rules' elements in it too (a Fire
    // Rune's fire); MAW resists them apart and adds them later.
    if (gameRulesFor(config.pParty).combat.addsWeaponElementalDamage())
    {
        hit.amount += attack.rulesElementalDamage.total();
    }
    hit.type = attack.damageType;
    hit.weaponElements = additionalDamage;
    hit.resistances = MonsterDamageResistances{
        .fire = pStats->fireResistance,
        .air = pStats->airResistance,
        .water = pStats->waterResistance,
        .earth = pStats->earthResistance,
        .spirit = pStats->spiritResistance,
        .mind = pStats->mindResistance,
        .body = pStats->bodyResistance,
        .light = pStats->lightResistance,
        .dark = pStats->darkResistance,
        .physical = pStats->physicalResistance,
    };
    hit.hourOfPowerResistanceBonus = target.hourOfPowerPower;
    hit.targetFacts = target.rulesetFacts;
    hit.pMeleeAttacker = &attacker;
    hit.lateDamage = attack.rulesLateDamage;
    hit.pItemTable = config.pItemTable;
    hit.targetCurrentHp = target.currentHp;
    hit.pRng = &rng;
    return gameRulesFor(config.pParty).combat.damageToMonster(hit);
}

// A class ability's sound where it happens (ClassAbilityLooks.h), in the attacker's game as the blow's own sounds.
void playClassLookSound(const GameplayActionController::PartyAttackConfig &config, uint32_t soundId, float x, float y,
    float z)
{
    if (config.pRuntime != nullptr && config.pRuntime->audioSystem() != nullptr)
    {
        config.pRuntime->audioSystem()->playSound(
            soundId, GameAudioSystem::PlaybackGroup::World, GameAudioSystem::WorldPosition{x, y, z});
    }
}

// Cleave's and Thunder Rune's strikes (ClassAbilities.h) after a blow of the attacker's landed on `target`: a running
// Cleave strikes the nearest hostile monsters beside the target (within its radius of it) with its share of the blow
// and uses one of its blows; a burning Thunder Rune's lightning strikes the nearest other one within its reach of the
// target with its share, as Air. Each goes through the world's melee damage after the monster's resistances (a co-op
// guest's replica asks its host), without a hit reaction, and counts as a talent's extra blow for the class bar.
// The Jarl's knockback (ClassWeapons.h, CLASSES.md "Knockback on every blow"): a blow of a hand holding a mace shoves
// the monster back, never out of its own melee reach of the party (nor the party's), with the ordinary hit-reaction
// rules; a boss half as far. A critical blow may first interrupt its wind-up, by the rules' limit (MAW: the paralysis
// group's diminishing returns; Standard: a cooldown per monster), never a boss's.
void knockBackClassBlow(
    const GameplayActionController::PartyAttackConfig &config,
    const Character &attacker,
    const GameplayActionController::PartyAttackActorFacts &target,
    bool critical)
{
    const ClassKnockback *pKnockback = ClassWeapons::knockback(attacker, config.pItemTable);

    if (pKnockback == nullptr || config.pWorldRuntime == nullptr || config.pParty == nullptr)
    {
        return;
    }

    IGameplayWorldRuntime &world = *config.pWorldRuntime;
    const GameRules &rules = gameRulesFor(config.pParty);
    GameplayRuntimeActorState actor = {};

    if (!world.actorRuntimeState(target.actorIndex, actor) || actor.isDead)
    {
        return;
    }

    // A boss as the other class abilities read one: the boss modifier, a boss affix, or the rules' immunity.
    const MonsterModifierSet *pModifiers =
        config.pMonsterTable != nullptr ? config.pMonsterTable->findModifiers(actor.monsterId) : nullptr;
    const bool boss = (pModifiers != nullptr && pModifiers->boss) || actor.rulesetFacts.bossAffix != 0
        || rules.spells.ignoresCrowdControl(actor.rulesetFacts);

    if (critical && !boss
        && (actor.animationState == ActorAiAnimationState::AttackMelee
            || actor.animationState == ActorAiAnimationState::AttackRanged))
    {
        CrowdControlCast interrupt = {};
        interrupt.pCaster = &attacker;
        interrupt.targetLevel = actor.rulesetFacts.level;
        interrupt.pTargetFacts = &actor.rulesetFacts;
        interrupt.targetKey = mapActorKey(world.mapName(), target.actorIndex);
        interrupt.partySize = config.pParty->memberCount();
        interrupt.nowSeconds = double(world.gameMinutes()) * 2.0;

        if (const std::optional<float> cooldown = rules.spells.classAbilityInterruptCooldown(
                interrupt, pKnockback->interruptStandardCooldownSeconds, pKnockback->interruptMawSeconds))
        {
            world.interruptActorWindUp(target.actorIndex, *cooldown);
        }
    }

    const std::optional<float> reach = world.actorPartyMeleeReach(target.actorIndex);
    const float deltaX = actor.preciseX - config.partyPosition.x;
    const float deltaY = actor.preciseY - config.partyPosition.y;
    const float deltaZ = actor.preciseZ - config.partyPosition.z;
    const float distance = std::sqrt(deltaX * deltaX + deltaY * deltaY);

    if (!reach || distance <= 0.01f)
    {
        return;
    }

    // Monster and party reach each other within a distance between their centres (the gap the AI measures, height
    // included); the push is horizontal, so it keeps within that distance's horizontal part.
    const float keep = std::min(*reach, float(actor.radius) + CharacterMeleeAttackDistance);
    const float horizontalKeep = std::sqrt(std::max(0.0f, keep * keep - deltaZ * deltaZ));
    const float push = ClassWeapons::pushDistance(*pKnockback, horizontalKeep, distance, boss);

    if (push > 0.0f)
    {
        world.pushActor(target.actorIndex, deltaX / distance, deltaY / distance, push, ActorPushStagger::Normal);

        // Its look: dust kicked up under the monster along the push (with the hit effects), and a thump (with the hit
        // feedback).
        if (config.pRuntime != nullptr && config.pRuntime->settingsSnapshot().meleeHitEffects)
        {
            const float yaw = std::atan2(deltaY, deltaX);
            config.pRuntime->fxService().queueWorldEffect(std::string(ClassAbilityLooks::KnockbackEffectId),
                {actor.preciseX, actor.preciseY, actor.preciseZ}, {0.0f, 0.0f, std::sin(yaw * 0.5f),
                    std::cos(yaw * 0.5f)}, ClassAbilityLooks::knockbackScale(float(actor.height)));
        }

        if (config.pRuntime != nullptr && config.pRuntime->settingsSnapshot().meleeHitFeedback)
        {
            playClassLookSound(config, ClassAbilityLooks::KnockbackSoundId, actor.preciseX, actor.preciseY,
                actor.preciseZ + float(actor.height) * 0.3f);
        }
    }
}

uint32_t meleeWeaponId(const Character &attacker, const ItemTable *pItems)
{
    const auto usable = [pItems](uint32_t id, bool broken)
    {
        const ItemDefinition *pItem = pItems && id && !broken ? pItems->get(id) : nullptr;
        return pItem && pItem->equipStat != "WeaponW" && ClassWeapons::meleeWeapon(*pItem);
    };
    if (usable(attacker.equipment.mainHand, attacker.equipmentRuntime.mainHand.broken))
    {
        return attacker.equipment.mainHand;
    }
    return usable(attacker.equipment.offHand, attacker.equipmentRuntime.offHand.broken)
        ? attacker.equipment.offHand : 0;
}

void strikeClassAbilityFollowUps(
    const GameplayActionController::PartyAttackConfig &config,
    size_t attackerMemberIndex,
    Character &attacker,
    const GameplayActionController::PartyAttackActorFacts &target,
    const CharacterAttackResult &blow,
    std::mt19937 &rng)
{
    const float cleaveShare = ClassAbilities::cleaveShare(attacker);
    const float runeShare = ClassAbilities::thunderRuneShare(attacker);

    if ((cleaveShare <= 0.0f && runeShare <= 0.0f) || config.pWorldRuntime == nullptr || blow.damage <= 0)
    {
        return;
    }

    IGameplayWorldRuntime &world = *config.pWorldRuntime;
    // The living hostile monsters within `radius` of the target, nearest first; `taken` are left out.
    const auto nearTarget = [&config, &world, &target](float radius, const std::vector<size_t> &taken)
    {
        std::vector<std::pair<float, GameplayActionController::PartyAttackActorFacts>> found;

        for (const size_t index : world.collectMapActorIndicesWithinRadius(target.position.x, target.position.y,
                 target.position.z, radius, false, target.position.x, target.position.y, target.position.z))
        {
            const std::optional<GameplayActionController::PartyAttackActorFacts> facts =
                resolveUsableActorTarget(config, index, false);

            if (index == target.actorIndex || !facts || !facts->hostileToParty || facts->currentHp <= 0
                || std::find(taken.begin(), taken.end(), index) != taken.end())
            {
                continue;
            }

            found.emplace_back(std::hypot(facts->position.x - target.position.x,
                facts->position.y - target.position.y), *facts);
        }

        std::sort(found.begin(), found.end(), [](const auto &left, const auto &right)
            { return left.first < right.first; });
        std::vector<GameplayActionController::PartyAttackActorFacts> actors;

        for (auto &entry : found)
        {
            actors.push_back(std::move(entry.second));
        }

        return actors;
    };
    const auto strike = [&config, &world, &attacker, &rng, attackerMemberIndex](
                            const GameplayActionController::PartyAttackActorFacts &other,
                            const CharacterAttackResult &part)
    {
        int elementalDamage = 0;
        int damage = resolveMeleeAppliedDamage(config, attacker, other, part, rng, elementalDamage);

        if (!GameplayCombatController::partyHitLands(damage, false))
        {
            return false;
        }

        const int beforeHp = other.currentHp;

        if (!world.applyPartyAttackMeleeDamage(other.actorIndex, damage, toRuntimeWorldPoint(config.partyPosition),
                part.shieldTier, part.shieldModifiers, false, false, 0,
                {attackerMemberIndex, 0, world.observesDamage() ? meleeWeaponId(attacker, config.pItemTable) : 0,
                    part.damageType, &damage}))
        {
            return false;
        }

        const std::optional<GameplayPartyAttackActorFacts> after = world.partyAttackActorFacts(other.actorIndex, false);
        ClassResources::blowLanded(attacker, config.pItemTable, 0.0f, beforeHp > 0 && after && after->currentHp <= 0,
            true);
        return true;
    };
    const auto scaled = [](int value, float share)
    {
        return int(std::lround(float(value) * share));
    };
    std::vector<size_t> struck;

    if (cleaveShare > 0.0f)
    {
        // The blow's roll and its rules' elements at the share; no late damage, no second roll of the enchantments.
        CharacterAttackResult part = blow;
        part.damage = std::max(1, scaled(blow.damage, cleaveShare));
        part.rulesWeaponElements = true;
        part.rulesLateDamage = {};
        part.criticalDamage = false;
        part.stunTarget = false;
        ElementalDamageBonuses &elements = part.rulesElementalDamage;
        elements.fire = scaled(elements.fire, cleaveShare);
        elements.air = scaled(elements.air, cleaveShare);
        elements.water = scaled(elements.water, cleaveShare);
        elements.earth = scaled(elements.earth, cleaveShare);
        elements.body = scaled(elements.body, cleaveShare);
        elements.light = scaled(elements.light, cleaveShare);
        elements.dark = scaled(elements.dark, cleaveShare);
        const std::vector<GameplayActionController::PartyAttackActorFacts> beside =
            nearTarget(ClassAbilities::cleaveRadius(attacker), struck);

        for (size_t index = 0; index < beside.size() && int(index) < ClassAbilities::cleaveTargets(attacker); ++index)
        {
            // Each monster the blow sweeps into shows the weapon's own blow and what it is made of (its look).
            if (strike(beside[index], part))
            {
                if (const std::optional<MeleeContact> contact = resolveMeleeContact(config, beside[index]))
                {
                    queueMeleeContactParticles(config, beside[index], *contact, MeleeHitStrength::Normal);

                    if (const std::optional<MeleeContactEffectPlacement> swipe = placeMeleeBlow(config, attacker,
                            attackerMemberIndex, beside[index], *contact, MeleeHitStrength::Normal, false))
                    {
                        queueMeleeBlowEffects(config, *swipe);
                    }
                }
            }

            struck.push_back(beside[index].actorIndex);
        }

        ClassAbilities::cleaveBlowUsed(attacker);
    }

    if (runeShare > 0.0f)
    {
        // The lightning alone: Air at the share of the blow's roll, struck as the rune's own spell row (its hit is
        // class-ability damage: the rules' spell leech and hit text, its kill counted as a spell's).
        const std::vector<GameplayActionController::PartyAttackActorFacts> jump =
            nearTarget(ClassAbilities::thunderRuneRadius(attacker), {});
        const uint32_t runeId = spellIdValue(SpellId::RunesThunderRune);
        const SkillMastery mastery = ClassAbilities::skillMastery(attacker, runeId);
        const uint32_t level = ClassAbilities::skillLevel(attacker, runeId);

        // No other monster within its reach: the lightning strikes the struck monster itself, for its lone share
        // (phase 7's ruling, 2026-12-12), a hit of its own outside the class bonus cap, as the jump is.
        if (jump.empty())
        {
            const float loneShare = ClassAbilities::thunderRuneLoneShare(attacker);
            const std::optional<GameplayPartyAttackActorFacts> after =
                world.partyAttackActorFacts(target.actorIndex, false);

            if (loneShare > 0.0f && after && after->currentHp > 0)
            {
                world.applyPartySpellToActor(target.actorIndex, runeId, level, mastery,
                    std::max(1, scaled(blow.damage, loneShare)), config.partyPosition.x, config.partyPosition.y,
                    config.partyPosition.z, uint32_t(attackerMemberIndex), false);
            }
            return;
        }

        // One nearby enemy per Runes mastery rank. Every arc starts at the original target.
        const size_t count = std::min(jump.size(), size_t(mastery));
        const int damage = std::max(1, scaled(blow.damage, runeShare));
        const GameplayActionController::WorldPoint from = actorRangedTargetPoint(target);
        for (size_t i = 0; i < count; ++i)
        {
            const GameplayActionController::PartyAttackActorFacts &other = jump[i];
            if (world.applyPartySpellToActor(other.actorIndex, runeId, level, mastery, damage,
                    config.partyPosition.x, config.partyPosition.y, config.partyPosition.z,
                    uint32_t(attackerMemberIndex), false) && config.pRuntime != nullptr)
            {
                const GameplayActionController::WorldPoint to = actorRangedTargetPoint(other);
                config.pRuntime->fxService().queueSpellJump(
                    runeId, {from.x, from.y, from.z}, other.actorIndex, {to.x, to.y, to.z});
            }
        }
    }
}

std::mt19937 buildPartyAttackRng(
    const GameplayActionController::PartyAttackConfig &config,
    size_t actingMemberIndex,
    std::optional<size_t> targetActorIndex)
{
    const uint32_t seed =
        config.randomSeed
        ^ static_cast<uint32_t>((targetActorIndex.value_or(0) + 1) * 2654435761u)
        ^ static_cast<uint32_t>(actingMemberIndex * 40503u);
    return std::mt19937(seed);
}

void clearInvisibility(Party &party)
{
    if (party.hasPartyBuff(PartyBuffId::Invisibility))
    {
        party.clearPartyBuff(PartyBuffId::Invisibility);
    }
}

// The ranged weapon a Shoot order fires, choosePartyAttackMode's choice at a target out of reach; none without one.
std::optional<CharacterAttackMode> shootingAttackMode(const CharacterAttackProfile &profile, bool eyeUnderWater)
{
    const CharacterAttackMode mode = choosePartyAttackMode(profile, false, eyeUnderWater);
    return mode != CharacterAttackMode::Melee ? std::optional<CharacterAttackMode>(mode) : std::nullopt;
}

BattleOrderSituation battleOrderSituation(
    const Party &party,
    size_t memberIndex,
    std::optional<float> targetDistance,
    const IGameplayWorldRuntime *pWorldRuntime)
{
    BattleOrderSituation situation;
    situation.targetDistance = targetDistance;
    situation.indoors = pWorldRuntime != nullptr && !pWorldRuntime->isOpenAirMap();

    // Every combatant: MM9's hirelings fight beside the members and take their heals (OY-583).
    for (size_t index = 0; index < party.combatantCount(); ++index)
    {
        const Character &member = *party.combatant(index);
        const int maximum = party.reachableMaximumHealth(index);

        // The dead, eradicated and stoned are beyond a heal.
        if (maximum <= 0
            || member.conditions.test(size_t(CharacterCondition::Dead))
            || member.conditions.test(size_t(CharacterCondition::Eradicated))
            || member.conditions.test(size_t(CharacterCondition::Petrified)))
        {
            continue;
        }

        situation.lowestAllyHealthShare =
            std::min(situation.lowestAllyHealthShare, std::max(0.0f, float(member.health) / float(maximum)));
    }

    if (const Character *pMember = party.member(memberIndex))
    {
        situation.spellPoints = pMember->spellPoints;
        situation.maximumSpellPoints = party.reachableMaximumSpellPoints(memberIndex);
        situation.classBarShare = ClassResources::share(*pMember);
        const int maximumHealth = party.reachableMaximumHealth(memberIndex);

        if (maximumHealth > 0)
        {
            situation.ownHealthShare = std::max(0.0f, float(pMember->health) / float(maximumHealth));
        }
    }

    return situation;
}

// A spell order the member can cast now: known, paid for (mana and the rules' other means: an Assassin's combo
// points), its conditions met with the SP it leaves, not a buff already up on everyone it reaches, and allowed at this
// place and hour. Whether it finds a target is the cast's own business.
bool castableOrderSpell(
    const GameplayActionController::PartyAttackConfig &config,
    size_t memberIndex,
    const Character &member,
    const BattleOrder &order,
    BattleOrderSituation situation,
    const std::optional<GameplayActionController::PartyAttackActorFacts> &target)
{
    if (config.pParty == nullptr || config.pSpellTable == nullptr || config.pRuntime == nullptr
        || config.pSpellService == nullptr)
    {
        return false;
    }

    const SpellEntry *pSpellEntry = config.pSpellTable->findByName(order.spellName, spellKnownBy(member));

    if (pSpellEntry == nullptr || !member.knowsSpell(uint32_t(pSpellEntry->id)))
    {
        return false;
    }

    const uint32_t spellId = uint32_t(pSpellEntry->id);
    const Party &party = *config.pParty;
    const std::optional<uint32_t> manaCost = PartySpellSystem::manaCost(party, member, *config.pSpellTable, spellId);

    if (isSummoningSpell(spellId) && !summoningOrderDue(party, memberIndex, spellId, situation.lowestAllyHealthShare))
    {
        return false;
    }

    // Not on its cooldown (the Summoner's spells, the class abilities), a class ability's effect over and its bar able
    // to pay, and nothing else the rules refuse: a cast refused would use the press and leave the orders below unrun.
    if ((manaCost && !party.canSpendSpellPoints(memberIndex, int(*manaCost)))
        || PartySpellSystem::readinessRefusal(party, memberIndex, *pSpellEntry).has_value()
        || !battleOrderConditionsHold(order, situation, manaCost.value_or(0)))
    {
        return false;
    }

    if (spellId == spellIdValue(SpellId::FingerOfDeath))
    {
        const std::optional<size_t> locked = config.pRuntime->viewModelLink().fingerTarget;
        if (!target || (locked && *locked != target->actorIndex) || !config.pWorldRuntime)
        {
            return false;
        }
        const auto odds = PartySpellSystem::fingerOfDeathPreview(
            party, memberIndex, *config.pWorldRuntime, target->actorIndex);
        return odds && odds->fatalChance() > 0;
    }

    if (spellId == spellIdValue(SpellId::RingOfFire))
    {
        const CharacterSkill *pFire = member.findSkill("FireMagic");
        if (!pFire || !situation.targetDistance
            || *situation.targetDistance > PartySpellSystem::ringOfFireRadius(pFire->mastery))
        {
            return false;
        }
    }

    if (spellId == spellIdValue(SpellId::MoonRay) && !target)
    {
        return false;
    }

    // A class ability with a reach of its own (Thunder Bolt) waits for a monster within it: its cast would be refused.
    if (const float range = ClassAbilities::targetRange(member, spellId);
        range > 0.0f && (!situation.targetDistance || *situation.targetDistance > range))
    {
        return false;
    }

    // Thunderclap waits for a hostile monster in its cone along the view: its cast would be refused.
    if (spellId == spellIdValue(SpellId::RunesThunderclap) && config.pWorldRuntime != nullptr
        && !thunderclapFindsMonster(member, *config.pWorldRuntime, config.pWorldRuntime->partyX(),
            config.pWorldRuntime->partyY(), config.pWorldRuntime->partyFootZ(),
            config.pWorldRuntime->gameplayCameraYawRadians()))
    {
        return false;
    }

    // A buff, on the party or on members (Bless, Preservation) or several at once (Hour of Power), waits until it is
    // gone from someone, as an upkeep order without early renewal does (OY-487). A spell the rules cast as an aura
    // keeps the party buff test: a press while it is on would switch it off.
    if (isSpellId(castsAsSpellId(spellId), SpellId::Awaken)
        || (PartySpellSystem::isUpkeepBuffSpell(spellId)
            && !party.rules().spells.castsAsAura(party, memberIndex, spellId)))
    {
        if (!PartySpellSystem::upkeepNeed(party, memberIndex, spellId, config.pSpellTable, std::nullopt))
        {
            return false;
        }
    }
    else if (const std::optional<PartyBuffId> partyBuff = PartySpellSystem::partyBuffOfSpell(party, spellId);
             partyBuff && party.hasPartyBuff(*partyBuff))
    {
        return false;
    }

    return config.pWorldRuntime == nullptr || PartySpellSystem::worldAllowsSpell(party, *config.pWorldRuntime, spellId);
}

// An MM9 hireling's turn (docs/mm9/MM9_HIRELINGS.md 9.2): it acts from the party's position at the creature under
// the crosshair. A blow or shot rolls the row's dice with the monster attack rules (Mm9HirelingCombat; its numbers are
// a MONSTERS row) and lands through the party's own melee and missile paths, so monster resistances, kills and
// experience stay with them. A caster's spell goes through PartySpellSystem::castSpell as a wand's does, at the row's
// skill and mastery and without mana, so each spell keeps its one implementation. Then the row's recovery.
GameplayActionController::PartyAttackExecutionResult executeHirelingAttack(
    const GameplayActionController::PartyAttackConfig &config,
    size_t combatantIndex)
{
    GameplayActionController::PartyAttackExecutionResult result = {};
    Party &party = *config.pParty;
    const Mm9PartyHireling *pPartyHireling = party.hirelingCombatant(combatantIndex);
    const Mm9Hireling *pRow = pPartyHireling != nullptr && config.pMm9HirelingTable != nullptr
        ? config.pMm9HirelingTable->find(pPartyHireling->rudeId)
        : nullptr;
    Character *pHireling = party.combatant(combatantIndex);

    if (pRow == nullptr || pHireling == nullptr || !GameMechanics::canTakeGameplayAction(*pHireling))
    {
        return result;
    }

    // The rules' scale of the row (MAW: the party's level, MawClassRules::scaleHirelings); 1 under Standard.
    const double damageScale = pPartyHireling->rulesDamageScale;
    const double skillScale = pPartyHireling->rulesSkillScale;
    result.attempted = true;
    result.actingMemberIndex = combatantIndex;

    if (party.hasPartyBuff(PartyBuffId::Invisibility))
    {
        party.clearPartyBuff(PartyBuffId::Invisibility);
    }

    const std::optional<GameplayActionController::PartyAttackActorFacts> target =
        resolveUsableActorTarget(config, config.directTargetActorIndex);
    result.targetActorIndex = target ? std::optional<size_t>(target->actorIndex) : std::nullopt;
    const float targetDistance = target ? actorDistanceFromParty(*target, config.partyPosition) : 0.0f;
    const bool targetInMeleeRange = target.has_value() && targetDistance <= CharacterMeleeAttackDistance;
    std::mt19937 rng = buildPartyAttackRng(config, combatantIndex, result.targetActorIndex);
    const bool turnBased = config.pRuntime != nullptr && config.pRuntime->turnBasedCombatRuntime().active();
    const Mm9HirelingAction action = chooseMm9HirelingAction(
        *pRow, target.has_value(), targetInMeleeRange, std::uniform_int_distribution<int>(1, 100)(rng), turnBased);
    CharacterAttackResult attack = {};
    attack.recoverySeconds = Party::hirelingRecoverySeconds(*pHireling, pRow->recoverySeconds);
    bool actionPerformed = false;
    bool attacked = false;
    bool killed = false;
    std::optional<int> appliedMeleeDamage;
    GameplayActionController::WorldPoint rangedTarget = target ? actorRangedTargetPoint(*target)
        : config.hasRayRangedTarget ? config.rayRangedTarget
                                    : config.defaultRangedTarget;

    if (action.kind == Mm9HirelingActionKind::Spell && config.pSpellTable != nullptr && config.pWorldRuntime != nullptr)
    {
        const SpellEntry *pSpellEntry = config.pSpellTable->findByName(action.pSpell->name);

        if (pSpellEntry != nullptr)
        {
            PartySpellCastRequest spellRequest = {};
            spellRequest.casterMemberIndex = combatantIndex;
            spellRequest.spellId = uint32_t(pSpellEntry->id);
            spellRequest.quickCast = true;
            spellRequest.targetActorIndex = result.targetActorIndex;
            spellRequest.hasTargetPoint = true;
            spellRequest.targetX = rangedTarget.x;
            spellRequest.targetY = rangedTarget.y;
            spellRequest.targetZ = rangedTarget.z;
            spellRequest.skillLevelOverride =
                std::max<uint32_t>(1, uint32_t(std::lround(action.pSpell->skillLevel * skillScale)));
            spellRequest.skillMasteryOverride = action.pSpell->mastery;
            spellRequest.bypassRequiredMastery = true;
            spellRequest.turnBasedPendingAction = turnBased;
            spellRequest.spendMana = false;
            spellRequest.applyRecovery = false;
            const PartySpellCastResult spellResult =
                PartySpellSystem::castSpell(party, *config.pWorldRuntime, *config.pSpellTable, spellRequest);
            attacked = spellResult.status == PartySpellCastStatus::Succeeded;
            actionPerformed = attacked;
            attack.mode = CharacterAttackMode::Wand;
            attack.canAttack = true;
            attack.spellId = pSpellEntry->id;

            if (attacked)
            {
                config.pWorldRuntime->applyPendingSpellCastWorldEffects(spellResult);
            }
        }
    }
    else if (action.kind == Mm9HirelingActionKind::Melee && config.pWorldRuntime != nullptr)
    {
        attack.mode = CharacterAttackMode::Melee;
        attack.canAttack = true;
        attack.damageType = action.pAttack->damageType;
        actionPerformed = true;

        // Turn-based with nothing in reach: the blow swings at the air and spends the turn.
        if (targetInMeleeRange)
        {
            attack.targetArmorClass = target->effectiveArmorClass;
            attack.targetDistance = targetDistance;
            attack.hit = mm9HirelingAttackHits(*pHireling, true, target->effectiveArmorClass, rng);
            attack.damage = attack.hit
                ? int(std::lround(rollMm9HirelingAttackDamage(*action.pAttack, *pHireling, true, rng) * damageScale))
                : 0;
        }

        if (attack.hit)
        {
            int elementalDamage = 0;
            const int appliedDamage =
                resolveMeleeAppliedDamage(config, *pHireling, *target, attack, rng, elementalDamage);
            appliedMeleeDamage = appliedDamage;
            const int beforeHp = target->currentHp;
            attacked = GameplayCombatController::partyHitLands(appliedDamage, false)
                && config.pWorldRuntime->applyPartyAttackMeleeDamage(
                    target->actorIndex,
                    appliedDamage,
                    toRuntimeWorldPoint(config.partyPosition),
                    attack.shieldTier,
                    attack.shieldModifiers,
                    attack.criticalDamage);

            if (attacked)
            {
                const std::optional<GameplayPartyAttackActorFacts> afterTarget =
                    config.pWorldRuntime->partyAttackActorFacts(target->actorIndex, false);
                killed = beforeHp > 0 && afterTarget && afterTarget->currentHp <= 0;

                if (const std::optional<MeleeContact> contact = resolveMeleeContact(config, *target))
                {
                    const MeleeHitStrength strength = resolveMeleeHitStrength(*target, attack, appliedDamage, killed);
                    queueMeleeContactParticles(config, *target, *contact, strength);
                    presentMeleeHitFeedback(config, *target, *contact, strength);
                }

                config.pWorldRuntime->refreshWorldHover(config.worldInspectionRefreshRequest);
            }
        }
    }
    else if (action.kind == Mm9HirelingActionKind::Ranged && config.pWorldRuntime != nullptr)
    {
        attack.mode = CharacterAttackMode::Bow;
        attack.canAttack = true;
        attack.damageType = action.pAttack->damageType;
        attack.damage =
            int(std::lround(rollMm9HirelingAttackDamage(*action.pAttack, *pHireling, false, rng) * damageScale));
        // The missile's hit roll on impact takes the hireling's level as its attack bonus, as a monster's level
        // drives its own hit roll.
        attack.attackBonus = int(pHireling->level) + pHireling->magicalBonuses.rangedAttack;
        const GameplayPartyAttackProjectileRequest projectileRequest = {
            .sourcePartyMemberIndex = combatantIndex,
            .objectId = config.arrowProjectileObjectId,
            .damage = attack.damage,
            .attackBonus = attack.attackBonus,
            .useActorHitChance = true,
            .damageType = attack.damageType,
            .source = toRuntimeWorldPoint(config.rangedSource),
            .target = toRuntimeWorldPoint(rangedTarget),
            .turnBasedPendingAction = turnBased,
            .targetActorIndex = result.targetActorIndex,
        };
        attacked = config.pWorldRuntime->spawnPartyAttackProjectile(projectileRequest);
        actionPerformed = attacked;
    }

    if (actionPerformed)
    {
        playPartyAttackSound(config, *pHireling, attack);

        if (turnBased)
        {
            config.pRuntime->turnBasedCombatRuntime().storeMemberTurnRecovery(combatantIndex, attack.recoverySeconds);
        }
        else
        {
            party.applyRecoveryToMember(combatantIndex, attack.recoverySeconds);
            party.switchToNextReadyMember();
        }
    }
    else if (!turnBased && action.kind == Mm9HirelingActionKind::None)
    {
        // Nothing in reach: MM9 passes the hireling over (9.1).
        party.switchToNextReadyMember();
    }

    GameplayCombatController::handlePartyAttackPresentation(
        config.pRuntime,
        GameplayCombatController::PartyAttackPresentation{
            .memberIndex = combatantIndex,
            .attackerName = pHireling->displayName(),
            .targetName = target ? (!config.directTargetName.empty() ? config.directTargetName : target->displayName)
                                 : std::string(),
            .attack = attack,
            .appliedDamage = appliedMeleeDamage,
            .actionPerformed = actionPerformed && attack.mode != CharacterAttackMode::Wand,
            .attacked = attacked,
            .hadMeleeTarget = targetInMeleeRange,
            .killed = killed,
            .targetStrongEnemy = target.has_value() && target->maxHp >= 100,
        });

    if (config.pWorldRuntime != nullptr)
    {
        config.pWorldRuntime->recordPartyAttackWorldResult(result.targetActorIndex, attacked, actionPerformed,
            attack.mode == CharacterAttackMode::Melee && targetInMeleeRange && actionPerformed && !attacked);
    }

    result.actionPerformed = actionPerformed;
    result.attacked = attacked;
    result.killed = killed;
    result.attack = attack;
    return result;
}

// What an Attack made now meets and what its battle orders read there, as executeActiveCombatantAttack picks it: the
// usable actor under the crosshair, else the nearest hostile the fallback finds (a standing destructible under the
// crosshair wins over a fallback out of blow reach), and a world target a blow damages.
struct AttackOrderFacts
{
    // A standing destructible BModel or face, or a destructible decoration (an entity), under the crosshair.
    bool bModelTargetHit = false;
    bool entityTargetHit = false;
    std::optional<GameplayActionController::PartyAttackActorFacts> target;
    float targetDistance = 0.0f;
    bool targetInMeleeRange = false;
    bool worldTargetInMeleeRange = false;
    CharacterAttackProfile attackProfile = {};
    bool eyeUnderWater = false;
    BattleOrderSituation situation = {};
};

AttackOrderFacts attackOrderFacts(
    const GameplayActionController::PartyAttackConfig &config,
    const Party &party,
    size_t memberIndex,
    const Character &member)
{
    AttackOrderFacts facts;
    facts.bModelTargetHit = config.pWorldRuntime != nullptr
        && config.directTargetBModelIndex.has_value()
        && config.pWorldRuntime->isPartyAttackMeleeBModelTarget(*config.directTargetBModelIndex);
    facts.entityTargetHit = config.pWorldRuntime != nullptr
        && config.directTargetEntityIndex.has_value()
        && config.pWorldRuntime->isPartyAttackMeleeEntityTarget(*config.directTargetEntityIndex);
    facts.target = resolveUsableActorTarget(config, config.directTargetActorIndex, !config.talentBlow);

    if (!facts.target)
    {
        facts.target = chooseFallbackRangedTarget(config);

        // A standing destructible under the crosshair wins over a fallback hostile out of blow reach: the shot flies
        // at the crosshair (docs/INDOOR_DESTRUCTIBLES.md "Aiming").
        if (facts.target
            && GameplayActionController::crosshairDestructibleOverridesFallback(
                facts.bModelTargetHit || facts.entityTargetHit,
                actorDistanceFromParty(*facts.target, config.partyPosition),
                config.pWorldRuntime != nullptr
                    && !config.pWorldRuntime->actorWardSourceNames(facts.target->actorIndex).empty()))
        {
            facts.target.reset();
        }
    }

    facts.targetDistance = facts.target ? actorDistanceFromParty(*facts.target, config.partyPosition) : 0.0f;
    facts.targetInMeleeRange = facts.target.has_value() && facts.targetDistance <= CharacterMeleeAttackDistance;
    facts.worldTargetInMeleeRange = (facts.bModelTargetHit || facts.entityTargetHit)
        && config.directWorldTargetDistance <= CharacterMeleeAttackDistance;
    const CharacterAttackTuning attackTuning = config.pRuntime != nullptr
        ? characterAttackTuningFromSettings(config.pRuntime->settingsSnapshot())
        : CharacterAttackTuning{};
    facts.attackProfile =
        GameMechanics::buildCharacterAttackProfile(member, config.pItemTable, config.pSpellTable, attackTuning);
    facts.eyeUnderWater =
        config.pWorldRuntime != nullptr && config.pWorldRuntime->partyBreathFraction().has_value();
    facts.situation = battleOrderSituation(party, memberIndex,
        facts.target ? std::optional<float>(facts.targetDistance) : std::nullopt, config.pWorldRuntime);

    // "An ally below X %" counts the other players' characters within reach as well (a co-op session).
    if (config.pSpellService != nullptr)
    {
        facts.situation.lowestAllyHealthShare =
            std::min(facts.situation.lowestAllyHealthShare, config.pSpellService->coopLowestOtherHealthShare());
    }

    return facts;
}

// The battle orders (game/party/BattleOrders.h) are tried top to bottom: the index of the first from `first` on whose
// conditions hold and that can be done now, or none (the fallback). A blow needs a target in reach, a shot a ranged
// weapon, a talent order config.useTalentOrder (whether the talent acts is the caller's), a spell to be castable
// (whether it finds a target is the cast's).
std::optional<size_t> nextBattleOrder(
    const GameplayActionController::PartyAttackConfig &config,
    size_t memberIndex,
    const Character &member,
    const AttackOrderFacts &facts,
    size_t first)
{
    for (size_t index = first; index < member.battleOrders.size(); ++index)
    {
        const BattleOrder &order = member.battleOrders[index];

        if (!order.enabled)
        {
            continue;
        }

        bool applies = false;

        switch (order.kind)
        {
        case BattleOrderKind::Melee:
            applies = (facts.targetInMeleeRange || facts.worldTargetInMeleeRange)
                && battleOrderConditionsHold(order, facts.situation);
            break;
        case BattleOrderKind::Shoot:
            applies = shootingAttackMode(facts.attackProfile, facts.eyeUnderWater).has_value()
                && battleOrderConditionsHold(order, facts.situation);
            break;
        case BattleOrderKind::Talent:
            applies = config.useTalentOrder && battleOrderConditionsHold(order, facts.situation);
            break;
        case BattleOrderKind::Spell:
            applies = castableOrderSpell(config, memberIndex, member, order, facts.situation, facts.target);
            break;
        case BattleOrderKind::Potion:
            break;
        }

        if (applies)
        {
            return index;
        }
    }

    return std::nullopt;
}
} // namespace

std::optional<std::string> GameplayActionController::attackOrderSpell(
    const PartyAttackConfig &config, std::optional<size_t> &targetActorIndex)
{
    const Party *pParty = config.pParty;
    const Character *pMember = pParty != nullptr && pParty->activeHireling() == nullptr ? pParty->activeMember()
                                                                                         : nullptr;

    if (pMember == nullptr)
    {
        return std::nullopt;
    }

    const size_t memberIndex = pParty->activeMemberIndex();
    const AttackOrderFacts facts = attackOrderFacts(config, *pParty, memberIndex, *pMember);
    targetActorIndex = facts.target ? std::optional<size_t>(facts.target->actorIndex) : std::nullopt;

    for (std::optional<size_t> index = nextBattleOrder(config, memberIndex, *pMember, facts, 0); index;
         index = nextBattleOrder(config, memberIndex, *pMember, facts, *index + 1))
    {
        const BattleOrder &order = pMember->battleOrders[*index];

        // A talent the caller says is ready acts; one that is not passes to the next order, as at the release.
        if (order.kind == BattleOrderKind::Talent)
        {
            if (config.useTalentOrder(order.talentId))
            {
                return std::nullopt;
            }

            continue;
        }

        return order.kind == BattleOrderKind::Spell ? std::optional<std::string>(order.spellName) : std::nullopt;
    }

    return std::nullopt;
}

namespace
{
// The actor a party attack made now strikes, as attackOrderFacts picks it: the usable actor under the crosshair, else
// the nearest hostile the fallback finds.
std::optional<GameplayActionController::PartyAttackActorFacts> partyAttackActorTargetFacts(
    IGameplayWorldRuntime &world, const GameplayPartyAttackFrameInput &input, std::optional<size_t> directActorIndex)
{
    GameplayActionController::PartyAttackConfig config;
    config.pWorldRuntime = &world;
    config.fallbackQuery = input.fallbackQuery;
    config.partyPosition = {input.partyPosition.x, input.partyPosition.y, input.partyPosition.z};
    std::optional<GameplayActionController::PartyAttackActorFacts> target =
        resolveUsableActorTarget(config, directActorIndex);
    if (!target)
    {
        target = chooseFallbackRangedTarget(config);
    }
    return target;
}
} // namespace

bool GameplayActionController::partyAttackTargetInMeleeReach(IGameplayWorldRuntime &world,
    const GameplayPartyAttackFrameInput &input, std::optional<size_t> directActorIndex)
{
    const std::optional<PartyAttackActorFacts> target = partyAttackActorTargetFacts(world, input, directActorIndex);
    const WorldPoint party = {input.partyPosition.x, input.partyPosition.y, input.partyPosition.z};
    return target && actorDistanceFromParty(*target, party) <= CharacterMeleeAttackDistance;
}

void GameplayActionController::updateCooldowns(GameplayScreenState &screenState, float deltaSeconds)
{
    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    GameplayScreenState::AttackActionState &attackActionState = screenState.attackActionState();
    GameplayScreenState::QuickSpellState &quickSpellState = screenState.quickSpellState();

    attackActionState.inspectRepeatCooldownSeconds =
        std::max(0.0f, attackActionState.inspectRepeatCooldownSeconds - deltaSeconds);
    quickSpellState.castRepeatCooldownSeconds =
        std::max(0.0f, quickSpellState.castRepeatCooldownSeconds - deltaSeconds);
    GameplayScreenState::UpkeepActionState &upkeepActionState = screenState.upkeepActionState();
    upkeepActionState.repeatCooldownSeconds = std::max(0.0f, upkeepActionState.repeatCooldownSeconds - deltaSeconds);
}

GameplayActionController::UpkeepActionDecision GameplayActionController::updateUpkeepAction(
    GameplayScreenState::UpkeepActionState &upkeepActionState,
    bool upkeepPressed,
    bool turnBased)
{
    if (!upkeepPressed)
    {
        upkeepActionState = {};
        return {};
    }

    const bool pressedThisFrame = !upkeepActionState.latch;

    if (!pressedThisFrame && (turnBased || upkeepActionState.repeatCooldownSeconds > 0.0f))
    {
        return {};
    }

    upkeepActionState.latch = true;
    upkeepActionState.repeatCooldownSeconds =
        pressedThisFrame ? HeldActionFirstRepeatDelaySeconds : HeldActionRepeatDebounceSeconds;
    return UpkeepActionDecision{
        .shouldAttemptUpkeep = true,
        .pressedThisFrame = pressedThisFrame,
    };
}

GameplayActionController::QuickCastActionDecision GameplayActionController::updateQuickCastAction(
    GameplayScreenState::QuickSpellState &quickSpellState,
    const QuickCastActionConfig &config)
{
    if (!config.canRunAction)
    {
        resetQuickCastRepeatState(quickSpellState);
        return {};
    }

    bool readyMemberTransitionWhileHeld = false;

    if (config.quickCastPressed)
    {
        readyMemberTransitionWhileHeld =
            !quickSpellState.readyMemberAvailableWhileHeld && config.hasReadyMember;
        quickSpellState.readyMemberAvailableWhileHeld = config.hasReadyMember;
    }
    else
    {
        quickSpellState.readyMemberAvailableWhileHeld = false;
    }

    const bool pressedThisFrame = config.quickCastPressed && !quickSpellState.castLatch;
    // Turn-based mode repeats a held key only on its interval, as the original's key repeat: never at once when a
    // member becomes ready, and never before the first-repeat pause, so a tap acts for one member (OY-354).
    const bool repeatReady =
        config.quickCastPressed
        && quickSpellState.castLatch
        && (quickSpellState.castRepeatCooldownSeconds <= 0.0f
            || (!config.turnBased && (quickSpellState.castRepeating || config.fastRepeat)
                && readyMemberTransitionWhileHeld));

    // A quick member between the repeats: it acts, and the repeat the others keep stays where it is.
    if (!pressedThisFrame && !repeatReady && config.quickRecoveryMember && !config.turnBased
        && config.quickCastPressed && quickSpellState.castLatch && (quickSpellState.castRepeating || config.fastRepeat))
    {
        quickSpellState.attackFallbackRequested = false;
        return QuickCastActionDecision{
            .shouldBeginQuickCast = true,
            .quickRecoveryMember = config.quickRecoveryMember,
        };
    }

    if (pressedThisFrame || repeatReady)
    {
        quickSpellState.attackFallbackRequested = false;
        quickSpellState.castLatch = true;
        quickSpellState.castRepeating = repeatReady;
        quickSpellState.castRepeatCooldownSeconds = repeatReady || (config.fastRepeat && !config.turnBased)
            ? HeldActionRepeatDebounceSeconds
            : HeldActionFirstRepeatDelaySeconds;
        return QuickCastActionDecision{
            .shouldBeginQuickCast = true,
        };
    }

    if (!config.quickCastPressed)
    {
        resetQuickCastRepeatState(quickSpellState);
    }

    return {};
}

void GameplayActionController::applyQuickCastActionResult(
    GameplayScreenState::QuickSpellState &quickSpellState,
    QuickCastActionResult result)
{
    quickSpellState.attackFallbackRequested = result == QuickCastActionResult::AttackFallback;
}

GameplayActionController::AttackActionDecision GameplayActionController::updateAttackAction(
    GameplayScreenState::AttackActionState &attackActionState,
    GameplayScreenState::QuickSpellState &quickSpellState,
    const AttackActionConfig &config)
{
    if (attackActionState.blocksAttackInput(config.attackPressed))
    {
        quickSpellState.attackFallbackRequested = false;
        return {};
    }

    const bool attackTriggeredByQuickCastFallback = quickSpellState.attackFallbackRequested;
    bool readyMemberTransitionWhileHeld = false;

    if (config.attackPressed)
    {
        readyMemberTransitionWhileHeld =
            !attackActionState.readyMemberAvailableWhileHeld && config.hasReadyMember;
        attackActionState.readyMemberAvailableWhileHeld = config.hasReadyMember;
    }
    else
    {
        attackActionState.readyMemberAvailableWhileHeld = false;
    }

    const bool pressedThisFrame =
        (config.attackPressed || attackTriggeredByQuickCastFallback) && !attackActionState.inspectLatch;
    // Turn-based mode repeats a held key only on its interval, as updateQuickCastAction.
    const bool repeatReady =
        (config.attackPressed || attackTriggeredByQuickCastFallback)
        && attackActionState.inspectLatch
        && (attackActionState.inspectRepeatCooldownSeconds <= 0.0f
            || (!config.turnBased && (attackActionState.inspectRepeating || config.fastRepeat)
                && readyMemberTransitionWhileHeld));

    quickSpellState.attackFallbackRequested = false;

    // A quick member between the repeats: it acts, and the repeat the others keep stays where it is.
    if (!pressedThisFrame && !repeatReady && config.quickRecoveryMember && !config.turnBased && config.attackPressed
        && attackActionState.inspectLatch && (attackActionState.inspectRepeating || config.fastRepeat))
    {
        return AttackActionDecision{
            .shouldAttemptAttack = true,
            .pressedThisFrame = false,
            .quickRecoveryMember = config.quickRecoveryMember,
        };
    }

    if (pressedThisFrame || repeatReady)
    {
        attackActionState.inspectLatch = true;
        attackActionState.inspectRepeating = repeatReady;
        attackActionState.inspectRepeatCooldownSeconds =
            attackActionState.inspectRepeating || (config.fastRepeat && !config.turnBased)
            ? HeldActionRepeatDebounceSeconds
            : HeldActionFirstRepeatDelaySeconds;

        return AttackActionDecision{
            .shouldAttemptAttack = true,
            .pressedThisFrame = pressedThisFrame,
        };
    }

    if (!config.attackPressed)
    {
        attackActionState.clear();
    }

    return {};
}

bool GameplayActionController::crosshairDestructibleOverridesFallback(
    bool crosshairOnStandingDestructible,
    float fallbackDistance,
    bool fallbackWarded)
{
    return crosshairOnStandingDestructible && (fallbackWarded || fallbackDistance > CharacterMeleeAttackDistance);
}

// One press for the active combatant: a hireling's attack, or a member's battle orders and weapon.
GameplayActionController::PartyAttackExecutionResult GameplayActionController::executeActiveCombatantAttack(
    const PartyAttackConfig &config)
{
    PartyAttackExecutionResult result = {};

    if (config.pParty == nullptr)
    {
        return result;
    }

    Party &party = *config.pParty;

    // An MM9 hireling's turn in the rotation (Party::activeCombatantIndex).
    {
        const Character *pActing = party.combatant(party.activeCombatantIndex());

        if (party.activeHireling() != nullptr
            && (pActing == nullptr || !GameMechanics::canTakeGameplayAction(*pActing)))
        {
            party.switchToNextReadyMember();
        }

        if (party.activeHireling() != nullptr)
        {
            return executeHirelingAttack(config, party.activeCombatantIndex());
        }
    }

    Character *pAttacker = party.activeMember();

    // A Whirlwind spin strikes for its spinning member whatever the recovery (a solo run's one character).
    if (config.whirlwindSpin)
    {
        if (pAttacker == nullptr || !GameMechanics::canAct(*pAttacker))
        {
            return result;
        }
    }
    else if ((pAttacker == nullptr || !GameMechanics::canTakeGameplayAction(*pAttacker))
        && party.switchToNextReadyMember())
    {
        if (party.activeHireling() != nullptr)
        {
            return executeHirelingAttack(config, party.activeCombatantIndex());
        }

        pAttacker = party.activeMember();
    }

    if (pAttacker == nullptr
        || !(config.whirlwindSpin ? GameMechanics::canAct(*pAttacker) : GameMechanics::canTakeGameplayAction(*pAttacker)))
    {
        return result;
    }

    const size_t actingMemberIndex = party.activeMemberIndex();
    result.actingMemberIndex = actingMemberIndex;

    const AttackOrderFacts facts = attackOrderFacts(config, party, actingMemberIndex, *pAttacker);
    const bool bModelTargetHit = facts.bModelTargetHit;
    const std::optional<PartyAttackActorFacts> &target = facts.target;
    if (target && config.pWorldRuntime && !config.whirlwindSpin)
    {
        assistPetTarget(party, *config.pWorldRuntime, target->actorIndex);
    }
    const float targetDistance = facts.targetDistance;
    const bool targetInMeleeRange = facts.targetInMeleeRange;
    const bool worldTargetInMeleeRange = facts.worldTargetInMeleeRange;
    const CharacterAttackProfile &attackProfile = facts.attackProfile;
    const bool eyeUnderWater = facts.eyeUnderWater;
    result.targetActorIndex = target ? std::optional<size_t>(target->actorIndex) : std::nullopt;
    const CharacterAttackTuning attackTuning = config.pRuntime != nullptr
        ? characterAttackTuningFromSettings(config.pRuntime->settingsSnapshot())
        : CharacterAttackTuning{};
    // The battle orders (game/party/BattleOrders.h): the first that holds and can be done now; a talent that does not
    // act and a spell without a target pass to the next order. A talent's own blow skips them.
    std::optional<CharacterAttackMode> orderedMode;

    const bool talentBlow = config.talentBlow;

    for (std::optional<size_t> orderIndex =
             talentBlow ? std::nullopt : nextBattleOrder(config, actingMemberIndex, *pAttacker, facts, 0);
         orderIndex; orderIndex = nextBattleOrder(config, actingMemberIndex, *pAttacker, facts, *orderIndex + 1))
    {
        const BattleOrder &order = pAttacker->battleOrders[*orderIndex];

        if (order.kind == BattleOrderKind::Melee)
        {
            orderedMode = CharacterAttackMode::Melee;
            break;
        }

        if (order.kind == BattleOrderKind::Shoot)
        {
            orderedMode = shootingAttackMode(attackProfile, eyeUnderWater);
            break;
        }

        if (order.kind == BattleOrderKind::Talent)
        {
            if (config.useTalentOrder(order.talentId))
            {
                result.attempted = true;
                result.talentUsed = true;
                clearInvisibility(party);
                return result;
            }

            continue;
        }

        GameplaySpellActionController::TargetQueries targetQueries = config.targetQueries;
        targetQueries.preferredActorIndex = target ? std::optional<size_t>(target->actorIndex)
                                                   : config.directTargetActorIndex;
        const GameplaySpellActionController::AttackCastResult cast = GameplaySpellActionController::tryBeginAttackCast(
            *config.pRuntime,
            *config.pSpellService,
            actingMemberIndex,
            order.spellName,
            targetQueries);

        if (cast.disposition == GameplaySpellActionController::AttackCastDisposition::NoTarget)
        {
            continue;
        }

        result.attempted = true;
        clearInvisibility(party);

        if (cast.disposition == GameplaySpellActionController::AttackCastDisposition::CastStarted
            && !cast.followupUiActive
            && !config.pRuntime->turnBasedCombatRuntime().active())
        {
            party.switchToNextReadyMember();
        }

        return result;
    }

    // The Marksman shoots point-blank unless wielding a quest weapon. An explicit shot still takes priority.
    const bool classPrefersBow = ClassWeapons::prefersBow(*pAttacker, config.pItemTable);

    if (config.talentShot)
    {
        orderedMode = shootingAttackMode(attackProfile, eyeUnderWater);
    }
    else if (config.preferBow || (classPrefersBow && (!orderedMode || *orderedMode == CharacterAttackMode::Melee)))
    {
        if (const std::optional<CharacterAttackMode> shot = GameMechanics::soloBowShotMode(attackProfile, eyeUnderWater))
        {
            orderedMode = shot;
        }
        else if (config.preferBow)
        {
            orderedMode = std::nullopt;
        }
    }

    if (!orderedMode && pAttacker->battleOrderFallback == BattleOrderFallback::Hold && !talentBlow)
    {
        result.held = true;
        return result;
    }

    result.attempted = true;
    clearInvisibility(party);
    // A destructible under the crosshair in blow reach takes a blow, as a hostile there would.
    CharacterAttackMode attackMode = orderedMode.value_or(
        choosePartyAttackMode(attackProfile, targetInMeleeRange || worldTargetInMeleeRange, eyeUnderWater));
    if (config.preferMelee && !config.talentShot && !classPrefersBow && attackMode == CharacterAttackMode::Bow)
    {
        attackMode = CharacterAttackMode::Melee;
    }
    std::mt19937 rng = buildPartyAttackRng(config, actingMemberIndex, result.targetActorIndex);
    CharacterAttackResult attack = {};

    if (attackMode == CharacterAttackMode::Melee && target && targetInMeleeRange)
    {
        if (config.sweepAround)
        {
            config.sweepAround(target->actorIndex);
        }
        attack = GameMechanics::resolveCharacterAttackAgainstArmorClass(
            *pAttacker,
            config.pItemTable,
            config.pSpellTable,
            target->effectiveArmorClass,
            targetDistance,
            rng,
            attackTuning);
    }
    else if (attackMode == CharacterAttackMode::Melee && worldTargetInMeleeRange)
    {
        attack = buildWorldObjectMeleeAttack(
            attackProfile,
            config.directWorldTargetDistance,
            rng);
    }
    else if (attackMode == CharacterAttackMode::Melee)
    {
        attack = buildUntargetedMeleeAttack(attackProfile);
    }
    else
    {
        attack = buildRangedReleaseAttack(attackMode, attackProfile, rng);
        GameMechanics::applyExplosiveArrows(*pAttacker, attack);
    }

    CharacterAttackOnMonster attackContext = {};
    attackContext.pCharacter = pAttacker;
    attackContext.pItemTable = config.pItemTable;
    attackContext.pSpecialItemEnchantTable = config.pSpecialItemEnchantTable;
    attackContext.minimumDamage =
        attack.mode == CharacterAttackMode::Melee ? attackProfile.meleeMinDamage : attackProfile.rangedMinDamage;
    attackContext.maximumDamage =
        attack.mode == CharacterAttackMode::Melee ? attackProfile.meleeMaxDamage : attackProfile.rangedMaxDamage;
    // A blow reads the target in reach; a missile the actor it is aimed at (rules crit against its level).
    attackContext.pTargetFacts = target && (attack.mode != CharacterAttackMode::Melee || targetInMeleeRange)
        ? &target->rulesetFacts
        : nullptr;
    attackContext.targetCurrentHp = attackContext.pTargetFacts != nullptr ? target->currentHp : 0;

    if (target && config.pMonsterTable != nullptr)
    {
        if (const MonsterTable::MonsterStatsEntry *pStats = config.pMonsterTable->findStatsById(target->monsterId))
        {
            attackContext.targetKindFlags = pStats->kindFlags;
            attackContext.targetLevel = target->rulesetFacts.level > 0 ? target->rulesetFacts.level : pStats->level;
            attackContext.targetEarthResistance = pStats->earthResistance;
        }
    }

    if (attackContext.pTargetFacts != nullptr && config.pWorldRuntime != nullptr)
    {
        attackContext.targetKey = mapActorKey(config.pWorldRuntime->mapName(), target->actorIndex);
        // A game minute is two real seconds.
        attackContext.nowSeconds = double(config.pWorldRuntime->gameMinutes()) * 2.0;

        attackContext.targetHostile = target->hostileToParty;

        GameplayActorInspectState targetState = {};
        attackContext.targetParalyzed = attack.paralyzeTarget
            && config.pWorldRuntime->actorInspectState(target->actorIndex, 0, targetState)
            && targetState.paralyzeRemainingSeconds > 0.0f;

        // The crowd around a blow's target (MAW's Assassination thins its bonus by it, MCC:414-421).
        if (attack.mode == CharacterAttackMode::Melee)
        {
            for (const size_t nearIndex : config.pWorldRuntime->collectMapActorIndicesWithinRadius(target->position.x,
                     target->position.y, target->position.z, 384.0f, false, target->position.x, target->position.y,
                     target->position.z))
            {
                GameplayRuntimeActorState nearActor = {};
                attackContext.monstersNearTarget +=
                    config.pWorldRuntime->actorRuntimeState(nearIndex, nearActor) && !nearActor.isDead ? 1 : 0;
            }
        }
    }
    attackContext.partyCount = config.pParty != nullptr ? int(std::max<size_t>(1, config.pParty->members().size())) : 1;
    attackContext.pRng = &rng;
    attackContext.extraBlow = config.talentExtraBlow;

    // The rules' damage and crit, a talent's share and Weak's halving of a missile: once for the attack, and again for
    // each further arrow of a shot that looses several (a Master bow's second), which rolls its own.
    const auto finishAttack = [&](CharacterAttackResult &shot)
    {
        gameRulesFor(config.pParty).combat.resolveCharacterAttack(shot, attackContext);

        // A class bar's built-in bonuses (ClassResources.h, the Barbarian's rage): harder blows for the points held,
        // and a quicker recovery from a threshold, under every ruleset.
        ClassResources::applyBuiltInBonuses(*pAttacker, shot);

        if (config.talentShare != 1.0f && shot.damage > 0)
        {
            const auto scaled = [&config](int value)
            {
                return std::max(1, int(std::lround(value * config.talentShare)));
            };
            shot.damage = scaled(shot.damage);
            shot.minimumDamage = scaled(shot.minimumDamage);
            shot.maximumDamage = scaled(shot.maximumDamage);
            shot.infusionDamage = int(std::lround(shot.infusionDamage * config.talentShare));
        }

        if (shot.canAttack && shot.mode != CharacterAttackMode::Melee
            && pAttacker->conditions.test(static_cast<size_t>(CharacterCondition::Weak))
            && gameRulesFor(config.pParty).combat.callerHalvesWeakMissile(shot.mode))
        {
            shot.damage /= 2;
            shot.minimumDamage /= 2;
            shot.maximumDamage /= 2;
            shot.infusionDamage /= 2;
        }
    };
    finishAttack(attack);

    // The solo bow talents take the class's own blaster for its bow (the Marksman's).
    const bool shotAsBow = ClassWeapons::shootsAsBow(*pAttacker, attack.mode, config.pItemTable);
    // Multishot's fan: as many headings as its arrows, each shot as the bow shoots (a Master bow's two arrows).
    uint8_t arrowsPerHeading = 1;
    if (config.talentFanArrows > 1 && shotAsBow)
    {
        arrowsPerHeading = std::max<uint8_t>(1, attack.projectileCount);
        attack.projectileCount = config.talentFanArrows;
        attack.projectileSpreadArcRadians = config.talentFanArcRadians;
    }

    result.attack = attack;

    bool actionPerformed = false;
    bool attacked = false;
    bool killed = false;
    std::optional<int> appliedMeleeDamage;
    const bool hadMeleeTarget = target.has_value() && targetInMeleeRange;
    // A hit the target fully resists plays out as a miss, as in the original game.
    bool hitWithoutDamage = false;

    if (attack.mode == CharacterAttackMode::Melee)
    {
        actionPerformed = attack.canAttack;

        if (target
            && targetInMeleeRange
            && attack.hit
            && config.pWorldRuntime != nullptr)
        {
            int elementalDamage = 0;
            int appliedDamage = resolveMeleeAppliedDamage(config, *pAttacker, *target, attack, rng, elementalDamage);
            const uint32_t weapon = pAttacker->equipment.mainHand != 0
                ? pAttacker->equipment.mainHand : pAttacker->equipment.offHand;
            hitWithoutDamage = !GameplayCombatController::partyHitLands(appliedDamage, attack.stunTarget);
            const int beforeHp = target->currentHp;
            const std::optional<MeleeContact> contact = resolveMeleeContact(config, *target);

            if (attack.shieldOverload && !hitWithoutDamage)
            {
                tryOverloadActorShield(config, target->actorIndex, rng);
            }

            // A world enchantment's overload (Hesper's Overloading): its own chance, the rules' cut.
            if (attack.shieldOverloadChance > 0.0f && !hitWithoutDamage)
            {
                tryOverloadActorShield(config, target->actorIndex, rng, attack.shieldOverloadChance);
            }

            attacked = !hitWithoutDamage
                && config.pWorldRuntime->applyPartyAttackMeleeDamage(
                    target->actorIndex,
                    appliedDamage,
                    toRuntimeWorldPoint(config.partyPosition),
                    attack.shieldTier,
                    attack.shieldModifiers,
                    attack.criticalDamage,
                    !config.talentNoHitReaction,
                    weapon,
                    {actingMemberIndex, 0,
                        config.pWorldRuntime->observesDamage() ? meleeWeaponId(*pAttacker, config.pItemTable) : 0,
                        attack.damageType, &appliedDamage});
            appliedMeleeDamage = appliedDamage;

            if (attacked)
            {
                config.pWorldRuntime->applyPartyAttackMeleeEffects(
                    target->actorIndex,
                    attack,
                    toRuntimeWorldPoint(config.partyPosition));

                const std::optional<GameplayPartyAttackActorFacts> afterTarget =
                    config.pWorldRuntime->partyAttackActorFacts(target->actorIndex, false);
                killed = beforeHp > 0 && afterTarget && afterTarget->currentHp <= 0;
                PartyHitOnMonster hit;
                hit.memberIndex = actingMemberIndex;
                hit.pTarget = &target->rulesetFacts;
                hit.damage = appliedDamage;
                hit.elementalDamage = std::min(elementalDamage, appliedDamage);
                hit.type = attack.damageType;
                hit.melee = true;
                hit.killed = killed;
                hit.critical = attack.criticalDamage;
                hit.recoverySeconds = attack.recoverySeconds;
                hit.pWorld = config.pWorldRuntime;
                hit.targetActorIndex = target->actorIndex;
                hit.extraBlow = config.talentExtraBlow;
                hit.noRage = config.whirlwindSpin;
                gameRulesFor(config.pParty).combat.applyPartyHitEffects(party, hit);
                // A blow an energy shield took whole cost the monster no HP.
                const bool dealtDamage = killed || (afterTarget && afterTarget->currentHp < beforeHp);
                ClassResources::blowLanded(*pAttacker, party.itemTable(), hit.recoverySeconds, killed,
                    config.talentExtraBlow || config.whirlwindSpin, dealtDamage);

                // A class ability's strikes on the monsters near the target (Cleave, Thunder Rune): the member's own
                // blows only, not a talent's extra one nor a spin's.
                if (!config.talentExtraBlow && !config.whirlwindSpin)
                {
                    strikeClassAbilityFollowUps(config, actingMemberIndex, *pAttacker, *target, attack, rng);

                    if (!killed)
                    {
                        knockBackClassBlow(config, *pAttacker, *target, attack.criticalDamage);
                    }
                }

                // A solo run's ordinary blow that hits takes the talents' cooldown_per_hit off (Multishot), and
                // cooldown_per_crit when it is critical (Power Shot).
                if (!config.talentBlow && config.pRuntime != nullptr && config.pRuntime->soloTalents())
                {
                    shortenTalentCooldowns(soloTalentTable(), *pAttacker, true);

                    if (attack.criticalDamage)
                    {
                        shortenTalentCooldownsOnCritical(soloTalentTable(), *pAttacker);
                    }
                }

                // A kill may shorten the blow's recovery (MAW's Legendary 11), before it is applied below.
                if (killed)
                {
                    attack.recoverySeconds *= gameRulesFor(config.pParty).combat.killRecoveryScale(*pAttacker);
                }

                if (contact)
                {
                    const MeleeHitStrength strength =
                        resolveMeleeHitStrength(*target, attack, appliedDamage, killed);
                    queueMeleeContactParticles(config, *target, *contact, strength);
                    // A burning Thunder Rune shows on the blow as its lightning and is heard over the struck
                    // material as its crack.
                    const ElementalDamageBonuses runeAccents = ClassAbilityLooks::runeAccents(*pAttacker, attack);
                    const std::optional<MeleeContactEffectPlacement> blow = placeMeleeBlow(
                        config, *pAttacker, actingMemberIndex, *target, *contact, strength, false, runeAccents);

                    if (runeAccents.air > 0)
                    {
                        playClassLookSound(config, ClassAbilityLooks::ThunderRuneHitSoundId, contact->point.x,
                            contact->point.y, contact->point.z);
                    }

                    if (blow)
                    {
                        queueMeleeBlowEffects(config, *blow);

                        if (killed || attack.criticalDamage)
                        {
                            kickCameraAlongMeleeBlow(config, *blow);
                        }
                    }

                    presentMeleeHitFeedback(config, *target, *contact, strength);
                }

                if (pAttacker->vampiricHealFraction > 0.0f && appliedDamage > 0)
                {
                    party.healMember(
                        actingMemberIndex,
                        std::max(1, static_cast<int>(std::round(
                            static_cast<float>(appliedDamage) * pAttacker->vampiricHealFraction))));
                }

                // Hesper's Siphoner: its share of the blow's damage back as HP and SP over 2 s.
                if (pAttacker->implantSiphonPercent > 0.0f && appliedDamage > 0)
                {
                    party.addImplantSiphon(actingMemberIndex, appliedDamage);
                }

                if (config.pWorldRuntime != nullptr)
                {
                    config.pWorldRuntime->refreshWorldHover(config.worldInspectionRefreshRequest);
                }
            }
        }
        else if (worldTargetInMeleeRange
            && attack.hit
            && attack.damage > 0
            && config.pWorldRuntime != nullptr)
        {
            appliedMeleeDamage = attack.damage;
            attacked = bModelTargetHit
                ? config.pWorldRuntime->applyPartyAttackMeleeBModelDamage(
                    *config.directTargetBModelIndex,
                    attack.damage)
                : config.pWorldRuntime->applyPartyAttackMeleeEntityDamage(
                    *config.directTargetEntityIndex,
                    attack.damage);
        }

        // A miss shows the blow passing the target; the swing sound already plays.
        if (target && targetInMeleeRange && attack.canAttack && (!attack.hit || hitWithoutDamage))
        {
            const std::optional<MeleeContact> contact = resolveMeleeContact(config, *target);
            const std::optional<MeleeContactEffectPlacement> blow = contact
                ? placeMeleeBlow(config, *pAttacker, actingMemberIndex, *target, *contact, MeleeHitStrength::Normal, true)
                : std::nullopt;

            if (blow)
            {
                queueMeleeBlowEffects(config, *blow);
            }
        }
    }
    else if (attack.canAttack)
    {
        WorldPoint rangedTarget = config.defaultRangedTarget;

        if (target)
        {
            rangedTarget = actorRangedTargetPoint(*target);
        }
        else if (config.hasRayRangedTarget)
        {
            rangedTarget = config.rayRangedTarget;
        }

        WorldPoint rangedSource = offsetPartyProjectileSourceForMember(
            config,
            rangedTarget,
            actingMemberIndex,
            party.members().size());

        const auto muzzle = attack.mode == CharacterAttackMode::Blaster && config.pRuntime != nullptr
                && config.pWorldRuntime != nullptr && config.pRuntime->soloHud()
            ? config.pRuntime->fxService().blasterSource(*config.pWorldRuntime) : std::nullopt;
        if (muzzle)
        {
            rangedSource = {muzzle->x, muzzle->y, muzzle->z};
        }

        if (attack.mode == CharacterAttackMode::DragonBreath)
        {
            if (attack.spellId > 0 && config.pWorldRuntime != nullptr)
            {
                const WorldPoint source = dragonBreathSourcePoint(rangedSource, config);
                attacked = config.pWorldRuntime->castPartySpellProjectile(
                    GameplayPartySpellProjectileRequest{
                        .casterMemberIndex = static_cast<uint32_t>(actingMemberIndex),
                        .spellId = static_cast<uint32_t>(attack.spellId),
                        .skillLevel = attack.skillLevel,
                        .skillMastery = static_cast<SkillMastery>(attack.skillMastery),
                        .damage = attack.damage,
                        .damageType = GameMechanics::spellCombatDamageType(
                            static_cast<uint32_t>(attack.spellId),
                            config.pSpellTable),
                        .sourceX = source.x,
                        .sourceY = source.y,
                        .sourceZ = source.z,
                        .targetX = rangedTarget.x,
                        .targetY = rangedTarget.y,
                        .targetZ = rangedTarget.z,
                        .effectSoundIdOverride = static_cast<uint32_t>(SoundId::DragonBreath),
                        .impactSoundIdOverride = static_cast<uint32_t>(SoundId::DragonBreathImpact),
                        .turnBasedPendingAction =
                            config.pRuntime != nullptr && config.pRuntime->turnBasedCombatRuntime().active(),
                        .targetActorIndex = result.targetActorIndex,
                        .critical = attack.criticalDamage,
                        .partyBlast = dragonBreathBlastFacts(party, *pAttacker, config.pSpellTable, attack),
                    });

                // A first-person dragon's view kicks up as the breath leaves its mouth.
                if (attacked && config.pRuntime != nullptr && config.pRuntime->firstPersonHero()
                    && config.pRuntime->settingsSnapshot().meleeCameraKick)
                {
                    config.pWorldRuntime->actorHitFeedback().triggerCameraKick(0.0f, 1.0f, BreathCameraKickRadians);
                }
            }
        }
        else if (attack.mode == CharacterAttackMode::Wand)
        {
            if (attack.spellId > 0 && config.pSpellTable != nullptr && config.pWorldRuntime != nullptr)
            {
                PartySpellCastRequest spellRequest = {};
                spellRequest.casterMemberIndex = actingMemberIndex;
                spellRequest.spellId = static_cast<uint32_t>(attack.spellId);
                spellRequest.quickCast = true;
                spellRequest.targetActorIndex = target ? std::optional<size_t>(target->actorIndex) : std::nullopt;
                spellRequest.hasTargetPoint = true;
                spellRequest.targetX = rangedTarget.x;
                spellRequest.targetY = rangedTarget.y;
                spellRequest.targetZ = rangedTarget.z;
                spellRequest.skillLevelOverride = attack.skillLevel;
                spellRequest.skillMasteryOverride = static_cast<SkillMastery>(attack.skillMastery);
                // Wands cast at fixed wand power; the spell mastery gate is for learned spell casting.
                spellRequest.bypassRequiredMastery = true;
                spellRequest.spendMana = false;
                spellRequest.applyRecovery = false;

                const PartySpellCastResult spellResult =
                    PartySpellSystem::castSpell(party, *config.pWorldRuntime, *config.pSpellTable, spellRequest);
                attacked = spellResult.status == PartySpellCastStatus::Succeeded;

                if (attacked)
                {
                    config.pWorldRuntime->applyPendingSpellCastWorldEffects(spellResult);
                    party.consumeEquippedWandCharge(actingMemberIndex);
                }
            }
        }
        else if (config.pWorldRuntime != nullptr)
        {
            uint32_t projectileObjectId = attack.fireArrow && config.fireArrowProjectileObjectId != 0
                ? config.fireArrowProjectileObjectId
                : config.arrowProjectileObjectId;
            const ItemDefinition *pRangedWeapon = config.pItemTable != nullptr
                ? config.pItemTable->get(pAttacker->equipment.bow)
                : nullptr;

            if (pRangedWeapon != nullptr && canonicalSkillName(pRangedWeapon->skillGroup) == "Throwing")
            {
                projectileObjectId = toLowerCopy(pRangedWeapon->unidentifiedName).find("axe") != std::string::npos
                    ? config.throwingAxeProjectileObjectId
                    : config.throwingDaggerProjectileObjectId;
            }

            const std::optional<PartyGunMissile> partyGun = resolvePartyGunMissile(config, *pAttacker, attack);
            uint32_t sourceWeapon = 0;
            if (config.pWorldRuntime->observesDamage())
            {
                sourceWeapon = pAttacker->equipment.bow;
                if (attack.mode == CharacterAttackMode::Blaster && config.pItemTable)
                {
                    const ItemDefinition *pMain = config.pItemTable->get(pAttacker->equipment.mainHand);
                    if (pMain && !pAttacker->equipmentRuntime.mainHand.broken
                        && canonicalSkillName(pMain->skillGroup) == "Blaster")
                    {
                        sourceWeapon = pAttacker->equipment.mainHand;
                    }
                }
            }
            GameplayPartyAttackProjectileRequest projectileRequest = {
                .sourcePartyMemberIndex = actingMemberIndex,
                .sourceWeaponId = sourceWeapon,
                .objectId = partyGun ? uint32_t(partyGun->pMissile->objectId)
                    : attack.mode == CharacterAttackMode::Blaster
                        ? config.blasterProjectileObjectId
                        : projectileObjectId,
                .impactObjectId = partyGun ? uint32_t(partyGun->pMissile->impactObjectId)
                    : attack.explosiveArrow                       ? FireballExplosionObjectId
                    : attack.mode == CharacterAttackMode::Blaster ? config.blasterProjectileObjectId + 1
                                                                  : 0,
                .impactSoundId = partyGun ? partyGun->pMissile->impactSoundId : 0,
                .damage = attack.damage,
                .attackBonus = attack.attackBonus,
                // A Carnage arrow never misses (it explodes).
                .useActorHitChance = !attack.explosiveArrow,
                .damageType = attack.damageType,
                .shieldTier = attack.shieldTier,
                .shieldModifiers = attack.shieldModifiers,
                .weakerOfPhysicalAndFire = attack.fireArrow,
                .infusionDamage = attack.infusionDamage,
                .infusionType = attack.infusionType,
                .explosionRadius = attack.explosiveArrow
                    ? GameplayProjectileService::spellImpactDamageRadius(uint32_t(SpellId::Fireball))
                    : 0.0f,
                .blastMinimumDamage = attack.explosiveArrow ? attack.minimumDamage : 0,
                .blastMaximumDamage = attack.explosiveArrow ? attack.maximumDamage : 0,
                .source = toRuntimeWorldPoint(rangedSource),
                .target = toRuntimeWorldPoint(rangedTarget),
                .turnBasedPendingAction =
                    config.pRuntime != nullptr && config.pRuntime->turnBasedCombatRuntime().active(),
                // A fanned volley spreads on purpose; only a single shot homes.
                .targetActorIndex =
                    attack.projectileSpreadArcRadians > 0.0f ? std::nullopt : result.targetActorIndex,
                .homing = attack.homing,
                .critical = attack.criticalDamage,
                .chainCount = shotAsBow ? config.chainCount : uint8_t(0),
                .chainShare = config.chainShare,
                .chainRadius = config.chainRadius,
                // A solo run's ordinary bow attack: all its arrows share one cooldown_per_hit credit.
                .hitCredit = shotAsBow && !config.talentBlow && config.pRuntime != nullptr
                        && config.pRuntime->soloTalents()
                    ? std::make_shared<bool>(true)
                    : nullptr,
                // Multishot's arrows: a Carnage blast hurts the monsters it reaches without making them flinch.
                .quietBlast = config.talentFanArrows > 1,
            };
            if (attack.projectileSpreadArcRadians > 0.0f)
            {
                // A fanned volley: every projectile flies its own heading and rolls its own damage.
                const float deltaX = rangedTarget.x - rangedSource.x;
                const float deltaY = rangedTarget.y - rangedSource.y;
                const float aimYawRadians = std::atan2(deltaY, deltaX);
                const float fanDistance = std::max(512.0f, std::sqrt(deltaX * deltaX + deltaY * deltaY));
                std::uniform_int_distribution<int> damageDistribution(attack.minimumDamage, attack.maximumDamage);

                for (uint8_t projectileIndex = 0; projectileIndex < attack.projectileCount; ++projectileIndex)
                {
                    const float yawRadians = aimYawRadians + GameMechanics::projectileFanYawOffsetRadians(
                        attack.projectileCount,
                        projectileIndex,
                        attack.projectileSpreadArcRadians);
                    projectileRequest.critical = false;
                    // The volley's arrows leave close together, a few units apart across the aim, each on its own
                    // heading; a Master bow's second arrow flies a few degrees beside the heading's first.
                    for (uint8_t copy = 0; copy < arrowsPerHeading; ++copy)
                    {
                        constexpr float PairOffsetRadians = 3.0f * 3.14159265f / 180.0f;
                        constexpr float SourceSpacing = 4.0f;
                        const float arrowYaw = yawRadians
                            + (arrowsPerHeading > 1 ? (float(copy) - float(arrowsPerHeading - 1) * 0.5f) : 0.0f)
                                * PairOffsetRadians;
                        const float arrows = float(attack.projectileCount) * float(arrowsPerHeading);
                        const float across = muzzle ? 0.0f
                            : (float(projectileIndex * arrowsPerHeading + copy) - (arrows - 1) * 0.5f) * SourceSpacing;
                        projectileRequest.source = toRuntimeWorldPoint(WorldPoint{
                            .x = rangedSource.x + std::sin(aimYawRadians) * across,
                            .y = rangedSource.y - std::cos(aimYawRadians) * across,
                            .z = rangedSource.z,
                        });
                        projectileRequest.target = toRuntimeWorldPoint(WorldPoint{
                            .x = rangedSource.x + std::cos(arrowYaw) * fanDistance,
                            .y = rangedSource.y + std::sin(arrowYaw) * fanDistance,
                            .z = rangedTarget.z,
                        });
                        projectileRequest.damage = damageDistribution(rng);
                        // The infusion keeps its share of the arrow's own roll.
                        projectileRequest.infusionDamage = attack.damage > 0
                            ? int(std::lround(double(attack.infusionDamage) * projectileRequest.damage / attack.damage))
                            : 0;
                        attacked = config.pWorldRuntime->spawnPartyAttackProjectile(projectileRequest) || attacked;
                    }
                }
            }
            else
            {
                attacked = config.pWorldRuntime->spawnPartyAttackProjectile(projectileRequest);

                for (uint8_t projectileIndex = 1; projectileIndex < attack.projectileCount; ++projectileIndex)
                {
                    const WorldPoint secondSource = offsetPartyProjectileSourceForMember(
                        config,
                        rangedTarget,
                        actingMemberIndex + projectileIndex,
                        party.members().size() + attack.projectileCount - 1);
                    projectileRequest.source = toRuntimeWorldPoint(muzzle ? rangedSource : secondSource);
                    // Each further arrow rolls its own damage and crit, as a fanned volley's arrows do.
                    CharacterAttackResult arrow = buildRangedReleaseAttack(attack.mode, attackProfile, rng);
                    GameMechanics::applyExplosiveArrows(*pAttacker, arrow);
                    finishAttack(arrow);
                    projectileRequest.damage = arrow.damage;
                    projectileRequest.critical = arrow.criticalDamage;
                    projectileRequest.infusionDamage = arrow.infusionDamage;
                    projectileRequest.infusionType = arrow.infusionType;
                    attacked = config.pWorldRuntime->spawnPartyAttackProjectile(projectileRequest) || attacked;
                }
            }
        }

        actionPerformed = attacked;
    }

    if (actionPerformed)
    {
        const EquipmentSlot weaponSlot = attack.mode == CharacterAttackMode::Melee
            ? EquipmentSlot::MainHand
            : EquipmentSlot::Bow;
        EquippedItemRuntimeState *pWeaponRuntime = party.equippedItemRuntimeMutable(actingMemberIndex, weaponSlot);
        bool equippedStateChanged = false;

        if (pWeaponRuntime != nullptr
            && !pWeaponRuntime->broken
            && pAttacker->equippedItemEffectFlags.contains("BreakAfterFirstAttack"))
        {
            pWeaponRuntime->broken = true;
            equippedStateChanged = true;
        }

        if (pWeaponRuntime != nullptr
            && !pWeaponRuntime->broken
            && pAttacker->equippedItemEffectFlags.contains("BreakChance2SelfDamage")
            && std::uniform_int_distribution<int>(0, 99)(rng) < 2)
        {
            pWeaponRuntime->broken = true;
            party.applyDamageToMember(
                actingMemberIndex,
                std::max(1, pAttacker->maxHealth / 10),
                Engine::tr("The weapon backfires"));
            equippedStateChanged = true;
        }

        if (attack.hit
            && !attack.stunTarget
            && pAttacker->equippedItemEffectFlags.contains("SelfKnockoutOnFailedStun70")
            && std::uniform_int_distribution<int>(0, 99)(rng) < 70)
        {
            party.applyMemberCondition(actingMemberIndex, CharacterCondition::Unconscious);
        }

        if (equippedStateChanged)
        {
            party.refreshDerivedState();
        }

        // A spin's blow sounds only where it lands: each monster struck is heard (the spin's whoosh is the swing).
        if (config.whirlwindSpin ? attacked
                                 : !(config.swingSoundPlayed && attack.mode == CharacterAttackMode::Melee)
                    && !config.talentExtraBlow)
        {
            playPartyAttackSound(config, *pAttacker, attack);
        }

        if (config.talentExtraBlow || config.whirlwindSpin)
        {
            // The talent's first blow paid the recovery; a spin's costs none (the turn-based spin pays it whole).
        }
        else if (config.pRuntime != nullptr && config.pRuntime->turnBasedCombatRuntime().active())
        {
            config.pRuntime->turnBasedCombatRuntime().storeMemberTurnRecovery(
                actingMemberIndex,
                attack.recoverySeconds * config.talentRecoveryScale);
        }
        else
        {
            party.applyRecoveryToActiveMember(
                std::max(0.0f, attack.recoverySeconds * config.talentRecoveryScale - config.recoverySpentSeconds));
            party.switchToNextReadyMember();
        }
    }

    std::string targetName;

    if (!(attack.mode == CharacterAttackMode::Melee && !targetInMeleeRange) && target)
    {
        targetName = !config.directTargetName.empty() ? config.directTargetName : target->displayName;
    }

    GameplayCombatController::handlePartyAttackPresentation(
        config.pRuntime,
        GameplayCombatController::PartyAttackPresentation{
            .memberIndex = actingMemberIndex,
            .attackerName = pAttacker->displayName(),
            .targetName = targetName,
            .attack = attack,
            .appliedDamage = appliedMeleeDamage,
            .actionPerformed = actionPerformed,
            .attacked = attacked,
            .hadMeleeTarget = hadMeleeTarget,
            .killed = killed,
            .targetStrongEnemy = target.has_value() && target->maxHp >= 100,
        });

    if (config.pWorldRuntime != nullptr)
    {
        config.pWorldRuntime->recordPartyAttackWorldResult(result.targetActorIndex, attacked, actionPerformed,
            attack.mode == CharacterAttackMode::Melee && hadMeleeTarget && actionPerformed && !attacked);
    }

    result.actionPerformed = actionPerformed;
    result.attacked = attacked;
    result.killed = killed;
    result.attack = attack;
    return result;
}

void GameplayActionController::playMeleeSwingSound(
    GameplayScreenRuntime &runtime, const Character &attacker, const ItemTable *pItemTable, float x, float y, float z)
{
    if (GameAudioSystem *pAudioSystem = runtime.audioSystem())
    {
        pAudioSystem->playCommonSound(
            GameMechanics::resolveCharacterAttackSoundId(attacker, pItemTable, CharacterAttackMode::Melee),
            GameAudioSystem::PlaybackGroup::World,
            GameAudioSystem::WorldPosition{x, y, z});
    }
}

GameplayActionController::PartyAttackExecutionResult GameplayActionController::executePartyAttack(
    const PartyAttackConfig &config)
{
    PartyAttackExecutionResult result = executeActiveCombatantAttack(config);

    if (!result.held
        || config.pParty == nullptr
        || (config.pRuntime != nullptr && config.pRuntime->turnBasedCombatRuntime().active()))
    {
        return result;
    }

    // Real time: the holder stays ready and the press goes to the next ready combatant, each tried once.
    Party &party = *config.pParty;
    const size_t holder = party.activeCombatantIndex();
    std::vector<bool> tried(party.combatantCount(), false);

    if (holder < tried.size())
    {
        tried[holder] = true;
    }

    while (party.switchToNextReadyMember())
    {
        const size_t next = party.activeCombatantIndex();

        if (next >= tried.size() || tried[next])
        {
            break;
        }

        tried[next] = true;
        const PartyAttackExecutionResult nextResult = executeActiveCombatantAttack(config);

        if (!nextResult.held)
        {
            return nextResult;
        }
    }

    // Everyone ready holds: the selection stays with the first holder, and a fresh press says so.
    party.setActiveCombatantIndex(holder);

    if (config.pressedThisFrame && config.pRuntime != nullptr)
    {
        if (const Character *pHolder = party.member(result.actingMemberIndex))
        {
            config.pRuntime->setStatusBarEvent(Engine::tr("{member} holds", {{"member", pHolder->name}}));
        }
    }

    return result;
}

GameplayActionController::PartyUpkeepResult GameplayActionController::executePartyUpkeep(
    const PartyUpkeepConfig &config)
{
    PartyUpkeepResult result = {};

    if (config.pParty == nullptr || config.pSpellTable == nullptr || config.pRuntime == nullptr
        || config.pSpellService == nullptr || config.pWorldRuntime == nullptr)
    {
        return result;
    }

    Party &party = *config.pParty;
    const size_t memberCount = party.members().size();
    const bool turnBased = config.pRuntime->turnBasedCombatRuntime().active();

    // Auto-brew: a fresh press first brews what the potion stock lacks, so a potion that ran out can be drunk now. What
    // it brewed stays in the status line over the drink's.
    std::string restockText;

    if (config.pressedThisFrame && config.pRuntime->settingsSnapshot().upkeepAutoBrew
        && !PotionUpkeep::stockTargets(party).empty())
    {
        restockText = config.pRuntime->itemService().restockUpkeepPotions(*config.pRuntime, true);
    }

    // Who may cast: in turn-based mode the member whose turn it is; in real time the ready members, the active first.
    std::vector<size_t> casters;

    if (turnBased)
    {
        const std::optional<size_t> acting = config.pRuntime->turnBasedCombatRuntime().readyMemberIndex(party);

        if (acting && *acting < memberCount)
        {
            casters.push_back(*acting);
        }
    }
    else
    {
        const size_t first = party.activeHireling() == nullptr ? party.activeMemberIndex() : 0;

        for (size_t offset = 0; offset < memberCount; ++offset)
        {
            const size_t memberIndex = (first + offset) % memberCount;

            if (GameMechanics::canTakeGameplayAction(party.members()[memberIndex]))
            {
                casters.push_back(memberIndex);
            }
        }
    }

    bool anyOrder = false;
    // A due spell its caster cannot pay for, and a due potion nobody carries, for the message.
    std::string unaffordable;
    std::string missingPotion;
    const MergedPotionSettingTable *pPotionSettings = config.pRuntime->mergedPotionSettingTable();
    const ItemTable *pItemTable = config.pRuntime->itemTable();

    for (const Character &member : party.members())
    {
        anyOrder = anyOrder || std::any_of(member.upkeepOrders.begin(), member.upkeepOrders.end(),
            [](const BattleOrder &order) { return order.enabled; });
    }

    for (const size_t memberIndex : casters)
    {
        const Character &member = party.members()[memberIndex];
        BattleOrderSituation situation = battleOrderSituation(party, memberIndex, std::nullopt,
            config.pWorldRuntime);
        situation.lowestAllyHealthShare =
            std::min(situation.lowestAllyHealthShare, config.pSpellService->coopLowestOtherHealthShare());

        for (const BattleOrder &order : member.upkeepOrders)
        {
            // A potion (docs/BATTLE_ORDERS.md "Potions"): the bottle its rule picks from the member's bags first,
            // drunk when one of its timed effects is due at that bottle's power.
            if (order.enabled && order.kind == BattleOrderKind::Potion)
            {
                const PotionDefinition *pPotion =
                    pPotionSettings != nullptr ? pPotionSettings->effects().find(order.potionItemId) : nullptr;

                if (pPotion == nullptr || !battleOrderConditionsHold(order, situation))
                {
                    continue;
                }

                const PotionEffectTable &effects = pPotionSettings->effects();
                const PotionUpkeep::OrderBottle bottle = PotionUpkeep::orderBottle(party, memberIndex, order, effects);

                if (!PotionUpkeep::potionDue(party, memberIndex, *pPotion, bottle.power,
                        InventoryItemUseRuntime::potionDurationSeconds(party, effects, bottle.power),
                        order.renewBelowMinutes))
                {
                    continue;
                }

                if (!bottle.location)
                {
                    const ItemDefinition *pDefinition =
                        pItemTable != nullptr ? pItemTable->get(order.potionItemId) : nullptr;

                    if (missingPotion.empty() && pDefinition != nullptr)
                    {
                        missingPotion = Engine::localizeRecord(pDefinition->name, "item", pDefinition->itemId, "name");
                    }

                    continue;
                }

                // The drinker becomes the active member, as a caster does, and the selection moves on after the drink.
                party.setActiveMemberIndex(memberIndex);
                const bool drunk = config.pRuntime->itemService().useCarriedItem(*config.pRuntime, memberIndex,
                    *bottle.location);
                result.attempted = true;
                result.castStarted = drunk;
                result.actingMemberIndex = memberIndex;

                if (drunk && !turnBased)
                {
                    party.switchToNextReadyMember();
                }

                if (!restockText.empty())
                {
                    config.pRuntime->setStatusBarEvent(restockText);
                }

                return result;
            }

            const SpellEntry *pSpellEntry = order.enabled && order.kind == BattleOrderKind::Spell
                ? config.pSpellTable->findByName(order.spellName, spellKnownBy(member))
                : nullptr;

            if (pSpellEntry == nullptr || !member.knowsSpell(uint32_t(pSpellEntry->id)))
            {
                continue;
            }

            const uint32_t spellId = uint32_t(pSpellEntry->id);
            const std::optional<uint32_t> manaCost =
                PartySpellSystem::manaCost(party, member, *config.pSpellTable, spellId);

            // A spell on its cooldown, or a class ability whose effect runs or whose bar cannot pay, waits its time.
            BattleOrderSituation spellSituation = situation;
            if ((isSummoningSpell(spellId)
                    && !summoningOrderDue(party, memberIndex, spellId, spellSituation.lowestAllyHealthShare))
                || !battleOrderConditionsHold(order, spellSituation, manaCost.value_or(0))
                || !PartySpellSystem::worldAllowsSpell(party, *config.pWorldRuntime, spellId)
                || spellCooldownRemaining(member, spellId) > 0.0f
                || (isClassAbilitySpell(spellId)
                    && PartySpellSystem::readinessRefusal(party, memberIndex, *pSpellEntry).has_value()))
            {
                continue;
            }

            std::optional<PartySpellSystem::UpkeepNeed> need = PartySpellSystem::upkeepNeed(
                party, memberIndex, spellId, config.pSpellTable, order.renewBelowMinutes);
            std::optional<PlayerId> needPlayer;

            // In a co-op session a heal, cure or raising is due for whoever near needs it most, another player's
            // character too.
            if (PartySpellSystem::hasQuickCastCharacterTarget(spellId))
            {
                if (const std::optional<GameplaySpellService::CoopCharacterTarget> target =
                        config.pSpellService->coopCharacterTarget(*config.pRuntime, memberIndex, spellId, false))
                {
                    need = PartySpellSystem::UpkeepNeed{target->memberIndex};
                    needPlayer = target->player;
                }
            }

            if (!need)
            {
                continue;
            }

            if ((manaCost && !party.canSpendSpellPoints(memberIndex, int(*manaCost)))
                || party.rules().spells.castRefusal(party, memberIndex, spellId).has_value())
            {
                if (unaffordable.empty())
                {
                    unaffordable = Engine::localize(partySpellName(&party, member, *pSpellEntry), "spell");
                }

                continue;
            }

            // The caster becomes the active member, as an attack's does, and the selection moves on after the cast.
            party.setActiveMemberIndex(memberIndex);
            GameplaySpellService::TargetQueries targetQueries = {};
            targetQueries.characterTargetIndex = need->targetCharacterIndex;
            targetQueries.characterTargetPlayer = needPlayer;
            const GameplaySpellService::MemberSpellCastResolution cast = config.pSpellService->castSpellFromMember(
                *config.pRuntime, memberIndex, spellId, pSpellEntry->name, true, &targetQueries);
            result.attempted = true;
            result.castStarted = cast.castStarted;
            result.actingMemberIndex = memberIndex;

            if (cast.castStarted && !cast.followupUiActive && !turnBased)
            {
                party.switchToNextReadyMember();
            }

            return result;
        }
    }

    if (config.pressedThisFrame && restockText.empty())
    {
        config.pRuntime->setStatusBarEvent(!anyOrder ? Engine::tr("Nothing set to keep up (Battle Orders)")
            : !unaffordable.empty()
                ? Engine::tr("Upkeep: not enough spell points for {spell}", {{"spell", unaffordable}})
            : !missingPotion.empty() ? Engine::tr("Upkeep: no {potion} left", {{"potion", missingPotion}})
                : casters.empty() ? Engine::tr("Upkeep: nobody is ready")
                                  : Engine::tr("Upkeep: nothing to cast"));
    }

    return result;
}

bool GameplayActionController::tryUnstuckParty(
    Party &party,
    IGameplayWorldRuntime &worldRuntime,
    std::string &statusText)
{
    const std::optional<float> lift = party.rules().classes.unstuckLift(worldRuntime.gameMinutes());

    if (!lift)
    {
        statusText = Engine::tr("You can't do that yet");
        return false;
    }

    return worldRuntime.liftParty(*lift);
}

std::optional<std::string> GameplayActionController::tryPartyCharge(
    Party &party,
    IGameplayWorldRuntime &worldRuntime,
    std::optional<size_t> targetActorIndex)
{
    return party.rules().classes.partyCharge(party, worldRuntime, targetActorIndex);
}

GameplayActionController::GatherLootResult GameplayActionController::gatherLoot(
    Party &party,
    IGameplayWorldRuntime &worldRuntime)
{
    const ItemRules &items = party.rules().items;
    const std::optional<LootGathering> gathering = items.lootGathering();
    const std::optional<RulesetMapProgress> progress = party.rules().monsters.mapProgress(worldRuntime);
    GatherLootResult result = {};

    if (!gathering && !progress)
    {
        return result;
    }

    // In a guest's game the corpses and what lies about are copies of the host's: gathering them here would give
    // the guest things that still lie in the host's world. No command asks the host for it yet.
    if (worldRuntime.replica())
    {
        result.statusText = Engine::tr("Only the host can gather the loot of a co-op world");
        return result;
    }

    // A completed map has nothing left to fight for its loot: the satchels and the ground items the party spotted
    // empty straight into the bags, and only what did not fit is gathered.
    const bool cleared = progress && progress->complete && progress->kind != RulesetMapProgress::Kind::Arena;

    if (cleared)
    {
        result.summary = lootAllCorpses(worldRuntime, party);
        lootSpottedWorldItems(worldRuntime, party, result.summary);
    }

    // Rules that gather nothing (Standard) have only a cleared map's loot-all.
    if (!gathering)
    {
        if (!cleared)
        {
            result.statusText = Engine::tr("Clear the map first: {slain} of {needed} slain",
                {{"slain", int64_t(progress->slain)}, {"needed", int64_t(progress->needed)}});
        }
        else if (!result.summary.active)
        {
            result.statusText = Engine::tr("Nothing left to loot");
        }

        return result;
    }

    const size_t corpses = worldRuntime.gatherCorpsesToParty(gathering->corpses);
    const size_t gathered = worldRuntime.gatherWorldItemsToParty(gathering->items,
        [&items](const InventoryItem &item)
        {
            return items.gathersItem(item);
        });
    // English says "monsters" and "crafting items" for every count; a language gives its own forms.
    const std::string corpseText =
        Engine::trn("{count} monsters", "{count} monsters", uint64_t(corpses), {{"count", uint64_t(corpses)}});
    const std::string itemText = Engine::trn(
        "{count} crafting items", "{count} crafting items", uint64_t(gathered), {{"count", uint64_t(gathered)}});
    result.statusText = gathered == 0 ? Engine::tr("Teleported {monsters}", {{"monsters", corpseText}})
        : corpses == 0               ? Engine::tr("Teleported {items}", {{"items", itemText}})
                                     : Engine::tr("Teleported {monsters} and {items}",
                                         {{"monsters", corpseText}, {"items", itemText}});
    return result;
}
} // namespace OpenYAMM::Game
