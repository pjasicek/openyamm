#include "game/party/PartySpellSystem.h"
#include "engine/Localization.h"
#include "game/party/PlaythroughStatistics.h"

#include "game/gameplay/ActorEffectTime.h"
#include "game/gameplay/CorpseLootRuntime.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/gameplay/SummoningSpellCasts.h"
#include "game/gameplay/ViewModelPoint.h"
#include "game/gameplay/ClassAbilityCasts.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/items/ItemEnchantTables.h"
#include "game/items/InventoryItemMixingRuntime.h"
#include "game/items/ItemRuntime.h"
#include "game/maps/MapRuntimeRestrictions.h"
#include "game/party/LloydsBeaconRuntime.h"
#include "game/party/SpellCooldowns.h"
#include "game/party/SpellSchool.h"
#include "game/party/SpellIds.h"
#include "game/party/WorldSpells.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/GameRules.h"
#include "game/rules/SoloTalents.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/SpellTable.h"

#include <algorithm>
#include <climits>
#include <array>
#include <cmath>
#include <limits>
#include <random>

namespace OpenYAMM::Game
{
namespace
{
constexpr float Pi = 3.14159265358979323846f;
constexpr float SoulDrinkerOutdoorRange = 10240.0f;
constexpr float PartyMemberProjectileLateralSpacing = 28.0f;
constexpr float ProjectileRightVectorEpsilon = 0.0001f;
constexpr float SpellFailureRecoveryScale = 0.5f;
constexpr float JumpSpellVerticalVelocity = 1000.0f;
constexpr float JumpSpellLift = 5.0f;
constexpr int16_t SummonWispNormalMonsterId = 97;
constexpr int16_t SummonWispMasterMonsterId = 98;
constexpr int16_t SummonWispGrandmasterMonsterId = 99;
// A wisp the rules add past the limit stays until it dies.
constexpr float PermanentWispSeconds = 1.0e9f;

constexpr std::string_view SpellFailedText = Engine::trNoop("Spell failed");
constexpr std::string_view NoValidTargetText = Engine::trNoop("No valid target exists!");
constexpr std::string_view TargetNotDeadText = Engine::trNoop("This character is not dead");
constexpr std::string_view HostileCreaturesNearbyText = Engine::trNoop("There are hostile creatures nearby!");
constexpr std::string_view SummonLimitText = Engine::trNoop("This character can't summon any more monsters!");
constexpr std::string_view WandAlreadyChargedText = Engine::trNoop("Wand already charged!");
constexpr std::string_view ItemQualityTooLowText = Engine::trNoop("Item is not of high enough quality");

float secondsFromHours(float hours);
float secondsFromMinutes(float minutes);

struct SpellSourcePoint
{
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
};

float partyMemberProjectileLateralOffset(size_t memberIndex, size_t memberCount)
{
    if (memberCount <= 1 || memberIndex >= memberCount)
    {
        return 0.0f;
    }

    const float centerIndex = (static_cast<float>(memberCount) - 1.0f) * 0.5f;
    return (centerIndex - static_cast<float>(memberIndex)) * PartyMemberProjectileLateralSpacing;
}

// A solo run's missile leaves the casting hand the arms show (PartySpellCastRequest::handScreenPoint): the point
// that far in front of the eye on the ray through the hand on screen. The arms are drawn at the world camera's
// vertical field of view, so the ray passes through the hand. Inside the party's collision radius (37), so the missile
// never starts beyond a wall the party stands against.
constexpr float HandProjectileSourceDistance = 32.0f;

SpellSourcePoint handProjectileSource(const PartySpellCastRequest &request, const SpellSourcePoint &fallback)
{
    if (!request.hasViewTransform || !request.handScreenPoint)
    {
        return fallback;
    }

    const auto point = viewModelWorldPoint(*request.handScreenPoint, HandProjectileSourceDistance,
        {request.viewX, request.viewY, request.viewZ}, request.viewYawRadians, request.viewPitchRadians,
        request.viewAspectRatio, request.viewVerticalFovDegrees);
    return {point[0], point[1], point[2]};
}

}

std::array<float, 3> partyMissileVolleySource(const PartyMissileVolley &volley, float partyX, float partyY,
    float footZ, std::optional<std::pair<float, float>> viewYawPitch)
{
    const SpellSourcePoint fallback = {
        .x = partyX + volley.sourceOffsetX, .y = partyY + volley.sourceOffsetY, .z = footZ + volley.sourceOffsetZ};
    PartySpellCastRequest view;
    view.handScreenPoint = volley.handScreenPoint;
    view.hasViewTransform = volley.handScreenPoint.has_value();
    view.viewX = partyX + volley.viewOffsetX;
    view.viewY = partyY + volley.viewOffsetY;
    view.viewZ = footZ + volley.viewOffsetZ;
    view.viewYawRadians = viewYawPitch ? viewYawPitch->first : volley.viewYawRadians;
    view.viewPitchRadians = viewYawPitch ? viewYawPitch->second : volley.viewPitchRadians;
    view.viewAspectRatio = volley.viewAspectRatio;
    view.viewVerticalFovDegrees = volley.viewVerticalFovDegrees;
    const SpellSourcePoint source = handProjectileSource(view, fallback);
    return {source.x, source.y, source.z};
}

namespace
{
SpellSourcePoint offsetPartyProjectileSourceForMember(
    const PartySpellCastRequest &request,
    const SpellSourcePoint &source,
    const SpellSourcePoint &target,
    size_t memberCount)
{
    const float lateralOffset = partyMemberProjectileLateralOffset(request.casterMemberIndex, memberCount);

    if (lateralOffset == 0.0f)
    {
        return source;
    }

    float rightX = 0.0f;
    float rightY = 0.0f;
    float rightZ = 0.0f;

    if (request.hasViewTransform)
    {
        rightX = -std::sin(request.viewYawRadians);
        rightY = std::cos(request.viewYawRadians);
    }
    else
    {
        const float forwardX = target.x - source.x;
        const float forwardY = target.y - source.y;
        const float forwardLength = std::sqrt(forwardX * forwardX + forwardY * forwardY);

        if (forwardLength <= ProjectileRightVectorEpsilon)
        {
            return source;
        }

        rightX = -forwardY / forwardLength;
        rightY = forwardX / forwardLength;
    }

    const float rightLength = std::sqrt(rightX * rightX + rightY * rightY + rightZ * rightZ);

    if (rightLength <= ProjectileRightVectorEpsilon)
    {
        return source;
    }

    return SpellSourcePoint{
        .x = source.x + rightX / rightLength * lateralOffset,
        .y = source.y + rightY / rightLength * lateralOffset,
        .z = source.z + rightZ / rightLength * lateralOffset,
    };
}

uint32_t makeAbgr(uint8_t red, uint8_t green, uint8_t blue)
{
    return 0xff000000u
        | (static_cast<uint32_t>(blue) << 16)
        | (static_cast<uint32_t>(green) << 8)
        | static_cast<uint32_t>(red);
}

const ItemDefinition *resolveTargetItemDefinition(
    Party &party,
    const PartySpellCastRequest &request,
    size_t &memberIndex,
    const InventoryItem *&pInventoryItem,
    EquippedItemRuntimeState *&pEquippedItemRuntime)
{
    memberIndex = request.targetItemMemberIndex.value_or(request.casterMemberIndex);
    pInventoryItem = nullptr;
    pEquippedItemRuntime = nullptr;

    if (request.targetInventoryGridX.has_value() && request.targetInventoryGridY.has_value())
    {
        pInventoryItem = party.memberInventoryItem(memberIndex, *request.targetInventoryGridX, *request.targetInventoryGridY);
        return pInventoryItem != nullptr && party.itemTable() != nullptr
            ? party.itemTable()->get(pInventoryItem->objectDescriptionId)
            : nullptr;
    }

    if (request.targetEquipmentSlot.has_value())
    {
        const uint32_t itemId = party.equippedItemId(memberIndex, *request.targetEquipmentSlot);
        pEquippedItemRuntime = party.equippedItemRuntimeMutable(memberIndex, *request.targetEquipmentSlot);
        return itemId != 0 && party.itemTable() != nullptr ? party.itemTable()->get(itemId) : nullptr;
    }

    return nullptr;
}

bool canApplySpellWeaponEnchant(
    const ItemDefinition &itemDefinition,
    const InventoryItem *pInventoryItem,
    const EquippedItemRuntimeState *pEquippedItemRuntime,
    const SpecialItemEnchantTable &enchants,
    SpellId spellId,
    float durationSeconds)
{
    const ItemEnchantCategory category = ItemEnchantRuntime::categoryForItem(itemDefinition);
    if (category != ItemEnchantCategory::OneHandedWeapon && category != ItemEnchantCategory::TwoHandedWeapon
        && category != ItemEnchantCategory::Missile)
    {
        return false;
    }

    const auto canEnchant = [&](const auto &item)
    {
        if (item.broken || item.rarity != ItemRarity::Common || item.standardEnchantId != 0 || item.artifactId != 0)
        {
            return false;
        }

        if (item.specialEnchantId == 0)
        {
            return true;
        }

        // Zero duration means permanent, both on the item and for a Grandmaster cast.
        const float remaining = item.temporaryBonusRemainingSeconds;
        if (spellId != SpellId::FireAura || remaining <= 0.0f
            || (durationSeconds > 0.0f && durationSeconds <= remaining))
        {
            return false;
        }

        const SpecialItemEnchantEntry *pEnchant = enchants.get(item.specialEnchantId);
        return pEnchant != nullptr && (pEnchant->kind == SpecialItemEnchantKind::Fire
            || pEnchant->kind == SpecialItemEnchantKind::Flame || pEnchant->kind == SpecialItemEnchantKind::Infernos);
    };

    return pInventoryItem != nullptr ? canEnchant(*pInventoryItem)
                                     : pEquippedItemRuntime != nullptr && canEnchant(*pEquippedItemRuntime);
}

bool canApplyEnchantItemSpell(const ItemDefinition &itemDefinition, const InventoryItem &item)
{
    return ItemEnchantRuntime::isEnchantable(itemDefinition)
        && !item.broken
        && item.rarity == ItemRarity::Common
        && item.specialEnchantId == 0
        && item.standardEnchantId == 0
        && item.standardEnchantPower == 0
        && item.artifactId == 0;
}

// The living monsters a party member summoned: MM8 counts every monster whose summoner is the caster, wisp or not
// (MM8-Rel 0x42c1a0-0x42c1b2).
size_t summonedMonsterCount(const IGameplayWorldRuntime &worldRuntime, size_t casterMemberIndex)
{
    size_t count = 0;

    for (size_t actorIndex = 0; actorIndex < worldRuntime.mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState actor = {};

        if (worldRuntime.actorRuntimeState(actorIndex, actor)
            && actor.summonerMemberIndex == int32_t(casterMemberIndex)
            && actor.petKind == SummonedPetKind::None
            && !actor.isDead
            && !actor.isInvisible)
        {
            ++count;
        }
    }

    return count;
}

// How many monsters a caster's Summon Wisp keeps at once: 1 up to Expert, 3 at Master, 5 at Grandmaster (MM8-Rel
// 0x42c12b).
size_t summonWispLimit(SkillMastery skillMastery)
{
    return skillMastery == SkillMastery::Grandmaster ? 5 : skillMastery == SkillMastery::Master ? 3 : 1;
}

int16_t summonWispMonsterIdForMastery(SkillMastery skillMastery)
{
    return skillMastery == SkillMastery::Grandmaster
        ? SummonWispGrandmasterMonsterId
        : skillMastery == SkillMastery::Master
        ? SummonWispMasterMonsterId
        : SummonWispNormalMonsterId;
}

// 15 game minutes a point from Master, 5 below (MM8-Rel 0x42c12b).
float summonWispDurationSeconds(uint32_t skillLevel, SkillMastery skillMastery)
{
    const uint32_t minutesPerPoint = skillMastery >= SkillMastery::Master ? 15 : 5;
    return actorEffectSecondsFromGameMinutes(static_cast<float>(minutesPerPoint * skillLevel));
}

bool isSpellOutdoorOnly(SpellId spellId)
{
    return spellId == SpellId::MeteorShower
        || spellId == SpellId::Starburst
        || spellId == SpellId::DeathBlossom
        || spellId == SpellId::Sunray
        || spellId == SpellId::Armageddon
        || spellId == SpellId::Fly;
}

bool isSpellIndoorOnly(SpellId spellId)
{
    return spellId == SpellId::Inferno || spellId == SpellId::PrismaticLight;
}

std::string spellWorldUnavailableText(SpellId spellId, bool indoorMap)
{
    if (indoorMap)
    {
        switch (spellId)
        {
            case SpellId::MeteorShower:
                return Engine::tr("Can't cast Meteor Shower indoors!");
            case SpellId::Starburst:
                return Engine::tr("Can't cast Starburst indoors!");
            case SpellId::Fly:
                return Engine::tr("Can not cast Fly indoors!");
            case SpellId::Armageddon:
                return Engine::tr("Can't cast Armageddon indoors!");
            default:
                return Engine::tr(SpellFailedText);
        }
    }

    switch (spellId)
    {
        case SpellId::Inferno:
            return Engine::tr("Can't cast Inferno outdoors!");
        case SpellId::PrismaticLight:
            return Engine::tr("Can't cast Prismatic Light outdoors!");
        default:
            return Engine::tr(SpellFailedText);
    }
}

// Whether the map's spells follow the indoor rules: every map but one open to the sky (an outdoor map, or a BLV its
// world declares open: IGameplayWorldRuntime::isOpenAirMap).
// What refuses a Town Portal at this place and moment (PartySpellSystem::townPortalRefusal).
enum class TownPortalBlock
{
    None,
    Map,
    Enemies
};

TownPortalBlock townPortalBlock(const Party &party, const IGameplayWorldRuntime &worldRuntime)
{
    if (!worldRuntime.allowsTownPortal())
    {
        return TownPortalBlock::Map;
    }

    if (party.rules().monsters.teleportBlockedNearEnemies() && partyHasYellowAlert(worldRuntime))
    {
        return TownPortalBlock::Enemies;
    }

    return TownPortalBlock::None;
}

bool spellsIndoors(const IGameplayWorldRuntime &worldRuntime)
{
    return !worldRuntime.isOpenAirMap();
}

// The outdoor spells work on a map open to the sky, the indoor ones elsewhere. Fly also needs an outdoor map's
// flight, which a BLV open to the sky has not; MM9's Fleet Foot in Fly's slot works anywhere.
std::optional<std::string> spellWorldAvailabilityFailure(
    const Party &party,
    SpellId spellId,
    const IGameplayWorldRuntime &worldRuntime)
{
    const bool indoors = spellsIndoors(worldRuntime);
    if (spellId == SpellId::MoonRay
        && (indoors || (worldRuntime.currentHour() >= 5 && worldRuntime.currentHour() < 21)))
    {
        return Engine::tr("Moon Ray only works outdoors at night.");
    }

    const bool noFlight = spellId == SpellId::Fly && worldRuntime.isIndoorMap();

    if (((indoors || noFlight) && isSpellOutdoorOnly(spellId) && !castsFleetFoot(party, spellIdValue(spellId)))
        || (!indoors && isSpellIndoorOnly(spellId)))
    {
        return spellWorldUnavailableText(spellId, indoors || noFlight);
    }

    return std::nullopt;
}

bool isActorPointInsideSpellView(
    const PartySpellCastRequest &request,
    float actorX,
    float actorY,
    float actorZ)
{
    if (!request.hasViewTransform)
    {
        return true;
    }

    const float cosPitch = std::cos(request.viewPitchRadians);
    const float sinPitch = std::sin(request.viewPitchRadians);
    const float cosYaw = std::cos(request.viewYawRadians);
    const float sinYaw = std::sin(request.viewYawRadians);
    const float forwardX = cosYaw * cosPitch;
    const float forwardY = sinYaw * cosPitch;
    const float forwardZ = sinPitch;
    const float rightX = -sinYaw;
    const float rightY = cosYaw;
    const float rightZ = 0.0f;
    const float upX = -cosYaw * sinPitch;
    const float upY = -sinYaw * sinPitch;
    const float upZ = cosPitch;
    const float deltaX = actorX - request.viewX;
    const float deltaY = actorY - request.viewY;
    const float deltaZ = actorZ - request.viewZ;
    const float forwardDistance = deltaX * forwardX + deltaY * forwardY + deltaZ * forwardZ;

    if (forwardDistance <= 0.0f)
    {
        return false;
    }

    const float halfVerticalFovTan = std::tan(request.viewVerticalFovDegrees * Pi / 360.0f);
    const float halfHorizontalFovTan = halfVerticalFovTan * std::max(0.1f, request.viewAspectRatio);
    const float lateralDistance = std::abs(deltaX * rightX + deltaY * rightY + deltaZ * rightZ);
    const float verticalDistance = std::abs(deltaX * upX + deltaY * upY + deltaZ * upZ);
    return lateralDistance <= forwardDistance * halfHorizontalFovTan
        && verticalDistance <= forwardDistance * halfVerticalFovTan;
}

bool areaSpellAffectsVisibleCreatures(SpellId spellId)
{
    return spellId == SpellId::Fear
        || spellId == SpellId::MoonRay
        || spellId == SpellId::Inferno
        || spellId == SpellId::PrismaticLight
        || spellId == SpellId::SoulDrinker;
}

// OpenEnroth casts these on every creature in sight and spends the mana even when none is there.
bool areaSpellSucceedsWithoutTargets(SpellId spellId)
{
    return spellId == SpellId::TurnUndead
        || spellId == SpellId::MassFear
        || spellId == SpellId::Inferno
        || spellId == SpellId::PrismaticLight
        || spellId == SpellId::SoulDrinker;
}

// How a party cast of a spell behaves. Its numbers (cost, recovery, damage, projectiles and the mastery it needs) come
// from spells.txt (spellNumbersAtMastery), so a ruleset changes them through its table.
struct BackendSpellRule
{
    PartySpellCastTargetKind targetKind = PartySpellCastTargetKind::None;
    PartySpellCastEffectKind effectKind = PartySpellCastEffectKind::Unsupported;
    PartyBuffId partyBuffId = PartyBuffId::TorchLight;
};

BackendSpellRule makeBackendSpellRule(
    PartySpellCastTargetKind targetKind,
    PartySpellCastEffectKind effectKind,
    PartyBuffId partyBuffId = PartyBuffId::TorchLight)
{
    BackendSpellRule rule = {};
    rule.targetKind = targetKind;
    rule.effectKind = effectKind;
    rule.partyBuffId = partyBuffId;
    return rule;
}

bool anyPartyMemberWeak(const Party &party)
{
    for (const Character &member : party.members())
    {
        if (member.conditions.test(static_cast<size_t>(CharacterCondition::Weak)))
        {
            return true;
        }
    }

    return false;
}

void appendAffectedCharacterIndex(std::vector<size_t> &indices, size_t memberIndex)
{
    if (std::find(indices.begin(), indices.end(), memberIndex) == indices.end())
    {
        indices.push_back(memberIndex);
    }
}

// Power Draw's refund: the points go one at a time to the members who can act and are below their full spell points,
// in turn, until none is left or every one is full.
void sharePowerDrawRefund(Party &party, int points, std::vector<size_t> &affectedIndices)
{
    bool gave = true;

    while (points > 0 && gave)
    {
        gave = false;

        for (size_t memberIndex = 0; memberIndex < party.members().size() && points > 0; ++memberIndex)
        {
            Character *pMember = party.member(memberIndex);

            if (pMember == nullptr || !GameMechanics::canAct(*pMember)
                || pMember->spellPoints >= party.reachableMaximumSpellPoints(memberIndex))
            {
                continue;
            }

            ++pMember->spellPoints;
            --points;
            gave = true;
            appendAffectedCharacterIndex(affectedIndices, memberIndex);
        }
    }
}

void appendAllPartyMemberIndices(const Party &party, std::vector<size_t> &indices)
{
    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
    {
        appendAffectedCharacterIndex(indices, memberIndex);
    }
}

// Casts the spell again on the rules' further targets near the struck monster: living hostile monsters in reach not
// yet shrunk, nearest first, then those whose shrinking ends soonest (SP:1674-1703).
void applySpellSplash(
    IGameplayWorldRuntime &worldRuntime,
    const SpellRules &spellRules,
    const PartySpellCastRequest &request,
    const SpellSplash &splash,
    const bx::Vec3 &center,
    uint32_t skillLevel,
    SkillMastery skillMastery,
    float sourceX,
    float sourceY,
    float sourceZ,
    float footZ)
{
    struct Candidate
    {
        size_t actorIndex = 0;
        bool fresh = false;
        float order = 0.0f;
    };

    std::vector<Candidate> candidates;

    for (const size_t actorIndex : worldRuntime.collectMapActorIndicesWithinRadius(
             center.x, center.y, center.z, splash.radius, false, sourceX, sourceY, sourceZ))
    {
        GameplayRuntimeActorState actor = {};
        GameplayActorInspectState inspect = {};

        if (actorIndex == *request.targetActorIndex
            || !worldRuntime.actorRuntimeState(actorIndex, actor)
            || actor.isDead
            || actor.isInvisible
            || !actor.hostileToParty
            || spellRules.ignoresCrowdControl(actor.rulesetFacts))
        {
            continue;
        }

        const float distance = std::hypot(actor.preciseX - center.x, actor.preciseY - center.y,
            actor.preciseZ - center.z);
        const bool fresh =
            !worldRuntime.actorInspectState(actorIndex, 0, inspect) || inspect.shrinkRemainingSeconds <= 0.0f;
        candidates.push_back({actorIndex, fresh, fresh ? distance : inspect.shrinkRemainingSeconds});
    }

    std::sort(candidates.begin(), candidates.end(),
        [](const Candidate &left, const Candidate &right)
        {
            return left.fresh != right.fresh ? left.fresh : left.order < right.order;
        });
    candidates.resize(std::min(candidates.size(), splash.extraTargets));

    for (const Candidate &candidate : candidates)
    {
        worldRuntime.applyPartySpellToActor(
            candidate.actorIndex,
            request.spellId,
            skillLevel,
            skillMastery,
            0,
            sourceX,
            sourceY,
            footZ,
            uint32_t(request.casterMemberIndex),
            false);
    }
}

float secondsFromHours(float hours)
{
    return hours * 3600.0f;
}

float secondsFromMinutes(float minutes)
{
    return minutes * 60.0f;
}

// With a party, the spell as its world casts it (MM9's Fleet Foot in Fly's slot); without, as the engine's.
std::optional<BackendSpellRule> resolveBackendSpellRule(const Party *pParty, uint32_t spellId, SkillMastery mastery)
{
    // A spell that casts as another has that spell's rule.
    spellId = castsAsSpellId(spellId);

    switch (spellIdFromValue(spellId))
    {
        case SpellId::GuardianAngel:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyBuff, PartyBuffId::GuardianAngel);
        case SpellId::CreateFood:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::UtilityUi);
        case SpellId::MoonRay:
        case SpellId::RingOfFire:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::FireBlast:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::MultiProjectile);
        case SpellId::FingerOfDeath:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::TorchLight:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyBuff);
        case SpellId::SpiritArrow:
        case SpellId::FireBolt:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::FireResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::FireResistance);
        case SpellId::FireAura:
            return makeBackendSpellRule(PartySpellCastTargetKind::InventoryItem, PartySpellCastEffectKind::UtilityUi);
        case SpellId::Haste:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Haste);
        case SpellId::Fireball:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::FireSpike:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::AreaEffect);
        case SpellId::Immolation:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Immolation);
        case SpellId::MeteorShower:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::Projectile);
        case SpellId::Inferno:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::Incinerate:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::WizardEye:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::WizardEye);
        case SpellId::FeatherFall:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::FeatherFall);
        case SpellId::AirResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::AirResistance);
        case SpellId::Sparks:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::GroundPoint,
                PartySpellCastEffectKind::MultiProjectile);
        case SpellId::Jump:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::Jump);
        case SpellId::Shield:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Shield);
        case SpellId::LightningBolt:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Invisibility:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Invisibility);
        case SpellId::Implosion:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::Fly:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                pParty != nullptr && castsFleetFoot(*pParty, spellId) ? PartyBuffId::FleetFoot : PartyBuffId::Fly);
        case SpellId::Starburst:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::Projectile);
        case SpellId::Awaken:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyRestore);
        case SpellId::PoisonSpray:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::GroundPoint,
                PartySpellCastEffectKind::MultiProjectile);
        case SpellId::WaterResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::WaterResistance);
        case SpellId::IceBolt:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::WaterWalk:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::WaterWalk);
        case SpellId::RechargeItem:
            return makeBackendSpellRule(PartySpellCastTargetKind::InventoryItem, PartySpellCastEffectKind::UtilityUi);
        case SpellId::AcidBurst:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::EnchantItem:
            return makeBackendSpellRule(PartySpellCastTargetKind::InventoryItem, PartySpellCastEffectKind::UtilityUi);
        case SpellId::TownPortal:
            return makeBackendSpellRule(PartySpellCastTargetKind::UtilityUi, PartySpellCastEffectKind::UtilityUi);
        case SpellId::LloydsBeacon:
            return makeBackendSpellRule(PartySpellCastTargetKind::UtilityUi, PartySpellCastEffectKind::UtilityUi);
        // One ball that shatters where it strikes into its projectileCount shards (pin 016 of archive p11, OY-302).
        case SpellId::IceBlast:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::Projectile);
        case SpellId::Stun:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::Slow:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::EarthResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::EarthResistance);
        case SpellId::DeadlySwarm:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::StoneSkin:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Stoneskin);
        case SpellId::Blades:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::StoneToFlesh:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::CharacterOrWorldTarget,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::RockBlast:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::Projectile);
        case SpellId::Telekinesis:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::TelekinesisTarget,
                PartySpellCastEffectKind::Telekinesis);
        case SpellId::DeathBlossom:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::Projectile);
        case SpellId::MassDistortion:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::DetectLife:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::DetectLife);
        case SpellId::Bless:
            return makeBackendSpellRule(
                mastery == SkillMastery::Normal
                    ? PartySpellCastTargetKind::Character
                    : PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::CharacterBuff);
        case SpellId::Fate:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::ActorOrCharacter,
                PartySpellCastEffectKind::ActorEffect);
        case SpellId::TurnUndead:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::RemoveCurse:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::Preservation:
            return makeBackendSpellRule(
                mastery == SkillMastery::Master || mastery == SkillMastery::Grandmaster
                    ? PartySpellCastTargetKind::None
                    : PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterBuff);
        case SpellId::Heroism:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Heroism);
        case SpellId::SpiritLash:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::RaiseDead:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::SharedLife:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyRestore);
        case SpellId::Resurrection:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::Telepathy:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::RemoveFear:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::MindResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::MindResistance);
        case SpellId::MindBlast:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Charm:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::CureParalysis:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::Berserk:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::MassFear:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::CureInsanity:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::PsychicShock:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Enslave:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::CureWeakness:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::Heal:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::BodyResistance:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::BodyResistance);
        case SpellId::Harm:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Regeneration:
            return makeBackendSpellRule(PartySpellCastTargetKind::Character, PartySpellCastEffectKind::CharacterBuff);
        case SpellId::CurePoison:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::Hammerhands:
            return makeBackendSpellRule(
                mastery == SkillMastery::Grandmaster
                    ? PartySpellCastTargetKind::None
                    : PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterBuff);
        case SpellId::CureDisease:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterRestore);
        case SpellId::ProtectionFromMagic:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::ProtectionFromMagic);
        case SpellId::FlyingFist:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::PowerCure:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyRestore);
        case SpellId::LightBolt:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::DestroyUndead:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::DispelMagic:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::Paralyze:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::SummonWisp:
        case SpellId::SummonBeast:
        case SpellId::SummonFiend:
        case SpellId::SummonWardAlly:
        case SpellId::SummonMendAlly:
        case SpellId::SummonEmpowerAlly:
        case SpellId::SummonSwap:
        case SpellId::SummonSpiritLink:
        case SpellId::SummonBulwark:
        case SpellId::SummonSacrificeAlly:
        case SpellId::SummonConjureSwarm:
        case SpellId::SummonGreaterSummoning:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::RunesThunderBolt:
            // The Jarl's thrown hammer: a class ability's missile at one monster (ClassAbilityCasts.h).
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::FuryCleave:
        case SpellId::FurySecondWind:
        case SpellId::FuryFrenzy:
        case SpellId::RunesThunderclap:
        case SpellId::RunesThunderRune:
        case SpellId::FuryTerrify:
        case SpellId::FuryWhirlwind:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::DayOfGods:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::DayOfGods);
        case SpellId::PrismaticLight:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::DayOfProtection:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::BodyResistance);
        case SpellId::HourOfPower:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Heroism);
        case SpellId::Sunray:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::DivineIntervention:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyRestore);
        case SpellId::Reanimate:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::ActorOrCharacter,
                PartySpellCastEffectKind::ActorEffect);
        case SpellId::ToxicCloud:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::VampiricWeapon:
            return makeBackendSpellRule(PartySpellCastTargetKind::InventoryItem, PartySpellCastEffectKind::UtilityUi);
        case SpellId::ShrinkingRay:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::Shrapmetal:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::GroundPoint,
                PartySpellCastEffectKind::MultiProjectile);
        case SpellId::ControlUndead:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::PainReflection:
            return makeBackendSpellRule(
                mastery == SkillMastery::Master || mastery == SkillMastery::Grandmaster
                    ? PartySpellCastTargetKind::None
                    : PartySpellCastTargetKind::Character,
                PartySpellCastEffectKind::CharacterBuff);
        case SpellId::DarkGrasp:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::DragonBreath:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Armageddon:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::SoulDrinker:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::Glamour:
            // Party-wide (OpenYAMM, user 2026-11-04; MM8 and MAW target one member): the party's best merchant trades
            // for everyone, so a single target only mattered when it was the wrong one.
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::CharacterBuff);
        case SpellId::TravelersBoon:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::PartyBuff);
        case SpellId::Blind:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::DarkfireBolt:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Lifedrain:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::Levitate:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                PartyBuffId::Levitate);
        case SpellId::VampireCharm:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        case SpellId::Mistform:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::CharacterBuff);
        case SpellId::Fear:
            return makeBackendSpellRule(
                mastery == SkillMastery::Grandmaster
                    ? PartySpellCastTargetKind::None
                    : PartySpellCastTargetKind::Actor,
                mastery == SkillMastery::Grandmaster
                    ? PartySpellCastEffectKind::AreaEffect
                    : PartySpellCastEffectKind::ActorEffect);
        case SpellId::FlameBlast:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::Flight:
            return makeBackendSpellRule(
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::PartyBuff,
                pParty != nullptr && castsFleetFoot(*pParty, spellId) ? PartyBuffId::FleetFoot : PartyBuffId::Fly);
        case SpellId::WingBuffet:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        // Arcane Magic (ArcaneSpellRules.h).
        case SpellId::ArcaneMagicArrow:
        case SpellId::ArcaneMissiles:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::Projectile);
        case SpellId::ArcaneWardingRune:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::AreaEffect);
        case SpellId::ArcaneTimeStop:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::ArcaneForceWave:
        case SpellId::ArcaneManaStorm:
            return makeBackendSpellRule(PartySpellCastTargetKind::None, PartySpellCastEffectKind::AreaEffect);
        case SpellId::ArcaneSilence:
        case SpellId::ArcaneMark:
        case SpellId::ArcanePowerDraw:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::ActorEffect);
        // Spell Reaver is aimed at a monster and bursts round it.
        case SpellId::ArcaneSpellReaver:
            return makeBackendSpellRule(PartySpellCastTargetKind::Actor, PartySpellCastEffectKind::AreaEffect);
        case SpellId::ArcaneCage:
            return makeBackendSpellRule(PartySpellCastTargetKind::GroundPoint, PartySpellCastEffectKind::AreaEffect);
        default:
            return std::nullopt;
    }
}

