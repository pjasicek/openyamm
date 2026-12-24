#include "game/gameplay/GameplayInteractionController.h"
#include "engine/Localization.h"

#include "game/ui/GameplayFormationBuilder.h"
#include "game/ui/GameplayMenuRing.h"
#include "game/ui/GameplayModalOverlays.h"
#include "game/ui/GameplayPetHud.h"
#include "game/ui/GameplaySoloBarSelector.h"
#include "game/ui/GameplayQuickItems.h"
#include "game/gameplay/GameplayHudInputController.h"

#include "game/gameplay/GameplayHeldItemController.h"
#include "game/gameplay/GameplayFxService.h"
#include "game/audio/GameAudioSystem.h"
#include "game/gameplay/ClassAbilityLooks.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/MeleeContactEffects.h"
#include "game/items/ItemEnchantRuntime.h"
#include "game/party/BattleOrders.h"
#include "game/rules/SoloTalents.h"
#include "game/gameplay/GameplayInputController.h"
#include "game/gameplay/GameplayInputFrame.h"
#include "game/gameplay/GameplayScreenRuntime.h"
#include "game/gameplay/GameplaySpellActionController.h"
#include "game/gameplay/GameplaySpellService.h"
#include "game/gameplay/GameplayWorldItemInteraction.h"
#include "game/gameplay/GameplayWorldItemPolicy.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/gameplay/PlayerCommands.h"
#include "game/gameplay/SummonerPetLooks.h"
#include "game/gameplay/SummonerPetRuntime.h"
#include "game/gameplay/TurnBasedCombatRuntime.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/events/ScriptedEventProgram.h"
#include "game/items/ItemRuntime.h"
#include "game/party/SpellIds.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/GameRules.h"
#include "game/rules/ItemRules.h"
#include "game/tables/ItemTable.h"
#include "game/tables/MonsterTable.h"
#include "game/gameplay/ActorNameText.h"

#include <SDL3/SDL_timer.h>

#include <algorithm>
#include <array>
#include <numbers>
#include <chrono>
#include <functional>
#include <sstream>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr float ActorHoverStatusDistance = 8192.0f;
// The pad's pet buttons act on a hold once held this long (GAMEPAD.md).
constexpr uint64_t PetPadHoldMilliseconds = 450;
// A hovered item within reach reads "Get <name>", as the native status bar does (depth 0x200).
constexpr float WorldItemGetStatusDistance = 512.0f;
constexpr uint64_t HoverInspectRefreshNanoseconds = 33 * 1000 * 1000;
constexpr uint64_t ContextActionDirectionRefreshNanoseconds = 33 * 1000 * 1000;
constexpr uint64_t ContextActionRefreshNanoseconds = 250 * 1000 * 1000;
constexpr uint64_t ContextActionIdleRetryNanoseconds = 1000 * 1000 * 1000;
constexpr uint64_t KeyboardInteractionFirstRepeatNanoseconds = 500 * 1000 * 1000;
constexpr uint64_t KeyboardInteractionRepeatNanoseconds = 67 * 1000 * 1000;
// One turn of the mouse wheel is several steps: a solo run's weapon cycling takes them as one.
constexpr uint64_t WeaponCycleGuardNanoseconds = 250 * 1000 * 1000;
constexpr float ContextActionRayOriginChangeThresholdSquared = 4.0f;
constexpr float ContextActionRayDirectionChangeThresholdSquared = 0.000001f;
constexpr uint32_t ArrowProjectileObjectId = 545;
constexpr uint32_t FireArrowProjectileObjectId = 550;
constexpr uint32_t ThrowingDaggerProjectileObjectId = 307;
constexpr uint32_t ThrowingAxeProjectileObjectId = 309;
constexpr uint32_t BlasterProjectileObjectId = 555;

// A pet order heard as it is given (docs/plans/SUMMONER_IMPLEMENTATION.md phase 6): the interface's tick, Recall's
// own call, and for Attack the first living pet's own attack cry (its monster's), where it stands. A refused order
// (no pets, no target, Recall cooling down) makes no sound beyond its status line.
void acknowledgePetCommand(
    GameplayScreenRuntime &runtime,
    const IGameplayWorldRuntime &world,
    std::optional<PetCommand> command,
    bool given)
{
    GameAudioSystem *pAudio = runtime.audioSystem();
    const Party *pParty = world.party();

    if (!given || pAudio == nullptr || pParty == nullptr)
    {
        return;
    }

    pAudio->playCommonSound(SoundId::ClickIn, GameAudioSystem::PlaybackGroup::Ui);

    if (command == PetCommand::Recall)
    {
        pAudio->playSound(SummonerPetLooks::RecallSoundId, GameAudioSystem::PlaybackGroup::Ui);
        return;
    }

    const MonsterTable *pMonsterTable = world.monsterTable();

    if (command != PetCommand::Attack || pMonsterTable == nullptr)
    {
        return;
    }

    std::vector<GameplayPetBodyState> bodies;
    world.collectPetBodies(bodies);

    for (const SummonedPet &pet : pParty->summonedPets())
    {
        const auto body = std::find_if(bodies.begin(), bodies.end(),
            [&pet](const GameplayPetBodyState &candidate) { return candidate.actorId == pet.bodyActorId; });
        const MonsterTable::MonsterStatsEntry *pStats = pMonsterTable->findStatsById(pet.monsterId);

        if (body != bodies.end() && !body->dead && pStats != nullptr && pStats->attackSoundId != 0)
        {
            pAudio->playSound(pStats->attackSoundId, GameAudioSystem::PlaybackGroup::World,
                GameAudioSystem::WorldPosition{body->x, body->y, body->z + 64.0f});
            return;
        }
    }
}

// The pick a Use (and the smart click's choice) acts on: it looks through decorations without an event.
GameplayWorldPickRequest usePickRequest(const GameplayWorldPickRequest &request)
{
    GameplayWorldPickRequest useRequest = request;
    useRequest.ignoreDecorationsWithoutEvent = true;
    return useRequest;
}

// How far a click reaches: the crosshair's (keyboard) depth or the cursor's (mouse) depth, as the settings clamp them.
float hoverInteractionDepth(const GameSettings &settings, bool crosshair)
{
    const int configuredDepth = crosshair ? settings.keyboardInteractionDepth : settings.mouseInteractionDepth;
    return static_cast<float>(std::clamp(configuredDepth, 32, 4096));
}

// "Orange Barrel (+2 Intellect)", "Drink from the Fountain (+50 Might (Temporary))": the effect of the hovered event
// once the party has the autonote recording it.
void appendLearnedEventEffect(
    GameplayHoverStatusPayload &payload,
    const IGameplayWorldRuntime &worldRuntime,
    const GameplayScreenRuntime *pScreenRuntime)
{
    const std::optional<GameplayEventTargetHit> &eventTarget = payload.worldHit.eventTarget;

    if (pScreenRuntime == nullptr || !eventTarget || eventTarget->nameEventId == 0
        || !payload.eventTargetStatusText || payload.eventTargetStatusText->empty())
    {
        return;
    }

    const std::optional<ScriptedEventProgram> *pProgram = eventTarget->nameEventIsLocal
        ? worldRuntime.localEventProgram()
        : worldRuntime.globalEventProgram();

    if (pProgram == nullptr || !*pProgram)
    {
        return;
    }

    const std::optional<ScriptedEventProgram::LearnedEffect> effect =
        (*pProgram)->learnedEffect(eventTarget->nameEventId);

    if (effect && pScreenRuntime->isAutonoteUnlocked(effect->autonoteId))
    {
        *payload.eventTargetStatusText += " (" + effect->effect + ")";
    }
}

// Names a hovered item as its inventory would: an unidentified item by its class, an enchanted one in full.
void resolveWorldItemHoverName(
    GameplayHoverStatusPayload &payload,
    const IGameplayWorldRuntime &worldRuntime,
    const GameplayScreenRuntime *pScreenRuntime)
{
    std::optional<GameplayWorldItemTargetHit> &worldItem = payload.worldHit.worldItem;

    if (pScreenRuntime == nullptr || payload.worldHit.kind != GameplayWorldHitKind::WorldItem || !worldItem)
    {
        return;
    }

    const ItemTable *pItemTable = pScreenRuntime->itemTable();
    GameplayWorldItemInspectState itemState = {};

    if (pItemTable == nullptr || !worldRuntime.worldItemInspectState(worldItem->worldItemIndex, itemState))
    {
        return;
    }

    const ItemDefinition *pItemDefinition = pItemTable->get(itemState.item.objectDescriptionId);

    if (pItemDefinition != nullptr)
    {
        worldItem->displayName = ItemRuntime::displayName(
            itemState.item,
            *pItemDefinition,
            pScreenRuntime->standardItemEnchantTable(),
            pScreenRuntime->specialItemEnchantTable());
    }
}

// Names a hovered ground item above the pointer in the colour the rules give its name (MAW's rarities, none for
// Common), while the status bar names it.
void updateWorldItemHoverLabel(
    GameplayScreenRuntime &runtime,
    const IGameplayWorldRuntime *pWorldRuntime,
    const GameplayInteractionController::HoverStateResult &hover,
    float screenX,
    float screenY)
{
    GameplayWorldItemInspectState itemState = {};

    if (pWorldRuntime == nullptr || hover.hitKind != GameplayWorldHitKind::WorldItem || !hover.worldHit.worldItem
        || hover.statusText.empty() || hover.worldHit.worldItem->displayName.empty()
        || !pWorldRuntime->worldItemInspectState(hover.worldHit.worldItem->worldItemIndex, itemState)
        || itemState.isGold)
    {
        runtime.setWorldItemHoverLabel({}, 0, 0, 0);
        return;
    }

    const std::optional<uint32_t> color = gameRulesFor(runtime.partyReadOnly()).items.nameColor(itemState.item);

    if (!color)
    {
        runtime.setWorldItemHoverLabel({}, 0, 0, 0);
        return;
    }

    const uint32_t colorAbgr = 0xff000000u | ((*color & 0xffu) << 16) | (*color & 0xff00u) | ((*color >> 16) & 0xffu);
    runtime.setWorldItemHoverLabel(
        Engine::localizeKnown(hover.worldHit.worldItem->displayName), colorAbgr, screenX, screenY);
}

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
bool usesMobileGroundTargetConfirm(uint32_t spellId)
{
    return GameplaySpellService::usesGroundTargetMarker(spellId);
}
#endif

bool hasStatusText(const std::optional<std::string> &text)
{
    return text.has_value() && !text->empty();
}

float vecDeltaSquared(const bx::Vec3 &left, const bx::Vec3 &right)
{
    const float deltaX = left.x - right.x;
    const float deltaY = left.y - right.y;
    const float deltaZ = left.z - right.z;

    return deltaX * deltaX + deltaY * deltaY + deltaZ * deltaZ;
}

bool contextActionPickRayOriginChanged(
    const GameplayContextActionState &state,
    const GameplayWorldPickRequest &request)
{
    if (!request.hasRay || !state.hasLastUpdateRay)
    {
        return request.hasRay != state.hasLastUpdateRay;
    }

    return vecDeltaSquared(request.rayOrigin, state.lastUpdateRayOrigin)
        >= ContextActionRayOriginChangeThresholdSquared;
}

bool contextActionPickRayDirectionChanged(
    const GameplayContextActionState &state,
    const GameplayWorldPickRequest &request)
{
    if (!request.hasRay || !state.hasLastUpdateRay)
    {
        return request.hasRay != state.hasLastUpdateRay;
    }

    return vecDeltaSquared(request.rayDirection, state.lastUpdateRayDirection)
        >= ContextActionRayDirectionChangeThresholdSquared;
}

const char *contextActionIconId(GameplayContextActionKind kind)
{
    switch (kind)
    {
    case GameplayContextActionKind::Talk:
        return "context_talk";
    case GameplayContextActionKind::PickUpItem:
        return "context_pickup_item";
    case GameplayContextActionKind::LootCorpse:
        return "context_loot_corpse";
    case GameplayContextActionKind::OpenChest:
        return "context_open_chest";
    case GameplayContextActionKind::EnterHouse:
        return "context_enter_house";
    case GameplayContextActionKind::OpenDoor:
        return "context_open_door";
    case GameplayContextActionKind::PressButton:
        return "context_press_button";
    case GameplayContextActionKind::UseLever:
        return "context_use_lever";
    case GameplayContextActionKind::GenericEvent:
        return "context_generic_event";
    case GameplayContextActionKind::DropHeldItem:
        return "context_drop_item";
    case GameplayContextActionKind::None:
        break;
    }

    return "context_generic_event";
}

std::string contextActionDefaultLabel(GameplayContextActionKind kind)
{
    switch (kind)
    {
    case GameplayContextActionKind::Talk:
        return Engine::tr("Talk");
    case GameplayContextActionKind::PickUpItem:
        return Engine::tr("Pick Up");
    case GameplayContextActionKind::LootCorpse:
        return Engine::tr("Loot");
    case GameplayContextActionKind::OpenChest:
        return Engine::tr("Open Chest");
    case GameplayContextActionKind::EnterHouse:
        return Engine::tr("Enter");
    case GameplayContextActionKind::OpenDoor:
        return Engine::tr("Open Door");
    case GameplayContextActionKind::PressButton:
        return Engine::tr("Press");
    case GameplayContextActionKind::UseLever:
        return Engine::tr("Use Lever");
    case GameplayContextActionKind::GenericEvent:
        return "";
    case GameplayContextActionKind::DropHeldItem:
        return Engine::tr("Drop Item");
    case GameplayContextActionKind::None:
        break;
    }

    return Engine::tr("Use");
}

GameplayContextActionKind contextActionKindFromMetadataKind(const std::string &kind)
{
    if (kind == "open_chest")
    {
        return GameplayContextActionKind::OpenChest;
    }

    if (kind == "enter_house" || kind == "enter_dungeon" || kind == "leave_dungeon"
        || kind == "passage" || kind == "travel" || kind == "teleport")
    {
        return GameplayContextActionKind::EnterHouse;
    }

    if (kind == "open_door")
    {
        return GameplayContextActionKind::OpenDoor;
    }

    if (kind == "press_button")
    {
        return GameplayContextActionKind::PressButton;
    }

    if (kind == "use_lever" || kind == "use_switch" || kind == "use_elevator" || kind == "use_pedestal")
    {
        return GameplayContextActionKind::UseLever;
    }

    return GameplayContextActionKind::GenericEvent;
}

std::string contextActionIconIdFromMetadataKind(const std::string &kind, GameplayContextActionKind fallbackKind)
{
    if (kind.empty())
    {
        return contextActionIconId(fallbackKind);
    }

    return "context_" + kind;
}

std::string contextActionDefaultLabelFromMetadata(
    const GameplayEventTargetContextActionMetadata &metadata,
    GameplayContextActionKind actionKind)
{
    if (metadata.targetName && !metadata.targetName->empty())
    {
        return *metadata.targetName;
    }

    if (metadata.kind == "leave_dungeon")
    {
        return Engine::tr("Exit");
    }

    if (metadata.kind == "travel")
    {
        return Engine::tr("Travel");
    }

    if (metadata.kind == "passage")
    {
        return Engine::tr("Passage");
    }

    if (metadata.kind == "teleport")
    {
        return Engine::tr("Teleport");
    }

    if (metadata.kind == "use_switch")
    {
        return Engine::tr("Use Switch");
    }

    if (metadata.kind == "use_elevator")
    {
        return Engine::tr("Use Elevator");
    }

    if (metadata.kind == "use_pedestal")
    {
        return Engine::tr("Use Pedestal");
    }

    if (metadata.kind == "fountain")
    {
        return Engine::tr("Fountain");
    }

    if (metadata.kind == "well")
    {
        return Engine::tr("Well");
    }

    if (metadata.kind == "shrine")
    {
        return Engine::tr("Shrine");
    }

    if (metadata.kind == "obelisk")
    {
        return Engine::tr("Obelisk");
    }

    if (metadata.kind == "boost")
    {
        return Engine::tr("Boost");
    }

    if (metadata.kind == "read")
    {
        return Engine::tr("Read");
    }

    if (metadata.kind == "secret_event")
    {
        return "???";
    }

    if (metadata.kind == "generic_event")
    {
        return "";
    }

    return contextActionDefaultLabel(actionKind);
}

std::string contextActionLabelWithName(const std::string &verb, const std::string &name)
{
    if (name.empty())
    {
        return verb;
    }

    return Engine::tr("{action} ({target})", {{"action", verb}, {"target", name}});
}

GameplayContextActionKind classifyEventTargetContextAction(const GameplayWorldHit &hit)
{
    if (!hit.eventTarget)
    {
        return GameplayContextActionKind::GenericEvent;
    }

    if (hit.eventTarget->contextActionMetadata)
    {
        return contextActionKindFromMetadataKind(hit.eventTarget->contextActionMetadata->kind);
    }

    if (!hit.eventTarget->openedChestIds.empty())
    {
        return GameplayContextActionKind::OpenChest;
    }

    if (hit.eventTarget->targetKind == GameplayWorldEventTargetKind::Mechanism)
    {
        return GameplayContextActionKind::UseLever;
    }

    return GameplayContextActionKind::GenericEvent;
}

std::optional<GameplayContextAction> buildContextAction(
    IGameplayWorldRuntime &worldRuntime,
    const GameplayWorldHit &hit,
    const std::optional<std::string> &eventTargetStatusText)
{
    if (!hit.hasHit || !worldRuntime.canActivateWorldHit(hit, GameplayInteractionMethod::Keyboard))
    {
        return std::nullopt;
    }

    GameplayContextAction action = {};
    action.worldHit = hit;

    if (hit.kind == GameplayWorldHitKind::Actor && hit.actor)
    {
        GameplayRuntimeActorState actorState = {};
        const bool hasActorState = worldRuntime.actorRuntimeState(hit.actor->actorIndex, actorState);
        action.kind = hasActorState && actorState.isDead
            ? GameplayContextActionKind::LootCorpse
            : GameplayContextActionKind::Talk;
        if (action.kind == GameplayContextActionKind::Talk)
        {
            action.label = !hit.actor->displayName.empty()
                ? localizedActorName(hit.actor->displayName)
                : contextActionDefaultLabel(action.kind);
        }
        else
        {
            action.label = contextActionLabelWithName(
                contextActionDefaultLabel(action.kind), localizedActorName(hit.actor->displayName));
        }
    }
    else if (hit.kind == GameplayWorldHitKind::WorldItem && hit.worldItem)
    {
        action.kind = GameplayContextActionKind::PickUpItem;
        action.label =
            contextActionLabelWithName(Engine::tr("Pick"), Engine::localizeKnown(hit.worldItem->displayName));
    }
    else if (hit.kind == GameplayWorldHitKind::Chest && hit.container)
    {
        action.kind = GameplayContextActionKind::OpenChest;
        action.label = contextActionDefaultLabel(action.kind);
    }
    else if (hit.kind == GameplayWorldHitKind::Corpse && hit.container)
    {
        action.kind = GameplayContextActionKind::LootCorpse;
        action.label = contextActionLabelWithName(
            contextActionDefaultLabel(action.kind), Engine::localizeKnown(hit.container->displayName));
    }
    else if (hit.kind == GameplayWorldHitKind::EventTarget && hit.eventTarget)
    {
        if (hit.eventTarget->hintOnlyEvent)
        {
            return std::nullopt;
        }

        action.kind = classifyEventTargetContextAction(hit);
        if (hit.eventTarget->contextActionMetadata)
        {
            const GameplayEventTargetContextActionMetadata &metadata = *hit.eventTarget->contextActionMetadata;
            action.label = contextActionDefaultLabelFromMetadata(metadata, action.kind);
            action.iconId = contextActionIconIdFromMetadataKind(metadata.kind, action.kind);
        }
        else
        {
            // In the interface language, as the status bar shows the same text (issue #31, OY-578).
            action.label = hasStatusText(eventTargetStatusText)
                ? Engine::localize(*eventTargetStatusText)
                : (!hit.eventTarget->name.empty()
                    ? Engine::localize(hit.eventTarget->name)
                    : contextActionDefaultLabel(action.kind));
        }
    }
    else
    {
        return std::nullopt;
    }

    if (action.iconId.empty())
    {
        action.iconId = contextActionIconId(action.kind);
    }
    return action;
}

