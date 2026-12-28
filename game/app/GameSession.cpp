#include "game/app/GameSession.h"
#include "game/StringUtils.h"
#include "game/content/ContentModSelection.h"

#include "engine/Localization.h"
#include "game/audio/SoundIds.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/events/EvtEnums.h"
#include "game/events/ISceneEventContext.h"
#include "game/gameplay/GameplayActionController.h"
#include "game/gameplay/GameplayActorHitFeedback.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayInteractionController.h"
#include "game/gameplay/GameplayScreenController.h"
#include "game/gameplay/GenericActorDialog.h"
#include "game/gameplay/MercenaryRecruitmentRuntime.h"
#include "game/gameplay/PartyHostileAlert.h"
#include "game/items/InventoryBags.h"
#include "game/items/ItemGenerator.h"
#include "game/maps/MapIdentity.h"
#include "game/party/LentSkills.h"
#include "game/party/WorldSpells.h"
#include "game/rules/RandomStreams.h"
#include "game/rules/maw/MawRulesFactory.h"
#include "game/ui/GameplaySpellTargetingOverlayRenderer.h"
#include "game/ui/GameplayUiSkin.h"

#include <cassert>
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <unordered_set>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint32_t BlazenStormlanceRosterUnlockQBit = 435;
constexpr uint32_t RescuedBlazenStormlanceQBit = 1542;
// Event lightning strikes kept for a view that has not drawn them yet.
constexpr size_t MaxPendingLightningFlashes = 8;

uint64_t averageNanoseconds(uint64_t totalNanoseconds, uint64_t count)
{
    return count != 0 ? totalNanoseconds / count : 0;
}

uint64_t nanosecondsToMicroseconds(uint64_t nanoseconds)
{
    return nanoseconds / 1000ULL;
}

const char *turnBasedStageName(TurnBasedCombatStage stage)
{
    switch (stage)
    {
        case TurnBasedCombatStage::None:
            return "none";
        case TurnBasedCombatStage::Wait:
            return "wait";
        case TurnBasedCombatStage::Attack:
            return "attack";
        case TurnBasedCombatStage::Movement:
            return "movement";
        default:
            return "unknown";
    }
}

void synchronizeTurnBasedPendingWorldActions(
    TurnBasedCombatRuntime &turnBasedCombatRuntime,
    IGameplayWorldRuntime *pWorldRuntime,
    size_t missileVolleys,
    size_t &syncedPendingWorldActions)
{
    if (!turnBasedCombatRuntime.active() || pWorldRuntime == nullptr)
    {
        syncedPendingWorldActions = 0;
        return;
    }

    // The queue waits for a dash as it does for a missile: no monster acts on a party still on its way. It waits for
    // the missiles a volley has still to send too.
    const size_t pendingWorldActions = pWorldRuntime->turnBasedPendingWorldActionCount() + missileVolleys
        + (pWorldRuntime->partyDashActive() ? 1 : 0);

    while (syncedPendingWorldActions < pendingWorldActions)
    {
        turnBasedCombatRuntime.registerPendingAction();
        ++syncedPendingWorldActions;
    }

    while (syncedPendingWorldActions > pendingWorldActions)
    {
        turnBasedCombatRuntime.resolvePendingAction();
        --syncedPendingWorldActions;
    }
}

void pulseGameplayAction(GameplayInputFrame &input, KeyboardAction action)
{
    GameplayButtonInputState &state = input.actions[keyboardActionIndex(action)];
    state.held = true;
    state.pressed = true;
    state.released = false;
}

Party buildConfiguredParty(
    const Party::Snapshot &snapshot,
    const GameDataRepository &data,
    const GameRules *pRules)
{
    Party party = {};
    party.setRules(pRules);
    party.setItemTable(&data.itemTable());
    party.setJournalQuestTable(&data.journalQuestTable());
    party.setItemEnchantTables(&data.standardItemEnchantTable(), &data.specialItemEnchantTable());
    party.setClassMultiplierTable(&data.classMultiplierTable());
    party.setClassSkillTable(&data.classSkillTable());
    party.setTrainerDirectory(&data.trainerDirectory());
    party.setSummonerPetTable(data.summonerPetTable());
    party.setHiveMindTable(data.hiveMindTable());
    party.restoreSnapshot(snapshot);
    return party;
}

void migrateSavedRuntimeFollowersToParty(
    Party &party,
    const std::optional<EventRuntimeState> &eventRuntimeState)
{
    if (!eventRuntimeState)
    {
        return;
    }

    for (const HiredNpcFollower &savedFollower : eventRuntimeState->hiredNpcFollowers)
    {
        HiredNpcFollower follower = savedFollower;

        const std::unordered_map<uint32_t, std::string>::const_iterator nameIt =
            eventRuntimeState->npcNameOverrides.find(follower.npcId);
        if (follower.name.empty() && nameIt != eventRuntimeState->npcNameOverrides.end())
        {
            follower.name = nameIt->second;
        }

        const std::unordered_map<uint32_t, uint32_t>::const_iterator pictureIt =
            eventRuntimeState->npcPictureOverrides.find(follower.npcId);
        if (follower.pictureId == 0 && pictureIt != eventRuntimeState->npcPictureOverrides.end())
        {
            follower.pictureId = pictureIt->second;
        }

        party.addHiredNpcFollower(follower);
    }
}

void migrateBlazenRescueRosterUnlock(Party &party)
{
    if (!party.campaign().hasQuestBit(RescuedBlazenStormlanceQBit)
        || party.campaign().hasQuestBit(BlazenStormlanceRosterUnlockQBit))
    {
        return;
    }

    party.campaign().setQuestBit(BlazenStormlanceRosterUnlockQBit, true);
    GAMEPLAY_DEBUG_TRACE(
        "save_migration name=blazen_rescue_roster_unlock"
        " source_qbit=" + std::to_string(RescuedBlazenStormlanceQBit)
        + " restored_qbit=" + std::to_string(BlazenStormlanceRosterUnlockQBit));
}

// Xeen's halberds and Hesper's Ion Pike were one-or-two-handed spears under MAW until 2026-12-23. A save may hold one in
// an off hand the rules now keep it from, or a two-handed one beside a shield or weapon: what the off hand holds goes to
// the packs. A grip the rules allow (a Master Lizardfolk's, a Minotaur's) stays.
void migrateWorldHalberdGrips(Party &party)
{
    const ItemTable *pItemTable = party.itemTable();

    if (pItemTable == nullptr)
    {
        return;
    }

    for (size_t index = 0; index < party.members().size(); ++index)
    {
        const Character &member = party.members()[index];
        const ItemRules &rules = party.rules().items;
        const ItemDefinition *pMainHand = pItemTable->get(member.equipment.mainHand);
        const ItemDefinition *pOffHand = pItemTable->get(member.equipment.offHand);
        const bool offHandBarred = pOffHand != nullptr && pOffHand->hasContentFlag("Halberd")
            && !rules.wield(member, *pOffHand).offHand;
        const bool bothHandsNeeded = pMainHand != nullptr && pMainHand->hasContentFlag("Halberd")
            && rules.wield(member, *pMainHand).twoHanded;
        InventoryItem item;

        if ((offHandBarred || bothHandsNeeded)
            && party.takeEquippedItemFromMember(index, EquipmentSlot::OffHand, item)
            && !party.tryGrantInventoryItemStartingAt(index, item))
        {
            party.waitingGivenItems().push_back(item);
        }
    }
}

void synchronizeGameplayActiveMemberToReadyMember(
    GameplayScreenRuntime &screenRuntime,
    const GameplayScreenState &screenState,
    const TurnBasedCombatRuntime &turnBasedCombatRuntime)
{
    if (screenRuntime.currentHudScreenState() != GameplayHudScreenState::Gameplay)
    {
        return;
    }

    if (turnBasedCombatRuntime.active())
    {
        return;
    }

    if (screenState.pendingSpellTarget().active || screenRuntime.heldInventoryItem().active)
    {
        return;
    }

    Party *pParty = screenRuntime.party();

    if (pParty == nullptr)
    {
        return;
    }

    const Character *pActiveMember = pParty->activeMember();

    if (pActiveMember == nullptr || !GameMechanics::canTakeGameplayAction(*pActiveMember))
    {
        pParty->switchToNextReadyMember();
    }
}
}

// Every party (including a live map's copy) sees changes immediately through its rules. The shared
// Standard defaults used by previews and tools stay immutable.
struct GameSession::StandardRules final : CombatRules
{
    explicit StandardRules(const RulesetPreferences &preferences)
        : m_preferences(preferences)
        , m_rules(makeStandardGameRules(*this))
    {
    }

    bool harmsFriendlyActors() const override
    {
        return m_preferences.friendlyFire;
    }

    const RulesetPreferences &m_preferences;
    const GameRules m_rules;
};

GameSession::GameSession()
    : m_gameplayItemService(*this)
    , m_gameplayFxService(*this)
    , m_gameplaySpellService(*this)
    , m_playerCommands(*this)
    , m_gameplayScreenRuntime(*this)
{
    m_pStandardRules = std::make_unique<StandardRules>(m_ruleset.options.preferences);
    m_gameplayUiController.bindExternalState(&m_gameplayScreenState.uiState());
    m_turnBasedCombatRuntime.seedRandom(std::random_device{}());
    // Under the user data root, beside the saves (docs/PLAYTHROUGH_STATISTICS_PLAN.md).
    m_playthroughStatistics.setDirectory(std::filesystem::path("saves") / "playthroughs");
}

GameSession::~GameSession()
{
    // The class multiplier table bound in bindDataRepository belongs to the repository, which may go before the
    // next session binds its own.
    if (m_pDataRepository != nullptr)
    {
        GameMechanics::bindClassMultiplierTable(nullptr);
    }
}

void GameSession::bindDataRepository(const GameDataRepository *pDataRepository)
{
    m_pDataRepository = pDataRepository;
    m_mm9QuestMarkerCache.clear();
    m_questHandInMarkerCache.clear();
    ++m_mm9QuestMarkerMapRevision;
    m_gameplayUiRuntime.bindDataRepository(pDataRepository);
    GameMechanics::bindClassMultiplierTable(
        pDataRepository != nullptr && pDataRepository->isBound() ? &pDataRepository->classMultiplierTable() : nullptr);

    if (m_pDataRepository != nullptr && m_pDataRepository->isBound())
    {
        m_gameplayActorService.bindTables(&m_pDataRepository->monsterTable(), &m_pDataRepository->spellTable());
    }
    else
    {
        m_gameplayActorService.bindTables(nullptr, nullptr);
    }
}

bool GameSession::hasDataRepository() const
{
    return m_pDataRepository != nullptr;
}

const GameDataRepository &GameSession::data() const
{
    assert(m_pDataRepository != nullptr);
    return *m_pDataRepository;
}

void GameSession::clear()
{
    m_playerCommands.dropMissileVolleys();
    m_partyState.reset();
    m_currentSceneKind = SceneKind::Outdoor;
    m_currentMapFileName.clear();
    setMapInstanceId({});
    m_gameplayScreenState.clear();
    m_gameplayCombatController.clear();
    m_gameplayProjectileService.clear();
    m_gameplayFxService.clear();
    m_turnBasedCombatRuntime.reset();
    m_turnBasedPendingWorldActions = 0;
    m_turnBasedFrameTraceState = {};
    m_autoWalkActive = false;
    m_gameplayUiRuntime.clear();
    m_gameplayScreenRuntime.clearTransientBindings();
    m_overlayInteractionState = {};
    m_previousKeyboardState.fill(0);
    stopCinematics();
    m_mapCinematics.reset();
    m_pActiveWorldRuntime = nullptr;
    m_mm9QuestMarkerCache.clear();
    m_questHandInMarkerCache.clear();
    ++m_mm9QuestMarkerMapRevision;
    m_pCurrentGameplayInputFrame = nullptr;
    m_sharedInputFrameResult = {};
    m_sharedWorldInteractionBlockedThisFrame = false;
    m_relativeMouseMotionResetRequested = false;
    m_outdoorPartyState.reset();
    m_currentOutdoorWorldState.reset();
    m_outdoorWorldStates.clear();
    m_currentIndoorSceneState.reset();
    m_indoorSceneStates.clear();
    m_currentMapLayoutIdentity = 0;
    m_currentModRevision = 0;
    m_currentModPlacements = 0;
    m_currentModBaseIdentity = 0;
    m_currentModBaseEntities = 0;
    m_currentModBindings = 0;
    m_currentModFirstChest = 0;
    m_dormantMods.clear();
    m_currentIndoorPlacedActorCount = 0;
    m_namedGlobalVars.clear();
    m_gameMinutes = 9.0f * 60.0f;
    m_ruleset = {};
    m_mapDoomfall = {};
    m_pMawRules.reset();
    bindGameRules(nullptr);
    m_randomRootSeed = 0;
    m_cameraYawRadians = 0.0f;
    m_cameraPitchRadians = 0.0f;
    m_cameraAnglesValid = false;
    m_currentSavePath.reset();
    m_pendingMapMove.reset();
    m_framePerformanceDiagnosticsEnabled = false;
    m_lastGameplayUpdateFramePerformanceDiagnostics = {};
    m_lastGameplayUiFramePerformanceDiagnostics = {};
}

const std::optional<Party> &GameSession::partyState() const
{
    return m_partyState;
}

std::optional<Party> &GameSession::partyState()
{
    return m_partyState;
}

PlaythroughStatistics &GameSession::playthroughStatistics()
{
    return m_playthroughStatistics;
}

const PlaythroughStatistics &GameSession::playthroughStatistics() const
{
    return m_playthroughStatistics;
}

void GameSession::setPartyState(const Party &party)
{
    m_partyState = party;
    m_partyState->setWatchingCinematic(false);
    bindPartyStateCampaign();
    m_partyState->setRules(rulesetGameRules());
    m_partyState->setSoloRun(m_ruleset.options.soloRun);
    m_partyState->setDoomfall(m_mapDoomfall);
    m_partyState->setStatistics(&m_playthroughStatistics);
}

void GameSession::setPartyState(Party &&party)
{
    m_partyState = std::move(party);
    m_partyState->setWatchingCinematic(false);
    bindPartyStateCampaign();
    m_partyState->setRules(rulesetGameRules());
    m_partyState->setSoloRun(m_ruleset.options.soloRun);
    m_partyState->setDoomfall(m_mapDoomfall);
    m_partyState->setStatistics(&m_playthroughStatistics);
}

PlayerCommands &GameSession::playerCommands()
{
    return m_playerCommands;
}

const PlayerCommands &GameSession::playerCommands() const
{
    return m_playerCommands;
}

void GameSession::setCoopSession(bool coopSession)
{
    m_coopSession = coopSession;
    setQuestPouchShared(coopSession);
    setCoopRules(coopSession ? SessionCoopRules : CoopRules{});
}

void GameSession::setCoopRules(const CoopRules &rules)
{
    m_coopRules = rules;
    // The loaded map's party may still have a campaign of its own (setQuestPouchShared).
    bindLoadedPartyToCampaign();
    Party *pLocalParty = partyOfPlayer(LocalPlayer);

    for (CampaignState *pCampaign : {&m_campaign, pLocalParty != nullptr ? &pLocalParty->campaign() : &m_campaign,
             m_partyState ? &m_partyState->campaign() : &m_campaign})
    {
        pCampaign->setSharedPouchOpen(rules.sharedPouch);
    }

    // At once, not with the auras: those stand still while the world does (a travel vote, or a shop left open when
    // the session ends).
    updateLentSkills();
}

void GameSession::noteSharedPouchUse(SharedPouchUse use)
{
    if (!m_guestPlayers.empty())
    {
        m_sharedPouchUses.push_back(std::move(use));
    }
}

std::vector<GameSession::SharedPouchUse> GameSession::takeSharedPouchUses()
{
    return std::exchange(m_sharedPouchUses, {});
}

const CoopRules &GameSession::coopRules() const
{
    return m_coopRules;
}

void GameSession::bindLoadedPartyToCampaign()
{
    Party *pLoadedParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;

    if (pLoadedParty == nullptr || pLoadedParty->campaignBoundTo(&m_campaign) || actingGuestPlayer() != nullptr
        || m_pLocalPartyBehindActingParty != nullptr)
    {
        return;
    }

    setPartyState(*pLoadedParty);
    pLoadedParty->bindCampaign(&m_campaign);
}

void GameSession::setQuestPouchShared(bool shared)
{
    bindLoadedPartyToCampaign();
    Party *pLocalParty = partyOfPlayer(LocalPlayer);

    if (pLocalParty == nullptr && m_partyState)
    {
        pLocalParty = &*m_partyState;
    }

    // The loaded map's party plays in the session's campaign only once the session has taken its state
    // (GameplayController::synchronizeSessionFromRuntime); until then it has a campaign of its own, which is told too.
    CampaignState &localCampaign = pLocalParty != nullptr ? pLocalParty->campaign() : m_campaign;

    if (m_campaign.questPouchShared() == shared && localCampaign.questPouchShared() == shared)
    {
        return;
    }

    m_campaign.setQuestPouchShared(shared);
    localCampaign.setQuestPouchShared(shared);

    if (pLocalParty == nullptr)
    {
        return;
    }

    // Shared, the quest items go to the world's pouch and the alchemy pouch of the Party pouches setting into the
    // bags; ended, they come back out of them where the setting is on, else the quest items go back into the bags.
    // What is no quest item in a session only (a horseshoe, Party::pouchFor) goes the other way each time.
    pLocalParty->gatherPouchItems();
    pLocalParty->sortPouchItems();

    if (shared)
    {
        pLocalParty->gatherLooseQuestItems();
        pLocalParty->takeOwnItemsFromQuestPouch();
    }
}

void GameSession::setLootPouch(bool enabled)
{
    Party *pLoadedParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;

    for (Party *pParty : {pLoadedParty, partyOfPlayer(LocalPlayer), m_partyState ? &*m_partyState : nullptr})
    {
        if (pParty != nullptr)
        {
            pParty->setLootPouch(enabled);
        }
    }
}

void GameSession::setPartyPouches(bool enabled)
{
    Party *pLoadedParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;
    Party *pLocalParty = partyOfPlayer(LocalPlayer);

    for (Party *pParty : {pLoadedParty, pLocalParty, m_partyState ? &*m_partyState : nullptr})
    {
        if (pParty != nullptr)
        {
            pParty->setPartyPouches(enabled);
        }
    }

    if (pLocalParty == nullptr && m_partyState)
    {
        pLocalParty = &*m_partyState;
    }

    if (pLocalParty != nullptr)
    {
        pLocalParty->sortPouchItems();
    }
}

bool GameSession::coopSession() const
{
    return m_coopSession;
}

void GameSession::setCoopRole(CoopRole role)
{
    m_coopRole = role;
}

GameSession::CoopRole GameSession::coopRole() const
{
    return m_coopRole;
}

PlayerId GameSession::addGuestPlayer(
    const Party &party,
    const GameplayPlayerBody &body,
    PlayerId wantedId,
    const std::vector<PlayerId> &keptIds)
{
    PlayerId id = wantedId != LocalPlayer && guestPlayer(wantedId) == nullptr ? wantedId : PlayerId(1);

    while (guestPlayer(id) != nullptr
        || (id != wantedId && std::find(keptIds.begin(), keptIds.end(), id) != keptIds.end()))
    {
        ++id;
    }

    bindLoadedPartyToCampaign();
    std::unique_ptr<GuestPlayer> pGuest = std::make_unique<GuestPlayer>();
    pGuest->id = id;
    pGuest->party = party;
    pGuest->party.bindCampaign(&m_campaign);
    pGuest->party.setRules(rulesetGameRules());
    pGuest->party.setSoloRun(m_ruleset.options.soloRun);
    pGuest->party.setDoomfall(m_mapDoomfall);
    pGuest->party.setStatistics(nullptr);
    pGuest->body = body;
    pGuest->timedStatesGameMinutes =
        m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->gameMinutes() : m_gameMinutes;
    m_guestPlayers.push_back(std::move(pGuest));

    // The world meets the new party now, not at the next frame.
    if (m_pActiveWorldRuntime != nullptr)
    {
        updateGuestPlayers(*m_pActiveWorldRuntime, 0.0f);
    }

    return id;
}

