#include "game/gameplay/PlayerCommands.h"

#include "game/app/GameSession.h"
#include "game/audio/GameAudioSystem.h"
#include "game/coop/ReplicaWorldCalls.h"
#include "game/gameplay/ArcaneWorldEffects.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayHeldItemController.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/events/EventDialogContent.h"
#include "game/gameplay/GameplayItemService.h"
#include "game/gameplay/GameplayOverlayInputController.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/GameplaySpellService.h"
#include "game/gameplay/HouseServiceRuntime.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/rules/ArcaneSpellRules.h"

#include <algorithm>
#include <cmath>

namespace OpenYAMM::Game
{
PlayerCommands::PlayerCommands(GameSession &session)
    : m_session(session)
{
}

namespace
{
// While a command of another player runs, the world's party is that player's: the handlers and the world code
// they call take the acting party from the world. The session's screens are that player's too (the host keeps a set
// for every guest), the map's event state holds that player's conversation and requests, and nothing is played to
// the host's own player. The local player's command needs no change.
class ActingPartyScope
{
public:
    ActingPartyScope(GameSession &session, PlayerId player, Party *pParty)
        : m_session(session)
        , m_player(player)
        , m_pWorldRuntime(player != LocalPlayer ? session.activeWorldRuntime() : nullptr)
    {
        if (m_pWorldRuntime == nullptr)
        {
            return;
        }

        m_pPrevious = m_pWorldRuntime->swapActingParty(pParty);
        EventRuntimeState *pEventRuntimeState = m_pWorldRuntime->eventRuntimeState();

        // The map's event state keeps one list of followers: the ones its events ask about (HasFollowerNpc) and the
        // one a party takes its new followers from after an event (Party::applyEventRuntimeState). Left as the
        // host's while a guest acted, the guest's party took the host's followers as its own and kept them when the
        // host's quest sent them home. It is the acting party's, and the host's again afterwards.
        if (pEventRuntimeState != nullptr && pParty != nullptr)
        {
            pParty->applyFollowersTo(*pEventRuntimeState);
        }

        // What is recorded of a fight while the command runs (a spell's hit on a monster) and the missiles it
        // sends flying are this player's.
        m_session.gameplayCombatController().setRecordingPlayer(player);
        m_session.gameplayProjectileService().setSpawningPlayer(player);
        // The ruleset's own values of a party (MAW's auras in effect) are the acting party's meanwhile.
        m_session.setRulesPartyInPlay(player);
        // The session still answers for the local player's party with the local player's.
        m_session.setLocalPartyBehindActingParty(m_pPrevious);
        m_pGuest = m_session.guestPlayer(player);

        if (m_pGuest == nullptr || pEventRuntimeState == nullptr || m_session.actingGuestPlayer() != nullptr)
        {
            m_pGuest = nullptr;
            return;
        }

        swapTransientEventRuntimeState(*pEventRuntimeState, m_pGuest->eventTransients);
        m_session.setActingGuestPlayer(m_pGuest);

        if (GameAudioSystem *pAudioSystem = m_session.gameplayScreenRuntime().audioSystem())
        {
            m_audioWasHeld = pAudioSystem->playbackHeld();
            pAudioSystem->setPlaybackHeld(true);
        }
    }

    ~ActingPartyScope()
    {
        if (m_pWorldRuntime == nullptr)
        {
            return;
        }

        m_session.gameplayCombatController().setRecordingPlayer(LocalPlayer);
        m_session.gameplayProjectileService().setSpawningPlayer(LocalPlayer);

        if (m_pGuest != nullptr)
        {
            finishGuestAction();
        }

        // Where what the player did put its party (a teleport) is where it now stands for the host.
        const std::optional<GameplayPlayerBody> order = m_pWorldRuntime->takeActingBodyOrder();
        EventRuntimeState *pEventRuntimeState = m_pWorldRuntime->eventRuntimeState();

        if (pEventRuntimeState != nullptr && m_pPrevious != nullptr)
        {
            m_pPrevious->applyFollowersTo(*pEventRuntimeState);
        }

        m_pWorldRuntime->swapActingParty(m_pPrevious);
        m_session.setRulesPartyInPlay(LocalPlayer);
        m_session.setLocalPartyBehindActingParty(nullptr);

        if (GameSession::GuestPlayer *pGuest = order ? m_session.guestPlayer(m_player) : nullptr)
        {
            pGuest->body = *order;
            ++pGuest->bodyOrderSerial;
        }
    }