void setSingleContextAction(
    GameplayScreenRuntime &runtime,
    const std::optional<GameplayContextAction> &action,
    uint64_t updateTickNanoseconds,
    const GameplayWorldPickRequest &pickRequest)
{
    GameplayContextActionState &state = runtime.contextActionState();
    state = {};
    state.lastUpdateNanoseconds = updateTickNanoseconds;
    state.hasLastUpdateRay = pickRequest.hasRay;

    if (pickRequest.hasRay)
    {
        state.lastUpdateRayOrigin = pickRequest.rayOrigin;
        state.lastUpdateRayDirection = pickRequest.rayDirection;
    }

    if (!action)
    {
        return;
    }

    state.visible = true;
    state.actions.push_back(*action);
    state.primaryIndex = 0;
}

std::string formatFoundItemStatusText(const std::string &itemName)
{
    const std::string resolvedItemName = itemName.empty() ? Engine::tr("item") : itemName;
    return Engine::tr("You found an item ({item})!", {{"item", resolvedItemName}});
}

std::string heldItemDisplayName(const GameplayScreenRuntime &runtime)
{
    const GameplayUiController::HeldInventoryItemState &heldItem = runtime.heldInventoryItem();
    const ItemTable *pItemTable = runtime.itemTable();
    const ItemDefinition *pItemDefinition =
        pItemTable != nullptr ? pItemTable->get(heldItem.item.objectDescriptionId) : nullptr;

    return pItemDefinition != nullptr ? ItemRuntime::displayName(heldItem.item, *pItemDefinition) : "item";
}

void setHeldItemDropContextAction(GameplayScreenRuntime &runtime)
{
    GameplayContextAction action = {};
    action.kind = GameplayContextActionKind::DropHeldItem;
    action.label = Engine::tr("Drop {item}", {{"item", heldItemDisplayName(runtime)}});
    action.iconId = contextActionIconId(action.kind);

    GameplayContextActionState &state = runtime.contextActionState();
    state = {};
    state.visible = true;
    state.actions.push_back(std::move(action));
    state.primaryIndex = 0;
}

bool dropHeldItemToActiveWorld(
    GameplayScreenRuntime &runtime,
    const std::optional<GameplayHeldItemDropRequest> &dropRequest)
{
    GameplayUiController::HeldInventoryItemState &heldItem = runtime.heldInventoryItem();

    if (!heldItem.active || !dropRequest)
    {
        return false;
    }

    const std::string itemName = heldItemDisplayName(runtime);
    IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();
    const ItemTable *pItemTable = runtime.itemTable();
    const ItemDefinition *pItemDefinition =
        pItemTable != nullptr ? pItemTable->get(heldItem.item.objectDescriptionId) : nullptr;

    const bool droppable = pItemDefinition == nullptr
        || gameRulesFor(runtime.partyReadOnly()).items.canDropToWorld(heldItem.item, *pItemDefinition);

    if (pWorldRuntime == nullptr || !droppable)
    {
        runtime.setStatusBarEvent(Engine::tr("Can't drop {item}", {{"item", itemName}}));
        return false;
    }

    GameplayHeldItemDropRequest resolvedDropRequest = *dropRequest;
    resolvedDropRequest.item = heldItem.item;

    if (!pWorldRuntime->dropHeldItemToWorld(resolvedDropRequest))
    {
        runtime.setStatusBarEvent(Engine::tr("Can't drop {item}", {{"item", itemName}}));
        return false;
    }

    runtime.setStatusBarEvent(Engine::tr("Dropped {item}", {{"item", itemName}}));
    GameplayHeldItemController::clearHeldInventoryItem(heldItem);
    if (Party *pParty = runtime.party())
    {
        pParty->clearHeldItemForQueries();
    }
    return true;
}

std::string worldItemDisplayName(
    const GameplayWorldItemInspectState &worldItemState,
    const ItemTable *pItemTable)
{
    const ItemDefinition *pItemDefinition =
        pItemTable != nullptr ? pItemTable->get(worldItemState.item.objectDescriptionId) : nullptr;

    return pItemDefinition != nullptr ? ItemRuntime::foundItemName(*pItemDefinition) : Engine::tr("item");
}

bool canStoreWorldItemInInventory(
    Party &party,
    const InventoryItem &item,
    const ItemTable *pItemTable)
{
    const Party::Snapshot snapshot = party.snapshot();
    const ScopedGameplayDebugTraceSuppression traceSuppression;
    const bool canStore = storePickedUpItem(party, item, pItemTable).has_value();
    party.restoreSnapshot(snapshot);
    return canStore;
}

void recordWorldItemActivationResult(
    IGameplayWorldRuntime &worldRuntime,
    const std::string &result)
{
    EventRuntimeState *pEventRuntimeState = worldRuntime.eventRuntimeState();

    if (pEventRuntimeState != nullptr)
    {
        pEventRuntimeState->lastActivationResult = result;
    }
}

std::string gameplayTraceWorldContext(const IGameplayWorldRuntime *pWorldRuntime)
{
    if (pWorldRuntime == nullptr)
    {
        return {};
    }

    std::ostringstream out;
    out << " map=\"" << pWorldRuntime->mapName() << "\""
        << " scene_kind=" << (pWorldRuntime->isIndoorMap() ? "indoor" : "outdoor")
        << " party=(" << pWorldRuntime->partyX()
        << "," << pWorldRuntime->partyY()
        << "," << pWorldRuntime->partyFootZ() << ")"
        << " yaw=" << pWorldRuntime->gameplayCameraYawRadians()
        << " pitch=" << pWorldRuntime->gameplayCameraPitchRadians();
    return out.str();
}

// Where a lying item would go for the party now: its gold, the bags, the hand, or nowhere (bags full, hand taken).
GameplayWorldItemPickupDecision decideWorldItemPickup(
    GameplayScreenRuntime &runtime,
    Party &party,
    const GameplayWorldItemInspectState &worldItemState,
    bool &canStoreInInventory)
{
    canStoreInInventory =
        !worldItemState.isGold && canStoreWorldItemInInventory(party, worldItemState.item, runtime.itemTable());
    return GameplayWorldItemInteraction::decidePickupDestination(
        GameplayWorldItemPickupDecisionInput{
            .isGold = worldItemState.isGold,
            .goldAmount = worldItemState.goldAmount,
            .canStoreInInventory = canStoreInInventory,
            .heldItemActive = runtime.heldInventoryItem().active,
        });
}

// What the player is told of a find: the text, the sound, the finder's words.
void announceFoundGold(GameplayScreenRuntime &runtime, IGameplayWorldRuntime &worldRuntime, const FoundGold &foundGold)
{
    if (Party *pParty = runtime.party())
    {
        pParty->requestSound(SoundId::Gold);
    }

    runtime.setStatusBarEvent(foundGoldStatusText(foundGold));
    recordWorldItemActivationResult(worldRuntime, "picked up " + std::to_string(foundGold.partyAmount) + " gold");
}

void announceFoundItem(
    GameplayScreenRuntime &runtime,
    IGameplayWorldRuntime &worldRuntime,
    const std::string &itemName,
    size_t memberIndex,
    bool inHand)
{
    if (Party *pParty = runtime.party())
    {
        pParty->requestSound(SoundId::Gold);
    }

    runtime.playSpeechReaction(memberIndex, SpeechId::FoundItem, true);
    runtime.setStatusBarEvent(formatFoundItemStatusText(itemName));
    recordWorldItemActivationResult(worldRuntime, "picked up " + itemName + (inHand ? " into hand" : ""));
}

// The taken item to the party: its gold counted, the item into the bags or the hand.
bool giveTakenWorldItem(
    GameplayScreenRuntime &runtime,
    IGameplayWorldRuntime &worldRuntime,
    const GameplayWorldItemInspectState &removedItemState,
    const GameplayWorldItemPickupDecision &pickupDecision)
{
    Party *pParty = runtime.party();

    if (pParty == nullptr)
    {
        return false;
    }

    GameplayUiController::HeldInventoryItemState &heldItem = runtime.heldInventoryItem();

    if (pickupDecision.destination == GameplayWorldItemPickupDestination::Gold)
    {
        const FoundGold foundGold = resolveFoundGold(
            static_cast<uint32_t>(std::max(0, pickupDecision.goldAmount)),
            worldRuntime.eventRuntimeState(),
            pParty);
        creditFoundGold(
            *pParty,
            static_cast<int>(foundGold.partyAmount),
            GoldReason::LootGround,
            worldRuntime.eventRuntimeState());
        announceFoundGold(runtime, worldRuntime, foundGold);
        return true;
    }

    InventoryItem pickedUp = removedItemState.item;
    pickedUp.rulesetFields.lootFiltered = 0;
    const std::string itemName = worldItemDisplayName(removedItemState, runtime.itemTable());

    if (pickupDecision.destination == GameplayWorldItemPickupDestination::Inventory)
    {
        const std::optional<StoredPickup> stored =
            storePickedUpItem(*pParty, pickedUp, runtime.itemTable());

        if (!stored)
        {
            return false;
        }

        GAMEPLAY_DEBUG_TRACE(
            "item_received destination=inventory source=world_item item_id="
            + std::to_string(removedItemState.item.objectDescriptionId)
            + gameplayDebugTraceItemSummary(removedItemState.item.objectDescriptionId, runtime.itemTable())
            + " member_index=" + std::to_string(stored->memberIndex));
        announceFoundItem(runtime, worldRuntime, itemName, stored->memberIndex, false);
        return true;
    }

    GameplayHeldItemController::setHeldInventoryItem(heldItem, pickedUp);
    pParty->setHeldItemForQueries(pickedUp);
    GAMEPLAY_DEBUG_TRACE(
        "item_received destination=held source=world_item item_id="
        + std::to_string(removedItemState.item.objectDescriptionId)
        + gameplayDebugTraceItemSummary(removedItemState.item.objectDescriptionId, runtime.itemTable()));
    announceFoundItem(runtime, worldRuntime, itemName, pParty->activeMemberIndex(), true);
    return true;
}

bool tryActivateWorldItem(
    GameplayScreenRuntime &runtime,
    IGameplayWorldRuntime &worldRuntime,
    size_t worldItemIndex)
{
    Party *pParty = runtime.party();

    if (pParty == nullptr)
    {
        return false;
    }

    GameplayWorldItemInspectState worldItemState = {};

    if (!worldRuntime.worldItemInspectState(worldItemIndex, worldItemState))
    {
        return false;
    }

    bool canStoreInInventory = false;
    const GameplayWorldItemPickupDecision pickupDecision =
        decideWorldItemPickup(runtime, *pParty, worldItemState, canStoreInInventory);

    if (pickupDecision.destination == GameplayWorldItemPickupDestination::None)
    {
        if (!worldItemState.isGold && !canStoreInInventory && runtime.heldInventoryItem().active)
        {
            runtime.setStatusBarEvent(Engine::tr("Pack is Full!"));
            runtime.playSpeechReaction(pParty->activeMemberIndex(), SpeechId::InventoryRoom, true);
        }

        return false;
    }

    // A guest's game asks the host for the item, whose world it lies in: the host gives it to this game's party, or
    // does nothing when another player was quicker.
    if (IPlayerCommandRemote *pRemote = runtime.playerCommands().remote(); pRemote != nullptr)
    {
        const std::optional<uint32_t> itemKey = worldRuntime.worldItemKey(worldItemIndex);

        if (!itemKey)
        {
            return false;
        }

        pRemote->takeWorldItem(*itemKey);
        return true;
    }

    GameplayWorldItemInspectState removedItemState = {};

    if (!worldRuntime.takeWorldItemInspectState(worldItemIndex, removedItemState))
    {
        return false;
    }

    return giveTakenWorldItem(runtime, worldRuntime, removedItemState, pickupDecision);
}

bool tryActivateWorldHit(
    GameplayScreenRuntime *pRuntime,
    IGameplayWorldRuntime *pWorldRuntime,
    const GameplayWorldHit &hit,
    GameplayInteractionMethod interactionMethod)
{
    if (pWorldRuntime == nullptr || !pWorldRuntime->canActivateWorldHit(hit, interactionMethod))
    {
        GAMEPLAY_DEBUG_TRACE(
            "interact method="
            + std::string(interactionMethod == GameplayInteractionMethod::Keyboard ? "keyboard" : "mouse")
            + gameplayTraceWorldContext(pWorldRuntime)
            + " can_activate=false "
            + gameplayDebugTraceWorldHitSummary(hit));
        return false;
    }

    GAMEPLAY_DEBUG_TRACE(
        "interact method="
        + std::string(interactionMethod == GameplayInteractionMethod::Keyboard ? "keyboard" : "mouse")
        + gameplayTraceWorldContext(pWorldRuntime)
        + " can_activate=true "
        + gameplayDebugTraceWorldHitSummary(hit));

    if (hit.kind == GameplayWorldHitKind::WorldItem && hit.worldItem)
    {
        if (pWorldRuntime->hasCustomWorldItemActivation(hit.worldItem->worldItemIndex))
        {
            return pWorldRuntime->activateCustomWorldItem(hit.worldItem->worldItemIndex);
        }

        return pRuntime != nullptr
            && tryActivateWorldItem(*pRuntime, *pWorldRuntime, hit.worldItem->worldItemIndex);
    }

    return pRuntime != nullptr && pRuntime->playerCommands().activateWorldHit(LocalPlayer, hit);
}

void clearWorldHover(IGameplayWorldRuntime *pWorldRuntime)
{
    if (pWorldRuntime != nullptr)
    {
        pWorldRuntime->clearWorldHover();
    }
}

void refreshWorldHover(
    const GameplayInteractionController::HoverStateInput &input,
    IGameplayWorldRuntime *pWorldRuntime)
{
    if (pWorldRuntime != nullptr)
    {
        pWorldRuntime->refreshWorldHover(input.hoverRequest);
    }
}

uint32_t partyAttackRandomSeed()
{
    const std::chrono::steady_clock::time_point now = std::chrono::steady_clock::now();
    return uint32_t(std::chrono::duration_cast<std::chrono::milliseconds>(now.time_since_epoch()).count());
}

uint32_t interactionRandomSeed(uint32_t salt)
{
    const std::chrono::steady_clock::time_point now = std::chrono::steady_clock::now();
    const uint64_t ticks = static_cast<uint64_t>(
        std::chrono::duration_cast<std::chrono::nanoseconds>(now.time_since_epoch()).count());
    return static_cast<uint32_t>((ticks >> 32u) ^ ticks ^ salt);
}

GameplayActionController::WorldPoint toActionWorldPoint(const GameplayWorldPoint &point)
{
    return GameplayActionController::WorldPoint{
        .x = point.x,
        .y = point.y,
        .z = point.z,
    };
}

std::optional<GameplayActionController::WorldPoint> partyRangedTargetFromWorldHit(const GameplayWorldHit &hit)
{
    if (!hit.hasHit)
    {
        return std::nullopt;
    }

    switch (hit.kind)
    {
        case GameplayWorldHitKind::WorldItem:
            if (hit.worldItem)
            {
                return GameplayActionController::WorldPoint{
                    .x = hit.worldItem->hitPoint.x,
                    .y = hit.worldItem->hitPoint.y,
                    .z = hit.worldItem->hitPoint.z,
                };
            }
            break;
        case GameplayWorldHitKind::EventTarget:
            if (hit.eventTarget)
            {
                return GameplayActionController::WorldPoint{
                    .x = hit.eventTarget->hitPoint.x,
                    .y = hit.eventTarget->hitPoint.y,
                    .z = hit.eventTarget->hitPoint.z,
                };
            }
            break;
        case GameplayWorldHitKind::Object:
            if (hit.object)
            {
                return GameplayActionController::WorldPoint{
                    .x = hit.object->hitPoint.x,
                    .y = hit.object->hitPoint.y,
                    .z = hit.object->hitPoint.z,
                };
            }
            break;
        case GameplayWorldHitKind::Ground:
            if (hit.ground && hit.ground->isValid)
            {
                return GameplayActionController::WorldPoint{
                    .x = hit.ground->worldPoint.x,
                    .y = hit.ground->worldPoint.y,
                    .z = hit.ground->worldPoint.z,
                };
            }
            break;
        case GameplayWorldHitKind::Actor:
        case GameplayWorldHitKind::Chest:
        case GameplayWorldHitKind::Corpse:
        case GameplayWorldHitKind::None:
        default:
            break;
    }

    return std::nullopt;
}

GameplaySpellActionController::TargetQueries buildSpellActionTargetQueries(
    GameplayScreenState &screenState,
    const GameplayInputFrame &input)
{
    const GameplayScreenState::GameplayMouseLookState &mouseLookState = screenState.gameplayMouseLookState();

    GameplaySpellActionController::TargetQueries targetQueries = {};
    targetQueries.useCrosshairTarget =
        mouseLookState.mouseLookActive
        && !mouseLookState.cursorModeActive
        && input.screenWidth > 0
        && input.screenHeight > 0;
    targetQueries.cursorX = input.pointerX;
    targetQueries.cursorY = input.pointerY;
    targetQueries.screenWidth = static_cast<float>(input.screenWidth);
    targetQueries.screenHeight = static_cast<float>(input.screenHeight);
    return targetQueries;
}

// The member's attack recovery in real seconds: the profile's, or the rules' own when they
// decide it (MAW: weapon delay, speed, Haste), in the original's ticks (128 per 2.13 s of real time, as MawCombatRules
// turns them into seconds).
float attackRecoverySeconds(GameplayScreenRuntime &runtime, const Party *pParty, const Character &member,
    CharacterAttackMode mode)
{
    const CharacterAttackProfile profile = GameMechanics::buildCharacterAttackProfile(member, runtime.itemTable(),
        runtime.spellTable(), characterAttackTuningFromSettings(runtime.settingsSnapshot()));
    float seconds = mode == CharacterAttackMode::Melee ? profile.meleeRecoverySeconds : profile.rangedRecoverySeconds;
    if (runtime.itemTable() != nullptr)
    {
        if (const std::optional<int> ticks = gameRulesFor(pParty).combat.characterAttackRecoveryTicks(member, mode,
                *runtime.itemTable(), runtime.standardItemEnchantTable(), runtime.specialItemEnchantTable()))
        {
            constexpr float RealtimeSecondsPerTick = 2.133333333333333f / 128.0f;
            seconds = float(*ticks) * RealtimeSecondsPerTick;
        }
    }
    return seconds;
}

// A first-person hero shoots at any range with the bow swapped in or an archer's empty main hand.
bool soloBowDrawn(GameplayScreenRuntime &runtime, const Character *pMember)
{
    const bool archer = pMember != nullptr && pMember->equipment.bow != 0 && !pMember->equipmentRuntime.bow.broken
        && (pMember->equipment.mainHand == 0 || pMember->equipmentRuntime.mainHand.broken);
    return runtime.firstPersonHero() && (runtime.viewModelLink().bowSelected || archer);
}