// Standard's Heal: 5 HP plus 2, 3, 4 or 5 per point of Body Magic by mastery.
int standardHealAmount(SkillMastery mastery, uint32_t skillLevel)
{
    const int perPoint = mastery == SkillMastery::Grandmaster ? 5
        : mastery == SkillMastery::Master                     ? 4
        : mastery == SkillMastery::Expert                     ? 3
                                                              : 2;
    return 5 + perPoint * static_cast<int>(skillLevel);
}

int standardPowerCureAmount(uint32_t skillLevel)
{
    return 10 + 5 * static_cast<int>(skillLevel);
}

// What Shared Life adds to the hit points it shares out.
int standardSharedLifeAmount(SkillMastery skillMastery, uint32_t skillLevel)
{
    return (skillMastery == SkillMastery::Grandmaster ? 4 : 3) * static_cast<int>(skillLevel);
}

// A rolled damage spell's damage after the caster's own share: Hesper's item effects (item_effects spell_damage_pct),
// its Berserker's Seed while a hostile is in melee reach (DECISIONS H-91), the world's Hum
// (Party::spellDamagePercentFor, 100 without one) and the map's (IGameplayWorldRuntime::spellDamagePercent: a solo
// run in Darzog's Tower deals half). Every cast's roll comes here: spells, scrolls and wands.
int casterSpellDamage(const Party &party, const Character &caster, int damage, int mapPercent, int spellPercent)
{
    if (spellPercent != 100)
    {
        damage = int(std::min<int64_t>(INT_MAX, int64_t(damage) * spellPercent / 100));
    }
    const int percent = caster.spellDamagePercent
        + (caster.implantBerserkActive ? int(std::lround(caster.implantBerserkDamagePercent)) : 0);
    if (percent != 0)
    {
        damage = int(std::clamp<int64_t>(damage + int64_t(damage) * percent / 100, 0, INT_MAX));
    }
    const int humPercent = party.spellDamagePercentFor(caster);
    damage = humPercent < 100 ? int(int64_t(damage) * humPercent / 100) : damage;
    return MapRuntimeRestrictions::scaledSpellDamage(damage, mapPercent);
}

bool resolveSpellSkill(
    const Character &caster,
    uint32_t spellId,
    const PartySpellCastRequest &request,
    uint32_t &skillLevel,
    SkillMastery &skillMastery)
{
    if (request.skillLevelOverride > 0 && request.skillMasteryOverride != SkillMastery::None)
    {
        skillLevel = request.skillLevelOverride;
        skillMastery = request.skillMasteryOverride;
        return true;
    }

    const std::optional<std::string> skillName = resolveMagicSkillName(spellId);

    if (!skillName)
    {
        return false;
    }

    const CharacterSkill *pSkill = caster.findSkill(*skillName);

    if (pSkill == nullptr || pSkill->mastery == SkillMastery::None)
    {
        return false;
    }

    const int bonusLevel = caster.skillBonus(*skillName);
    skillLevel = std::max(0, static_cast<int>(pSkill->level) + bonusLevel);
    skillMastery = pSkill->mastery;
    return skillLevel > 0;
}

bx::Vec3 resolveActorTargetPoint(const GameplayRuntimeActorState &actor)
{
    return {
        actor.preciseX,
        actor.preciseY,
        actor.preciseZ + actor.targetHeight
    };
}

float resolvePartyBuffDurationSeconds(uint32_t spellId, uint32_t skillLevel, SkillMastery mastery)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::TorchLight:
        case SpellId::WizardEye:
        case SpellId::Fly:
        case SpellId::DetectLife:
        case SpellId::ProtectionFromMagic:
        case SpellId::GuardianAngel:
        case SpellId::Glamour:
            return secondsFromHours(static_cast<float>(skillLevel));
        case SpellId::Invisibility:
            return mastery >= SkillMastery::Grandmaster
                ? secondsFromHours(static_cast<float>(skillLevel))
                : secondsFromMinutes(static_cast<float>(10 * skillLevel));
        case SpellId::FireResistance:
        case SpellId::AirResistance:
        case SpellId::WaterResistance:
        case SpellId::EarthResistance:
        case SpellId::MindResistance:
        case SpellId::BodyResistance:
            return secondsFromHours(static_cast<float>(skillLevel));
        case SpellId::WaterWalk:
        case SpellId::FeatherFall:
            if (mastery == SkillMastery::Normal)
            {
                return secondsFromMinutes(static_cast<float>(5 * skillLevel));
            }

            if (mastery == SkillMastery::Expert)
            {
                return secondsFromMinutes(static_cast<float>(10 * skillLevel));
            }

            return secondsFromHours(static_cast<float>(skillLevel));
        case SpellId::Haste:
            if (mastery == SkillMastery::Expert)
            {
                return secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(skillLevel));
            }

            if (mastery == SkillMastery::Master)
            {
                return secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(3 * skillLevel));
            }

            return secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(4 * skillLevel));
        case SpellId::Shield:
        case SpellId::StoneSkin:
        case SpellId::Heroism:
            if (mastery == SkillMastery::Expert)
            {
                return secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel));
            }

            if (mastery == SkillMastery::Master)
            {
                return secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * skillLevel));
            }

            return secondsFromHours(static_cast<float>(skillLevel + 1));
        case SpellId::Immolation:
            return mastery == SkillMastery::Grandmaster
                ? secondsFromMinutes(static_cast<float>(10 * skillLevel))
                : secondsFromMinutes(static_cast<float>(skillLevel));
        case SpellId::Levitate:
            return mastery == SkillMastery::Expert
                ? secondsFromMinutes(static_cast<float>(10 * skillLevel))
                : mastery == SkillMastery::Master
                ? secondsFromHours(static_cast<float>(skillLevel))
                : secondsFromHours(static_cast<float>(3 * skillLevel));
        case SpellId::DayOfGods:
            return mastery == SkillMastery::Expert
                ? secondsFromHours(static_cast<float>(3 * skillLevel))
                : mastery == SkillMastery::Master
                ? secondsFromHours(static_cast<float>(4 * skillLevel))
                : secondsFromHours(static_cast<float>(5 * skillLevel));
        case SpellId::DayOfProtection:
            return mastery == SkillMastery::Master
                ? secondsFromHours(static_cast<float>(4 * skillLevel))
                : secondsFromHours(static_cast<float>(5 * skillLevel));
        case SpellId::HourOfPower:
            return mastery == SkillMastery::Master
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * 4 * skillLevel))
                : secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * 5 * skillLevel));
        case SpellId::TravelersBoon:
            return mastery == SkillMastery::Expert
                ? secondsFromMinutes(static_cast<float>(30 * skillLevel))
                : mastery == SkillMastery::Master
                ? secondsFromHours(static_cast<float>(skillLevel))
                : secondsFromHours(static_cast<float>(2 * skillLevel));
        case SpellId::Flight:
            return mastery == SkillMastery::Grandmaster
                ? secondsFromHours(24.0f)
                : secondsFromHours(static_cast<float>(skillLevel));
        default:
            return 0.0f;
    }
}

int resolvePartyBuffPower(uint32_t spellId, uint32_t skillLevel, SkillMastery mastery)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::TorchLight:
            return mastery == SkillMastery::Normal ? 2 : mastery == SkillMastery::Expert ? 3 : 4;
        case SpellId::FireResistance:
        case SpellId::AirResistance:
        case SpellId::WaterResistance:
        case SpellId::EarthResistance:
        case SpellId::MindResistance:
        case SpellId::BodyResistance:
            return mastery == SkillMastery::Normal
                ? static_cast<int>(skillLevel)
                : mastery == SkillMastery::Expert
                ? static_cast<int>(2 * skillLevel)
                : mastery == SkillMastery::Master
                ? static_cast<int>(3 * skillLevel)
                : static_cast<int>(4 * skillLevel);
        case SpellId::StoneSkin:
        case SpellId::Heroism:
            return static_cast<int>(skillLevel) + 5;
        case SpellId::ProtectionFromMagic:
            return static_cast<int>(skillLevel);
        case SpellId::DayOfGods:
            return mastery == SkillMastery::Expert
                ? static_cast<int>(3 * skillLevel + 10)
                : mastery == SkillMastery::Master
                ? static_cast<int>(4 * skillLevel + 10)
                : static_cast<int>(5 * skillLevel + 10);
        case SpellId::DayOfProtection:
            return mastery == SkillMastery::Master
                ? static_cast<int>(4 * skillLevel)
                : static_cast<int>(5 * skillLevel);
        case SpellId::HourOfPower:
            return static_cast<int>(skillLevel) + 5;
        case SpellId::Immolation:
            return static_cast<int>(skillLevel);
        case SpellId::Glamour:
            return mastery == SkillMastery::Grandmaster
                ? static_cast<int>(3 * skillLevel)
                : static_cast<int>(2 * skillLevel);
        default:
            return 0;
    }
}

// A scroll read in a solo run: its buffs last a game day (the user, 2026-11-16), whatever the spell's own time.
std::optional<float> soloScrollBuffSeconds(const Party &party, const PartySpellCastRequest &request)
{
    if (!request.fromScroll || !party.soloRun())
    {
        return std::nullopt;
    }

    return secondsFromHours(24.0f);
}

// `durationOverride` replaces every part's time (a solo run's scroll).
void applyCompositePartyBuff(
    Party &party,
    uint32_t spellId,
    uint32_t skillLevel,
    SkillMastery mastery,
    uint32_t casterMemberIndex,
    std::optional<float> durationOverride)
{
    const float durationSeconds =
        durationOverride.value_or(resolvePartyBuffDurationSeconds(spellId, skillLevel, mastery));
    const int power = resolvePartyBuffPower(spellId, skillLevel, mastery);

    switch (spellIdFromValue(spellId))
    {
        case SpellId::DayOfProtection:
            party.applyPartyBuff(PartyBuffId::BodyResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::MindResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::FireResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::WaterResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::AirResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::EarthResistance, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::FeatherFall, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::WizardEye, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            break;
        case SpellId::HourOfPower:
        {
            const float hasteDurationSeconds = durationOverride.value_or(mastery == SkillMastery::Master
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(3 * 4 * skillLevel))
                : secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(4 * 5 * skillLevel)));
            party.applyPartyBuff(PartyBuffId::Heroism, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::Shield, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::Stoneskin, durationSeconds, power, spellId, skillLevel, mastery, casterMemberIndex);

            if (!anyPartyMemberWeak(party))
            {
                party.applyPartyBuff(
                    PartyBuffId::Haste,
                    hasteDurationSeconds,
                    0,
                    spellId,
                    skillLevel,
                    mastery,
                    casterMemberIndex);
            }

            // The hirelings too (Party::combatantCount).
            for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
            {
                party.applyCharacterBuff(
                    memberIndex,
                    CharacterBuffId::Bless,
                    durationSeconds,
                    power,
                    spellIdValue(SpellId::Bless),
                    static_cast<uint32_t>(power),
                    mastery,
                    casterMemberIndex);
            }
            break;
        }
        case SpellId::TravelersBoon:
        {
            party.applyPartyBuff(PartyBuffId::TorchLight, durationSeconds, 3, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::WizardEye, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::FeatherFall, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            break;
        }
        case SpellId::Levitate:
        {
            party.applyPartyBuff(PartyBuffId::Levitate, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::WaterWalk, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            party.applyPartyBuff(PartyBuffId::FeatherFall, durationSeconds, 0, spellId, skillLevel, mastery, casterMemberIndex);
            break;
        }
        default:
            break;
    }
}

float resolveCharacterBuffDurationSeconds(uint32_t spellId, uint32_t skillLevel, SkillMastery mastery)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::Bless:
            return mastery == SkillMastery::Normal
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel))
                : mastery == SkillMastery::Expert
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel))
                : mastery == SkillMastery::Master
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * skillLevel))
                : secondsFromHours(1.0f + static_cast<float>(skillLevel));
        case SpellId::Fate:
            return secondsFromMinutes(5.0f);
        case SpellId::Preservation:
            return mastery == SkillMastery::Expert
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel))
                : mastery == SkillMastery::Master
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel))
                : mastery == SkillMastery::Grandmaster
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * skillLevel))
                : secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * skillLevel));
        case SpellId::FireAura:
            return secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));
        case SpellId::Regeneration:
        case SpellId::Hammerhands:
            return secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));
        case SpellId::VampiricWeapon:
            return mastery == SkillMastery::Grandmaster
                ? secondsFromHours(24.0f * 365.0f)
                : secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));
        case SpellId::Glamour:
            return mastery == SkillMastery::Grandmaster
                ? secondsFromHours(static_cast<float>(2 * std::max<uint32_t>(1, skillLevel)))
                : mastery == SkillMastery::Master
                ? secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)))
                : secondsFromMinutes(static_cast<float>(5 * std::max<uint32_t>(1, skillLevel)));
        case SpellId::PainReflection:
            return mastery == SkillMastery::Grandmaster
                ? secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(15 * skillLevel))
                : secondsFromHours(1.0f) + secondsFromMinutes(static_cast<float>(5 * skillLevel));
        case SpellId::Mistform:
            return secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));
        default:
            return secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));
    }
}