PlayerId GameSession::addGuestPlayer(
    const Party::Snapshot &snapshot,
    const GameplayPlayerBody &body,
    PlayerId wantedId,
    const std::vector<PlayerId> &keptIds)
{
    const PlayerId id =
        addGuestPlayer(buildConfiguredParty(snapshot, data(), rulesetGameRules()), body, wantedId, keptIds);

    // A character from another game brings none of its own world's quest items into this one.
    if (GuestPlayer *pGuest = guestPlayer(id))
    {
        pGuest->party.dropQuestItemsFromBags();
    }

    return id;
}

bool GameSession::removeGuestPlayer(PlayerId player)
{
    if (m_pActiveWorldRuntime != nullptr)
    {
        // Before its party is gone: the world and the event state hold pointers to it. The others' bodies stay
        // (with them what each has open: a chest, a corpse), and the event state's list is cleared here because
        // the update below returns early when the leaver was the last one and still loading its map.
        std::vector<GameplayGuestBody> remaining;

        for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
        {
            if (pGuest->id != player && !pGuest->loadingMap)
            {
                remaining.push_back(GameplayGuestBody{pGuest->id, &pGuest->party, pGuest->body});
            }
        }

        m_guestBodiesPublished = !remaining.empty();
        m_pActiveWorldRuntime->setGuestBodies(std::move(remaining));

        if (EventRuntimeState *pEventRuntimeState = m_pActiveWorldRuntime->eventRuntimeState())
        {
            pEventRuntimeState->coopParties.clear();
            pEventRuntimeState->coopNotices.clear();
        }
    }

    // A quest item in the leaver's hand is the world's, and stays in it.
    if (GuestPlayer *pGuest = guestPlayer(player))
    {
        const GameplayUiController::HeldInventoryItemState &held = pGuest->ui.heldInventoryItem();

        if (held.active && pGuest->party.pouchFor(held.item) == ItemPouch::Quest)
        {
            pGuest->party.addToPouch(ItemPouch::Quest, held.item);
        }
    }

    const bool removed = std::erase_if(m_guestPlayers, [player](const std::unique_ptr<GuestPlayer> &pGuest) {
        return pGuest->id == player;
    }) != 0;

    if (m_pMawRules)
    {
        m_pMawRules->forgetParty(player);
    }

    if (m_pActiveWorldRuntime != nullptr)
    {
        updateGuestPlayers(*m_pActiveWorldRuntime, 0.0f);
    }

    return removed;
}

void GameSession::publishGuestBodies()
{
    if (m_pActiveWorldRuntime != nullptr)
    {
        updateGuestPlayers(*m_pActiveWorldRuntime, 0.0f);
    }
}

GameSession::GuestPlayer *GameSession::guestPlayer(PlayerId player)
{
    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        if (pGuest->id == player)
        {
            return pGuest.get();
        }
    }

    return nullptr;
}

const std::vector<std::unique_ptr<GameSession::GuestPlayer>> &GameSession::guestPlayers() const
{
    return m_guestPlayers;
}

size_t GameSession::playerCount() const
{
    return 1 + m_guestPlayers.size();
}

Party *GameSession::partyOfPlayer(PlayerId player)
{
    if (player == LocalPlayer)
    {
        if (m_pLocalPartyBehindActingParty != nullptr)
        {
            return m_pLocalPartyBehindActingParty;
        }

        return m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;
    }

    GuestPlayer *pGuest = guestPlayer(player);
    return pGuest != nullptr ? &pGuest->party : nullptr;
}

std::optional<GameplayPlayerBody> GameSession::bodyOfPlayer(PlayerId player)
{
    if (m_pActiveWorldRuntime == nullptr)
    {
        return std::nullopt;
    }

    if (player == LocalPlayer)
    {
        return GameplayPlayerBody{
            m_pActiveWorldRuntime->partyX(), m_pActiveWorldRuntime->partyY(), m_pActiveWorldRuntime->partyFootZ(),
            0.0f};
    }

    const GuestPlayer *pGuest = guestPlayer(player);
    return pGuest != nullptr ? std::optional<GameplayPlayerBody>(pGuest->body) : std::nullopt;
}

bool GameSession::playersWithinAidRadius(PlayerId first, PlayerId second)
{
    const std::optional<GameplayPlayerBody> firstBody = bodyOfPlayer(first);
    const std::optional<GameplayPlayerBody> secondBody = bodyOfPlayer(second);

    if (!firstBody || !secondBody)
    {
        return false;
    }

    const float deltaX = firstBody->x - secondBody->x;
    const float deltaY = firstBody->y - secondBody->y;
    const float deltaZ = firstBody->footZ - secondBody->footZ;
    const float reach = aidReach();
    return deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ <= reach * reach;
}

float GameSession::aidReach() const
{
    return m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->partyHitReach() : 5120.0f;
}

float GameSession::partyEyeHeight() const
{
    return m_pActiveWorldRuntime != nullptr
        ? m_pActiveWorldRuntime->partyEyeZ() - m_pActiveWorldRuntime->partyFootZ() : 0.0f;
}

bool GameSession::playersInAidSight(PlayerId first, PlayerId second)
{
    if (!playersWithinAidRadius(first, second) || m_pActiveWorldRuntime == nullptr)
    {
        return false;
    }

    const std::optional<GameplayPlayerBody> firstBody = bodyOfPlayer(first);
    const std::optional<GameplayPlayerBody> secondBody = bodyOfPlayer(second);
    const float eye = partyEyeHeight();
    return firstBody && secondBody
        && m_pActiveWorldRuntime->hasClearLineBetween({firstBody->x, firstBody->y, firstBody->footZ + eye},
            {secondBody->x, secondBody->y, secondBody->footZ + eye});
}

std::vector<PlayerId> GameSession::playersWhoMayCover(PlayerId struck)
{
    std::vector<PlayerId> players;

    if (!m_coopRules.coverOthers)
    {
        return players;
    }

    const auto consider = [&](PlayerId player)
    {
        const Party *pParty = player != struck ? partyOfPlayer(player) : nullptr;

        // The clear line last: it is a walk through the map for each blow, and most parties have nobody who covers.
        if (pParty != nullptr && pParty->inTheFight() && pParty->rules().combat.mayCover(*pParty)
            && playersInAidSight(player, struck))
        {
            players.push_back(player);
        }
    };
    consider(LocalPlayer);

    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        if (!pGuest->loadingMap)
        {
            consider(pGuest->id);
        }
    }

    return players;
}

void GameSession::notePendingMoveProposer(PlayerId player)
{
    m_pendingMoveProposer = player;
}

PlayerId GameSession::takePendingMoveProposer()
{
    const PlayerId proposer = guestPlayer(m_pendingMoveProposer) != nullptr ? m_pendingMoveProposer : LocalPlayer;
    m_pendingMoveProposer = LocalPlayer;
    return proposer;
}

void GameSession::setLocalPartyBehindActingParty(Party *pLocalParty)
{
    m_pLocalPartyBehindActingParty = pLocalParty;
}

bool GameSession::anyPlayerCanAct() const
{
    const IGameplayWorldRuntime *pWorldRuntime = m_pActiveWorldRuntime;
    const Party *pLocalParty = pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr;

    if (pLocalParty != nullptr && pLocalParty->hasActableMember())
    {
        return true;
    }

    return std::any_of(m_guestPlayers.begin(), m_guestPlayers.end(), [](const std::unique_ptr<GuestPlayer> &pGuest) {
        return pGuest->party.hasActableMember();
    });
}

float GameSession::playerDownSeconds(PlayerId player)
{
    if (player == LocalPlayer)
    {
        return m_localPlayerDownSeconds;
    }

    const GuestPlayer *pGuest = guestPlayer(player);
    return pGuest != nullptr ? pGuest->downSeconds : 0.0f;
}

const std::optional<GameplayPlayerBody> &GameSession::mapArrivalBody() const
{
    return m_mapArrivalBody;
}

const std::optional<GameSession::TravelProposal> &GameSession::travelProposal() const
{
    return m_travelProposal;
}

void GameSession::proposeTravel(EventRuntimeState::PendingMapMove move, PlayerId proposer)
{
    m_travelProposal = TravelProposal{std::move(move), proposer, {}, 0.0f, ++m_travelProposalSerial,
        proposer == LocalPlayer};
    m_travelProposalForced = false;
}

void GameSession::setReplicaTravelProposal(std::optional<TravelProposal> proposal)
{
    m_travelProposal = std::move(proposal);
}

void GameSession::setCoopPlayerLabels(std::vector<CoopPlayerLabel> labels)
{
    m_coopPlayerLabels = std::move(labels);
}

const std::vector<CoopPlayerLabel> &GameSession::coopPlayerLabels() const
{
    return m_coopPlayerLabels;
}

void GameSession::setCoopAidPlayers(std::vector<CoopAidPlayer> players)
{
    m_coopAidPlayers = std::move(players);
}

const std::vector<CoopAidPlayer> &GameSession::coopAidPlayers() const
{
    return m_coopAidPlayers;
}

void GameSession::setCoopHud(std::vector<CoopHudPlayer> players, std::vector<CoopHudPing> pings)
{
    m_coopHudPlayers = std::move(players);
    m_coopHudPings = std::move(pings);
}

const std::vector<CoopHudPlayer> &GameSession::coopHudPlayers() const
{
    return m_coopHudPlayers;
}

const std::vector<CoopHudPing> &GameSession::coopHudPings() const
{
    return m_coopHudPings;
}

const std::optional<GameSession::RestProposal> &GameSession::restProposal() const
{
    return m_restProposal;
}

void GameSession::proposeRest(bool heal, float minutes, PlayerId proposer)
{
    m_restProposal = RestProposal{proposer, {}, 0.0f, ++m_travelProposalSerial, heal, minutes};
}

bool GameSession::answerRestProposal(PlayerId player, bool accept)
{
    if (!m_restProposal || player == m_restProposal->proposer || partyOfPlayer(player) == nullptr)
    {
        return false;
    }

    if (!accept)
    {
        m_restProposal.reset();
        return true;
    }

    std::vector<PlayerId> &accepted = m_restProposal->accepted;

    if (std::find(accepted.begin(), accepted.end(), player) == accepted.end())
    {
        accepted.push_back(player);
    }

    return true;
}

void GameSession::setReplicaRestProposal(std::optional<RestProposal> proposal)
{
    m_restProposal = std::move(proposal);
}

std::optional<GameSession::RestProposal> GameSession::takePassedRestProposal()
{
    if (!m_restProposal || coopReplica())
    {
        return std::nullopt;
    }

    const RestProposal &proposal = *m_restProposal;
    const auto hasAccepted = [&proposal](PlayerId player)
    {
        return player == proposal.proposer
            || std::find(proposal.accepted.begin(), proposal.accepted.end(), player) != proposal.accepted.end();
    };

    if (!hasAccepted(LocalPlayer)
        || !std::all_of(m_guestPlayers.begin(), m_guestPlayers.end(),
            [&hasAccepted](const std::unique_ptr<GuestPlayer> &pGuest)
            {
                return hasAccepted(pGuest->id);
            }))
    {
        return std::nullopt;
    }

    std::optional<RestProposal> passed = std::move(m_restProposal);
    m_restProposal.reset();
    return passed;
}

void GameSession::setTravelPromptSerial(uint32_t serial, std::vector<TravelChoice> choices)
{
    m_travelPromptSerial = serial;
    m_travelPromptChoices = std::move(choices);
}

const std::vector<GameSession::TravelChoice> &GameSession::travelPromptChoices() const
{
    return m_travelPromptChoices;
}

void GameSession::noteTravelPromptAnswer(uint32_t serial, TravelChoice choice)
{
    m_travelPromptAnswerSerial = serial;
    m_travelPromptAnswer = choice;
}

uint32_t GameSession::travelPromptAnswerSerial() const
{
    return m_travelPromptAnswerSerial;
}

GameSession::TravelChoice GameSession::travelPromptAnswer() const
{
    return m_travelPromptAnswer;
}

uint32_t GameSession::travelPromptSerial() const
{
    return m_travelPromptSerial;
}

bool GameSession::answerTravelProposal(PlayerId player, bool accept)
{
    if (!m_travelProposal || partyOfPlayer(player) == nullptr)
    {
        return false;
    }

    if (!accept)
    {
        m_travelProposal.reset();
        m_travelProposalForced = false;
        return true;
    }

    // The proposer's yes puts its trip to the others; it has no vote of its own after that.
    if (player == m_travelProposal->proposer)
    {
        const bool opened = !m_travelProposal->open;
        m_travelProposal->open = true;
        return opened;
    }

    if (!m_travelProposal->open)
    {
        return false;
    }

    std::vector<PlayerId> &accepted = m_travelProposal->accepted;

    if (std::find(accepted.begin(), accepted.end(), player) == accepted.end())
    {
        accepted.push_back(player);
    }

    return true;
}

bool GameSession::travelProposalPassed() const
{
    // A replica only shows the proposal: its host counts the answers and carries the move out.
    if (!m_travelProposal || coopReplica() || !m_travelProposal->open)
    {
        return false;
    }

    if (m_travelProposalForced)
    {
        return true;
    }

    const std::vector<PlayerId> &accepted = m_travelProposal->accepted;
    const auto hasAccepted = [&](PlayerId player)
    {
        return player == m_travelProposal->proposer
            || std::find(accepted.begin(), accepted.end(), player) != accepted.end();
    };

    return hasAccepted(LocalPlayer)
        && std::all_of(m_guestPlayers.begin(), m_guestPlayers.end(),
            [&](const std::unique_ptr<GuestPlayer> &pGuest) { return hasAccepted(pGuest->id); });
}

bool GameSession::forceTravelProposal()
{
    if (!m_travelProposal || !m_travelProposal->open || m_travelProposal->ageSeconds < TravelVoteForceSeconds)
    {
        return false;
    }

    m_travelProposalForced = true;
    return true;
}

void GameSession::dropProposalsOf(PlayerId player)
{
    if (m_travelProposal && m_travelProposal->proposer == player)
    {
        m_travelProposal.reset();
        m_travelProposalForced = false;
    }

    if (m_restProposal && m_restProposal->proposer == player)
    {
        m_restProposal.reset();
    }
}

std::optional<EventRuntimeState::PendingMapMove> GameSession::takePassedTravelProposal()
{
    if (!travelProposalPassed())
    {
        return std::nullopt;
    }

    std::optional<EventRuntimeState::PendingMapMove> move = std::move(m_travelProposal->move);
    m_travelProposal.reset();
    m_travelProposalForced = false;
    return move;
}

void GameSession::updateMapArrival(IGameplayWorldRuntime &worldRuntime)
{
    if (m_mapArrivalBody && m_pMapArrivalWorldRuntime == &worldRuntime
        && m_mapArrivalMapFileName == m_currentMapFileName && m_mapArrivalInstanceId == m_mapInstanceId)
    {
        return;
    }

    m_mapArrivalMapFileName = m_currentMapFileName;
    m_mapArrivalInstanceId = m_mapInstanceId;
    m_pMapArrivalWorldRuntime = &worldRuntime;
    m_mapArrivalBody =
        GameplayPlayerBody{worldRuntime.partyX(), worldRuntime.partyY(), worldRuntime.partyFootZ(), 0.0f};
    // The map changed, by travel, a defeat or a load: everyone is where the party arrived, and what one player had
    // asked on the old map is over.
    m_travelProposal.reset();
    m_travelProposalForced = false;

    for (size_t index = 0; index < m_guestPlayers.size(); ++index)
    {
        GuestPlayer &guest = *m_guestPlayers[index];
        guest.body = guestPlaceBeside(worldRuntime, *m_mapArrivalBody, index);
        // A guest of another game: its own game puts it there.
        ++guest.bodyOrderSerial;
    }
}

GameplayPlayerBody GameSession::guestPlaceBeside(
    const IGameplayWorldRuntime &worldRuntime, const GameplayPlayerBody &centre, size_t index)
{
    // A fixed step east put guests into the wall of a narrow entrance, out of the map (Castle Harmondale's and the
    // Tularean Caves' corridors). Each place is tried in turn: east, west, north, south and the diagonals, then the
    // same nearer.
    constexpr float Distances[] = {96.0f, 64.0f};
    constexpr float Directions[][2] = {
        {1.0f, 0.0f}, {-1.0f, 0.0f}, {0.0f, 1.0f}, {0.0f, -1.0f},
        {0.7071f, 0.7071f}, {-0.7071f, 0.7071f}, {0.7071f, -0.7071f}, {-0.7071f, -0.7071f}};
    // Room for a body past the place (the party's collision radius is 37), the line taken at a waist's height so
    // that a step does not block it, and the floor at most a step above or below the centre's.
    constexpr float BodyRoom = 40.0f;
    constexpr float WaistHeight = 48.0f;
    constexpr float StepHeight = 32.0f;
    const GameplayWorldPoint from = {centre.x, centre.y, centre.footZ + WaistHeight};
    size_t found = 0;

    for (float distance : Distances)
    {
        for (const float *pDirection : Directions)
        {
            const float x = centre.x + pDirection[0] * distance;
            const float y = centre.y + pDirection[1] * distance;
            const std::optional<float> floor = worldRuntime.eventFloorHeight(x, y, centre.footZ);

            if (!floor || std::fabs(*floor - centre.footZ) > StepHeight)
            {
                continue;
            }

            const float reach = distance + BodyRoom;
            const GameplayWorldPoint past = {
                centre.x + pDirection[0] * reach, centre.y + pDirection[1] * reach, from.z};

            if (!worldRuntime.hasClearLineBetween(from, past))
            {
                continue;
            }

            if (found++ == index)
            {
                return GameplayPlayerBody{x, y, *floor, centre.yawRadians};
            }
        }
    }

    return centre;
}

void GameSession::updateGuestPlayers(IGameplayWorldRuntime &worldRuntime, float deltaSeconds)
{
    updateMapArrival(worldRuntime);
    const Party *pLocalParty = worldRuntime.party();
    m_localPlayerDownSeconds =
        pLocalParty != nullptr && !pLocalParty->hasActableMember() ? m_localPlayerDownSeconds + deltaSeconds : 0.0f;

    if (m_travelProposal)
    {
        m_travelProposal->ageSeconds += deltaSeconds;

        // Unanswered, it lapses: the world waits while it is open, and must not wait for good.
        if (!coopReplica() && !m_travelProposalForced && m_travelProposal->ageSeconds >= TravelVoteLapseSeconds)
        {
            m_travelProposal.reset();
        }
    }

    if (m_restProposal && !coopReplica())
    {
        m_restProposal->ageSeconds += deltaSeconds;

        if (m_restProposal->ageSeconds >= RestVoteSeconds)
        {
            m_restProposal.reset();
        }
    }

    // More players, more monster health (MonsterRules::playerHealthFactor): a map whose monsters are sized for
    // another number (players came or left, the map was last played with more) has them sized again.
    // A replica's monsters are as its host sized them.
    if (!coopReplica() && worldRuntime.monsterHealthPlayerCount() != playerCount())
    {
        worldRuntime.resizeMonstersForPlayers(playerCount());
    }

    if (m_guestPlayers.empty() && !m_guestBodiesPublished)
    {
        return;
    }

    std::vector<GameplayGuestBody> bodies;
    bodies.reserve(m_guestPlayers.size());
    const float gameMinutes = worldRuntime.gameMinutes();

    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        // As a party's own movement frame does for it: recovery in real time, timed states by the game's clock. While
        // its own game shows a cinematic they stand still (Party::advanceTimedStates), and are not caught up after it.
        pGuest->party.setWatchingCinematic(pGuest->watchingCinematic);
        pGuest->party.setGameMinutes(gameMinutes);
        pGuest->party.updateRecovery(deltaSeconds);

        // The class bars drain in real time only, as the host's own party's (updateClassResources).
        pGuest->party.updateClassResources(
            deltaSeconds, !m_turnBasedCombatRuntime.active() && !pGuest->watchingCinematic);
        pGuest->party.advanceTimedStates(std::max(0.0f, gameMinutes - pGuest->timedStatesGameMinutes) * 60.0f);
        pGuest->timedStatesGameMinutes = gameMinutes;
        pGuest->downSeconds = pGuest->party.hasActableMember() ? 0.0f : pGuest->downSeconds + deltaSeconds;

        if (!pGuest->loadingMap)
        {
            bodies.push_back(GameplayGuestBody{pGuest->id, &pGuest->party, pGuest->body});
        }
    }

    if (EventRuntimeState *pEventRuntimeState = worldRuntime.eventRuntimeState())
    {
        // What the others were told since the last frame (a shrine's gift, a cleared map).
        for (const auto &[pParty, text] : std::exchange(pEventRuntimeState->coopNotices, {}))
        {
            const auto guest = std::find_if(m_guestPlayers.begin(), m_guestPlayers.end(),
                [pParty](const std::unique_ptr<GuestPlayer> &pGuest) { return &pGuest->party == pParty; });

            if (guest != m_guestPlayers.end())
            {
                (*guest)->outcome.statusTexts.emplace_back(text, 4.0f);
            }
            else if (pParty == worldRuntime.party())
            {
                pEventRuntimeState->statusMessages.push_back(text);
            }
        }

        pEventRuntimeState->coopParties.clear();

        if (!m_guestPlayers.empty())
        {
            if (Party *pLocalParty = worldRuntime.party())
            {
                pEventRuntimeState->coopParties.push_back(pLocalParty);
            }

            for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
            {
                pEventRuntimeState->coopParties.push_back(&pGuest->party);
            }
        }
    }

    m_guestBodiesPublished = !bodies.empty();
    worldRuntime.setGuestBodies(std::move(bodies));
}