// Whether a solo dragon's attack press shows the breath rather than the claws: it can breathe and its target is out of
// claw reach, as executePartyAttack decides at the release (choosePartyAttackMode). Only what the forelegs play
// depends on it; the rules decide again at the release.
bool soloDragonBreathes(IGameplayWorldRuntime &world, const Party &party, const Character &member,
    const CharacterAttackProfile &profile, const GameplayWorldHit &attackHit,
    const GameplayWorldPickRequest &pickRequest)
{
    if (!gameRulesFor(&party).classes.isDragon(member) || !profile.hasDragonBreath
        || !profile.rangedAttackBonus.has_value())
    {
        return false;
    }
    const std::optional<size_t> directActor = attackHit.kind == GameplayWorldHitKind::Actor && attackHit.actor
        ? std::optional<size_t>(attackHit.actor->actorIndex) : std::nullopt;
    return !GameplayActionController::partyAttackTargetInMeleeReach(
        world, world.buildPartyAttackFrameInput(pickRequest), directActor);
}

// A world target under the crosshair a party attack may damage: a face or BModel (Surface), or a decoration (Entity).
struct AttackHitWorldTarget
{
    std::optional<size_t> bModelIndex;
    std::optional<size_t> entityIndex;
    float distance = 0.0f;
};

AttackHitWorldTarget attackHitWorldTarget(const GameplayWorldHit &hit)
{
    AttackHitWorldTarget target;
    if (hit.kind != GameplayWorldHitKind::EventTarget || !hit.eventTarget)
    {
        return target;
    }
    if (hit.eventTarget->targetKind == GameplayWorldEventTargetKind::Surface)
    {
        target.bModelIndex = hit.eventTarget->targetIndex;
    }
    else if (hit.eventTarget->targetKind == GameplayWorldEventTargetKind::Entity)
    {
        target.entityIndex = hit.eventTarget->targetIndex;
    }
    if (target.bModelIndex || target.entityIndex)
    {
        target.distance = hit.eventTarget->distance;
    }
    return target;
}

// The spell a solo Attack pressed now casts by the member's battle orders, at the target the release would meet
// (GameplayActionController::attackOrderSpell): the view model shows that cast from the press, else the swing or shot.
// The orders decide again at the release.
std::optional<std::string> soloPressOrderSpell(GameplayScreenRuntime &runtime, GameplaySpellService &spellService,
    IGameplayWorldRuntime &world, const GameplayWorldHit &attackHit, const GameplayWorldPickRequest &pickRequest,
    std::optional<size_t> &targetActorIndex)
{
    Party *pParty = world.party();
    const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (pMember == nullptr)
    {
        return std::nullopt;
    }
    const GameplayPartyAttackFrameInput input = world.buildPartyAttackFrameInput(pickRequest);
    const AttackHitWorldTarget worldTarget = attackHitWorldTarget(attackHit);
    GameplayActionController::PartyAttackConfig config;
    config.pRuntime = &runtime;
    config.pSpellService = &spellService;
    config.pWorldRuntime = &world;
    config.pParty = pParty;
    config.pItemTable = runtime.itemTable();
    config.pSpellTable = runtime.spellTable();
    config.directTargetActorIndex = attackHit.kind == GameplayWorldHitKind::Actor && attackHit.actor
        ? std::optional<size_t>(attackHit.actor->actorIndex) : std::nullopt;
    config.directTargetBModelIndex = worldTarget.bModelIndex;
    config.directTargetEntityIndex = worldTarget.entityIndex;
    config.directWorldTargetDistance = worldTarget.distance;
    config.partyPosition = {input.partyPosition.x, input.partyPosition.y, input.partyPosition.z};
    config.fallbackQuery = input.fallbackQuery;
    // A ready talent order above the spell keeps the swing or shot: the talent lands at its blow.
    if (runtime.soloTalents() && !runtime.turnBasedCombatRuntime().active())
    {
        config.useTalentOrder = [pMember](const std::string &talentId)
        {
            return talentReady(soloTalentTable(), *pMember, talentId);
        };
    }
    return GameplayActionController::attackOrderSpell(config, targetActorIndex);
}

// A solo run's talent blow (docs/solo_action/TALENTS.md): a set target, a share of the damage, an extra blow without
// sound or recovery, a shot.
std::vector<size_t> collectTalentTargets(IGameplayWorldRuntime &world, const GameplayPartyAttackFrameInput &attackInput,
    float reach, float arcDegrees, size_t maxCount);

struct TalentBlow
{
    std::optional<size_t> actorIndex;
    float share = 1.0f;
    bool extra = false;
    bool shot = false;
    // Multishot's fan: the arrows of one shot and the arc they spread over (radians, the whole width).
    uint8_t fanArrows = 0;
    float fanArcRadians = 0.0f;
    // A strike made at its clip's blow: the time the clip took, already part of the member's recovery.
    float recoverySpent = 0.0f;
    // The talent's recovery as a share of an ordinary attack's (TalentDefinition::recovery).
    float recoveryScale = 1.0f;
    // The monster neither flinches nor is knocked back (Sweeping Blows' extra blows, user 2026-11-16).
    bool noHitReaction = false;
    // A Whirlwind spin's blow (PartyAttackConfig::whirlwindSpin): a melee blow whatever the recovery or the arms hold,
    // no action of its own in turn-based combat (the spins are one).
    bool spin = false;
};

// A talent a battle order uses (BattleOrderKind::Talent) where the Attack lands: checked as a press is, but it lands at
// once, since the Attack's own swing or shot (swingShown) already played; recoverySpent is that clip's time.
struct TalentOrderUse
{
    float recoverySpent = 0.0f;
    bool swingShown = false;
};

// The ordinary attack has picked a melee target. Strike the nearest others before it pays recovery.
template <typename StrikeBlow>
void strikeFollowUpTalentBlows(IGameplayWorldRuntime &world, const GameplayPartyAttackFrameInput &attackInput,
    const Character &member, size_t target, StrikeBlow strike)
{
    const int rank = talentRank(member, "sweeping_blows");
    const TalentDefinition *pTalent = rank > 0 ? soloTalentTable().find("sweeping_blows") : nullptr;
    if (pTalent == nullptr)
    {
        return;
    }
    constexpr float MeleeReach = 407.2f;
    const size_t extra = size_t(std::max(1, int(pTalent->perRank) * rank));
    std::vector<size_t> beside = collectTalentTargets(world, attackInput, MeleeReach, pTalent->arc, extra + 1);
    std::erase(beside, target);
    const float share = talentSkillShare(*pTalent, member);
    for (size_t index = 0; index < beside.size() && index < extra; ++index)
    {
        strike(TalentBlow{.actorIndex = beside[index], .share = share, .extra = true, .noHitReaction = true});
    }
}

GameplayActionController::PartyAttackExecutionResult executePartyAttack(
    GameplayScreenRuntime &runtime,
    GameplaySpellService &spellService,
    const GameplayPartyAttackFrameInput &partyAttackInput,
    const GameplayInteractionController::HoverStateInput &standardHoverInput,
    const GameplaySpellActionController::TargetQueries &targetQueries,
    const GameplayActionController::AttackActionDecision &decision,
    const GameplayWorldHit &currentHit,
    bool viewModelSwingShown = false,
    const TalentBlow *pTalentBlow = nullptr,
    const std::function<bool(const std::string &)> &useTalentOrder = {})
{
    if (!partyAttackInput.enabled)
    {
        return {};
    }

    IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();

    if (pWorldRuntime == nullptr)
    {
        return {};
    }

    Party *pParty = pWorldRuntime->party();

    if (pParty == nullptr)
    {
        return {};
    }

    TurnBasedCombatRuntime &turnBasedCombatRuntime = runtime.turnBasedCombatRuntime();
    const bool spin = pTalentBlow != nullptr && pTalentBlow->spin;
    // Whirlwind pays for its spins together. Cleave and Sweeping Blows pay only on the main blow.
    const bool spendsTurn = turnBasedCombatRuntime.active() && !spin && (pTalentBlow == nullptr || !pTalentBlow->extra);
    if (spendsTurn)
    {
        if (turnBasedCombatRuntime.stage() == TurnBasedCombatStage::Movement)
        {
            turnBasedCombatRuntime.finishMovementPhase();
            GAMEPLAY_DEBUG_TRACE("turn_based_attack_finished_movement stage=movement");
            return {};
        }

        // Also makes the member whose turn it is the attacker, whoever the player selected.
        if (!turnBasedCombatRuntime.beginPlayerActionOrFinishMovement(*pParty))
        {
            return {};
        }
    }

    const bool bowDrawn = soloBowDrawn(runtime, pParty->activeMember());
    // A solo run's Chaining Arrows (the talent's id is still piercing_arrows) on an ordinary attack: every arrow of a
    // bow shot (a Master bow's two too) leaps on from the monster it strikes to the nearest others (the rank's count),
    // each within the talent's distance of the one before, at the talent's share.
    uint8_t chainCount = 0;
    float chainShare = 0.0f;
    float chainRadius = 0.0f;
    if (const Character *pShooter = pParty->activeMember();
        pTalentBlow == nullptr && runtime.soloTalents() && pShooter != nullptr
        && (pShooter->equipment.bow != 0 || ClassWeapons::classBlasterInHand(*pShooter, runtime.itemTable())))
    {
        const TalentDefinition *pChaining = soloTalentTable().find("piercing_arrows");
        if (const int rank = talentRank(*pShooter, "piercing_arrows"); pChaining != nullptr && rank > 0)
        {
            chainCount = uint8_t(std::clamp(int(pChaining->perRank) * rank, 0, 16));
            chainShare = talentSkillShare(*pChaining, *pShooter);
            chainRadius = pChaining->distance;
        }
    }

    const std::optional<size_t> directActorIndex = pTalentBlow != nullptr && pTalentBlow->actorIndex
        ? pTalentBlow->actorIndex
        : currentHit.kind == GameplayWorldHitKind::Actor && currentHit.actor
            ? std::optional<size_t>(currentHit.actor->actorIndex)
            : std::nullopt;
    const bool soloAttack = pTalentBlow == nullptr && runtime.soloTalents();
    const auto sweepAround = [&](size_t target)
    {
        strikeFollowUpTalentBlows(*pWorldRuntime, partyAttackInput, *pParty->activeMember(), target,
            [&](const TalentBlow &blow)
            {
                executePartyAttack(runtime, spellService, partyAttackInput, standardHoverInput, targetQueries, decision,
                    GameplayWorldHit{}, false, &blow);
            });
    };

    // Shown in combat messages, in the interface language.
    const std::string directTargetName =
        currentHit.kind == GameplayWorldHitKind::Actor && currentHit.actor
            ? localizedActorName(currentHit.actor->displayName)
            : "";
    const AttackHitWorldTarget worldTarget = attackHitWorldTarget(currentHit);
    const std::optional<GameplayActionController::WorldPoint> hitRangedTarget =
        partyRangedTargetFromWorldHit(currentHit);
    const std::optional<GameplayActionController::WorldPoint> directTargetHitPoint =
        currentHit.kind == GameplayWorldHitKind::Actor && currentHit.actor
            ? std::optional<GameplayActionController::WorldPoint>(
                GameplayActionController::WorldPoint{
                    currentHit.actor->hitPoint.x,
                    currentHit.actor->hitPoint.y,
                    currentHit.actor->hitPoint.z,
                })
            : std::nullopt;

    const GameplayProjectileService *pProjectiles = runtime.soloHud() ? pWorldRuntime->projectileServiceView() : nullptr;
    const uint32_t firstProjectileId = pProjectiles != nullptr ? pProjectiles->nextProjectileId() : 0;
    const GameplayActionController::PartyAttackExecutionResult attackResult =
        runtime.playerCommands().attack(
        LocalPlayer,
        GameplayActionController::PartyAttackConfig{
            .pRuntime = &runtime,
            .pSpellService = &spellService,
            .pWorldRuntime = pWorldRuntime,
            .pParty = pParty,
            .pItemTable = runtime.itemTable(),
            .pSpellTable = runtime.spellTable(),
            .pMonsterTable = runtime.monsterTable(),
            .pMonsterProjectileTable = runtime.monsterProjectileTable(),
            .pSpecialItemEnchantTable = runtime.specialItemEnchantTable(),
            .pMm9HirelingTable = runtime.mm9HirelingTable(),
            .directTargetActorIndex = directActorIndex,
            .directTargetHitPoint = directTargetHitPoint,
            .directTargetBModelIndex = worldTarget.bModelIndex,
            .directTargetEntityIndex = worldTarget.entityIndex,
            .directWorldTargetDistance = worldTarget.distance,
            .directTargetName = directTargetName,
            .partyPosition = toActionWorldPoint(partyAttackInput.partyPosition),
            .rangedSource = toActionWorldPoint(partyAttackInput.rangedSource),
            .rangedRight = toActionWorldPoint(partyAttackInput.rangedRight),
            .defaultRangedTarget = toActionWorldPoint(partyAttackInput.defaultRangedTarget),
            .rayRangedTarget = hitRangedTarget.value_or(toActionWorldPoint(partyAttackInput.rayRangedTarget)),
            .hasRayRangedTarget = hitRangedTarget.has_value() || partyAttackInput.hasRayRangedTarget,
            .fallbackQuery = partyAttackInput.fallbackQuery,
            .worldInspectionRefreshRequest = standardHoverInput.hoverRequest,
            .randomSeed = partyAttackRandomSeed(),
            .arrowProjectileObjectId = ArrowProjectileObjectId,
            .fireArrowProjectileObjectId = FireArrowProjectileObjectId,
            .throwingDaggerProjectileObjectId = ThrowingDaggerProjectileObjectId,
            .throwingAxeProjectileObjectId = ThrowingAxeProjectileObjectId,
            .blasterProjectileObjectId = BlasterProjectileObjectId,
            .pressedThisFrame = decision.pressedThisFrame,
            .targetQueries = targetQueries,
            .blowScreenDirection = viewModelSwingShown ? runtime.viewModelLink().blowDirection : std::nullopt,
            .swingSoundPlayed = viewModelSwingShown,
            .recoverySpentSeconds = viewModelSwingShown ? runtime.viewModelLink().swingWaitSeconds
                : pTalentBlow != nullptr                ? pTalentBlow->recoverySpent
                                                        : 0.0f,
            .talentBlow = pTalentBlow != nullptr,
            .talentShare = pTalentBlow != nullptr ? pTalentBlow->share : 1.0f,
            .talentRecoveryScale = pTalentBlow != nullptr ? pTalentBlow->recoveryScale : 1.0f,
            .talentExtraBlow = pTalentBlow != nullptr && pTalentBlow->extra,
            .talentShot = pTalentBlow != nullptr && pTalentBlow->shot,
            .talentFanArrows = pTalentBlow != nullptr ? pTalentBlow->fanArrows : uint8_t(0),
            .talentFanArcRadians = pTalentBlow != nullptr ? pTalentBlow->fanArcRadians : 0.0f,
            .talentNoHitReaction = pTalentBlow != nullptr && pTalentBlow->noHitReaction,
            .whirlwindSpin = spin,
            .chainCount = chainCount,
            .chainShare = chainShare,
            .chainRadius = chainRadius,
            .preferBow = bowDrawn && !spin,
            .preferMelee = (runtime.firstPersonHero() && !bowDrawn) || spin,
            .useTalentOrder = soloAttack ? useTalentOrder : std::function<bool(const std::string &)>{},
            .sweepAround = soloAttack && !bowDrawn ? sweepAround : std::function<void(size_t)>{},
        });

    if (pProjectiles != nullptr && attackResult.actionPerformed
        && attackResult.attack.mode == CharacterAttackMode::Blaster)
    {
        runtime.fxService().noteBlasterShot(*pWorldRuntime, firstProjectileId);
    }

    // A solo run's ordinary weapon attack shortens the cooldowns that say so (Charge's cooldown_per_attack; a hit's
    // cooldown_per_hit is taken where it lands).
    if (attackResult.actionPerformed && pTalentBlow == nullptr && runtime.soloTalents())
    {
        Character *pAttacker = pParty->member(attackResult.actingMemberIndex);
        if (pAttacker != nullptr && (attackResult.attack.mode == CharacterAttackMode::Melee
                || ClassWeapons::shootsAsBow(*pAttacker, attackResult.attack.mode, runtime.itemTable())))
        {
            shortenTalentCooldowns(soloTalentTable(), *pAttacker, false);
        }
    }
    // The view model shows the action: a swing or cast it already played (or a talent's own clip) needs nothing more.
    if (attackResult.actionPerformed && pTalentBlow == nullptr
        && !(viewModelSwingShown
            && (attackResult.attack.mode == CharacterAttackMode::Melee || runtime.viewModelLink().waitIsCast)))
    {
        const CharacterAttackMode mode = attackResult.attack.mode;
        runtime.noteViewModelAction(mode == CharacterAttackMode::Melee
            ? GameplayScreenRuntime::ViewModelAction::Melee
            : (mode == CharacterAttackMode::None || mode == CharacterAttackMode::Wand
                ? GameplayScreenRuntime::ViewModelAction::Cast : GameplayScreenRuntime::ViewModelAction::Shot));
    }
    if (spendsTurn && attackResult.actionPerformed)
    {
        turnBasedCombatRuntime.applyPlayerAction(
            *pParty,
            attackResult.actingMemberIndex,
            attackResult.attack.recoverySeconds);
    }
    // A member whose battle orders hold passes the turn, as the Pass key does.
    else if (spendsTurn && attackResult.held)
    {
        runtime.passTurnBasedTurn();
    }

    return attackResult;
}

// Effects and the sound of a blink-like move (the monster blink's), from where the party left to where it arrived.
void queueTalentMovePresentation(IGameplayWorldRuntime &world, const std::array<float, 3> &from,
    const std::array<float, 3> &to)
{
    EventRuntimeState *pEvents = world.eventRuntimeState();
    if (pEvents == nullptr)
    {
        return;
    }
    for (const std::array<float, 3> &point : {from, to})
    {
        EventRuntimeState::WorldEffectRequest effect = {};
        effect.id = "openyamm:fx/arcane_pulse";
        effect.position = point;
        pEvents->worldEffectRequests.push_back(std::move(effect));
    }
    EventRuntimeState::PendingSound sound = {};
    // The solo talents' own Blink sound (engine/audio/solo_talents/), the monsters' blink without it.
    sound.soundScope = SoundScope::World;
    sound.soundName = "talent_blink";
    sound.fallbackSoundName = "monster_blink";
    sound.x = int32_t(std::lround(to[0]));
    sound.y = int32_t(std::lround(to[1]));
    sound.z = int32_t(std::lround(to[2]));
    sound.positional = true;
    sound.hasExplicitZ = true;
    pEvents->pendingSounds.push_back(std::move(sound));
}

// Whether either side of a monster whose middle is hidden (a door frame, a corner or a stair's edge before it) is in
// view from the party's chest: lines to points three quarters of its radius left and right of its middle, at its aim
// height and higher up its body.
bool talentTargetSideInSight(const IGameplayWorldRuntime &world, const GameplayWorldPoint &chest,
    const GameplayPartyAttackActorFacts &facts)
{
    const float dx = facts.position.x - chest.x;
    const float dy = facts.position.y - chest.y;
    const float length = std::hypot(dx, dy);
    if (length < 1.0f)
    {
        return true;
    }
    const float offset = float(facts.radius) * 0.75f;
    const float sideX = -dy / length * offset;
    const float sideY = dx / length * offset;
    for (const float height : {facts.targetHeight, float(facts.height) * 0.8f})
    {
        for (const float sign : {-1.0f, 1.0f})
        {
            const GameplayWorldPoint side = {
                facts.position.x + sideX * sign, facts.position.y + sideY * sign, facts.position.z + height};
            if (world.hasClearLineBetween(chest, side))
            {
                return true;
            }
        }
    }
    return false;
}

