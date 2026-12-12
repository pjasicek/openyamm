#include "game/gameplay/GameplaySpellActionController.h"
#include "engine/Localization.h"

#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/party/Party.h"
#include "game/party/SpellIds.h"
#include "game/party/SpellSchool.h"
#include "game/rules/ArcaneSpellRules.h"
#include "game/rules/GameRules.h"
#include "game/tables/SpellTable.h"

namespace OpenYAMM::Game
{
GameplaySpellActionController::SpellActionResult GameplaySpellActionController::tryBeginQuickSpellCast(
    GameplayScreenRuntime &runtime,
    GameplaySpellService &spellService,
    const TargetQueries &targetQueries,
    std::optional<size_t> extraSlot,
    const std::string &barSpellName)
{
    // An MM9 hireling has no spellbook: its quick cast is its attack or spell (MM9 sends both the same way, 9.2).
    if (const Party *pParty = runtime.party(); pParty != nullptr && pParty->activeHireling() != nullptr)
    {
        return SpellActionResult::AttackFallback;
    }

    const GameplaySpellService::QuickSpellStartResolution resolution =
        spellService.tryStartQuickSpellCast(runtime, targetQueries, extraSlot, barSpellName);

    if (resolution.disposition == GameplaySpellService::QuickSpellStartDisposition::AttackFallback)
    {
        return SpellActionResult::AttackFallback;
    }

    if (resolution.disposition == GameplaySpellService::QuickSpellStartDisposition::CastStarted)
    {
        return SpellActionResult::CastStarted;
    }

    return SpellActionResult::Failed;
}

bool GameplaySpellActionController::prepareViewModelCast(
    GameplayScreenRuntime &runtime,
    const Character &caster,
    const std::string &spellName,
    std::optional<size_t> orderTarget)
{
    const SpellTable *pSpellTable = runtime.spellTable();
    const SpellEntry *pSpell = pSpellTable != nullptr && !spellName.empty()
        ? pSpellTable->findByName(spellName, spellKnownBy(caster)) : nullptr;
    if (pSpell == nullptr)
    {
        return false;
    }
    GameplayScreenRuntime::ViewModelLink &link = runtime.viewModelLink();
    link.fingerTarget.reset();
    const std::optional<PartySpellDescriptor> descriptor = PartySpellSystem::describeSpell(uint32_t(pSpell->id));
    // A spell that opens a window to finish the cast (an item to enchant, Town Portal's destinations, Telekinesis)
    // casts at once, as it does without arms: the window takes over.
    if (descriptor && (descriptor->targetKind == PartySpellCastTargetKind::InventoryItem
            || descriptor->targetKind == PartySpellCastTargetKind::UtilityUi
            || descriptor->targetKind == PartySpellCastTargetKind::TelekinesisTarget))
    {
        return false;
    }
    // Whirlwind spins at the press: its spins are the arms' motion (strikeWhirlwindSpins), with no cast gesture first.
    if (spellIdFromValue(uint32_t(pSpell->id)) == SpellId::FuryWhirlwind)
    {
        return false;
    }
    // A class ability its cast would refuse (cooldown, bar, Second Wind unhurt, Thunder Bolt with no monster in
    // reach) is cast at once instead: the refusal shows, and no gesture plays for a cast that never happens.
    const Party *pCasterParty = runtime.party();
    size_t casterIndex = 0;
    while (pCasterParty != nullptr && casterIndex < pCasterParty->memberCount()
        && pCasterParty->member(casterIndex) != &caster)
    {
        ++casterIndex;
    }
    if (pCasterParty != nullptr && casterIndex < pCasterParty->memberCount()
        && PartySpellSystem::classAbilityRefusedNow(*pCasterParty, casterIndex, *pSpell, runtime.worldRuntime()))
    {
        return false;
    }
    const PartySpellCastEffectKind effect = descriptor ? descriptor->effectKind : PartySpellCastEffectKind::Projectile;
    // Heals, buffs and cures gather on the caster (Oblivion's castself); missiles and spells on monsters reach out.
    link.castSelf = effect == PartySpellCastEffectKind::PartyBuff || effect == PartySpellCastEffectKind::CharacterBuff
        || effect == PartySpellCastEffectKind::CharacterRestore || effect == PartySpellCastEffectKind::PartyRestore
        || effect == PartySpellCastEffectKind::Jump || effect == PartySpellCastEffectKind::UtilityUi;
    const std::optional<std::string> school = resolveMagicSkillName(uint32_t(pSpell->id));
    link.castSchool = school.value_or(pSpell->schoolName);
    // The spell's recovery at the caster's mastery in its school, in the original's ticks (128 per 2.13 s).
    const CharacterSkill *pSkill = school ? caster.findSkill(*school) : nullptr;
    const SkillMastery mastery = pSkill != nullptr && pSkill->mastery != SkillMastery::None
        ? pSkill->mastery : SkillMastery::Normal;
    constexpr float RealtimeSecondsPerTick = 2.133333333333333f / 128.0f;
    // A solo hero's real recovery where the solo rules have their own: the recovery after an Arcane Missiles channel
    // (the channel itself has none).
    const Party *pParty = runtime.party();
    if (pParty && isSpellId(uint32_t(pSpell->id), SpellId::FingerOfDeath))
    {
        const IGameplayWorldRuntime *pWorld = runtime.worldRuntime();
        if (!pWorld)
        {
            return false;
        }

        link.fingerTarget = orderTarget ? orderTarget : pWorld->spellActionHoveredActorIndex();
        if (!link.fingerTarget)
        {
            link.fingerTarget = PartySpellSystem::quickCastActorTarget(*pWorld, pParty->rules().spells, pSpell->id);
        }
        if (!link.fingerTarget)
        {
            return false;
        }
    }
    const bool solo = pParty != nullptr && pParty->soloRun();
    int recoveryTicks = spellNumbersAtMastery(*pSpell, mastery).recoveryTicks;

    if (solo && spellIdFromValue(uint32_t(pSpell->id)) == SpellId::ArcaneMissiles)
    {
        recoveryTicks = ArcaneSpell::MissilesChannelRecoveryTicks;
    }

    link.swingRecoverySeconds = float(recoveryTicks) * RealtimeSecondsPerTick;
    return true;
}

GameplaySpellActionController::AttackCastResult GameplaySpellActionController::tryBeginAttackCast(
    GameplayScreenRuntime &runtime,
    GameplaySpellService &spellService,
    size_t casterMemberIndex,
    const std::string &attackSpellName,
    const TargetQueries &targetQueries)
{
    if (attackSpellName.empty())
    {
        return {};
    }

    const SpellTable *pSpellTable = runtime.spellTable();
    const Character *pCaster = runtime.partyReadOnly() != nullptr
        ? runtime.partyReadOnly()->member(casterMemberIndex)
        : nullptr;
    const SpellEntry *pAttackSpellEntry = pSpellTable == nullptr ? nullptr
        : pCaster != nullptr ? pSpellTable->findByName(attackSpellName, spellKnownBy(*pCaster))
                             : pSpellTable->findByName(attackSpellName);

    if (pAttackSpellEntry == nullptr)
    {
        runtime.setStatusBarEvent(Engine::tr("Unknown attack spell"));
        return {
            .disposition = AttackCastDisposition::Failed,
            .followupUiActive = false,
        };
    }

    const GameplaySpellService::MemberSpellCastResolution castResolution =
        spellService.castSpellFromMember(
            runtime,
            casterMemberIndex,
            uint32_t(pAttackSpellEntry->id),
            pAttackSpellEntry->name,
            true,
            &targetQueries);

    if (castResolution.noTarget)
    {
        return {
            .disposition = AttackCastDisposition::NoTarget,
            .followupUiActive = false,
        };
    }

    if (!castResolution.castStarted)
    {
        return {
            .disposition = AttackCastDisposition::Failed,
            .followupUiActive = castResolution.followupUiActive,
        };
    }

    return {
        .disposition = AttackCastDisposition::CastStarted,
        .followupUiActive = castResolution.followupUiActive,
    };
}

GameplaySpellActionController::PendingTargetSelectionResult
GameplaySpellActionController::updatePendingTargetSelection(
    GameplayScreenState &screenState,
    GameplayScreenRuntime &runtime,
    GameplaySpellService &spellService,
    const PendingTargetSelectionInput &input)
{
    PendingTargetSelectionResult result = {};
    GameplayScreenState::PendingSpellTargetState &pendingTargetState = screenState.pendingSpellTarget();

    if (!pendingTargetState.active)
    {
        return result;
    }

    if (input.cancelPressed)
    {
        if (!pendingTargetState.cancelLatch)
        {
            spellService.clearPendingTargetSelection(runtime, Engine::tr("Spell canceled"));
            runtime.interactionState().menuToggleLatch = true;
            result.targetSelectionConsumed = true;
        }

        pendingTargetState.cancelLatch = true;
        return result;
    }

    pendingTargetState.cancelLatch = false;

    if (!input.confirmPressed)
    {
        pendingTargetState.clickLatch = false;
        return result;
    }

    if (pendingTargetState.clickLatch)
    {
        return result;
    }

    pendingTargetState.clickLatch = true;

    PartySpellCastRequest request = spellService.makePendingTargetSelectionRequest();
    const bool actorTargetAllowed =
        pendingTargetState.targetKind == PartySpellCastTargetKind::Actor
        || pendingTargetState.targetKind == PartySpellCastTargetKind::ActorOrCharacter;
    const bool characterTargetAllowed =
        pendingTargetState.targetKind == PartySpellCastTargetKind::Character
        || pendingTargetState.targetKind == PartySpellCastTargetKind::CharacterOrWorldTarget
        || pendingTargetState.targetKind == PartySpellCastTargetKind::ActorOrCharacter;
    const bool worldTargetAllowed =
        pendingTargetState.targetKind == PartySpellCastTargetKind::CharacterOrWorldTarget;

    if (actorTargetAllowed)
    {
        resolvePendingActorTarget(request, input.worldHit, runtime.worldRuntime());
    }

    if (characterTargetAllowed)
    {
        resolvePendingCharacterTarget(request, input.portraitMemberIndex);
    }

    if (worldTargetAllowed && input.worldHit.hasHit)
    {
        request.targetWorldHit = input.worldHit;
    }

    if (pendingTargetState.targetKind == PartySpellCastTargetKind::GroundPoint)
    {
        resolvePendingGroundTarget(
            request,
            input.worldHit,
            runtime.worldRuntime(),
            input.fallbackGroundTargetPoint);
    }

    if (pendingTargetState.targetKind == PartySpellCastTargetKind::TelekinesisTarget)
    {
        resolvePendingTelekinesisTarget(request, input.worldHit, runtime.worldRuntime());
    }

    if (!spellService.validatePendingTargetSelectionRequest(runtime, request))
    {
        return result;
    }

    const GameplaySpellService::PendingTargetResolution resolution =
        spellService.resolvePendingTargetSelectionCast(runtime, request);
    result.castResult = resolution.castResult;

    if (resolution.disposition != GameplaySpellService::PendingTargetResolutionDisposition::CastSucceeded)
    {
        return result;
    }

    spellService.clearPendingTargetSelection(runtime);
    result.castSucceeded = true;
    result.targetSelectionConsumed = true;
    return result;
}

std::optional<bx::Vec3> GameplaySpellActionController::resolveGroundTargetPointForWorldHit(
    const GameplayWorldHit &worldHit,
    const IGameplayWorldRuntime *pWorldRuntime,
    const std::optional<bx::Vec3> &fallbackGroundTargetPoint)
{
    if (!worldHit.hasHit)
    {
        return fallbackGroundTargetPoint;
    }

    if (worldHit.kind == GameplayWorldHitKind::Actor && worldHit.actor)
    {
        const size_t actorIndex = worldHit.actor->actorIndex;

        if (actorIndex != GameplayInvalidWorldIndex && pWorldRuntime != nullptr)
        {
            const std::optional<bx::Vec3> actorTargetPoint = pWorldRuntime->spellActionActorTargetPoint(actorIndex);

            if (actorTargetPoint)
            {
                return actorTargetPoint;
            }
        }

        return worldHit.actor->hitPoint;
    }

    if (worldHit.kind == GameplayWorldHitKind::Ground && worldHit.ground && worldHit.ground->isValid)
    {
        return worldHit.ground->worldPoint;
    }

    if (worldHit.worldItem)
    {
        return worldHit.worldItem->hitPoint;
    }

    if (worldHit.container)
    {
        return fallbackGroundTargetPoint;
    }

    if (worldHit.eventTarget)
    {
        return worldHit.eventTarget->hitPoint;
    }

    if (worldHit.object)
    {
        return worldHit.object->hitPoint;
    }

    return fallbackGroundTargetPoint;
}

bool GameplaySpellActionController::resolvePendingActorTarget(
    PartySpellCastRequest &request,
    const GameplayWorldHit &worldHit,
    const IGameplayWorldRuntime *pWorldRuntime)
{
    if (!worldHit.hasHit
        || worldHit.kind != GameplayWorldHitKind::Actor
        || !worldHit.actor
        || worldHit.actor->actorIndex == GameplayInvalidWorldIndex)
    {
        return false;
    }

    if (pWorldRuntime != nullptr
        && !isSpellId(request.spellId, SpellId::Reanimate)
        && !pWorldRuntime->spellActionActorTargetPoint(worldHit.actor->actorIndex))
    {
        return false;
    }

    // A clicked actor beyond spell reach is no target; the dead (Reanimate's corpses) are measured the same way.
    if (pWorldRuntime != nullptr
        && !PartySpellSystem::isActorWithinSpellTargetRange(*pWorldRuntime, worldHit.actor->actorIndex))
    {
        return false;
    }

    request.targetActorIndex = worldHit.actor->actorIndex;
    return true;
}

bool GameplaySpellActionController::resolvePendingCharacterTarget(
    PartySpellCastRequest &request,
    const std::optional<size_t> &portraitMemberIndex)
{
    if (!portraitMemberIndex)
    {
        return false;
    }

    request.targetCharacterIndex = *portraitMemberIndex;
    return true;
}

bool GameplaySpellActionController::resolvePendingGroundTarget(
    PartySpellCastRequest &request,
    const GameplayWorldHit &worldHit,
    const IGameplayWorldRuntime *pWorldRuntime,
    const std::optional<bx::Vec3> &fallbackGroundTargetPoint)
{
    const std::optional<bx::Vec3> groundTargetPoint =
        resolveGroundTargetPointForWorldHit(worldHit, pWorldRuntime, fallbackGroundTargetPoint);

    if (!groundTargetPoint)
    {
        return false;
    }

    request.hasTargetPoint = true;
    request.targetX = groundTargetPoint->x;
    request.targetY = groundTargetPoint->y;
    request.targetZ = groundTargetPoint->z;
    return true;
}

bool GameplaySpellActionController::resolvePendingTelekinesisTarget(
    PartySpellCastRequest &request,
    const GameplayWorldHit &worldHit,
    const IGameplayWorldRuntime *pWorldRuntime)
{
    if (!worldHit.hasHit || pWorldRuntime == nullptr || !pWorldRuntime->canActivateTelekinesisTarget(worldHit))
    {
        return false;
    }

    request.telekinesisTarget = worldHit;
    return true;
}
} // namespace OpenYAMM::Game