CampaignState &GameSession::campaign()
{
    return m_campaign;
}

const CampaignState &GameSession::campaign() const
{
    return m_campaign;
}

void GameSession::bindPartyStateCampaign()
{
    // A party assigned over the bound one has already written its campaign state through (Party::CampaignLink). One
    // built in place is a copy, which owns its state: the session takes that state and binds the party.
    if (!m_partyState || m_partyState->campaignBoundTo(&m_campaign))
    {
        return;
    }

    // Whether the quest pouch is every party's is the session's doing, not the loaded game's.
    const bool questPouchShared = m_campaign.questPouchShared();
    m_campaign = m_partyState->campaign();
    m_campaign.setQuestPouchShared(questPouchShared);
    m_campaign.setSharedPouchOpen(m_coopRules.sharedPouch);
    m_partyState->bindCampaign(&m_campaign);

    if (questPouchShared)
    {
        m_partyState->gatherPouchItems();
        m_partyState->sortPouchItems();

        // A guest's game loads the host's world: what lies in that pouch is not its player's to take.
        if (m_coopRole != CoopRole::Guest)
        {
            m_partyState->takeOwnItemsFromQuestPouch();
        }
    }
}

SceneKind GameSession::currentSceneKind() const
{
    return m_currentSceneKind;
}

void GameSession::setCurrentSceneKind(SceneKind sceneKind)
{
    m_currentSceneKind = sceneKind;
}

bool GameSession::hasCurrentMapFileName() const
{
    return !m_currentMapFileName.empty();
}

const std::string &GameSession::currentMapFileName() const
{
    return m_currentMapFileName;
}

void GameSession::setCurrentMapFileName(const std::string &mapFileName)
{
    m_currentMapFileName = mapFileName;
    m_mm9QuestMarkerCache.clear();
    ++m_mm9QuestMarkerMapRevision;
    // A map change or a loaded game: what is left of an Arcane Missiles volley stays behind (not saved).
    m_playerCommands.dropMissileVolleys();
}

void GameSession::setCurrentMapFileName(std::string &&mapFileName)
{
    m_currentMapFileName = std::move(mapFileName);
    m_mm9QuestMarkerCache.clear();
    ++m_mm9QuestMarkerMapRevision;
    // A map change or a loaded game: what is left of an Arcane Missiles volley stays behind (not saved).
    m_playerCommands.dropMissileVolleys();
}

const std::string &GameSession::mapInstanceId() const
{
    return m_mapInstanceId;
}

void GameSession::setMapInstanceId(const std::string &instanceId)
{
    m_mapInstanceId = instanceId;

    if (m_pMawRules)
    {
        m_pMawRules->setMapInstanceId(instanceId);
    }
}

float GameSession::gameMinutes() const
{
    return m_gameMinutes;
}

float GameSession::liveGameMinutes() const
{
    return m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->gameMinutes() : m_gameMinutes;
}

void GameSession::setGameMinutes(float gameMinutes)
{
    m_gameMinutes = std::max(0.0f, gameMinutes);
}

const RulesetSelection &GameSession::ruleset() const
{
    return m_ruleset;
}

void GameSession::setRuleset(const RulesetSelection &ruleset)
{
    m_ruleset = ruleset;
    m_mapDoomfall = ruleset.options.doomfall;
    m_pMawRules.reset();

    if (ruleset.id == MawRulesetId)
    {
        // GameApplication::activateRuleset loads the MAW data before the session gets the ruleset.
        m_pMawRules = createMawRules(data(), ruleset.options);
        assert(m_pMawRules != nullptr);

        if (m_pMawRules)
        {
            if (m_madnessLedgerFile)
            {
                m_pMawRules->setMadnessLedgerFile(*m_madnessLedgerFile);
            }

            m_pMawRules->setRandomRootSeed(
                m_randomRootSeed,
                m_partyState ? m_partyState->rulesetState().madnessDeaths : 0);
            m_pMawRules->setCurrentMap(m_currentMapFileName);
            m_pMawRules->setMapInstanceId(m_mapInstanceId);
        }
    }

    // The other players' parties play by the same rules object, which was just made anew (a host that loads a
    // save or starts a game with guests in its world).
    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        pGuest->party.setRules(rulesetGameRules());
        pGuest->party.setSoloRun(m_ruleset.options.soloRun);
        pGuest->party.setDoomfall(m_ruleset.options.doomfall);
    }

    if (m_partyState)
    {
        m_partyState->setRules(rulesetGameRules());
        m_partyState->setSoloRun(m_ruleset.options.soloRun);
        m_partyState->setDoomfall(m_ruleset.options.doomfall);
    }

    bindGameRules(m_pMawRules ? &m_pMawRules->gameRules() : nullptr);
}

DoomfallOptions GameSession::savedMapDoomfall(const std::string &mapFileName) const
{
    const std::string key = toLowerCopy(mapFileName) == toLowerCopy(m_currentMapFileName)
        ? currentMapStateKey(mapFileName) : mapStateKey(mapFileName);
    if (const auto it = m_outdoorWorldStates.find(key); it != m_outdoorWorldStates.end())
    {
        return it->second.doomfall;
    }
    if (const auto it = m_indoorSceneStates.find(key); it != m_indoorSceneStates.end())
    {
        return it->second.doomfall;
    }
    return m_ruleset.options.doomfall;
}

void GameSession::setMapDoomfall(const DoomfallOptions &options)
{
    m_mapDoomfall = options;
    if (m_partyState)
    {
        m_partyState->setDoomfall(options);
    }
    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        pGuest->party.setDoomfall(options);
    }
    if (m_pMawRules && m_pMawRules->options().doomfall != options)
    {
        RulesetOptions active = m_ruleset.options;
        active.doomfall = options;
        m_pMawRules->setOptions(active);
    }
}

void GameSession::setRulesetOptions(const RulesetOptions &options)
{
    RulesetOptions active = options;
    active.doomfall = m_mapDoomfall;
    RulesetOptions previous = m_ruleset.options;
    previous.doomfall = m_mapDoomfall;
    m_ruleset.options = options;

    if (active == previous)
    {
        return;
    }

    if (m_pMawRules)
    {
        m_pMawRules->setOptions(active);
    }

    if (m_partyState)
    {
        m_partyState->setSoloRun(options.soloRun);
    }

    if (m_pActiveWorldRuntime != nullptr)
    {
        m_pActiveWorldRuntime->refreshRulesetMonsters();
    }
}

const GameRules *GameSession::rulesetGameRules() const
{
    return m_pMawRules ? &m_pMawRules->gameRules() : &m_pStandardRules->m_rules;
}

MawRules *GameSession::mawRules()
{
    return m_pMawRules.get();
}

void GameSession::updateFleetFootSpeed(IGameplayWorldRuntime &worldRuntime, float deltaSeconds)
{
    Party *pParty = worldRuntime.party();

    if (pParty == nullptr)
    {
        return;
    }

    const PartyBuffState *pFleetFoot = pParty->partyBuff(PartyBuffId::FleetFoot);

    if (pFleetFoot == nullptr)
    {
        m_fleetFootPace = {};
        pParty->setSpellMovementMultiplier(1.0f);
        return;
    }

    const FleetFootThreat threat = partyHasGreenAlert(worldRuntime) ? FleetFootThreat::None
        : partyHasAlertedHostileNear(worldRuntime)                 ? FleetFootThreat::Alerted
                                                                    : FleetFootThreat::HostileNear;
    pParty->setSpellMovementMultiplier(
        fleetFootSpeedMultiplier(pFleetFoot->power, m_fleetFootPace.update(threat, deltaSeconds)));
}

void GameSession::updateSummonerPets(IGameplayWorldRuntime &worldRuntime, float deltaSeconds)
{
    // A co-op guest's pets' bodies carry its player's number in the host's world.
    const IPlayerCommandRemote *pRemote = m_playerCommands.remote();
    std::vector<SummonerPetParty> parties;
    parties.push_back(SummonerPetParty{
        .player = pRemote != nullptr ? pRemote->ownPlayer() : LocalPlayer,
        .pParty = worldRuntime.party(),
        .body = GameplayPlayerBody{
            .x = worldRuntime.partyX(),
            .y = worldRuntime.partyY(),
            .footZ = worldRuntime.partyFootZ(),
            .yawRadians = worldRuntime.gameplayCameraYawRadians(),
            .flying = worldRuntime.partyIsFlyingForEventChecks()}});

    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        if (!pGuest->loadingMap)
        {
            parties.push_back(SummonerPetParty{.player = pGuest->id, .pParty = &pGuest->party, .body = pGuest->body});
        }
    }

    m_summonerPetRuntime.update(worldRuntime, parties, deltaSeconds);
}

void GameSession::updateLentAuras(float deltaSeconds)
{
    if (coopReplica() || (m_guestPlayers.empty() && !m_aurasLent))
    {
        return;
    }

    m_lentAuraSeconds += deltaSeconds;

    if (m_lentAuraSeconds < 0.5f)
    {
        return;
    }

    m_lentAuraSeconds = 0.0f;

    struct Lender
    {
        PlayerId player = LocalPlayer;
        Party *pParty = nullptr;
        GuestPlayer *pGuest = nullptr;
        std::vector<LentAura> lends;
    };

    std::vector<Lender> lenders;

    if (Party *pLocalParty = partyOfPlayer(LocalPlayer))
    {
        lenders.push_back(Lender{LocalPlayer, pLocalParty, nullptr, {}});
    }

    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        lenders.push_back(Lender{pGuest->id, &pGuest->party, pGuest.get(), {}});
    }

    for (Lender &lender : lenders)
    {
        // A party whose game is loading the map is not in the map yet.
        if (lender.pGuest == nullptr || !lender.pGuest->loadingMap)
        {
            setRulesPartyInPlay(lender.player);
            lender.lends = lender.pParty->rules().spells.aurasToLend(*lender.pParty);
        }
    }

    for (Lender &borrower : lenders)
    {
        std::vector<LentAura> lent;

        for (const Lender &lender : lenders)
        {
            if (lender.player == borrower.player || lender.lends.empty()
                || (borrower.pGuest != nullptr && borrower.pGuest->loadingMap)
                || !playersWithinAidRadius(borrower.player, lender.player))
            {
                continue;
            }

            for (const LentAura &aura : lender.lends)
            {
                const auto known = std::find_if(lent.begin(), lent.end(),
                    [&aura](const LentAura &other) { return other.spellId == aura.spellId; });

                if (known == lent.end())
                {
                    lent.push_back(aura);
                }
                else if (aura.skill > known->skill)
                {
                    *known = aura;
                }
            }
        }

        std::sort(lent.begin(), lent.end(),
            [](const LentAura &left, const LentAura &right) { return left.spellId < right.spellId; });
        setRulesPartyInPlay(borrower.player);
        borrower.pParty->rules().spells.setLentAuras(lent);

        if (borrower.pGuest != nullptr)
        {
            borrower.pGuest->lentAuras = std::move(lent);
        }
    }

    setRulesPartyInPlay(LocalPlayer);
    updateLentSkills();
    m_aurasLent = !m_guestPlayers.empty();
}

void GameSession::updateLentSkills()
{
    Party *pLocalParty = partyOfPlayer(LocalPlayer);

    if (coopReplica())
    {
        // The host's message brings a guest's (CoopSession::guestHandleSessionRules).
        if (pLocalParty != nullptr && !m_coopRules.sharedSkills)
        {
            pLocalParty->setLentSkills({});
        }

        return;
    }

    std::vector<std::pair<PlayerId, std::vector<LentSkill>>> lenders;

    if (m_coopRules.sharedSkills)
    {
        if (pLocalParty != nullptr)
        {
            lenders.emplace_back(LocalPlayer, skillsToLend(*pLocalParty));
        }

        for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
        {
            // A party whose game is loading the map is not in the map yet.
            if (!pGuest->loadingMap)
            {
                lenders.emplace_back(pGuest->id, skillsToLend(pGuest->party));
            }
        }
    }

    // No distance counts: a player is alone in a shop.
    const auto lentTo = [&lenders](PlayerId player, const Party &borrower)
    {
        std::vector<LentSkill> lent;

        for (const auto &[lender, skills] : lenders)
        {
            for (size_t index = 0; lender != player && index < skills.size(); ++index)
            {
                addLentSkill(lent, skills[index], borrower);
            }
        }

        std::sort(lent.begin(), lent.end(),
            [](const LentSkill &left, const LentSkill &right) { return left.skill < right.skill; });
        return lent;
    };

    if (pLocalParty != nullptr)
    {
        pLocalParty->setLentSkills(lentTo(LocalPlayer, *pLocalParty));
    }

    for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
    {
        pGuest->lentSkills = lentTo(pGuest->id, pGuest->party);
        pGuest->party.setLentSkills(pGuest->lentSkills);
    }
}

void GameSession::setRulesPartyInPlay(PlayerId player)
{
    if (m_pMawRules)
    {
        m_pMawRules->setPartyInPlay(player);
    }
}

const MawRules *GameSession::mawRules() const
{
    return m_pMawRules.get();
}

uint64_t GameSession::randomRootSeed() const
{
    return m_randomRootSeed;
}

void GameSession::setMadnessLedgerFile(const std::filesystem::path &file)
{
    m_madnessLedgerFile = file;

    if (m_pMawRules)
    {
        m_pMawRules->setMadnessLedgerFile(file);
    }
}

void GameSession::setRandomRootSeed(uint64_t rootSeed)
{
    m_randomRootSeed = rootSeed;
    m_mapVisitCount = 0;

    if (m_pMawRules)
    {
        m_pMawRules->setRandomRootSeed(rootSeed, m_partyState ? m_partyState->rulesetState().madnessDeaths : 0);
    }
}

void GameSession::setMapVisitSeedsFromRootSeed(bool fromRootSeed)
{
    m_mapVisitSeedsFromRootSeed = fromRootSeed;
}

std::optional<uint32_t> GameSession::takeMapVisitSeed(const std::string &mapFileName)
{
    if (!m_mapVisitSeedsFromRootSeed)
    {
        return std::nullopt;
    }

    const uint64_t key =
        randomStreamKey(m_randomRootSeed, RandomDomain::MapVisit, randomNameKey(mapFileName), m_mapVisitCount++);
    return uint32_t(key ^ (key >> 32));
}

GameplayUiController &GameSession::gameplayUiController()
{
    return m_pActingGuestPlayer != nullptr ? m_pActingGuestPlayer->ui : m_gameplayUiController;
}

const GameplayUiController &GameSession::gameplayUiController() const
{
    return m_pActingGuestPlayer != nullptr ? m_pActingGuestPlayer->ui : m_gameplayUiController;
}

void GameSession::setActingGuestPlayer(GuestPlayer *pGuest)
{
    m_pActingGuestPlayer = pGuest;
}

GameSession::GuestPlayer *GameSession::actingGuestPlayer() const
{
    return m_pActingGuestPlayer;
}

GameplayScreenState &GameSession::gameplayScreenState()
{
    return m_gameplayScreenState;
}

const GameplayScreenState &GameSession::gameplayScreenState() const
{
    return m_gameplayScreenState;
}

GameplayUiRuntime &GameSession::gameplayUiRuntime()
{
    return m_gameplayUiRuntime;
}

const GameplayUiRuntime &GameSession::gameplayUiRuntime() const
{
    return m_gameplayUiRuntime;
}

GameplayActorService &GameSession::gameplayActorService()
{
    return m_gameplayActorService;
}

const GameplayActorService &GameSession::gameplayActorService() const
{
    return m_gameplayActorService;
}

GameplayCombatController &GameSession::gameplayCombatController()
{
    return m_gameplayCombatController;
}

const GameplayCombatController &GameSession::gameplayCombatController() const
{
    return m_gameplayCombatController;
}

GameplayItemService &GameSession::gameplayItemService()
{
    return m_gameplayItemService;
}

const GameplayItemService &GameSession::gameplayItemService() const
{
    return m_gameplayItemService;
}

GameplayProjectileService &GameSession::gameplayProjectileService()
{
    return m_gameplayProjectileService;
}

const GameplayProjectileService &GameSession::gameplayProjectileService() const
{
    return m_gameplayProjectileService;
}

GameplayFxService &GameSession::gameplayFxService()
{
    return m_gameplayFxService;
}

const GameplayFxService &GameSession::gameplayFxService() const
{
    return m_gameplayFxService;
}

GameplaySpellService &GameSession::gameplaySpellService()
{
    return m_gameplaySpellService;
}

const GameplaySpellService &GameSession::gameplaySpellService() const
{
    return m_gameplaySpellService;
}

TurnBasedCombatRuntime &GameSession::turnBasedCombatRuntime()
{
    return m_turnBasedCombatRuntime;
}

const TurnBasedCombatRuntime &GameSession::turnBasedCombatRuntime() const
{
    return m_turnBasedCombatRuntime;
}

GameplayScreenRuntime &GameSession::gameplayScreenRuntime()
{
    return m_gameplayScreenRuntime;
}

const GameplayScreenRuntime &GameSession::gameplayScreenRuntime() const
{
    return m_gameplayScreenRuntime;
}

GameplayDialogController &GameSession::gameplayDialogController()
{
    return m_gameplayDialogController;
}

const GameplayDialogController &GameSession::gameplayDialogController() const
{
    return m_gameplayDialogController;
}

GameplayOverlayInteractionState &GameSession::overlayInteractionState()
{
    return m_overlayInteractionState;
}

const GameplayOverlayInteractionState &GameSession::overlayInteractionState() const
{
    return m_overlayInteractionState;
}

std::array<uint8_t, SDL_SCANCODE_COUNT> &GameSession::previousKeyboardState()
{
    return m_previousKeyboardState;
}

const std::array<uint8_t, SDL_SCANCODE_COUNT> &GameSession::previousKeyboardState() const
{
    return m_previousKeyboardState;
}

IGameplayWorldRuntime *GameSession::activeWorldRuntime() const
{
    return m_pActiveWorldRuntime;
}