// The living hostiles a sweeping talent strikes (pickTalentTargets over the world's actors near the party). Every actor
// of the map is looked at, as the Attack's fallback looks: an indoor monster in a sector the party has not stood in
// yet (its AI still asleep) is struck as any other. The line to each is the attack's own (partyAttackActorFacts:
// from the party's chest, at several heights of the monster), not one from the party's feet, which uneven ground
// hides; with its middle hidden, either side of it in view will do.
std::vector<size_t> collectTalentTargets(IGameplayWorldRuntime &world, const GameplayPartyAttackFrameInput &attackInput,
    float reach, float arcDegrees, size_t maxCount)
{
    const GameplayWorldPoint party = attackInput.partyPosition;
    std::vector<TalentTargetCandidate> candidates;
    for (size_t index = 0; index < world.mapActorCount(); ++index)
    {
        GameplayRuntimeActorState state = {};
        if (!world.actorRuntimeState(index, state) || state.isDead || state.isInvisible)
        {
            continue;
        }
        const float edgeDistance = std::max(0.0f,
            std::sqrt((state.preciseX - party.x) * (state.preciseX - party.x)
                + (state.preciseY - party.y) * (state.preciseY - party.y)
                + (state.preciseZ - party.z) * (state.preciseZ - party.z))
                - float(state.radius));
        if (edgeDistance > reach)
        {
            continue;
        }
        const std::optional<GameplayPartyAttackActorFacts> facts = world.partyAttackActorFacts(index, false);
        if (!facts || facts->isDead || facts->currentHp <= 0 || !facts->hostileToParty || facts->isInvisible)
        {
            continue;
        }
        const bool inSight =
            facts->lineOfSightToParty || talentTargetSideInSight(world, attackInput.rangedSource, *facts);
        candidates.push_back({index, facts->position.x, facts->position.y, facts->position.z, float(facts->radius),
            inSight});
    }
    return pickTalentTargets(candidates, party.x, party.y, party.z, world.gameplayCameraYawRadians(), reach, arcDegrees,
        maxCount);
}

// Whirlwind (ClassAbilities.h): the spins due for the member spinning, struck by the game whose player spins, as its
// other blows are (a guest's go to its host the same way). Each strikes every hostile monster within reach all around
// once, at the share of a whole blow; the arms sweep the view and the swirl shows (its swirls keep the spin's sound
// looping, WorldFxSystem). A member who can no longer act (dead, unconscious, asleep, paralysed) stops spinning.
// Turn-based combat strikes every spin left at once as the cast's one action, which then takes the member's melee
// recovery (GameplaySpellService::castSpell leaves the action to this).
void strikeWhirlwindSpins(GameplayScreenRuntime &runtime, GameplaySpellService &spellService,
    const GameplayInteractionController::HoverStateInput &standardHoverInput,
    const GameplaySpellActionController::TargetQueries &targetQueries, const GameplayWorldPickRequest &pickRequest)
{
    IGameplayWorldRuntime *pWorld = runtime.worldRuntime();
    Party *pParty = pWorld != nullptr ? pWorld->party() : nullptr;
    Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;

    if (pMember == nullptr || pMember->classAbilities.whirlwindSpinsLeft == 0)
    {
        return;
    }

    if (!GameMechanics::canAct(*pMember))
    {
        pMember->classAbilities.whirlwindSpinsLeft = 0;
        pMember->classAbilities.whirlwindSeconds = 0.0f;
        return;
    }

    TurnBasedCombatRuntime &turnBased = runtime.turnBasedCombatRuntime();
    const bool allNow = turnBased.active();
    const size_t memberIndex = pParty->activeMemberIndex();
    const GameplayPartyAttackFrameInput attackInput = pWorld->buildPartyAttackFrameInput(pickRequest);
    const GameplayActionController::AttackActionDecision press = {.shouldAttemptAttack = true, .pressedThisFrame = true};
    const float share = ClassAbilities::whirlwindShare(*pMember);
    const float reach = ClassAbilities::whirlwindReach(*pMember);
    uint32_t spins = 0;

    while (ClassAbilities::takeWhirlwindSpin(*pMember, allNow))
    {
        // One damage and crit roll per monster a spin: every one in reach all around (arc 180 each side).
        for (const size_t actorIndex : collectTalentTargets(*pWorld, attackInput, reach, 180.0f, SIZE_MAX))
        {
            const TalentBlow blow = {.actorIndex = actorIndex, .share = share, .noHitReaction = true, .spin = true};
            executePartyAttack(
                runtime, spellService, attackInput, standardHoverInput, targetQueries, press, GameplayWorldHit{}, false,
                &blow);
        }

        ++spins;
    }

    if (spins == 0)
    {
        return;
    }

    // The look of a spin: the view's weapons sweep and a swirl shows round the party at the waist (the other players
    // see it too: a guest's goes through its host); the swirls keep the spin's loop sounding
    // (WorldFxSystem::noteWhirlwindSpin). Turn-based: the arms turn every spin of the action, faster, and the loop
    // sounds as long.
    const float spinRate = allNow ? ClassAbilityLooks::WhirlwindTurnBasedSpinRate : 1.0f;
    runtime.noteViewModelTalent("whirlwind", allNow ? spins : 1, spinRate);
    const float soundSeconds =
        allNow ? float(spins) * ClassAbilities::whirlwindSpinInterval(*pMember) / spinRate : 0.0f;
    pWorld->spawnSpellAreaVisual(spellIdValue(SpellId::FuryWhirlwind), pWorld->partyX(), pWorld->partyY(),
        pWorld->partyFootZ(), pWorld->gameplayCameraYawRadians(), 1.0f, soundSeconds);
    // Turn-based: the spins were the one action; the turn passes with the member's melee recovery.
    if (allNow)
    {
        const float recovery = attackRecoverySeconds(runtime, pParty, *pMember, CharacterAttackMode::Melee);
        turnBased.storeMemberTurnRecovery(memberIndex, recovery);
        turnBased.applyPlayerAction(*pParty, memberIndex, recovery);
    }
}

// Uses a talent from the action bar or a battle order (pOrder): what the status line says (a refusal or what happened;
// empty for nothing).
template <typename PickCurrentHit>
std::string useSoloTalent(GameplayScreenRuntime &runtime, GameplaySpellService &spellService,
    const GameplayInteractionController::HoverStateInput &standardHoverInput,
    const GameplaySpellActionController::TargetQueries &targetQueries,
    const GameplayWorldPickRequest &pickRequest, uint32_t talentIndex, PickCurrentHit &pickCurrentHit,
    bool atBlow = false, const TalentOrderUse *pOrder = nullptr)
{
    IGameplayWorldRuntime *pWorld = runtime.worldRuntime();
    Party *pParty = pWorld != nullptr ? pWorld->party() : nullptr;
    const SoloTalentTable &table = soloTalentTable();
    if (pParty == nullptr || !runtime.soloTalents() || talentIndex >= table.talents().size())
    {
        return {};
    }
    const TalentDefinition &talent = table.talents()[talentIndex];
    TurnBasedCombatRuntime &turns = runtime.turnBasedCombatRuntime();
    // In turn-based combat the talent is the ready member's. A talent's blow or shot spends the turn
    // (executePartyAttack); one that costs no recovery in real time (a shout, Blink, Spell Surge) leaves it.
    if (turns.active() && !turns.beginPlayerActionOrFinishMovement(*pParty))
    {
        return {};
    }
    Character *pMember = pParty->activeMember();
    const int rank = pMember != nullptr ? talentRank(*pMember, talent.id) : 0;
    if (pMember == nullptr || rank <= 0 || talent.kind != TalentKind::Active)
    {
        return {};
    }
    const std::string name = Engine::tr(talent.name);
    float &cooldown = pMember->talentState.cooldownSeconds[talent.id];
    GameplayScreenRuntime::ViewModelLink &viewModel = runtime.viewModelLink();
    // A Whirlwind under way takes no talent (ClassAbilities::spinRefusal).
    if (std::optional<std::string> spinning = ClassAbilities::spinRefusal(*pMember))
    {
        return pOrder != nullptr ? std::string() : *spinning;
    }
    const bool meleeTalent = talent.id == "cleave" || talent.id == "charge" || talent.id == "heroic_strike";
    if (turns.active() && meleeTalent && soloBowDrawn(runtime, pMember))
    {
        return Engine::tr("{talent} needs the melee weapon drawn", {{"talent", name}});
    }
    // atBlow: a talent started earlier lands now, at its clip's blow; it was checked and paid for then.
    if (!atBlow)
    {
        if (cooldown > 0.0f)
        {
            return Engine::tr("{talent} is ready in {seconds} s",
                {{"talent", name}, {"seconds", int64_t(std::ceil(cooldown))}});
        }
        if (talent.rageCost > 0.0f && armsRage(*pMember) < talent.rageCost)
        {
            return fullRageRefusal(*pMember, name);
        }
        if (talent.bondCost > 0.0f && pMember->talentState.bond < talent.bondCost)
        {
            return Engine::tr("{talent} needs a full bond meter", {{"talent", name}});
        }
        if (!GameMechanics::canTakeGameplayAction(*pMember) || pMember->recoverySecondsRemaining > 0.0f
            || viewModel.swingWaiting)
        {
            return {};
        }
    }

    pickCurrentHit();
    const GameplayWorldHit crosshair = pWorld->pickPartyAttackTarget(pickRequest);
    const GameplayPartyAttackFrameInput attackInput = pWorld->buildPartyAttackFrameInput(pickRequest);
    const GameplayActionController::AttackActionDecision press = {
        .shouldAttemptAttack = true, .pressedThisFrame = true};
    const std::optional<size_t> crosshairActor = crosshair.kind == GameplayWorldHitKind::Actor && crosshair.actor
        ? std::optional<size_t>(crosshair.actor->actorIndex)
        : std::nullopt;
    // At the blow the clip's time is already part of the member's recovery: the paying blow takes it off.
    const float recoverySpent = atBlow ? viewModel.swingWaitSeconds
        : pOrder != nullptr            ? pOrder->recoverySpent
                                       : 0.0f;
    // A battle order's talent strikes now, as one landing at its own clip's blow does.
    const bool landNow = atBlow || pOrder != nullptr || turns.active();
    const float recoveryScale = talent.recovery / 100.0f;
    const auto blow = [&](std::optional<size_t> actor, float share, bool extra, bool shot)
    {
        const TalentBlow talentBlow = {actor, share, extra, shot, 0, 0.0f, recoverySpent, recoveryScale};
        return executePartyAttack(runtime, spellService, attackInput, standardHoverInput, targetQueries, press,
            actor ? GameplayWorldHit{} : crosshair, false, &talentBlow);
    };
    const float share = talent.share / 100.0f;
    // The use is paid for here: the cooldown starts and the talent's rage (or bond) is spent.
    const auto startCooldown = [&]()
    {
        cooldown = talentCooldownSeconds(talent, rank);
        const float rageSpent = std::min(armsRage(*pMember), talent.rageCost);
        armsRage(*pMember) -= rageSpent;
        // The Barbarian's bar is the Arms rage: spending it enrages him as his Fury page's spends do.
        ClassResources::enrage(*pMember, rageSpent);
        pMember->talentState.bond = std::max(0.0f, pMember->talentState.bond - talent.bondCost);
    };
    // A battle order's talent shows no clip of its own after the Attack's swing or shot.
    const auto showClip = [&](const char *pClip)
    {
        if (pOrder == nullptr || !pOrder->swingShown)
        {
            runtime.noteViewModelTalent(pClip);
        }
    };
    // With the arms shown, a weapon talent's strike waits for its clip's blow (a bow's: the release) as an ordinary
    // attack does: the clip and the cooldown start now, the strike runs again with atBlow at the release.
    const auto waitForBlow = [&](const char *pClip)
    {
        viewModel.swingWaiting = true;
        viewModel.blowReleased = false;
        viewModel.blowDirection.reset();
        viewModel.swingWaitSeconds = 0.0f;
        // The clip plays fitted to the talent's recovery (the attack's, times `recovery`), as a swing's does.
        const CharacterAttackMode mode = std::string_view(pClip) != "volley" ? CharacterAttackMode::Melee
            : ClassWeapons::classBlasterInHand(*pMember, runtime.itemTable()) ? CharacterAttackMode::Blaster
                                                                              : CharacterAttackMode::Bow;
        viewModel.swingRecoverySeconds = attackRecoverySeconds(runtime, pParty, *pMember, mode) * recoveryScale;
        viewModel.waitIsCast = false;
        viewModel.quickCastWaiting = false;
        viewModel.talentAtBlow = talentIndex;
        startCooldown();
        showClip(pClip);
    };
    // A bow talent waits only while the arms hold the bow (or the class's blaster); with the melee weapon in the arms
    // it does not shoot at all (draw the bow first). Without the arms it shoots at once.
    const bool bowShown = viewModel.meleeSwings
        && GameplayInteractionController::soloBowTalentDrawn(runtime, pMember);
    const bool bowStowed = viewModel.meleeSwings && !bowShown;
    // A talent's own sound (engine/audio/solo_talents/), from the party.
    const auto playTalentSound = [&](const char *pSound)
    {
        if (GameAudioSystem *pAudio = runtime.audioSystem())
        {
            pAudio->playSoundByName(pSound, GameAudioSystem::PlaybackGroup::World, SoundScope::Engine,
                GameAudioSystem::WorldPosition{pWorld->partyX(), pWorld->partyY(), pWorld->partyFootZ() + 96.0f});
        }
    };

    if (talent.id == "cleave")
    {
        // A burst: every monster in the arc takes the talent's share (150 %).
        constexpr float Reach = 407.2f;
        const size_t limit = size_t(std::max(1, talent.targets));
        std::vector<size_t> targets = collectTalentTargets(*pWorld, attackInput, Reach, talent.arc, limit);
        // A distant crosshair target must not spend the turn or displace a monster in reach.
        if (crosshairActor)
        {
            const auto aimed = std::find(targets.begin(), targets.end(), *crosshairActor);
            if (aimed != targets.end())
            {
                std::rotate(targets.begin(), aimed, aimed + 1);
            }
        }
        if (targets.empty())
        {
            // At the blow the monsters may have stepped away: the swing whiffs.
            return atBlow ? std::string() : Engine::tr("Nothing in reach");
        }
        if (!landNow && viewModel.meleeSwings)
        {
            // The arms swing first; the burst lands at the clip's blow, against what is in the arc then.
            waitForBlow("cleave");
            return {};
        }
        // The extra blows first: the one that pays the recovery (and plays the sound) puts the member into recovery,
        // and a recovering member strikes no more. Each monster struck sounds the cleave where it stands.
        const auto struck = [&](const GameplayActionController::PartyAttackExecutionResult &result)
        {
            GameplayRuntimeActorState state = {};
            GameAudioSystem *pAudio = runtime.audioSystem();
            if (result.attacked && result.targetActorIndex && pAudio != nullptr
                && pWorld->actorRuntimeState(*result.targetActorIndex, state))
            {
                pAudio->playSoundByName("talent_cleave", GameAudioSystem::PlaybackGroup::World, SoundScope::Engine,
                    GameAudioSystem::WorldPosition{state.preciseX, state.preciseY,
                        state.preciseZ + float(state.height) * 0.5f});
            }
        };
        for (size_t index = 1; index < targets.size(); ++index)
        {
            struck(blow(targets[index], share, true, false));
        }
        struck(blow(targets[0], share, false, false));
        if (!atBlow)
        {
            startCooldown();
            showClip("cleave");
        }
        return {};
    }
    if (talent.id == "multishot")
    {
        // 2/3/4 arrows (by rank) fanned evenly over the arc either side of the aim (talent.arc), as one shot: each
        // flies its own heading and hits the first monster in its line.
        if (!atBlow && bowStowed)
        {
            return Engine::tr("{talent} needs the bow drawn", {{"talent", name}});
        }
        if (!landNow && bowShown)
        {
            waitForBlow("volley");
            return {};
        }
        const int arrows = std::clamp(talent.targets + int(talent.perRank) * (rank - 1), 1, 16);
        const TalentBlow volley = {crosshairActor, share, false, true, uint8_t(arrows),
            2.0f * talent.arc * std::numbers::pi_v<float> / 180.0f, recoverySpent, recoveryScale};
        executePartyAttack(runtime, spellService, attackInput, standardHoverInput, targetQueries, press,
            crosshairActor ? GameplayWorldHit{} : crosshair, false, &volley);
        if (!atBlow)
        {
            startCooldown();
            showClip("volley");
        }
        return {};
    }
    if (talent.id == "binding_circle")
    {
        // Every hostile within the circle is held almost still (MAW's slow at a tenth) for the duration.
        const std::vector<size_t> held = collectTalentTargets(*pWorld, attackInput, talent.distance, 180.0f, 64);
        if (held.empty())
        {
            return Engine::tr("Nothing in reach");
        }
        for (const size_t actor : held)
        {
            pWorld->debuffActor(actor, GameplayActorHitDebuff::Slow, talentDurationSeconds(talent, rank), 10.0f);
        }
        startCooldown();
        showClip("binding_circle");
        return Engine::tr("{name}: Binding Circle", {{"name", pMember->displayName()}});
    }
    if (talent.id == "power_shot")
    {
        // One bow shot at the rank's share of a normal shot (share_by_rank: 135, 170, 200 %).
        if (!atBlow && bowStowed)
        {
            return Engine::tr("{talent} needs the bow drawn", {{"talent", name}});
        }
        if (!landNow && bowShown)
        {
            waitForBlow("volley");
            return {};
        }
        // Its own layer over the ordinary bow shot's sound (engine/audio/solo_talents/talent_power_shot.wav).
        playTalentSound("talent_power_shot");
        blow(std::nullopt, talentShareAtRank(talent, rank), false, true);
        if (!atBlow)
        {
            startCooldown();
            showClip("volley");
        }
        return {};
    }
    if (talent.id == "charge")
    {
        // The monster under the crosshair, else the nearest hostile within reach in a narrow cone ahead (a far small
        // monster is hard to pick).
        constexpr float ChargeConeDegrees = 12.0f;
        std::optional<size_t> chargeTarget = crosshairActor;
        if (!chargeTarget)
        {
            const std::vector<size_t> ahead =
                collectTalentTargets(*pWorld, attackInput, talent.distance, ChargeConeDegrees, 1);
            if (!ahead.empty())
            {
                chargeTarget = ahead.front();
            }
        }
        GameplayRuntimeActorState target = {};
        if (!chargeTarget || !pWorld->actorRuntimeState(*chargeTarget, target) || target.isDead)
        {
            return Engine::tr("Charge needs a target");
        }
        const float dx = target.preciseX - pWorld->partyX();
        const float dy = target.preciseY - pWorld->partyY();
        const float distance = std::hypot(dx, dy);
        constexpr float StopShort = 260.0f;
        if (distance > talent.distance)
        {
            return Engine::tr("Out of range");
        }
        playTalentSound("talent_charge");
        // The blow lands now, while the dash still carries the party: it strikes from where the dash ends (from where
        // it began, a monster beyond melee reach was never hit).
        GameplayPartyAttackFrameInput strikeInput = attackInput;
        if (distance > StopShort)
        {
            const float dashDistance = distance - StopShort;
            pWorld->dashParty(dx / distance, dy / distance, dashDistance);
            strikeInput.partyPosition.x += dx / distance * dashDistance;
            strikeInput.partyPosition.y += dy / distance * dashDistance;
            strikeInput.partyPosition.z += target.preciseZ - pWorld->partyFootZ();
        }
        const TalentBlow strike = {chargeTarget, 1.0f, false, false, 0, 0.0f, recoverySpent, recoveryScale};
        executePartyAttack(runtime, spellService, strikeInput, standardHoverInput, targetQueries, press,
            GameplayWorldHit{}, false, &strike);
        pWorld->stunActor(*chargeTarget, talentDurationSeconds(talent, rank));
        startCooldown();
        showClip("charge");
        return {};
    }
    if (talent.id == "blink")
    {
        const float yaw = pWorld->gameplayCameraYawRadians();
        const std::array<float, 3> from = {pWorld->partyX(), pWorld->partyY(), pWorld->partyFootZ() + 96.0f};
        if (!pWorld->dashParty(std::cos(yaw), std::sin(yaw), talent.distance))
        {
            return Engine::tr("Cannot move there");
        }
        queueTalentMovePresentation(*pWorld, from,
            {from[0] + std::cos(yaw) * talent.distance, from[1] + std::sin(yaw) * talent.distance, from[2]});
        // Phase: the seconds after the jump are safer.
        const TalentDefinition *pPhase = table.find("phase");
        if (pPhase != nullptr && talentRank(*pMember, "phase") > 0)
        {
            pMember->talentState.phaseSeconds = pPhase->duration;
        }
        startCooldown();
        showClip("blink");
        return {};
    }
    if (talent.id == "heroic_strike")
    {
        // One hard blow on the monster under the crosshair when it is in reach, else the nearest in the arc ahead.
        constexpr float Reach = 407.2f;
        constexpr float ArcDegrees = 60.0f;
        const std::vector<size_t> inReach = collectTalentTargets(*pWorld, attackInput, Reach, ArcDegrees, 16);
        if (inReach.empty())
        {
            // At the blow the monster may have stepped away: the swing whiffs.
            return atBlow ? std::string() : Engine::tr("Nothing in reach");
        }
        const size_t target = crosshairActor
                && std::find(inReach.begin(), inReach.end(), *crosshairActor) != inReach.end()
            ? *crosshairActor
            : inReach.front();
        if (!landNow && viewModel.meleeSwings)
        {
            waitForBlow("heroic_strike");
            return {};
        }
        // Its own sound over the swing's (engine/audio/solo_talents/talent_heroic_strike.wav).
        playTalentSound("talent_heroic_strike");
        blow(target, talentShareAtRank(talent, rank), false, false);
        if (!atBlow)
        {
            startCooldown();
            showClip("heroic_strike");
        }
        return {};
    }
    if (talent.id == "challenge" || talent.id == "demoralizing_shout")
    {
        // Challenge: every hostile that has noticed the party, wherever it stands (user, 2026-11-18), may not shoot
        // or cast for the duration, a boss for half of it, so they come to blows. Demoralizing Shout: every hostile
        // within the distance deals less (MAW's cut of a monster under Shrinking Ray or Dark Grasp).
        const bool challenge = talent.id == "challenge";
        std::vector<size_t> heard;
        if (challenge)
        {
            for (size_t actor = 0; actor < pWorld->mapActorCount(); ++actor)
            {
                GameplayRuntimeActorState state = {};
                if (pWorld->actorRuntimeState(actor, state) && !state.isDead && state.hostileToParty
                    && state.hasDetectedParty)
                {
                    heard.push_back(actor);
                }
            }
        }
        else
        {
            heard = collectTalentTargets(*pWorld, attackInput, talent.distance, 180.0f, 256);
        }
        if (heard.empty())
        {
            return challenge ? Engine::tr("No monster has noticed you") : Engine::tr("Nothing in reach");
        }
        const float seconds = talentDurationSeconds(talent, rank);
        for (const size_t actor : heard)
        {
            GameplayRuntimeActorState state = {};
            const bool boss = pWorld->actorRuntimeState(actor, state) && state.rulesetFacts.bossAffix != 0;
            pWorld->debuffActor(actor,
                challenge ? GameplayActorHitDebuff::Silence : GameplayActorHitDebuff::Demoralize,
                challenge && boss ? seconds / 2.0f : seconds, 1.0f);
        }
        playTalentSound(challenge ? "talent_challenge" : "talent_demoralizing_shout");
        startCooldown();
        showClip(talent.id.c_str());
        return Engine::tr("{name}: {talent}", {{"name", pMember->displayName()}, {"talent", name}});
    }
    if (talent.id == "feeding_frenzy")
    {
        // The Command path's bond meter, spent on the pets: Haste on each of the hero's pets for the rank's seconds
        // (SummonerPetRuntime puts it on their bodies).
        const size_t memberIndex = pParty->activeMemberIndex();
        const std::vector<SummonedPet> &pets = pParty->summonedPets();
        if (std::none_of(pets.begin(), pets.end(), [memberIndex](const SummonedPet &pet)
                { return pet.ownerMemberIndex == memberIndex && pet.currentHp > 0; }))
        {
            return Engine::tr("You have no pet");
        }
        pMember->talentState.frenzySeconds = talentDurationSeconds(talent, rank);
        startCooldown();
        showClip("feeding_frenzy");
        // Its own look on each of the hero's living pets, and its sound from the party.
        for (size_t actorIndex = 0; actorIndex < pWorld->mapActorCount(); ++actorIndex)
        {
            GameplayRuntimeActorState actor = {};
            const bool ownPet = pWorld->actorRuntimeState(actorIndex, actor) && !actor.isDead && !actor.isInvisible
                && std::any_of(pets.begin(), pets.end(), [&actor, memberIndex](const SummonedPet &pet)
                    { return pet.bodyActorId == actor.actorId && pet.ownerMemberIndex == memberIndex; });
            if (ownPet)
            {
                pWorld->showActorTalentLook(actorIndex, talent.id);
            }
        }
        if (GameAudioSystem *pAudio = runtime.audioSystem())
        {
            pAudio->playSound(SummonerPetLooks::FeedingFrenzySoundId, GameAudioSystem::PlaybackGroup::World,
                GameAudioSystem::WorldPosition{pWorld->partyX(), pWorld->partyY(), pWorld->partyFootZ() + 96.0f});
        }
        return Engine::tr("{name}: {talent}", {{"name", pMember->displayName()}, {"talent", name}});
    }
    if (talent.id == "spell_surge")
    {
        pMember->talentState.spellSurgeArmed = true;
        startCooldown();
        showClip("spell_surge");
        return Engine::tr("{name}: Spell Surge", {{"name", pMember->displayName()}});
    }
    return {};
}