int resolveCharacterBuffPower(uint32_t spellId, uint32_t skillLevel, SkillMastery mastery)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::Bless:
            return 5 + static_cast<int>(skillLevel);
        case SpellId::Fate:
            return mastery == SkillMastery::Normal
                ? 20 + static_cast<int>(skillLevel)
                : mastery == SkillMastery::Expert
                ? 20 + static_cast<int>(2 * skillLevel)
                : mastery == SkillMastery::Master
                ? 20 + static_cast<int>(4 * skillLevel)
                : 20 + static_cast<int>(6 * skillLevel);
        case SpellId::FireAura:
            return mastery == SkillMastery::Grandmaster
                ? static_cast<int>(3 * skillLevel + 3)
                : mastery == SkillMastery::Master
                ? static_cast<int>(2 * skillLevel + 3)
                : mastery == SkillMastery::Expert
                ? static_cast<int>(skillLevel + 3)
                : static_cast<int>(skillLevel + 1);
        case SpellId::Regeneration:
            return mastery == SkillMastery::Grandmaster
                ? 10
                : mastery == SkillMastery::Master
                ? 3
                : 1;
        case SpellId::Hammerhands:
        case SpellId::PainReflection:
            return static_cast<int>(skillLevel);
        case SpellId::VampiricWeapon:
            return mastery == SkillMastery::Grandmaster
                ? 100
                : mastery == SkillMastery::Master
                ? 75
                : mastery == SkillMastery::Expert
                ? 50
                : 33;
        case SpellId::Glamour:
            // MM8 casts (skill + 5) / 2 at every mastery (MM8-Rel.exe 0x42d544).
            return (static_cast<int>(skillLevel) + 5) / 2;
        case SpellId::Mistform:
            return 1;
        default:
            return static_cast<int>(skillLevel);
    }
}

bool applyCharacterRestoreSpell(
    Party &party,
    uint32_t spellId,
    size_t targetCharacterIndex,
    uint32_t skillLevel)
{
    switch (spellIdFromValue(spellId))
    {
        case SpellId::StoneToFlesh:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Petrified);
        case SpellId::RemoveCurse:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Cursed);
        case SpellId::RaiseDead:
            return party.reviveMember(targetCharacterIndex, std::max(1, static_cast<int>(skillLevel) * 5), true);
        case SpellId::Resurrection:
            return party.reviveMember(targetCharacterIndex, std::max(1, static_cast<int>(skillLevel) * 10), true);
        case SpellId::RemoveFear:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Fear);
        case SpellId::CureParalysis:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Paralyzed);
        case SpellId::CureInsanity:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Insane);
        case SpellId::CureWeakness:
            return party.clearMemberCondition(targetCharacterIndex, CharacterCondition::Weak);
        case SpellId::Heal:
            return party.healMember(targetCharacterIndex, 5 + static_cast<int>(2 * skillLevel));
        case SpellId::CurePoison:
        {
            const bool weak = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::PoisonWeak);
            const bool medium = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::PoisonMedium);
            const bool severe = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::PoisonSevere);
            return weak || medium || severe;
        }
        case SpellId::CureDisease:
        {
            const bool weak = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::DiseaseWeak);
            const bool medium = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::DiseaseMedium);
            const bool severe = party.clearMemberCondition(targetCharacterIndex, CharacterCondition::DiseaseSevere);
            return weak || medium || severe;
        }
        default:
            return false;
    }
}

bool isStoneToFleshWorldTarget(const GameplayWorldHit &hit)
{
    return hit.hasHit
        && hit.kind == GameplayWorldHitKind::EventTarget
        && hit.eventTarget.has_value()
        && hit.eventTarget->contextActionMetadata.has_value()
        && hit.eventTarget->contextActionMetadata->kind == "stone_to_flesh";
}

// The same pre-hit check for aiming, Battle Orders and the cast itself. A scroll passes its own skill.
std::optional<FingerOfDeathOdds> resolveFingerOfDeath(
    const Party &party, const IGameplayWorldRuntime &world, size_t actorIndex,
    const GameplayRuntimeActorState &actor, uint32_t rank, SkillMastery mastery)
{
    if (actor.isDead || actor.isInvisible || actor.currentHp <= 0 || !actor.hostileToParty
        || actor.petKind != SummonedPetKind::None
        || std::hypot(actor.preciseX - world.partyX(), actor.preciseY - world.partyY(),
               actor.preciseZ - world.partyFootZ()) - float(actor.radius) > world.partyHitReach())
    {
        return {};
    }

    const std::optional<GameplayPartyAttackActorFacts> aim = world.partyAttackActorFacts(actorIndex, false);
    const MonsterTable *pMonsters = world.monsterTable();
    const MonsterTable::MonsterStatsEntry *pStats = pMonsters ? pMonsters->findStatsById(actor.monsterId) : nullptr;
    if (!aim || !aim->lineOfSightToParty || pStats == nullptr)
    {
        return {};
    }

    const ActorRulesetFacts &facts = actor.rulesetFacts;
    if (pStats->hasKind(MonsterKind::Construct))
    {
        return FingerOfDeathOdds{};
    }

    const int level = facts.level > 0 ? facts.level : pStats->level;
    FingerOfDeathOdds odds = party.rules().combat.fingerOfDeathOdds(rank, mastery, level, pStats->darkResistance, facts);

    if (aim->protectedFromExecution || actor.npcId != 0 || actor.shield.raised || facts.bossAffix != 0
        || facts.unique || facts.risen || pStats->hasKind(MonsterKind::Undead)
        || pStats->hasKind(MonsterKind::Elemental)
        || pStats->hasKind(MonsterKind::Peasant) || !world.actorWardSourceNames(actorIndex).empty())
    {
        odds.skillChance = 0;
    }

    return odds;
}

// Why Raise Dead or Resurrection does nothing for the target: both bring back the dead and the eradicated (Raise Dead
// as far as the rules let its mastery) and wake the unconscious. Anyone else keeps their hit points, stone and zombies
// included, as in the original. A ruleset's Resurrection that heals (MAW's from the book) also takes the living.
// onlyWorstConditionKnown: a guest's try on another player's character, of which it knows the hit points and the one
// condition shown (GameMechanics::displayedCondition). Stone hides death there: the host decides on one with no hit
// points left.
std::optional<std::string> revivalRefusal(
    const Party &casterParty,
    SpellId spellId,
    SkillMastery mastery,
    bool healsTheLiving,
    bool onlyWorstConditionKnown,
    const Character &target)
{
    const auto has = [&target](CharacterCondition condition)
    {
        return target.conditions.test(size_t(condition));
    };

    if (spellId != SpellId::RaiseDead && spellId != SpellId::Resurrection)
    {
        return std::nullopt;
    }

    if (has(CharacterCondition::Eradicated))
    {
        return spellId == SpellId::RaiseDead && mastery < SkillMastery::Grandmaster
                && !casterParty.rules().spells.raiseDeadLiftsEradication(mastery)
            ? std::optional<std::string>(Engine::tr("Not skilled enough"))
            : std::nullopt;
    }

    const bool unconscious = has(CharacterCondition::Unconscious) || target.health <= 0;

    if (healsTheLiving || has(CharacterCondition::Dead)
        || (unconscious && (!has(CharacterCondition::Petrified) || onlyWorstConditionKnown)))
    {
        return std::nullopt;
    }

    return Engine::tr(TargetNotDeadText);
}

PartySpellCastResult makeFailure(
    uint32_t spellId,
    PartySpellCastStatus status,
    PartySpellCastTargetKind targetKind,
    PartySpellCastEffectKind effectKind,
    const std::string &statusText)
{
    PartySpellCastResult result = {};
    result.spellId = spellId;
    result.status = status;
    result.targetKind = targetKind;
    result.effectKind = effectKind;
    result.statusText = statusText;
    return result;
}
}

std::optional<FingerOfDeathOdds> PartySpellSystem::fingerOfDeathPreview(
    const Party &party, size_t casterMemberIndex, const IGameplayWorldRuntime &world, size_t actorIndex,
    const PartySpellCastRequest &request)
{
    const Character *pCaster = party.combatant(casterMemberIndex);
    GameplayRuntimeActorState actor;
    uint32_t rank = 0;
    SkillMastery mastery = SkillMastery::None;
    if (!pCaster || !resolveSpellSkill(*pCaster, spellIdValue(SpellId::FingerOfDeath), request, rank, mastery)
        || !world.actorRuntimeState(actorIndex, actor))
    {
        return {};
    }

    return resolveFingerOfDeath(party, world, actorIndex, actor, rank, mastery);
}

float PartySpellSystem::ringOfFireRadius(SkillMastery mastery)
{
    return PartyMeleeReachDistance * (mastery >= SkillMastery::Master ? 1.5f : 1.0f);
}