void GameSession::bindActiveWorldRuntime(IGameplayWorldRuntime *pWorldRuntime)
{
    // A world bound is a map loaded, even when the new world object lies where the old one lay: the players are
    // gathered at its arrival point again (updateMapArrival).
    m_pMapArrivalWorldRuntime = nullptr;

    // A map change ends auto-walk.
    m_autoWalkActive = false;

    // A map change unbinds the old world, then binds the new one. Turn-based mode carries over to the new map; a new
    // game and a loaded save reset it (clear, restoreFromSaveData), a party defeat ends it.
    if (m_pActiveWorldRuntime != pWorldRuntime)
    {
        m_turnBasedCombatRuntime.leaveMap();
        m_turnBasedPendingWorldActions = 0;
        m_turnBasedFrameTraceState = {};
    }

    m_pActiveWorldRuntime = pWorldRuntime;

    if (pWorldRuntime != nullptr && data().isBound())
    {
        const MapStatsEntry *pMap = data().mapStats().findByFileName(m_currentMapFileName);
        EventRuntimeState *pState = pWorldRuntime->eventRuntimeState();
        Party *pParty = pWorldRuntime->party();
        if (pMap != nullptr && pState != nullptr && pParty != nullptr)
        {
            const MergedBolsterMapEntry *pBolsterMap = data().mergedBolsterMapTable().findById(pMap->id);
            if (pBolsterMap != nullptr && pBolsterMap->professionMaxRarity.value_or(0) > 0)
            {
                refreshGenericActorNpcRoster(*pState, pWorldRuntime->gameMinutes());
            }
            // House prices that an objective switches read the active party's QBits.
            data().houseTable().setQuestBitQuery([this](uint32_t qbit)
            {
                const Party *pActiveParty =
                    m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;
                return pActiveParty != nullptr && pActiveParty->campaign().hasQuestBit(qbit);
            });
            const auto mapHum = m_worldHum.mapPercents.find(toLowerCopy(m_currentMapFileName));
            pParty->setSpellField(m_worldHum.qbits, m_worldHum.percents,
                mapHum != m_worldHum.mapPercents.end() ? std::optional<int>(mapHum->second) : std::nullopt);
            const auto mapBurn = m_worldFloorBurn.mapTypes.find(toLowerCopy(m_currentMapFileName));
            pParty->setFloorBurn(GameMechanics::parseCombatDamageType(
                mapBurn != m_worldFloorBurn.mapTypes.end() ? mapBurn->second : m_worldFloorBurn.type),
                m_worldFloorBurn.resisted);
            pParty->setObjectiveQBits(m_worldObjectiveQBits);
            pParty->setNpcFollowersActive(m_npcFollowers);
            pParty->setFormationTargetingActive(m_formations);
            pParty->setFleetFootWorld(m_fleetFoot);
            if (!m_npcFollowers)
            {
                // The map loaded its followers before the party knew the world has none (Party::applyGlobalNpcStateTo).
                pState->hiredNpcFollowers.clear();
            }

            if (m_tavernHirelings)
            {
                refreshMercenaryRecruitmentForCurrentMap(
                    *pMap, *pParty, *pState, pWorldRuntime->gameMinutes(),
                    MercenaryRecruitmentTables{
                        .pHouseTable = &data().houseTable(),
                        .pNpcNameTable = &data().mergedNpcNameTable(),
                        .pCharacterSelectionTable = &data().mergedCharacterSelectionTable(),
                        .pCharacterDollTable = &data().characterDollTable(),
                        .pClassSkillTable = &data().classSkillTable(),
                        .pClassMultiplierTable = &data().classMultiplierTable(),
                        .pRaceStartingStatsTable = &data().raceStartingStatsTable(),
                        .pItemTable = &data().itemTable(),
                        .pStandardItemEnchantTable = &data().standardItemEnchantTable(),
                        .pSpecialItemEnchantTable = &data().specialItemEnchantTable(),
                        .pSpellTable = &data().spellTable(),
                    });
            }
            else
            {
                // A world without tavern hirelings: none seated, and none kept from an older save.
                for (const auto &[npcId, recruit] : pState->generatedMercenaryRecruitsByNpcId)
                {
                    pState->npcHouseOverrides.erase(npcId);
                    pParty->campaign().clearNpcHouseOverride(npcId);
                }

                pState->generatedMercenaryRecruitsByNpcId.clear();
            }
        }
    }
    m_mm9QuestMarkerCache.clear();
    ++m_mm9QuestMarkerMapRevision;
}

Mm9QuestMarkerState GameSession::questMarkerForActor(size_t actorIndex) const
{
    if (actorIndex > static_cast<size_t>(std::numeric_limits<uint32_t>::max()))
    {
        return Mm9QuestMarkerState::None;
    }

    const Mm9QuestMarkerState mm9Marker = m_mm9QuestMarkerCache.markerForActor(static_cast<uint32_t>(actorIndex));
    return mm9Marker != Mm9QuestMarkerState::None
        ? mm9Marker
        : m_questHandInMarkerCache.markerForActor(static_cast<uint32_t>(actorIndex));
}

const std::vector<QuestMarkerDoor> &GameSession::questMarkerDoors() const
{
    return m_questHandInMarkerCache.doorMarkers();
}

const GameplayInputFrame *GameSession::currentGameplayInputFrame() const
{
    return m_pCurrentGameplayInputFrame;
}

void GameSession::bindCurrentGameplayInputFrame(const GameplayInputFrame *pInputFrame)
{
    m_pCurrentGameplayInputFrame = pInputFrame;
}

void GameSession::beginFramePerformanceDiagnostics(bool enabled)
{
    if (!enabled)
    {
        if (m_framePerformanceDiagnosticsEnabled)
        {
            m_framePerformanceDiagnosticsEnabled = false;
            m_lastGameplayUpdateFramePerformanceDiagnostics = {};
            m_lastGameplayUiFramePerformanceDiagnostics = {};
            m_gameplayUiRuntime.beginPerformanceFrame(false);
        }

        return;
    }

    m_framePerformanceDiagnosticsEnabled = true;
    m_lastGameplayUpdateFramePerformanceDiagnostics = {};
    m_lastGameplayUpdateFramePerformanceDiagnostics.collected = true;
    m_lastGameplayUiFramePerformanceDiagnostics = {};
    m_lastGameplayUiFramePerformanceDiagnostics.collected = true;
    m_gameplayUiRuntime.beginPerformanceFrame(true);
}

const GameplayUpdateFramePerformanceDiagnostics &
GameSession::lastGameplayUpdateFramePerformanceDiagnostics() const
{
    return m_lastGameplayUpdateFramePerformanceDiagnostics;
}

const GameplayUiFramePerformanceDiagnostics &GameSession::lastGameplayUiFramePerformanceDiagnostics() const
{
    return m_lastGameplayUiFramePerformanceDiagnostics;
}

bool GameSession::logGameplayUpdatePerformanceDiagnostics(uint32_t currentTick) const
{
    constexpr uint32_t LogIntervalMs = 1000;

    if (!m_gameplayUpdatePerformanceDiagnostics.hasActivity()
        || currentTick - m_lastGameplayUpdatePerformanceLogTick < LogIntervalMs)
    {
        return false;
    }

    m_lastGameplayUpdatePerformanceLogTick = currentTick;

    const GameplayUpdatePerformanceDiagnostics diagnostics = m_gameplayUpdatePerformanceDiagnostics;
    const uint64_t measuredNanoseconds =
        diagnostics.sharedFrameStateNanoseconds
        + diagnostics.worldInteractionStateNanoseconds
        + diagnostics.activeMemberSyncNanoseconds
        + diagnostics.sharedInputNanoseconds
        + diagnostics.worldMovementNanoseconds
        + diagnostics.actorAiNanoseconds
        + diagnostics.combatEventsNanoseconds
        + diagnostics.interactionFrameNanoseconds
        + diagnostics.projectileAndCooldownNanoseconds
        + diagnostics.performanceTraceLogNanoseconds;
    const uint64_t untrackedNanoseconds =
        diagnostics.totalNanoseconds > measuredNanoseconds
            ? diagnostics.totalNanoseconds - measuredNanoseconds
            : 0;

    std::cout << "[GameplayUpdatePerf]"
              << " frames=" << diagnostics.frames
              << " active_world_frames=" << diagnostics.activeWorldFrames
              << " actor_ai_frames=" << diagnostics.actorAiFrames
              << " avg_total_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.totalNanoseconds,
                  diagnostics.frames))
              << " avg_untracked_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  untrackedNanoseconds,
                  diagnostics.frames))
              << " avg_shared_frame_state_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.sharedFrameStateNanoseconds,
                  diagnostics.frames))
              << " avg_world_interaction_state_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.worldInteractionStateNanoseconds,
                  diagnostics.frames))
              << " avg_active_member_sync_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.activeMemberSyncNanoseconds,
                  diagnostics.frames))
              << " avg_shared_input_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.sharedInputNanoseconds,
                  diagnostics.frames))
              << " avg_world_movement_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.worldMovementNanoseconds,
                  diagnostics.frames))
              << " avg_actor_ai_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.actorAiNanoseconds,
                  diagnostics.frames))
              << " avg_combat_events_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.combatEventsNanoseconds,
                  diagnostics.frames))
              << " avg_interaction_frame_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.interactionFrameNanoseconds,
                  diagnostics.frames))
              << " avg_projectile_cooldown_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.projectileAndCooldownNanoseconds,
                  diagnostics.frames))
              << " avg_performance_trace_log_us=" << nanosecondsToMicroseconds(averageNanoseconds(
                  diagnostics.performanceTraceLogNanoseconds,
                  diagnostics.frames))
              << '\n';

    m_gameplayUpdatePerformanceDiagnostics = {};
    return true;
}

void GameSession::logTurnBasedFrameTraceIfNeeded(
    bool actorAiUpdate,
    bool gameplayPaused,
    bool allowMoveInput,
    bool movementStep,
    bool cursorMode,
    bool modalBlocked,
    bool pendingSpellTarget,
    bool sharedWorldBlocked,
    float movementDeltaSeconds,
    float frameDeltaSeconds)
{
    constexpr uint32_t LogIntervalMs = 1000;

    if (!m_turnBasedCombatRuntime.active())
    {
        m_turnBasedFrameTraceState = {};
        return;
    }

    const uint32_t currentTick = SDL_GetTicks();
    const TurnBasedCombatStage stage = m_turnBasedCombatRuntime.stage();
    const int movementActionPoints = m_turnBasedCombatRuntime.movementActionPoints();
    const int pendingActions = m_turnBasedCombatRuntime.pendingActions();

    const bool stateChanged =
        !m_turnBasedFrameTraceState.active
        || m_turnBasedFrameTraceState.stage != stage
        || m_turnBasedFrameTraceState.actorAiUpdate != actorAiUpdate
        || m_turnBasedFrameTraceState.gameplayPaused != gameplayPaused
        || m_turnBasedFrameTraceState.allowMoveInput != allowMoveInput
        || m_turnBasedFrameTraceState.cursorMode != cursorMode
        || m_turnBasedFrameTraceState.modalBlocked != modalBlocked
        || m_turnBasedFrameTraceState.pendingSpellTarget != pendingSpellTarget
        || m_turnBasedFrameTraceState.sharedWorldBlocked != sharedWorldBlocked
        || m_turnBasedFrameTraceState.movementActionPoints != movementActionPoints
        || m_turnBasedFrameTraceState.pendingActions != pendingActions;
    const bool periodic =
        !m_turnBasedFrameTraceState.active
        || currentTick - m_turnBasedFrameTraceState.lastLogTick >= LogIntervalMs;

    if (stateChanged || movementStep || periodic)
    {
        const char *reason = movementStep ? "movement_step" : (stateChanged ? "state" : "periodic");
        GAMEPLAY_DEBUG_TRACE(
            "turn_based_frame reason=" + std::string(reason)
            + " stage=" + std::string(turnBasedStageName(stage))
            + " actor_ai_update=" + (actorAiUpdate ? "true" : "false")
            + " gameplay_paused=" + (gameplayPaused ? "true" : "false")
            + " allow_move_input=" + (allowMoveInput ? "true" : "false")
            + " cursor_mode=" + (cursorMode ? "true" : "false")
            + " modal_blocked=" + (modalBlocked ? "true" : "false")
            + " pending_spell_target=" + (pendingSpellTarget ? "true" : "false")
            + " shared_world_blocked=" + (sharedWorldBlocked ? "true" : "false")
            + " movement_dt=" + std::to_string(movementDeltaSeconds)
            + " frame_dt=" + std::to_string(frameDeltaSeconds)
            + " movement_ap=" + std::to_string(movementActionPoints)
            + " pending=" + std::to_string(pendingActions));
        m_turnBasedFrameTraceState.lastLogTick = currentTick;
    }

    m_turnBasedFrameTraceState.active = true;
    m_turnBasedFrameTraceState.stage = stage;
    m_turnBasedFrameTraceState.actorAiUpdate = actorAiUpdate;
    m_turnBasedFrameTraceState.gameplayPaused = gameplayPaused;
    m_turnBasedFrameTraceState.allowMoveInput = allowMoveInput;
    m_turnBasedFrameTraceState.cursorMode = cursorMode;
    m_turnBasedFrameTraceState.modalBlocked = modalBlocked;
    m_turnBasedFrameTraceState.pendingSpellTarget = pendingSpellTarget;
    m_turnBasedFrameTraceState.sharedWorldBlocked = sharedWorldBlocked;
    m_turnBasedFrameTraceState.movementActionPoints = movementActionPoints;
    m_turnBasedFrameTraceState.pendingActions = pendingActions;
}

void GameSession::setGameSpeed(float speed)
{
    m_gameSpeed = speed > 0.0f ? speed : 1.0f;

    if (IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime())
    {
        pWorldRuntime->setGameSpeed(m_gameSpeed);
    }
}