void clearWorldInteractionFrameState(
    GameplayScreenState &screenState,
    GameplayOverlayInteractionState &overlayInteractionState,
    GameplayScreenRuntime &runtime)
{
    GameplayScreenState::PendingSpellTargetState &pendingSpellCast = screenState.pendingSpellTarget();
    GameplayScreenState::QuickSpellState &quickSpellState = screenState.quickSpellState();
    GameplayScreenState::AttackActionState &attackActionState = screenState.attackActionState();
    GameplayScreenState::WorldInteractionInputState &worldInteractionInputState =
        screenState.worldInteractionInputState();

    worldInteractionInputState.keyboardUseLatch = false;
    worldInteractionInputState.inspectKeyboardActivateLatch = false;
    worldInteractionInputState.keyboardUseNextRepeatTickNanoseconds = 0;
    worldInteractionInputState.inspectKeyboardActivateNextRepeatTickNanoseconds = 0;
    pendingSpellCast.clickLatch = false;
    worldInteractionInputState.heldInventoryDropLatch = false;
    overlayInteractionState.activateInspectLatch = false;
    worldInteractionInputState.inspectMouseActivateLatch = false;
    worldInteractionInputState.pressedWorldHit = {};
    attackActionState.clear();
    quickSpellState.clear();

    clearWorldHover(runtime.worldRuntime());
    runtime.clearWorldStatusBarHoverText();
    runtime.clearContextActionState();
}

bool keyboardRepeatInteractionDue(
    bool &latched,
    uint64_t &nextRepeatTickNanoseconds,
    uint64_t currentTickNanoseconds)
{
    if (!latched)
    {
        latched = true;
        nextRepeatTickNanoseconds = currentTickNanoseconds + KeyboardInteractionFirstRepeatNanoseconds;
        return true;
    }

    if (nextRepeatTickNanoseconds == 0
        || currentTickNanoseconds < nextRepeatTickNanoseconds)
    {
        return false;
    }

    nextRepeatTickNanoseconds = currentTickNanoseconds + KeyboardInteractionRepeatNanoseconds;
    return true;
}
}

GameplayInteractionController::HoverStateResult GameplayInteractionController::updateHoverState(
    const HoverStateInput &input,
    IGameplayWorldRuntime *pWorldRuntime)
{
    HoverStateResult result = {};

    if (!input.allowHover)
    {
        if (pWorldRuntime != nullptr)
        {
            pWorldRuntime->clearWorldHover();
            result.cleared = true;
        }

        return result;
    }

    if (pWorldRuntime == nullptr)
    {
        return result;
    }

    const GameplayWorldHoverCacheState cacheState = pWorldRuntime->worldHoverCacheState();
    const bool shouldRefreshHover =
        !cacheState.hasCachedHover
        || input.currentTickNanoseconds < cacheState.lastUpdateNanoseconds
        || input.currentTickNanoseconds - cacheState.lastUpdateNanoseconds >= input.refreshIntervalNanoseconds;

    GameplayHoverStatusPayload payload = {};

    if (shouldRefreshHover)
    {
        payload = pWorldRuntime->refreshWorldHover(input.hoverRequest);
        result.refreshed = true;
    }
    else
    {
        payload = pWorldRuntime->readCachedWorldHover();
    }

    appendLearnedEventEffect(payload, *pWorldRuntime, input.pScreenRuntime);
    resolveWorldItemHoverName(payload, *pWorldRuntime, input.pScreenRuntime);
    const bool heldItemActive = input.pScreenRuntime != nullptr && input.pScreenRuntime->heldInventoryItem().active;
    const std::optional<std::string> statusText =
        resolveHoverStatusText(payload, heldItemActive, input.interactionDepth);
    result.hitKind = payload.worldHit.kind;
    result.worldHit = payload.worldHit;
    result.eventTargetStatusText = payload.eventTargetStatusText;
    result.statusText = statusText.value_or("");
    result.hasHover = result.hitKind != GameplayWorldHitKind::None || !result.statusText.empty();
    return result;
}

GameplayInteractionController::MouseClickInteractionResult GameplayInteractionController::updateMouseClickInteraction(
    GameplayScreenState::WorldInteractionInputState &state,
    const MouseClickInteractionInput &input)
{
    MouseClickInteractionResult result = {};

    if (input.leftMousePressed && !input.pointerOverPartyPortrait)
    {
        if (!state.inspectMouseActivateLatch)
        {
            state.pressedWorldHit = input.currentHit;
            state.inspectMouseActivateLatch = true;
            result.armed = true;
        }

        return result;
    }

    if (!state.inspectMouseActivateLatch)
    {
        return result;
    }

    result.released = true;

    if (!input.pointerOverPartyPortrait && isSameActivationTarget(state.pressedWorldHit, input.currentHit))
    {
        const bool canActivate =
            tryActivateWorldHit(
                input.pRuntime,
                input.pWorldRuntime,
                input.currentHit,
                input.interactionMethod);
        if (canActivate)
        {
            result.activated = true;
        }
    }

    state.inspectMouseActivateLatch = false;
    state.pressedWorldHit = {};
    result.cleared = true;
    return result;
}

GameplayInteractionController::KeyboardInteractionResult GameplayInteractionController::updateKeyboardInteraction(
    GameplayScreenState::WorldInteractionInputState &state,
    const KeyboardInteractionInput &input)
{
    KeyboardInteractionResult result = {};

    if (!input.interactionPressed)
    {
        if (state.keyboardUseLatch)
        {
            result.cleared = true;
        }

        state.keyboardUseLatch = false;
        state.keyboardUseNextRepeatTickNanoseconds = 0;
        return result;
    }

    if (!input.allowInteraction)
    {
        return result;
    }

    if (!keyboardRepeatInteractionDue(
        state.keyboardUseLatch,
        state.keyboardUseNextRepeatTickNanoseconds,
        input.currentTickNanoseconds))
    {
        return result;
    }

    result.latched = true;

    const GameplayWorldHit &hit = input.pickedHit;
    result.picked = input.hasPickedHit;

    if (!hit.hasHit)
    {
        return result;
    }

    const bool canActivate =
        tryActivateWorldHit(
            input.pRuntime,
            input.pWorldRuntime,
            hit,
            input.interactionMethod);
    if (canActivate)
    {
        result.activated = true;
    }

    return result;
}

GameplayInteractionController::KeyboardActivationInteractionResult
GameplayInteractionController::updateKeyboardActivationInteraction(
    GameplayScreenState::WorldInteractionInputState &state,
    const KeyboardActivationInteractionInput &input)
{
    KeyboardActivationInteractionResult result = {};

    if (!input.activationPressed)
    {
        if (state.inspectKeyboardActivateLatch)
        {
            result.cleared = true;
        }

        state.inspectKeyboardActivateLatch = false;
        state.inspectKeyboardActivateNextRepeatTickNanoseconds = 0;
        return result;
    }

    if (!input.allowInteraction)
    {
        return result;
    }

    if (!keyboardRepeatInteractionDue(
        state.inspectKeyboardActivateLatch,
        state.inspectKeyboardActivateNextRepeatTickNanoseconds,
        input.currentTickNanoseconds))
    {
        return result;
    }

    result.latched = true;

    if (!input.currentHit.hasHit)
    {
        return result;
    }

    const bool canActivate =
        tryActivateWorldHit(
            input.pRuntime,
            input.pWorldRuntime,
            input.currentHit,
            input.interactionMethod);
    if (canActivate)
    {
        result.activated = true;
    }

    return result;
}

GameplayInteractionController::HeldItemWorldInteractionResult
GameplayInteractionController::updateHeldItemWorldInteraction(
    GameplayScreenState::WorldInteractionInputState &state,
    const HeldItemWorldInteractionInput &input)
{
    HeldItemWorldInteractionResult result = {};

    if (!input.heldItemActive)
    {
        if (state.heldInventoryDropLatch)
        {
            result.cleared = true;
        }

        state.heldInventoryDropLatch = false;
        return result;
    }

    if (input.leftMousePressed)
    {
        if (!state.heldInventoryDropLatch)
        {
            state.heldInventoryDropLatch = true;
            result.latched = true;
        }

        return result;
    }

    if (!state.heldInventoryDropLatch)
    {
        return result;
    }

    result.released = true;

    bool handledInteraction = input.pointerOverPartyPortrait;
    result.portraitHandled = handledInteraction;

    if (!handledInteraction)
    {
        const GameplayWorldHit &hit = input.pickedHit;
        result.picked = input.hasPickedHit;

        if (hit.hasHit && hit.kind != GameplayWorldHitKind::WorldItem)
        {
            const bool canUseOnWorld =
                input.pWorldRuntime != nullptr
                && input.pWorldRuntime->canUseHeldItemOnWorld(hit);
            if (canUseOnWorld)
            {
                handledInteraction = input.pWorldRuntime->useHeldItemOnWorld(hit);
                result.usedOnWorld = handledInteraction;
            }
        }
    }

    if (!handledInteraction)
    {
        result.dropRequested = true;
    }

    state.heldInventoryDropLatch = false;
    result.cleared = true;
    return result;
}

std::optional<std::string> GameplayInteractionController::resolveHoverStatusText(
    const GameplayHoverStatusPayload &payload,
    bool heldItemActive,
    float interactionDepth)
{
    const GameplayWorldHit &hit = payload.worldHit;

    if (!hit.hasHit)
    {
        return std::nullopt;
    }

    if (hit.kind == GameplayWorldHitKind::WorldItem)
    {
        if (!hit.worldItem || hit.worldItem->displayName.empty())
        {
            return std::nullopt;
        }

        const std::string itemName = Engine::localizeKnown(hit.worldItem->displayName);
        std::string text = !heldItemActive && hit.worldItem->distance < WorldItemGetStatusDistance
            ? Engine::tr("Get {item}", {{"item", itemName}})
            : itemName;

        // An item drawing the missing-model placeholder says so, so that players report it.
        if (hit.worldItem->missingGroundModelItemId != 0)
        {
            text = Engine::tr("{text} [missing 3D model for item {id} - please report]",
                {{"text", text}, {"id", hit.worldItem->missingGroundModelItemId}});
        }

        return text;
    }

    if (hit.kind == GameplayWorldHitKind::Actor)
    {
        if (!hit.actor || hit.actor->distance > ActorHoverStatusDistance || hit.actor->displayName.empty())
        {
            return std::nullopt;
        }

        return localizedActorName(hit.actor->displayName);
    }

    if (hit.kind != GameplayWorldHitKind::EventTarget
        || !hit.eventTarget
        || !hasStatusText(payload.eventTargetStatusText))
    {
        return std::nullopt;
    }

    // A face, decoration or mechanism a click can use is named only within the click's reach, as MM7 shows its
    // hints within 0x200 (D-153); a decoration without an event (a torch, bones) keeps its name at any distance.
    // (Indoor decorations are Entity targets, outdoor ones Decoration targets.)
    const GameplayWorldEventTargetKind targetKind = hit.eventTarget->targetKind;
    const bool decoration =
        targetKind == GameplayWorldEventTargetKind::Entity || targetKind == GameplayWorldEventTargetKind::Decoration;
    const bool requireReach =
        targetKind == GameplayWorldEventTargetKind::Surface
        || targetKind == GameplayWorldEventTargetKind::Mechanism
        || (decoration && hit.eventTarget->nameEventId != 0);

    if (requireReach && hit.eventTarget->distance >= interactionDepth)
    {
        return std::nullopt;
    }

    return payload.eventTargetStatusText;
}

GameplayWorldHit GameplayInteractionController::pickKeyboardUseTarget(
    IGameplayWorldRuntime &worldRuntime,
    const GameplayWorldPickRequest &request)
{
    GameplayWorldHit hit = worldRuntime.pickMouseInteractionTarget(usePickRequest(request));

    if (worldRuntime.canActivateWorldHit(hit, GameplayInteractionMethod::Keyboard))
    {
        return hit;
    }

    hit = worldRuntime.pickKeyboardInteractionTarget(request);

    if (worldRuntime.canActivateWorldHit(hit, GameplayInteractionMethod::Keyboard))
    {
        return hit;
    }

    return {};
}

GameplayInteractionController::WorldInteractionPointerPolicy
GameplayInteractionController::resolveWorldInteractionPointerPolicy(
    const WorldInteractionPointerPolicyInput &input)
{
    WorldInteractionPointerPolicy policy = {};
    policy.useCenterGameplayPoint = input.mouseLookActive && !input.cursorModeActive;
    policy.inspectScreenX =
        policy.useCenterGameplayPoint ? input.screenWidth * 0.5f : input.pointerX;
    policy.inspectScreenY =
        policy.useCenterGameplayPoint ? input.screenHeight * 0.5f : input.pointerY;
    policy.leftMousePressed =
        (input.pendingSpellActive || input.heldItemActive || !policy.useCenterGameplayPoint)
            && input.leftMousePressed;
    policy.pointerOverPartyPortrait =
        (input.pendingSpellActive || input.heldItemActive || !policy.useCenterGameplayPoint)
            && input.pointerOverPortrait;
    policy.activationPressed = input.keyboardActivationPressed && !input.rightMousePressed;
    policy.attackPressed = input.keyboardAttackPressed && !input.rightMousePressed;
    return policy;
}