PartySpellCastResult PartySpellSystem::castSpell(
    Party &party,
    IGameplayWorldRuntime &worldRuntime,
    const SpellTable &spellTable,
    const PartySpellCastRequest &request)
{
    // A spell that casts as another (Casts As, SpellSchool.h): the base spell's cast, from the caster's skill in the
    // spell's own school, at its own cost and recovery, wearing its own name and look (request.ownSpellId).
    if (request.ownSpellId == 0 && castsAsAnotherSpell(request.spellId))
    {
        PartySpellCastRequest baseRequest = request;
        baseRequest.ownSpellId = request.spellId;
        baseRequest.spellId = castsAsSpellId(request.spellId);
        // The buffs and world effects of the cast wear the spell's own name and look; the mechanics keep the base id.
        party.setCastDisplaySpell(baseRequest.spellId, request.spellId);
        if (request.pTargetParty != nullptr)
        {
            request.pTargetParty->setCastDisplaySpell(baseRequest.spellId, request.spellId);
        }
        worldRuntime.setCastLookSpellId(request.spellId);
        PartySpellCastResult ownResult = castSpell(party, worldRuntime, spellTable, baseRequest);
        worldRuntime.setCastLookSpellId(0);
        party.setCastDisplaySpell(0, 0);
        if (request.pTargetParty != nullptr)
        {
            request.pTargetParty->setCastDisplaySpell(0, 0);
        }
        ownResult.spellId = request.spellId;
        return ownResult;
    }

    PartySpellCastResult result = {};
    result.spellId = request.spellId;
    // The spell the caster cast: its own id when it casts as request.spellId.
    const uint32_t ownSpellId = request.ownSpellId != 0 ? request.ownSpellId : request.spellId;
    // The party the spell's one target character is in: the caster's, or another player's in a co-op session.
    Party &targetParty = request.pTargetParty != nullptr ? *request.pTargetParty : party;

    // A combatant: an MM9 hireling casts its row's spells here too, at the row's skill and mastery and without mana
    // (spendMana false, GameplayActionController's hireling attack).
    Character *pCaster = party.combatant(request.casterMemberIndex);

    if (pCaster == nullptr)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::InvalidCaster,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr(SpellFailedText));
    }

    // In MM7's Shoals nobody casts from memory; scrolls and wands, which spend no mana, still work (OY-350).
    // MM8's Plane of Water is underwater too but allows casting, so this is the map's restriction, not its water.
    if (request.spendMana && !worldRuntime.allowsSpellcasting())
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr(spellcastingRefusalText(worldRuntime)));
    }

    if (spellIdFromValue(request.spellId) == SpellId::DivineIntervention
        && pCaster->equippedItemEffectFlags.contains("DisableDivineIntervention"))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Unsupported,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::PartyRestore,
            Engine::tr("Divine Intervention is blocked by equipped gear"));
    }

    const SpellEntry *pSpellEntry = spellTable.findById(static_cast<int>(request.spellId));
    // The cast's own row (name, rank, cost, recovery); the base spell's row (pSpellEntry) gives the rest.
    const SpellEntry *pOwnEntry = spellTable.findById(static_cast<int>(ownSpellId));

    if (pSpellEntry == nullptr || pOwnEntry == nullptr)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::InvalidSpell,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr(SpellFailedText));
    }

    // The Summoning school (the Summoner layer) beyond its two summons: a spell on the caster's pets without one,
    // Bulwark without a Beast and a second Greater Summoning between rests are refused before they cost anything.
    if (isSummoningSpell(request.spellId) && !isSummonerPetSpell(request.spellId))
    {
        const std::optional<std::string> refusal = summoningCastRefusal(party,
            SummoningSpellCast{.spellId = request.spellId, .casterMemberIndex = request.casterMemberIndex});

        if (refusal)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::Failed,
                PartySpellCastTargetKind::None,
                PartySpellCastEffectKind::AreaEffect,
                *refusal);
        }
    }

    // A class ability the rules do not offer (the Barbarian's Cleave and Frenzy in a MAW solo run, ClassAbilities.h).
    if (isClassAbilitySpell(request.spellId) && !ClassAbilities::offered(party.rules(), request.spellId))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::AreaEffect,
            Engine::tr("The talents take the place of {spell} in a solo run",
                {{"spell", Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell")}}));
    }

    // A null field (the world's Hum at 0 here): no spell is cast without a Null Damper II.
    if (party.castingBlockedFor(*pCaster))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Unsupported,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr("Your magic scatters in the null field"));
    }

    // The monster the request names, for rules that read it (MAW's class spells): its level and the crowd around it.
    int targetLevel = 0;
    int monstersNearTarget = 0;
    GameplayRuntimeActorState targetActor = {};

    if (request.targetActorIndex && worldRuntime.actorRuntimeState(*request.targetActorIndex, targetActor))
    {
        targetLevel = targetActor.rulesetFacts.level;

        for (const size_t nearIndex : worldRuntime.collectMapActorIndicesWithinRadius(targetActor.preciseX,
                 targetActor.preciseY, targetActor.preciseZ, 384.0f, false, targetActor.preciseX, targetActor.preciseY,
                 targetActor.preciseZ))
        {
            GameplayRuntimeActorState nearActor = {};
            monstersNearTarget += worldRuntime.actorRuntimeState(nearIndex, nearActor) && !nearActor.isDead ? 1 : 0;
        }
    }

    const auto castAtLevel = [&party, pCaster, targetLevel, monstersNearTarget](
                                 const SpellEntry &spellEntry, SkillMastery mastery, uint32_t level)
    {
        CharacterSpellCast cast = {};
        cast.targetLevel = targetLevel;
        cast.monstersNearTarget = monstersNearTarget;
        cast.pCaster = pCaster;
        cast.pItemTable = party.itemTable();
        cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
        cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
        cast.pSpell = &spellEntry;
        cast.mastery = mastery;
        cast.skillLevel = level;
        cast.partyCount = int(std::max<size_t>(1, party.members().size()));
        return cast;
    };
    // `critical` learns whether the roll was a critical hit.
    const int mapSpellDamagePercent = worldRuntime.spellDamagePercent();
    const auto rollSpellDamage = [&party, &castAtLevel, mapSpellDamagePercent, pOwnEntry](
                                     const SpellEntry &spellEntry, SkillMastery mastery, uint32_t level, bool &critical)
    {
        const CharacterSpellCast cast = castAtLevel(spellEntry, mastery, level);
        const int damage = party.rules().combat.rollSpellDamage(cast, &critical);
        return casterSpellDamage(party, *cast.pCaster, damage, mapSpellDamagePercent, pOwnEntry->partyDamagePercent);
    };

    const bool deferInvisibility = isSpellId(request.spellId, SpellId::CreateFood) || isSpellId(request.spellId, SpellId::FingerOfDeath)
        || isSpellId(request.spellId, SpellId::MoonRay) || isSpellId(request.spellId, SpellId::RaiseDead)
        || isSpellId(request.spellId, SpellId::Resurrection);

    if (!deferInvisibility && party.hasPartyBuff(PartyBuffId::Invisibility))
    {
        party.clearPartyBuff(PartyBuffId::Invisibility);
    }

    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;
    // A class spell the rules mark known at their own mastery step needs that step, not the table's; one needing none
    // casts without the school skill, at skill 0 and Novice, as the original engine casts any known spell.
    const std::optional<SkillMastery> classMastery = request.skillLevelOverride == 0
        ? party.rules().spells.classSpellMastery(*pCaster, ownSpellId)
        : std::nullopt;
    const bool unskilledClassSpell = classMastery == SkillMastery::None && pCaster->knowsSpell(ownSpellId);

    const bool skilled = resolveSpellSkill(*pCaster, ownSpellId, request, skillLevel, skillMastery);

    if (!skilled && unskilledClassSpell)
    {
        skillLevel = 0;
        skillMastery = SkillMastery::Normal;
    }
    else if (!skilled)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::NotSkilledEnough,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr("Not skilled enough"));
    }

    const std::optional<BackendSpellRule> rule = resolveBackendSpellRule(&party, request.spellId, skillMastery);

    if (!rule)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Unsupported,
            PartySpellCastTargetKind::None,
            PartySpellCastEffectKind::Unsupported,
            Engine::tr(SpellFailedText));
    }

    result.targetKind = rule->targetKind;
    result.effectKind = rule->effectKind;
    result.skillLevel = skillLevel;
    result.skillMastery = skillMastery;

    if (!request.bypassRequiredMastery && skillMastery < classMastery.value_or(pOwnEntry->requiredMastery))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::NotSkilledEnough,
            rule->targetKind,
            rule->effectKind,
            Engine::tr("Not skilled enough"));
    }

    CharacterSpellCast spellCast = {};
    spellCast.pCaster = pCaster;
    spellCast.pItemTable = party.itemTable();
    spellCast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    spellCast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    spellCast.pSpell = pSpellEntry;
    spellCast.mastery = skillMastery;
    spellCast.skillLevel = skillLevel;
    spellCast.partyCount = int(std::max<size_t>(1, party.members().size()));
    spellCast.fromScroll = request.fromScroll;
    const SpellRules &spellRules = party.rules().spells;
    const SpellMasteryNumbers spellNumbers = spellNumbersAtMastery(*pSpellEntry, skillMastery);
    // Cost and recovery are the cast's own row's.
    const SpellMasteryNumbers ownNumbers = spellNumbersAtMastery(*pOwnEntry, skillMastery);
    // A class ability is paid from the class bar, never from SP (ClassAbilities.h).
    result.manaCost = isClassAbilitySpell(request.spellId)
        ? 0u
        : static_cast<uint32_t>(spellRules.manaCost(spellCast, ownNumbers.manaCost));
    const int tableRecoveryTicks = ownNumbers.recoveryTicks;
    const int baseSpellRecoveryTicks = spellRules.recoveryTicks(spellCast, tableRecoveryTicks);
    // Arcane Missiles: the table's cost is a missile's. A party pays the volley at the cast; a solo hero channels it
    // in real time, paying each missile as it leaves (PartyMissileVolley). In turn-based combat it is a volley for
    // both, and the turn queue waits for its missiles.
    const bool arcaneMissiles = spellIdFromValue(request.spellId) == SpellId::ArcaneMissiles;
    const bool turnBasedWorld = worldRuntime.turnBasedActorMode() != ActorTurnBasedMode::RealTime;
    const bool missileChannel = arcaneMissiles && party.soloRun() && !turnBasedWorld;
    const uint32_t missileCount = std::max<uint32_t>(1, spellNumbers.projectileCount);
    const uint32_t manaPerMissile = result.manaCost;

    if (arcaneMissiles && !missileChannel)
    {
        result.manaCost *= missileCount;
    }

    if (missileChannel && pCaster->channelledSpellId == request.spellId)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            PartySpellCastTargetKind::Actor,
            PartySpellCastEffectKind::Projectile,
            Engine::tr("Already channelling"));
    }

    // A ruleset's heal for this spell (MAW's heal table), else Standard's.
    const std::optional<int> rulesetHeal = spellRules.healAmount(spellCast);
    int spellRecoveryTicks = baseSpellRecoveryTicks;
    // What the cast healed and how much of it went past full HP, for rules that reward overhealing (MAW).
    int healedTotal = 0;
    int overhealed = 0;
    // Power Draw's refund, shared out once the cast is paid for, so the caster's own cost can come back.
    int powerDrawRefundPoints = 0;
    const auto healTrackedIn = [&healedTotal, &overhealed](Party &healedParty, size_t memberIndex, int amount)
    {
        const Character *pMember = healedParty.member(memberIndex);

        if (pMember != nullptr && amount > 0)
        {
            healedTotal += amount;
            overhealed += std::max(0, amount - std::max(0, Party::effectiveMaximumHealth(*pMember) - pMember->health));
        }

        return healedParty.healMember(memberIndex, amount);
    };
    const auto healTracked = [&party, &healTrackedIn](size_t memberIndex, int amount)
    {
        return healTrackedIn(party, memberIndex, amount);
    };
    // The affected members are the caster's party's (its portraits react); another player's character is not one.
    const auto noteAffectedTarget = [&party, &targetParty, &request, &result]()
    {
        if (&targetParty == &party && request.targetCharacterIndex)
        {
            appendAffectedCharacterIndex(result.affectedCharacterIndices, *request.targetCharacterIndex);
        }
    };

    if (spellIdFromValue(request.spellId) == SpellId::DispelMagic)
    {
        spellRecoveryTicks = std::max(0, spellRecoveryTicks - static_cast<int>(skillLevel));
    }
    else if (spellIdFromValue(request.spellId) == SpellId::DivineIntervention)
    {
        spellRecoveryTicks = std::max(0, 5 * static_cast<int>(skillLevel));
    }

    result.recoverySeconds = ticksToRecoverySeconds(spellRecoveryTicks);
    const float failureRecoverySeconds = ticksToRecoverySeconds(baseSpellRecoveryTicks) * SpellFailureRecoveryScale;
    const auto makeFailureWithRecovery =
        [&](PartySpellCastStatus status,
            PartySpellCastTargetKind targetKind,
            PartySpellCastEffectKind effectKind,
            const std::string &statusText) -> PartySpellCastResult
        {
            PartySpellCastResult failure = makeFailure(request.spellId, status, targetKind, effectKind, statusText);
            failure.skillLevel = skillLevel;
            failure.skillMastery = skillMastery;
            failure.recoverySeconds = failureRecoverySeconds;

            if (request.applyRecovery && failureRecoverySeconds > 0.0f)
            {
                party.applyRecoveryToMember(request.casterMemberIndex, failureRecoverySeconds);
            }

            return failure;
        };

    const auto spellCommitted = [&worldRuntime, &party, &request, ownSpellId]()
    {
        if (worldRuntime.observes(ModHook::SpellCast) && !party.isHirelingCombatant(request.casterMemberIndex)
            && worldRuntime.eventRuntimeState() != nullptr)
        {
            ModGameplayEvent event = {};
            event.hook = ModHook::SpellCast;
            event.member = uint32_t(request.casterMemberIndex);
            event.spellId = ownSpellId;
            worldRuntime.eventRuntimeState()->pendingModEvents.push_back(event);
        }
    };

    // A scroll's buff the rules hold as an aura of the place (MAW).
    if (request.fromScroll && spellRules.castSourceBuff(party, request.spellId, BuffSource::Scroll))
    {
        result.manaCost = 0;
        result.status = PartySpellCastStatus::Succeeded;
        appendAllPartyMemberIndices(party, result.affectedCharacterIndices);

        if (request.applyRecovery && result.recoverySeconds > 0.0f)
        {
            party.applyRecoveryToMember(request.casterMemberIndex, result.recoverySeconds);
        }

        spellCommitted();
        return result;
    }

    // A member's own buff cast under rules that make buffs auras (MAW) toggles the aura and spends no mana.
    if (request.spendMana && request.skillLevelOverride == 0 && !request.bypassRequiredMastery)
    {
        // The rules may refuse to hold one (MAW: a focused caster's Immolation that would cost more than their full
        // mana as a cast); letting an aura go is never refused.
        if (spellRules.castsAsAura(party, request.casterMemberIndex, request.spellId))
        {
            if (const std::optional<std::string> refusal =
                    spellRules.castRefusal(party, request.casterMemberIndex, request.spellId))
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::NotEnoughSpellPoints,
                    rule->targetKind,
                    rule->effectKind,
                    *refusal);
            }
        }

        if (const std::optional<AuraCastResult> aura =
                spellRules.castAura(party, request.casterMemberIndex, request.spellId))
        {
            if (*aura == AuraCastResult::NotEnoughMana)
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::NotEnoughSpellPoints,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr("Not enough mana to hold {spell}",
                        {{"spell", Engine::localize(spellRules.spellName(*pCaster, *pOwnEntry), "spell")}}));
            }

            spellRules.updateAuras(party, 0.0f);
            result.manaCost = 0;
            result.status = PartySpellCastStatus::Succeeded;
            result.statusText = *aura == AuraCastResult::Held
                ? Engine::tr("{spell} held by {name}",
                    {{"spell", Engine::localize(spellRules.spellName(*pCaster, *pOwnEntry), "spell")},
                      {"name", pCaster->displayName()}})
                : Engine::tr("{spell} released",
                      {{"spell", Engine::localize(spellRules.spellName(*pCaster, *pOwnEntry), "spell")}});

            // Letting an aura go takes no time (SP:2851-2858 sets no recovery).
            if (*aura == AuraCastResult::Released)
            {
                result.recoverySeconds = 0.0f;
            }

            if (request.applyRecovery && result.recoverySeconds > 0.0f)
            {
                party.applyRecoveryToMember(request.casterMemberIndex, result.recoverySeconds);
            }

            spellCommitted();
            return result;
        }
    }

    // A spell the caster cast too lately (its spells.txt cooldown, SpellCooldowns.h): refused, at no cost.
    if (const float cooldownLeft = spellCooldownRemaining(*pCaster, request.spellId);
        request.spendMana && cooldownLeft > 0.0f)
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            rule->targetKind,
            rule->effectKind,
            Engine::tr("{spell} is ready again in {seconds} s",
                {{"spell", Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell")},
                    {"seconds", int(std::ceil(cooldownLeft))}}));
    }

    // A class ability's effect still running, Frenzy holding the bar, or a bar that cannot pay (ClassAbilities.h).
    if (request.spendMana && isClassAbilitySpell(request.spellId))
    {
        if (const std::optional<std::string> refusal = ClassAbilities::castRefusal(*pCaster, request.spellId,
                Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell")))
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NotEnoughSpellPoints,
                rule->targetKind,
                rule->effectKind,
                *refusal);
        }
    }

    // Second Wind at full health heals nothing: refused before its bar is spent.
    if (isClassAbilitySpell(request.spellId))
    {
        if (const std::optional<std::string> refusal = ClassAbilities::healthRefusal(
                *pCaster, request.spellId, party.reachableMaximumHealth(request.casterMemberIndex)))
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                *refusal);
        }
    }

    // A Whirlwind under way takes no spell (ClassAbilities::spinRefusal); its own class abilities refused it above.
    if (const std::optional<std::string> spinning = ClassAbilities::spinRefusal(*pCaster))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            rule->targetKind,
            rule->effectKind,
            *spinning);
    }

    if (request.spendMana)
    {
        if (const std::optional<std::string> refusal =
                spellRules.castRefusal(party, request.casterMemberIndex, request.spellId))
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NotEnoughSpellPoints,
                rule->targetKind,
                rule->effectKind,
                *refusal);
        }
    }

    if (request.spendMana && !party.canSpendSpellPoints(request.casterMemberIndex, static_cast<int>(result.manaCost)))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::NotEnoughSpellPoints,
            rule->targetKind,
            rule->effectKind,
            Engine::tr("Not enough spell points"));
    }

    bx::Vec3 targetPoint = {0.0f, 0.0f, 0.0f};
    const SpellId spellId = spellIdFromValue(request.spellId);
    // Sunray indoors where the rules allow it (MAW), at any hour; outdoors it keeps its daylight check.
    const bool sunrayIndoors =
        spellId == SpellId::Sunray && spellsIndoors(worldRuntime) && party.rules().spells.sunrayWorksIndoors();
    const std::optional<std::string> worldAvailabilityFailure = sunrayIndoors
        ? std::nullopt
        : spellWorldAvailabilityFailure(party, spellId, worldRuntime);

    if (worldAvailabilityFailure.has_value())
    {
        return makeFailureWithRecovery(
            PartySpellCastStatus::Failed,
            rule->targetKind,
            rule->effectKind,
            *worldAvailabilityFailure);
    }

    // Thunder Bolt's hammer flies at one living hostile monster within its reach (ClassAbilities::targetRange), never at
    // a point: none there, it is refused before it costs anything (its battle order waits, castableOrderSpell). With no
    // monster chosen yet the cast asks for one (NeedActorTarget below), unless it is a quick cast at the aim.
    if (spellId == SpellId::RunesThunderBolt && (request.targetActorIndex || request.quickCast))
    {
        GameplayRuntimeActorState actor = {};
        const float range = ClassAbilities::targetRange(*pCaster, request.spellId);
        const bool inReach = request.targetActorIndex
            && worldRuntime.actorRuntimeState(*request.targetActorIndex, actor) && !actor.isDead && !actor.isInvisible
            && actor.hostileToParty
            && std::hypot(actor.preciseX - worldRuntime.partyX(), actor.preciseY - worldRuntime.partyY(),
                   actor.preciseZ - worldRuntime.partyFootZ()) - float(actor.radius)
                <= range;

        if (!inReach)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr("No monster within reach of {spell}",
                    {{"spell", Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell")}}));
        }
    }

    // Thunderclap strikes only the hostile monsters in its cone along the view: none there, it is refused before it
    // costs anything, as Thunder Bolt is (its battle order waits, castableOrderSpell).
    if (spellId == SpellId::RunesThunderclap
        && !thunderclapFindsMonster(*pCaster, worldRuntime, worldRuntime.partyX(), worldRuntime.partyY(),
            worldRuntime.partyFootZ(),
            request.hasViewTransform ? request.viewYawRadians : worldRuntime.gameplayCameraYawRadians()))
    {
        return makeFailure(
            request.spellId,
            PartySpellCastStatus::Failed,
            rule->targetKind,
            rule->effectKind,
            Engine::tr("No monster within reach of {spell}",
                {{"spell", Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell")}}));
    }

    std::optional<FingerOfDeathOdds> finger;
    if (spellId == SpellId::FingerOfDeath && request.targetActorIndex)
    {
        finger = resolveFingerOfDeath(party, worldRuntime, *request.targetActorIndex, targetActor,
            skillLevel, skillMastery);
        if (!finger)
        {
            return makeFailure(request.spellId, PartySpellCastStatus::Failed,
                rule->targetKind, rule->effectKind, Engine::tr(NoValidTargetText));
        }
    }

    if (rule->targetKind == PartySpellCastTargetKind::Actor)
    {
        if (!request.targetActorIndex)
        {
            if (request.quickCast
                && rule->effectKind == PartySpellCastEffectKind::Projectile
                && request.hasTargetPoint)
            {
                targetPoint = {request.targetX, request.targetY, request.targetZ};
            }
            else
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::NeedActorTarget,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(NoValidTargetText));
            }
        }
        else
        {
            GameplayRuntimeActorState actor = {};

            if (!worldRuntime.actorRuntimeState(*request.targetActorIndex, actor)
                || actor.isDead
                || actor.isInvisible)
            {
                return makeFailureWithRecovery(
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(SpellFailedText));
            }

            targetPoint = resolveActorTargetPoint(actor);

            // A missile aims higher on the target when a slope or ridge edge blocks the line to its usual point.
            if (rule->effectKind == PartySpellCastEffectKind::Projectile)
            {
                if (const std::optional<GameplayPartyAttackActorFacts> facts =
                        worldRuntime.partyAttackActorFacts(*request.targetActorIndex, false);
                    facts && facts->lineOfSightToParty)
                {
                    targetPoint.z = actor.preciseZ + facts->targetHeight;
                }
            }
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::Character)
    {
        // A character target is a combatant: a spell on an MM9 hireling (a heal wakes it, a buff is its own).
        if (!request.targetCharacterIndex || targetParty.combatant(*request.targetCharacterIndex) == nullptr)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedCharacterTarget,
                rule->targetKind,
                rule->effectKind,
                Engine::tr("Need character target"));
        }

        // Refused at no cost: no spell points, no recovery, and a scroll goes back (targetRefused).
        if (const std::optional<std::string> refusal = revivalRefusal(party, spellId, skillMastery,
                rulesetHeal.has_value(), request.guestPreview && request.pTargetParty != nullptr,
                *targetParty.combatant(*request.targetCharacterIndex)))
        {
            PartySpellCastResult refused = makeFailure(
                request.spellId, PartySpellCastStatus::Failed, rule->targetKind, rule->effectKind, *refusal);
            refused.targetRefused = true;
            return refused;
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::CharacterOrWorldTarget)
    {
        const bool hasCharacterTarget =
            request.targetCharacterIndex && targetParty.combatant(*request.targetCharacterIndex) != nullptr;
        const bool hasWorldTarget =
            request.targetWorldHit.has_value() && isStoneToFleshWorldTarget(*request.targetWorldHit);

        if (!hasCharacterTarget && !hasWorldTarget)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedCharacterOrWorldTarget,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(NoValidTargetText));
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::ActorOrCharacter)
    {
        GameplayRuntimeActorState actor = {};
        const bool hasActorTarget =
            request.targetActorIndex && worldRuntime.actorRuntimeState(*request.targetActorIndex, actor);
        const bool hasCharacterTarget =
            request.targetCharacterIndex && targetParty.combatant(*request.targetCharacterIndex) != nullptr;

        if (!hasActorTarget && !hasCharacterTarget)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedActorOrCharacterTarget,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(NoValidTargetText));
        }

        if (hasActorTarget)
        {
            targetPoint = resolveActorTargetPoint(actor);
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::GroundPoint)
    {
        if (!request.hasTargetPoint)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedGroundPoint,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(NoValidTargetText));
        }

        targetPoint = resolveFallingSpellTargetPoint(
            worldRuntime, request.spellId, {request.targetX, request.targetY, request.targetZ});
    }
    else if (rule->targetKind == PartySpellCastTargetKind::InventoryItem)
    {
        if ((!request.targetInventoryGridX.has_value() || !request.targetInventoryGridY.has_value())
            && !request.targetEquipmentSlot.has_value())
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedInventoryItemTarget,
                rule->targetKind,
                rule->effectKind,
                Engine::tr("Select item target"));
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::TelekinesisTarget)
    {
        if (!request.telekinesisTarget.has_value())
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedTelekinesisTarget,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(NoValidTargetText));
        }

        if (!worldRuntime.canActivateTelekinesisTarget(*request.telekinesisTarget))
        {
            return makeFailureWithRecovery(
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(SpellFailedText));
        }
    }
    else if (rule->targetKind == PartySpellCastTargetKind::UtilityUi)
    {
        const TownPortalBlock townPortalBlocked =
            spellId == SpellId::TownPortal ? townPortalBlock(party, worldRuntime) : TownPortalBlock::None;

        // A map that forbids them (world.yml noTeleportMaps, the scene's allow_lloyds_beacon): no window opens.
        if (townPortalBlocked == TownPortalBlock::Map
            || (spellId == SpellId::LloydsBeacon && !worldRuntime.allowsLloydsBeacon()))
        {
            return makeFailureWithRecovery(
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(SpellFailedText));
        }

        if (spellId == SpellId::LloydsBeacon)
        {
            if (const std::optional<std::string> refusal = party.rules().monsters.lloydsBeaconRefusal())
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    *refusal);
            }
        }

        if (townPortalBlocked == TownPortalBlock::Enemies
            || (spellId == SpellId::LloydsBeacon && party.rules().monsters.teleportBlockedNearEnemies()
                && partyHasYellowAlert(worldRuntime)))
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                party.rules().monsters.teleportBlockedText(spellId == SpellId::TownPortal));
        }

        if (spellId == SpellId::TownPortal)
        {
            if (skillMastery < SkillMastery::Grandmaster
                && partyHasYellowAlert(worldRuntime))
            {
                return makeFailureWithRecovery(
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(SpellFailedText));
            }

            if (request.utilityAction == PartySpellUtilityActionKind::None)
            {
                // No success roll (the original games' skill x 10 %, user 2026-11-04): only hostiles nearby stop it.
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::NeedUtilityUi,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr("Need spell UI"));
            }
        }
        else if (spellId == SpellId::LloydsBeacon && request.utilityAction == PartySpellUtilityActionKind::None)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedUtilityUi,
                rule->targetKind,
                rule->effectKind,
                Engine::tr("Need spell UI"));
        }
        else if (request.utilityAction == PartySpellUtilityActionKind::None)
        {
            return makeFailure(
                request.spellId,
                PartySpellCastStatus::NeedUtilityUi,
                rule->targetKind,
                rule->effectKind,
                Engine::tr("Need spell UI"));
        }
    }

    int foodGain = 0;
    std::optional<int32_t> foodDay;

    if (spellId == SpellId::CreateFood)
    {
        if (party.rules().monsters.savesCanCostFood())
        {
            foodDay = ArcaneSpell::dailySpellDay(party.gameMinutes());

            if (!worldRuntime.isOpenAirMap() || foodDay == party.rulesetState().createdFoodDay)
            {
                return makeFailure(request.spellId, PartySpellCastStatus::Failed, rule->targetKind,
                    rule->effectKind, Engine::tr("Create Food works outdoors once per party each day."));
            }
        }

        const int multiplier = std::clamp(int(skillMastery), 1, 3);
        foodGain = 1 + int(skillLevel / 10) * multiplier - party.food();

        if (foodGain <= 0)
        {
            return makeFailure(request.spellId, PartySpellCastStatus::Failed, rule->targetKind,
                rule->effectKind, Engine::tr("You already have enough food."));
        }
    }

    if (deferInvisibility && party.hasPartyBuff(PartyBuffId::Invisibility))
    {
        party.clearPartyBuff(PartyBuffId::Invisibility);
    }

    // A cursed caster's roll, once the request has its target: a cast still asking for one rolls only when it is
    // repeated with the target (OY-141).
    if (request.spendMana
        && request.applyRecovery
        && request.skillLevelOverride == 0
        && !request.bypassRequiredMastery
        && spellIdFromValue(request.spellId) != SpellId::None
        && pCaster->conditions.test(static_cast<size_t>(CharacterCondition::Cursed)))
    {
        static thread_local std::mt19937 rng(std::random_device{}());

        if (std::uniform_int_distribution<int>(0, 99)(rng) < 50)
        {
            party.spendSpellPoints(request.casterMemberIndex, static_cast<int>(result.manaCost));
            return makeFailureWithRecovery(
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(SpellFailedText));
        }
    }

    bool castSucceeded = false;
    bool summoningCooldownReset = false;
    const float sourceX = worldRuntime.partyX();
    const float sourceY = worldRuntime.partyY();
    const float footZ = worldRuntime.partyFootZ();
    const float sourceZ = footZ + 96.0f;
    result.hasSourcePoint = true;
    result.sourceX = sourceX;
    result.sourceY = sourceY;
    result.sourceZ = sourceZ;
    const std::string &spellName = pSpellEntry->normalizedName;

    if (rule->effectKind == PartySpellCastEffectKind::PartyBuff)
    {
        // As in the original, a hostile that keeps the alert gem from green refuses it, whether or not it has seen the
        // party (OY-473).
        if (spellId == SpellId::Invisibility && !partyHasGreenAlert(worldRuntime))
        {
            return makeFailureWithRecovery(
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(HostileCreaturesNearbyText));
        }

        // MM9's Fleet Foot keeps MM9's numbers whatever the ruleset does with Fly.
        const bool fleetFoot = rule->partyBuffId == PartyBuffId::FleetFoot;
        const std::optional<float> soloScrollSeconds = soloScrollBuffSeconds(party, request);
        const float durationSeconds = soloScrollSeconds ? *soloScrollSeconds
            : fleetFoot
            ? fleetFootDurationSeconds(skillLevel, skillMastery)
            : spellRules.partyBuffSeconds(party, request.spellId, skillLevel, skillMastery, request.fromScroll)
                  .value_or(resolvePartyBuffDurationSeconds(request.spellId, skillLevel, skillMastery));
        const int power = fleetFoot
            ? fleetFootSpeedPercent(skillMastery)
            : resolvePartyBuffPower(request.spellId, skillLevel, skillMastery);

        if (spellId == SpellId::DayOfProtection
            || spellId == SpellId::HourOfPower
            || spellId == SpellId::TravelersBoon
            || spellId == SpellId::Levitate)
        {
            const auto applyTo = [&](Party &buffed)
            {
                applyCompositePartyBuff(
                    buffed,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    static_cast<uint32_t>(request.casterMemberIndex),
                    soloScrollSeconds);
            };
            applyTo(party);
            std::for_each(request.aidParties.begin(), request.aidParties.end(), [&](Party *pAid) { applyTo(*pAid); });
        }
        else
        {
            const auto applyTo = [&](Party &buffed)
            {
                buffed.applyPartyBuff(
                    rule->partyBuffId,
                    durationSeconds,
                    power,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    static_cast<uint32_t>(request.casterMemberIndex));
            };
            applyTo(party);
            std::for_each(request.aidParties.begin(), request.aidParties.end(), [&](Party *pAid) { applyTo(*pAid); });
        }

        worldRuntime.syncSpellMovementStatesFromPartyBuffs();
        castSucceeded = true;
        appendAllPartyMemberIndices(party, result.affectedCharacterIndices);
    }
    else if (rule->effectKind == PartySpellCastEffectKind::CharacterBuff)
    {
        // The party-wide forms reach the MM9 hirelings too (Party::combatantCount: the members alone elsewhere).
        const float durationSeconds = soloScrollBuffSeconds(party, request)
            .value_or(resolveCharacterBuffDurationSeconds(request.spellId, skillLevel, skillMastery));
        const int power = resolveCharacterBuffPower(request.spellId, skillLevel, skillMastery);
        auto applyBuffToMember =
            [&](size_t memberIndex, CharacterBuffId buffId)
            {
                party.applyCharacterBuff(
                    memberIndex,
                    buffId,
                    durationSeconds,
                    power,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    static_cast<uint32_t>(request.casterMemberIndex));
                castSucceeded = true;
                appendAffectedCharacterIndex(result.affectedCharacterIndices, memberIndex);
            };
        // A party-wide form: every combatant of the caster's party and of the other players' parties in reach.
        const auto applyBuffToEveryone =
            [&](CharacterBuffId buffId)
            {
                for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
                {
                    applyBuffToMember(memberIndex, buffId);
                }

                for (Party *pAid : request.aidParties)
                {
                    for (size_t memberIndex = 0; memberIndex < pAid->combatantCount(); ++memberIndex)
                    {
                        pAid->applyCharacterBuff(
                            memberIndex,
                            buffId,
                            durationSeconds,
                            power,
                            request.spellId,
                            skillLevel,
                            skillMastery,
                            static_cast<uint32_t>(request.casterMemberIndex));
                    }
                }
            };

        // The spell's one target, who may be another player's character (PartySpellCastRequest::pTargetParty).
        const auto applyBuffToTarget =
            [&](CharacterBuffId buffId)
            {
                targetParty.applyCharacterBuff(
                    *request.targetCharacterIndex,
                    buffId,
                    durationSeconds,
                    power,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    static_cast<uint32_t>(request.casterMemberIndex));
                castSucceeded = true;
                noteAffectedTarget();
            };

        if (spellId == SpellId::Bless)
        {
            if (skillMastery == SkillMastery::Normal)
            {
                applyBuffToTarget(CharacterBuffId::Bless);
            }
            else
            {
                applyBuffToEveryone(CharacterBuffId::Bless);
            }
        }
        else if (spellId == SpellId::Fate)
        {
            if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::Fate);
            }
            else if (request.targetActorIndex)
            {
                castSucceeded = worldRuntime.applyPartySpellToActor(
                    *request.targetActorIndex,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    power,
                    sourceX,
                    sourceY,
                    footZ,
                    static_cast<uint32_t>(request.casterMemberIndex),
                    false);
            }
        }
        else if (spellId == SpellId::Preservation)
        {
            if (skillMastery == SkillMastery::Master || skillMastery == SkillMastery::Grandmaster)
            {
                applyBuffToEveryone(CharacterBuffId::Preservation);
            }
            else if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::Preservation);
            }
        }
        else if (spellId == SpellId::Regeneration)
        {
            if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::Regeneration);
            }
        }
        else if (spellId == SpellId::FireAura)
        {
            if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::FireAura);
            }
        }
        else if (spellId == SpellId::Hammerhands)
        {
            if (skillMastery == SkillMastery::Grandmaster)
            {
                applyBuffToEveryone(CharacterBuffId::Hammerhands);
            }
            else if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::Hammerhands);
            }
        }
        else if (spellId == SpellId::VampiricWeapon)
        {
            if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::VampiricWeapon);
            }
        }
        else if (spellId == SpellId::PainReflection)
        {
            if (skillMastery == SkillMastery::Master || skillMastery == SkillMastery::Grandmaster)
            {
                applyBuffToEveryone(CharacterBuffId::PainReflection);
            }
            else if (request.targetCharacterIndex)
            {
                applyBuffToTarget(CharacterBuffId::PainReflection);
            }
        }
        else if (spellId == SpellId::Mistform)
        {
            applyBuffToMember(request.casterMemberIndex, CharacterBuffId::Mistform);
        }
        else if (spellId == SpellId::Glamour)
        {
            for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
            {
                applyBuffToMember(memberIndex, CharacterBuffId::Glamour);
            }
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::CharacterRestore)
    {
        if (spellId == SpellId::StoneToFlesh
            && request.targetWorldHit.has_value()
            && isStoneToFleshWorldTarget(*request.targetWorldHit))
        {
            castSucceeded = worldRuntime.activateWorldHitFromSpell(*request.targetWorldHit, request.spellId);
        }
        else
        {
            if (!request.targetCharacterIndex)
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::NeedCharacterTarget,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr("Need character target"));
            }

            castSucceeded = true;

            if (rulesetHeal)
            {
                // The ruleset's heal, with the spell's own cure (Remove Curse, Greater Heal) or revival; on a living
                // target Resurrection only heals (MAW, SP:300-312).
                const Character *pTarget = targetParty.combatant(*request.targetCharacterIndex);
                const bool targetDead = pTarget != nullptr
                    && (pTarget->conditions.test(size_t(CharacterCondition::Dead))
                        || pTarget->conditions.test(size_t(CharacterCondition::Eradicated)));

                if (spellId == SpellId::Resurrection && targetDead && !request.quickCast)
                {
                    targetParty.reviveMember(*request.targetCharacterIndex, std::max(1, *rulesetHeal), true);
                }
                else if (spellId == SpellId::Resurrection)
                {
                    if (targetDead)
                    {
                        targetParty.reviveMember(*request.targetCharacterIndex, std::max(1, pTarget->health), false);
                    }
                    healTrackedIn(targetParty, *request.targetCharacterIndex, *rulesetHeal);
                }
                else
                {
                    if (spellId != SpellId::Heal)
                    {
                        applyCharacterRestoreSpell(
                            targetParty, request.spellId, *request.targetCharacterIndex, skillLevel);
                    }

                    healTrackedIn(targetParty, *request.targetCharacterIndex, *rulesetHeal);
                }
            }
            else if (spellId == SpellId::Heal)
            {
                targetParty.healMember(*request.targetCharacterIndex, standardHealAmount(skillMastery, skillLevel));
            }
            else
            {
                applyCharacterRestoreSpell(
                    targetParty,
                    request.spellId,
                    *request.targetCharacterIndex,
                    skillLevel);
            }

            if (castSucceeded)
            {
                noteAffectedTarget();
            }
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::PartyRestore)
    {
        castSucceeded = true;
        // Awaken, Power Cure and Divine Intervention reach the MM9 hirelings too (Party::combatantCount); Shared Life
        // pools the members' HP only.

        if (spellId == SpellId::Awaken)
        {
            for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
            {
                const Character *pMember = party.member(memberIndex);

                if (pMember != nullptr
                    && pMember->conditions.test(static_cast<size_t>(CharacterCondition::Asleep)))
                {
                    appendAffectedCharacterIndex(result.affectedCharacterIndices, memberIndex);
                }

                party.clearMemberCondition(memberIndex, CharacterCondition::Asleep);
            }
        }
        else if (spellId == SpellId::SharedLife && rulesetHeal && spellRules.shareLife(party, *rulesetHeal))
        {
            // The ruleset pooled and shared the hit points.
        }
        else if (spellId == SpellId::SharedLife)
        {
            int totalHealth = 0;

            for (const Character &member : party.members())
            {
                totalHealth += std::max(0, member.health);
            }

            totalHealth += rulesetHeal.value_or(standardSharedLifeAmount(skillMastery, skillLevel));
            const int memberCount = std::max<int>(1, static_cast<int>(party.members().size()));
            const int share = std::max(0, totalHealth / memberCount);

            for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
            {
                party.healMember(memberIndex, share);
            }
        }
        else if (spellId == SpellId::PowerCure)
        {
            const int healAmount = rulesetHeal.value_or(standardPowerCureAmount(skillLevel));

            for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
            {
                healTracked(memberIndex, healAmount);
            }
        }
        else if (spellId == SpellId::DivineIntervention)
        {
            for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
            {
                Character *pMember = party.combatant(memberIndex);

                if (pMember == nullptr)
                {
                    continue;
                }

                pMember->conditions.reset();
                pMember->conditionStartGameMinutes.fill(0.0f);
                pMember->health = pMember->maxHealth;
                pMember->spellPoints = pMember->maxSpellPoints;
            }
        }

        if (castSucceeded)
        {
            appendAllPartyMemberIndices(party, result.affectedCharacterIndices);
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::Jump)
    {
        worldRuntime.requestPartyJump(JumpSpellVerticalVelocity, JumpSpellLift);
        castSucceeded = true;
    }
    else if (rule->effectKind == PartySpellCastEffectKind::UtilityUi)
    {
        if (spellId == SpellId::CreateFood)
        {
            party.addFood(foodGain);

            if (foodDay)
            {
                party.rulesetState().createdFoodDay = foodDay;
            }

            result.statusText = Engine::tr("Food increased to {total}.", {{"total", party.food()}});
            castSucceeded = true;
        }
        else if (rule->targetKind == PartySpellCastTargetKind::InventoryItem)
        {
            size_t targetMemberIndex = request.casterMemberIndex;
            const InventoryItem *pTargetInventoryItem = nullptr;
            EquippedItemRuntimeState *pTargetEquippedRuntime = nullptr;
            const ItemDefinition *pTargetItemDefinition = resolveTargetItemDefinition(
                party,
                request,
                targetMemberIndex,
                pTargetInventoryItem,
                pTargetEquippedRuntime);

            if (pTargetItemDefinition == nullptr)
            {
                return makeFailureWithRecovery(
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(SpellFailedText));
            }

            InventoryItem *pMutableInventoryItem =
                request.targetInventoryGridX.has_value() && request.targetInventoryGridY.has_value()
                    ? party.memberInventoryItemMutable(
                        targetMemberIndex,
                        *request.targetInventoryGridX,
                        *request.targetInventoryGridY)
                    : nullptr;

            if (spellId == SpellId::FireAura || spellId == SpellId::VampiricWeapon)
            {
                const SpecialItemEnchantKind enchantKind =
                    spellId == SpellId::FireAura
                        ? skillMastery == SkillMastery::Normal
                            ? SpecialItemEnchantKind::Fire
                            : skillMastery == SkillMastery::Expert
                            ? SpecialItemEnchantKind::Flame
                            : SpecialItemEnchantKind::Infernos
                        : SpecialItemEnchantKind::Vampiric;
                const SpecialItemEnchantTable *pEnchants = party.specialItemEnchantTable();
                const uint16_t enchantId = pEnchants != nullptr ? pEnchants->findId(enchantKind) : 0;
                const float durationSeconds = skillMastery == SkillMastery::Grandmaster
                    ? 0.0f : secondsFromHours(static_cast<float>(std::max<uint32_t>(1, skillLevel)));

                if (enchantId == 0 || !canApplySpellWeaponEnchant(*pTargetItemDefinition, pTargetInventoryItem,
                        pTargetEquippedRuntime, *pEnchants, spellId, durationSeconds))
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                if (pMutableInventoryItem != nullptr)
                {
                    pMutableInventoryItem->specialEnchantId = enchantId;
                    pMutableInventoryItem->temporaryBonusRemainingSeconds = durationSeconds;
                }
                else if (pTargetEquippedRuntime != nullptr)
                {
                    pTargetEquippedRuntime->specialEnchantId = enchantId;
                    pTargetEquippedRuntime->temporaryBonusRemainingSeconds = durationSeconds;
                }

                party.refreshDerivedState();
                appendAffectedCharacterIndex(result.affectedCharacterIndices, targetMemberIndex);
                castSucceeded = true;
            }
            else if (spellId == SpellId::RechargeItem)
            {
                if (!InventoryItemMixingRuntime::isWandItem(*pTargetItemDefinition)
                    || (pMutableInventoryItem != nullptr && pMutableInventoryItem->broken)
                    || (pTargetEquippedRuntime != nullptr && pTargetEquippedRuntime->broken)
                    || (pMutableInventoryItem == nullptr && pTargetEquippedRuntime == nullptr))
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                const uint16_t currentCharges =
                    pMutableInventoryItem != nullptr
                        ? pMutableInventoryItem->currentCharges
                        : pTargetEquippedRuntime->currentCharges;
                const uint16_t maxCharges =
                    pMutableInventoryItem != nullptr
                        ? pMutableInventoryItem->maxCharges
                        : pTargetEquippedRuntime->maxCharges;
                const uint16_t newCharges = InventoryItemMixingRuntime::calculateSpellRechargeCharges(
                    maxCharges,
                    currentCharges,
                    skillLevel,
                    skillMastery);

                if (newCharges == 0)
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(WandAlreadyChargedText));
                }

                if (pMutableInventoryItem != nullptr)
                {
                    pMutableInventoryItem->maxCharges = newCharges;
                    pMutableInventoryItem->currentCharges = newCharges;
                }
                else if (pTargetEquippedRuntime != nullptr)
                {
                    pTargetEquippedRuntime->maxCharges = newCharges;
                    pTargetEquippedRuntime->currentCharges = newCharges;
                }

                appendAffectedCharacterIndex(result.affectedCharacterIndices, targetMemberIndex);
                castSucceeded = true;
            }
            else if (spellId == SpellId::EnchantItem)
            {
                if (pMutableInventoryItem == nullptr || !canApplyEnchantItemSpell(*pTargetItemDefinition, *pMutableInventoryItem))
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                static thread_local std::mt19937 rng(std::random_device{}());
                const int successChancePercent = std::clamp(static_cast<int>(skillLevel) * 10, 0, 100);
                const int itemValue = ItemEnchantRuntime::itemValue(
                    *pMutableInventoryItem,
                    *pTargetItemDefinition,
                    party.standardItemEnchantTable(),
                    party.specialItemEnchantTable());
                const ItemEnchantCategory enchantCategory = ItemEnchantRuntime::categoryForItem(*pTargetItemDefinition);
                const bool isWeapon =
                    enchantCategory == ItemEnchantCategory::OneHandedWeapon
                    || enchantCategory == ItemEnchantCategory::TwoHandedWeapon
                    || enchantCategory == ItemEnchantCategory::Missile;
                const int qualityThreshold = isWeapon ? 250 : 450;

                // A failed enchantment breaks the item unless it is hardened.
                const bool canBreak = !ItemRuntime::isHardened(pMutableInventoryItem->hardened, *pTargetItemDefinition);

                if (itemValue < qualityThreshold)
                {
                    pMutableInventoryItem->broken = canBreak;
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(ItemQualityTooLowText));
                }

                std::uniform_int_distribution<int> distribution(1, 100);
                const int roll = distribution(rng);

                if (roll > successChancePercent)
                {
                    pMutableInventoryItem->broken = canBreak;
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                const bool preferStandardEnchant =
                    !isWeapon && distribution(rng) <= 80 && party.standardItemEnchantTable() != nullptr;

                if (preferStandardEnchant)
                {
                    const std::optional<uint16_t> standardEnchantId =
                        ItemEnchantRuntime::chooseStandardEnchantId(
                            *pTargetItemDefinition,
                            *party.standardItemEnchantTable(),
                            rng);

                    if (!standardEnchantId.has_value())
                    {
                        return makeFailureWithRecovery(
                            PartySpellCastStatus::Failed,
                            rule->targetKind,
                            rule->effectKind,
                            Engine::tr(SpellFailedText));
                    }

                    pMutableInventoryItem->standardEnchantId = *standardEnchantId;
                    std::uniform_int_distribution<int> powerDistribution(
                        skillMastery == SkillMastery::Grandmaster ? 6 : 3,
                        skillMastery == SkillMastery::Grandmaster ? 12 : 8);
                    pMutableInventoryItem->standardEnchantPower = static_cast<uint16_t>(powerDistribution(rng));
                }
                else
                {
                    const int enchantTreasureLevel = skillMastery == SkillMastery::Grandmaster ? 5 : 3;
                    const std::optional<uint16_t> specialEnchantId =
                        party.specialItemEnchantTable() != nullptr
                            ? ItemEnchantRuntime::chooseSpecialEnchantId(
                                *pTargetItemDefinition,
                                *party.specialItemEnchantTable(),
                                enchantTreasureLevel,
                                rng)
                            : std::nullopt;

                    if (!specialEnchantId.has_value())
                    {
                        return makeFailureWithRecovery(
                            PartySpellCastStatus::Failed,
                            rule->targetKind,
                            rule->effectKind,
                            Engine::tr(SpellFailedText));
                    }

                    pMutableInventoryItem->specialEnchantId = *specialEnchantId;
                }

                party.refreshDerivedState();
                appendAffectedCharacterIndex(result.affectedCharacterIndices, targetMemberIndex);
                castSucceeded = true;
            }
        }
        else if (rule->targetKind == PartySpellCastTargetKind::UtilityUi)
        {
            if (spellId == SpellId::TownPortal)
            {
                if (request.utilityAction != PartySpellUtilityActionKind::TownPortalDestination
                    || !request.hasUtilityMapMove)
                {
                    return makeFailure(
                        request.spellId,
                        PartySpellCastStatus::NeedUtilityUi,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr("Need spell UI"));
                }

                EventRuntimeState *pEventRuntimeState = worldRuntime.eventRuntimeState();

                if (pEventRuntimeState == nullptr)
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                EventRuntimeState::PendingMapMove move = {};
                move.x = request.utilityMapMoveX;
                move.y = request.utilityMapMoveY;
                move.z = request.utilityMapMoveZ;
                move.mapName =
                    request.utilityMapMoveMapName.empty()
                        ? std::nullopt
                        : std::optional<std::string>(request.utilityMapMoveMapName);
                move.directionDegrees = request.utilityMapMoveDirectionDegrees;
                move.useMapStartPosition = request.utilityMapMoveUseMapStartPosition;
                move.useFullscreenLoading = request.utilityMapMoveUseFullscreenLoading;
                move.traceSourceKind = "town_portal";
                pEventRuntimeState->pendingMapMove = move;
                castSucceeded = true;
            }
            else if (spellId == SpellId::LloydsBeacon)
            {
                if (!worldRuntime.allowsLloydsBeacon())
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                Character *pTargetMember = party.member(request.casterMemberIndex);

                if (pTargetMember == nullptr || request.utilitySlotIndex >= pTargetMember->lloydsBeacons.size())
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SpellFailedText));
                }

                if (request.utilityAction == PartySpellUtilityActionKind::LloydsBeaconSet)
                {
                    LloydBeacon beacon = {};
                    beacon.mapName =
                        request.utilityMapMoveMapName.empty()
                            ? worldRuntime.mapName()
                            : request.utilityMapMoveMapName;
                    beacon.locationName =
                        request.utilityStatusText.empty()
                            ? worldRuntime.mapName()
                            : request.utilityStatusText;
                    beacon.x = sourceX;
                    beacon.y = sourceY;
                    beacon.z = footZ;
                    beacon.directionDegrees = request.utilityMapMoveDirectionDegrees.value_or(
                        static_cast<int32_t>(std::round(request.viewYawRadians * 180.0f / Pi)));
                    beacon.remainingSeconds = lloydsBeaconDurationSeconds(skillLevel);

                    if (request.utilityPreviewWidth > 0
                        && request.utilityPreviewHeight > 0
                        && request.utilityPreviewPixelsBgra.size()
                            == static_cast<size_t>(request.utilityPreviewWidth)
                                * static_cast<size_t>(request.utilityPreviewHeight)
                                * 4u)
                    {
                        beacon.previewWidth = request.utilityPreviewWidth;
                        beacon.previewHeight = request.utilityPreviewHeight;
                        beacon.previewPixelsBgra = request.utilityPreviewPixelsBgra;
                    }

                    pTargetMember->lloydsBeacons[request.utilitySlotIndex] = std::move(beacon);
                    castSucceeded = true;
                }
                else if (request.utilityAction == PartySpellUtilityActionKind::LloydsBeaconRecall)
                {
                    const std::optional<LloydBeacon> &beacon = pTargetMember->lloydsBeacons[request.utilitySlotIndex];

                    if (!beacon.has_value())
                    {
                        return makeFailureWithRecovery(
                            PartySpellCastStatus::Failed,
                            rule->targetKind,
                            rule->effectKind,
                            Engine::tr(SpellFailedText));
                    }

                    EventRuntimeState *pEventRuntimeState = worldRuntime.eventRuntimeState();

                    if (pEventRuntimeState == nullptr)
                    {
                        return makeFailureWithRecovery(
                            PartySpellCastStatus::Failed,
                            rule->targetKind,
                            rule->effectKind,
                            Engine::tr(SpellFailedText));
                    }

                    EventRuntimeState::PendingMapMove move = {};
                    move.x = static_cast<int32_t>(std::lround(beacon->x));
                    move.y = static_cast<int32_t>(std::lround(beacon->y));
                    move.z = static_cast<int32_t>(std::lround(beacon->z));
                    move.mapName = beacon->mapName;
                    move.beaconRecall = true;
                    move.directionDegrees = static_cast<int32_t>(std::lround(beacon->directionDegrees));
                    move.useMapStartPosition = false;
                    pEventRuntimeState->pendingMapMove = move;
                    castSucceeded = true;
                }
            }
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::Telekinesis)
    {
        if (request.telekinesisTarget.has_value())
        {
            castSucceeded = worldRuntime.activateTelekinesisTarget(*request.telekinesisTarget);
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::Projectile)
    {
        const SpellSourcePoint projectileSource = handProjectileSource(request, offsetPartyProjectileSourceForMember(
            request,
            SpellSourcePoint{.x = sourceX, .y = sourceY, .z = sourceZ},
            SpellSourcePoint{.x = targetPoint.x, .y = targetPoint.y, .z = targetPoint.z},
            party.members().size()));
        GameplayPartySpellProjectileRequest worldRequest = {};
        worldRequest.casterMemberIndex = static_cast<uint32_t>(request.casterMemberIndex);
        worldRequest.spellId = request.spellId;
        worldRequest.lookSpellId = ownSpellId;
        worldRequest.skillLevel = skillLevel;
        worldRequest.skillMastery = skillMastery;
        worldRequest.damage = rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, worldRequest.critical);
        worldRequest.damageType = party.rules().combat.partySpellDamageType(
            request.spellId, GameMechanics::spellCombatDamageType(request.spellId, &spellTable));
        worldRequest.partyBlast =
            party.rules().combat.partyBlastFacts(castAtLevel(*pSpellEntry, skillMastery, skillLevel));
        worldRequest.turnBasedPendingAction = request.turnBasedPendingAction;
        worldRequest.sourceX = projectileSource.x;
        worldRequest.sourceY = projectileSource.y;
        worldRequest.sourceZ = projectileSource.z;
        worldRequest.targetX = targetPoint.x;
        worldRequest.targetY = targetPoint.y;
        worldRequest.targetZ = targetPoint.z;
        worldRequest.targetActorIndex = request.targetActorIndex;
        std::optional<ThunderBoltThrow> thunderBolt;

        // Ice Blast: the ball strikes nothing itself; it shatters into its projectileCount shards, each with its own
        // roll under the caster's rules (GameplayProjectileService::buildFalloutSpawnRequests).
        if (spellId == SpellId::IceBlast)
        {
            const uint32_t shardCount = std::min<uint32_t>(32, spellNumbers.projectileCount);

            for (uint32_t shardIndex = 0; shardIndex < shardCount; ++shardIndex)
            {
                bool critical = false;
                worldRequest.falloutDamages.push_back(
                    rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, critical));
                worldRequest.falloutCriticalMask |= critical ? 1u << shardIndex : 0u;
            }

            worldRequest.damage = 0;
            worldRequest.critical = false;
        }

        // Thunder Bolt: the hammer strikes with the share of the caster's blow at its monster, physical (it is the
        // hammer), flies straight and costs a share of the blow's recovery (a third; ClassAbilityCasts.h).
        if (spellId == SpellId::RunesThunderBolt)
        {
            thunderBolt = thunderBoltThrow(party, worldRuntime, request.casterMemberIndex, *request.targetActorIndex);

            if (!thunderBolt)
            {
                return makeFailure(
                    request.spellId,
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(NoValidTargetText));
            }

            worldRequest.damage = thunderBolt->damage;
            worldRequest.critical = thunderBolt->critical;
            worldRequest.damageType = CombatDamageType::Physical;
            worldRequest.partyBlast.reset();
            worldRequest.impactSoundIdOverride = ClassAbilityLooks::ThunderBoltImpactSoundId;
            result.recoverySeconds = thunderBolt->recoverySeconds;
        }

        // Magic Arrow always hits: it homes on its target. Arcane Missiles home for their whole flight and turn on
        // another monster when theirs dies.
        worldRequest.homing = spellId == SpellId::ArcaneMagicArrow || arcaneMissiles;
        worldRequest.retargetHoming = arcaneMissiles;

        // A solo run's Arc talent: a single-target spell's missile leaps on from the monster it strikes, as an arrow
        // with Chaining Arrows does. A spell with a blast never chains (the projectile ends at its blast), and a spell
        // that chains by its own rules (MAW's Chain Lightning) keeps them. A class ability's row (Thunder Bolt's
        // hammer) is no spell to the spell talents: none of them applies to it.
        const bool spellTalents = pCaster != nullptr && !isClassAbilitySpell(request.spellId);
        if (const int arcRank = spellTalents ? talentRank(*pCaster, "arc") : 0; arcRank > 0)
        {
            const TalentDefinition *pArc = soloTalentTable().find("arc");
            const bool chainsItself = party.rules().combat.spellChainMastery(request.spellId, skillMastery).has_value();

            if (pArc != nullptr && !chainsItself)
            {
                worldRequest.chainCount = uint8_t(std::clamp(int(pArc->perRank) * arcRank, 0, 16));
                worldRequest.chainShare = talentSkillShare(*pArc, *pCaster);
                worldRequest.chainRadius = pArc->distance;
            }
        }

        if (!arcaneMissiles)
        {
            castSucceeded = worldRuntime.castPartySpellProjectile(worldRequest);

            // The class bar pays for the throw once the hammer flies (a debug cast pays nothing).
            if (castSucceeded && thunderBolt)
            {
                const float spent = request.spendMana ? ClassAbilities::spend(*pCaster, request.spellId) : 0.0f;
                result.statusText = ClassAbilities::statusText(*pCaster, request.spellId,
                    Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell"), spent, 0);
            }
        }
        else
        {
            // Each missile rolls its own damage and critical hit; a weapon's enchantment joins the first only (MAW).
            std::vector<PartyMissileVolley::Shot> shots;

            for (uint32_t shotIndex = 0; shotIndex < missileCount; ++shotIndex)
            {
                CharacterSpellCast missileCast = castAtLevel(*pSpellEntry, skillMastery, skillLevel);
                missileCast.withoutWeaponEnchantments = shotIndex > 0;
                PartyMissileVolley::Shot shot = {};
                const int rolled = party.rules().combat.rollSpellDamage(missileCast, &shot.critical);
                shot.damage = casterSpellDamage(
                    party, *pCaster, rolled, mapSpellDamagePercent, pOwnEntry->partyDamagePercent);
                shots.push_back(shot);
            }

            // Missiles aimed at a monster curve in from alternating sides.
            const auto weave = [&worldRequest](GameplayPartySpellProjectileRequest &missile, size_t shotIndex)
            {
                if (missile.targetActorIndex)
                {
                    const std::array<float, 3> aim = ArcaneSpell::missileWeaveAim(
                        {missile.sourceX, missile.sourceY, missile.sourceZ},
                        {worldRequest.targetX, worldRequest.targetY, worldRequest.targetZ}, shotIndex);
                    missile.targetX = aim[0];
                    missile.targetY = aim[1];
                    missile.targetZ = aim[2];
                }
            };
            GameplayPartySpellProjectileRequest first = worldRequest;
            first.damage = shots.front().damage;
            first.critical = shots.front().critical;
            weave(first, 0);
            castSucceeded = worldRuntime.castPartySpellProjectile(first);

            if (castSucceeded && shots.size() > 1)
            {
                // The interval runs faster with whatever speeds the caster's recovery: the rules' (haste auras, a
                // solo run's Onslaught), an implant's, and haste on the member.
                const float rulesShare = float(baseSpellRecoveryTicks) / float(std::max(1, tableRecoveryTicks));
                const float progress = std::max(0.05f, pCaster->recoveryProgressMultiplier);
                PartyMissileVolley volley = {};
                volley.missile = worldRequest;
                volley.sourceOffsetX = worldRequest.sourceX - sourceX;
                volley.sourceOffsetY = worldRequest.sourceY - sourceY;
                volley.sourceOffsetZ = worldRequest.sourceZ - footZ;

                volley.aimedAtPoint = !worldRequest.targetActorIndex.has_value();

                if (request.hasViewTransform)
                {
                    volley.hasView = true;
                    volley.handScreenPoint = request.handScreenPoint;
                    volley.viewOffsetX = request.viewX - sourceX;
                    volley.viewOffsetY = request.viewY - sourceY;
                    volley.viewOffsetZ = request.viewZ - footZ;
                    volley.viewYawRadians = request.viewYawRadians;
                    volley.viewPitchRadians = request.viewPitchRadians;
                    volley.viewAspectRatio = request.viewAspectRatio;
                    volley.viewVerticalFovDegrees = request.viewVerticalFovDegrees;
                }
                volley.shots.assign(shots.begin() + 1, shots.end());
                volley.intervalSeconds = ArcaneSpell::missileIntervalSeconds(skillMastery) * rulesShare
                    * pCaster->implantRecoveryFactor / progress;
                volley.channel = missileChannel;
                volley.manaPerMissile = request.spendMana ? int(manaPerMissile) : 0;
                volley.channelX = sourceX;
                volley.channelY = sourceY;
                volley.channelRecoverySeconds = ticksToRecoverySeconds(ArcaneSpell::MissilesChannelRecoveryTicks);
                result.missileVolley = std::move(volley);
            }

            // A party recovers the volley's flight and the table's recovery; a channel recovers once it ends.
            if (missileChannel)
            {
                result.recoverySeconds = 0.0f;
            }
            else if (!turnBasedWorld)
            {
                result.recoverySeconds += float(missileCount) * ArcaneSpell::missileIntervalSeconds(skillMastery)
                    * float(baseSpellRecoveryTicks) / float(std::max(1, tableRecoveryTicks));
            }
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::MultiProjectile)
    {
        const SpellSourcePoint projectileSource = handProjectileSource(request, offsetPartyProjectileSourceForMember(
            request,
            SpellSourcePoint{.x = sourceX, .y = sourceY, .z = sourceZ},
            SpellSourcePoint{.x = targetPoint.x, .y = targetPoint.y, .z = targetPoint.z},
            party.members().size()));
        // The middle Fire Blast bolt aims from the actual hand, even against a monster at point-blank range.
        const bool fireBlast = spellId == SpellId::FireBlast;
        const float fanX = fireBlast ? projectileSource.x : sourceX;
        const float fanY = fireBlast ? projectileSource.y : sourceY;
        const float targetAngleRadians = std::atan2(targetPoint.y - fanY, targetPoint.x - fanX);
        const float distance =
            std::max(fireBlast ? 1.0f : 512.0f, std::hypot(targetPoint.x - fanX, targetPoint.y - fanY));
        const float spreadArcRadians = fireBlast ? Pi / 5.0f : Pi / 3.0f;

        for (uint32_t projectileIndex = 0; projectileIndex < spellNumbers.projectileCount; ++projectileIndex)
        {
            const float yawRadians = targetAngleRadians + GameMechanics::projectileFanYawOffsetRadians(
                spellNumbers.projectileCount,
                projectileIndex,
                spreadArcRadians);
            GameplayPartySpellProjectileRequest worldRequest = {};
            worldRequest.casterMemberIndex = static_cast<uint32_t>(request.casterMemberIndex);
            worldRequest.spellId = request.spellId;
            worldRequest.lookSpellId = ownSpellId;
            worldRequest.skillLevel = skillLevel;
            worldRequest.skillMastery = skillMastery;
            worldRequest.damage = rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, worldRequest.critical);
            worldRequest.damageType = party.rules().combat.partySpellDamageType(
                request.spellId, GameMechanics::spellCombatDamageType(request.spellId, &spellTable));
            worldRequest.partyBlast =
                party.rules().combat.partyBlastFacts(castAtLevel(*pSpellEntry, skillMastery, skillLevel));
            worldRequest.turnBasedPendingAction = request.turnBasedPendingAction;
            worldRequest.sourceX = projectileSource.x;
            worldRequest.sourceY = projectileSource.y;
            worldRequest.sourceZ = projectileSource.z;
            worldRequest.targetX = fanX + std::cos(yawRadians) * distance;
            worldRequest.targetY = fanY + std::sin(yawRadians) * distance;
            worldRequest.targetZ = targetPoint.z;
            castSucceeded = worldRuntime.castPartySpellProjectile(worldRequest) || castSucceeded;
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::ActorEffect)
    {
        if (spellId == SpellId::Sunray && !sunrayIndoors
            && (worldRuntime.currentHour() < 5 || worldRuntime.currentHour() >= 21))
        {
            return makeFailureWithRecovery(
                PartySpellCastStatus::Failed,
                rule->targetKind,
                rule->effectKind,
                Engine::tr(SpellFailedText));
        }

        if (finger && request.guestPreview)
        {
            castSucceeded = true;
        }
        else if (finger)
        {
            static thread_local std::mt19937 rng(std::random_device{}());
            const bool fatal = std::bernoulli_distribution(finger->skillChance)(rng)
                && std::bernoulli_distribution(finger->passResistanceChance)(rng);
            const FingerOfDeathOutcome outcome = fatal ? FingerOfDeathOutcome::Fatal
                : finger->woundsOnFailure ? FingerOfDeathOutcome::Wounds : FingerOfDeathOutcome::Immune;
            const float chestZ = targetActor.preciseZ + 0.65f * float(targetActor.bodyHeight
                ? targetActor.bodyHeight : targetActor.height);
            worldRuntime.spawnFingerOfDeathVisual({sourceX, sourceY, sourceZ},
                {targetActor.preciseX, targetActor.preciseY, chestZ}, outcome);
            if (outcome == FingerOfDeathOutcome::Immune)
            {
                result.statusText = finger->fatalChance() > 0 ? Engine::tr("Resisted") : Engine::tr("Immune");
            }
            else
            {
                bool critical = false;
                const int damage = fatal ? targetActor.currentHp
                    : rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, critical);
                worldRuntime.applyPartySpellToActor(*request.targetActorIndex, request.spellId, skillLevel,
                    skillMastery, damage, sourceX, sourceY, footZ, uint32_t(request.casterMemberIndex),
                    critical, fatal);
            }
            // A failed roll still spends mana and recovery.
            castSucceeded = true;
        }
        else if (request.targetActorIndex && spellId == SpellId::Telepathy)
        {
            const std::optional<GameplayCorpseViewState> loot =
                worldRuntime.revealActorLoot(*request.targetActorIndex);

            if (!loot)
            {
                return makeFailureWithRecovery(
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(SpellFailedText));
            }

            result.statusText = telepathyLootStatusText(*loot, party.itemTable());
            castSucceeded = true;
        }
        else if (request.targetActorIndex)
        {
            GameplayActorInspectState targetBefore = {};
            const bool hasTarget = worldRuntime.actorInspectState(*request.targetActorIndex, 0, targetBefore);
            const bool hasDrainTarget =
                spellId == SpellId::Lifedrain && hasTarget && party.rules().combat.lifedrainHealsCasterThird();
            // Power Draw's first hit on a spellcasting monster returns spell points (ArcaneSpellRules.h).
            const bool powerDrawRefunds = spellId == SpellId::ArcanePowerDraw && hasTarget
                && (targetBefore.hasSpell1 || targetBefore.hasSpell2) && !targetBefore.arcane.powerDrawn;
            bool critical = false;
            int damage = rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, critical);

            // A share of the target's hit points replaces the roll under rules that have one (MAW's Mass Distortion).
            if (hasTarget)
            {
                GameplayRuntimeActorState targetRuntime = {};
                const bool hasFacts = worldRuntime.actorRuntimeState(*request.targetActorIndex, targetRuntime);
                const SpellTargetState target = {
                    targetBefore.currentHp, targetBefore.maxHp, hasFacts ? &targetRuntime.rulesetFacts : nullptr};

                if (const std::optional<int> share = party.rules().combat.spellDamageOnTarget(
                        castAtLevel(*pSpellEntry, skillMastery, skillLevel), target))
                {
                    damage = MapRuntimeRestrictions::scaledSpellDamage(*share, mapSpellDamagePercent);
                }
            }

            castSucceeded = worldRuntime.applyPartySpellToActor(
                *request.targetActorIndex,
                request.spellId,
                skillLevel,
                skillMastery,
                damage,
                sourceX,
                sourceY,
                footZ,
                static_cast<uint32_t>(request.casterMemberIndex),
                critical);

            if (castSucceeded && hasDrainTarget)
            {
                GameplayActorInspectState targetAfter = {};

                if (worldRuntime.actorInspectState(*request.targetActorIndex, 0, targetAfter))
                {
                    const int drainedHealth = targetBefore.currentHp - targetAfter.currentHp;

                    if (drainedHealth > 0
                        && party.healMember(request.casterMemberIndex, std::max(1, drainedHealth / 3)))
                    {
                        appendAffectedCharacterIndex(result.affectedCharacterIndices, request.casterMemberIndex);
                    }
                }
            }

            if (castSucceeded && powerDrawRefunds)
            {
                GameplayActorInspectState targetAfter = {};

                if (worldRuntime.actorInspectState(*request.targetActorIndex, 0, targetAfter))
                {
                    const int dealt = targetBefore.currentHp - std::max(0, targetAfter.currentHp);

                    if (dealt > 0)
                    {
                        powerDrawRefundPoints =
                            ArcaneSpell::powerDrawRefund(dealt, spellRules.powerDrawRefundCap(int(result.manaCost)));
                        GameplayActorArcaneEffect drawn = {};
                        drawn.kind = GameplayActorArcaneEffectKind::PowerDrawn;
                        worldRuntime.applyActorArcaneEffect(*request.targetActorIndex, drawn);
                    }
                }
            }

            // Silence at Master breaks a cast in progress; at Grandmaster it also silences every monster within
            // 5 m of the target, each under its own diminishing returns.
            if (castSucceeded && spellId == SpellId::ArcaneSilence && skillMastery >= SkillMastery::Master)
            {
                const auto breakCast = [&worldRuntime](size_t actorIndex)
                {
                    GameplayRuntimeActorState silenced = {};

                    // Only a cast in progress: castingSpell names the monster's last chosen attack, kept after it.
                    if (worldRuntime.actorRuntimeState(actorIndex, silenced) && silenced.castingSpell
                        && !silenced.attackImpactTriggered
                        && (silenced.animationState == ActorAiAnimationState::AttackRanged
                            || silenced.animationState == ActorAiAnimationState::AttackMelee))
                    {
                        worldRuntime.stunActor(actorIndex, ArcaneSpell::SilenceBreakCastSeconds);
                    }
                };
                breakCast(*request.targetActorIndex);

                if (skillMastery >= SkillMastery::Grandmaster)
                {
                    for (const size_t nearbyActorIndex : worldRuntime.collectMapActorIndicesWithinRadius(
                             targetPoint.x, targetPoint.y, targetPoint.z, ArcaneSpell::SilenceGrandmasterRadius, false,
                             sourceX, sourceY, sourceZ))
                    {
                        GameplayRuntimeActorState nearby = {};

                        if (nearbyActorIndex == *request.targetActorIndex
                            || !worldRuntime.actorRuntimeState(nearbyActorIndex, nearby) || !nearby.hostileToParty)
                        {
                            continue;
                        }

                        if (worldRuntime.applyPartySpellToActor(nearbyActorIndex, request.spellId, skillLevel,
                                skillMastery, 0, sourceX, sourceY, footZ,
                                static_cast<uint32_t>(request.casterMemberIndex), false))
                        {
                            breakCast(nearbyActorIndex);
                        }
                    }
                }
            }

            if (castSucceeded && spellId == SpellId::Fear && skillMastery >= SkillMastery::Master)
            {
                const float radius = skillMastery == SkillMastery::Grandmaster ? 4096.0f : 512.0f;
                const std::vector<size_t> actorIndices = worldRuntime.collectMapActorIndicesWithinRadius(
                    targetPoint.x,
                    targetPoint.y,
                    targetPoint.z,
                    radius,
                    skillMastery == SkillMastery::Grandmaster,
                    sourceX,
                    sourceY,
                    sourceZ);

                for (size_t nearbyActorIndex : actorIndices)
                {
                    if (nearbyActorIndex == *request.targetActorIndex)
                    {
                        continue;
                    }

                    worldRuntime.applyPartySpellToActor(
                        nearbyActorIndex,
                        request.spellId,
                        skillLevel,
                        skillMastery,
                        0,
                        sourceX,
                        sourceY,
                        footZ,
                        static_cast<uint32_t>(request.casterMemberIndex),
                        false);
                }
            }

            const SpellSplash splash = spellRules.spellSplash(request.spellId, skillMastery);

            if (castSucceeded && splash.extraTargets > 0)
            {
                applySpellSplash(
                    worldRuntime,
                    spellRules,
                    request,
                    splash,
                    targetPoint,
                    skillLevel,
                    skillMastery,
                    sourceX,
                    sourceY,
                    sourceZ,
                    footZ);
            }
        }
        else if (request.targetCharacterIndex)
        {
            if (spellId == SpellId::Fate)
            {
                const float durationSeconds = soloScrollBuffSeconds(party, request)
                    .value_or(resolveCharacterBuffDurationSeconds(request.spellId, skillLevel, skillMastery));
                const int power = resolveCharacterBuffPower(request.spellId, skillLevel, skillMastery);
                targetParty.applyCharacterBuff(
                    *request.targetCharacterIndex,
                    CharacterBuffId::Fate,
                    durationSeconds,
                    power,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    static_cast<uint32_t>(request.casterMemberIndex));
                castSucceeded = true;
                noteAffectedTarget();
            }
            else if (spellId == SpellId::Reanimate)
            {
                Character *pTargetMember = targetParty.member(*request.targetCharacterIndex);
                castSucceeded =
                    pTargetMember != nullptr
                    && pTargetMember->conditions.test(static_cast<size_t>(CharacterCondition::Dead));

                if (castSucceeded)
                {
                    targetParty.clearMemberCondition(*request.targetCharacterIndex, CharacterCondition::Unconscious);
                    targetParty.clearMemberCondition(*request.targetCharacterIndex, CharacterCondition::Dead);
                    targetParty.clearMemberCondition(*request.targetCharacterIndex, CharacterCondition::Petrified);
                    targetParty.clearMemberCondition(*request.targetCharacterIndex, CharacterCondition::Eradicated);
                    targetParty.applyMemberCondition(*request.targetCharacterIndex, CharacterCondition::Zombie);
                    pTargetMember->health = std::max(1, static_cast<int>(skillLevel) * 20);
                }

                if (castSucceeded)
                {
                    noteAffectedTarget();
                }
            }
        }
    }
    else if (rule->effectKind == PartySpellCastEffectKind::AreaEffect)
    {
        const float effectCenterX = request.hasTargetPoint ? targetPoint.x : sourceX;
        const float effectCenterY = request.hasTargetPoint ? targetPoint.y : sourceY;
        const float effectCenterZ = request.hasTargetPoint ? targetPoint.z : (footZ + 64.0f);

        if (spellId == SpellId::FireSpike || spellId == SpellId::ArcaneWardingRune)
        {
            castSucceeded = worldRuntime.spawnPartyFireSpikeTrap(
                static_cast<uint32_t>(request.casterMemberIndex),
                request.spellId,
                skillLevel,
                static_cast<uint32_t>(skillMastery),
                effectCenterX,
                effectCenterY,
                effectCenterZ);
        }
        else if (isClassAbilitySpell(request.spellId))
        {
            // The class ability pages (ClassAbilityCasts.h): they pay the class bar here, once nothing refused them.
            const ClassAbilityCastResult ability = castClassAbility(party, worldRuntime,
                ClassAbilityCast{
                    .spellId = request.spellId,
                    .casterMemberIndex = request.casterMemberIndex,
                    .skillLevel = skillLevel,
                    .skillMastery = skillMastery,
                    .spendBar = request.spendMana,
                    .casterX = sourceX,
                    .casterY = sourceY,
                    .casterZ = footZ,
                    .viewYawRadians =
                        request.hasViewTransform ? request.viewYawRadians : worldRuntime.gameplayCameraYawRadians()},
                Engine::localize(partySpellName(&party, *pCaster, *pOwnEntry), "spell"));
            castSucceeded = ability.succeeded;
            healedTotal += ability.healed;

            if (castSucceeded)
            {
                result.recoverySeconds = classAbilityRecoverySeconds(
                    party, worldRuntime, *pCaster, request.spellId, result.recoverySeconds);
            }

            if (!ability.statusText.empty())
            {
                result.statusText = ability.statusText;
            }

            if (ability.healed > 0)
            {
                result.affectedCharacterIndices.push_back(request.casterMemberIndex);
            }
        }
        else if (spellId == SpellId::ArcaneForceWave || spellId == SpellId::ArcaneManaStorm
            || spellId == SpellId::ArcaneSpellReaver || spellId == SpellId::ArcaneCage)
        {
            // Arcane Magic's areas (ArcaneSpellRules.h): Force Wave and Mana Storm fill a cone from the party along its
            // view, Spell Reaver a circle around its monster and Arcane Cage one around the target point. They take
            // hostile monsters only and are cast (and paid) with none in reach.
            const bool cone = spellId == SpellId::ArcaneForceWave || spellId == SpellId::ArcaneManaStorm;
            const float coneYaw =
                request.hasViewTransform ? request.viewYawRadians : worldRuntime.gameplayCameraYawRadians();
            const float coneHalfAngle = spellId == SpellId::ArcaneForceWave
                ? ArcaneSpell::ForceWaveHalfAngleDegrees
                : ArcaneSpell::manaStormHalfAngleDegrees(skillMastery);
            const float reach = spellId == SpellId::ArcaneForceWave ? ArcaneSpell::ForceWaveRange
                : spellId == SpellId::ArcaneManaStorm               ? ArcaneSpell::manaStormRange(skillMastery)
                : spellId == SpellId::ArcaneSpellReaver             ? ArcaneSpell::reaverRadius(skillMastery)
                                                                    : ArcaneSpell::cageRadius(skillMastery);
            const bx::Vec3 center = cone ? bx::Vec3{sourceX, sourceY, footZ + 64.0f} : targetPoint;
            GameplayActorArcaneEffect reaver = {};
            reaver.kind = GameplayActorArcaneEffectKind::Reaver;
            reaver.seconds = ArcaneSpell::reaverSeconds(skillLevel);
            reaver.stripBuffs = skillMastery >= SkillMastery::Master;

            for (const size_t actorIndex : worldRuntime.collectMapActorIndicesWithinRadius(
                     center.x, center.y, center.z, reach, cone, sourceX, sourceY, sourceZ))
            {
                GameplayRuntimeActorState actor = {};

                if (!worldRuntime.actorRuntimeState(actorIndex, actor) || actor.isDead || !actor.hostileToParty
                    || (cone
                        && !ArcaneSpell::insideCone(sourceX, sourceY, coneYaw, coneHalfAngle, reach, actor.preciseX,
                            actor.preciseY, float(actor.radius))))
                {
                    continue;
                }

                bool critical = false;
                const int spellDamage = spellId == SpellId::ArcaneCage
                    ? 0
                    : rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, critical);

                if (!worldRuntime.applyPartySpellToActor(actorIndex, request.spellId, skillLevel, skillMastery,
                        spellDamage, sourceX, sourceY, footZ, static_cast<uint32_t>(request.casterMemberIndex),
                        critical))
                {
                    continue;
                }

                if (spellId == SpellId::ArcaneForceWave)
                {
                    const float deltaX = actor.preciseX - sourceX;
                    const float deltaY = actor.preciseY - sourceY;
                    const float length = std::sqrt(deltaX * deltaX + deltaY * deltaY);
                    const float directionX = length > 0.01f ? deltaX / length : std::cos(coneYaw);
                    const float directionY = length > 0.01f ? deltaY / length : std::sin(coneYaw);
                    worldRuntime.pushActor(actorIndex, directionX, directionY,
                        ArcaneSpell::forceWavePushDistance(skillMastery), ActorPushStagger::Force);
                    worldRuntime.stunActor(actorIndex, ArcaneSpell::ForceWaveStaggerSeconds);
                }
                else if (spellId == SpellId::ArcaneSpellReaver)
                {
                    worldRuntime.applyActorArcaneEffect(actorIndex, reaver);
                }
            }

            // The cone's wave or storm from the party's feet along its view; the burst on the floor, under the
            // Reaver's monster. A cage's look is its break, where it ends (the world's showArcaneHolds).
            float burstFloorZ = targetPoint.z;
            GameplayRuntimeActorState reaverTarget = {};

            if (spellId == SpellId::ArcaneSpellReaver && request.targetActorIndex
                && worldRuntime.actorRuntimeState(*request.targetActorIndex, reaverTarget))
            {
                burstFloorZ = reaverTarget.preciseZ;
            }

            if (spellId != SpellId::ArcaneCage)
            {
                worldRuntime.spawnSpellAreaVisual(request.spellId, cone ? sourceX : targetPoint.x,
                    cone ? sourceY : targetPoint.y, cone ? footZ : burstFloorZ, cone ? coneYaw : 0.0f);
            }
            castSucceeded = true;
        }
        else
        {
            if (spellId == SpellId::SummonBeast || spellId == SpellId::SummonFiend)
            {
                // The party keeps the pet; its body comes beside the summoner (SummonerPetRuntime).
                const MonsterTable *pMonsterTable = worldRuntime.monsterTable();
                const PetSummonResult summon = pMonsterTable != nullptr
                    ? summonPet(party, request.casterMemberIndex, LocalPlayer, summonedPetKindForSpell(request.spellId),
                        skillMastery, *pMonsterTable)
                    : PetSummonResult{.summoned = false, .refusal = Engine::tr("The summoning fails")};

                if (!summon.summoned)
                {
                    return makeFailure(
                        request.spellId,
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        summon.refusal);
                }

                castSucceeded = true;
            }
            else if (isSummoningSpell(request.spellId) && !isSummonerPetSpell(request.spellId))
            {
                const SummoningCastResult summoning = castSummoningSpell(party, worldRuntime,
                    SummoningSpellCast{
                        .spellId = request.spellId,
                        .casterMemberIndex = request.casterMemberIndex,
                        .skillLevel = skillLevel,
                        .skillMastery = skillMastery,
                        .targetActorIndex = request.targetActorIndex,
                        .casterX = sourceX,
                        .casterY = sourceY,
                        .casterZ = footZ});

                if (!summoning.succeeded)
                {
                    return makeFailure(
                        request.spellId,
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        summoning.failure);
                }

                castSucceeded = true;
                summoningCooldownReset = summoning.cooldownReset;
            }

            if (spellId == SpellId::SummonWisp)
            {
                // Each caster keeps their own summons up to the mastery's limit; past it the rules may add a permanent
                // Grandmaster wisp (MAW). At the limit the cast is refused without spending SP or recovery, and no
                // wisp is replaced (MM8-Rel 0x42c1c9).
                const size_t summoned = summonedMonsterCount(worldRuntime, request.casterMemberIndex);
                const size_t limit = summonWispLimit(skillMastery);
                const size_t extraWisps = party.rules().spells.extraPermanentWisps(skillMastery);
                const bool permanent = summoned >= limit;

                if (summoned >= limit + extraWisps)
                {
                    return makeFailure(
                        request.spellId,
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        Engine::tr(SummonLimitText));
                }

                castSucceeded = worldRuntime.summonFriendlyMonsterById(
                    permanent ? SummonWispGrandmasterMonsterId : summonWispMonsterIdForMastery(skillMastery),
                    1,
                    permanent ? PermanentWispSeconds : summonWispDurationSeconds(skillLevel, skillMastery),
                    sourceX,
                    sourceY,
                    footZ,
                    int32_t(request.casterMemberIndex));
            }

            const bool daylightOnly = spellId == SpellId::Sunray && !sunrayIndoors;

            if (daylightOnly && (worldRuntime.currentHour() < 5 || worldRuntime.currentHour() >= 21))
            {
                return makeFailureWithRecovery(
                    PartySpellCastStatus::Failed,
                    rule->targetKind,
                    rule->effectKind,
                    Engine::tr(SpellFailedText));
            }

            if (spellId == SpellId::ArcaneTimeStop)
            {
                std::string failureText;

                if (!worldRuntime.tryStartTimeStop(request.casterMemberIndex, skillLevel, failureText))
                {
                    return makeFailure(
                        request.spellId,
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        failureText.empty() ? Engine::tr(SpellFailedText) : failureText);
                }

                castSucceeded = true;
                // The screen's creation follows the world's stop (GameplayFxService::updateTimeStopPresentation), so
                // every co-op player sees it; no cast pulse here.
                worldRuntime.spawnSpellAreaVisual(request.spellId, sourceX, sourceY, footZ, 0.0f);
            }

            if (spellId == SpellId::Armageddon)
            {
                std::string failureText;

                if (!worldRuntime.tryStartArmageddon(
                        request.casterMemberIndex,
                        skillLevel,
                        skillMastery,
                        failureText))
                {
                    return makeFailureWithRecovery(
                        PartySpellCastStatus::Failed,
                        rule->targetKind,
                        rule->effectKind,
                        failureText.empty() ? Engine::tr(SpellFailedText) : failureText);
                }

                castSucceeded = true;
            }

            const float effectRadius =
                spellId == SpellId::RingOfFire
                    ? ringOfFireRadius(skillMastery)
                    : spellId == SpellId::MoonRay
                    ? worldRuntime.partyHitReach()
                    : spellId == SpellId::WingBuffet
                    ? 768.0f
                    : spellId == SpellId::Fear
                    ? 4096.0f
                    : spellId == SpellId::SummonWisp || isSummoningSpell(request.spellId)
                    ? 0.0f
                    : spellId == SpellId::SpiritLash
                    ? party.rules().spells.spiritLashRadius(skillMastery)
                    : spellId == SpellId::SoulDrinker
                    ? SoulDrinkerOutdoorRange
                    : spellId == SpellId::Armageddon
                    ? 8192.0f
                    : 4096.0f;
            std::vector<size_t> actorIndices;
            if (effectRadius > 0.0f && spellId != SpellId::Armageddon && spellId != SpellId::ArcaneTimeStop)
            {
                if (areaSpellAffectsVisibleCreatures(spellId))
                {
                    actorIndices = worldRuntime.collectVisibleMapActorIndicesWithinRadius(
                        effectCenterX,
                        effectCenterY,
                        effectCenterZ,
                        effectRadius,
                        sourceX,
                        sourceY,
                        sourceZ,
                        request.viewX,
                        request.viewY,
                        request.viewZ,
                        request.viewYawRadians,
                        request.viewPitchRadians,
                        request.viewAspectRatio,
                        request.viewVerticalFovDegrees);
                }
                else
                {
                    actorIndices = worldRuntime.collectMapActorIndicesWithinRadius(
                        effectCenterX,
                        effectCenterY,
                        effectCenterZ,
                        effectRadius,
                        true,
                        sourceX,
                        sourceY,
                        sourceZ);
                }
            }

            int totalSoulDrinkerDrain = 0;
            bool moonRayDrewBlood = false;

            for (size_t actorIndex : actorIndices)
            {
                GameplayRuntimeActorState actor = {};

                if (!worldRuntime.actorRuntimeState(actorIndex, actor))
                {
                    continue;
                }

                if ((spellId == SpellId::Fear || spellId == SpellId::MoonRay
                        || !areaSpellAffectsVisibleCreatures(spellId))
                    && !actor.hostileToParty)
                {
                    continue;
                }

                // No farther than the party's shots reach (Souldrinker's sight reaches 10240 otherwise).
                const float deltaX = actor.preciseX - sourceX;
                const float deltaY = actor.preciseY - sourceY;
                const float deltaZ = actor.preciseZ - footZ;

                if (std::sqrt(deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ) - float(actor.radius)
                    > worldRuntime.partyHitReach())
                {
                    continue;
                }

                if (areaSpellAffectsVisibleCreatures(spellId))
                {
                    const float actorTargetZ =
                        actor.preciseZ + actor.targetHeight;

                    if (!isActorPointInsideSpellView(request, actor.preciseX, actor.preciseY, actorTargetZ))
                    {
                        continue;
                    }
                }

                bool critical = false;
                const int spellDamage = rollSpellDamage(*pSpellEntry, skillMastery, skillLevel, critical);
                const bool applied = worldRuntime.applyPartySpellToActor(
                    actorIndex,
                    request.spellId,
                    skillLevel,
                    skillMastery,
                    spellDamage,
                    sourceX,
                    sourceY,
                    footZ,
                    static_cast<uint32_t>(request.casterMemberIndex),
                    critical);
                // Hitting only resistant hostiles still spends the cast and shows its effect.
                castSucceeded = applied || spellId == SpellId::RingOfFire || spellId == SpellId::MoonRay
                    || castSucceeded;

                if (spellId == SpellId::MoonRay)
                {
                    worldRuntime.spawnSpellAreaVisual(request.spellId, actor.preciseX, actor.preciseY,
                        actor.preciseZ, 0.0f, float(actor.height) / 100.0f);
                    GameplayRuntimeActorState after;
                    if (applied && !moonRayDrewBlood && worldRuntime.actorRuntimeState(actorIndex, after))
                    {
                        moonRayDrewBlood = after.currentHp < actor.currentHp;
                    }
                }
                else if (spellId == SpellId::SoulDrinker && applied)
                {
                    totalSoulDrinkerDrain += std::max(1, spellDamage);
                }
            }

            castSucceeded = castSucceeded || areaSpellSucceedsWithoutTargets(spellId);

            if (spellId == SpellId::RingOfFire && castSucceeded)
            {
                worldRuntime.spawnSpellAreaVisual(
                    request.spellId, sourceX, sourceY, footZ, 0.0f, effectRadius / 100.0f);
            }
            else if (spellId == SpellId::MoonRay && moonRayDrewBlood)
            {
                // One independent heal per living member regardless of the number or health of the victims.
                static thread_local std::mt19937 rng(std::random_device{}());
                std::uniform_int_distribution<int> die(1, 4);
                for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
                {
                    const Character *pMember = party.combatant(memberIndex);
                    if (!pMember || pMember->conditions.test(size_t(CharacterCondition::Petrified)))
                    {
                        continue;
                    }

                    int amount = 0;
                    for (uint32_t roll = 0; roll < skillLevel; ++roll)
                    {
                        amount += die(rng);
                    }

                    // Track recovered HP. The side effect of an attack gives no overheal refund.
                    const int previousHealth = pMember->health;
                    if (party.healMember(memberIndex, amount))
                    {
                        healedTotal += pMember->health - previousHealth;
                        appendAffectedCharacterIndex(result.affectedCharacterIndices, memberIndex);
                    }
                }
            }
            else if (spellId == SpellId::SoulDrinker && castSucceeded)
            {
                std::vector<size_t> recipientIndices;
                recipientIndices.reserve(party.members().size());

                for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
                {
                    const Character *pMember = party.member(memberIndex);

                    if (pMember != nullptr && GameMechanics::canAct(*pMember))
                    {
                        recipientIndices.push_back(memberIndex);
                    }
                }

                if (recipientIndices.empty())
                {
                    for (size_t memberIndex = 0; memberIndex < party.members().size(); ++memberIndex)
                    {
                        recipientIndices.push_back(memberIndex);
                    }
                }

                if (!recipientIndices.empty())
                {
                    const int share = totalSoulDrinkerDrain / static_cast<int>(recipientIndices.size());
                    int remainder = totalSoulDrinkerDrain % static_cast<int>(recipientIndices.size());

                    for (size_t recipientIndex : recipientIndices)
                    {
                        int healAmount = share;

                        if (remainder > 0)
                        {
                            ++healAmount;
                            --remainder;
                        }

                        if (healAmount > 0 && party.healMember(recipientIndex, healAmount))
                        {
                            appendAffectedCharacterIndex(result.affectedCharacterIndices, recipientIndex);
                        }
                    }
                }

                result.screenOverlayRequest = PartySpellCastResult::ScreenOverlayRequest{
                    .colorAbgr = makeAbgr(56, 0, 12),
                    .durationSeconds = 0.52f,
                    .peakAlpha = 0.65f
                };
            }
            else if (spellId == SpellId::PrismaticLight && castSucceeded)
            {
                result.screenOverlayRequest = PartySpellCastResult::ScreenOverlayRequest{
                    .colorAbgr = makeAbgr(255, 255, 224),
                    .durationSeconds = 0.52f,
                    .peakAlpha = 0.55f
                };
            }
            else if (spellId == SpellId::Inferno && castSucceeded)
            {
                result.screenOverlayRequest = PartySpellCastResult::ScreenOverlayRequest{
                    .colorAbgr = makeAbgr(255, 56, 24),
                    .durationSeconds = 0.52f,
                    .peakAlpha = 0.60f
                };
            }
            else if (spellId == SpellId::Armageddon)
            {
                castSucceeded = true;
            }
            else if (spellId == SpellId::DispelMagic)
            {
                castSucceeded = true;
            }

        }
    }

    if (!castSucceeded)
    {
        return makeFailureWithRecovery(
            PartySpellCastStatus::Failed,
            rule->targetKind,
            rule->effectKind,
            Engine::tr(SpellFailedText));
    }

    if (request.spendMana)
    {
        party.spendSpellPoints(request.casterMemberIndex, static_cast<int>(result.manaCost));
        spellRules.afterCast(party, request.casterMemberIndex, request.spellId, spellTable, spellsIndoors(worldRuntime),
            !request.quickCast);
    }

    if (powerDrawRefundPoints > 0)
    {
        sharePowerDrawRefund(party, powerDrawRefundPoints, result.affectedCharacterIndices);
    }

    if (healedTotal > 0)
    {
        spellRules.afterHeal(party, request.casterMemberIndex, healedTotal, overhealed, int(result.manaCost),
            result.recoverySeconds);
    }

    if (request.applyRecovery && result.recoverySeconds > 0.0f)
    {
        party.applyRecoveryToMember(request.casterMemberIndex, result.recoverySeconds);
    }

    if (request.targetActorIndex && !isSummoningSpell(request.spellId))
    {
        assistPetTarget(party, worldRuntime, *request.targetActorIndex);
    }

    // The spell's cooldown on a caster who paid for the cast (a scroll's, a hireling's and a debug cast have none), unless
    // the cast reset it (a solo Summoner's Bloodied Pact).
    if (request.spendMana && !summoningCooldownReset)
    {
        // A class ability's cooldown follows its skill and mastery (ClassAbilities::cooldownSeconds).
        startSpellCooldown(*pCaster, request.spellId, isClassAbilitySpell(request.spellId)
                ? ClassAbilities::cooldownSeconds(*pCaster, request.spellId)
                : pSpellEntry->cooldownSeconds);
    }

    // The playthrough statistics count the members' casts (MM9 hirelings' casts are their own).
    if (PlaythroughStatistics *pStatistics = party.statistics();
        pStatistics != nullptr && !party.isHirelingCombatant(request.casterMemberIndex))
    {
        const StatMemberRef caster = party.statsMember(request.casterMemberIndex);
        pStatistics->recordSpellCast(caster, partySpellName(&party, *pCaster, *pOwnEntry),
            request.spendMana ? result.manaCost : 0, request.fromScroll);
        pStatistics->recordHealing(caster, uint64_t(std::max(0, healedTotal)));

        if (spellId == SpellId::TownPortal)
        {
            pStatistics->recordTownPortal(request.utilityStatusText.empty()
                    ? request.utilityMapMoveMapName
                    : request.utilityStatusText);
        }
        else if (spellId == SpellId::LloydsBeacon)
        {
            pStatistics->recordLloydsBeacon(request.utilityAction == PartySpellUtilityActionKind::LloydsBeaconRecall);
        }
    }

    spellCommitted();
    result.status = PartySpellCastStatus::Succeeded;
    return result;
}