void GameSession::updateGameplay(
    const GameplayInputFrame &rawInput,
    float deltaSeconds,
    bool collectPerformanceDiagnostics)
{
    const uint64_t totalBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    // While a cinematic plays the party takes no input: the frame runs on an input with nothing held.
    const bool cinematicPlaying = updateCinematics(rawInput, deltaSeconds);
    // Nor is it fought or hurt, and its buffs keep their time (OY-866). Set anew every frame, so that no way out of a
    // cinematic (its end, a skip, a map change, a load) can leave a party marked.
    if (IGameplayWorldRuntime *pWatchedWorld = activeWorldRuntime())
    {
        if (Party *pOwnParty = pWatchedWorld->party())
        {
            pOwnParty->setWatchingCinematic(cinematicPlaying);
        }
    }

    // In a co-op session the others fight on, unless each of them watches too or is down.
    const bool cinematicStopsFight = cinematicPlaying
        && std::none_of(m_guestPlayers.begin(), m_guestPlayers.end(),
            [](const std::unique_ptr<GuestPlayer> &pGuest)
            {
                return !pGuest->loadingMap && pGuest->party.inTheFight();
            });
    m_gameplayScreenRuntime.updateVoiceLines(deltaSeconds, cinematicPlaying);
    const GameplayInputFrame &unownedInput = cinematicPlaying ? m_cinematicInputFrame : rawInput;
    // A press belongs to the screen it began on. When another screen opens under a finger or button still down (a tap
    // on Rest in the touch menu ring opening the rest screen, a dialogue opening under the finger that tapped its
    // speaker), the new screen sees the left button up until it is let go: otherwise it takes that press, and its
    // release, for a click on whatever of its own lies under the finger.
    const GameplayHudScreenState screen = m_gameplayScreenRuntime.currentHudScreenState();
    if (unownedInput.leftMouseButton.pressed)
    {
        m_leftPressScreen = screen;
        m_leftPressMasked = false;
    }
    else if (m_leftPressScreen && *m_leftPressScreen != screen)
    {
        m_leftPressMasked = true;
    }
    const bool leftPressMasked = m_leftPressMasked
        && (unownedInput.leftMouseButton.held || unownedInput.leftMouseButton.released);
    if (!unownedInput.leftMouseButton.held)
    {
        m_leftPressScreen.reset();
        m_leftPressMasked = false;
    }
    if (leftPressMasked)
    {
        m_screenOwnedInputFrame = unownedInput;
        m_screenOwnedInputFrame.leftMouseButton = {};
    }
    const GameplayInputFrame &input = leftPressMasked ? m_screenOwnedInputFrame : unownedInput;

    if (collectPerformanceDiagnostics)
    {
        ++m_gameplayUpdatePerformanceDiagnostics.frames;
    }

    const auto recordDiagnostics =
        [&](uint64_t &aggregateField, uint64_t &frameField, uint64_t beginTickCount)
    {
        if (collectPerformanceDiagnostics)
        {
            const uint64_t elapsedNanoseconds = SDL_GetTicksNS() - beginTickCount;
            aggregateField += elapsedNanoseconds;
            frameField += elapsedNanoseconds;
        }
    };

    bindCurrentGameplayInputFrame(&input);
    m_sharedInputFrameResult = {};

    const uint64_t sharedFrameStateBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    GameplayScreenFrameUpdateConfig frameUpdateConfig = {};
    frameUpdateConfig.updateBuffInspectOverlay =
        m_currentSceneKind == SceneKind::Outdoor || m_currentSceneKind == SceneKind::Indoor;
    GameplayScreenController::updateSharedFrameState(
        m_gameplayScreenRuntime,
        input.screenWidth,
        input.screenHeight,
        deltaSeconds,
        frameUpdateConfig);
    recordDiagnostics(
        m_gameplayUpdatePerformanceDiagnostics.sharedFrameStateNanoseconds,
        m_lastGameplayUpdateFramePerformanceDiagnostics.sharedFrameStateNanoseconds,
        sharedFrameStateBeginTickCount);

    IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime();
    const uint64_t worldInteractionStateBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    const bool hasActiveLootView =
        pWorldRuntime != nullptr
        && (pWorldRuntime->activeChestView() != nullptr || pWorldRuntime->activeCorpseView() != nullptr);
    const GameplayStandardWorldInteractionFrameState worldInteractionFrameState =
        GameplayScreenController::captureStandardWorldInteractionFrameState(m_gameplayScreenRuntime);
    m_sharedWorldInteractionBlockedThisFrame =
        GameplayScreenController::isStandardWorldInteractionBlockedForFrame(
            m_gameplayScreenRuntime,
            GameplayStandardWorldInteractionFrameGateConfig{
                .state = worldInteractionFrameState,
                .hasActiveLootView = hasActiveLootView,
            });
    recordDiagnostics(
        m_gameplayUpdatePerformanceDiagnostics.worldInteractionStateNanoseconds,
        m_lastGameplayUpdateFramePerformanceDiagnostics.worldInteractionStateNanoseconds,
        worldInteractionStateBeginTickCount);

    if (pWorldRuntime != nullptr)
    {
        if (collectPerformanceDiagnostics)
        {
            ++m_gameplayUpdatePerformanceDiagnostics.activeWorldFrames;
        }

        updateGuestPlayers(*pWorldRuntime, deltaSeconds);

        const uint64_t activeMemberSyncBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        synchronizeGameplayActiveMemberToReadyMember(
            m_gameplayScreenRuntime,
            m_gameplayScreenState,
            m_turnBasedCombatRuntime);
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.activeMemberSyncNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.activeMemberSyncNanoseconds,
            activeMemberSyncBeginTickCount);

        const Party *pParty = pWorldRuntime->party();
        const bool hasReadyMember = pParty != nullptr && pParty->hasSelectableMemberInGameplay();
        const bool isUtilitySpellModalActive =
            m_gameplayScreenRuntime.utilitySpellOverlayReadOnly().active
            && m_gameplayScreenRuntime.utilitySpellOverlayReadOnly().mode
                != GameplayUiController::UtilitySpellOverlayMode::InventoryTarget;
        const bool isModalOverlayActive = m_gameplayScreenRuntime.modalOverlayOpen();

        const uint64_t sharedInputBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        m_sharedInputFrameResult =
            GameplayInputController::updateSharedGameplayInputFrame(
                m_gameplayScreenState,
                m_gameplayScreenRuntime,
                m_gameplaySpellService,
                GameplaySharedInputFrameConfig{
                    .pKeyboardState = input.keyboardState(),
                    .pInputFrame = &input,
                    .mouseWheelDelta = input.mouseWheelDelta,
                    .screenWidth = input.screenWidth,
                    .screenHeight = input.screenHeight,
                    .pointerX = input.pointerX,
                    .pointerY = input.pointerY,
                    .leftButtonPressed = input.leftMouseButton.held,
                    .rightButtonPressed = input.rightMouseButton.held,
                    .hasReadyMember = hasReadyMember,
                    .canBeginQuickCast = true,
                    .isUtilitySpellModalActive = isUtilitySpellModalActive,
                    .isModalOverlayActive = isModalOverlayActive,
                    .processSharedGameplayHotkeys = true,
                    .processQuickCast = true,
                });
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.sharedInputNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.sharedInputNanoseconds,
            sharedInputBeginTickCount);

        if (input.localInputHeld)
        {
            // A screen of this game lies over the world: the world goes on without this game's input, and the mouse
            // is the screen's.
            m_sharedInputFrameResult.worldInputBlocked = true;
            m_sharedInputFrameResult.mouseLookPolicy = {};
            m_sharedInputFrameResult.mouseLookPolicy.cursorModeActive = true;
        }

        GameplayInputFrame worldInput = input;

        if (m_overlayInteractionState.gameplayHudAttackRequested)
        {
            pulseGameplayAction(worldInput, KeyboardAction::Attack);
            m_overlayInteractionState.gameplayHudAttackRequested = false;
        }

        // The touch screen's Attack button is the Attack key: pressed, it attacks at once; held, it repeats as a held
        // key does, so a thumb need not tap for every blow. The other thumb keeps moving meanwhile.
        const bool hudAttackButtonHeld =
            m_overlayInteractionState.gameplayHudClickLatch
            && m_overlayInteractionState.gameplayHudPressedTarget.type == GameplayHudPointerTargetType::AttackButton
            && input.leftMouseButton.held;
        if (hudAttackButtonHeld)
        {
            GameplayButtonInputState &attack = worldInput.actions[keyboardActionIndex(KeyboardAction::Attack)];
            attack.pressed = attack.pressed || !m_hudAttackButtonHeld;
            attack.held = true;
            attack.released = false;
            // The finger on the button is not a click in the world.
            worldInput.leftMouseButton = {};
        }
        m_hudAttackButtonHeld = hudAttackButtonHeld;

        if (m_overlayInteractionState.gameplayHudTriggerRequested)
        {
            pulseGameplayAction(worldInput, KeyboardAction::Trigger);
            m_overlayInteractionState.gameplayHudTriggerRequested = false;
        }

        const bool gameplayHudPointerActive =
            m_overlayInteractionState.gameplayHudClickLatch
            && m_overlayInteractionState.gameplayHudPressedTarget.type != GameplayHudPointerTargetType::None;
        const bool quickCastHudPointerActive =
            gameplayHudPointerActive
            && m_overlayInteractionState.gameplayHudPressedTarget.type
                == GameplayHudPointerTargetType::QuickCastButton;
        const bool gameplayCursorModeActive = m_sharedInputFrameResult.mouseLookPolicy.cursorModeActive;
        const bool pendingSpellTargetActive = m_gameplayScreenState.pendingSpellTarget().active;
        const bool gameplayHudPointerBlocksWorldInput =
            gameplayHudPointerActive
            && (!quickCastHudPointerActive || pendingSpellTargetActive)
            && !hudAttackButtonHeld;
        const bool rightMouseInspectPauseActive = input.rightMouseButton.held;
        const bool modalWorldInputBlocked =
            m_sharedInputFrameResult.journalInputConsumed
            || m_sharedInputFrameResult.worldInputBlocked
            || gameplayHudPointerBlocksWorldInput;
        const bool standardWorldInputBlocked =
            gameplayCursorModeActive
            || modalWorldInputBlocked;
        const bool allowWorldMovementInput =
            !standardWorldInputBlocked
            && !pendingSpellTargetActive
            && !rightMouseInspectPauseActive;

        // Auto-walk (OY-628) holds Forward for the world, so running, strafing and turning act as with the key held.
        // A screen or dialogue over play, a spell waiting for a target, a cinematic and turn-based combat end it; the
        // right button's inspect pause and a click on the HUD only hold the party for their moment.
        m_autoWalkActive = GameplayInputController::updateAutoWalk(
            m_autoWalkActive,
            GameplayAutoWalkInput{
                .togglePressed = input.action(KeyboardAction::AutoWalk).pressed,
                .forwardPressed = input.action(KeyboardAction::Forward).pressed,
                .backwardPressed = input.action(KeyboardAction::Backward).pressed,
                .canWalk = !cinematicPlaying
                    && !m_sharedInputFrameResult.journalInputConsumed
                    && !m_sharedInputFrameResult.worldInputBlocked
                    && !pendingSpellTargetActive
                    && m_gameplayScreenRuntime.currentHudScreenState() == GameplayHudScreenState::Gameplay,
                .turnBased = m_turnBasedCombatRuntime.active(),
            });

        if (m_autoWalkActive)
        {
            worldInput.actions[keyboardActionIndex(KeyboardAction::Forward)].held = true;
        }

        // A co-op player whose character is down lies where it fell until it is helped up or returns: it looks
        // around and does not walk. (Alone, a party that cannot act is a defeat, and this never arises.)
        if (const Party *pOwnParty = m_coopSession ? partyOfPlayer(LocalPlayer) : nullptr;
            pOwnParty != nullptr && !pOwnParty->hasActableMember())
        {
            m_autoWalkActive = false;

            for (const KeyboardAction action : {KeyboardAction::Forward, KeyboardAction::Backward,
                     KeyboardAction::Left, KeyboardAction::Right, KeyboardAction::Jump, KeyboardAction::FlyUp,
                     KeyboardAction::FlyDown, KeyboardAction::KnightCharge})
            {
                worldInput.actions[keyboardActionIndex(action)] = {};
            }
        }
        // Modal screens (inventory, dialogue, rest, menus) freeze party timers and physics like the original; outdoor
        // movement already returns early on the same flags. In a co-op session they hold this game's input only
        // (allowWorldMovementInput above): the party's timers and physics go on.
        // A co-op session's travel vote holds every game's world while it is open (it lapses after a minute):
        // nobody is fought or walks off while the players decide.
        const bool travelVoteOpen = m_coopSession && m_travelProposal.has_value() && m_travelProposal->open;
        const bool worldMovementPaused =
            travelVoteOpen
            || (!m_coopSession
                && (rightMouseInspectPauseActive
                    || m_sharedInputFrameResult.journalInputConsumed
                    || m_sharedInputFrameResult.worldInputBlocked));
        float worldMovementDeltaSeconds = worldMovementPaused ? 0.0f : deltaSeconds;
        worldInput.cameraDeltaSeconds = worldMovementDeltaSeconds;
        bool turnBasedMovementStep = false;
        if (m_turnBasedCombatRuntime.active() && !worldMovementPaused)
        {
            const bool classicTurnKeys =
                m_gameplayScreenRuntime.settingsSnapshot().controlScheme == ControlScheme::Classic;
            turnBasedMovementStep =
                m_turnBasedCombatRuntime.noteMovementInput(worldInput, deltaSeconds, classicTurnKeys);
            worldMovementDeltaSeconds = m_turnBasedCombatRuntime.movementDeltaSecondsForFrame(deltaSeconds);
            if (!turnBasedMovementStep)
            {
                GameplayButtonInputState &flyUp = worldInput.actions[keyboardActionIndex(KeyboardAction::FlyUp)];
                GameplayButtonInputState &flyDown = worldInput.actions[keyboardActionIndex(KeyboardAction::FlyDown)];
                // In the movement stage the party rises, sinks and lands without spending movement points (OY-654).
                const bool flightStep = m_turnBasedCombatRuntime.stage() == TurnBasedCombatStage::Movement
                    && pWorldRuntime->partyNeedsTurnBasedFlightUpdate(flyUp.held || flyDown.held);

                if (!flightStep)
                {
                    // The same keys climb ladders and swim: neither is free.
                    flyUp = {};
                    flyDown = {};
                }

                if (flightStep || pWorldRuntime->partyNeedsTurnBasedPhysicsUpdate())
                {
                    worldInput.turnBasedPhysicsStep = true;
                    worldMovementDeltaSeconds = deltaSeconds;
                }
            }
        }

        const uint64_t worldMovementBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        pWorldRuntime->updateWorldMovement(worldInput, worldMovementDeltaSeconds, allowWorldMovementInput);
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.worldMovementNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.worldMovementNanoseconds,
            worldMovementBeginTickCount);

        if (collectPerformanceDiagnostics)
        {
            const GameplayWorldMovementFrameDiagnostics *pWorldMovementDiagnostics =
                pWorldRuntime->lastWorldMovementFrameDiagnostics();

            if (pWorldMovementDiagnostics != nullptr)
            {
                m_lastGameplayUpdateFramePerformanceDiagnostics.worldMovement = *pWorldMovementDiagnostics;
            }
        }

        const bool gameplayWorldPaused =
            travelVoteOpen
            || (!m_coopSession
                && (modalWorldInputBlocked
                    || pendingSpellTargetActive
                    || m_sharedWorldInteractionBlockedThisFrame
                    || rightMouseInspectPauseActive));

        const Party *pTurnBasedParty = pWorldRuntime->party();
        const bool turnBasedWorldPaused =
            m_turnBasedCombatRuntime.active()
            && !m_turnBasedCombatRuntime.shouldUpdateActorAi(pTurnBasedParty);
        pWorldRuntime->setTurnBasedActorMode(m_turnBasedCombatRuntime.actorMode());

        synchronizeTurnBasedPendingWorldActions(
            m_turnBasedCombatRuntime,
            pWorldRuntime,
            m_playerCommands.missileVolleyCount(),
            m_turnBasedPendingWorldActions);

        logTurnBasedFrameTraceIfNeeded(
            !turnBasedWorldPaused,
            gameplayWorldPaused,
            allowWorldMovementInput,
            turnBasedMovementStep,
            gameplayCursorModeActive,
            modalWorldInputBlocked,
            pendingSpellTargetActive,
            m_sharedWorldInteractionBlockedThisFrame,
            worldMovementDeltaSeconds,
            deltaSeconds);

        if (!gameplayWorldPaused)
        {
            updateSummonerPets(*pWorldRuntime, deltaSeconds);
            // Also through the player's phases of turn-based combat, in which the party walks.
            updateFleetFootSpeed(*pWorldRuntime, deltaSeconds);
        }

        if (!gameplayWorldPaused && !turnBasedWorldPaused)
        {
            if (collectPerformanceDiagnostics)
            {
                ++m_gameplayUpdatePerformanceDiagnostics.actorAiFrames;
            }

            const uint64_t actorAiBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
            pWorldRuntime->updateActorAi(deltaSeconds);
            m_playerCommands.updateMissileVolleys(deltaSeconds);
            // A ruleset's timers (MAW's poison, monster regeneration and auras, solo talents) follow the game clock,
            // which turn-based combat moves once per completed turn (GameplayController); actor AI time is not it.
            const bool turnBased = m_turnBasedCombatRuntime.active();
            // A cinematic holds them for the party that watches it (OY-866), and the monsters' once nobody fights.
            const bool partyTimersHeld = turnBased || cinematicPlaying;
            const float rulesSeconds = partyTimersHeld ? 0.0f : deltaSeconds;
            gameRulesFor(pWorldRuntime->party()).monsters.updateMonsters(
                *pWorldRuntime, turnBased || cinematicStopsFight ? 0.0f : deltaSeconds);

            if (Party *pParty = pWorldRuntime->party())
            {
                // Hesper's Berserker's Seed works while a hostile is in melee reach: tested a few times a second, and
                // only while a member wears one.
                if (pParty->implantMeleeReachCheckDue(deltaSeconds))
                {
                    pParty->setHostileInMeleeReach(partyHasHostileInMeleeReach(*pWorldRuntime));
                }

                updateLentAuras(deltaSeconds);

                // A zero step applies the auras at once, so turn-based frames leave them to the turn.
                if (!partyTimersHeld)
                {
                    pParty->rules().spells.updateAuras(*pParty, deltaSeconds);
                    pParty->rules().skills.updateRegeneration(*pParty, *pWorldRuntime, deltaSeconds);
                }

                // The class bars drain in real time only (user, 2026-12-11); their per-second limit counts always.
                pParty->updateClassResources(deltaSeconds, !partyTimersHeld);

                pParty->rules().combat.updateCombat(*pParty, *pWorldRuntime, rulesSeconds);
                pParty->rules().classes.update(*pParty, *pWorldRuntime, rulesSeconds);
            }

            // The other players' parties: their own games run the rules for them. What this game reads of them when
            // its world does something to them (a monster's hit) is worked out here.
            for (const std::unique_ptr<GuestPlayer> &pGuest : m_guestPlayers)
            {
                setRulesPartyInPlay(pGuest->id);
                pGuest->party.rules().combat.observeRemoteParty(
                    pGuest->party,
                    *pWorldRuntime,
                    pGuest->body.x,
                    pGuest->body.y);
            }

            setRulesPartyInPlay(LocalPlayer);
            recordDiagnostics(
                m_gameplayUpdatePerformanceDiagnostics.actorAiNanoseconds,
                m_lastGameplayUpdateFramePerformanceDiagnostics.actorAiNanoseconds,
                actorAiBeginTickCount);
        }
        else if (turnBasedWorldPaused)
        {
            pWorldRuntime->updateTurnBasedPausedActorAnimations(deltaSeconds);

            // A turn's volley flies while the monsters wait. What a monster's death brings (a Broodlord's Broodlings)
            // comes at once too, also when no other monster is left to take a turn; the rules' timers stand still.
            if (!gameplayWorldPaused)
            {
                m_playerCommands.updateMissileVolleys(deltaSeconds);
                gameRulesFor(pWorldRuntime->party()).monsters.updateMonsters(*pWorldRuntime, 0.0f);
            }
        }

        if (!gameplayWorldPaused)
        {
            pWorldRuntime->actorHitFeedback().update(deltaSeconds);
        }

        synchronizeTurnBasedPendingWorldActions(
            m_turnBasedCombatRuntime,
            pWorldRuntime,
            m_playerCommands.missileVolleyCount(),
            m_turnBasedPendingWorldActions);

        // A Time Stop ends turn-based combat: time stands still for the party to act in real time, not turn by turn
        // (user, 2026-12-08). The members' turn recovery carries over as when the mode is turned off.
        if (!gameplayWorldPaused && m_turnBasedCombatRuntime.active() && pWorldRuntime->timeStopSeconds().first > 0.0f)
        {
            m_turnBasedCombatRuntime.end(pWorldRuntime->party(), pWorldRuntime);
            m_gameplayScreenRuntime.playCommonUiSound(SoundId::EndTurnBasedMode);
            m_gameplayScreenRuntime.setStatusBarEvent(Engine::tr("Realtime mode"));
        }

        // A cinematic holds the attack stage where it is: the monsters' queued turns would pass without a blow.
        if (!gameplayWorldPaused
            && !(cinematicStopsFight && m_turnBasedCombatRuntime.stage() == TurnBasedCombatStage::Attack))
        {
            m_turnBasedCombatRuntime.update(pWorldRuntime->party(), pWorldRuntime, deltaSeconds);
        }

        const uint64_t combatEventsBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        // The combat log records only while it is shown (nothing is kept or worded otherwise).
        m_gameplayScreenRuntime.combatLog().setRecording(m_gameplayScreenRuntime.combatLogShown());
        m_gameplayScreenRuntime.combatLog().setGameMinutes(pWorldRuntime->gameMinutes());
        Party *pMutableParty = pWorldRuntime->party();
        if (pMutableParty != nullptr && !m_gameplayCombatController.pendingCombatEvents().empty())
        {
            if (m_guestPlayers.empty())
            {
                GameplayCombatController::PendingCombatEventContext combatEventContext{
                    .party = *pMutableParty,
                    .pWorldRuntime = pWorldRuntime,
                    .pRuntime = &m_gameplayScreenRuntime,
                };
                m_gameplayCombatController.handleAndClearPendingCombatEvents(combatEventContext);
            }
            else
            {
                // Each player's hits go to that player's party, and the ruleset reads that party's own values
                // while they are worked out: the controller asks for a player's party just before it handles that
                // player's hits.
                m_gameplayCombatController.handleAndClearPendingCombatEvents(
                    [this](PlayerId player)
                    {
                        setRulesPartyInPlay(player);
                        return partyOfPlayer(player);
                    },
                    pWorldRuntime,
                    &m_gameplayScreenRuntime,
                    {[this](PlayerId player) { return playersWhoMayCover(player); },
                        [this](PlayerId player, const std::string &text)
                        {
                            if (GuestPlayer *pGuest = guestPlayer(player))
                            {
                                pGuest->outcome.statusTexts.emplace_back(text, 2.0f);
                            }
                        }});
                setRulesPartyInPlay(LocalPlayer);
            }
        }
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.combatEventsNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.combatEventsNanoseconds,
            combatEventsBeginTickCount);

        const bool worldInputBlocked = modalWorldInputBlocked || m_sharedWorldInteractionBlockedThisFrame;
        const uint64_t interactionFrameBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        GameplayInteractionController::updateWorldInteractionFrame(
            m_gameplayScreenState,
            m_overlayInteractionState,
            m_gameplayScreenRuntime,
            m_gameplaySpellService,
            worldInput,
            m_sharedInputFrameResult,
            worldInputBlocked);
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.interactionFrameNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.interactionFrameNanoseconds,
            interactionFrameBeginTickCount);
    }

    updateMm9QuestMarkerCache();
    updateQuestHandInMarkerCache();

    if (deltaSeconds > 0.0f && (m_coopSession || !input.rightMouseButton.held))
    {
        const uint64_t projectileCooldownBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
        m_gameplayProjectileService.updateProjectileImpactPresentation(deltaSeconds);
        GameplayActionController::updateCooldowns(m_gameplayScreenState, deltaSeconds);
        recordDiagnostics(
            m_gameplayUpdatePerformanceDiagnostics.projectileAndCooldownNanoseconds,
            m_lastGameplayUpdateFramePerformanceDiagnostics.projectileAndCooldownNanoseconds,
            projectileCooldownBeginTickCount);
    }

    if (collectPerformanceDiagnostics)
    {
        const uint64_t totalNanoseconds = SDL_GetTicksNS() - totalBeginTickCount;
        m_gameplayUpdatePerformanceDiagnostics.totalNanoseconds += totalNanoseconds;
        m_lastGameplayUpdateFramePerformanceDiagnostics.totalNanoseconds += totalNanoseconds;
        const uint64_t performanceLogBeginTickCount = SDL_GetTicksNS();
        const bool loggedPerformanceDiagnostics = logGameplayUpdatePerformanceDiagnostics(SDL_GetTicks());
        const uint64_t performanceLogNanoseconds = SDL_GetTicksNS() - performanceLogBeginTickCount;
        m_lastGameplayUpdateFramePerformanceDiagnostics.performanceTraceLogNanoseconds +=
            performanceLogNanoseconds;
        m_lastGameplayUpdateFramePerformanceDiagnostics.totalNanoseconds += performanceLogNanoseconds;

        if (!loggedPerformanceDiagnostics)
        {
            m_gameplayUpdatePerformanceDiagnostics.performanceTraceLogNanoseconds +=
                performanceLogNanoseconds;
            m_gameplayUpdatePerformanceDiagnostics.totalNanoseconds += performanceLogNanoseconds;
        }
    }
}

namespace
{
// The cinematic's view of the active world: actor positions and the party for its camera, map events, sounds and actor
// steps through the same channels the event scripts use.
class SessionCinematicWorld : public ICinematicWorld
{
public:
    explicit SessionCinematicWorld(IGameplayWorldRuntime &world)
        : m_world(world)
    {
    }

    std::optional<GameplayWorldPoint> actorFeet(size_t actorIndex) const override
    {
        GameplayRuntimeActorState state = {};

        if (!m_world.actorRuntimeState(actorIndex, state))
        {
            return std::nullopt;
        }

        return GameplayWorldPoint{state.preciseX, state.preciseY, state.preciseZ};
    }

    float actorHeight(size_t actorIndex) const override
    {
        GameplayRuntimeActorState state = {};
        return m_world.actorRuntimeState(actorIndex, state) ? float(state.bodyHeight != 0 ? state.bodyHeight
            : state.height) : 0.0f;
    }

    GameplayWorldPoint partyEye() const override
    {
        return {m_world.partyX(), m_world.partyY(), m_world.partyEyeZ()};
    }

    void runEvent(uint16_t eventId) override
    {
        // A guest's game shows the cinematic; the events it runs are the host's world's to run.
        if (m_world.replica())
        {
            return;
        }

        // What the story does to the party during its own cinematic counts: a cue that hurts it hurts it, and one
        // that lets time pass ages its buffs.
        Party *pParty = m_world.party();
        const bool watching = pParty != nullptr && pParty->watchingCinematic();

        if (watching)
        {
            pParty->setWatchingCinematic(false);
        }

        size_t previousMessageCount = 0;

        if (!m_world.executeMapEvent(eventId, previousMessageCount))
        {
            std::cerr << "Cinematic: map event " << eventId << " did not run\n";
        }

        if (watching)
        {
            pParty->setWatchingCinematic(true);
        }
    }

    void playSound(const std::string &soundName) override
    {
        if (EventRuntimeState *pEvents = m_world.eventRuntimeState())
        {
            EventRuntimeState::PendingSound request = {};
            request.soundScope = SoundScope::World;
            request.soundName = soundName;
            pEvents->pendingSounds.push_back(std::move(request));
        }
    }