bool GameplayInteractionController::stealClickPressed(
    const GameplayInputFrame &input,
    const WorldInteractionPointerPolicy &pointerPolicy)
{
    return input.leftMouseButton.pressed
        && (pointerPolicy.leftMousePressed || pointerPolicy.useCenterGameplayPoint)
        && (input.isScancodeHeld(SDL_SCANCODE_LCTRL) || input.isScancodeHeld(SDL_SCANCODE_RCTRL));
}

bool GameplayInteractionController::stealClickHoldsAttack(
    bool &stealClickLatch,
    const GameplayInputFrame &input,
    bool stealPressed)
{
    if (stealPressed)
    {
        stealClickLatch = true;
    }
    else if (!input.leftMouseButton.held)
    {
        stealClickLatch = false;
    }

    return stealClickLatch;
}

namespace
{
// The faces a spell can take as its target, for a gamepad's D-pad (OY-1150): the members' portraits and the MM9
// hirelings' slots. A monster or a point in the world is aimed at with the right stick.
void addSpellTargetGamepadTargets(
    const GameplayScreenRuntime &runtime,
    const GameplayInputFrame &input,
    PartySpellCastTargetKind targetKind)
{
    const Party *pParty = runtime.partyReadOnly();
    const bool facesAreTargets = targetKind == PartySpellCastTargetKind::Character
        || targetKind == PartySpellCastTargetKind::CharacterOrWorldTarget
        || targetKind == PartySpellCastTargetKind::ActorOrCharacter;

    if (input.pGamepadTargets == nullptr || pParty == nullptr || !facesAreTargets)
    {
        return;
    }

    for (size_t index = 0; index < pParty->members().size() + pParty->hirelings().size(); ++index)
    {
        const std::optional<GameplayScreenRuntime::ResolvedHudLayoutElement> face = index < pParty->members().size()
            ? runtime.resolvePartyPortraitRect(input.screenWidth, input.screenHeight, index)
            : runtime.resolveHirelingSlotRect(input.screenWidth, input.screenHeight, index - pParty->members().size());

        if (face)
        {
            input.addGamepadTarget(face->x, face->y, face->width, face->height);
        }
    }
}
} // namespace

bool GameplayInteractionController::spellTargetClickTakesAction(
    const GameplayScreenRuntime &runtime,
    const GameplayScreenState &screenState,
    KeyboardAction action)
{
    const InputBinding binding = runtime.settingsSnapshot().keyboard.binding(action);
    return screenState.worldInteractionInputState().spellTargetClickLatch
        && binding.kind == InputBindingKind::MouseButton
        && binding.mouseButton == SDL_BUTTON_LEFT;
}