std::optional<std::string> PartySpellSystem::readinessRefusal(
    const Party &party,
    size_t casterIndex,
    const SpellEntry &spell)
{
    const Character *pCaster = party.member(casterIndex);
    const uint32_t spellId = uint32_t(spell.id);

    if (pCaster == nullptr)
    {
        return Engine::tr(SpellFailedText);
    }

    const std::string name = Engine::localize(partySpellName(&party, *pCaster, spell), "spell");
    // A spell that casts as another keeps that spell's cooldown and rules (castSpell).
    const uint32_t baseSpellId = castsAsSpellId(spellId);

    if (const float cooldownLeft = spellCooldownRemaining(*pCaster, baseSpellId); cooldownLeft > 0.0f)
    {
        return Engine::tr("{spell} is ready again in {seconds} s",
            {{"spell", name}, {"seconds", int(std::ceil(cooldownLeft))}});
    }

    if (isClassAbilitySpell(spellId))
    {
        if (std::optional<std::string> refusal = ClassAbilities::castRefusal(*pCaster, spellId, name))
        {
            return refusal;
        }

        if (std::optional<std::string> refusal =
                ClassAbilities::healthRefusal(*pCaster, spellId, party.reachableMaximumHealth(casterIndex)))
        {
            return refusal;
        }
    }

    // A Whirlwind under way takes no spell either (ClassAbilities::spinRefusal).
    if (std::optional<std::string> spinning = ClassAbilities::spinRefusal(*pCaster))
    {
        return spinning;
    }

    return party.rules().spells.castRefusal(party, casterIndex, baseSpellId);
}