    ActingPartyScope(const ActingPartyScope &) = delete;
    ActingPartyScope &operator=(const ActingPartyScope &) = delete;

private:
    void finishGuestAction()
    {
        // What an event gave this player while the command ran goes to its hand or bags now, whatever the command
        // was (a click indoors, a place stepped on, a dialogue closed, a spell): some paths hand it over
        // themselves, the others left it waiting for this player's next dialogue choice.
        if (const ItemTable *pItemTable = m_session.gameplayScreenRuntime().itemTable())
        {
            GameplayHeldItemController::applyGrantedEventItemsToHeldInventory(
                m_session.gameplayScreenRuntime(), *m_pWorldRuntime->eventRuntimeState(), *pItemTable);
        }

        if (GameAudioSystem *pAudioSystem = m_session.gameplayScreenRuntime().audioSystem())
        {
            pAudioSystem->setPlaybackHeld(m_audioWasHeld);
        }

        m_session.setActingGuestPlayer(nullptr);
        EventRuntimeState &eventState = *m_pWorldRuntime->eventRuntimeState();
        GameSession::GuestPlayer::Outcome &outcome = m_pGuest->outcome;
        // The chest and corpse the player has open now (the world's are the acting player's).
        const GameplayChestViewState *pChestView = m_pWorldRuntime->activeChestView();
        const GameplayCorpseViewState *pCorpseView = m_pWorldRuntime->activeCorpseView();
        m_pGuest->chestView = pChestView != nullptr ? std::optional<GameplayChestViewState>(*pChestView) : std::nullopt;
        m_pGuest->corpseView =
            pCorpseView != nullptr ? std::optional<GameplayCorpseViewState>(*pCorpseView) : std::nullopt;

        // What the player's game has to show of it: the status lines, and the sounds of what was done.
        for (size_t index = 0; index < eventState.statusMessages.size(); ++index)
        {
            outcome.statusTexts.emplace_back(eventState.statusMessages[index], statusMessageSeconds(eventState, index));
        }

        eventState.statusMessages.clear();
        eventState.statusMessageSeconds.clear();
        GameplayUiController::StatusBarState &statusBar = m_pGuest->ui.statusBar();

        if (!statusBar.eventText.empty())
        {
            outcome.statusTexts.emplace_back(statusBar.eventText, statusBar.eventRemainingSeconds);
            statusBar.eventText.clear();
            statusBar.eventRemainingSeconds = 0.0f;
        }

        // The windows a travel pedestal or a gate stone opens are for the player who used it. Its choice comes back as
        // a cast (CoopSession), and the trip is its proposal to the others.
        outcome.dimensionDoor = outcome.dimensionDoor || eventState.pendingDimensionDoorOverlay;
        outcome.townPortal = outcome.townPortal || eventState.pendingTownPortalOverlay;
        m_pGuest->dimensionDoorOffered = m_pGuest->dimensionDoorOffered || eventState.pendingDimensionDoorOverlay;
        eventState.pendingDimensionDoorOverlay = false;
        eventState.pendingTownPortalOverlay = false;

        // What an event asked of the whole game stays with the map's state: a move to another map (the players'
        // vote), a movie, a cinematic. So do the sounds placed in the world, which every player hears from where it
        // stands; the others are this player's alone (a quest's chime, a shop's greeting).
        std::optional<EventRuntimeState::PendingMapMove> mapMove = std::move(eventState.pendingMapMove);
        std::optional<EventRuntimeState::PendingMovie> movie = std::move(eventState.pendingMovie);
        std::optional<EventRuntimeState::PendingCinematic> cinematic = std::move(eventState.pendingCinematic);
        std::vector<EventRuntimeState::PendingSound> sounds;

        for (EventRuntimeState::PendingSound &sound : eventState.pendingSounds)
        {
            const bool ofTheWorld =
                sound.positional || sound.kind != EventRuntimeState::PendingSound::Kind::PlayOneShot;
            (ofTheWorld ? sounds : outcome.sounds).push_back(std::move(sound));
        }

        eventState.pendingMapMove.reset();
        eventState.pendingMovie.reset();
        eventState.pendingCinematic.reset();
        eventState.pendingSounds.clear();
        swapTransientEventRuntimeState(eventState, m_pGuest->eventTransients);

        if (mapMove && !eventState.pendingMapMove)
        {
            eventState.pendingMapMove = std::move(mapMove);
            m_session.notePendingMoveProposer(m_player);
        }

        if (movie && !eventState.pendingMovie)
        {
            eventState.pendingMovie = std::move(movie);
        }

        if (cinematic && !eventState.pendingCinematic)
        {
            eventState.pendingCinematic = std::move(cinematic);
        }

        eventState.pendingSounds.insert(eventState.pendingSounds.end(), sounds.begin(), sounds.end());
    }