    void setActorHidden(size_t actorIndex, bool hidden) override
    {
        EventRuntimeState *pEvents = m_world.eventRuntimeState();

        if (pEvents == nullptr)
        {
            return;
        }

        // As evt.SetMonsterBit(actor, Invisible, hidden) does.
        const uint32_t actorId = uint32_t(actorIndex);
        const uint32_t bit = uint32_t(EvtActorAttribute::Invisible);
        std::unordered_map<uint32_t, uint32_t> &setMasks = hidden ? pEvents->actorSetMasks : pEvents->actorClearMasks;
        std::unordered_map<uint32_t, uint32_t> &clearMasks = hidden ? pEvents->actorClearMasks : pEvents->actorSetMasks;
        setMasks[actorId] |= bit;

        if (const auto found = clearMasks.find(actorId); found != clearMasks.end())
        {
            found->second &= ~bit;

            if (found->second == 0)
            {
                clearMasks.erase(found);
            }
        }

        m_world.applyEventRuntimeState();
    }

    void placeActor(size_t actorIndex, const GameplayWorldPoint &feet) override
    {
        if (ISceneEventContext *pContext = m_world.sceneEventContext())
        {
            pContext->setMapActorPosition(actorIndex, feet.x, feet.y, feet.z);
        }
    }

    void faceActor(size_t actorIndex, float yawRadians, float seconds) override
    {
        EventRuntimeState *pEvents = m_world.eventRuntimeState();
        GameplayRuntimeActorState state = {};

        if (pEvents == nullptr || !m_world.actorRuntimeState(actorIndex, state))
        {
            return;
        }

        // From the heading it shows now (its AI's, or a turn already given).
        EventRuntimeState::ActorPresentation &presentation = pEvents->actorPresentations[uint32_t(actorIndex)];
        presentation.yawFromRadians = state.yawRadians;
        presentation.yawToRadians = yawRadians;
        presentation.turnSeconds = std::max(seconds, 0.0f);
        presentation.turnElapsedSeconds = 0.0f;
        presentation.yawRadians = presentation.turnSeconds > 0.0f ? state.yawRadians : yawRadians;
    }

    void playActorClip(size_t actorIndex, const std::string &clip, bool loop) override
    {
        if (EventRuntimeState *pEvents = m_world.eventRuntimeState())
        {
            EventRuntimeState::ActorPresentation &presentation = pEvents->actorPresentations[uint32_t(actorIndex)];
            presentation.clip = clip;
            presentation.then.clear();
            presentation.hold = false;
            presentation.loop = loop;
            presentation.clipSeconds = 0.0f;
        }
    }

    void clearActorPresentation(size_t actorIndex) override
    {
        if (EventRuntimeState *pEvents = m_world.eventRuntimeState())
        {
            pEvents->actorPresentations.erase(uint32_t(actorIndex));
        }
    }

    void moveDecoration(uint32_t decorationKey, const GameplayWorldPoint &offset, float seconds) override
    {
        if (EventRuntimeState *pEvents = m_world.eventRuntimeState())
        {
            OpenYAMM::Game::moveDecoration(*pEvents, decorationKey, {offset.x, offset.y, offset.z}, seconds);
        }
    }

private:
    IGameplayWorldRuntime &m_world;
};

bool newlyPressed(const GameplayInputFrame &input, SDL_Scancode scancode)
{
    return input.scancodePressCount(scancode) > 0;
}
}

void GameSession::setMapCinematics(std::optional<CinematicLibrary> library)
{
    m_mapCinematics = std::move(library);
}

const std::optional<CinematicLibrary> &GameSession::mapCinematics() const
{
    return m_mapCinematics;
}

CinematicRuntime &GameSession::cinematicRuntime()
{
    return m_cinematicRuntime;
}

std::vector<float> GameSession::takeLightningFlashes()
{
    std::vector<float> distances;
    distances.swap(m_lightningFlashDistances);
    return distances;
}

uint32_t GameSession::lightningFlashCount() const
{
    return m_lightningFlashCount;
}

const CinematicRuntime &GameSession::cinematicRuntime() const
{
    return m_cinematicRuntime;
}

bool GameSession::playCinematic(const std::string &id, uint16_t doneEventId)
{
    IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return false;
    }

    SessionCinematicWorld world(*pWorldRuntime);
    const CinematicDefinition *pDefinition = m_mapCinematics ? m_mapCinematics->find(id) : nullptr;

    if (pDefinition == nullptr)
    {
        // The script goes on as if it had played (its done event runs), so a missing cinematic loses no progress.
        std::cerr << "Cinematic: " << m_currentMapFileName << " has no cinematic '" << id << "'\n";

        if (doneEventId != 0)
        {
            world.runEvent(doneEventId);
        }

        return false;
    }

    std::cout << "Cinematic: " << id << " starts (" << pDefinition->durationSeconds << " s)\n";
    m_cinematicRuntime.start(*pDefinition, doneEventId, world);

    if (m_cinematicStarted)
    {
        m_cinematicStarted(id);
    }

    return true;
}

void GameSession::setCinematicStartedCallback(std::function<void(const std::string &id)> callback)
{
    m_cinematicStarted = std::move(callback);
}

void GameSession::stopCinematics()
{
    m_cinematicRuntime.stop();
    m_cinematicRuntime.shake().clear();
    m_lightningFlashDistances.clear();
}

void GameSession::finishAmbientCinematic()
{
    IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime();

    if (pWorldRuntime == nullptr || !m_cinematicRuntime.active() || m_cinematicRuntime.takesOverView())
    {
        return;
    }

    SessionCinematicWorld world(*pWorldRuntime);
    m_cinematicRuntime.skip(world, true);
    // The skip leaves it ending; this update finishes it (actors released, its done event run).
    m_cinematicRuntime.update(0.0f, world);
}

bool GameSession::updateCinematics(const GameplayInputFrame &input, float deltaSeconds)
{
    IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime();

    if (pWorldRuntime == nullptr)
    {
        stopCinematics();
        return false;
    }

    SessionCinematicWorld world(*pWorldRuntime);
    bool skipped = false;

    if (EventRuntimeState *pEvents = pWorldRuntime->eventRuntimeState())
    {
        for (const EventRuntimeState::CameraShakeRequest &request : pEvents->cameraShakeRequests)
        {
            float intensity = request.intensity;

            if (request.positional)
            {
                // MM9's EarthQuake: full within the inner radius, fading to nothing at the outer one.
                const float dx = pWorldRuntime->partyX() - request.x;
                const float dy = pWorldRuntime->partyY() - request.y;
                const float dz = pWorldRuntime->partyFootZ() - request.z;
                const float distance = std::sqrt(dx * dx + dy * dy + dz * dz);
                const float band = request.outerRadius - request.innerRadius;
                const float share = distance <= request.innerRadius ? 1.0f
                    : band > 0.0f ? std::clamp(1.0f - (distance - request.innerRadius) / band, 0.0f, 1.0f) : 0.0f;
                intensity *= share;
            }

            m_cinematicRuntime.shake().start(intensity, request.seconds);
        }

        pEvents->cameraShakeRequests.clear();

        // Lightning strikes: the view that draws next flashes its weather and queues the thunder by this distance.
        for (const EventRuntimeState::LightningFlashRequest &request : pEvents->lightningFlashRequests)
        {
            const float dx = pWorldRuntime->partyX() - request.x;
            const float dy = pWorldRuntime->partyY() - request.y;
            const float dz = pWorldRuntime->partyFootZ() - request.z;

            if (m_lightningFlashDistances.size() >= MaxPendingLightningFlashes)
            {
                m_lightningFlashDistances.erase(m_lightningFlashDistances.begin());
            }

            m_lightningFlashDistances.push_back(std::sqrt(dx * dx + dy * dy + dz * dz));
            ++m_lightningFlashCount;
        }

        pEvents->lightningFlashRequests.clear();

        if (pEvents->pendingCinematicSkip)
        {
            pEvents->pendingCinematicSkip = false;
            skipped = m_cinematicRuntime.skip(world, true);
        }

        if (pEvents->pendingCinematic)
        {
            const EventRuntimeState::PendingCinematic request = std::move(*pEvents->pendingCinematic);
            pEvents->pendingCinematic.reset();
            playCinematic(request.id, request.doneEventId);
        }
    }

    m_cinematicRuntime.shake().update(deltaSeconds);

    if (!m_cinematicRuntime.active())
    {
        return false;
    }

    // Overheard talk plays on while the party moves: no lock, no skip keys.
    if (!m_cinematicRuntime.takesOverView())
    {
        m_cinematicRuntime.update(deltaSeconds / m_gameSpeed, world);
        return false;
    }

    const bool escapeHeld = input.isScancodeHeld(SDL_SCANCODE_ESCAPE);

    if (!skipped && m_cinematicRuntime.skippable()
        && (newlyPressed(input, SDL_SCANCODE_ESCAPE) || newlyPressed(input, SDL_SCANCODE_SPACE)
            || newlyPressed(input, SDL_SCANCODE_RETURN) || newlyPressed(input, SDL_SCANCODE_KP_ENTER)))
    {
        std::cout << "Cinematic: " << m_cinematicRuntime.activeId() << " skipped at "
                  << m_cinematicRuntime.elapsedSeconds() << " s\n";
        skipped = m_cinematicRuntime.skip(world);
    }

    // A skip's events ran this frame: the cinematic finishes (its done event) next frame, after a map move they asked
    // for has happened (a map change ends it without the done event; an event's start clears a pending move).
    if (!skipped)
    {
        m_cinematicRuntime.update(deltaSeconds, world);
    }

    // The Escape that skipped (or was held through the end) must not open the menu once play resumes.
    if (escapeHeld)
    {
        m_overlayInteractionState.menuToggleLatch = true;
    }

    m_cinematicInputFrame = {};
    m_cinematicInputFrame.screenWidth = input.screenWidth;
    m_cinematicInputFrame.screenHeight = input.screenHeight;
    m_cinematicInputFrame.pointerX = input.pointerX;
    m_cinematicInputFrame.pointerY = input.pointerY;
    m_cinematicInputFrame.cameraDeltaSeconds = 0.0f;
    return true;
}

void GameSession::renderCinematicOverlay(int width, int height)
{
    GameplayUiRuntime &ui = m_gameplayUiRuntime;

    if (!ui.hasHudRenderResources() || width <= 0 || height <= 0)
    {
        return;
    }

    ui.prepareHudView(width, height);
    const std::optional<GameplayHudTextureHandle> black = ui.ensureSolidHudTextureLoaded("__cinematic_black",
        0xff000000u);

    if (!black)
    {
        return;
    }

    // Letterbox: at full, bars top and bottom leave MM9's 2:1 picture (its 800 x 400 view on 800 x 600: a sixth of a
    // 4:3 screen each, 5.6 % of a 16:9 one; none on a screen already wider than 2:1).
    const float fullBar = std::max(0.0f, (float(height) - float(width) * 0.5f) * 0.5f);
    const float bar = std::round(fullBar * m_cinematicRuntime.letterboxAmount());

    if (bar > 0.0f)
    {
        ui.submitHudTexturedQuad(black->textureHandle, 0.0f, 0.0f, float(width), bar);
        ui.submitHudTexturedQuad(black->textureHandle, 0.0f, float(height) - bar, float(width), bar);
    }

    const std::string &subtitle = m_cinematicRuntime.subtitle();

    if (!subtitle.empty())
    {
        const float scale = std::max(0.75f, float(height) / 1080.0f);
        const char *pFont = GameplayUiSkin::CombatFontName;
        const float lineHeight = float(m_gameplayScreenRuntime.hudFontHeight(pFont)) * scale * 1.1f;
        const std::vector<std::string> lines =
            m_gameplayScreenRuntime.wrapHudTextToWidth(pFont, subtitle, float(width) * 0.8f / scale);
        float y = float(height) - std::max(bar, float(height) * 0.06f) + float(height) * 0.015f;

        if (bar < lineHeight * float(lines.size()))
        {
            y = float(height) - float(height) * 0.06f - lineHeight * float(lines.size());
        }

        for (const std::string &line : lines)
        {
            const float lineWidth = m_gameplayScreenRuntime.measureHudTextWidth(pFont, line) * scale;
            m_gameplayScreenRuntime.renderHudTextLine(pFont, 0xffe8f0f4u, line,
                std::round((float(width) - lineWidth) * 0.5f), std::round(y), scale);
            y += lineHeight;
        }
    }

    const float fade = m_cinematicRuntime.fadeAmount();

    if (fade > 0.0f)
    {
        const uint32_t alpha = uint32_t(std::lround(std::clamp(fade, 0.0f, 1.0f) * 255.0f));
        const std::array<uint8_t, 3> rgb = m_cinematicRuntime.fadeColorRgb();
        const uint32_t colorAbgr = (alpha << 24) | (uint32_t(rgb[2]) << 16) | (uint32_t(rgb[1]) << 8) | rgb[0];
        char name[48] = {};
        std::snprintf(name, sizeof(name), "__cinematic_fade_%08x", colorAbgr);

        if (const std::optional<GameplayHudTextureHandle> veil = ui.ensureSolidHudTextureLoaded(name, colorAbgr))
        {
            ui.submitHudTexturedQuad(veil->textureHandle, 0.0f, 0.0f, float(width), float(height));
        }
    }
}

void GameSession::updateMm9QuestMarkerCache()
{
    if (m_pDataRepository == nullptr
        || !m_pDataRepository->isBound()
        || m_pActiveWorldRuntime == nullptr
        || data().mm9QuestInteractionTable().interactions().empty())
    {
        if (m_mm9QuestMarkerCache.active())
        {
            m_mm9QuestMarkerCache.clear();
        }
        return;
    }

    Party *pParty = m_pActiveWorldRuntime->party();
    if (pParty == nullptr)
    {
        m_mm9QuestMarkerCache.clear();
        return;
    }

    std::string mapId = std::filesystem::path(m_currentMapFileName).stem().string();
    std::transform(
        mapId.begin(),
        mapId.end(),
        mapId.begin(),
        [](unsigned char character)
        {
            return static_cast<char>(std::tolower(character));
        });
    std::vector<Mm9LoadedQuestMarkerActor> actors;
    uint64_t actorEligibilitySignature = 1469598103934665603ULL;
    const auto addSignatureValue = [&actorEligibilitySignature](uint64_t value)
    {
        actorEligibilitySignature ^= value;
        actorEligibilitySignature *= 1099511628211ULL;
    };
    for (size_t actorIndex = 0; actorIndex < m_pActiveWorldRuntime->mapActorCount(); ++actorIndex)
    {
        GameplayRuntimeActorState state = {};
        if (!m_pActiveWorldRuntime->actorRuntimeState(actorIndex, state) || state.mm9RudeId <= 0)
        {
            continue;
        }
        const bool interactable = !state.isDead && !state.isInvisible && !state.hostileToParty;
        actors.push_back({
            static_cast<uint32_t>(actorIndex),
            {
                mapId,
                state.mm9SourceObjectIndex,
                static_cast<uint32_t>(state.mm9RudeId),
                interactable,
            },
        });
        addSignatureValue(actorIndex);
        addSignatureValue(state.mm9SourceObjectIndex);
        addSignatureValue(static_cast<uint32_t>(state.mm9RudeId));
        addSignatureValue(interactable ? 1 : 0);
    }

    // Trainer markers follow what the members could learn: class, race, the base stats some masteries ask for, and
    // every skill's level and mastery. Characters change these in many places, so the update compares a signature
    // (order-independent over the skill map) instead of a revision.
    const Mm9TrainerMarkerTables trainerTables = {
        &data().mm9SkillTrainerTable(),
        &data().classSkillTable(),
        &data().npcDialogTable(),
    };
    if (!actors.empty() && !data().mm9SkillTrainerTable().entries().empty())
    {
        const std::hash<std::string> hashString;
        for (const Character &member : pParty->members())
        {
            addSignatureValue(hashString(member.className));
            addSignatureValue(member.raceId);
            addSignatureValue(member.intellect);
            addSignatureValue(member.personality);
            addSignatureValue(member.endurance);
            uint64_t skillsSignature = 0;
            for (const auto &[skillName, skill] : member.skills)
            {
                skillsSignature += (hashString(skillName) * 1099511628211ULL)
                    ^ (static_cast<uint64_t>(skill.level) << 8)
                    ^ static_cast<uint64_t>(skill.mastery);
            }
            addSignatureValue(skillsSignature);
        }
    }

    const Mm9QuestEligibilityStamp stamp = {
        pParty->dialogueEligibilityRevision(),
        m_mm9QuestMarkerMapRevision ^ actorEligibilitySignature,
    };
    if (!m_mm9QuestMarkerCache.active())
    {
        m_mm9QuestMarkerCache.loadLocation(
            true,
            actors,
            stamp,
            *pParty,
            data().journalQuestTable(),
            data().mm9RudeDialogueTable(),
            data().mm9QuestInteractionTable(),
            &trainerTables);
        return;
    }
    m_mm9QuestMarkerCache.update(
        actors,
        stamp,
        *pParty,
        data().journalQuestTable(),
        data().mm9RudeDialogueTable(),
        data().mm9QuestInteractionTable(),
        &trainerTables);
}

void GameSession::updateQuestHandInMarkerCache()
{
    Party *pParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;
    const std::optional<ScriptedEventProgram> *pGlobalProgram =
        m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->globalEventProgram() : nullptr;
    const EventRuntimeState *pEventRuntimeState =
        m_pActiveWorldRuntime != nullptr ? std::as_const(*m_pActiveWorldRuntime).eventRuntimeState() : nullptr;

    if (m_pDataRepository == nullptr
        || !m_pDataRepository->isBound()
        || pParty == nullptr
        || pGlobalProgram == nullptr
        || !*pGlobalProgram
        || pEventRuntimeState == nullptr
        || !m_gameplayScreenRuntime.settingsSnapshot().questMarkers)
    {
        if (m_questHandInMarkerCache.active())
        {
            m_questHandInMarkerCache.clear();
        }
        return;
    }

    if (m_questMarkerHouseDoorsMapRevision != m_mm9QuestMarkerMapRevision)
    {
        m_questMarkerHouseDoors = m_pActiveWorldRuntime->houseDoors();
        m_questMarkerHouseDoorsMapRevision = m_mm9QuestMarkerMapRevision;
    }

    // The placed NPCs the party can talk to; who they are and whether they can talk is part of the stamp.
    std::vector<QuestMarkerNpcActor> actors;
    uint64_t stamp = 1469598103934665603ULL;
    const auto addStampValue = [&stamp](uint64_t value)
    {
        stamp ^= value;
        stamp *= 1099511628211ULL;
    };
    addStampValue(pParty->dialogueEligibilityRevision());
    addStampValue(m_mm9QuestMarkerMapRevision);

    // Placed NPCs are the map's own actors (MapDeltaData::actors, which the runtime's first actors are); only they
    // get the full actor state.
    const MapDeltaData *pMapDeltaData = std::as_const(*m_pActiveWorldRuntime).mapDeltaData();
    const size_t placedActorCount = pMapDeltaData != nullptr
        ? std::min(pMapDeltaData->actors.size(), m_pActiveWorldRuntime->mapActorCount())
        : 0;

    for (size_t actorIndex = 0; actorIndex < placedActorCount; ++actorIndex)
    {
        GameplayRuntimeActorState state = {};

        if (pMapDeltaData->actors[actorIndex].npcId <= 0
            || !m_pActiveWorldRuntime->actorRuntimeState(actorIndex, state)
            || state.npcId <= 0)
        {
            continue;
        }

        const bool interactable = !state.isDead && !state.isInvisible && !state.hostileToParty;
        addStampValue(actorIndex);
        addStampValue(interactable ? uint64_t(state.npcId) : 0);

        if (interactable)
        {
            actors.push_back({static_cast<uint32_t>(actorIndex), static_cast<uint32_t>(state.npcId)});
        }
    }

    const QuestHandInMarkerSources sources = {
        .pParty = pParty,
        .pJournalQuestTable = &data().journalQuestTable(),
        .pNpcDialogTable = &data().npcDialogTable(),
        .pHouseTable = &data().houseTable(),
        .pEventRuntimeState = pEventRuntimeState,
        .pGlobalProgram = pGlobalProgram,
        .pSceneEventContext = m_pActiveWorldRuntime->sceneEventContext(),
    };
    m_questHandInMarkerCache.update(stamp, m_questMarkerHouseDoors, actors, sources);
}