bool PartySpellSystem::classAbilityRefusedNow(
    const Party &party,
    size_t casterIndex,
    const SpellEntry &spell,
    const IGameplayWorldRuntime *pWorldRuntime)
{
    const uint32_t spellId = uint32_t(spell.id);
    const Character *pCaster = party.member(casterIndex);

    if (pCaster == nullptr || !isClassAbilitySpell(spellId))
    {
        return false;
    }

    if (readinessRefusal(party, casterIndex, spell))
    {
        return true;
    }

    if (pWorldRuntime == nullptr)
    {
        return false;
    }

    if (spellId == spellIdValue(SpellId::RunesThunderclap))
    {
        return !thunderclapFindsMonster(*pCaster, *pWorldRuntime, pWorldRuntime->partyX(), pWorldRuntime->partyY(),
            pWorldRuntime->partyFootZ(), pWorldRuntime->gameplayCameraYawRadians());
    }

    const float range = ClassAbilities::targetRange(*pCaster, spellId);

    if (range <= 0.0f)
    {
        return false;
    }

    for (size_t actorIndex = 0; actorIndex < pWorldRuntime->mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState actor = {};

        if (pWorldRuntime->actorRuntimeState(actorIndex, actor) && !actor.isDead && !actor.isInvisible
            && actor.hostileToParty
            && std::hypot(actor.preciseX - pWorldRuntime->partyX(), actor.preciseY - pWorldRuntime->partyY(),
                   actor.preciseZ - pWorldRuntime->partyFootZ()) - float(actor.radius)
                <= range)
        {
            return false;
        }
    }

    return true;
}