    GameSession &m_session;
    PlayerId m_player = LocalPlayer;
    IGameplayWorldRuntime *m_pWorldRuntime = nullptr;
    Party *m_pPrevious = nullptr;
    GameSession::GuestPlayer *m_pGuest = nullptr;
    bool m_audioWasHeld = false;
};
}

void PlayerCommands::setRemote(IPlayerCommandRemote *pRemote)
{
    m_pRemote = pRemote;
}

IPlayerCommandRemote *PlayerCommands::remote() const
{
    return m_pRemote;
}

Party *PlayerCommands::party(PlayerId player) const
{
    // A guest whose game is still loading the map is not on it: nothing is done for it or to it until it is.
    if (const GameSession::GuestPlayer *pGuest = m_session.guestPlayer(player); pGuest != nullptr && pGuest->loadingMap)
    {
        return nullptr;
    }

    return m_session.partyOfPlayer(player);
}

void PlayerCommands::note(PlayerCommandKind kind)
{
    ++m_counts[size_t(kind)];
}

uint64_t PlayerCommands::count(PlayerCommandKind kind) const
{
    return kind < PlayerCommandKind::Count ? m_counts[size_t(kind)] : 0;
}

GameplayActionController::PartyAttackExecutionResult PlayerCommands::attack(
    PlayerId player,
    GameplayActionController::PartyAttackConfig config)
{
    config.pParty = party(player);

    if (config.pParty == nullptr)
    {
        return {};
    }

    note(PlayerCommandKind::Attack);
    const ActingPartyScope acting(m_session, player, config.pParty);
    return GameplayActionController::executePartyAttack(config);
}

PartySpellCastResult PlayerCommands::castSpell(
    PlayerId player,
    GameplayScreenRuntime &runtime,
    const PartySpellCastRequest &request,
    std::optional<PlayerId> targetPlayer)
{
    Party *pParty = party(player);

    if (pParty == nullptr)
    {
        return {};
    }

    note(PlayerCommandKind::CastSpell);
    // The player the casting game chose with the request, where the caller names none.
    targetPlayer = targetPlayer ? targetPlayer : request.targetPlayer;

    if (m_pRemote != nullptr && player == LocalPlayer && runtime.spellTable() != nullptr)
    {
        return castSpellAsGuest(*runtime.spellTable(), request, targetPlayer);
    }

    // The target's party is looked up before the acting party is swapped in: the world answers for the local
    // player's party with the acting one while the scope lasts.
    const PartySpellCastRequest targeted = requestForTarget(player, request, targetPlayer);
    PartySpellCastResult result;
    {
        const ActingPartyScope acting(m_session, player, pParty);
        result = m_session.gameplaySpellService().castSpell(runtime, targeted);
    }
    queueMissileVolley(player, targeted, result);
    return result;
}

PartySpellCastResult PlayerCommands::castSpellAsGuest(
    const SpellTable &spellTable,
    const PartySpellCastRequest &request,
    std::optional<PlayerId> targetPlayer)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(LocalPlayer);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return {};
    }

    // On copies: the party's is the host's to change, and so is another player's, which a copy of this one stands in
    // for. The map changes nothing while the try lasts.
    Party trial = *pParty;
    trial.setMirror(false);
    Party otherPlayerStandIn = trial;
    PartySpellCastRequest tried = request;
    tried.guestPreview = true;
    const bool onAnotherPlayer = targetPlayer && *targetPlayer != m_pRemote->ownPlayer();
    tried.pTargetParty = onAnotherPlayer ? &otherPlayerStandIn : nullptr;

    // The stand-in is as hurt and ails as this game knows that player to be, so that a heal, a cure or a raising
    // is tried on what it is for.
    // The stand-in's first member stands for whichever member of that party the cast names (this party may have
    // fewer); the host is asked with the member's own number.
    if (onAnotherPlayer)
    {
        const size_t named = request.targetCharacterIndex.value_or(0);

        if (tried.targetCharacterIndex)
        {
            tried.targetCharacterIndex = 0;
        }

        for (const CoopAidPlayer &other : m_session.coopAidPlayers())
        {
            Character *pStandIn = other.player == *targetPlayer && named < other.members.size()
                ? otherPlayerStandIn.member(0) : nullptr;

            if (pStandIn != nullptr)
            {
                const CoopAidPlayer::Member &known = other.members[named];
                pStandIn->health = known.health;
                pStandIn->conditions.reset();

                if (known.conditionCode != 0 && known.conditionCode <= uint8_t(CharacterCondition::Count))
                {
                    pStandIn->conditions.set(size_t(known.conditionCode - 1));
                }
            }
        }
    }
    // A spell that takes the party elsewhere (Town Portal, a beacon's recall) asks for the move in the map's event
    // state: the try must leave none behind, or this game would go there alone while the host asks the others.
    EventRuntimeState *pTrialState = pWorldRuntime->eventRuntimeState();
    const std::optional<EventRuntimeState::PendingMapMove> moveBefore =
        pTrialState != nullptr ? pTrialState->pendingMapMove : std::nullopt;
    pWorldRuntime->setReplicaDryRun(true);
    const PartySpellCastResult result = PartySpellSystem::castSpell(trial, *pWorldRuntime, spellTable, tried);
    pWorldRuntime->setReplicaDryRun(false);

    if (pTrialState != nullptr)
    {
        pTrialState->pendingMapMove = moveBefore;
    }

    if (!result.succeeded())
    {
        return result;
    }

    m_pRemote->castSpell(request, onAnotherPlayer ? targetPlayer : std::nullopt);

    // The cost shows at once; the host's state confirms it.
    const Character *pTrialCaster = trial.member(request.casterMemberIndex);

    if (Character *pCaster = pParty->member(request.casterMemberIndex); pCaster != nullptr && pTrialCaster != nullptr)
    {
        pCaster->spellPoints = pTrialCaster->spellPoints;
        pCaster->recoverySecondsRemaining = pTrialCaster->recoverySecondsRemaining;
        pCaster->recoveryTotalSeconds = pTrialCaster->recoveryTotalSeconds;
    }

    return result;
}

PartySpellCastResult PlayerCommands::castSpellDirect(
    PlayerId player,
    const SpellTable &spellTable,
    const PartySpellCastRequest &request,
    std::optional<PlayerId> targetPlayer)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return {};
    }

    note(PlayerCommandKind::CastSpell);

    if (m_pRemote != nullptr && player == LocalPlayer)
    {
        return castSpellAsGuest(spellTable, request, targetPlayer);
    }

    const PartySpellCastRequest targeted = requestForTarget(player, request, targetPlayer);
    PartySpellCastResult result;
    {
        const ActingPartyScope acting(m_session, player, pParty);
        result = PartySpellSystem::castSpell(*pParty, *pWorldRuntime, spellTable, targeted);
        pWorldRuntime->applyPendingSpellCastWorldEffects(result);
    }
    queueMissileVolley(player, targeted, result);
    return result;
}