std::shared_ptr<const QuestJournal> GameSession::buildQuestJournal()
{
    Party *pParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;

    if (m_pDataRepository == nullptr || !m_pDataRepository->isBound() || pParty == nullptr)
    {
        return nullptr;
    }

    const QuestHandInMarkerSources sources = {
        .pParty = pParty,
        .pJournalQuestTable = &data().journalQuestTable(),
        .pNpcDialogTable = &data().npcDialogTable(),
        .pHouseTable = &data().houseTable(),
        .pEventRuntimeState = std::as_const(*m_pActiveWorldRuntime).eventRuntimeState(),
        .pGlobalProgram = m_pActiveWorldRuntime->globalEventProgram(),
        .pSceneEventContext = m_pActiveWorldRuntime->sceneEventContext(),
    };
    const bool eventsLoaded =
        sources.pEventRuntimeState != nullptr && sources.pGlobalProgram != nullptr && *sources.pGlobalProgram;
    const JournalQuestTable &quests = data().journalQuestTable();
    const Mm9RudeDialogueTable &rudeDialogue = data().mm9RudeDialogueTable();
    const Mm9QuestInteractionTable &interactions = data().mm9QuestInteractionTable();
    const auto handInReady = [&](const QuestPerson &person, uint32_t qbitId)
    {
        const JournalQuestEntry *pEntry = quests.find(qbitId);

        if (pEntry != nullptr && !pEntry->links.needs.empty())
        {
            return questNeedsHold(pEntry->links.needs, *pParty);
        }

        return person.npcId != 0
            ? eventsLoaded && m_questHandInMarkerCache.takesNow(person.npcId, qbitId, sources)
            : Mm9QuestMarkerResolver().takesNow(person.name, qbitId, *pParty, rudeDialogue, interactions);
    };
    return std::make_shared<const QuestJournal>(Game::buildQuestJournal(quests, *pParty,
        {
            .pDetails = &data().questJournalTable(),
            .pNpcDialogTable = &data().npcDialogTable(),
            .pGlobalProgram = eventsLoaded ? &**sources.pGlobalProgram : nullptr,
            .pMm9RudeDialogueTable = &rudeDialogue,
            .pMm9QuestInteractionTable = &interactions,
            .handInReady = handInReady,
            .continentOfMap = [this, pParty](const std::string &mapFileName)
            {
                const MapStatsEntry *pMap = data().mapStats().findByFileName(mapFileName);
                const TrainerDirectory *pDirectory =
                    pParty->trainerDirectory() != nullptr ? &pParty->trainerDirectory()->forParty(*pParty) : nullptr;
                const std::optional<uint32_t> continent = pMap != nullptr && pDirectory != nullptr
                    ? pDirectory->cardContinent(pMap->mergedContinentId) : std::nullopt;
                return continent ? pDirectory->continentName(*continent) : std::string();
            },
        }));
}

void GameSession::clearSharedInputFrameResult(bool blockWorldInput)
{
    m_sharedInputFrameResult = {};
    m_sharedInputFrameResult.worldInputBlocked = blockWorldInput;
    m_sharedWorldInteractionBlockedThisFrame = blockWorldInput;
    m_gameplayScreenState.gameplayMouseLookState().clear();
}

void GameSession::consumePendingGameplayAudioRequests()
{
    m_gameplayScreenRuntime.consumePendingEventRuntimeAudioRequests();
}

void GameSession::renderGameplayUi(int width, int height)
{
    const bool collectPerformanceDiagnostics = m_framePerformanceDiagnosticsEnabled;
    const uint64_t totalBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    const auto recordDiagnostics =
        [&](uint64_t &field, uint64_t beginTickCount)
        {
            if (collectPerformanceDiagnostics)
            {
                field += SDL_GetTicksNS() - beginTickCount;
            }
        };
    const auto finishDiagnostics =
        [&]()
        {
            if (!collectPerformanceDiagnostics)
            {
                return;
            }

            m_lastGameplayUiFramePerformanceDiagnostics.totalNanoseconds =
                SDL_GetTicksNS() - totalBeginTickCount;
            m_lastGameplayUiFramePerformanceDiagnostics.overlays =
                m_gameplayUiRuntime.lastOverlayFramePerformanceDiagnostics();
        };

    IGameplayWorldRuntime *pWorldRuntime = activeWorldRuntime();

    if (pWorldRuntime == nullptr)
    {
        finishDiagnostics();
        return;
    }

    // A cinematic hides the gameplay HUD: its bars, fade and subtitle only.
    if (m_cinematicRuntime.takesOverView())
    {
        renderCinematicOverlay(width, height);
        finishDiagnostics();
        return;
    }

    const uint64_t uiRenderStateBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    const GameplayWorldUiRenderState uiRenderState = pWorldRuntime->gameplayUiRenderState(width, height);
    recordDiagnostics(
        m_lastGameplayUiFramePerformanceDiagnostics.worldUiRenderStateNanoseconds,
        uiRenderStateBeginTickCount);

    if (!uiRenderState.renderGameplayHud)
    {
        finishDiagnostics();
        return;
    }

    const GameplayScreenState::GameplayMouseLookState &gameplayMouseLookState =
        m_gameplayScreenState.gameplayMouseLookState();
    const GameplayScreenState::PendingSpellTargetState &pendingSpellCast =
        m_gameplayScreenState.pendingSpellTarget();

    const uint64_t standardUiBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    GameplayScreenController::renderStandardUi(
        m_gameplayScreenRuntime,
        width,
        height,
        GameplayStandardUiRenderConfig{
            .canRenderHudOverlays = uiRenderState.canRenderHudOverlays,
            .renderGameplayHud = uiRenderState.renderGameplayHud,
            .renderGameplayMouseLookOverlay =
                gameplayMouseLookState.mouseLookActive
                    && !gameplayMouseLookState.cursorModeActive
                    && !pendingSpellCast.active,
            .renderActorInspectOverlay = uiRenderState.renderActorInspectOverlay,
            .renderDebugFallbacks = uiRenderState.renderDebugFallbacks,
        });
    recordDiagnostics(
        m_lastGameplayUiFramePerformanceDiagnostics.standardUiNanoseconds,
        standardUiBeginTickCount);

    const GameplayInputFrame *pInputFrame = currentGameplayInputFrame();

    if (pInputFrame == nullptr)
    {
        finishDiagnostics();
        return;
    }

    const uint64_t pendingSpellOverlayBeginTickCount = collectPerformanceDiagnostics ? SDL_GetTicksNS() : 0;
    if (pendingSpellCast.active)
    {
        GameplaySpellTargetingOverlayRenderer::renderPendingSpellTargetingOverlay(
            m_gameplayScreenRuntime,
            m_gameplaySpellService,
            pendingSpellCast,
            width,
            height,
            pInputFrame->pointerX,
            pInputFrame->pointerY);
    }
    recordDiagnostics(
        m_lastGameplayUiFramePerformanceDiagnostics.pendingSpellOverlayNanoseconds,
        pendingSpellOverlayBeginTickCount);

    // Overheard talk's subtitles over the HUD.
    if (m_cinematicRuntime.active() && !m_cinematicRuntime.subtitle().empty())
    {
        renderCinematicOverlay(width, height);
    }

    finishDiagnostics();
}

const GameplaySharedInputFrameResult &GameSession::sharedInputFrameResult() const
{
    return m_sharedInputFrameResult;
}

bool GameSession::sharedWorldInteractionBlockedThisFrame() const
{
    return m_sharedWorldInteractionBlockedThisFrame;
}

bool GameSession::autoWalkActive() const
{
    return m_autoWalkActive;
}

void GameSession::requestRelativeMouseMotionReset()
{
    m_relativeMouseMotionResetRequested = true;
}

bool GameSession::consumeRelativeMouseMotionResetRequest()
{
    const bool requested = m_relativeMouseMotionResetRequested;
    m_relativeMouseMotionResetRequested = false;
    return requested;
}

const std::optional<OutdoorPartyRuntime::Snapshot> &GameSession::outdoorPartyState() const
{
    return m_outdoorPartyState;
}

void GameSession::setOutdoorPartyState(const OutdoorPartyRuntime::Snapshot &snapshot)
{
    m_outdoorPartyState = snapshot;
}

void GameSession::setOutdoorPartyState(OutdoorPartyRuntime::Snapshot &&snapshot)
{
    m_outdoorPartyState = std::move(snapshot);
}

const std::optional<OutdoorWorldRuntime::Snapshot> &GameSession::currentOutdoorWorldState() const
{
    return m_currentOutdoorWorldState;
}

void GameSession::setCurrentOutdoorWorldState(const OutdoorWorldRuntime::Snapshot &snapshot)
{
    m_currentOutdoorWorldState = snapshot;
    m_currentOutdoorWorldState->gameMinutes = m_gameMinutes;
    if (m_currentOutdoorWorldState->eventRuntimeState)
    {
        mergeNamedGlobalVarsFromRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
    }
}

void GameSession::setCurrentOutdoorWorldState(OutdoorWorldRuntime::Snapshot &&snapshot)
{
    m_currentOutdoorWorldState = std::move(snapshot);
    m_currentOutdoorWorldState->gameMinutes = m_gameMinutes;
    if (m_currentOutdoorWorldState->eventRuntimeState)
    {
        mergeNamedGlobalVarsFromRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
    }
}

const std::unordered_map<std::string, OutdoorWorldRuntime::Snapshot> &GameSession::outdoorWorldStates() const
{
    return m_outdoorWorldStates;
}

std::unordered_map<std::string, OutdoorWorldRuntime::Snapshot> &GameSession::outdoorWorldStates()
{
    return m_outdoorWorldStates;
}

std::string GameSession::mapStateKey(const std::string &mapFileName) const
{
    const MapStatsEntry *pMap = data().mapStats().findByFileName(mapFileName);
    return pMap != nullptr && !pMap->canonicalId.empty() ? pMap->canonicalId : mapFileName;
}

std::string GameSession::mapStateKey(const std::string &mapFileName, const std::string &instanceId) const
{
    const std::string key = mapStateKey(mapFileName);
    return instanceId.empty() ? key : key + MapInstanceKeySeparator + instanceId;
}

std::string GameSession::currentMapStateKey(const std::string &mapFileName) const
{
    return mapStateKey(mapFileName, m_mapInstanceId);
}

void GameSession::migrateDimensionRunsToInstances()
{
    const std::string kept =
        m_pMawRules ? m_pMawRules->state().keepOneRift(toLowerCopy(m_currentMapFileName)) : std::string();

    if (kept.empty())
    {
        return;
    }

    // The kept run's map state is the rift's from now on.
    const auto moveState = [this, &kept](auto &states)
    {
        auto node = states.extract(mapStateKey(kept));

        if (!node.empty())
        {
            node.key() = mapStateKey(kept, MawRiftInstanceId);
            states.erase(node.key());
            states.insert(std::move(node));
        }
    };
    moveState(m_outdoorWorldStates);
    moveState(m_indoorSceneStates);

    if (kept == toLowerCopy(m_currentMapFileName))
    {
        setMapInstanceId(MawRiftInstanceId);
    }

    const uint32_t portalItemId = m_pMawRules->dimensionData().portalItemId();

    if (m_partyState && portalItemId != 0 && data().itemTable().get(portalItemId) != nullptr
        && m_partyState->inventoryItemCount(portalItemId) <= 0)
    {
        m_partyState->tryGrantInventoryItem(
            ItemGenerator::makeInventoryItem(portalItemId, data().itemTable(), ItemGenerationMode::Generic));
    }
}

void GameSession::discardEndedMapInstances()
{
    std::unordered_set<std::string> liveKeys;
    const GameRules *pRules = rulesetGameRules();

    // Standard rules keep no instances.
    for (const auto &[mapFileName, instanceId] :
         pRules != nullptr ? pRules->monsters.liveMapInstances() : std::vector<std::pair<std::string, std::string>>{})
    {
        liveKeys.insert(mapStateKey(mapFileName, instanceId));
    }

    const auto discard = [&liveKeys](auto &states)
    {
        std::erase_if(states, [&liveKeys](const auto &entry)
        {
            return entry.first.find(MapInstanceKeySeparator) != std::string::npos && !liveKeys.contains(entry.first);
        });
    };
    discard(m_outdoorWorldStates);
    discard(m_indoorSceneStates);
}

const std::optional<IndoorSceneRuntime::Snapshot> &GameSession::currentIndoorSceneState() const
{
    return m_currentIndoorSceneState;
}

void GameSession::setCurrentIndoorSceneState(const IndoorSceneRuntime::Snapshot &snapshot)
{
    m_currentIndoorSceneState = snapshot;
    m_currentIndoorSceneState->worldRuntime.gameMinutes = m_gameMinutes;
    if (m_currentIndoorSceneState->eventRuntimeState)
    {
        mergeNamedGlobalVarsFromRuntime(*m_currentIndoorSceneState->eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*m_currentIndoorSceneState->eventRuntimeState);
    }
}

void GameSession::setCurrentIndoorSceneState(IndoorSceneRuntime::Snapshot &&snapshot)
{
    m_currentIndoorSceneState = std::move(snapshot);
    m_currentIndoorSceneState->worldRuntime.gameMinutes = m_gameMinutes;
    if (m_currentIndoorSceneState->eventRuntimeState)
    {
        mergeNamedGlobalVarsFromRuntime(*m_currentIndoorSceneState->eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*m_currentIndoorSceneState->eventRuntimeState);
    }
}

const std::unordered_map<std::string, IndoorSceneRuntime::Snapshot> &GameSession::indoorSceneStates() const
{
    return m_indoorSceneStates;
}

std::unordered_map<std::string, IndoorSceneRuntime::Snapshot> &GameSession::indoorSceneStates()
{
    return m_indoorSceneStates;
}

const std::unordered_map<std::string, int32_t> &GameSession::namedGlobalVars() const
{
    return m_namedGlobalVars;
}

int32_t GameSession::namedGlobalVar(const std::string &name, int32_t defaultValue) const
{
    const std::unordered_map<std::string, int32_t>::const_iterator it = m_namedGlobalVars.find(name);
    return it != m_namedGlobalVars.end() ? it->second : defaultValue;
}

void GameSession::setNamedGlobalVar(const std::string &name, int32_t value)
{
    if (name.empty())
    {
        return;
    }

    m_namedGlobalVars[name] = value;
}

void GameSession::clearNamedGlobalVar(const std::string &name)
{
    m_namedGlobalVars.erase(name);
}

void GameSession::mergeNamedGlobalVarsFromRuntime(const EventRuntimeState &runtimeState)
{
    for (const auto &[name, value] : runtimeState.namedGlobalVars)
    {
        if (!name.empty())
        {
            m_namedGlobalVars[name] = value;
        }
    }
}

void GameSession::applyNamedGlobalVarsToRuntime(EventRuntimeState &runtimeState) const
{
    for (const auto &[name, value] : m_namedGlobalVars)
    {
        runtimeState.namedGlobalVars[name] = value;
        if ((value == 1 || value == 2) && name.starts_with("mod_ending:"))
        {
            runtimeState.checkModEndings = true;
        }
    }
}

void GameSession::setCameraAngles(float yawRadians, float pitchRadians)
{
    m_cameraYawRadians = yawRadians;
    m_cameraPitchRadians = pitchRadians;
    m_cameraAnglesValid = true;
}

float GameSession::cameraYawRadians() const
{
    return m_cameraYawRadians;
}

float GameSession::cameraPitchRadians() const
{
    return m_cameraPitchRadians;
}

bool GameSession::cameraAnglesValid() const
{
    return m_cameraAnglesValid;
}

const std::optional<std::filesystem::path> &GameSession::currentSavePath() const
{
    return m_currentSavePath;
}

void GameSession::setCurrentSavePath(const std::filesystem::path &path)
{
    m_currentSavePath = path;
}

void GameSession::clearCurrentSavePath()
{
    m_currentSavePath.reset();
}

const std::optional<EventRuntimeState::PendingMapMove> &GameSession::pendingMapMove() const
{
    return m_pendingMapMove;
}

void GameSession::setPendingMapMove(const EventRuntimeState::PendingMapMove &pendingMapMove)
{
    m_pendingMapMove = pendingMapMove;
}

void GameSession::setPendingMapMove(EventRuntimeState::PendingMapMove &&pendingMapMove)
{
    m_pendingMapMove = std::move(pendingMapMove);
}

std::optional<EventRuntimeState::PendingMapMove> GameSession::consumePendingMapMove()
{
    std::optional<EventRuntimeState::PendingMapMove> pendingMapMove = std::move(m_pendingMapMove);
    m_pendingMapMove.reset();
    return pendingMapMove;
}

void GameSession::clearPendingMapMove()
{
    m_pendingMapMove.reset();
}

void GameSession::setSaveGameToPathCallback(SaveGameToPathCallback callback)
{
    m_saveGameToPathCallback = std::move(callback);
}

bool GameSession::canSaveGameToPath() const
{
    return static_cast<bool>(m_saveGameToPathCallback);
}

bool GameSession::saveGameToPath(
    const std::filesystem::path &path,
    const std::string &saveName,
    const std::vector<uint8_t> &previewBmp,
    std::string &error) const
{
    return m_saveGameToPathCallback && m_saveGameToPathCallback(path, saveName, previewBmp, error);
}

void GameSession::setSettingsChangedCallback(SettingsChangedCallback callback)
{
    m_settingsChangedCallback = std::move(callback);
}

void GameSession::notifySettingsChanged(const GameSettings &settings) const
{
    if (m_settingsChangedCallback)
    {
        m_settingsChangedCallback(settings);
    }
}

void GameSession::requestOpenNewGameScreen()
{
    m_gameplayScreenState.requestOpenNewGameScreen();
}

void GameSession::requestOpenLoadGameScreen()
{
    m_gameplayScreenState.requestOpenLoadGameScreen();
}

bool GameSession::consumePendingOpenNewGameScreenRequest()
{
    return m_gameplayScreenState.consumePendingOpenNewGameScreenRequest();
}

bool GameSession::consumePendingOpenLoadGameScreenRequest()
{
    return m_gameplayScreenState.consumePendingOpenLoadGameScreenRequest();
}

void GameSession::captureOutdoorRuntimeState(
    const std::string &mapFileName,
    const Party &party,
    const OutdoorPartyRuntime::Snapshot &partySnapshot,
    const OutdoorWorldRuntime::Snapshot &worldSnapshot,
    float yawRadians,
    float pitchRadians)
{
    m_currentSceneKind = SceneKind::Outdoor;
    m_currentMapFileName = mapFileName;
    m_partyState = party;
    m_partyState->setWatchingCinematic(false);
    bindPartyStateCampaign();
    m_partyState->setStatistics(&m_playthroughStatistics);
    m_outdoorPartyState = partySnapshot;
    m_gameMinutes = std::max(0.0f, worldSnapshot.gameMinutes);

    OutdoorWorldRuntime::Snapshot normalizedWorldSnapshot = worldSnapshot;
    normalizedWorldSnapshot.gameMinutes = m_gameMinutes;
    normalizedWorldSnapshot.mapLayoutIdentity = m_currentMapLayoutIdentity;
    normalizedWorldSnapshot.modRevision = m_currentModRevision;
    normalizedWorldSnapshot.modPlacements = m_currentModPlacements;
    normalizedWorldSnapshot.modBaseIdentity = m_currentModBaseIdentity;
    normalizedWorldSnapshot.modBaseEntities = m_currentModBaseEntities;
    normalizedWorldSnapshot.modBindings = m_currentModBindings;
    normalizedWorldSnapshot.modFirstChest = m_currentModFirstChest;
    normalizedWorldSnapshot.modSetChanged = false;
    normalizedWorldSnapshot.doomfall = m_mapDoomfall;
    if (normalizedWorldSnapshot.eventRuntimeState)
    {
        // A kept state names no party: the list is the running map's (EventRuntimeState::coopParties).
        normalizedWorldSnapshot.eventRuntimeState->coopParties.clear();
        normalizedWorldSnapshot.eventRuntimeState->coopNotices.clear();
        mergeNamedGlobalVarsFromRuntime(*normalizedWorldSnapshot.eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*normalizedWorldSnapshot.eventRuntimeState);
    }
    m_currentOutdoorWorldState = normalizedWorldSnapshot;
    m_outdoorWorldStates[currentMapStateKey(mapFileName)] = normalizedWorldSnapshot;
    setCameraAngles(yawRadians, pitchRadians);
}