std::optional<uint32_t> PartySpellSystem::manaCost(
    const Party &party,
    const Character &caster,
    const SpellTable &spellTable,
    uint32_t spellId)
{
    const SpellEntry *pOwnEntry = spellTable.findById(static_cast<int>(spellId));
    // The base spell of one that casts as another (castSpell): the rules cost it; its own row gives the points.
    const SpellEntry *pSpellEntry = spellTable.findById(static_cast<int>(castsAsSpellId(spellId)));
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;

    if (pOwnEntry == nullptr || pSpellEntry == nullptr
        || !resolveSpellSkill(caster, spellId, {}, skillLevel, skillMastery))
    {
        return std::nullopt;
    }

    if (!resolveBackendSpellRule(&party, spellId, skillMastery))
    {
        return std::nullopt;
    }

    CharacterSpellCast cast = {};
    cast.pCaster = &caster;
    cast.pItemTable = party.itemTable();
    cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    cast.pSpell = pSpellEntry;
    cast.mastery = skillMastery;
    cast.skillLevel = skillLevel;
    cast.partyCount = int(std::max<size_t>(1, party.members().size()));

    // A class ability spends the class bar, not SP (ClassAbilities.h).
    if (isClassAbilitySpell(spellId))
    {
        return 0u;
    }

    const SpellMasteryNumbers numbers = spellNumbersAtMastery(*pOwnEntry, skillMastery);
    const uint32_t cost = static_cast<uint32_t>(party.rules().spells.manaCost(cast, numbers.manaCost));
    // A party pays an Arcane Missiles volley whole at the cast; a solo hero's channel pays missile by missile.
    const bool volley = isSpellId(spellId, SpellId::ArcaneMissiles) && !party.soloRun();
    return volley ? cost * std::max<uint32_t>(1, numbers.projectileCount) : cost;
}

std::optional<PartySpellSystem::DamagePreview> PartySpellSystem::damagePreview(
    const Party &party,
    const Character &caster,
    const SpellTable &spellTable,
    uint32_t spellId,
    int mapSpellDamagePercent)
{
    // The base spell's row for a spell that casts as another; the skill is its own school's.
    const SpellEntry *pSpellEntry = spellTable.findById(static_cast<int>(castsAsSpellId(spellId)));
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;

    if (pSpellEntry == nullptr || !resolveSpellSkill(caster, spellId, {}, skillLevel, skillMastery))
    {
        return std::nullopt;
    }

    const std::optional<BackendSpellRule> rule = resolveBackendSpellRule(&party, spellId, skillMastery);

    if (!rule)
    {
        return std::nullopt;
    }

    CharacterSpellCast cast = {};
    cast.pCaster = &caster;
    cast.pItemTable = party.itemTable();
    cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    cast.pSpell = pSpellEntry;
    cast.mastery = skillMastery;
    cast.skillLevel = skillLevel;
    cast.partyCount = int(std::max<size_t>(1, party.members().size()));
    const std::optional<SpellDamagePreview> hit = party.rules().combat.spellDamagePreview(cast);

    if (!hit)
    {
        return std::nullopt;
    }

    DamagePreview preview;
    preview.hit = *hit;
    const SpellEntry *pOwnEntry = spellTable.findById(int(spellId));
    const int percent = pOwnEntry != nullptr ? pOwnEntry->partyDamagePercent : 100;
    preview.hit.minimum = casterSpellDamage(party, caster, hit->minimum, mapSpellDamagePercent, percent);
    preview.hit.average = casterSpellDamage(party, caster, hit->average, mapSpellDamagePercent, percent);
    preview.hit.maximum = casterSpellDamage(party, caster, hit->maximum, mapSpellDamagePercent, percent);
    // Ice Blast's ball strikes as its shards, Arcane Missiles as a volley.
    preview.hits = rule->effectKind == PartySpellCastEffectKind::MultiProjectile
            || isSpellId(castsAsSpellId(spellId), SpellId::IceBlast)
            || isSpellId(castsAsSpellId(spellId), SpellId::ArcaneMissiles)
        ? spellNumbersAtMastery(*pSpellEntry, skillMastery).projectileCount
        : 1;
    return preview;
}

std::optional<int> PartySpellSystem::healAmount(
    const Party &party,
    const Character &caster,
    const SpellTable &spellTable,
    uint32_t spellId)
{
    // The base spell's row for a spell that casts as another; the skill is its own school's.
    const SpellEntry *pSpellEntry = spellTable.findById(static_cast<int>(castsAsSpellId(spellId)));
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;

    if (pSpellEntry == nullptr || !resolveSpellSkill(caster, spellId, {}, skillLevel, skillMastery))
    {
        return std::nullopt;
    }

    CharacterSpellCast cast = {};
    cast.pCaster = &caster;
    cast.pItemTable = party.itemTable();
    cast.pStandardItemEnchantTable = party.standardItemEnchantTable();
    cast.pSpecialItemEnchantTable = party.specialItemEnchantTable();
    cast.pSpell = pSpellEntry;
    cast.mastery = skillMastery;
    cast.skillLevel = skillLevel;
    cast.partyCount = int(std::max<size_t>(1, party.members().size()));

    if (const std::optional<int> rulesetHeal = party.rules().spells.healAmount(cast))
    {
        return rulesetHeal;
    }

    return spellIdFromValue(castsAsSpellId(spellId)) == SpellId::Heal
        ? std::optional<int>(standardHealAmount(skillMastery, skillLevel))
                                                      : std::nullopt;
}