void PlayerCommands::queueMissileVolley(
    PlayerId player,
    const PartySpellCastRequest &request,
    PartySpellCastResult &result)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();

    // A guest's game only tries its casts; the host fires its missiles.
    if (!result.succeeded() || !result.missileVolley || m_pRemote != nullptr || pWorldRuntime == nullptr)
    {
        return;
    }

    PendingMissileVolley pending = {};
    pending.player = player;
    pending.pWorldRuntime = pWorldRuntime;
    pending.volley = std::move(*result.missileVolley);
    pending.secondsToNextShot = pending.volley.intervalSeconds;
    result.missileVolley.reset();

    if (pending.volley.channel)
    {
        Party *pParty = party(player);
        Character *pCaster = pParty != nullptr ? pParty->member(request.casterMemberIndex) : nullptr;

        if (pCaster == nullptr)
        {
            return;
        }

        pCaster->channelledSpellId = request.spellId;
    }

    m_missileVolleys.push_back(std::move(pending));
}

void PlayerCommands::updateMissileVolleys(float deltaSeconds)
{
    if (m_missileVolleys.empty())
    {
        return;
    }

    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();

    if (pWorldRuntime == nullptr || m_pRemote != nullptr)
    {
        dropMissileVolleys();
        return;
    }

    // Turn-based combat that begins during a volley sends the rest at once, as its one action would have.
    const bool turnBased = pWorldRuntime->turnBasedActorMode() != ActorTurnBasedMode::RealTime;

    for (size_t index = 0; index < m_missileVolleys.size();)
    {
        PendingMissileVolley &pending = m_missileVolleys[index];
        pending.secondsToNextShot -= deltaSeconds;

        if (pending.pWorldRuntime == pWorldRuntime && advanceMissileVolley(*pWorldRuntime, pending, turnBased))
        {
            ++index;
            continue;
        }

        const PendingMissileVolley ended = std::move(pending);
        m_missileVolleys.erase(m_missileVolleys.begin() + std::ptrdiff_t(index));
        endMissileVolley(ended);
    }
}

bool PlayerCommands::advanceMissileVolley(
    IGameplayWorldRuntime &worldRuntime,
    PendingMissileVolley &pending,
    bool turnBased)
{
    PartyMissileVolley &volley = pending.volley;
    Party *pParty = party(pending.player);
    Character *pCaster = pParty != nullptr ? pParty->member(volley.missile.casterMemberIndex) : nullptr;

    if (pCaster == nullptr || !GameMechanics::canAct(*pCaster))
    {
        return false;
    }

    const ActingPartyScope acting(m_session, pending.player, pParty);
    // How far the hero may drift (a shove, a slope) before the channel counts as broken by a step.
    constexpr float ChannelMoveTolerance = 16.0f;

    if (volley.channel)
    {
        const float moved =
            std::hypot(worldRuntime.partyX() - volley.channelX, worldRuntime.partyY() - volley.channelY);

        // Moving, attacking or casting (any recovery) ends the channel; so does turn-based combat.
        if (turnBased || moved > ChannelMoveTolerance || pCaster->recoverySecondsRemaining > 0.0f)
        {
            return false;
        }
    }

    while (pending.nextShotIndex < volley.shots.size() && (turnBased || pending.secondsToNextShot <= 0.0f))
    {
        if (volley.channel && pCaster->spellPoints < volley.manaPerMissile)
        {
            return false;
        }

        // A missile whose monster died (or a volley's cast at a point) turns on the nearest other one in sight in
        // front of the caster: of this game's view now, another player's view at the cast, or towards where a cast
        // without a view aimed. With none, a volley cast at a point flies on at it; one cast at a monster is over.
        GameplayRuntimeActorState target = {};
        std::optional<size_t> targetIndex = volley.missile.targetActorIndex;
        const bool targetAlive = targetIndex && worldRuntime.actorRuntimeState(*targetIndex, target)
            && !target.isDead && target.currentHp > 0 && !target.isInvisible;

        if (!targetAlive)
        {
            const float lookYaw =
                pending.player == LocalPlayer ? worldRuntime.gameplayCameraYawRadians() : volley.viewYawRadians;
            const std::array<float, 2> ahead = volley.hasView ? std::array{std::cos(lookYaw), std::sin(lookYaw)}
                : std::array{volley.missile.targetX - worldRuntime.partyX(),
                      volley.missile.targetY - worldRuntime.partyY()};
            targetIndex = nearestVisibleHostileActor(worldRuntime, worldRuntime.partyX(), worldRuntime.partyY(),
                worldRuntime.partyEyeZ(), ArcaneSpell::MissilesRetargetRange, std::nullopt, ahead);

            if (!targetIndex || !worldRuntime.actorRuntimeState(*targetIndex, target))
            {
                if (!volley.aimedAtPoint)
                {
                    return false;
                }

                targetIndex.reset();
            }
        }

        const PartyMissileVolley::Shot &shot = volley.shots[pending.nextShotIndex];
        GameplayPartySpellProjectileRequest missile = volley.missile;
        missile.damage = shot.damage;
        missile.critical = shot.critical;
        // The casting hand under this game's view now; another player's under the view they cast with.
        const std::array<float, 3> source = partyMissileVolleySource(volley, worldRuntime.partyX(),
            worldRuntime.partyY(), worldRuntime.partyFootZ(),
            pending.player == LocalPlayer
                ? std::optional<std::pair<float, float>>(std::pair{
                      worldRuntime.gameplayCameraYawRadians(), worldRuntime.gameplayCameraPitchRadians()})
                : std::nullopt);
        missile.sourceX = source[0];
        missile.sourceY = source[1];
        missile.sourceZ = source[2];
        missile.targetActorIndex = targetIndex;

        if (targetIndex)
        {
            // It curves in from the side opposite the last one's (ArcaneSpell::missileWeaveAim).
            const std::array<float, 3> aim = ArcaneSpell::missileWeaveAim({missile.sourceX, missile.sourceY,
                missile.sourceZ}, {target.preciseX, target.preciseY, target.preciseZ + float(target.height) * 0.5f},
                pending.nextShotIndex + 1);
            missile.targetX = aim[0];
            missile.targetY = aim[1];
            missile.targetZ = aim[2];
        }

        volley.missile.targetActorIndex = targetIndex;

        if (!worldRuntime.castPartySpellProjectile(missile))
        {
            return false;
        }

        if (volley.channel)
        {
            pCaster->spellPoints -= volley.manaPerMissile;
        }

        ++pending.nextShotIndex;
        pending.secondsToNextShot += volley.intervalSeconds;
    }

    return pending.nextShotIndex < volley.shots.size();
}