void GameSession::captureIndoorRuntimeState(
    const std::string &mapFileName,
    const Party &party,
    const IndoorSceneRuntime::Snapshot &snapshot)
{
    m_currentSceneKind = SceneKind::Indoor;
    m_currentMapFileName = mapFileName;
    m_partyState = party;
    m_partyState->setWatchingCinematic(false);
    bindPartyStateCampaign();
    m_partyState->setStatistics(&m_playthroughStatistics);
    m_gameMinutes = std::max(0.0f, snapshot.worldRuntime.gameMinutes);

    IndoorSceneRuntime::Snapshot normalizedSnapshot = snapshot;
    normalizedSnapshot.worldRuntime.gameMinutes = m_gameMinutes;
    normalizedSnapshot.mapLayoutIdentity = m_currentMapLayoutIdentity;
    normalizedSnapshot.modRevision = m_currentModRevision;
    normalizedSnapshot.modPlacements = m_currentModPlacements;
    normalizedSnapshot.modBaseIdentity = m_currentModBaseIdentity;
    normalizedSnapshot.modBaseEntities = m_currentModBaseEntities;
    normalizedSnapshot.modBindings = m_currentModBindings;
    normalizedSnapshot.modFirstChest = m_currentModFirstChest;
    normalizedSnapshot.modSetChanged = false;
    normalizedSnapshot.doomfall = m_mapDoomfall;
    normalizedSnapshot.placedActorCount = m_currentIndoorPlacedActorCount;
    if (normalizedSnapshot.eventRuntimeState)
    {
        normalizedSnapshot.eventRuntimeState->coopParties.clear();
        normalizedSnapshot.eventRuntimeState->coopNotices.clear();
        mergeNamedGlobalVarsFromRuntime(*normalizedSnapshot.eventRuntimeState);
        applyNamedGlobalVarsToRuntime(*normalizedSnapshot.eventRuntimeState);
    }
    m_currentIndoorSceneState = normalizedSnapshot;
    m_indoorSceneStates[currentMapStateKey(mapFileName)] = normalizedSnapshot;
}

void GameSession::setCurrentMapLayoutIdentity(uint64_t identity, uint32_t indoorPlacedActorCount,
    uint64_t modRevision, uint64_t modPlacements)
{
    m_currentModRevision = modRevision;
    m_currentModPlacements = modPlacements;
    m_currentModBaseIdentity = 0;
    m_currentModBaseEntities = 0;
    m_currentModBindings = 0;
    m_currentModFirstChest = 0;
    m_currentMapLayoutIdentity = identity;
    m_currentIndoorPlacedActorCount = indoorPlacedActorCount;
}

void GameSession::setCurrentMapModAdditions(uint64_t baseIdentity, uint32_t baseEntities, uint64_t bindings,
    uint32_t firstChest)
{
    m_currentModBaseIdentity = baseIdentity;
    m_currentModBaseEntities = baseEntities;
    m_currentModBindings = bindings;
    m_currentModFirstChest = firstChest;
}

const std::vector<DormantContentMod> &GameSession::dormantMods() const
{
    return m_dormantMods;
}

std::pair<size_t, size_t> GameSession::returnDormantItems(const ContentModSaveRecord &current)
{
    size_t returned = 0;
    size_t waiting = 0;

    if (!m_partyState || m_dormantMods.empty())
    {
        return {returned, waiting};
    }

    Party &party = *m_partyState;

    for (DormantContentMod &kept : m_dormantMods)
    {
        const SavedContentModFacts *pFacts = current.findFacts(kept.mod.id);

        if (pFacts == nullptr || party.itemTable() == nullptr)
        {
            continue;
        }

        std::erase_if(kept.items, [&party, &returned, &kept, pFacts](const DormantContentMod::Item &entry)
            {
                const uint32_t itemId = entry.item.objectDescriptionId;
                const ItemDefinition *pItem = party.itemTable()->get(itemId);

                // A newer release gave the number up: the item is no more, whoever has the number now.
                if (pItem == nullptr || (kept.facts.owns("items", itemId) && !pFacts->owns("items", itemId)))
                {
                    std::cerr << "Load: " << kept.mod.id << " no longer has " << entry.itemName
                              << ", kept in this save; it is dropped\n";
                    return true;
                }

                size_t owner = 0;

                for (size_t index = 0; index < party.memberCount(); ++index)
                {
                    const Character &member = *party.member(index);

                    if (entry.ownerId != 0 ? member.statsMemberId == entry.ownerId : member.name == entry.ownerName)
                    {
                        owner = index;
                        break;
                    }
                }

                InventoryItem item = entry.item;
                item.width = pItem->inventoryWidth;
                item.height = pItem->inventoryHeight;
                item.gridX = 0;
                item.gridY = 0;

                if (!party.tryGrantInventoryItemStartingAt(owner, item))
                {
                    return false;
                }

                ++returned;
                return true;
            });
        waiting += kept.items.size();
    }

    // A mod that is on keeps nothing here but what still waits for room.
    std::erase_if(m_dormantMods, [&current](const DormantContentMod &kept)
        {
            return kept.empty()
                && current.findFacts(kept.mod.id) != nullptr;
        });
    return {returned, waiting};
}

void GameSession::discardMapState(const std::string &mapFileName, bool partyInside)
{
    if (!m_mapInstanceId.empty() && toLowerCopy(mapFileName) == toLowerCopy(m_currentMapFileName))
    {
        const std::string instanceKey = currentMapStateKey(mapFileName);
        m_outdoorWorldStates.erase(instanceKey);
        m_indoorSceneStates.erase(instanceKey);
    }
    else
    {
        const std::string key = mapStateKey(mapFileName);
        m_outdoorWorldStates.erase(key);
        m_outdoorWorldStates.erase(mapFileName);
        m_indoorSceneStates.erase(key);
        m_indoorSceneStates.erase(mapFileName);
    }

    if (!partyInside)
    {
        return;
    }

    if (m_currentSceneKind == SceneKind::Outdoor)
    {
        m_currentOutdoorWorldState.reset();
        m_outdoorPartyState.reset();
    }
    else
    {
        m_currentIndoorSceneState.reset();
    }

    m_cameraAnglesValid = false;
}

std::optional<GameSaveData> GameSession::buildSaveData() const
{
    if (!m_partyState || m_currentMapFileName.empty())
    {
        return std::nullopt;
    }

    if (m_currentSceneKind == SceneKind::Outdoor && (!m_outdoorPartyState || !m_currentOutdoorWorldState))
    {
        return std::nullopt;
    }

    if (m_currentSceneKind == SceneKind::Indoor && !m_currentIndoorSceneState)
    {
        return std::nullopt;
    }

    GameSaveData saveData = {};
    saveData.currentSceneKind = m_currentSceneKind;
    saveData.mapFileName = m_currentMapFileName;
    saveData.mapInstanceId = m_mapInstanceId;
    saveData.party = m_partyState->snapshot();
    saveData.namedGlobalVars = m_namedGlobalVars;
    saveData.savedGameMinutes = m_gameMinutes;
    saveData.ruleset = m_ruleset;
    saveData.mawState = m_pMawRules ? std::optional<MawGameState>(m_pMawRules->state()) : std::nullopt;
    saveData.randomRootSeed = m_randomRootSeed;
    saveData.playthroughId = m_playthroughStatistics.playthroughId();
    saveData.playthroughTimeline = m_playthroughStatistics.serializedTimeline();
    saveData.playthroughPlayedSeconds = m_playthroughStatistics.timeline().playedSeconds;
    // The content mods the game is played with (docs/NAMED_MODS.md): every save, quick, automatic or a host's
    // snapshot, is built here.
    if (m_pDataRepository != nullptr && m_pDataRepository->isBound())
    {
        saveData.contentMods = m_pDataRepository->contentModSaveRecord(saveData);
    }
    saveData.dormantMods = m_dormantMods;

    if (m_outdoorPartyState && m_currentOutdoorWorldState)
    {
        saveData.hasOutdoorRuntimeState = true;
        saveData.outdoorParty = *m_outdoorPartyState;
        saveData.outdoorWorld = *m_currentOutdoorWorldState;
        saveData.outdoorWorld.gameMinutes = m_gameMinutes;
        if (saveData.outdoorWorld.eventRuntimeState)
        {
            applyNamedGlobalVarsToRuntime(*saveData.outdoorWorld.eventRuntimeState);
        }
    }

    saveData.outdoorWorldStates = m_outdoorWorldStates;
    for (auto &[mapFileName, worldState] : saveData.outdoorWorldStates)
    {
        worldState.gameMinutes = m_gameMinutes;
        if (worldState.eventRuntimeState)
        {
            applyNamedGlobalVarsToRuntime(*worldState.eventRuntimeState);
        }
    }

    if (m_currentIndoorSceneState)
    {
        saveData.hasIndoorSceneState = true;
        saveData.indoorScene = *m_currentIndoorSceneState;
        saveData.indoorScene.worldRuntime.gameMinutes = m_gameMinutes;
        if (saveData.indoorScene.eventRuntimeState)
        {
            applyNamedGlobalVarsToRuntime(*saveData.indoorScene.eventRuntimeState);
        }
    }

    saveData.indoorSceneStates = m_indoorSceneStates;
    for (auto &[mapFileName, sceneState] : saveData.indoorSceneStates)
    {
        sceneState.worldRuntime.gameMinutes = m_gameMinutes;
        if (sceneState.eventRuntimeState)
        {
            applyNamedGlobalVarsToRuntime(*sceneState.eventRuntimeState);
        }
    }

    saveData.cameraYawRadians = m_cameraYawRadians;
    saveData.cameraPitchRadians = m_cameraPitchRadians;
    saveData.cameraAnglesValid = m_cameraAnglesValid;

    const GameplayUiController::HeldInventoryItemState &heldItem = m_gameplayUiController.heldInventoryItem();
    saveData.heldInventoryItemActive = heldItem.active;
    if (heldItem.active)
    {
        saveData.heldInventoryItem = heldItem.item;
        saveData.heldInventoryItemGrabCellOffsetX = heldItem.grabCellOffsetX;
        saveData.heldInventoryItemGrabCellOffsetY = heldItem.grabCellOffsetY;
        saveData.heldInventoryItemGrabOffsetX = heldItem.grabOffsetX;
        saveData.heldInventoryItemGrabOffsetY = heldItem.grabOffsetY;
    }

    return saveData;
}

void GameSession::restoreFromSaveData(const GameSaveData &saveData)
{
    m_turnBasedCombatRuntime.reset();
    m_currentSceneKind = saveData.currentSceneKind;
    m_currentMapFileName = saveData.mapFileName;
    m_mapInstanceId = saveData.mapInstanceId;
    m_dormantMods = saveData.dormantMods;
    m_gameMinutes = std::max(0.0f, saveData.savedGameMinutes);
    // The ruleset and its state come before the party: restoring the party works out the members' maximum hit and
    // spell points under them and clamps the saved ones to those (under Standard's they would lose what MAW adds).
    m_partyState.reset();
    setRuleset(saveData.ruleset);

    if (m_pMawRules && saveData.mawState)
    {
        m_pMawRules->setState(*saveData.mawState);
    }

    m_partyState = buildConfiguredParty(saveData.party, data(), rulesetGameRules());
    bindPartyStateCampaign();
    restoreHeldInventoryItemFromSaveData(saveData);

    if (m_partyState)
    {
        m_partyState->setStatistics(&m_playthroughStatistics);
        m_partyState->setSoloRun(m_ruleset.options.soloRun);
        m_partyState->setDoomfall(m_ruleset.options.doomfall);
        migrateBlazenRescueRosterUnlock(*m_partyState);

        if (saveData.currentSceneKind == SceneKind::Outdoor && saveData.hasOutdoorRuntimeState)
        {
            migrateSavedRuntimeFollowersToParty(*m_partyState, saveData.outdoorWorld.eventRuntimeState);
        }
        else if (saveData.currentSceneKind == SceneKind::Indoor && saveData.hasIndoorSceneState)
        {
            migrateSavedRuntimeFollowersToParty(*m_partyState, saveData.indoorScene.eventRuntimeState);
        }
    }

    // A save from when the ruleset had more bags: their items move into the bags there are now; what fits nowhere
    // falls at the party's feet once the world runs (GameplayScreenController).
    if (m_partyState && saveData.sourceSaveVersion < SaveVersionFourMawBags)
    {
        InventoryBags::fitIntoBagCount(*m_partyState, m_partyState->rules().items.bagCount(*m_partyState));
    }

    // A save from before the party's pouches (or before the quest pouch): its potions, reagents, Workbench materials
    // and quest items move out of the members' bags into them.
    if (m_partyState && saveData.sourceSaveVersion < SaveVersionMawQuestPouch)
    {
        m_partyState->gatherPouchItems();
    }

    // A save from when dimension maps lay with the quest items (before 196), or the Endless Potion with the crafting
    // materials (before 208): they move to the crafting and the alchemy pouch.
    if (m_partyState && saveData.sourceSaveVersion < SaveVersionMawEndlessPotionInAlchemyPouch)
    {
        m_partyState->movePouchItemsToTheirPouches();
    }

    if (m_partyState && saveData.sourceSaveVersion < SaveVersionClassChangeMasteries)
    {
        m_partyState->grantClassChangeMasteries();
    }

    if (m_partyState && saveData.sourceSaveVersion < SaveVersionSpecialItemEnchants)
    {
        m_partyState->assignSpecialItemEnchants();
    }

    if (m_partyState && saveData.sourceSaveVersion < SaveVersionFormationsEverywhere)
    {
        m_partyState->arrangeDefaultFormationByHealth();
    }

    if (m_partyState)
    {
        migrateWorldHalberdGrips(*m_partyState);
    }

    // Saves from before the random streams get their root seed when first loaded.
    setRandomRootSeed(saveData.randomRootSeed != 0 ? saveData.randomRootSeed : freshRandomRootSeed());
    m_namedGlobalVars = saveData.namedGlobalVars;
    const bool collectLegacyNamedGlobalVars = m_namedGlobalVars.empty();

    if (m_gameMinutes <= 0.0f)
    {
        if (saveData.currentSceneKind == SceneKind::Outdoor && saveData.hasOutdoorRuntimeState)
        {
            m_gameMinutes = std::max(0.0f, saveData.outdoorWorld.gameMinutes);
        }
        else if (saveData.currentSceneKind == SceneKind::Indoor && saveData.hasIndoorSceneState)
        {
            m_gameMinutes = std::max(0.0f, saveData.indoorScene.worldRuntime.gameMinutes);
        }
    }

    m_outdoorPartyState = saveData.hasOutdoorRuntimeState
        ? std::optional<OutdoorPartyRuntime::Snapshot>(saveData.outdoorParty)
        : std::nullopt;
    m_currentOutdoorWorldState = saveData.hasOutdoorRuntimeState
        ? std::optional<OutdoorWorldRuntime::Snapshot>(saveData.outdoorWorld)
        : std::nullopt;
    if (m_currentOutdoorWorldState)
    {
        m_currentOutdoorWorldState->gameMinutes = m_gameMinutes;
        if (m_currentOutdoorWorldState->eventRuntimeState)
        {
            if (collectLegacyNamedGlobalVars)
            {
                mergeNamedGlobalVarsFromRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
            }
            applyNamedGlobalVarsToRuntime(*m_currentOutdoorWorldState->eventRuntimeState);
        }
    }

    m_outdoorWorldStates = saveData.outdoorWorldStates;
    for (auto &[mapFileName, worldState] : m_outdoorWorldStates)
    {
        worldState.gameMinutes = m_gameMinutes;
        if (worldState.eventRuntimeState)
        {
            if (collectLegacyNamedGlobalVars)
            {
                mergeNamedGlobalVarsFromRuntime(*worldState.eventRuntimeState);
            }
            applyNamedGlobalVarsToRuntime(*worldState.eventRuntimeState);
        }
    }

    if (saveData.hasOutdoorRuntimeState && m_currentSceneKind == SceneKind::Outdoor)
    {
        m_outdoorWorldStates[currentMapStateKey(m_currentMapFileName)] = *m_currentOutdoorWorldState;
    }

    m_currentIndoorSceneState = saveData.hasIndoorSceneState
        ? std::optional<IndoorSceneRuntime::Snapshot>(saveData.indoorScene)
        : std::nullopt;
    if (m_currentIndoorSceneState)
    {
        m_currentIndoorSceneState->worldRuntime.gameMinutes = m_gameMinutes;
        if (m_currentIndoorSceneState->eventRuntimeState)
        {
            if (collectLegacyNamedGlobalVars)
            {
                mergeNamedGlobalVarsFromRuntime(*m_currentIndoorSceneState->eventRuntimeState);
            }
            applyNamedGlobalVarsToRuntime(*m_currentIndoorSceneState->eventRuntimeState);
        }
    }

    m_indoorSceneStates = saveData.indoorSceneStates;
    for (auto &[mapFileName, sceneState] : m_indoorSceneStates)
    {
        sceneState.worldRuntime.gameMinutes = m_gameMinutes;
        if (sceneState.eventRuntimeState)
        {
            if (collectLegacyNamedGlobalVars)
            {
                mergeNamedGlobalVarsFromRuntime(*sceneState.eventRuntimeState);
            }
            applyNamedGlobalVarsToRuntime(*sceneState.eventRuntimeState);
        }
    }

    if (saveData.hasIndoorSceneState && m_currentSceneKind == SceneKind::Indoor)
    {
        m_indoorSceneStates[currentMapStateKey(m_currentMapFileName)] = *m_currentIndoorSceneState;
    }

    for (const auto &[legacyCanonicalId, canonicalId] : data().mapStats().legacyCanonicalIdRenames())
    {
        migrateMapStateKey(m_outdoorWorldStates, legacyCanonicalId, canonicalId);
        migrateMapStateKey(m_indoorSceneStates, legacyCanonicalId, canonicalId);
    }

    // Saves before this kept every map twice, under its file name and its canonical id (which loading preferred).
    const auto keyByCanonicalId = [this](auto &states)
    {
        for (auto stateIt = states.begin(); stateIt != states.end();)
        {
            const std::string key = mapStateKey(stateIt->first);

            if (key == stateIt->first)
            {
                ++stateIt;
                continue;
            }

            auto node = states.extract(stateIt++);

            if (!states.contains(key))
            {
                node.key() = key;
                states.insert(std::move(node));
            }
        }
    };
    keyByCanonicalId(m_outdoorWorldStates);
    keyByCanonicalId(m_indoorSceneStates);
    setMapDoomfall(savedMapDoomfall(m_currentMapFileName));

    if (saveData.sourceSaveVersion < SaveVersionMapInstances)
    {
        migrateDimensionRunsToInstances();
    }

    m_cameraYawRadians = saveData.cameraYawRadians;
    m_cameraPitchRadians = saveData.cameraPitchRadians;
    m_cameraAnglesValid = saveData.cameraAnglesValid;
    m_pendingMapMove.reset();
}

void GameSession::restoreHeldInventoryItemFromSaveData(const GameSaveData &saveData)
{
    GameplayUiController::HeldInventoryItemState &heldItem = m_gameplayUiController.heldInventoryItem();
    heldItem = {};
    if (saveData.heldInventoryItemActive && saveData.heldInventoryItem.objectDescriptionId != 0)
    {
        heldItem.active = true;
        heldItem.item = saveData.heldInventoryItem;
        heldItem.grabCellOffsetX = saveData.heldInventoryItemGrabCellOffsetX;
        heldItem.grabCellOffsetY = saveData.heldInventoryItemGrabCellOffsetY;
        heldItem.grabOffsetX = saveData.heldInventoryItemGrabOffsetX;
        heldItem.grabOffsetY = saveData.heldInventoryItemGrabOffsetY;
    }

    auto applyHeldItemQueryState =
        [&heldItem](Party &party)
        {
            if (heldItem.active)
            {
                party.setHeldItemForQueries(heldItem.item);
            }
            else
            {
                party.clearHeldItemForQueries();
            }
        };

    if (m_partyState)
    {
        applyHeldItemQueryState(*m_partyState);
    }

    Party *pRuntimeParty = m_pActiveWorldRuntime != nullptr ? m_pActiveWorldRuntime->party() : nullptr;
    if (pRuntimeParty != nullptr && (!m_partyState || pRuntimeParty != &*m_partyState))
    {
        applyHeldItemQueryState(*pRuntimeParty);
    }
}
}