std::optional<PartySpellSystem::HealPreview> PartySpellSystem::healPreview(
    const Party &party,
    const Character &caster,
    const SpellTable &spellTable,
    uint32_t spellId)
{
    // A class spell in a heal's slot (MAW's Death Knight has Blood Leech in Heal's) is another spell.
    if (party.rules().spells.classSpellMastery(caster, spellId))
    {
        return std::nullopt;
    }

    const SpellEntry *pOwnEntry = spellTable.findById(static_cast<int>(spellId));
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;

    // A known spell above the caster's mastery (after a skill reset) cannot be cast.
    if (pOwnEntry == nullptr || !resolveSpellSkill(caster, spellId, {}, skillLevel, skillMastery)
        || skillMastery < pOwnEntry->requiredMastery)
    {
        return std::nullopt;
    }

    const SpellId spell = spellIdFromValue(castsAsSpellId(spellId));
    std::optional<int> amount = healAmount(party, caster, spellTable, spellId);

    // Standard's party heals are left out of healAmount: its callers choose a single target.
    if (!amount && spell == SpellId::PowerCure)
    {
        amount = standardPowerCureAmount(skillLevel);
    }
    else if (!amount && spell == SpellId::SharedLife)
    {
        amount = standardSharedLifeAmount(skillMastery, skillLevel);
    }

    if (!amount || *amount <= 0)
    {
        return std::nullopt;
    }

    HealPreview preview;
    preview.amount = *amount;
    preview.reach = spell == SpellId::PowerCure ? HealReach::EveryMember
        : spell == SpellId::SharedLife          ? HealReach::SharedPool
                                                : HealReach::OneMember;
    return preview;
}

// Meteor Shower and Starburst rain down on the point itself rather than flying towards it. The far point's height is
// kept low, the party's feet or the far point, whichever is lower: the outdoor cast and the marker lift it to the
// ground under it, so a far mountain top or a flying party does not burst it in the air.
bx::Vec3 PartySpellSystem::resolveFallingSpellTargetPoint(
    const IGameplayWorldRuntime &worldRuntime,
    uint32_t spellId,
    const bx::Vec3 &targetPoint)
{
    spellId = castsAsSpellId(spellId);

    if (!isSpellId(spellId, SpellId::MeteorShower) && !isSpellId(spellId, SpellId::Starburst))
    {
        return targetPoint;
    }

    const float dx = targetPoint.x - worldRuntime.partyX();
    const float dy = targetPoint.y - worldRuntime.partyY();
    const float distance = std::sqrt(dx * dx + dy * dy);

    if (distance <= FallingSpellTargetRange)
    {
        return targetPoint;
    }

    const float scale = FallingSpellTargetRange / distance;
    return {
        worldRuntime.partyX() + dx * scale,
        worldRuntime.partyY() + dy * scale,
        std::min(worldRuntime.partyFootZ(), targetPoint.z)
    };
}

bool PartySpellSystem::isActorWithinSpellTargetRange(const IGameplayWorldRuntime &worldRuntime, size_t actorIndex)
{
    GameplayRuntimeActorState actor = {};

    if (!worldRuntime.actorRuntimeState(actorIndex, actor))
    {
        return false;
    }

    const float dx = actor.preciseX - worldRuntime.partyX();
    const float dy = actor.preciseY - worldRuntime.partyY();
    const float dz = actor.preciseZ - worldRuntime.partyFootZ();
    return dx * dx + dy * dy + dz * dz <= SpellActorTargetRange * SpellActorTargetRange;
}

bool PartySpellSystem::isUsableSpellActorTarget(
    const IGameplayWorldRuntime &worldRuntime,
    size_t actorIndex,
    bool requireHostile)
{
    GameplayRuntimeActorState actor = {};

    if (!worldRuntime.actorRuntimeState(actorIndex, actor)
        || actor.isDead
        || actor.isInvisible
        || (requireHostile && !actor.hostileToParty))
    {
        return false;
    }

    return isActorWithinSpellTargetRange(worldRuntime, actorIndex);
}

std::optional<size_t> PartySpellSystem::quickCastActorTarget(
    const IGameplayWorldRuntime &worldRuntime,
    const SpellRules &spellRules,
    uint32_t spellId)
{
    // A spell that casts as another picks as that spell does.
    spellId = castsAsSpellId(spellId);
    std::vector<size_t> visible = worldRuntime.spellActionVisibleHostileActorIndices();
    std::erase_if(visible, [&worldRuntime](size_t actorIndex)
        {
            return !isUsableSpellActorTarget(worldRuntime, actorIndex, true);
        });

    if (!spellRules.quickCastSpreadsDebuff(spellId))
    {
        return visible.empty() ? std::nullopt : std::optional<size_t>(visible.front());
    }

    constexpr float MaxDistance = 4800.0f;
    const SpellId spell = spellIdFromValue(spellId);
    const MonsterTable *pMonsterTable = worldRuntime.monsterTable();
    std::optional<size_t> target;
    float soonest = std::numeric_limits<float>::max();

    for (size_t actorIndex : visible)
    {
        GameplayRuntimeActorState actor = {};
        GameplayActorInspectState debuffs = {};

        if (!worldRuntime.actorRuntimeState(actorIndex, actor)
            || !worldRuntime.actorInspectState(actorIndex, 0, debuffs))
        {
            continue;
        }

        const float dx = actor.preciseX - worldRuntime.partyX();
        const float dy = actor.preciseY - worldRuntime.partyY();
        const float dz = actor.preciseZ - worldRuntime.partyFootZ();

        // Not a monster no crowd control holds (MAW's Unstoppable bosses, castCCSpell).
        if (dx * dx + dy * dy + dz * dz > MaxDistance * MaxDistance
            || spellRules.ignoresCrowdControl(actor.rulesetFacts))
        {
            continue;
        }

        if (spell == SpellId::ControlUndead)
        {
            const MonsterTable::MonsterStatsEntry *pStats =
                pMonsterTable != nullptr ? pMonsterTable->findStatsById(actor.monsterId) : nullptr;

            if (pStats == nullptr || !pStats->hasKind(MonsterKind::Undead))
            {
                continue;
            }
        }

        // The time left on this spell's debuff; MAW keeps Charm, Berserk and Enslave apart, our actors hold one
        // control.
        const auto controlFor = [&debuffs](GameplayActorControlMode mode)
        {
            return debuffs.controlMode == mode ? debuffs.controlRemainingSeconds : 0.0f;
        };
        float remaining = 0.0f;

        switch (spell)
        {
            case SpellId::Slow:
                remaining = debuffs.slowRemainingSeconds;
                break;
            case SpellId::Paralyze:
                remaining = debuffs.paralyzeRemainingSeconds;
                break;
            case SpellId::DarkGrasp:
                remaining = debuffs.darkGraspRemainingSeconds;
                break;
            case SpellId::Berserk:
                remaining = controlFor(GameplayActorControlMode::Berserk);
                break;
            case SpellId::Enslave:
            case SpellId::ControlUndead:
                remaining = std::max(controlFor(GameplayActorControlMode::Enslaved),
                    controlFor(GameplayActorControlMode::ControlUndead));
                break;
            default:
                remaining = controlFor(GameplayActorControlMode::Charm);
                break;
        }

        if (remaining < soonest)
        {
            soonest = remaining;
            target = actorIndex;
        }
    }

    return target;
}

bool PartySpellSystem::hasQuickCastCharacterTarget(uint32_t spellId)
{
    switch (spellIdFromValue(castsAsSpellId(spellId)))
    {
        case SpellId::Heal:
        case SpellId::CureDisease:
        case SpellId::RemoveCurse:
        case SpellId::RemoveFear:
        case SpellId::CureParalysis:
        case SpellId::CureInsanity:
        case SpellId::CureWeakness:
        case SpellId::CurePoison:
        case SpellId::RaiseDead:
        case SpellId::Resurrection:
        case SpellId::StoneToFlesh:
            return true;
        default:
            return false;
    }
}

std::optional<size_t> PartySpellSystem::quickCastCharacterTarget(
    const Party &party,
    size_t casterIndex,
    uint32_t spellId,
    const SpellTable *pSpellTable)
{
    // Every combatant, MM9's hirelings too (OY-583). Measured against the HP a member can reach: what its auras hold
    // back (MAW's legendary 32) never fills.
    const auto share = [&party](size_t memberIndex)
    {
        return double(party.combatant(memberIndex)->health) / party.reachableMaximumHealth(memberIndex);
    };
    const auto has = [](const Character &member, std::initializer_list<CharacterCondition> conditions)
    {
        return std::any_of(conditions.begin(), conditions.end(),
            [&member](CharacterCondition condition)
            {
                return member.conditions.test(size_t(condition));
            });
    };
    using enum CharacterCondition;
    const std::initializer_list<CharacterCondition> beyondHealing = {Dead, Eradicated, Petrified};

    // The member who has what the spell cures (the dead for the revivals), the lowest HP share first; a cure passes the
    // dead, eradicated and petrified by (STD2-4).
    const auto withCondition = [&](std::initializer_list<CharacterCondition> conditions,
                                   bool skipBeyondHealing = false) -> std::optional<size_t>
    {
        std::optional<size_t> target;

        for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
        {
            const Character &member = *party.combatant(memberIndex);

            if (has(member, conditions) && !(skipBeyondHealing && has(member, beyondHealing))
                && (!target || share(memberIndex) < share(*target)))
            {
                target = memberIndex;
            }
        }

        return target;
    };

    switch (spellIdFromValue(castsAsSpellId(spellId)))
    {
        case SpellId::RaiseDead:
            return withCondition({Dead});
        case SpellId::Resurrection:
        {
            const Character *pCaster = party.member(casterIndex);
            if (!pCaster || !pSpellTable || !healAmount(party, *pCaster, *pSpellTable, spellId))
            {
                return withCondition({Dead, Eradicated});
            }

            // MAW revives the first casualty. Otherwise heal the lowest fraction, waking the closest to zero first.
            std::optional<size_t> wounded;
            for (size_t i = 0; i < party.combatantCount(); ++i)
            {
                const Character &member = *party.combatant(i);
                if (has(member, {Dead, Eradicated}))
                {
                    return i;
                }
                if (has(member, {Petrified}) || member.health >= party.reachableMaximumHealth(i))
                {
                    continue;
                }

                const bool bothDown = wounded && member.health <= 0 && party.combatant(*wounded)->health <= 0;
                if (!wounded
                    || (bothDown ? member.health > party.combatant(*wounded)->health : share(i) < share(*wounded)))
                {
                    wounded = i;
                }
            }
            return wounded;
        }
        case SpellId::StoneToFlesh:
            return withCondition({Petrified});
        default:
            break;
    }

    // A heal goes where it does the most: to the lowest share among members at or below a third of their maximum,
    // else to whoever gains the most HP from this cast, ties to the lowest share. Never to the dead, petrified or
    // whole.
    const Character *pCaster = party.member(casterIndex);
    const std::optional<int> heal = pCaster != nullptr && pSpellTable != nullptr
        ? healAmount(party, *pCaster, *pSpellTable, spellId)
        : std::nullopt;

    if (heal)
    {
        std::optional<size_t> endangered;
        std::optional<size_t> bestGain;
        int bestGainAmount = 0;

        for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
        {
            const Character &member = *party.combatant(memberIndex);
            const int missing = party.reachableMaximumHealth(memberIndex) - member.health;

            if (missing <= 0 || has(member, beyondHealing))
            {
                continue;
            }

            if (share(memberIndex) <= 1.0 / 3.0 && (!endangered || share(memberIndex) < share(*endangered)))
            {
                endangered = memberIndex;
            }

            const int gain = std::min(*heal, missing);

            if (!bestGain || gain > bestGainAmount
                || (gain == bestGainAmount && share(memberIndex) < share(*bestGain)))
            {
                bestGain = memberIndex;
                bestGainAmount = gain;
            }
        }

        if (endangered || bestGain)
        {
            return endangered ? endangered : bestGain;
        }

        // Nobody wounded: a heal that also cures (MAW's Greater Heal, Remove Curse) goes to the condition below.
    }

    switch (spellIdFromValue(castsAsSpellId(spellId)))
    {
        case SpellId::RemoveCurse:
            return withCondition({Cursed}, true);
        case SpellId::RemoveFear:
            return withCondition({Fear}, true);
        case SpellId::CureParalysis:
            return withCondition({Paralyzed}, true);
        case SpellId::CureInsanity:
            return withCondition({Insane}, true);
        case SpellId::CureWeakness:
            return withCondition({Weak}, true);
        case SpellId::CurePoison:
            return withCondition({PoisonWeak, PoisonMedium, PoisonSevere}, true);
        case SpellId::CureDisease:
            return withCondition({DiseaseWeak, DiseaseMedium, DiseaseSevere}, true);
        default:
            break;
    }

    // Any other spell on a member (buffs): the wounded member with the fewest hit points.
    std::optional<size_t> target;

    for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
    {
        const Character &member = *party.combatant(memberIndex);

        if (member.health >= party.reachableMaximumHealth(memberIndex) || has(member, beyondHealing))
        {
            continue;
        }

        if (!target || member.health < party.combatant(*target)->health)
        {
            target = memberIndex;
        }
    }

    return target;
}

namespace
{
// The buff on members a spell gives (castSpell's CharacterBuff spells).
std::optional<CharacterBuffId> characterBuffOfSpell(SpellId spell)
{
    switch (spell)
    {
        case SpellId::Bless:
            return CharacterBuffId::Bless;
        case SpellId::Preservation:
            return CharacterBuffId::Preservation;
        case SpellId::Regeneration:
            return CharacterBuffId::Regeneration;
        case SpellId::Hammerhands:
            return CharacterBuffId::Hammerhands;
        case SpellId::PainReflection:
            return CharacterBuffId::PainReflection;
        case SpellId::Glamour:
            return CharacterBuffId::Glamour;
        case SpellId::Mistform:
            return CharacterBuffId::Mistform;
        default:
            return std::nullopt;
    }
}

// The party buffs an upkeep cast of the spell keeps up: its own, or those a spell of several always gives
// (applyCompositePartyBuff; not Hour of Power's Haste, which a weak member stops).
std::vector<PartyBuffId> upkeepPartyBuffs(const Party &party, uint32_t spellId)
{
    using enum PartyBuffId;

    switch (spellIdFromValue(castsAsSpellId(spellId)))
    {
        case SpellId::DayOfProtection:
            return {BodyResistance, MindResistance, FireResistance, WaterResistance, AirResistance, EarthResistance,
                FeatherFall, WizardEye};
        case SpellId::HourOfPower:
            return {Heroism, Shield, Stoneskin};
        case SpellId::TravelersBoon:
            return {TorchLight, WizardEye, FeatherFall};
        case SpellId::Levitate:
            return {Levitate, WaterWalk, FeatherFall};
        default:
            break;
    }

    const std::optional<PartyBuffId> buff = PartySpellSystem::partyBuffOfSpell(party, spellId);
    return buff ? std::vector<PartyBuffId>{*buff} : std::vector<PartyBuffId>{};
}

// How long the buff of a cast by this member lasts, in game seconds (castSpell's skill and durations); nothing for a
// spell without one or a caster without the skill.
std::optional<float> castBuffSeconds(const Party &party, const Character &caster, uint32_t spellId)
{
    uint32_t skillLevel = 0;
    SkillMastery mastery = SkillMastery::None;

    if (!resolveSpellSkill(caster, spellId, PartySpellCastRequest{}, skillLevel, mastery))
    {
        if (party.rules().spells.classSpellMastery(caster, spellId) != SkillMastery::None
            || !caster.knowsSpell(spellId))
        {
            return std::nullopt;
        }

        skillLevel = 0;
        mastery = SkillMastery::Normal;
    }

    const std::optional<BackendSpellRule> rule = resolveBackendSpellRule(&party, spellId, mastery);

    // A spell that casts as another lasts as that spell does.
    const uint32_t baseSpellId = castsAsSpellId(spellId);

    if (rule && rule->effectKind == PartySpellCastEffectKind::CharacterBuff)
    {
        return resolveCharacterBuffDurationSeconds(baseSpellId, skillLevel, mastery);
    }

    if (!rule || rule->effectKind != PartySpellCastEffectKind::PartyBuff)
    {
        return std::nullopt;
    }

    return rule->partyBuffId == PartyBuffId::FleetFoot
        ? fleetFootDurationSeconds(skillLevel, mastery)
        : party.rules().spells.partyBuffSeconds(party, baseSpellId, skillLevel, mastery, false)
              .value_or(resolvePartyBuffDurationSeconds(baseSpellId, skillLevel, mastery));
}

bool beyondHealing(const Character &member)
{
    return member.conditions.test(size_t(CharacterCondition::Dead))
        || member.conditions.test(size_t(CharacterCondition::Eradicated))
        || member.conditions.test(size_t(CharacterCondition::Petrified));
}
}

bool PartySpellSystem::isUpkeepSpell(uint32_t spellId)
{
    const SpellId spell = spellIdFromValue(castsAsSpellId(spellId));

    if (spell == SpellId::SummonMendAlly || spell == SpellId::SummonWardAlly || spell == SpellId::SummonEmpowerAlly)
    {
        return true;
    }

    if (spell == SpellId::Invisibility || spell == SpellId::GuardianAngel)
    {
        return false;
    }

    if (hasQuickCastCharacterTarget(spellId) || spell == SpellId::PowerCure || spell == SpellId::Awaken
        || characterBuffOfSpell(spell))
    {
        return true;
    }

    const std::optional<PartySpellDescriptor> descriptor = describeSpell(spellId);
    return descriptor && descriptor->effectKind == PartySpellCastEffectKind::PartyBuff;
}

bool PartySpellSystem::isUpkeepBuffSpell(uint32_t spellId)
{
    const SpellId spell = spellIdFromValue(castsAsSpellId(spellId));
    return isUpkeepSpell(spellId) && !isSummoningSpell(spellId) && !hasQuickCastCharacterTarget(spellId)
        && spell != SpellId::PowerCure
        && spell != SpellId::Awaken;
}

std::optional<PartySpellSystem::UpkeepNeed> PartySpellSystem::upkeepNeed(
    const Party &party,
    size_t casterIndex,
    uint32_t spellId,
    const SpellTable *pSpellTable,
    std::optional<uint16_t> renewBelowMinutes)
{
    const Character *pCaster = party.member(casterIndex);

    if (pCaster == nullptr || !isUpkeepSpell(spellId)
        || party.rules().spells.castsAsAura(party, casterIndex, castsAsSpellId(spellId)))
    {
        return std::nullopt;
    }

    if (isSummoningSpell(spellId))
    {
        float lowestPetHealth = 1.0f;
        return summoningOrderDue(party, casterIndex, spellId, lowestPetHealth)
            ? std::optional<UpkeepNeed>(UpkeepNeed{}) : std::nullopt;
    }

    const SpellId spell = spellIdFromValue(castsAsSpellId(spellId));

    if (hasQuickCastCharacterTarget(spellId))
    {
        const std::optional<size_t> target = quickCastCharacterTarget(party, casterIndex, spellId, pSpellTable);
        return target ? std::optional<UpkeepNeed>(UpkeepNeed{target}) : std::nullopt;
    }

    if (spell == SpellId::PowerCure || spell == SpellId::Awaken)
    {
        for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
        {
            const Character &member = *party.combatant(memberIndex);
            const bool needs = spell == SpellId::Awaken
                ? member.conditions.test(size_t(CharacterCondition::Asleep))
                : !beyondHealing(member) && member.health < party.reachableMaximumHealth(memberIndex);

            if (needs)
            {
                return UpkeepNeed{};
            }
        }

        return std::nullopt;
    }

    const std::optional<float> castSeconds = castBuffSeconds(party, *pCaster, spellId);

    // A cast that gives no time would be due again at once.
    if (!castSeconds || *castSeconds <= 0.0f)
    {
        return std::nullopt;
    }

    if (const std::optional<CharacterBuffId> buff = characterBuffOfSpell(spell))
    {
        std::optional<size_t> target;
        float leastSeconds = 0.0f;

        for (size_t memberIndex = 0; memberIndex < party.combatantCount(); ++memberIndex)
        {
            // Mistform is the caster's own.
            if (beyondHealing(*party.combatant(memberIndex))
                || (spell == SpellId::Mistform && memberIndex != casterIndex))
            {
                continue;
            }

            const CharacterBuffState *pState = party.characterBuff(memberIndex, *buff);
            const float remainingSeconds = pState != nullptr ? pState->remainingSeconds : 0.0f;

            if (upkeepBuffDue(remainingSeconds, *castSeconds, renewBelowMinutes)
                && (!target || remainingSeconds < leastSeconds))
            {
                target = memberIndex;
                leastSeconds = remainingSeconds;
            }
        }

        return target ? std::optional<UpkeepNeed>(UpkeepNeed{target}) : std::nullopt;
    }

    for (const PartyBuffId buff : upkeepPartyBuffs(party, spellId))
    {
        const PartyBuffState *pState = party.partyBuff(buff);

        if (upkeepBuffDue(pState != nullptr ? pState->remainingSeconds : 0.0f, *castSeconds, renewBelowMinutes))
        {
            return UpkeepNeed{};
        }
    }

    return std::nullopt;
}

std::optional<PartyBuffId> PartySpellSystem::partyBuffOfSpell(const Party &party, uint32_t spellId)
{
    const std::optional<BackendSpellRule> rule = resolveBackendSpellRule(&party, spellId, SkillMastery::Grandmaster);
    return rule && rule->effectKind == PartySpellCastEffectKind::PartyBuff
        ? std::optional<PartyBuffId>(rule->partyBuffId)
        : std::nullopt;
}

const char *PartySpellSystem::spellcastingRefusalText(const IGameplayWorldRuntime &worldRuntime)
{
    return worldRuntime.isUnderwaterMap() ? UnderwaterText : NoSpellsHereText;
}

std::optional<PartySpellDescriptor> PartySpellSystem::describeSpell(uint32_t spellId)
{
    const std::optional<BackendSpellRule> rule = resolveBackendSpellRule(nullptr, spellId, SkillMastery::Grandmaster);

    if (!rule)
    {
        return std::nullopt;
    }

    PartySpellDescriptor descriptor = {};
    descriptor.spellId = spellId;
    descriptor.targetKind = rule->targetKind;
    descriptor.effectKind = rule->effectKind;

    if (rule->effectKind == PartySpellCastEffectKind::PartyBuff)
    {
        descriptor.partyBuff = rule->partyBuffId;
    }

    return descriptor;
}

std::optional<std::string> PartySpellSystem::townPortalRefusal(
    const Party &party, const IGameplayWorldRuntime &worldRuntime)
{
    switch (townPortalBlock(party, worldRuntime))
    {
        case TownPortalBlock::Map:
            return Engine::tr(SpellFailedText);
        case TownPortalBlock::Enemies:
            return party.rules().monsters.teleportBlockedText(true);
        case TownPortalBlock::None:
            break;
    }

    return std::nullopt;
}

bool PartySpellSystem::worldAllowsSpell(const Party &party, const IGameplayWorldRuntime &worldRuntime, uint32_t spellId)
{
    const SpellId spell = spellIdFromValue(castsAsSpellId(spellId));
    const bool sunrayIndoors =
        spell == SpellId::Sunray && spellsIndoors(worldRuntime) && party.rules().spells.sunrayWorksIndoors();

    if (!sunrayIndoors && spellWorldAvailabilityFailure(party, spell, worldRuntime))
    {
        return false;
    }

    return spell != SpellId::Sunray || sunrayIndoors
        || (worldRuntime.currentHour() >= 5 && worldRuntime.currentHour() < 21);
}
}