void PlayerCommands::endMissileVolley(const PendingMissileVolley &pending)
{
    if (!pending.volley.channel)
    {
        return;
    }

    Party *pParty = party(pending.player);
    const size_t casterIndex = pending.volley.missile.casterMemberIndex;
    Character *pCaster = pParty != nullptr ? pParty->member(casterIndex) : nullptr;

    if (pCaster == nullptr)
    {
        return;
    }

    pCaster->channelledSpellId = 0;
    pParty->applyRecoveryToMember(casterIndex, pending.volley.channelRecoverySeconds);
}

void PlayerCommands::dropMissileVolleys()
{
    std::vector<PendingMissileVolley> dropped = std::move(m_missileVolleys);
    m_missileVolleys.clear();

    // A channel the drop breaks frees its hero; no recovery follows into the new map or the loaded game.
    for (const PendingMissileVolley &pending : dropped)
    {
        Party *pParty = pending.volley.channel ? party(pending.player) : nullptr;

        if (Character *pCaster = pParty != nullptr ? pParty->member(pending.volley.missile.casterMemberIndex) : nullptr)
        {
            pCaster->channelledSpellId = 0;
        }
    }
}

size_t PlayerCommands::missileVolleyCount() const
{
    return m_missileVolleys.size();
}

PartySpellCastRequest PlayerCommands::requestForTarget(
    PlayerId player,
    const PartySpellCastRequest &request,
    std::optional<PlayerId> targetPlayer)
{
    PartySpellCastRequest targeted = request;

    if (targetPlayer && *targetPlayer != player)
    {
        // A player who is not in the session, stands too far away or behind a wall leaves the request without its
        // character target: the cast fails for want of one, and never lands on the caster's own member of that
        // number.
        targeted.pTargetParty =
            m_session.playersInAidSight(player, *targetPlayer) ? party(*targetPlayer) : nullptr;

        if (targeted.pTargetParty == nullptr)
        {
            targeted.targetCharacterIndex.reset();
        }
    }

    const auto addAidParty = [&](PlayerId other)
    {
        Party *pOther = other != player ? party(other) : nullptr;

        if (pOther != nullptr && m_session.playersWithinAidRadius(player, other))
        {
            targeted.aidParties.push_back(pOther);
        }
    };

    addAidParty(LocalPlayer);

    for (const std::unique_ptr<GameSession::GuestPlayer> &pGuest : m_session.guestPlayers())
    {
        addAidParty(pGuest->id);
    }

    return targeted;
}

bool PlayerCommands::activateWorldHit(PlayerId player, const GameplayWorldHit &hit)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return false;
    }

    note(PlayerCommandKind::ActivateWorldHit);

    // A guest's game: the host opens the door, the chest or the conversation for this player.
    if (m_pRemote != nullptr && player == LocalPlayer)
    {
        m_pRemote->activateWorldHit(hit);
        return true;
    }

    if (player == LocalPlayer)
    {
        return pWorldRuntime->activateWorldHit(hit);
    }

    // What the click's event asks of the world (a chest to open) is applied while this player acts, so that it
    // is theirs; what the local player's events asked before is applied first, so that it stays the local player's.
    pWorldRuntime->applyEventRuntimeState();
    const ActingPartyScope acting(m_session, player, pParty);
    const bool activated = pWorldRuntime->activateWorldHit(hit);
    pWorldRuntime->applyEventRuntimeState();
    // A dialogue the click asked for opens now, while the screens are this player's.
    m_session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
    noteMapMoveAskedBy(player);
    return activated;
}

bool PlayerCommands::runEvent(PlayerId player, const std::function<bool(Party &party)> &execute)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return false;
    }

    if (player == LocalPlayer)
    {
        return execute(*pParty);
    }

    pWorldRuntime->applyEventRuntimeState();
    const ActingPartyScope acting(m_session, player, pParty);
    const bool executed = execute(*pParty);
    pWorldRuntime->applyEventRuntimeState();
    // A dialogue the event asked for opens now, while the screens are this player's.
    m_session.gameplayScreenRuntime().ensurePendingEventDialogPresented(true);
    noteMapMoveAskedBy(player);
    return executed;
}