GameplayInteractionController::WorldInteractionFrameResult
GameplayInteractionController::updateWorldInteractionFrame(
    GameplayScreenState &screenState,
    GameplayOverlayInteractionState &overlayInteractionState,
    GameplayScreenRuntime &runtime,
    GameplaySpellService &spellService,
    const GameplayInputFrame &input,
    const GameplaySharedInputFrameResult &sharedInput,
    bool worldInputBlocked)
{
    WorldInteractionFrameResult result = {};
    GameplayScreenState::PendingSpellTargetState &pendingSpellCast = screenState.pendingSpellTarget();
    GameplayScreenState::QuickSpellState &quickSpellState = screenState.quickSpellState();
    GameplayScreenState::AttackActionState &attackActionState = screenState.attackActionState();
    GameplayScreenState::WorldInteractionInputState &worldInteractionInputState =
        screenState.worldInteractionInputState();
    IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();

    // A solo run's talents that need the melee weapon in the arms (Vanguard, Outnumbered) read it from the member.
    if (Party *pSoloParty = runtime.soloTalents() && pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr)
    {
        if (Character *pSolo = pSoloParty->activeMember())
        {
            pSolo->talentState.meleeDrawn = !soloBowDrawn(runtime, pSolo);
        }
    }
    const bool heldItemActive = runtime.heldInventoryItem().active;
    const float screenWidth = static_cast<float>(input.screenWidth);
    const float screenHeight = static_cast<float>(input.screenHeight);
    const bool worldReady = pWorldRuntime != nullptr && pWorldRuntime->worldInteractionReady();
    const bool inspectModeActive = pWorldRuntime != nullptr && pWorldRuntime->worldInspectModeActive();
    const bool pendingSpellCancelPressed = input.isScancodeHeld(SDL_SCANCODE_ESCAPE);
    // A click on the quick item ring is its own: Attack on the left button must not attack as well.
    // So is the solo bar selector's (the Ctrl click that opened it, the click that closed it), and a portrait's
    // (the Classic scheme's Use on the left button would talk to the NPC behind the basebar, issue #97), and so is
    // the rest of the click that chose a spell's target.
    if (!input.leftMouseButton.held)
    {
        worldInteractionInputState.spellTargetClickLatch = false;
    }

    const auto pointerTakesAction = [&runtime, &screenState](KeyboardAction action)
    {
        return spellTargetClickTakesAction(runtime, screenState, action)
            || GameplayQuickItems::takesPointerAction(runtime, action)
            || GameplaySoloBarSelector::takesPointerAction(runtime, action)
            || GameplayHudInputController::portraitTakesPointerAction(runtime, action);
    };
    const bool keyboardUsePressed =
        input.action(KeyboardAction::Trigger).held && !pointerTakesAction(KeyboardAction::Trigger);
    const bool usePressed = input.action(KeyboardAction::Use).held && !pointerTakesAction(KeyboardAction::Use);
    const bool attackPressed =
        input.action(KeyboardAction::Attack).held && !pointerTakesAction(KeyboardAction::Attack);
    const bool leftMousePressed = input.leftMouseButton.held && !worldInteractionInputState.spellTargetClickLatch
        && !GameplayQuickItems::takesPointer(runtime)
        && !GameplaySoloBarSelector::takesPointer(runtime);
    const bool rightMousePressed = input.rightMouseButton.held;
    const bool mouseLookActive = sharedInput.mouseLookPolicy.mouseLookActive;
    const bool cursorModeActive = sharedInput.mouseLookPolicy.cursorModeActive;
    // A combatant: the members' portraits and the MM9 hirelings' faces (a spell's character target).
    const std::optional<size_t> hoveredPortraitMemberIndex =
        runtime.resolveCombatantPortraitIndexAtPoint(
            input.screenWidth,
            input.screenHeight,
            input.pointerX,
            input.pointerY);
    const Party *pParty = pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr;
    const bool hasReadyMember = pParty != nullptr && pParty->hasSelectableMemberInGameplay();
    const WorldInteractionPointerPolicy pointerPolicy =
        resolveWorldInteractionPointerPolicy(
            WorldInteractionPointerPolicyInput{
                .pendingSpellActive = pendingSpellCast.active,
                .heldItemActive = heldItemActive,
                .mouseLookActive = mouseLookActive,
                .cursorModeActive = cursorModeActive,
                .leftMousePressed = leftMousePressed,
                .rightMousePressed = rightMousePressed,
                .keyboardActivationPressed = usePressed,
                .keyboardAttackPressed = attackPressed,
                .pointerX = input.pointerX,
                .pointerY = input.pointerY,
                .screenWidth = screenWidth,
                .screenHeight = screenHeight,
                .pointerOverPortrait = hoveredPortraitMemberIndex.has_value(),
            });
    const GameplaySpellActionController::TargetQueries targetQueries =
        buildSpellActionTargetQueries(screenState, input);

    const uint64_t currentTickNanoseconds = SDL_GetTicksNS();

    // A steal click holds the attack back only while its button stays down, also when the release lands on a frame
    // that returns early below (an overlay opened with the button still held).
    if (!input.leftMouseButton.held)
    {
        worldInteractionInputState.stealClickLatch = false;
        worldInteractionInputState.smartClick = GameplayScreenState::WorldInteractionInputState::SmartClick::None;
    }

    if (worldInputBlocked)
    {
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        const bool preserveHeldItemDropAction =
            heldItemActive
            && overlayInteractionState.gameplayHudClickLatch
            && overlayInteractionState.gameplayHudPressedTarget.type
                == GameplayHudPointerTargetType::ContextActionButton
            && overlayInteractionState.gameplayHudPressedContextActionActive;
#endif
        clearWorldInteractionFrameState(screenState, overlayInteractionState, runtime);
        // The Trigger key held while a screen has the keys was that screen's (Space closing a message): it acts again
        // only once let go, not on the screen's object in the first frame of play.
        worldInteractionInputState.keyboardUseLatch = keyboardUsePressed;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        if (preserveHeldItemDropAction)
        {
            setHeldItemDropContextAction(runtime);
        }
#endif
        result.blocked = true;
        return result;
    }

    if (input.action(KeyboardAction::PetMove).pressed && !pendingSpellCast.active && !heldItemActive
        && worldReady && pParty && !hoveredPortraitMemberIndex)
    {
        worldInteractionInputState.petMoveMarkerUntil = 0;
        if (pParty->summonedPets().empty())
        {
            runtime.setStatusBarEvent(Engine::tr("No pets"));
            return result;
        }

        const std::optional<bx::Vec3> hit =
            pWorldRuntime->spellActionGroundTargetPoint(input.pointerX, input.pointerY);
        const std::optional<GameplayWorldPoint> point =
            hit ? movePetsTo(*pWorldRuntime, {hit->x, hit->y, hit->z}) : std::nullopt;
        if (point)
        {
            worldInteractionInputState.petMovePoint = {point->x, point->y, point->z};
            worldInteractionInputState.petMoveMarkerUntil = currentTickNanoseconds + 1'500'000'000ULL;
            acknowledgePetCommand(runtime, *pWorldRuntime, std::nullopt, true);
            runtime.setStatusBarEvent(Engine::tr("Pets moving."));
        }
        else
        {
            runtime.setStatusBarEvent(Engine::tr("Choose visible ground within range."));
        }
        return result;
    }

    if (pendingSpellCast.active)
    {
        addSpellTargetGamepadTargets(runtime, input, pendingSpellCast.targetKind);
        runtime.clearContextActionState();
        GameplayWorldPickRequest pendingSpellPickRequest = {};
        GameplayWorldPickRequest centerHoverPickRequest = {};

        if (pWorldRuntime != nullptr)
        {
            pendingSpellPickRequest =
                pWorldRuntime->buildWorldPickRequest(
                    GameplayWorldPickRequestInput{
                        .screenX = input.pointerX,
                        .screenY = input.pointerY,
                        .screenWidth = input.screenWidth,
                        .screenHeight = input.screenHeight,
                    });
            centerHoverPickRequest =
                pWorldRuntime->buildWorldPickRequest(
                    GameplayWorldPickRequestInput{
                        .screenX = screenWidth * 0.5f,
                        .screenY = screenHeight * 0.5f,
                        .screenWidth = input.screenWidth,
                        .screenHeight = input.screenHeight,
                    });
        }

        HoverStateInput pendingSpellHoverInput = {};
        pendingSpellHoverInput.allowHover = !hoveredPortraitMemberIndex && worldReady;
        pendingSpellHoverInput.currentTickNanoseconds = currentTickNanoseconds;
        pendingSpellHoverInput.refreshIntervalNanoseconds = HoverInspectRefreshNanoseconds;
        pendingSpellHoverInput.pScreenRuntime = &runtime;
        pendingSpellHoverInput.interactionDepth =
            hoverInteractionDepth(runtime.settingsSnapshot(), pointerPolicy.useCenterGameplayPoint);
        pendingSpellHoverInput.hoverRequest =
            GameplayWorldHoverRequest{
                .probeKind = GameplayWorldHoverProbeKind::PendingSpell,
                .primaryPickRequest = pendingSpellPickRequest,
                .secondaryPickRequest = centerHoverPickRequest,
                .updateTickNanoseconds = currentTickNanoseconds,
            };

        GameplaySpellActionController::PendingTargetSelectionInput pendingTargetInput = {};
        pendingTargetInput.cancelPressed = false;

        updateHoverState(pendingSpellHoverInput, pWorldRuntime);

        if (targetQueries.screenWidth > 0.0f || targetQueries.screenHeight > 0.0f)
        {
            pendingTargetInput.targetQueries = targetQueries;
        }

        if (hoveredPortraitMemberIndex)
        {
            pendingTargetInput.portraitMemberIndex = hoveredPortraitMemberIndex;
        }

        if (pendingSpellCancelPressed)
        {
            pendingTargetInput.cancelPressed = true;
        }

        if (overlayInteractionState.gameplayHudSpellTargetCancelRequested)
        {
            pendingTargetInput.cancelPressed = true;
            overlayInteractionState.gameplayHudSpellTargetCancelRequested = false;
        }

        const bool confirmFromMobileHudButton =
            overlayInteractionState.gameplayHudSpellTargetConfirmRequested;
        overlayInteractionState.gameplayHudSpellTargetConfirmRequested = false;

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        const bool mobileGroundTargetConfirmSpell = usesMobileGroundTargetConfirm(pendingSpellCast.spellId);
#else
        const bool mobileGroundTargetConfirmSpell = false;
#endif

        if (mobileGroundTargetConfirmSpell
            && pendingSpellCast.targetKind == PartySpellCastTargetKind::GroundPoint
            && !confirmFromMobileHudButton
            && input.leftMouseButton.held
            && !hoveredPortraitMemberIndex
            && worldReady
            && pWorldRuntime != nullptr)
        {
            const GameplayPendingSpellWorldTargetFacts targetFacts =
                pWorldRuntime->pickPendingSpellWorldTarget(pendingSpellPickRequest);
            const std::optional<bx::Vec3> groundTargetPoint =
                GameplaySpellActionController::resolveGroundTargetPointForWorldHit(
                    targetFacts.worldHit,
                    pWorldRuntime,
                    targetFacts.fallbackGroundTargetPoint);

            if (groundTargetPoint)
            {
                pendingSpellCast.hasSelectedGroundTargetPoint = true;
                pendingSpellCast.selectedGroundTargetX = groundTargetPoint->x;
                pendingSpellCast.selectedGroundTargetY = groundTargetPoint->y;
                pendingSpellCast.selectedGroundTargetZ = groundTargetPoint->z;
            }
        }

        bool confirmFromPointer = pointerPolicy.leftMousePressed;
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        if (mobileGroundTargetConfirmSpell)
        {
            confirmFromPointer = false;
        }
#endif

        if ((confirmFromPointer || confirmFromMobileHudButton) && !pendingTargetInput.cancelPressed)
        {
            pendingTargetInput.confirmPressed = true;

            if (confirmFromMobileHudButton
                && mobileGroundTargetConfirmSpell
                && pendingSpellCast.targetKind == PartySpellCastTargetKind::GroundPoint
                && pendingSpellCast.hasSelectedGroundTargetPoint)
            {
                pendingTargetInput.fallbackGroundTargetPoint = bx::Vec3{
                    pendingSpellCast.selectedGroundTargetX,
                    pendingSpellCast.selectedGroundTargetY,
                    pendingSpellCast.selectedGroundTargetZ
                };
            }
            else if (!pendingSpellCast.clickLatch
                && !hoveredPortraitMemberIndex
                && worldReady
                && pWorldRuntime != nullptr)
            {
                const GameplayPendingSpellWorldTargetFacts targetFacts =
                    pWorldRuntime->pickPendingSpellWorldTarget(pendingSpellPickRequest);
                pendingTargetInput.worldHit = targetFacts.worldHit;
                pendingTargetInput.fallbackGroundTargetPoint = targetFacts.fallbackGroundTargetPoint;
            }
        }

        const GameplaySpellActionController::PendingTargetSelectionResult pendingTargetResult =
            GameplaySpellActionController::updatePendingTargetSelection(
                screenState,
                runtime,
                spellService,
                pendingTargetInput);

        if (confirmFromPointer && !pendingSpellCast.active)
        {
            worldInteractionInputState.spellTargetClickLatch = true;
        }

        if (pendingTargetResult.castSucceeded)
        {
            if (confirmFromPointer)
            {
                attackActionState.suppressAttackUntilRelease = true;
            }

            IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();

            if (pWorldRuntime != nullptr)
            {
                pWorldRuntime->applyPendingSpellCastWorldEffects(pendingTargetResult.castResult);
            }

            clearWorldHover(pWorldRuntime);
        }

        worldInteractionInputState.keyboardUseLatch = false;
        worldInteractionInputState.keyboardUseNextRepeatTickNanoseconds = 0;
        worldInteractionInputState.heldInventoryDropLatch = false;
        overlayInteractionState.activateInspectLatch = false;
        worldInteractionInputState.inspectKeyboardActivateLatch = false;
        worldInteractionInputState.inspectKeyboardActivateNextRepeatTickNanoseconds = 0;
        worldInteractionInputState.inspectMouseActivateLatch = false;
        worldInteractionInputState.pressedWorldHit = {};
        attackActionState.inspectLatch = false;
        attackActionState.inspectRepeatCooldownSeconds = 0.0f;
        result.pendingSpellHandled = true;
        return result;
    }

    GameplayWorldHit keyboardUseHit = {};
    bool hasKeyboardUseHit = false;

    if (keyboardUsePressed
        && worldReady
        && pWorldRuntime != nullptr)
    {
        // Trigger acts on what lies before the party, as in the originals, never around the mouse pointer: under the
        // Classic controls or the Free Cursor the pointer rests anywhere, and Space at a dungeon's exit door did
        // nothing while it lay away from the door (issue 147). The view's middle is the crosshair under mouse look.
        const GameplayWorldPickRequest keyboardUsePickRequest =
            pWorldRuntime->buildWorldPickRequest(
                GameplayWorldPickRequestInput{
                    .screenX = screenWidth * 0.5f,
                    .screenY = screenHeight * 0.5f,
                    .screenWidth = input.screenWidth,
                    .screenHeight = input.screenHeight,
                    .includeRay = true,
                });
        keyboardUseHit = pickKeyboardUseTarget(*pWorldRuntime, keyboardUsePickRequest);
        hasKeyboardUseHit = true;
    }

    const KeyboardInteractionResult keyboardInteractionResult =
        updateKeyboardInteraction(
            worldInteractionInputState,
            KeyboardInteractionInput{
                .interactionPressed = keyboardUsePressed,
                .allowInteraction = worldReady,
                .currentTickNanoseconds = currentTickNanoseconds,
                .pickedHit = keyboardUseHit,
                .hasPickedHit = hasKeyboardUseHit,
                .pRuntime = &runtime,
                .pWorldRuntime = pWorldRuntime,
                .interactionMethod = GameplayInteractionMethod::Keyboard,
            });

    if (keyboardInteractionResult.activated)
    {
        result.keyboardUseActivated = true;
        clearWorldHover(pWorldRuntime);
        runtime.clearContextActionState();
    }

    const InputBinding leftButton = mouseButtonInputBinding(SDL_BUTTON_LEFT);
    const InputBinding useBinding = runtime.settingsSnapshot().keyboard.binding(KeyboardAction::Use);
    const bool leftUses = useBinding.kind == leftButton.kind && useBinding.mouseButton == leftButton.mouseButton;

    if (heldItemActive)
    {
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        if (overlayInteractionState.gameplayHudDropHeldItemRequested)
        {
            overlayInteractionState.gameplayHudDropHeldItemRequested = false;
            dropHeldItemInFrontOfParty(runtime);
            runtime.clearContextActionState();
            result.heldItemHandled = true;
            return result;
        }

        setHeldItemDropContextAction(runtime);
#else
        runtime.clearContextActionState();
#endif
        // Use stows the item. A left click bound to Use (Classic) must reach the world on release instead.
        if (input.action(KeyboardAction::Use).pressed && !(leftUses && input.leftMouseButton.pressed)
            && !pointerTakesAction(KeyboardAction::Use))
        {
            runtime.tryStowHeldInventoryItemInParty();
            worldInteractionInputState.heldInventoryDropLatch = false;
            // The press is spent: holding Use on must not activate what is under the crosshair once the cursor is
            // empty, until the key is released.
            worldInteractionInputState.inspectKeyboardActivateLatch = true;
            worldInteractionInputState.inspectKeyboardActivateNextRepeatTickNanoseconds = 0;
            result.heldItemHandled = true;
            return result;
        }

        GameplayWorldHit heldItemWorldHit = {};
        bool hasHeldItemWorldHit = false;

#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
        const bool heldItemPointerPressed = false;
        worldInteractionInputState.heldInventoryDropLatch = false;
#else
        const bool heldItemPointerPressed = pointerPolicy.leftMousePressed;
#endif

        if (!heldItemPointerPressed
            && worldInteractionInputState.heldInventoryDropLatch
            && !pointerPolicy.pointerOverPartyPortrait
            && worldReady
            && pWorldRuntime != nullptr)
        {
            const GameplayWorldPickRequest heldItemWorldPickRequest =
                pWorldRuntime->buildWorldPickRequest(
                    GameplayWorldPickRequestInput{
                        .screenX = input.pointerX,
                        .screenY = input.pointerY,
                        .screenWidth = input.screenWidth,
                        .screenHeight = input.screenHeight,
                        .includeRay = true,
                    });
            heldItemWorldHit = pWorldRuntime->pickHeldItemWorldTarget(heldItemWorldPickRequest);
            hasHeldItemWorldHit = true;
        }

        const HeldItemWorldInteractionResult heldItemWorldInteractionResult =
            updateHeldItemWorldInteraction(
                worldInteractionInputState,
                HeldItemWorldInteractionInput{
                    .heldItemActive = heldItemActive,
                    .leftMousePressed = heldItemPointerPressed,
                    .pointerOverPartyPortrait = pointerPolicy.pointerOverPartyPortrait,
                    .pickedHit = heldItemWorldHit,
                    .hasPickedHit = hasHeldItemWorldHit,
                    .pWorldRuntime = pWorldRuntime,
                });

        if (heldItemWorldInteractionResult.dropRequested)
        {
            const std::optional<GameplayHeldItemDropRequest> heldItemDropRequest =
                pWorldRuntime != nullptr ? pWorldRuntime->buildHeldItemDropRequest() : std::nullopt;
            dropHeldItemToActiveWorld(runtime, heldItemDropRequest);
        }

        result.heldItemHandled = true;
        return result;
    }

    overlayInteractionState.gameplayHudDropHeldItemRequested = false;

    if (!inspectModeActive || !worldReady)
    {
        clearWorldInteractionFrameState(screenState, overlayInteractionState, runtime);
        return result;
    }

    GameplayWorldPickRequest currentInteractionPickRequest = {};

    if (pWorldRuntime != nullptr)
    {
        currentInteractionPickRequest =
            pWorldRuntime->buildWorldPickRequest(
                GameplayWorldPickRequestInput{
                    .screenX = pointerPolicy.inspectScreenX,
                    .screenY = pointerPolicy.inspectScreenY,
                    .screenWidth = input.screenWidth,
                    .screenHeight = input.screenHeight,
                    .includeRay = true,
                });
    }

    HoverStateInput standardHoverInput = {};
    standardHoverInput.allowHover = inspectModeActive && worldReady;
    standardHoverInput.currentTickNanoseconds = currentTickNanoseconds;
    standardHoverInput.refreshIntervalNanoseconds = HoverInspectRefreshNanoseconds;
    standardHoverInput.pScreenRuntime = &runtime;
    standardHoverInput.interactionDepth =
        hoverInteractionDepth(runtime.settingsSnapshot(), pointerPolicy.useCenterGameplayPoint);
    standardHoverInput.hoverRequest =
        GameplayWorldHoverRequest{
            .probeKind = GameplayWorldHoverProbeKind::Standard,
            .primaryPickRequest = currentInteractionPickRequest,
            .updateTickNanoseconds = currentTickNanoseconds,
        };

    if (input.refreshWorldHover)
    {
        result.hover = updateHoverState(standardHoverInput, pWorldRuntime);
    }

    strikeWhirlwindSpins(runtime, spellService, standardHoverInput, targetQueries, currentInteractionPickRequest);

    if (runtime.settingsSnapshot().contextActionPopup && pWorldRuntime != nullptr && input.refreshWorldHover)
    {
        GameplayWorldHit contextActionHit = {};
        std::optional<std::string> contextActionEventStatusText;
        GameplayContextActionState &contextActionState = runtime.contextActionState();
        const uint64_t contextActionRefreshIntervalNanoseconds =
            contextActionState.visible ? ContextActionRefreshNanoseconds : ContextActionIdleRetryNanoseconds;
        const bool contextActionRayOriginChanged =
            contextActionPickRayOriginChanged(contextActionState, currentInteractionPickRequest);
        const bool contextActionRayDirectionChanged =
            contextActionPickRayDirectionChanged(contextActionState, currentInteractionPickRequest);
        const uint64_t effectiveRefreshIntervalNanoseconds = contextActionRayDirectionChanged
            ? ContextActionDirectionRefreshNanoseconds
            : (contextActionRayOriginChanged
                ? ContextActionRefreshNanoseconds
                : contextActionRefreshIntervalNanoseconds);
        const bool contextActionRefreshDue =
            contextActionState.lastUpdateNanoseconds == 0
            || currentTickNanoseconds < contextActionState.lastUpdateNanoseconds
            || currentTickNanoseconds - contextActionState.lastUpdateNanoseconds
                >= effectiveRefreshIntervalNanoseconds;

        if (contextActionRefreshDue)
        {
            std::optional<GameplayContextAction> contextAction =
                buildContextAction(*pWorldRuntime, result.hover.worldHit, result.hover.eventTargetStatusText);

            if (!contextAction)
            {
                contextActionHit =
                    pickKeyboardUseTarget(*pWorldRuntime, currentInteractionPickRequest);

                if (isSameActivationTarget(contextActionHit, result.hover.worldHit))
                {
                    contextActionEventStatusText = result.hover.eventTargetStatusText;
                }

                contextAction = buildContextAction(*pWorldRuntime, contextActionHit, contextActionEventStatusText);
            }

            setSingleContextAction(
                runtime,
                contextAction,
                currentTickNanoseconds,
                currentInteractionPickRequest);
        }
        else
        {
            const bool visibleActionInvalid = contextActionState.visible
                && contextActionState.primaryIndex >= contextActionState.actions.size();
            const bool visibleActionNoLongerActivatable = contextActionState.visible
                && !visibleActionInvalid
                && !pWorldRuntime->canActivateWorldHit(
                    contextActionState.actions[contextActionState.primaryIndex].worldHit,
                    GameplayInteractionMethod::Keyboard);

            if (visibleActionInvalid || visibleActionNoLongerActivatable)
            {
                runtime.clearContextActionState();
            }
        }
    }
    else if (!runtime.settingsSnapshot().contextActionPopup)
    {
        runtime.clearContextActionState();
    }

    GameplayWorldHit currentHit = {};
    bool currentHitRefreshed = false;
    const auto pickCurrentHit =
        [&]() -> GameplayWorldHit
        {
            if (!currentHitRefreshed && worldReady && pWorldRuntime != nullptr)
            {
                currentHit = pWorldRuntime->pickMouseInteractionTarget(currentInteractionPickRequest);
                currentHitRefreshed = true;
            }

            return currentHit;
        };

    const bool stealPressed = stealClickPressed(input, pointerPolicy);
    bool activationPressed = pointerPolicy.activationPressed;
    bool attackPressedNow = pointerPolicy.attackPressed;
    // The smart left click: the left button's Attack (Modern) or Use (Classic) uses what is under the cursor or
    // crosshair when Use could act on it, and attacks otherwise. The choice is made on the press and kept while the
    // button is held, so a held attack keeps striking; the other action keeps its own key. A gamepad's own button
    // for the action is not the left button and keeps its meaning (issue 124).
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    const bool smartClickEnabled = false;
#else
    const bool smartClickEnabled = runtime.settingsSnapshot().smartClick;
#endif
    const InputBinding attackBinding = runtime.settingsSnapshot().keyboard.binding(KeyboardAction::Attack);
    const bool leftAttacks =
        attackBinding.kind == leftButton.kind && attackBinding.mouseButton == leftButton.mouseButton;

    if (smartClickEnabled && (leftAttacks || leftUses))
    {
        using SmartClick = GameplayScreenState::WorldInteractionInputState::SmartClick;
        SmartClick &smartClick = worldInteractionInputState.smartClick;
        const bool leftPressed = input.leftMouseButton.held && (leftAttacks ? attackPressedNow : activationPressed);

        if (!leftPressed)
        {
            smartClick = SmartClick::None;
        }
        else if (smartClick == SmartClick::None)
        {
            // A steal click (Ctrl) stays an attack, which the steal then holds back until the button is released.
            // The choice looks through decorations without an event, as the Use it may become does.
            const GameplayWorldHit hit = stealPressed || pWorldRuntime == nullptr
                ? GameplayWorldHit{}
                : pWorldRuntime->pickMouseInteractionTarget(usePickRequest(currentInteractionPickRequest));
            const bool usable = hit.hasHit
                && pWorldRuntime != nullptr
                && pWorldRuntime->canActivateWorldHit(hit, GameplayInteractionMethod::Keyboard);
            smartClick = usable ? SmartClick::Use : SmartClick::Attack;
        }

        const bool smartUse = smartClick == SmartClick::Use;
        const bool smartAttack = smartClick == SmartClick::Attack;
        const bool padUse = activationPressed && input.gamepadActions[keyboardActionIndex(KeyboardAction::Use)].held;
        const bool padAttack =
            attackPressedNow && input.gamepadActions[keyboardActionIndex(KeyboardAction::Attack)].held;
        activationPressed = leftUses ? smartUse || padUse : activationPressed || smartUse;
        attackPressedNow = leftAttacks ? smartAttack || padAttack : attackPressedNow || smartAttack;
    }

    const bool worldAttackPressed =
        attackPressedNow
        && !stealClickHoldsAttack(worldInteractionInputState.stealClickLatch, input, stealPressed);

    if (worldAttackPressed
        || pointerPolicy.leftMousePressed
        || stealPressed
        || worldInteractionInputState.inspectMouseActivateLatch)
    {
        pickCurrentHit();
    }

    if (stealPressed
        && currentHit.kind == GameplayWorldHitKind::Actor
        && currentHit.actor
        && pWorldRuntime != nullptr)
    {
        GameplayRuntimeActorState actor = {};
        if (!pWorldRuntime->actorRuntimeState(currentHit.actor->actorIndex, actor) || actor.summonerMemberIndex >= 0)
        {
            return result;
        }

        TurnBasedCombatRuntime &turnBasedCombatRuntime = runtime.turnBasedCombatRuntime();
        Party *pMutableParty = pWorldRuntime->party();

        if (turnBasedCombatRuntime.active()
            && (pMutableParty == nullptr || !turnBasedCombatRuntime.beginPlayerActionOrFinishMovement(*pMutableParty)))
        {
            return result;
        }

        const bool stole = pWorldRuntime->tryStealFromActor(
            currentHit.actor->actorIndex,
            interactionRandomSeed(0x9e3779b9u),
            interactionRandomSeed(0x7f4a7c15u));

        if (stole)
        {
            if (turnBasedCombatRuntime.active() && pMutableParty != nullptr)
            {
                const size_t memberIndex = pMutableParty->activeMemberIndex();
                const Character *pMember = pMutableParty->member(memberIndex);
                const float recoverySeconds = pMember != nullptr ? pMember->recoverySecondsRemaining : 0.0f;
                turnBasedCombatRuntime.applyPlayerAction(*pMutableParty, memberIndex, recoverySeconds);
            }

            result.mouseActivationActivated = true;
            clearWorldHover(pWorldRuntime);
            return result;
        }
    }

    GameplayWorldHit keyboardActivationHit = {};

    // Use activates only what is under the cursor or crosshair. Unlike Trigger and the context popup, it never
    // falls back to the nearest interactable on screen.
    if (activationPressed && worldReady && pWorldRuntime != nullptr)
    {
        const GameplayWorldPickRequest keyboardActivationPickRequest =
            pWorldRuntime->buildWorldPickRequest(
                GameplayWorldPickRequestInput{
                    .screenX = pointerPolicy.inspectScreenX,
                    .screenY = pointerPolicy.inspectScreenY,
                    .screenWidth = input.screenWidth,
                    .screenHeight = input.screenHeight,
                    .includeRay = true,
                });
        keyboardActivationHit =
            pWorldRuntime->pickMouseInteractionTarget(usePickRequest(keyboardActivationPickRequest));
    }

    const KeyboardActivationInteractionResult keyboardActivationResult =
        updateKeyboardActivationInteraction(
            worldInteractionInputState,
            KeyboardActivationInteractionInput{
                .activationPressed = activationPressed,
                .allowInteraction = worldReady,
                .currentTickNanoseconds = currentTickNanoseconds,
                .currentHit = keyboardActivationHit,
                .pRuntime = &runtime,
                .pWorldRuntime = pWorldRuntime,
                .interactionMethod = GameplayInteractionMethod::Keyboard,
            });

    if (keyboardActivationResult.latched)
    {
        overlayInteractionState.activateInspectLatch = true;
    }
    else if (!activationPressed)
    {
        overlayInteractionState.activateInspectLatch = false;
    }

    if (keyboardActivationResult.activated)
    {
        result.keyboardActivationActivated = true;
        refreshWorldHover(standardHoverInput, pWorldRuntime);
        runtime.clearContextActionState();
    }

    const GameplayActionController::AttackActionDecision attackActionDecision =
        GameplayActionController::updateAttackAction(
            attackActionState,
            quickSpellState,
            GameplayActionController::AttackActionConfig{
                .attackPressed = worldAttackPressed,
                .hasReadyMember = hasReadyMember,
                .turnBased = runtime.turnBasedCombatRuntime().active(),
                .fastRepeat = runtime.settingsSnapshot().fastAttackRepeat,
                // Asked only while the key is held: a scan of the members, nothing more.
                .quickRecoveryMember = worldAttackPressed && pParty != nullptr
                    ? pParty->quickRecoveryReadyMember(GameplayActionController::HeldActionRepeatDebounceSeconds)
                    : std::nullopt,
            });

    // A quick member's own attack between the repeats (the user, 2026-11-26): it is the one who acts.
    if (attackActionDecision.quickRecoveryMember && pWorldRuntime != nullptr && pWorldRuntime->party() != nullptr)
    {
        pWorldRuntime->party()->setActiveMemberIndex(*attackActionDecision.quickRecoveryMember);
    }

    const auto runPartyAttack = [&](const GameplayActionController::AttackActionDecision &decision, bool swingShown)
    {
        pickCurrentHit();
        const GameplayWorldHit attackHit = pWorldRuntime != nullptr
            ? pWorldRuntime->pickPartyAttackTarget(currentInteractionPickRequest)
            : currentHit;
        const GameplayPartyAttackFrameInput partyAttackInput =
            pWorldRuntime != nullptr
            ? pWorldRuntime->buildPartyAttackFrameInput(currentInteractionPickRequest)
            : GameplayPartyAttackFrameInput{};
        result.attackAttempted = true;
        // A talent battle order lands at once: the Attack's swing or shot already played (its time is spent).
        const TalentOrderUse orderUse = {swingShown ? runtime.viewModelLink().swingWaitSeconds : 0.0f, swingShown};
        const std::function<bool(const std::string &)> useTalentOrder = [&](const std::string &talentId)
        {
            const std::vector<TalentDefinition> &talents = soloTalentTable().talents();
            const auto found = std::find_if(talents.begin(), talents.end(),
                [&](const TalentDefinition &talent) { return talent.id == talentId; });
            Party *pParty = pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr;
            Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
            if (found == talents.end() || pMember == nullptr || !talentReady(soloTalentTable(), *pMember, talentId))
            {
                return false;
            }
            const std::string status = useSoloTalent(runtime, spellService, standardHoverInput, targetQueries,
                currentInteractionPickRequest, uint32_t(found - talents.begin()), pickCurrentHit, false, &orderUse);
            // Every active starts a cooldown of at least a second when it acts; a refusal starts none.
            if (talentCooldownRemaining(*pMember, talentId) <= 0.0f)
            {
                return false;
            }
            if (!status.empty())
            {
                runtime.setStatusBarEvent(status);
            }
            return true;
        };
        executePartyAttack(
            runtime,
            spellService,
            partyAttackInput,
            standardHoverInput,
            targetQueries,
            decision,
            attackHit,
            swingShown,
            nullptr,
            useTalentOrder);
    };

    // The spell the battle orders cast on this press, if any (soloPressOrderSpell).
    std::optional<size_t> orderTarget;
    const auto pressOrderSpell = [&]() -> std::optional<std::string>
    {
        if (pWorldRuntime == nullptr)
        {
            return std::nullopt;
        }
        pickCurrentHit();
        return soloPressOrderSpell(runtime, spellService, *pWorldRuntime,
            pWorldRuntime->pickPartyAttackTarget(currentInteractionPickRequest), currentInteractionPickRequest,
            orderTarget);
    };

    // A solo dragon whose target is out of claw reach breathes at once, as a party dragon does: no swing and no
    // inhale (docs/solo_action/DRAGON.md). Battle orders casting a spell now show that cast instead, as below.
    const auto soloDragonBreathesNow = [&]() -> bool
    {
        const Party *pParty = pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr;
        const Character *pMember = pParty != nullptr ? pParty->activeMember() : nullptr;
        if (pMember == nullptr || soloBowDrawn(runtime, pMember) || pressOrderSpell())
        {
            return false;
        }
        const CharacterAttackProfile profile = GameMechanics::buildCharacterAttackProfile(
            *pMember,
            runtime.itemTable(),
            runtime.spellTable(),
            characterAttackTuningFromSettings(runtime.settingsSnapshot()));
        pickCurrentHit();
        return soloDragonBreathes(*pWorldRuntime, *pParty, *pMember, profile,
            pWorldRuntime->pickPartyAttackTarget(currentInteractionPickRequest), currentInteractionPickRequest);
    };

    // Turn-based combat waits only for a solo bow or crossbow. Attack still ends movement and casts orders at once.
    TurnBasedCombatRuntime &turns = runtime.turnBasedCombatRuntime();
    GameplayScreenRuntime::ViewModelLink &viewModel = runtime.viewModelLink();
    const Character *pAttacker = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (attackActionDecision.shouldAttemptAttack)
    {
        if (pAttacker != nullptr && ClassAbilities::whirlwindSpinning(*pAttacker))
        {
            // A Whirlwind under way is the attack: the press waits (a fresh one says so).
            result.attackAttempted = true;
            if (attackActionDecision.pressedThisFrame)
            {
                runtime.setStatusBarEvent(ClassAbilities::spinRefusal(*pAttacker).value_or(std::string()));
            }
        }
        else if (viewModel.swingWaiting)
        {
            result.attackAttempted = true;
        }
        else if (viewModel.meleeSwings && hasReadyMember && !turns.active() && pAttacker != nullptr
                 && !GameMechanics::canTakeGameplayAction(*pAttacker))
        {
            // The active member is still recovering: the press waits (a held key retries), no swing is shown.
            result.attackAttempted = true;
        }
        else if (viewModel.meleeSwings && hasReadyMember && !turns.active() && soloDragonBreathesNow())
        {
            runPartyAttack(attackActionDecision, false);
        }
        else if (viewModel.meleeSwings && hasReadyMember
                 && (!turns.active() || (turns.canBeginPlayerAction(*pParty) && soloBowDrawn(runtime, pAttacker)
                     && !pWorldRuntime->partyBreathFraction() && !pressOrderSpell())))
        {
            // Hold the queue through the draw. The shot itself spends the turn at Release.
            viewModel.turnBasedShot = turns.active();
            if (viewModel.turnBasedShot)
            {
                turns.registerPendingAction();
            }
            viewModel.swingWaiting = true;
            viewModel.blowReleased = false;
            viewModel.blowDirection.reset();
            viewModel.swingWaitSeconds = 0.0f;
            viewModel.swingRecoverySeconds = 0.0f;
            viewModel.waitIsCast = false;
            viewModel.quickCastWaiting = false;
            result.attackAttempted = true;
            // An Attack whose battle orders cast a spell now (their conditions at the target, a blow or shot order
            // above it) shows that spell's cast; the orders still decide at the release what is done.
            if (pAttacker != nullptr && !turns.active())
            {
                const std::optional<std::string> spellName = pressOrderSpell();
                viewModel.waitIsCast = spellName
                    && GameplaySpellActionController::prepareViewModelCast(
                        runtime, *pAttacker, *spellName, orderTarget);
            }
            if (pAttacker != nullptr && runtime.itemTable() != nullptr)
            {
                // The weapon's strongest element tints the swing's trail.
                ElementalDamageBonuses elements = ItemEnchantRuntime::characterAttackElementalDamageRange(
                    *pAttacker, CharacterAttackMode::Melee, runtime.itemTable(), runtime.specialItemEnchantTable())
                                                      .maximum;
                elements += ItemEnchantRuntime::characterWeaponDamageElements(
                    *pAttacker, CharacterAttackMode::Melee, runtime.itemTable());
                const std::vector<MeleeWeaponElement> weaponElements = meleeWeaponElementsFor(elements);
                viewModel.weaponElement = uint8_t(weaponElements.empty() ? MeleeWeaponElement::None
                                                                         : weaponElements.front());
            }
            ++viewModel.swingSerial;
            // Only a swing sounds at the press. Shots sound when the projectile leaves.
            if (const Character *pMember = viewModel.waitIsCast ? nullptr : pAttacker)
            {
                const ItemTable *pItems = runtime.itemTable();
                const ItemDefinition *pMain = pItems != nullptr && !pMember->equipmentRuntime.mainHand.broken
                    ? pItems->get(pMember->equipment.mainHand) : nullptr;
                const CharacterAttackMode mode = soloBowDrawn(runtime, pMember) ? CharacterAttackMode::Bow
                    : pMain != nullptr && pMain->skillGroup == "Blaster" ? CharacterAttackMode::Blaster
                                                                         : CharacterAttackMode::Melee;
                viewModel.swingRecoverySeconds = attackRecoverySeconds(runtime, pParty, *pMember, mode);
                if (mode == CharacterAttackMode::Melee)
                {
                    GameplayActionController::playMeleeSwingSound(
                        runtime, *pMember, runtime.itemTable(), pWorldRuntime->partyX(), pWorldRuntime->partyY(),
                        pWorldRuntime->partyFootZ() + 96.0f);
                }
            }
        }
        else
        {
            runPartyAttack(attackActionDecision, false);
        }
    }
    // A blow the view model never reports (its clip missing, the view model gone) still lands, after two seconds of
    // game time (the view model counts it).
    constexpr float SwingTimeoutSeconds = 2.0f;
    if (viewModel.swingWaiting && !viewModel.quickCastWaiting
        && (viewModel.blowReleased || viewModel.swingWaitSeconds > SwingTimeoutSeconds))
    {
        viewModel.swingWaiting = false;
        if (std::exchange(viewModel.turnBasedShot, false))
        {
            // A load can discard the turn while the arms are still drawing.
            if (!turns.active() || !turns.hasPendingActions())
            {
                return result;
            }
            turns.resolvePendingAction();
        }
        if (const std::optional<uint32_t> talentIndex = std::exchange(viewModel.talentAtBlow, std::nullopt))
        {
            const std::string status = useSoloTalent(runtime, spellService, standardHoverInput, targetQueries,
                currentInteractionPickRequest, *talentIndex, pickCurrentHit, true);
            if (!status.empty())
            {
                runtime.setStatusBarEvent(status);
            }
        }
        else if (viewModel.waitIsCast)
        {
            // A cast's recovery counts from the press too: the time the clip took comes off whatever the attack set
            // (the blow path is told nothing, so a fallback blow is not shortened twice).
            const float spent = viewModel.swingWaitSeconds;
            viewModel.swingWaitSeconds = 0.0f;
            runPartyAttack({.shouldAttemptAttack = true, .pressedThisFrame = true}, true);
            viewModel.fingerTarget.reset();
            Party *pCastParty = pWorldRuntime != nullptr ? pWorldRuntime->party() : nullptr;
            Character *pCaster =
                pCastParty != nullptr ? pCastParty->member(pCastParty->activeMemberIndex()) : nullptr;
            if (pCaster != nullptr)
            {
                pCaster->recoverySecondsRemaining = std::max(0.0f, pCaster->recoverySecondsRemaining - spent);
            }
        }
        else
        {
            runPartyAttack({.shouldAttemptAttack = true, .pressedThisFrame = true}, true);
        }
        viewModel.blowDirection.reset();
    }

    // A solo run's talent from the action bar (docs/solo_action/TALENTS.md).
    if (overlayInteractionState.soloTalentRequested)
    {
        const uint32_t talentIndex = *overlayInteractionState.soloTalentRequested;
        overlayInteractionState.soloTalentRequested.reset();
        const std::string status = useSoloTalent(runtime, spellService, standardHoverInput, targetQueries,
            currentInteractionPickRequest, talentIndex, pickCurrentHit);
        if (!status.empty())
        {
            runtime.setStatusBarEvent(status);
        }
        result.attackAttempted = true;
    }

    // A first-person hero's weapon cycling (its keys or the action bar's swap slot): the arms draw the next of the
    // melee weapon and the bow (of two weapons the next and the previous are the same one), and with the bow drawn Attack shoots
    // even at melee range. Not while a swing waits for its blow, nor again within the wheel's guard, nor with the
    // right button held: the wheel then scrolls the inspected item's text.
    const bool swapRequested = input.action(KeyboardAction::NextWeapon).pressed
        || input.action(KeyboardAction::PreviousWeapon).pressed
        || std::exchange(runtime.interactionState().soloWeaponSwapRequested, false);
    if (swapRequested && runtime.firstPersonHero() && !viewModel.swingWaiting && !rightMousePressed
        && pWorldRuntime != nullptr && pWorldRuntime->party() != nullptr
        && currentTickNanoseconds - viewModel.weaponCycleTickNanoseconds >= WeaponCycleGuardNanoseconds)
    {
        const Character *pMember = pWorldRuntime->party()->activeMember();
        if (pMember != nullptr && pMember->equipment.bow != 0 && !pMember->equipmentRuntime.bow.broken)
        {
            viewModel.bowSelected = !viewModel.bowSelected;
            viewModel.weaponCycleTickNanoseconds = currentTickNanoseconds;
        }
    }

    // MAW's Knight Charge: a lone Knight dashes at the monster under the cursor.
    if (input.action(KeyboardAction::KnightCharge).pressed && pWorldRuntime != nullptr
        && pWorldRuntime->party() != nullptr)
    {
        pickCurrentHit();
        const GameplayWorldHit chargeHit = pWorldRuntime->pickPartyAttackTarget(currentInteractionPickRequest);
        const std::optional<size_t> targetActorIndex =
            chargeHit.kind == GameplayWorldHitKind::Actor && chargeHit.actor
                ? std::optional<size_t>(chargeHit.actor->actorIndex)
                : std::nullopt;
        const std::optional<std::string> status =
            GameplayActionController::tryPartyCharge(*pWorldRuntime->party(), *pWorldRuntime, targetActorIndex);

        if (status && !status->empty())
        {
            runtime.setStatusBarEvent(*status);
        }
    }

    // The party's pet commands: pet_attack sends every pet at the monster under the cursor (the crosshair's), else at
    // the nearest one a quick spell would take; pet_defend toggles Defend and Aggressive (resolvePetCommand).
    const std::array<std::pair<KeyboardAction, PetCommand>, 6> petKeys = {{
        {KeyboardAction::PetAttack, PetCommand::Attack},
        {KeyboardAction::PetDefend, PetCommand::Defend},
        {KeyboardAction::PetStay, PetCommand::Stay},
        {KeyboardAction::PetFollow, PetCommand::Follow},
        {KeyboardAction::PetRecall, PetCommand::Recall},
        {KeyboardAction::PetAggressive, PetCommand::Aggressive},
    }};

    // The pad's pet buttons (Back with the D-pad's right and left): a tap is Attack or the next mode (Defend or
    // Aggressive, Stay, Follow), a hold Recall or the orders' ring.
    std::optional<PetCommand> padCommand;

    if (pWorldRuntime != nullptr && pWorldRuntime->party() != nullptr)
    {
        GameplayPetHudState &pad = runtime.interactionState().petHud;
        const uint64_t now = SDL_GetTicks();

        // The Command path's bond meter filling up is heard once (Feeding Frenzy is ready).
        const Character *pActive = pWorldRuntime->party()->activeMember();
        const SoloTalentTable &talents = soloTalentTable();
        const bool bondFull = pActive != nullptr && hasBondMeter(talents, *pActive) && talents.bond().maximum > 0.0f
            && pActive->talentState.bond >= talents.bond().maximum;

        if (bondFull && !pad.bondFull)
        {
            if (GameAudioSystem *pAudio = runtime.audioSystem())
            {
                pAudio->playSound(SummonerPetLooks::BondFullSoundId, GameAudioSystem::PlaybackGroup::Ui);
            }
        }

        pad.bondFull = bondFull;
        const GameplayButtonInputState &order = input.action(KeyboardAction::PetPadOrder);
        const GameplayButtonInputState &mode = input.action(KeyboardAction::PetPadMode);

        if (order.pressed)
        {
            pad.padOrderPressTicks = now;
            pad.padOrderHoldDone = false;
        }
        else if (order.held && !pad.padOrderHoldDone && now - pad.padOrderPressTicks >= PetPadHoldMilliseconds)
        {
            pad.padOrderHoldDone = true;
            padCommand = PetCommand::Recall;
        }
        else if (order.released && !pad.padOrderHoldDone)
        {
            pad.padOrderHoldDone = true;
            padCommand = PetCommand::Attack;
        }

        if (mode.pressed)
        {
            pad.padModePressTicks = now;
            pad.padModeHoldDone = false;
        }
        else if (mode.held && !pad.padModeHoldDone && now - pad.padModePressTicks >= PetPadHoldMilliseconds)
        {
            pad.padModeHoldDone = true;

            if (!pWorldRuntime->party()->summonedPets().empty())
            {
                GameplayMenuRing::openPetOrders(runtime);
            }
        }
        else if (mode.released && !pad.padModeHoldDone)
        {
            pad.padModeHoldDone = true;
            const PetMode current = pWorldRuntime->party()->petMode();
            padCommand = current == PetMode::Defend || current == PetMode::Aggressive ? PetCommand::Stay
                : current == PetMode::Stay ? PetCommand::Follow : PetCommand::Defend;
        }
    }

    for (const auto &[action, pressedCommand] : petKeys)
    {
        if ((!input.action(action).pressed && padCommand != pressedCommand) || pWorldRuntime == nullptr
            || pWorldRuntime->party() == nullptr)
        {
            continue;
        }

        // Defend toggles the stance; the command applied here is the one a guest's game sends to its host.
        const PetCommand command = resolvePetCommand(pressedCommand, pWorldRuntime->party()->petMode());

        std::optional<PetAttackTarget> target;

        if (command == PetCommand::Attack)
        {
            pickCurrentHit();
            const GameplayWorldHit hit = pWorldRuntime->pickPartyAttackTarget(currentInteractionPickRequest);
            // The crosshair's living actor, unless it is a pet in front of the party; a peaceful one is refused (pets
            // never start a fight with townsfolk). Without one, the nearest hostile a quick spell would take.
            const auto livingActor = [pWorldRuntime](size_t actorIndex, GameplayRuntimeActorState &actor)
            {
                return pWorldRuntime->actorRuntimeState(actorIndex, actor) && !actor.isDead
                    && actor.petKind == SummonedPetKind::None;
            };
            GameplayRuntimeActorState actor = {};
            bool found =
                hit.kind == GameplayWorldHitKind::Actor && hit.actor && livingActor(hit.actor->actorIndex, actor);

            if (!found)
            {
                const std::vector<size_t> visible = pWorldRuntime->spellActionVisibleHostileActorIndices();
                found = !visible.empty() && livingActor(visible.front(), actor) && actor.hostileToParty;
            }

            if (found)
            {
                target = PetAttackTarget{actor.actorId,
                    std::hypot(actor.preciseX - pWorldRuntime->partyX(), actor.preciseY - pWorldRuntime->partyY()),
                    petsReachActor(*pWorldRuntime, *pWorldRuntime->party(), actor.actorId), actor.hostileToParty};
            }
        }

        // A guest's game shows the change at once; the host, which runs the pets, does it too (never at a peaceful
        // actor: the host hears no target then).
        Party &party = *pWorldRuntime->party();
        const bool hadPets = !party.summonedPets().empty();
        const bool recallReady = party.petRecallCooldownSeconds() <= 0.0f;
        const std::string status = applyPetCommand(party, command, target, pWorldRuntime->isIndoorMap());
        pWorldRuntime->replicaPetOrder(uint8_t(command), target && target->hostile ? target->actorId : 0,
            target ? target->distanceToParty : 0.0f);

        if (!status.empty())
        {
            runtime.setStatusBarEvent(status);
        }

        const bool given = hadPets
            && (command == PetCommand::Attack ? target && party.petAttackActorId() == target->actorId
                : command == PetCommand::Recall ? recallReady : true);
        acknowledgePetCommand(runtime, *pWorldRuntime, command, given);
    }

    // The quick item ring or popup hides the world's hover text (its plate would lie over the ring's lowest slot), as
    // does a window over play.
    if (GameplayQuickItems::needsCursor(runtime) || GameplayModalOverlays::anyOpen(runtime))
    {
        runtime.clearWorldStatusBarHoverText();
        runtime.setWorldItemHoverLabel({}, 0, 0, 0);
    }
    // A solo run's bar slot under the free pointer says how to choose what goes on its key.
    else if (const std::string barHint = !mouseLookActive || cursorModeActive
                 ? GameplaySoloBarSelector::barHoverText(runtime, input.screenWidth, input.screenHeight,
                       input.pointerX, input.pointerY)
                 : std::string();
             !barHint.empty())
    {
        runtime.setStatusBarHoverText(barHint);
        runtime.setWorldItemHoverLabel({}, 0, 0, 0);
    }
    // The pet HUD under the free pointer: an order's name, what it does and its key; a pet's name, HP and the mode.
    else if (const std::string petHint = !mouseLookActive || cursorModeActive
                 ? GameplayPetHud::hoverText(runtime, input.screenWidth, input.screenHeight, input.pointerX,
                       input.pointerY)
                 : std::string();
             !petHint.empty())
    {
        runtime.setStatusBarHoverText(petHint);
        runtime.setWorldItemHoverLabel({}, 0, 0, 0);
    }
    else
    {
        runtime.setWorldStatusBarHoverText(result.hover.statusText);
        updateWorldItemHoverLabel(
            runtime, pWorldRuntime, result.hover, pointerPolicy.inspectScreenX, pointerPolicy.inspectScreenY);
    }

    return result;
}