bool PlayerCommands::dialogueAction(
    PlayerId player,
    size_t selectionIndex,
    const EventDialogAction &action,
    bool overrideAction)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);
    GameSession::GuestPlayer *pGuest = m_session.guestPlayer(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || pGuest == nullptr)
    {
        return false;
    }

    pWorldRuntime->applyEventRuntimeState();
    const ActingPartyScope acting(m_session, player, pParty);
    GameplayScreenRuntime &screenRuntime = m_session.gameplayScreenRuntime();
    const EventDialogContent &dialog = screenRuntime.activeEventDialog();

    if (!dialog.isActive)
    {
        return false;
    }

    if (overrideAction)
    {
        // An action over the dialogue offered is a ship's or coach's departure picked on the timetable, and nothing
        // else: any other kind named by another game (a topic's event, a lesson) is not run.
        const bool scheduledTrip = action.kind == EventDialogActionKind::Mm9RudeTransportRoute
            || (action.kind == EventDialogActionKind::HouseService
                && action.id == uint32_t(HouseActionId::TransportScheduledTrip));

        if (!scheduledTrip)
        {
            return false;
        }

        screenRuntime.executeDialogAction(action);
    }
    else
    {
        // The choice has to be the one the player's game showed at that place.
        if (selectionIndex >= dialog.actions.size() || dialog.actions[selectionIndex].kind != action.kind
            || dialog.actions[selectionIndex].id != action.id || !dialog.actions[selectionIndex].enabled)
        {
            return false;
        }

        // A timetable is the player's own game's screen (GameplayScreenRuntime::executeActiveDialogAction): the host
        // opens none for another player, whose game could not see it and whose Escape would close it alone.
        if (action.kind == EventDialogActionKind::Mm9RudeTransportSchedule
            || (action.kind == EventDialogActionKind::HouseService
                && action.id == uint32_t(HouseActionId::TransportSchedule)))
        {
            return false;
        }

        screenRuntime.eventDialogSelectionIndex() = selectionIndex;
        screenRuntime.executeActiveDialogAction();
    }

    pWorldRuntime->applyEventRuntimeState();

    // A move to another map the choice asked for (an exit confirmed) is this player's proposal to the others. The
    // dialogue it was confirmed in is this player's and closes now: the local game's stays for its departure frame.
    if (m_session.pendingMapMove().has_value())
    {
        m_session.notePendingMoveProposer(player);
        screenRuntime.closeActiveDialogForMapMove();
    }

    screenRuntime.ensurePendingEventDialogPresented(true);
    return true;
}

bool PlayerCommands::houseStockAction(
    PlayerId player,
    HouseStockAction action,
    HouseStockMode stockMode,
    size_t slotIndex)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);
    GameSession::GuestPlayer *pGuest = m_session.guestPlayer(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || pGuest == nullptr)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    GameplayScreenRuntime &screenRuntime = m_session.gameplayScreenRuntime();
    const GameplayUiController::HouseShopOverlayState &overlay = screenRuntime.houseShopOverlay();
    const HouseTable *pHouseTable = overlay.active ? screenRuntime.houseTable() : nullptr;
    const HouseEntry *pHouseEntry = pHouseTable != nullptr ? pHouseTable->get(overlay.houseId) : nullptr;

    // The stock the player's game shows is the one the host opened for it.
    const std::optional<HouseStockMode> openMode =
        overlay.mode == GameplayUiController::HouseShopMode::BuyStandard ? std::optional(HouseStockMode::ShopStandard)
        : overlay.mode == GameplayUiController::HouseShopMode::BuySpecial ? std::optional(HouseStockMode::ShopSpecial)
        : overlay.mode == GameplayUiController::HouseShopMode::BuySpellbooks
            ? std::optional(HouseStockMode::GuildSpellbooks)
        : std::nullopt;

    if (pHouseEntry == nullptr || openMode != stockMode)
    {
        return false;
    }

    GameplayOverlayInputController::performHouseStockAction(screenRuntime, *pHouseEntry, stockMode, slotIndex, action);
    return true;
}

std::optional<std::string> PlayerCommands::restRefusal(PlayerId player, bool heal)
{
    Party *pParty = party(player);

    if (pParty == nullptr)
    {
        return std::nullopt;
    }

    std::optional<ActingPartyScope> acting;

    if (player != LocalPlayer)
    {
        acting.emplace(m_session, player, pParty);
    }

    const GameplayScreenRuntime &screenRuntime = m_session.gameplayScreenRuntime();

    if (std::optional<std::string> restriction = screenRuntime.restRestrictionStatus())
    {
        return restriction;
    }

    if (heal && pParty->food() < screenRuntime.restFoodRequired())
    {
        return Engine::tr("You don't have enough food to rest.");
    }

    return std::nullopt;
}

void PlayerCommands::houseScreenClose(PlayerId player, bool stockScreen)
{
    Party *pParty = party(player);

    if (pParty == nullptr || m_session.guestPlayer(player) == nullptr)
    {
        return;
    }

    const ActingPartyScope acting(m_session, player, pParty);

    if (stockScreen)
    {
        m_session.gameplayScreenRuntime().closeHouseShopOverlay();
    }
    else
    {
        m_session.gameplayScreenRuntime().closeInventoryNestedOverlay();
    }
}

void PlayerCommands::dialogueClose(PlayerId player)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || m_session.guestPlayer(player) == nullptr)
    {
        return;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    // No timetable is kept here for another player (dialogueAction): were one open, the close would close it alone
    // and leave the dialogue the player's game has closed.
    m_session.gameplayScreenRuntime().closeTransportSchedule();
    m_session.gameplayScreenRuntime().handleDialogueCloseRequest();
    // The player's game closed its own: nothing of this is news for it.
    m_session.guestPlayer(player)->outcome.dialogueClosed = false;
}

namespace
{
uint64_t goldIn(const std::vector<GameplayChestItemState> &items)
{
    uint64_t gold = 0;

    for (const GameplayChestItemState &item : items)
    {
        gold += item.isGold ? item.goldAmount : 0;
    }

    return gold;
}

// What a player took of the gold of a chest or corpse is every other player's too (found gold goes to everyone).
void shareTakenGold(
    GameSession &session,
    const Party &finder,
    uint64_t goldBefore,
    uint64_t goldAfter,
    GoldReason reason)
{
    const IGameplayWorldRuntime *pWorldRuntime = session.activeWorldRuntime();
    const EventRuntimeState *pEventRuntimeState =
        pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    if (pEventRuntimeState == nullptr || goldAfter >= goldBefore)
    {
        return;
    }

    for (Party *pOtherParty : pEventRuntimeState->coopParties)
    {
        if (pOtherParty != &finder)
        {
            pOtherParty->addGold(int(std::min<uint64_t>(goldBefore - goldAfter, 0x7FFFFFFF)), reason);
        }
    }
}
}

bool PlayerCommands::putOpenChest(PlayerId player, const GameplayChestViewState &view)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || player == LocalPlayer)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    GameplayChestViewState *pChestView = pWorldRuntime->activeChestView();

    // The chest the player has open, and no other.
    if (pChestView == nullptr || pChestView->chestId != view.chestId)
    {
        return false;
    }

    const uint64_t goldBefore = goldIn(pChestView->items) + goldIn(pChestView->hiddenItems);

    // Gold only leaves a chest: a view with more of it is not the chest's (what is taken is shared with the others).
    if (goldIn(view.items) + goldIn(view.hiddenItems) > goldBefore)
    {
        return false;
    }

    pChestView->items = view.items;
    pChestView->hiddenItems = view.hiddenItems;
    pWorldRuntime->commitActiveChestView();
    shareTakenGold(
        m_session, *pParty, goldBefore, goldIn(view.items) + goldIn(view.hiddenItems), GoldReason::LootChest);
    return true;
}

bool PlayerCommands::putOpenCorpse(PlayerId player, const GameplayCorpseViewState &view)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || player == LocalPlayer)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    GameplayCorpseViewState *pCorpseView = pWorldRuntime->activeCorpseView();

    if (pCorpseView == nullptr || pCorpseView->sourceIndex != view.sourceIndex
        || pCorpseView->fromSummonedMonster != view.fromSummonedMonster)
    {
        return false;
    }

    const uint64_t goldBefore = goldIn(pCorpseView->items);

    if (goldIn(view.items) > goldBefore)
    {
        return false;
    }

    pCorpseView->items = view.items;
    pWorldRuntime->commitActiveCorpseView();
    shareTakenGold(m_session, *pParty, goldBefore, goldIn(view.items), GoldReason::LootCorpse);
    return true;
}

bool PlayerCommands::houseBankAmount(PlayerId player, uint32_t amount)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || m_session.guestPlayer(player) == nullptr)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    GameplayScreenRuntime &screenRuntime = m_session.gameplayScreenRuntime();

    // Only where the bank is asking this player: the amount is what its player typed.
    if (!screenRuntime.houseBankState().inputActive())
    {
        return false;
    }

    screenRuntime.houseBankState().inputText = std::to_string(amount);
    screenRuntime.confirmHouseBankInput();
    return true;
}

bool PlayerCommands::takeWorldItem(
    PlayerId player, size_t worldItemIndex, GameplayWorldItemInspectState &taken, FoundGold &foundGold)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);

    if (!pWorldRuntime->takeWorldItemInspectState(worldItemIndex, taken))
    {
        return false;
    }

    if (taken.isGold)
    {
        const EventRuntimeState *pEventRuntimeState = pWorldRuntime->eventRuntimeState();
        foundGold = resolveFoundGold(taken.goldAmount, pEventRuntimeState, pParty);
        creditFoundGold(*pParty, int(foundGold.partyAmount), GoldReason::LootGround, pEventRuntimeState);
    }

    return true;
}