bool GameplayInteractionController::soloBowTalentDrawn(GameplayScreenRuntime &runtime, const Character *pMember)
{
    return soloBowDrawn(runtime, pMember) || (runtime.soloRun() && pMember != nullptr
        && ClassWeapons::classBlasterInHand(*pMember, runtime.itemTable()));
}

bool GameplayInteractionController::dropHeldItemInFrontOfParty(GameplayScreenRuntime &runtime)
{
    const IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime();
    const std::optional<GameplayHeldItemDropRequest> dropRequest =
        pWorldRuntime != nullptr ? pWorldRuntime->buildHeldItemDropRequest() : std::nullopt;
    return dropHeldItemToActiveWorld(runtime, dropRequest);
}

bool GameplayInteractionController::isSameActivationTarget(
    const GameplayWorldHit &lhs,
    const GameplayWorldHit &rhs)
{
    if (!lhs.hasHit || !rhs.hasHit || lhs.kind != rhs.kind)
    {
        return false;
    }

    if (lhs.kind == GameplayWorldHitKind::Actor)
    {
        return lhs.actor.has_value()
            && rhs.actor.has_value()
            && lhs.actor->actorIndex == rhs.actor->actorIndex;
    }

    if (lhs.kind == GameplayWorldHitKind::WorldItem)
    {
        return lhs.worldItem.has_value()
            && rhs.worldItem.has_value()
            && lhs.worldItem->worldItemIndex == rhs.worldItem->worldItemIndex;
    }

    if (lhs.kind == GameplayWorldHitKind::Chest || lhs.kind == GameplayWorldHitKind::Corpse)
    {
        return lhs.container.has_value()
            && rhs.container.has_value()
            && lhs.container->sourceKind == rhs.container->sourceKind
            && lhs.container->sourceIndex == rhs.container->sourceIndex;
    }

    if (lhs.kind == GameplayWorldHitKind::EventTarget)
    {
        return lhs.eventTarget.has_value()
            && rhs.eventTarget.has_value()
            && lhs.eventTarget->targetKind == rhs.eventTarget->targetKind
            && lhs.eventTarget->targetIndex == rhs.eventTarget->targetIndex
            && lhs.eventTarget->secondaryIndex == rhs.eventTarget->secondaryIndex
            && lhs.eventTarget->eventIdPrimary == rhs.eventTarget->eventIdPrimary
            && lhs.eventTarget->eventIdSecondary == rhs.eventTarget->eventIdSecondary
            && lhs.eventTarget->triggeredEventId == rhs.eventTarget->triggeredEventId
            && lhs.eventTarget->specialTrigger == rhs.eventTarget->specialTrigger;
    }

    if (lhs.kind == GameplayWorldHitKind::Object)
    {
        return lhs.object.has_value()
            && rhs.object.has_value()
            && lhs.object->objectIndex == rhs.object->objectIndex;
    }

    return false;
}

void GameplayInteractionController::announceTakenWorldItem(
    GameplayScreenRuntime &runtime, const InventoryItem &item, size_t memberIndex, bool inHand)
{
    if (IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime())
    {
        GameplayWorldItemInspectState taken;
        taken.item = item;
        announceFoundItem(
            runtime, *pWorldRuntime, worldItemDisplayName(taken, runtime.itemTable()), memberIndex, inHand);
    }
}

void GameplayInteractionController::announceTakenWorldGold(GameplayScreenRuntime &runtime, const FoundGold &foundGold)
{
    if (IGameplayWorldRuntime *pWorldRuntime = runtime.worldRuntime())
    {
        announceFoundGold(runtime, *pWorldRuntime, foundGold);
    }
}
} // namespace OpenYAMM::Game