void PlayerCommands::sharedPouch(
    PlayerId player, const SharedPouch::Request &request, const SharedPouch::Give &give)
{
    if (m_pRemote != nullptr)
    {
        m_pRemote->sharedPouch(request);
        return;
    }

    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr
        || (request.items.empty() && request.operation != SharedPouch::Operation::PutNewLoot))
    {
        return;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    GameplayScreenRuntime &screenRuntime = m_session.gameplayScreenRuntime();
    GameplayUiController::HeldInventoryItemState &held = screenRuntime.heldInventoryItem();
    std::optional<InventoryItem> hand = held.active ? std::optional<InventoryItem>(held.item) : std::nullopt;
    SharedPouch::Result result;

    switch (request.operation)
    {
        case SharedPouch::Operation::Put:
            result = SharedPouch::put(*pParty, hand, request.items.front());

            if (result.count > 0)
            {
                GameplayHeldItemController::clearHeldInventoryItem(held);
                pParty->clearHeldItemForQueries();
            }

            break;

        case SharedPouch::Operation::PutNewLoot:
            result = SharedPouch::putNewLoot(*pParty);
            break;

        case SharedPouch::Operation::Take:
            result = SharedPouch::take(*pParty, request.items.front(),
                give ? give
                     : [pParty, &held](const InventoryItem &item)
                {
                    if (pParty->tryGrantInventoryItem(item))
                    {
                        return true;
                    }

                    if (held.active)
                    {
                        return false;
                    }

                    GameplayHeldItemController::setHeldInventoryItem(held, item);
                    pParty->setHeldItemForQueries(item);
                    return true;
                });
            break;

        case SharedPouch::Operation::LookOver:
            result = SharedPouch::lookOver(*pParty, request.items.front());
            break;

        case SharedPouch::Operation::Sell:
        {
            // To the shop whose Sell screen this game has open for the player, and no other.
            const GameplayUiController::InventoryNestedOverlayState &overlay = screenRuntime.inventoryNestedOverlay();
            const HouseEntry *pHouseEntry = overlay.active
                    && overlay.mode == GameplayUiController::InventoryNestedOverlayMode::ShopSell
                    && screenRuntime.houseTable() != nullptr
                ? screenRuntime.houseTable()->get(overlay.houseId)
                : nullptr;

            if (pHouseEntry == nullptr)
            {
                return;
            }

            const EventRuntimeState *pEventRuntimeState = pWorldRuntime->eventRuntimeState();
            std::vector<Party *> parties =
                pEventRuntimeState != nullptr ? pEventRuntimeState->coopParties : std::vector<Party *>();

            if (std::find(parties.begin(), parties.end(), pParty) == parties.end())
            {
                parties.push_back(pParty);
            }

            result = SharedPouch::sell(*pParty, parties, *pHouseEntry,
                effectivePartyReputation(pWorldRuntime->currentLocationReputation(), pEventRuntimeState),
                request.items);

            if (result.count > 0)
            {
                screenRuntime.markHouseShopTransactionPerformed(pHouseEntry->id);
                screenRuntime.playSpeechReaction(pParty->activeMemberIndex(), SpeechId::ItemSold, true);
            }

            break;
        }
    }

    if (!result.status.empty())
    {
        screenRuntime.setStatusBarEvent(result.status);
    }

    if (result.count > 0
        && (request.operation == SharedPouch::Operation::Take || request.operation == SharedPouch::Operation::Sell))
    {
        m_session.noteSharedPouchUse({player, request.operation, result});
    }
}

bool PlayerCommands::runReplicaWorldCall(PlayerId player, std::span<const uint8_t> call)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr || player == LocalPlayer)
    {
        return false;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    return ReplicaWorldCalls::execute(*pWorldRuntime, call);
}

bool PlayerCommands::touchPositionTrigger(PlayerId player, const ReplicaPositionTrigger &trigger)
{
    const std::optional<GameplayPlayerBody> body = m_session.bodyOfPlayer(player);

    if (!body)
    {
        return false;
    }

    return runEvent(player, [&](Party &)
    {
        IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
        return pWorldRuntime != nullptr && pWorldRuntime->executeReplicaPositionTrigger(trigger, *body);
    });
}

void PlayerCommands::noteMapMoveAskedBy(PlayerId player)
{
    // A map move the player's event asked for is that player's proposal to the others (GameSession::proposeTravel).
    const IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    const EventRuntimeState *pEventRuntimeState =
        pWorldRuntime != nullptr ? pWorldRuntime->eventRuntimeState() : nullptr;

    if (pEventRuntimeState != nullptr && pEventRuntimeState->pendingMapMove)
    {
        m_session.notePendingMoveProposer(player);
    }
}

std::optional<GameplayChestViewState> PlayerCommands::openChest(PlayerId player)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return std::nullopt;
    }

    // A copy: the world's view is this player's only while the player acts.
    const ActingPartyScope acting(m_session, player, pParty);
    const GameplayChestViewState *pChestView = pWorldRuntime->activeChestView();
    return pChestView != nullptr ? std::optional<GameplayChestViewState>(*pChestView) : std::nullopt;
}

size_t PlayerCommands::takeAllFromOpenChest(PlayerId player, const ItemTable &itemTable)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return 0;
    }

    const ActingPartyScope acting(m_session, player, pParty);

    if (pWorldRuntime->activeChestView() == nullptr)
    {
        return 0;
    }

    return GameplayOverlayInputController::takeAllActiveChestItems(*pWorldRuntime, *pParty, &itemTable, false).taken;
}

void PlayerCommands::closeOpenChestAndCorpse(PlayerId player)
{
    IGameplayWorldRuntime *pWorldRuntime = m_session.activeWorldRuntime();
    Party *pParty = party(player);

    if (pParty == nullptr || pWorldRuntime == nullptr)
    {
        return;
    }

    const ActingPartyScope acting(m_session, player, pParty);
    pWorldRuntime->closeActiveChestView();
    pWorldRuntime->closeActiveCorpseView();
}

bool PlayerCommands::useHeldItemOnMember(
    PlayerId player,
    GameplayScreenRuntime &runtime,
    size_t memberIndex,
    bool keepCharacterScreenOpen)
{
    Party *pParty = party(player);

    if (pParty == nullptr)
    {
        return false;
    }

    note(PlayerCommandKind::UseHeldItem);
    const ActingPartyScope acting(m_session, player, pParty);
    return m_session.gameplayItemService().tryUseHeldItemOnPartyMember(runtime, memberIndex, keepCharacterScreenOpen);
}
}
