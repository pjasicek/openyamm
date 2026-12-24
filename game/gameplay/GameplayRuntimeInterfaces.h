#pragma once

#include "game/events/EventRuntime.h"
#include "game/gameplay/PlayerId.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayActorShields.h"
#include "game/gameplay/GameplayWorldInteraction.h"
#include "game/gameplay/GameplayWorldPoint.h"
#include "game/gameplay/HouseDoors.h"
#include "game/gameplay/SummonerPetRules.h"
#include "game/items/WorldItemShape.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/ActorRulesetFacts.h"
#include "game/rules/BossRuntime.h"
#include "game/rules/PartyBlastFacts.h"
#include "game/tables/MonsterTable.h"

#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <optional>
#include <span>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace SummonerPetLooks
{
struct Counts;
}

// How far ahead of the party MAW's gather key tries to put what it brings, the nearer ones when a wall or a drop is in
// the way of the farther; at the party's feet when none will do.
inline constexpr std::array<float, 3> LootGatherDistances = {192.0f, 128.0f, 64.0f};

class ActorAiTrace;
class ISceneEventContext;
class ActorBehaviorRuntime;
class GameplayActorHitFeedback;
class GameplayProjectileService;
class MergedBolsterMonsterTable;
struct MapStatsEntry;
struct WorldAmbientSound;
struct GameplayMonsterSpawnRequest;
struct MapDeltaHeldItem;
struct MapKillProgress;
struct GameplayMinimapState;
struct GameplayMinimapLineState;
struct GameplayMinimapMarkerState;
struct GameplayInputFrame;
struct PartySpellCastResult;

struct GameplayWorldUiRenderState
{
    bool canRenderHudOverlays = false;
    bool renderGameplayHud = true;
    bool renderActorInspectOverlay = true;
    bool renderDebugFallbacks = false;
};

struct GameplayWorldMovementFrameDiagnostics
{
    static constexpr size_t MaxTimerEventIds = 8;

    bool collected = false;
    uint64_t totalNanoseconds = 0;
    uint64_t controllerNanoseconds = 0;
    uint64_t sceneAdvanceNanoseconds = 0;
    uint64_t actorColliderBuildNanoseconds = 0;
    uint64_t partyUpdateNanoseconds = 0;
    uint64_t movementDriverNanoseconds = 0;
    uint64_t movementInputNanoseconds = 0;
    uint64_t movementCollisionNanoseconds = 0;
    uint64_t movementTraceNanoseconds = 0;
    uint64_t movementContactsNanoseconds = 0;
    uint64_t movementConsequencesNanoseconds = 0;
    uint64_t partyRecoveryNanoseconds = 0;
    uint64_t partyTimedStateNanoseconds = 0;
    uint64_t partySpellStateNanoseconds = 0;
    uint64_t partyEffectsNanoseconds = 0;
    uint64_t timerNanoseconds = 0;
    uint64_t timerEventExecutionNanoseconds = 0;
    uint64_t timerEventApplyNanoseconds = 0;
    uint64_t partyEventApplyNanoseconds = 0;
    uint64_t pressurePlateNanoseconds = 0;
    uint64_t boundaryTransitionNanoseconds = 0;
    uint64_t actorQueueAndContactsNanoseconds = 0;
    uint32_t movementStepCount = 0;
    uint32_t timerEventsFired = 0;
    size_t storedTimerEventIdCount = 0;
    std::array<uint16_t, MaxTimerEventIds> timerEventIds = {};
};

struct GameplayChestItemState
{
    InventoryItem item = {};
    uint32_t itemId = 0;
    uint32_t quantity = 0;
    uint32_t goldAmount = 0;
    uint32_t goldRollCount = 0;
    bool isGold = false;
    uint8_t width = 1;
    uint8_t height = 1;
    uint8_t gridX = 0;
    uint8_t gridY = 0;
};

struct GameplayChestViewState
{
    uint32_t chestId = 0;
    uint16_t chestTypeId = 0;
    uint16_t flags = 0;
    uint8_t gridWidth = 0;
    uint8_t gridHeight = 0;
    std::vector<GameplayChestItemState> items;
    std::vector<GameplayChestItemState> hiddenItems;
};

struct GameplayCorpseViewState
{
    bool fromSummonedMonster = false;
    uint32_t sourceIndex = 0;
    std::string title;
    std::vector<GameplayChestItemState> items;
};

struct GameplayWorldItemInspectState
{
    InventoryItem item = {};
    uint32_t goldAmount = 0;
    bool isGold = false;
    // The party dropped or threw it (SpriteAttrDroppedByPlayer): its own item, which the loot filter never takes.
    bool droppedByPlayer = false;
};

enum class ActorAiAnimationState : uint8_t
{
    Standing = 0,
    Walking = 1,
    AttackMelee = 2,
    AttackRanged = 3,
    GotHit = 4,
    Dying = 5,
    Dead = 6,
    Bored = 7,
};

// Charges (MonsterModifiers charge) on a map since it loaded: started, and how they ended.
struct GameplayChargeCounts
{
    uint32_t started = 0;
    uint32_t hits = 0;
    uint32_t misses = 0;
    // Frenzies (MonsterModifierSet::frenzy) started so far.
    uint32_t frenzies = 0;
    // Detonations (MonsterModifierSet::detonate): charges started, blasts, charges cancelled.
    uint32_t detonations = 0;
    uint32_t blasts = 0;
    uint32_t cancels = 0;
};

enum class ActorTurnBasedMode : uint8_t
{
    // Real-time play: actors attack whenever their recovery cooldown allows.
    RealTime,
    // Turn-based wait stage: actors move but never attack.
    MoveOnly,
    // Turn-based attack and movement stages: actors hold position and only granted actors take their action.
    Hold,
};

// What the rules read of an actor, without the presentation GameplayRuntimeActorState carries (animation, shield,
// behaviour clips): cheap enough for a pass over every actor each frame (audit ROB-2-5).
struct GameplayActorRulesView
{
    uint32_t actorId = 0;
    int16_t monsterId = 0;
    float preciseX = 0.0f;
    float preciseY = 0.0f;
    float preciseZ = 0.0f;
    uint16_t radius = 0;
    bool isDead = false;
    bool isInvisible = false;
    bool hostileToParty = false;
    bool hasDetectedParty = false;
    // Fights for the party (a summon, a reanimated or controlled monster: ally 999).
    bool partyAlly = false;
    int currentHp = 0;
    int maxHp = 0;
    ActorRulesetFacts rulesetFacts;
};

// The Arcane school's marks on a monster (docs/plans/ARCANE_IMPLEMENTATION.md phase 2; numbers in
// game/rules/ArcaneSpellRules.h). Saved and replicated with the actor's other effects, run down by the same timers;
// Dispel Magic clears every timer, not the Power Draw flag. Arcane Cage's hold itself is the paralysis
// (paralyzeRemainingSeconds); cageRemainingSeconds only marks that the cage holds it, for its look and the checks.
struct GameplayActorArcaneState
{
    // Silence: no spells and no magical missiles (its other blows and physical missiles still work); unlike a solo
    // run's Challenge (silenceRemainingSeconds), which stops every shot.
    float silenceRemainingSeconds = 0.0f;
    // Arcane Mark: the monster takes markDamagePercent more from party spells; a Grandmaster's mark jumps on death.
    float markRemainingSeconds = 0.0f;
    int markDamagePercent = 0;
    bool markJumps = false;
    // Spell Reaver: the monster's nine magic resistances count half.
    float reaverRemainingSeconds = 0.0f;
    float cageRemainingSeconds = 0.0f;
    // Power Draw has refunded spell points from this monster once.
    bool powerDrawn = false;
    // Warding Rune: the monster cannot move (it still attacks and casts where it stands).
    float rootRemainingSeconds = 0.0f;
    // Time Stop: the monster is frozen, its AI, movement, animation and other timers with it. Real seconds the world
    // runs down itself (IGameplayWorldRuntime::timeStop), not the actor's spell timers, and only while it lives.
    float timeStopRemainingSeconds = 0.0f;
    // Bulwark (a Summoner's spell): the monster attacks the pet body tauntActorId before any other target while the
    // time runs and the pet lives.
    float tauntRemainingSeconds = 0.0f;
    uint32_t tauntActorId = 0;
};

// How a push treats the actor's hit reaction (IGameplayWorldRuntime::pushActor).
enum class ActorPushStagger : uint8_t
{
    // It staggers whatever it was doing: Force Wave, MAW's dragon bites, Thunderclap.
    Force,
    // By the ordinary hit-reaction rules (a never-stagger monster, monster modifiers, a wind-up, MAW's limit on
    // ranged reactions): the Jarl's blows.
    Normal,
    // The push alone.
    None,
};

// Only the changing inputs needed to keep deferring an event-free, offscreen idle pose.
struct GameplayIdleActorPose
{
    uint32_t actorId;
    int16_t monsterId;
    ActorAiAnimationState animation;
    float ticks;
    float x, y, z;
    float visualScale;
    float drawScale;
    int bodyHeight;
};

struct GameplayRuntimeActorState
{
    uint32_t actorId = 0;
    uint32_t group = 0;
    float yawRadians = 0.0f;
    // Original placement or spawn heading. Models with a traverse joint keep their pedestal at this angle.
    float placementYawRadians = 0.0f;
    ActorAiAnimationState animationState = ActorAiAnimationState::Standing;
    float animationTimeTicks = 0.0f;
    // Presentation observes the same action clock and movement as combat; it never drives either.
    float actionSeconds = 0.0f;
    float velocityX = 0.0f;
    float velocityY = 0.0f;
    // Horizontal speed the AI asked for before collision (0 when not moving): what velocity would be without walls.
    float intendedSpeed = 0.0f;
    // Pursuing or fleeing (moving at twice the wander speed): a 3D model prefers its run clip.
    bool hurrying = false;
    // A skirmisher's footwork (strafe attack, evade, circle, back-off: MM9's Strafe and Backpedal states, which face
    // the target), from the AI's skirmish phase in any world: its model keeps the AI's facing. While the AI backs it
    // away (skirmishBackpedals) the model plays its backpedal clip, or its gait reversed without one; every other move
    // plays the gait forwards at any angle, as MM9's Strafe state does (docs/mm9_rework/MM9_ANIMATION_AUDIT.md A2).
    bool footwork = false;
    bool backpedalling = false;
    bool castingSpell = false;
    bool secondaryAttack = false;
    uint32_t castingSpellId = 0;
    bool attackImpactTriggered = false;
    // Action seconds still to run once the attack applies at its sprite's contact frame; 0 when it applies at the end.
    float attackImpactLeadSeconds = 0.0f;
    float visualScale = 1.0f;
    int16_t monsterId = 0;
    // Its npc.txt row when it is a placed NPC (talking opens that NPC's topics), else 0.
    int16_t npcId = 0;
    int32_t mm9RudeId = 0;
    uint32_t mm9SourceObjectIndex = 0;
    float preciseX = 0.0f;
    float preciseY = 0.0f;
    float preciseZ = 0.0f;
    uint16_t radius = 0;
    // Collision height: indoors at least 2 x radius + 2, so wide monsters fit the floor/ceiling sweep.
    uint16_t height = 0;
    // The actor's own height (map placement or descriptor), unpadded; presentation (3D model scale) uses this.
    uint16_t bodyHeight = 0;
    // Its 3D model's scale against its binding's (scene draw_scale); when set it replaces bodyHeight's ratio to the
    // descriptor's height. 0: none.
    float drawScale = 0.0f;
    // Where the party aims at it, above its feet (actorTargetHeight: on its 3D model when that is shorter).
    float targetHeight = 0.0f;
    // The items it holds (MapDeltaActor::heldItems), owned by the world runtime for the frame; null or empty: none.
    // heldItemsHidden: a routine put them down for now (Mm9AiRoutineStep hide_items).
    const std::vector<MapDeltaHeldItem> *pHeldItems = nullptr;
    bool heldItemsHidden = false;
    bool isDead = false;
    bool isInvisible = false;
    // Resting until hurt or woken (the scene's dormant; evt.WakeGroup).
    bool dormant = false;
    bool hostileToParty = false;
    bool partyControlled = false;
    bool hasDetectedParty = false;
    bool combatTargetingParty = false;
    // The party member whose spell summoned the actor, -1 for none.
    int32_t summonerMemberIndex = -1;
    // The body of a Summoner's pet and the player whose party it serves (SummonerPetRuntime); None for other actors.
    SummonedPetKind petKind = SummonedPetKind::None;
    PlayerId petOwnerPlayer = LocalPlayer;
    PetBodyNumbers petNumbers;
    int currentHp = 0;
    int maxHp = 0;
    // What the ruleset resolved for the actor (empty under Standard).
    ActorRulesetFacts rulesetFacts;
    // Its Arcane marks (a Time Stop's freeze holds its model still; the held looks follow them).
    GameplayActorArcaneState arcane;
    // A behaviour script's clip role (actors.yml `script_clips`; `fidget` the binding's own fidget) and its playback
    // time; empty when none plays. Past its end it holds its last frame, loops, or releases the actor's own animation.
    std::string scriptedClip;
    // Clips that follow scriptedClip in order (a map script's clip sequence); the end rule applies to the last one.
    std::vector<std::string> scriptedClipThen;
    float scriptedClipSeconds = 0.0f;
    enum class ScriptedClipEnd : uint8_t
    {
        Hold,
        Loop,
        Release,
    };
    ScriptedClipEnd scriptedClipEnd = ScriptedClipEnd::Hold;
    // The scripted clip shows while the body moves too (EventRuntimeState::ActorPresentation::overMotion).
    bool scriptedClipOverMotion = false;
    // Hit flash mixed over the sprite or model (GameplayActorHitFeedback), 0 when none.
    float hitFlash = 0.0f;
    // Multiplier of the model's emission (a frenzy's glow, GameplayActorModifiers), 1 when none.
    float emissionMultiplier = 1.0f;
    // Energy shield (GameplayActorShields); `present` is false for every monster without a shield profile.
    GameplayActorShieldView shield;
    // The target an actor with tactics is engaging (ActorBehaviorRuntime; its attack aim point), for a model whose
    // look follows its combat target (actors.yml `look.target: combat`). Unset for every other actor.
    bool hasAimTarget = false;
    float aimTargetX = 0.0f;
    float aimTargetY = 0.0f;
    float aimTargetZ = 0.0f;
    // An idle turret scanning (tactics `scan`): its look holds `hold_clip` and pitches its nodes to aimScanPitchRadians
    // (the body's yaw is the scan itself). Unset for every other actor.
    bool aimScanning = false;
    float aimScanPitchRadians = 0.0f;
    // An actor on MM9's loop (MM9_AMBIENT_ANIMATION.md section 2.4): its model's look turns only toward the target its
    // AI holds (the party, or another actor's head at heldTarget*) or toward the party talking to it, never toward a
    // party that is merely near; headTurn false (its row's HeadTurn 0): its head turns toward nothing.
    bool looksAtHeldTarget = false;
    bool headTurn = true;
    bool holdsPartyTarget = false;
    bool holdsActorTarget = false;
    float heldTargetX = 0.0f;
    float heldTargetY = 0.0f;
    float heldTargetZ = 0.0f;
};

struct GameplayCombatFeedbackEvent
{
    enum class PetDamage : uint8_t
    {
        None,
        Dealt,
        Taken,
    };

    size_t actorIndex = 0;
    int damage = 0;
    // Points a raised energy shield took instead (the body took none): shown as a blue number.
    int shieldDamage = 0;
    int experience = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float height = 0.0f;
    bool killed = false;
    // A critical hit: its number pops (CombatFloatingText).
    bool critical = false;
    // A blow or missile that missed the monster (or did it no harm): "Miss" floats instead of a number.
    bool miss = false;
    PetDamage petDamage = PetDamage::None;
};

enum class GameplayActorControlMode : uint8_t
{
    None = 0,
    Charm = 1,
    Berserk = 2,
    Enslaved = 3,
    ControlUndead = 4,
    Reanimated = 5,
};

// How long evt.TurnActor's "for good" lasts: a control that never runs out in play (about thirty years).
constexpr float TurnedForGoodSeconds = 1.0e9f;

// A monster that fights for the party for good (MAW's Ally 9999): a summon, controlled undead, the reanimated. A
// charmed or berserk monster is only borrowed.
inline bool gameplayActorFightsForParty(GameplayActorControlMode mode)
{
    return mode == GameplayActorControlMode::Enslaved || mode == GameplayActorControlMode::ControlUndead
        || mode == GameplayActorControlMode::Reanimated;
}

// A monster the party's mind spell turned for a while (Charm, Berserk): what it kills, and its own death at another
// monster's hand, are the party's doing (MonsterKillReward::mindControlled).
inline bool gameplayActorMindControlled(GameplayActorControlMode mode)
{
    return mode == GameplayActorControlMode::Charm || mode == GameplayActorControlMode::Berserk;
}

enum class GameplayActorAiType : uint8_t
{
    Suicide = 0,
    Wimp = 1,
    Normal = 2,
    Aggressive = 3,
};

enum class GameplayActorAttackAbility : uint8_t
{
    Attack1 = 0,
    Attack2 = 1,
    Spell1 = 2,
    Spell2 = 3,
};

// An Arcane effect a party spell lays on a monster through IGameplayWorldRuntime::applyActorArcaneEffect.
enum class GameplayActorArcaneEffectKind : uint8_t
{
    Mark,
    Reaver,
    PowerDrawn,
    // Warding Rune's root for `seconds` (already through diminishing returns).
    Root,
    // Time Stop's freeze for `seconds`.
    TimeStop,
    // Bulwark: the monster attacks the pet body `sourceActorId` for `seconds` (a new taunt replaces an older one).
    Taunt,
};

struct GameplayActorArcaneEffect
{
    GameplayActorArcaneEffectKind kind = GameplayActorArcaneEffectKind::Mark;
    float seconds = 0.0f;
    // Taunt: the pet body it must attack.
    uint32_t sourceActorId = 0;
    // Mark: its percent and whether it jumps on death.
    int percent = 0;
    bool jumps = false;
    // Reaver at Master: the monster's own buffs end too.
    bool stripBuffs = false;
};

struct GameplayActorInspectState
{
    std::string displayName;
    std::string previewTextureName;
    size_t uniqueActorIndex = static_cast<size_t>(-1);
    int16_t monsterId = 0;
    int16_t previewPaletteId = 0;
    int previewYOffset = -40;
    int currentHp = 0;
    int maxHp = 0;
    int armorClass = 0;
    MonsterTable::MonsterStatsEntry::DamageProfile attack1Damage = {};
    // The missile, and so the element, of a first attack that is not its row's (a placed monster's own); else empty.
    std::string attack1MissileType;
    MonsterTable::MonsterStatsEntry::DamageProfile attack2Damage = {};
    int attack2Chance = 0;
    bool hasSpell1 = false;
    bool hasSpell2 = false;
    std::string spell1Name;
    std::string spell2Name;
    uint32_t spell1SkillLevel = 0;
    SkillMastery spell1SkillMastery = SkillMastery::None;
    uint32_t spell2SkillLevel = 0;
    SkillMastery spell2SkillMastery = SkillMastery::None;
    bool isDead = false;
    float slowRemainingSeconds = 0.0f;
    float stunRemainingSeconds = 0.0f;
    float paralyzeRemainingSeconds = 0.0f;
    float fearRemainingSeconds = 0.0f;
    float shrinkRemainingSeconds = 0.0f;
    float darkGraspRemainingSeconds = 0.0f;
    float blindRemainingSeconds = 0.0f;
    float armorClassHalvedRemainingSeconds = 0.0f;
    // A solo run's talents (GameplayActorSpellEffectState): cannot shoot or cast, movement alone slowed, deals less.
    float silenceRemainingSeconds = 0.0f;
    float moveSlowRemainingSeconds = 0.0f;
    float demoralizeRemainingSeconds = 0.0f;
    // How long the actor's charm, berserk or enslavement (controlMode) still holds.
    float controlRemainingSeconds = 0.0f;
    float dayOfProtectionRemainingSeconds = 0.0f;
    float hourOfPowerRemainingSeconds = 0.0f;
    float painReflectionRemainingSeconds = 0.0f;
    float hammerhandsRemainingSeconds = 0.0f;
    float hasteRemainingSeconds = 0.0f;
    float shieldRemainingSeconds = 0.0f;
    float stoneskinRemainingSeconds = 0.0f;
    float blessRemainingSeconds = 0.0f;
    float fateRemainingSeconds = 0.0f;
    float heroismRemainingSeconds = 0.0f;
    std::string pendingSelfBuffName;
    GameplayActorControlMode controlMode = GameplayActorControlMode::None;
    // What the ruleset resolved for the actor (MAW: its level and boss affix); empty under Standard.
    ActorRulesetFacts rulesetFacts;
    GameplayActorArcaneState arcane;
};

// A map object a right-click inspects (a destructible with a title: a Ward Heart): what it is and how much is left.
struct GameplayWorldObjectInspectState
{
    std::string title;
    std::string description;
    int currentHp = 0;
    int maxHp = 0;
};

// A new timed effect also takes a row in the monster popup's table (ActorActiveEffects.cpp).
struct GameplayActorSpellEffectState
{
    float slowRemainingSeconds = 0.0f;
    float slowMoveMultiplier = 1.0f;
    float slowRecoveryMultiplier = 1.0f;
    float stunRemainingSeconds = 0.0f;
    float paralyzeRemainingSeconds = 0.0f;
    float fearRemainingSeconds = 0.0f;
    float blindRemainingSeconds = 0.0f;
    float controlRemainingSeconds = 0.0f;
    GameplayActorControlMode controlMode = GameplayActorControlMode::None;
    float shrinkRemainingSeconds = 0.0f;
    float shrinkDamageMultiplier = 1.0f;
    float shrinkArmorClassMultiplier = 1.0f;
    float armorClassHalvedRemainingSeconds = 0.0f;
    float darkGraspRemainingSeconds = 0.0f;
    // A solo run's talents (docs/solo_action/ARCHETYPES_BUILD.md): the actor cannot shoot or cast (Challenge), walks
    // slower while its attacks keep their pace (Hamstring), and deals less as under Shrinking Ray or Dark Grasp
    // (Demoralizing Shout).
    float silenceRemainingSeconds = 0.0f;
    float moveSlowRemainingSeconds = 0.0f;
    float moveSlowMultiplier = 1.0f;
    float demoralizeRemainingSeconds = 0.0f;
    float dayOfProtectionRemainingSeconds = 0.0f;
    int dayOfProtectionPower = 0;
    float hourOfPowerRemainingSeconds = 0.0f;
    int hourOfPowerPower = 0;
    float painReflectionRemainingSeconds = 0.0f;
    float hammerhandsRemainingSeconds = 0.0f;
    int hammerhandsPower = 0;
    float hasteRemainingSeconds = 0.0f;
    float shieldRemainingSeconds = 0.0f;
    float stoneskinRemainingSeconds = 0.0f;
    int stoneskinPower = 0;
    float blessRemainingSeconds = 0.0f;
    int blessPower = 0;
    float fateRemainingSeconds = 0.0f;
    int fatePower = 0;
    float heroismRemainingSeconds = 0.0f;
    int heroismPower = 0;
    bool hostileToParty = false;
    bool hasDetectedParty = false;
    GameplayActorArcaneState arcane;
};

struct GameplayActorTargetPolicyState
{
    int16_t monsterId = 0;
    int16_t relationMonsterId = 0;
    uint32_t group = 0;
    float preciseZ = 0.0f;
    uint16_t height = 0;
    bool hostileToParty = false;
    GameplayActorControlMode controlMode = GameplayActorControlMode::None;
    uint32_t actorId = 0;
    // The monster that last hit it (the original's lastCharacterIdToHit): it fights that one back at long range.
    std::optional<uint32_t> lastActorAttackerId;
    // The body of a Summoner's pet (SummonerPetRules.h), None for any other actor.
    SummonedPetKind petKind = SummonedPetKind::None;
    // Hostile to the party and aware of it: a fight a pet may join (it never starts one).
    bool engagedWithParty = false;
    // A pet's taunt reach (PetActorOrders::tauntReach; SummonerPetRules petTaunts), 0 for any other actor.
    float petTauntReach = 0.0f;
    // A monster under a pet's Bulwark: the pet body it attacks before any other target (0: none).
    uint32_t tauntedByActorId = 0;
};

// A pet body to put beside its summoner (IGameplayWorldRuntime::spawnPetBody).
struct GameplayPetBodyRequest
{
    SummonedPetKind kind = SummonedPetKind::None;
    PlayerId ownerPlayer = LocalPlayer;
    uint32_t ownerMemberIndex = 0;
    int16_t monsterId = 0;
    PetBodyNumbers numbers;
    int currentHp = 1;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    // Its model's size against its binding's (a Greater Summoning champion's 1.5); 0 for its own.
    float drawScale = 0.0f;
};

// What the party's spells keep on a pet body (SummonerPetRuntime -> IGameplayWorldRuntime::updatePetBody): its ward
// when the party set it (a cast, its end; the body's own ward otherwise comes back to the record), Empower Ally's Haste
// (the body's Haste lasts at least this long), and damage Spirit Link moved to it (the ward takes it first; it never
// leaves the body below 1 HP). The ward lives on the body, not saved with the map (the record keeps it).
struct PetBodyEffects
{
    std::optional<int> wardHp;
    float hasteSeconds = 0.0f;
    int pendingDamage = 0;
    // Last Stand: the body dies now, for its summoner.
    bool kill = false;
};

// A pet body as the world has it (IGameplayWorldRuntime::collectPetBodies).
struct GameplayPetBodyState
{
    uint32_t actorId = 0;
    SummonedPetKind kind = SummonedPetKind::None;
    PlayerId ownerPlayer = LocalPlayer;
    int32_t ownerMemberIndex = -1;
    int currentHp = 0;
    bool dead = false;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    // Its body: radius, height and whether it flies (its monster row's Fly).
    float radius = 0.0f;
    float height = 0.0f;
    bool flies = false;
    // The actor it fights now (0: none), and whether the party's Attack command ended for it (the target died, went
    // or passed the leash) since the last orders.
    uint32_t targetActorId = 0;
    uint32_t attackActorId = 0;
    bool attackEnded = false;
    // Its Ward Ally shield left.
    int wardHp = 0;
};

struct GameplayActorTargetPolicyResult
{
    bool canTarget = false;
    int relationToTarget = 0;
    float engagementRange = 0.0f;
};

struct GameplayActorAttackChoiceResult
{
    GameplayActorAttackAbility ability = GameplayActorAttackAbility::Attack1;
    uint32_t nextDecisionCount = 0;
};

struct GameplayActorAttackConstraintState
{
    bool attack1IsRanged = false;
    bool attack2IsRanged = false;
    bool blindActive = false;
    bool darkGraspActive = false;
    // A solo run's Challenge talent: the actor may not shoot or cast.
    bool silenced = false;
    // Arcane Silence: the actor may not cast or fire a magical missile (an attack's missile of any damage type but
    // physical); the attackNIsMagical flags say which of its attacks are such.
    bool spellSilenced = false;
    bool attack1IsMagical = false;
    bool attack2IsMagical = false;
    bool rangedCommitAllowed = true;
};

struct GameplayPartySpellProjectileRequest
{
    uint32_t casterMemberIndex = 0;
    uint32_t spellId = 0;
    // The spell whose row gives the missile its object, impact object and sound: the cast's own spell when spellId is
    // the one it casts as (castsAsSpellId); 0: spellId.
    uint32_t lookSpellId = 0;
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;
    int damage = 0;
    CombatDamageType damageType = CombatDamageType::Physical;
    float sourceX = 0.0f;
    float sourceY = 0.0f;
    float sourceZ = 0.0f;
    float targetX = 0.0f;
    float targetY = 0.0f;
    float targetZ = 0.0f;
    uint32_t effectSoundIdOverride = 0;
    uint32_t impactSoundIdOverride = 0;
    bool turnBasedPendingAction = false;
    // The actor the spell was aimed at, for rules whose missiles home (MAW).
    std::optional<size_t> targetActorIndex;
    // Its damage was a critical hit (the status line and combat log say so where it lands).
    bool critical = false;
    // It homes on targetActorIndex as a weapon's homing missile does (Magic Arrow, which always hits).
    bool homing = false;
    // An Arcane missile: it homes for its whole flight and, when its target dies, turns on the nearest living hostile
    // monster it can see (ArcaneSpell::MissilesRetargetRange).
    bool retargetHoming = false;
    // A solo run's Arc talent: the missile leaps on from the monster it strikes to this many more, each within
    // chainRadius of the one before and struck at chainShare of its damage (ProjectileState::chainLeft).
    uint8_t chainCount = 0;
    float chainShare = 0.0f;
    float chainRadius = 0.0f;
    // What the caster's rules noted for its blast on a party (CombatRules::partyBlastFacts), filled on the caster's
    // own game.
    std::optional<PartyBlastFacts> partyBlast;
    // The missile shatters where it ends into one shard per damage here, each rolled at the cast (Ice Blast's ball
    // and its projectileCount shards); empty: it strikes as itself. A set bit: that shard's damage was a critical hit.
    std::vector<int> falloutDamages;
    uint32_t falloutCriticalMask = 0;
};

enum class GameplayProjectileVisualMode
{
    SpriteBillboard,
    FxOnly,
};

struct GameplayProjectilePresentationState
{
    uint32_t projectileId = 0;
    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t objectFlags = 0;
    GameplayProjectileVisualMode visualMode = GameplayProjectileVisualMode::SpriteBillboard;
    uint16_t radius = 0;
    uint16_t height = 0;
    int spellId = 0;
    // The monster that threw it (0: party, event or unknown), for per-monster enhanced visuals.
    int16_t sourceMonsterId = 0;
    std::string objectName;
    std::string objectSpriteName;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float velocityX = 0.0f;
    float velocityY = 0.0f;
    float velocityZ = 0.0f;
    uint32_t timeSinceCreatedTicks = 0;
    int16_t sectorId = -1;
    bool isSettled = false;
};

// An item lying on the ground (or dropped and still falling), for its 3D model.
struct GameplayWorldItemPresentationState
{
    // Stable while the item lies there: the world's item id outdoors, its map object index indoors.
    uint32_t key = 0;
    uint32_t itemId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    int16_t sectorId = -1;
    // In flight or sliding: drawn flat at its simulated height; at rest it is fitted to the ground under it.
    bool moving = false;
    // Floats where it was placed (NoGravity objects): never fitted to the ground.
    bool floating = false;
    // A treasure bag holding loot rather than an item: it draws lootBagModelBinding().
    bool lootBag = false;
    WorldItemSparkle sparkle = WorldItemSparkle::None;
    // A placed item's authored pose (a scene world item's `pose`): drawn turned so, resting on its position.
    std::optional<WorldItemPose> pose;
};

// A projectile that ended (hit something or ran out of lifetime) and where it stopped, so its flight effect can
// reach that point before it fades.
struct GameplayProjectileEndPresentationState
{
    uint32_t projectileId = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
};

struct GameplayProjectileImpactPresentationState
{
    uint32_t effectId = 0;
    uint16_t objectDescriptionId = 0;
    uint16_t objectSpriteId = 0;
    uint16_t objectSpriteFrameIndex = 0;
    uint16_t sourceObjectFlags = 0;
    int sourceSpellId = 0;
    int16_t sourceMonsterId = 0;
    // The unit direction the projectile flew when it struck; zero when unknown.
    float flightDirectionX = 0.0f;
    float flightDirectionY = 0.0f;
    float flightDirectionZ = 0.0f;
    std::string objectName;
    std::string objectSpriteName;
    std::string sourceObjectName;
    std::string sourceObjectSpriteName;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    uint32_t timeSinceCreatedTicks = 0;
    uint32_t lifetimeTicks = 0;
    int16_t sectorId = -1;
    size_t targetActorIndex = static_cast<size_t>(-1);
    bool freezeAnimation = false;
};

struct GameplayHeldItemDropRequest
{
    InventoryItem item = {};
    float sourceX = 0.0f;
    float sourceY = 0.0f;
    float sourceZ = 0.0f;
    float yawRadians = 0.0f;
};

struct GameplayPartyAttackActorFacts
{
    size_t actorIndex = 0;
    int16_t monsterId = 0;
    std::string displayName;
    GameplayWorldPoint position = {};
    uint16_t radius = 0;
    uint16_t height = 0;
    // Where a party shot aims at it: GameplayRuntimeActorState::targetHeight, raised toward its top when the line from
    // the party to there is blocked and a higher one is clear (GameMechanics::clearPartyShotAimHeight).
    float targetHeight = 0.0f;
    int currentHp = 0;
    int maxHp = 0;
    int effectiveArmorClass = 0;
    int hourOfPowerPower = 0;
    ActorRulesetFacts rulesetFacts;
    bool isDead = false;
    bool isInvisible = false;
    bool hostileToParty = false;
    bool visibleForFallback = false;
    bool lineOfSightToParty = true;
    // A named, guarded, quest or scripted encounter can be wounded but never executed.
    bool protectedFromExecution = false;
};

// A debuff a party member's hit leaves on an actor (MAW's Death Grasp and Icy Touch).
enum class GameplayActorHitDebuff : uint8_t
{
    DarkGrasp,
    Slow,
    // A solo run's talents: no missile or spell attacks (Challenge); movement divided by the power while attacks keep
    // their pace (Hamstring); damage dealt cut as under Shrinking Ray (Demoralizing Shout). The stronger, longer one
    // holds: none stacks.
    Silence,
    MoveSlow,
    Demoralize,
    // The Barbarian's Terrify: the monster flees (as under Mass Fear), until damage from the party frees it.
    Fear,
};

struct GameplayCombatActorInfo
{
    uint32_t actorIndex = 0;
    bool pet = false;
    uint32_t actorId = 0;
    int16_t monsterId = 0;
    int monsterLevel = 0;
    int currentHp = 0;
    int maxHp = 0;
    uint32_t attackPreferences = 0;
    int attackBonus = 0;
    bool bolsterAffectsPlayerArmorClass = false;
    MonsterSpecialAttackKind specialAttackKind = MonsterSpecialAttackKind::None;
    int specialAttackLevel = 0;
    std::string displayName;
    // Shrinking Ray or Dark Grasp holds the attacker; rules that recompute its damage cut it themselves.
    bool damageDebuffed = false;
    // What the ruleset resolved for the attacker (empty under Standard).
    ActorRulesetFacts rulesetFacts;
    // spell_conditions (MonsterModifiers.h): the condition a hit by its Spell1 / Spell2 leaves, the chance (0-1), and
    // the game minutes until it wears off (0: until cured).
    MonsterSpecialAttackKind spell1Condition = MonsterSpecialAttackKind::None;
    MonsterSpecialAttackKind spell2Condition = MonsterSpecialAttackKind::None;
    float spellConditionChance = 1.0f;
    float spell1ConditionMinutes = 0.0f;
    float spell2ConditionMinutes = 0.0f;
};

struct GameplayPartyAttackSpellRequest
{
    size_t sourcePartyMemberIndex = 0;
    uint32_t spellId = 0;
    uint32_t skillLevel = 0;
    uint32_t skillMastery = 0;
    int damage = 0;
    int attackBonus = 0;
    bool useActorHitChance = false;
    GameplayWorldPoint source = {};
    GameplayWorldPoint target = {};
};

struct GameplayPartyAttackProjectileRequest
{
    size_t sourcePartyMemberIndex = 0;
    uint32_t sourceWeaponId = 0;
    uint32_t objectId = 0;
    uint32_t impactObjectId = 0;
    // Its impact's sound (a party gun's world missile), 0: the object's own.
    uint32_t impactSoundId = 0;
    int damage = 0;
    int attackBonus = 0;
    bool useActorHitChance = false;
    CombatDamageType damageType = CombatDamageType::Physical;
    ShieldAttackTier shieldTier = ShieldAttackTier::Physical;
    ShieldHitModifiers shieldModifiers;
    // Resisted by the lower of the monster's physical and fire resistance (MAW's Grandmaster fire arrows).
    bool weakerOfPhysicalAndFire = false;
    // The shot's Elemental infusion (CharacterAttackResult::infusionDamage), joining its damage at a monster
    // struck directly.
    int infusionDamage = 0;
    CombatDamageType infusionType = CombatDamageType::Physical;
    // The radius the missile's damage reaches around its impact (Carnage arrows); 0 strikes only what it hits.
    float explosionRadius = 0.0f;
    // The shot's damage range, rolled again for each monster its blast reaches (Carnage arrows); 0: its one damage.
    int blastMinimumDamage = 0;
    int blastMaximumDamage = 0;
    GameplayWorldPoint source = {};
    GameplayWorldPoint target = {};
    bool turnBasedPendingAction = false;
    // The actor the shot was aimed at, for rules whose missiles home (MAW).
    std::optional<size_t> targetActorIndex;
    // Its shots home (CharacterAttackResult::homing).
    bool homing = false;
    // Its damage was a critical hit (CharacterAttackResult::criticalDamage).
    bool critical = false;
    // A solo run's Chaining Arrows: it leaps on from the monster it strikes to this many more, each within
    // chainRadius of the one before and struck at chainShare of its damage (ProjectileState::chainLeft).
    uint8_t chainCount = 0;
    float chainShare = 0.0f;
    float chainRadius = 0.0f;
    // A solo run's ordinary bow attack: one credit its arrows share, spent by the first of them to hit a monster
    // (ProjectileState::hitCredit).
    std::shared_ptr<bool> hitCredit;
    // ProjectileState::quietBlast (Multishot's arrows).
    bool quietBlast = false;
};

struct GameplayPartyAttackFallbackQuery
{
    float screenX = 0.0f;
    float screenY = 0.0f;
    int viewWidth = 0;
    int viewHeight = 0;
    std::array<float, 16> viewMatrix = {};
    std::array<float, 16> projectionMatrix = {};
};

struct GameplayPartyAttackFrameInput
{
    bool enabled = false;
    GameplayWorldPoint partyPosition = {};
    GameplayWorldPoint rangedSource = {};
    GameplayWorldPoint rangedRight = {};
    GameplayWorldPoint defaultRangedTarget = {};
    GameplayWorldPoint rayRangedTarget = {};
    bool hasRayRangedTarget = false;
    GameplayPartyAttackFallbackQuery fallbackQuery = {};
};

enum class GameplayInteractionMethod
{
    Keyboard,
    Mouse,
};

// Where a player's party stands in the map.
struct GameplayPlayerBody
{
    float x = 0.0f;
    float y = 0.0f;
    float footZ = 0.0f;
    float yawRadians = 0.0f;
    // In the air by the Fly spell (a flier comes to meet it; one that stands on the ground is hovered over).
    bool flying = false;
};

// The player whose party a monster fights and how often that changed (IGameplayWorldRuntime::actorPartyTarget).
struct GameplayActorPartyTarget
{
    PlayerId player = LocalPlayer;
    uint32_t switches = 0;
};

// Another player's party in the world (IGameplayWorldRuntime::setGuestBodies).
struct GameplayGuestBody
{
    PlayerId player = LocalPlayer;
    Party *pParty = nullptr;
    GameplayPlayerBody body = {};
};

// Whether a cinematic holds the fight for the whole map (OY-866): a party's player watches one and no other party can
// be fought. Both worlds ask this for their actors' AI. In a co-op session the players who do not watch are fought as
// ever, and only the parties that do are left out (Party::inTheFight).
inline bool cinematicHoldsFight(const Party *pLocalParty, const std::vector<GameplayGuestBody> &guests)
{
    bool watched = pLocalParty != nullptr && pLocalParty->watchingCinematic();

    for (const GameplayGuestBody &guest : guests)
    {
        watched = watched || (guest.pParty != nullptr && guest.pParty->watchingCinematic());
    }

    if (!watched || (pLocalParty != nullptr && pLocalParty->inTheFight()))
    {
        return false;
    }

    for (const GameplayGuestBody &guest : guests)
    {
        if (guest.pParty != nullptr && guest.pParty->inTheFight())
        {
            return false;
        }
    }

    return true;
}

// A face's attributes as a co-op host tells its guests' replicas of them when they change
// (IGameplayWorldRuntime::applyReplicaFaceAttributes): indoors by the face's index, outdoors by its place among the
// BModels' faces taken one after another.
struct ReplicaFaceAttributes
{
    uint32_t faceIndex = 0;
    uint32_t attributes = 0;
};

// Where a monster is and what it is doing, as a co-op host sends it to its guests' replicas many times a second
// (game/coop/CoopSession.h). The rest of a monster travels as its saved record, when that changes.
struct ReplicaActorPose
{
    enum Flag : uint8_t
    {
        Dead = 1 << 0,
        Invisible = 1 << 1,
        HostileToParty = 1 << 2,
        DetectedParty = 1 << 3,
        AttackImpactTriggered = 1 << 4,
        // A detonate modifier's charge, and the short hold after its blast (GameplayActorModifiers::DetonatePhase).
        DetonateCharging = 1 << 5,
        DetonateBlasted = 1 << 6,
        // A Summoner's pet with a Ward Ally shield (its look holds on the body while it lasts).
        PetWarded = 1 << 7,
    };

    uint16_t actorIndex = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float yawRadians = 0.0f;
    float velocityX = 0.0f;
    float velocityY = 0.0f;
    float velocityZ = 0.0f;
    float intendedSpeed = 0.0f;
    float animationTimeTicks = 0.0f;
    float actionSeconds = 0.0f;
    float skirmishSeconds = 0.0f;
    int32_t hp = 0;
    // Indoors the room the monster stands in and the one its eyes are in (-1 outdoors). A game draws a monster only
    // when its room is in view, and a replica cannot work it out from a place between two messages.
    int16_t sectorId = -1;
    int16_t eyeSectorId = -1;
    // The world runtime's own values: its animation, its AI state, the attack the monster has chosen and its
    // skirmish phase.
    uint8_t animation = 0;
    uint8_t aiState = 0;
    uint8_t attackAbility = 0;
    uint8_t skirmishPhase = 0;
    uint8_t flags = 0;
};

enum class FingerOfDeathOutcome : uint8_t
{
    Invalid,
    Immune,
    Wounds,
    Fatal,
};

// A Summoner's look a co-op host's world showed, as its guests' replicas show it too
// (IGameplayWorldRuntime::takeReplicaWorldLooks): a Summoning spell's burst at a point, its look on a pet, or a pet's
// summoning circle (appearing) or fade at a point.
struct ReplicaWorldLook
{
    enum class Kind : uint8_t
    {
        SpellArea,
        ActorBuff,
        PetSummon,
        FingerOfDeath,
    };

    Kind kind = Kind::SpellArea;
    // The spell whose look it is (a pet's: SummonerPetLooks::lookSpellId).
    uint32_t spellId = 0;
    // ActorBuff: the actor it shows on.
    uint32_t actorIndex = 0;
    // PetSummon: a circle (true) or a fade (false), and the look's seed.
    bool appearing = false;
    uint32_t seed = 0;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    // SpellArea: the look's facing and its size (1 as authored; 0 from an older host's game, read as 1);
    // PetSummon: the body's height.
    float yawRadians = 0.0f;
    float height = 0.0f;
    // SpellArea: how long the look's own looping sound holds from now (Whirlwind's loop: a turn-based turn's spins);
    // 0 for its usual time (one spin interval).
    float soundSeconds = 0.0f;
    // Not sent: the guest whose own game already showed the look (its Whirlwind swirl, playGuestWorldLook); the host
    // sends it to the other guests only. LocalPlayer: to every guest.
    PlayerId shownBy = LocalPlayer;
    // Finger of Death runs from the caster to the victim's chest (x,y,z) as it was before the hit.
    std::array<float, 3> origin = {};
    FingerOfDeathOutcome outcome = FingerOfDeathOutcome::Invalid;
};

// A place the local party stepped on that runs an event (a pressure plate): a replica names it to its host, which
// runs the event for that player.
struct ReplicaPositionTrigger
{
    enum class Kind : uint8_t
    {
        OutdoorFace,
        IndoorFace,
        // A wall walked into that runs by touch (IndoorMapData::partyTouchFacesRun).
        IndoorTouchFace,
    };

    Kind kind = Kind::OutdoorFace;
    // Outdoors the model and its face; indoors the face.
    uint32_t first = 0;
    uint32_t second = 0;
};

// A replica's monster between two of its host's messages: it moves on as it last did, and where a message puts it
// elsewhere, the difference fades instead of showing as a jump.
struct ReplicaActorSmoothing
{
    float errorX = 0.0f;
    float errorY = 0.0f;
    float errorZ = 0.0f;

    // The host says the monster shown at (x, y, z) is at its own place: the difference is kept, to fade. One too
    // large to fade (a teleport) is taken at once.
    void correct(float &x, float &y, float &z, float hostX, float hostY, float hostZ)
    {
        constexpr float SnapDistance = 384.0f;
        errorX = x - hostX;
        errorY = y - hostY;
        errorZ = z - hostZ;

        if (errorX * errorX + errorY * errorY + errorZ * errorZ > SnapDistance * SnapDistance)
        {
            errorX = 0.0f;
            errorY = 0.0f;
            errorZ = 0.0f;
            x = hostX;
            y = hostY;
            z = hostZ;
        }
    }

    // A frame: the monster moves on at its last speed, and a part of the difference goes.
    void advance(float &x, float &y, float &z, float velocityX, float velocityY, float velocityZ, float deltaSeconds)
    {
        constexpr float FadeSeconds = 0.1f;
        const float keep = std::exp(-deltaSeconds / FadeSeconds);
        x += velocityX * deltaSeconds - errorX * (1.0f - keep);
        y += velocityY * deltaSeconds - errorY * (1.0f - keep);
        z += velocityZ * deltaSeconds - errorZ * (1.0f - keep);
        errorX *= keep;
        errorY *= keep;
        errorZ *= keep;
    }
};

struct PartyDamageSource
{
    size_t member = 0;
    uint32_t spellId = 0;
    uint32_t weapon = 0;
    CombatDamageType type = CombatDamageType::Physical;
    int *pResolved = nullptr;
    bool ranged = false;
};

uint32_t evtDamageTypeFromCombatDamageType(CombatDamageType damageType);

class IGameplayWorldRuntime
{
    std::array<bool, ModHookNames.size()> m_modHooks = {};
    void dispatchModEvent(ModGameplayEvent &event);
    void dispatchPendingModEvents();

    BossRuntime m_bossRuntime;

public:
    BossRuntime &bossRuntime() { return m_bossRuntime; }
    virtual ~IGameplayWorldRuntime() = default;

    void configureModHooks(const std::optional<ScriptedEventProgram> &local,
        const std::optional<ScriptedEventProgram> &global, Party &party, EventRuntime &runtime);
    bool observes(ModHook hook) const { return m_modHooks[size_t(hook)]; }
    bool observesDamage() const { return observes(ModHook::Damage) || observes(ModHook::DamageApplied); }
    void drainModEvents()
    {
        if (observes(ModHook::DamageApplied) || observes(ModHook::SpellCast) || observes(ModHook::EquipmentChanged))
        {
            dispatchPendingModEvents();
        }
    }
    void modifyDamage(ModGameplayEvent &event, int &amount);
    void finishDamage(ModGameplayEvent &event, int hp, bool killed);
    void modifyPartyHit(ModGameplayEvent &event, const PartyDamageSource &source, size_t actor, int monster,
        bool critical, int hp, int maxHp, int &amount);

    virtual const std::string &mapName() const = 0;
    virtual const MonsterTable *monsterTable() const
    {
        return nullptr;
    }
    // The spell table the world casts from: for naming a spell where no screen is at hand (a co-op host working out
    // a hit on a guest's party).
    virtual const SpellTable *spellTable() const
    {
        return nullptr;
    }
    virtual const MergedBolsterMonsterTable *mergedBolsterMonsterTable() const
    {
        return nullptr;
    }
    virtual GameplayWorldPoint chooseBountyHuntSpawnPoint(uint32_t seed) const
    {
        (void)seed;
        return GameplayWorldPoint{partyX() + 1024.0f, partyY(), partyFootZ()};
    }
    virtual bool isIndoorMap() const = 0;
    // Whether the map lies open to the sky for spells: an outdoor map that is not enclosed, or a BLV its world declares
    // open (world.yml openAirMaps, MapStatsEntry::openAir). Meteor Shower and the other outdoor spells work there,
    // Inferno and Prismatic Light do not.
    virtual bool isOpenAirMap() const
    {
        return !isIndoorMap();
    }
    // Whether the party's reputation turns this map's guard groups 38 and 55 (MapStatsEntry::reputationTurnsGuards:
    // MMMerge's Enroth). Elsewhere a kill, donation or theft leaves those groups to the map's scripts.
    virtual bool reputationTurnsGuards() const
    {
        return false;
    }
    // The party is on a ladder (the flight arrows then climb it).
    virtual bool partyClimbingLadder() const
    {
        return false;
    }
    // The party swims in a scene water volume (the flight arrows then swim up and down).
    virtual bool partySwimming() const
    {
        return false;
    }
    // The party's breath left (1 full) while its eye is under a scene water volume; none otherwise (the HUD's meter).
    virtual std::optional<float> partyBreathFraction() const
    {
        return std::nullopt;
    }
    virtual bool allowsLloydsBeacon() const
    {
        return true;
    }
    virtual bool allowsTownPortal() const
    {
        return true;
    }
    virtual bool allowsRest() const
    {
        return true;
    }
    // The map's allow_spellcasting restriction (MM7's Shoals, OY-350; Xeen's Darzog's Tower, where a solo run still
    // casts: allow_spellcasting_solo).
    virtual bool allowsSpellcasting() const
    {
        return true;
    }
    // The map's allow_monster_spellcasting restriction: false, its monsters choose no spell (Darzog's Tower for a
    // party; a solo run there, with allow_spellcasting_solo, faces their magic).
    virtual bool allowsMonsterSpellcasting() const
    {
        return true;
    }
    // The share of every spell's damage on the map, in percent, by the party and by monsters alike:
    // solo_spell_damage_percent in a solo run (Darzog's Tower: 50), else 100.
    virtual int spellDamagePercent() const
    {
        return 100;
    }
    // An outdoor map under water (its environment's underwater flag): MM7's Shoals, MM8's Plane of Water.
    virtual bool isUnderwaterMap() const
    {
        return false;
    }
    virtual float gameMinutes() const = 0;
    virtual int currentHour() const = 0;
    virtual const std::vector<uint8_t> *journalMapFullyRevealedCells() const = 0;
    virtual const std::vector<uint8_t> *journalMapPartiallyRevealedCells() const = 0;
    virtual int restFoodRequired() const = 0;
    virtual void advanceGameMinutes(float minutes) = 0;
    virtual void applyMapReentryReset()
    {
    }
    // Refresh all ruleset actors after a difficulty change, or a specific group when its guard orders change.
    virtual void refreshRulesetMonsters(uint32_t onlyGroup = 0) = 0;
    // The number of players the map's monsters are sized for (MonsterRules::playerHealthFactor), kept with the
    // map's state. resizeMonstersForPlayers sizes the living ones again, each keeping its share of health.
    virtual size_t monsterHealthPlayerCount() const
    {
        return 1;
    }
    virtual void resizeMonstersForPlayers(size_t playerCount)
    {
        static_cast<void>(playerCount);
    }
    // Restores up to `amount` HP of a living actor (ruleset effects such as MAW's Regenerating bosses).
    virtual bool healMapActor(size_t actorIndex, int amount) = 0;
    // The ruleset facts of a living actor for rules that change them as it is hit (MAW's Spear stacks), or null.
    virtual ActorRulesetFacts *mutableActorRulesetFacts(size_t actorIndex) = 0;
    // What a blow leaves on the living monster it struck (ActorHitMarks). A replica asks its host.
    virtual bool addActorHitMarks(size_t actorIndex, const ActorHitMarks &marks)
    {
        ActorRulesetFacts *pFacts = mutableActorRulesetFacts(actorIndex);

        if (pFacts == nullptr)
        {
            return false;
        }

        applyActorHitMarks(*pFacts, marks, gameMinutes());
        return true;
    }
    // Hides one actor for good (self:leave), now and past every later event (orderActorHidden). Unlike
    // applyEventRuntimeState it repeats none of the last event's other orders.
    virtual void hideMapActor(size_t actorIndex)
    {
        (void)actorIndex;
    }
    virtual int currentLocationReputation() const = 0;
    virtual void setCurrentLocationReputation(int reputation) = 0;
    virtual void applyEventRuntimeState(bool syncPersistentHostilityMasks = false)
    {
        static_cast<void>(syncPersistentHostilityMasks);
    }
    // The world's event context (map actors, faces, mechanisms) for shared systems outside the event runtime (a
    // cinematic's actor steps); null in a world without one.
    virtual ISceneEventContext *sceneEventContext()
    {
        return nullptr;
    }
    virtual Party *party() = 0;
    virtual const Party *party() const = 0;
    // A co-op session's other players' parties in this map (GameSession's guests), given anew whenever they change or
    // move. Monsters turn to the nearest player's party, and missiles hit whichever they meet. A world without
    // monsters of its own keeps none.
    virtual void setGuestBodies(std::vector<GameplayGuestBody> bodies)
    {
        static_cast<void>(bodies);
    }
    // Whether other players play in this world (a co-op session with a guest in it, on either side): the clock is
    // then everyone's, and a service that would skip days for one party (training) takes no time.
    virtual bool sharedWithOtherPlayers() const
    {
        return false;
    }
    // Makes another player's party the one party() answers with while that player's command runs
    // (PlayerCommands), and returns the party it replaced, which the caller puts back. The world's party is the local
    // player's at every other moment.
    virtual Party *swapActingParty(Party *pParty)
    {
        return pParty;
    }
    // A co-op guest's replica of the host's map (GameSession::coopReplica): nothing here decides what the map does.
    // Monsters, missiles, things on the ground, doors and the clock take their state from the host (game/coop) and
    // only animate between its messages; map timers and events do not run. The local party still moves here.
    virtual void setReplica(bool replica)
    {
        static_cast<void>(replica);
    }
    virtual bool replica() const
    {
        return false;
    }
    // What a host reads of its map for the guests, and what a replica takes from its host. A monster's record is its
    // saved state (SaveSections.h); its signature changes when the record has to be sent again, which its pose,
    // sent all the time, never causes. A record for the index one past the last adds a monster.
    virtual bool captureReplicaActorPose(size_t actorIndex, ReplicaActorPose &pose) const
    {
        static_cast<void>(actorIndex);
        static_cast<void>(pose);
        return false;
    }
    virtual uint64_t replicaActorSignature(size_t actorIndex) const
    {
        static_cast<void>(actorIndex);
        return 0;
    }
    virtual std::vector<uint8_t> encodeReplicaActor(size_t actorIndex) const
    {
        static_cast<void>(actorIndex);
        return {};
    }
    virtual bool applyReplicaActor(size_t actorIndex, std::span<const uint8_t> record)
    {
        static_cast<void>(actorIndex);
        static_cast<void>(record);
        return false;
    }
    virtual void applyReplicaActorPose(const ReplicaActorPose &pose)
    {
        static_cast<void>(pose);
    }
    // What lies on the ground, as the save holds it: a host's list, and a replica taking it whole.
    virtual std::vector<uint8_t> encodeReplicaWorldItems() const
    {
        return {};
    }
    virtual bool applyReplicaWorldItems(std::span<const uint8_t> bytes)
    {
        static_cast<void>(bytes);
        return false;
    }
    // The faces' attributes (shown or hidden, solid or not) as every game of a session has them: a host's list for
    // its guests, one number a face in ReplicaFaceAttributes' order, without the bits that are one game's own (the
    // automap's SeenByParty), and a number that changes whenever one of them may have changed. An event's
    // SetFacetBit and a broken wall change them in the map itself, which no other part of a map's state carries.
    virtual uint64_t replicaFaceAttributesRevision() const
    {
        return 0;
    }
    virtual std::vector<uint32_t> replicaFaceAttributes() const
    {
        return {};
    }
    // A replica takes the attributes of the faces its host names and from then on draws, collides with and paths
    // over them so, as after an event's SetFacetBit; its own bits stay. False, with nothing taken, when a face is
    // named that the map has not.
    virtual bool applyReplicaFaceAttributes(std::span<const ReplicaFaceAttributes> faces)
    {
        return faces.empty();
    }
    // The destructibles the host's state says have broken since the state this replica had, by their ids: the
    // replica shows the break (the debris where they stood), which a state alone does not.
    virtual void showReplicaDestructibleBreaks(std::span<const uint32_t> ids)
    {
        static_cast<void>(ids);
    }
    // The chest and the corpse the host opened for the local player: a replica shows them, and what its player takes
    // out or puts in goes back to the host.
    virtual void setReplicaLootViews(
        std::optional<GameplayChestViewState> chestView,
        std::optional<GameplayCorpseViewState> corpseView)
    {
        static_cast<void>(chestView);
        static_cast<void>(corpseView);
    }
    // The host's clock, which a replica shows and does not advance.
    virtual void setReplicaGameMinutes(float gameMinutes)
    {
        static_cast<void>(gameMinutes);
    }
    // The host's doors and movers. A replica moves its doors itself between the host's messages; one that comes
    // settled in another place (it moved faster than the messages, or the replica fell behind) must have its faces
    // and walls put there as well.
    virtual void applyReplicaMechanisms(std::unordered_map<uint32_t, RuntimeMechanismState> mechanisms)
    {
        if (EventRuntimeState *pEventState = eventRuntimeState())
        {
            pEventState->mechanisms = std::move(mechanisms);
        }
    }
    // What the local player's blows, shots and talents would do to the map, kept for the host since the last call
    // (game/coop/ReplicaWorldCalls.h). While a dry run lasts nothing is kept: a spell is tried here to see what it
    // needs and what it would show, and cast by the host.
    virtual std::vector<std::vector<uint8_t>> takeReplicaWorldCalls()
    {
        return {};
    }
    virtual void setReplicaDryRun(bool dryRun)
    {
        static_cast<void>(dryRun);
    }
    // The places the local party stepped on since the last call that run an event, for the host to run them.
    virtual std::vector<ReplicaPositionTrigger> takeReplicaPositionTriggers()
    {
        return {};
    }
    // A host runs the event of a place a guest's party stepped on, for the party the world acts with; false when
    // the place has none.
    virtual bool executeReplicaPositionTrigger(const ReplicaPositionTrigger &trigger, const GameplayPlayerBody &body)
    {
        static_cast<void>(trigger);
        static_cast<void>(body);
        return false;
    }
    // Where the world put the acting party while it was another player's (teleportParty under swapActingParty): that
    // player's own game moves it there. None when nothing moved it since the last call.
    virtual std::optional<GameplayPlayerBody> takeActingBodyOrder()
    {
        return std::nullopt;
    }
    virtual float partyX() const = 0;
    virtual float partyY() const = 0;
    virtual float partyFootZ() const = 0;
    // Places the party's feet at a point (an AI arena's party walk); nothing in a world without one.
    virtual void teleportParty(float x, float y, float footZ)
    {
        static_cast<void>(x);
        static_cast<void>(y);
        static_cast<void>(footZ);
    }
    // Places a flying party at a point in the air, flying on (a Swap with a flying pet); a world that keeps no party
    // in the air places it as teleportParty does.
    virtual void teleportPartyFlying(float x, float y, float footZ)
    {
        teleportParty(x, y, footZ);
    }
    // The map's placed ambient sounds (docs/AMBIENT_SOUNDS.md), or none.
    virtual const std::vector<WorldAmbientSound> *ambientSounds() const
    {
        return nullptr;
    }
    // The party's eyes: the camera height over the party's feet in this world.
    virtual float partyEyeZ() const = 0;
    virtual float partyEngagementRange() const
    {
        return 10240.0f;
    }
    // How far from the party its shots, targeted spells and area spells reach a monster (GameplayActorService::
    // partyHitReach): the yellow alert range, 5120, or a world's shorter one (MM9's 3800). Armageddon strikes the
    // whole map.
    virtual float partyHitReach() const
    {
        return 5120.0f;
    }
    // The feet of the party a monster fights: the local party's, or with several players (co-op) the party of the
    // player it has turned on.
    virtual GameplayWorldPoint actorPartyFeet(size_t actorIndex) const
    {
        static_cast<void>(actorIndex);
        return GameplayWorldPoint{partyX(), partyY(), partyFootZ()};
    }
    // With several players (co-op): the player whose party a monster fights and how many times it has turned from
    // one player's party to another's since it was placed (the console's `coop targets`).
    virtual GameplayActorPartyTarget actorPartyTarget(size_t actorIndex) const
    {
        static_cast<void>(actorIndex);
        return {};
    }
    virtual float gameplayCameraYawRadians() const
    {
        return 0.0f;
    }
    virtual float gameplayCameraPitchRadians() const
    {
        return 0.0f;
    }
    // Width over height of the view the party sees through; the narrowest supported view until one is drawn.
    virtual float gameplayViewAspectRatio() const
    {
        return 4.0f / 3.0f;
    }
    // The vertical field of view in degrees of the view the party sees through: the player's setting (a cinematic's
    // while one draws); the originals' 60 until one is drawn.
    virtual float gameplayViewVerticalFovDegrees() const
    {
        return 60.0f;
    }
    virtual bool partyIsAirborneForRest() const
    {
        return false;
    }
    virtual bool partyIsFlyingForEventChecks() const
    {
        return false;
    }
    virtual bool partyIsActivelyFlyingForHud() const
    {
        return false;
    }
    // The party stands on water it would otherwise drown in (Water Walk carries it).
    virtual bool partyIsWalkingOnWaterForHud() const
    {
        return false;
    }
    virtual bool partyNeedsTurnBasedPhysicsUpdate() const
    {
        return false;
    }
    // The movement stage of turn-based combat: the party rises or sinks by the Fly spell (flightKeyHeld: Fly Up or Fly
    // Down) or still comes down after Land, which costs no movement points, as in the original (OY-654).
    virtual bool partyNeedsTurnBasedFlightUpdate(bool flightKeyHeld) const
    {
        static_cast<void>(flightKeyHeld);
        return false;
    }
    // A dash (dashParty) still carries the party: turn-based combat moves it and waits for it to end.
    virtual bool partyDashActive() const
    {
        return false;
    }
    virtual void syncSpellMovementStatesFromPartyBuffs() = 0;
    virtual void requestPartyJump(float verticalVelocity = 0.0f, float lift = 1.0f) = 0;
    virtual void setAlwaysRunEnabled(bool enabled) = 0;
    virtual void updateWorldMovement(
        const GameplayInputFrame &input,
        float deltaSeconds,
        bool allowWorldInput) = 0;
    virtual const GameplayWorldMovementFrameDiagnostics *lastWorldMovementFrameDiagnostics() const
    {
        return nullptr;
    }
    virtual void setScenarioPartyActorCollisionEnabled(bool enabled)
    {
        (void)enabled;
    }
    virtual void updateActorAi(float deltaSeconds) = 0;
    virtual void updateTurnBasedPausedActorAnimations(float deltaSeconds)
    {
        (void)deltaSeconds;
    }
    virtual size_t turnBasedPendingWorldActionCount() const
    {
        return 0;
    }
    // The Yell key: villagers (MonsterKind::Peasant) that can act, are not hostile and stand within radius of the
    // party flee from it for the given seconds (OE Party::yell; guards and calm monsters keep their ground).
    virtual void scareNearbyPeasants(float radius, float seconds)
    {
        (void)radius;
        (void)seconds;
    }
    // A guest's replica keeps a pet command of its player for the host (ReplicaWorldCalls::petOrder), which runs the
    // pets; nothing on any other world.
    virtual void replicaPetOrder(uint8_t command, uint32_t targetActorId, float targetDistance)
    {
        (void)command;
        (void)targetActorId;
        (void)targetDistance;
    }
    virtual void replicaPetMove(const GameplayWorldPoint &)
    {
    }
    virtual bool turnBasedActorActionInProgress() const
    {
        return false;
    }
    virtual void stopTurnBasedActorMovement()
    {
    }
    // How many times faster than real time the frames run (fast mode times the turn-based speed settings). The
    // world's per-frame catch-up limits, which absorb a hitch, are in real time and scale with it, so actors and
    // missiles get the whole sped-up frame time the turn engine counts.
    virtual void setGameSpeed(float speed)
    {
        (void)speed;
    }
    // The turn engine schedules turn-based actor actions; the world applies them to actor AI.
    virtual void setTurnBasedActorMode(ActorTurnBasedMode mode)
    {
        (void)mode;
    }
    // The mode last set; anything but RealTime while turn-based combat runs.
    virtual ActorTurnBasedMode turnBasedActorMode() const
    {
        return ActorTurnBasedMode::RealTime;
    }
    // evt.FloorHeight: the walkable floor under (x, y) near height z (the topmost one outdoors, the party's foot
    // height indoors, when z is not given), or none.
    virtual std::optional<float> eventFloorHeight(float x, float y, std::optional<float> z) const
    {
        (void)x;
        (void)y;
        (void)z;
        return std::nullopt;
    }
    // The floor a walking monster may stand on under (x, y) near height z (eventFloorHeight's), or none: off the map,
    // or water it would sink in. A Summoner's walking pet keeps its spot there under a flying party and waits on the
    // shore while the party is over water (SummonerPetRuntime).
    virtual std::optional<float> walkerFloorHeight(float x, float y, float z) const
    {
        return eventFloorHeight(x, y, z);
    }
    // Turn-based combat: what the original's timed effects run once per completed turn, by the turn's game time in
    // equivalent real seconds, never by frame time: the monsters' spell effects (stun, paralysis, slow, their buffs),
    // the party's Immolation aura, and the water, lava or burning floor under the party (one damage tick per turn).
    virtual void advanceTurnBasedWorldTime(float seconds)
    {
        (void)seconds;
    }
    // Lets the actor take its queued action (attack when it can) in the next actor AI step.
    virtual void grantTurnBasedActorAction(size_t actorIndex)
    {
        (void)actorIndex;
    }
    virtual bool turnBasedActorActionGrantPending() const
    {
        return false;
    }
    // Monster recovery in turn-based initiative ticks, doubled while the actor is slowed.
    virtual int turnBasedActorRecoveryTicks(size_t actorIndex) const
    {
        (void)actorIndex;
        return 100;
    }
    virtual void setActorAttackCooldownSeconds(size_t actorIndex, float seconds)
    {
        (void)actorIndex;
        (void)seconds;
    }
    virtual void updateWorld(float deltaSeconds) = 0;
    virtual void renderWorld(
        int width,
        int height,
        const GameplayInputFrame &input,
        float deltaSeconds) = 0;
    virtual GameplayWorldUiRenderState gameplayUiRenderState(int width, int height) const = 0;
    virtual bool requestTravelAutosave() = 0;
    virtual void cancelPendingMapTransition() = 0;
    virtual bool executeNpcTopicEvent(
        uint16_t eventId,
        size_t &previousMessageCount,
        std::optional<uint8_t> continueStep = std::nullopt) = 0;
    virtual bool executeMapEvent(
        uint16_t eventId,
        size_t &previousMessageCount,
        std::optional<uint8_t> continueStep = std::nullopt) = 0;
    virtual bool executeEventHooks(EventRuntimeHookKind kind)
    {
        (void)kind;
        return false;
    }
    virtual const std::optional<ScriptedEventProgram> *globalEventProgram() const = 0;
    virtual const std::optional<ScriptedEventProgram> *localEventProgram() const
    {
        return nullptr;
    }
    // The loaded map's house doors (HouseDoors.h), for the quest markers: the faces and decorations whose event enters
    // a house. Worked out from the map on each call.
    virtual std::vector<GameplayHouseDoor> houseDoors() const
    {
        return {};
    }
    virtual const MapDeltaData *mapDeltaData() const
    {
        return nullptr;
    }
    virtual MapDeltaData *mapDeltaData()
    {
        return nullptr;
    }
    virtual EventRuntimeState *eventRuntimeState() = 0;
    virtual const EventRuntimeState *eventRuntimeState() const = 0;
    virtual bool castEventSpell(
        uint32_t spellId,
        uint32_t skillLevel,
        uint32_t skillMastery,
        int32_t fromX,
        int32_t fromY,
        int32_t fromZ,
        int32_t toX,
        int32_t toY,
        int32_t toZ) = 0;
    // The current map when it is an Arena (its definition is set).
    virtual const MapStatsEntry *arenaMap() const
    {
        return nullptr;
    }
    virtual size_t mapActorCount() const = 0;
    virtual bool actorRuntimeState(size_t actorIndex, GameplayRuntimeActorState &state) const = 0;
    // Return false for any presentation that needs the full state this frame.
    virtual bool idleActorPose(size_t, GameplayIdleActorPose &) const { return false; }
    // Worlds with direct access to actor positions can avoid a rules view per monster on HUD draws.
    virtual std::optional<float> nearestHostileDistance() const { return std::nullopt; }
    // A walker's centre over deep water with no deck under its body (the outdoor water rule's test; scenario checks).
    virtual bool actorStandsOverWater(size_t actorIndex) const
    {
        (void)actorIndex;
        return false;
    }
    // Indoors, whether the room an actor is drawn by is the room its place lies in (a scenario's check of a co-op
    // guest's copy, whose monsters are hidden when it is not). Outdoors there are no rooms.
    virtual bool actorRoomMatchesPlace(size_t actorIndex) const
    {
        (void)actorIndex;
        return true;
    }
    // The actor as the rules read it; a world may answer it without building the full runtime state.
    virtual bool actorRulesView(size_t actorIndex, GameplayActorRulesView &view) const
    {
        GameplayRuntimeActorState state = {};

        if (!actorRuntimeState(actorIndex, state))
        {
            return false;
        }

        view.actorId = state.actorId;
        view.monsterId = state.monsterId;
        view.preciseX = state.preciseX;
        view.preciseY = state.preciseY;
        view.preciseZ = state.preciseZ;
        view.radius = state.radius;
        view.isDead = state.isDead;
        view.isInvisible = state.isInvisible;
        view.hostileToParty = state.hostileToParty;
        view.hasDetectedParty = state.hasDetectedParty;
        view.currentHp = state.currentHp;
        view.maxHp = state.maxHp;
        view.rulesetFacts = state.rulesetFacts;
        return true;
    }
    virtual GameplayActorHitFeedback &actorHitFeedback() = 0;
    virtual const GameplayActorHitFeedback &actorHitFeedback() const = 0;
    // The actors' energy shields (null for a world without actors).
    virtual GameplayActorShields *actorShields()
    {
        return nullptr;
    }
    virtual const GameplayActorShields *actorShields() const
    {
        return nullptr;
    }
    // Stuns a living actor for at least `seconds`, without damage or knockback (the EMP grenade on machines).
    virtual bool stunActor(size_t actorIndex, float seconds)
    {
        (void)actorIndex;
        (void)seconds;
        return false;
    }
    // Holds a living actor under a hit debuff for at least `seconds`; Slow divides its speed and multiplies its
    // recovery by `power`, never weakening a stronger slow.
    virtual bool debuffActor(size_t actorIndex, GameplayActorHitDebuff debuff, float seconds, float power)
    {
        (void)actorIndex;
        (void)debuff;
        (void)seconds;
        (void)power;
        return false;
    }
    virtual ActorBehaviorRuntime *actorBehaviorRuntime()
    {
        return nullptr;
    }
    virtual const ActorBehaviorRuntime *actorBehaviorRuntime() const
    {
        return nullptr;
    }
    // Gold plus item value left in a dead actor's corpse (its loot is rolled at death); nullopt without corpse loot.
    virtual std::optional<uint32_t> corpseLootValue(size_t actorIndex) const
    {
        (void)actorIndex;
        return std::nullopt;
    }
    // Telepathy: what a living actor will leave when it dies. Its gold and random item are rolled now and kept for
    // its corpse, so the reveal holds; nullopt when the actor is dead, invisible or unknown.
    virtual std::optional<GameplayCorpseViewState> revealActorLoot(size_t actorIndex)
    {
        (void)actorIndex;
        return std::nullopt;
    }
    virtual bool tryStealFromActor(size_t actorIndex, uint32_t successRoll, uint32_t caughtRoll)
    {
        (void)actorIndex;
        (void)successRoll;
        (void)caughtRoll;
        return false;
    }
    virtual bool actorInspectState(
        size_t actorIndex,
        uint32_t animationTicks,
        GameplayActorInspectState &state) const = 0;
    virtual std::optional<GameplayCombatActorInfo> combatActorInfoById(uint32_t actorId) const = 0;
    virtual bool applyReflectedDamageToActor(
        uint32_t actorId,
        int damage,
        CombatDamageType damageType,
        uint32_t sourcePartyMemberIndex)
    {
        (void)actorId;
        (void)damage;
        (void)damageType;
        (void)sourcePartyMemberIndex;
        return false;
    }
    virtual bool castPartySpellProjectile(const GameplayPartySpellProjectileRequest &request) = 0;
    // While a spell that casts as another is cast (PartySpellSystem::castSpell): the spell cast, whose look the cast's
    // world effects wear (impacts on creatures, marks of its debuffs; spellLookFor); 0 after the cast.
    virtual void setCastLookSpellId(uint32_t lookSpellId)
    {
        (void)lookSpellId;
    }
    virtual bool applyPartySpellToActor(
        size_t actorIndex,
        uint32_t spellId,
        uint32_t skillLevel,
        SkillMastery skillMastery,
        int damage,
        float partyX,
        float partyY,
        float partyZ,
        uint32_t sourcePartyMemberIndex,
        bool critical,
        bool execution = false) = 0;
    virtual std::vector<size_t> collectMapActorIndicesWithinRadius(
        float centerX,
        float centerY,
        float centerZ,
        float radius,
        bool requireLineOfSight,
        float sourceX,
        float sourceY,
        float sourceZ) const = 0;
    virtual std::vector<size_t> collectVisibleMapActorIndicesWithinRadius(
        float centerX,
        float centerY,
        float centerZ,
        float radius,
        float sourceX,
        float sourceY,
        float sourceZ,
        float viewX,
        float viewY,
        float viewZ,
        float viewYawRadians,
        float viewPitchRadians,
        float viewAspectRatio,
        float viewVerticalFovDegrees) const
    {
        (void)viewX;
        (void)viewY;
        (void)viewZ;
        (void)viewYawRadians;
        (void)viewPitchRadians;
        (void)viewAspectRatio;
        (void)viewVerticalFovDegrees;
        return collectMapActorIndicesWithinRadius(centerX, centerY, centerZ, radius, true, sourceX, sourceY, sourceZ);
    }
    // Whether nothing of the map stands on the straight line between two points (a chaining arrow's way from the
    // monster it struck to the next). A world without a map blocks nothing.
    virtual bool hasClearLineBetween(const GameplayWorldPoint &from, const GameplayWorldPoint &to) const
    {
        (void)from;
        (void)to;
        return true;
    }
    // Items lying on the ground (their models replace the sprites, GROUND_ITEMS_3D_PLAN.md). None by default.
    virtual void collectWorldItemPresentationStates(std::vector<GameplayWorldItemPresentationState> &items) const
    {
        items.clear();
    }

    // A lying item's key (GameplayWorldItemPresentationState::key), which is its own for as long as it lies there,
    // and the item of a key. An item's index is only its place in the list now: another game's index for the
    // same item may be older than this game's list.
    virtual std::optional<uint32_t> worldItemKey(size_t worldItemIndex) const
    {
        (void)worldItemIndex;
        return std::nullopt;
    }

    virtual std::optional<size_t> worldItemIndexOfKey(uint32_t key) const
    {
        (void)key;
        return std::nullopt;
    }
    // Armed party Fire Spike traps, as settled projectiles (their models lie on the ground). None by default.
    virtual void collectFireSpikeTrapPresentationStates(std::vector<GameplayProjectilePresentationState> &traps) const
    {
        traps.clear();
    }
    virtual bool spawnPartyFireSpikeTrap(
        uint32_t casterMemberIndex,
        uint32_t spellId,
        uint32_t skillLevel,
        uint32_t skillMastery,
        float x,
        float y,
        float z) = 0;
    // `summonerMemberIndex`: the party member whose spell summons them, -1 for none (MM8's Summoner field).
    virtual bool summonFriendlyMonsterById(
        int16_t monsterId,
        uint32_t count,
        float durationSeconds,
        float x,
        float y,
        float z,
        int32_t summonerMemberIndex) = 0;
    // A Summoner's pets' bodies (SummonerPetRuntime, docs/plans/SUMMONER_IMPLEMENTATION.md "Pets"). A body is an
    // allied actor (it fights for the party and never expires) marked with its kind and its owner, whose numbers and
    // orders the runtime sets each frame. Worlds without actors have none; a replica world (a co-op guest) never
    // spawns or changes one: its host's runs them.
    virtual std::optional<uint32_t> spawnPetBody(const GameplayPetBodyRequest &request)
    {
        (void)request;
        return std::nullopt;
    }
    // Takes a living monster summoned here during play (no placed one, no spawn point's, no pet) off the map: no death,
    // no loot, no kill. With onlyUnseen it stays while any player could see it. False when it stays.
    virtual bool removeSummonedMonster(size_t actorIndex, bool onlyUnseen)
    {
        (void)actorIndex;
        (void)onlyUnseen;
        return false;
    }
    // Every pet body of the map that has not been removed, living or dead.
    virtual void collectPetBodies(std::vector<GameplayPetBodyState> &bodies) const
    {
        bodies.clear();
    }
    // Sets a living body's orders and numbers, its HP when `hp` is given (a rest's heal), and what the party's spells
    // keep on it (PetBodyEffects). False when the actor is no living pet body.
    virtual bool updatePetBody(
        uint32_t actorId,
        const PetActorOrders &orders,
        const PetBodyNumbers &numbers,
        std::optional<int> hp,
        const PetBodyEffects &effects)
    {
        (void)actorId;
        (void)orders;
        (void)numbers;
        (void)hp;
        (void)effects;
        return false;
    }
    // A party spell's buff look on an actor (its creature_buff aura, engine/effects/spell_auras.yml; the cast plays its
    // sound): a Summoner's Ward, Mend or Empower on a pet. Presentation only.
    virtual void showActorSpellBuff(size_t actorIndex, uint32_t spellId)
    {
        (void)actorIndex;
        (void)spellId;
    }
    // A solo talent's look on an actor (its talents entry in engine/effects/spell_auras.yml): Feeding Frenzy on each
    // of the hero's pets. Presentation only.
    virtual void showActorTalentLook(size_t actorIndex, const std::string &talentId)
    {
        (void)actorIndex;
        (void)talentId;
    }
    // Takes a body from the map (a dismissed or dead pet, a body its party no longer has): it vanishes, a living one
    // with its fade (fade false: a sacrificed pet, whose burst shows instead).
    virtual bool removePetBody(uint32_t actorId, bool fade = true)
    {
        (void)actorId;
        (void)fade;
        return false;
    }
    // Puts a living body on the floor near the point (a pet left behind).
    virtual bool movePetBody(uint32_t actorId, float x, float y, float z)
    {
        (void)actorId;
        (void)x;
        (void)y;
        (void)z;
        return false;
    }
    // The Summoners' looks a host's world showed since the last call while other players play in it (a summoning
    // circle or fade, a Summoning spell on a pet, its burst at a point): CoopSession sends them to the guests' games,
    // whose replicas play them (playReplicaWorldLook). A pet's death and its ward are not among them: each game sees
    // those on the body.
    virtual std::vector<ReplicaWorldLook> takeReplicaWorldLooks()
    {
        return {};
    }
    virtual void playReplicaWorldLook(const ReplicaWorldLook &look)
    {
        (void)look;
    }
    // A host's world: a class ability's look the acting guest's own game showed (its Whirlwind swirl,
    // ReplicaWorldCalls::areaLook), shown here and sent to the other guests (ReplicaWorldLook::shownBy). False for a
    // look a guest may not send.
    virtual bool playGuestWorldLook(const ReplicaWorldLook &look)
    {
        (void)look;
        return false;
    }
    // Scenarios (assert pet_looks): how many of the Summoners' looks this world has played.
    virtual const SummonerPetLooks::Counts *petLookCounts() const
    {
        return nullptr;
    }
    // Debug and scenarios: the actor fires its attack or spell at the party now, through the path of an AI shot (a
    // true_aim monster's shot homes), with `damage`, regardless of range, recovery and sight. Worlds without support
    // return false.
    virtual bool debugFireActorProjectileAtParty(size_t actorIndex, GameplayActorAttackAbility ability, int damage)
    {
        (void)actorIndex;
        (void)ability;
        (void)damage;
        return false;
    }
    // Environmental physical hit. Shields apply and no party member receives kill credit. Returns whether HP changed.
    virtual bool applyUnattributedPhysicalDamage(size_t actorIndex, int damage)
    {
        (void)actorIndex;
        (void)damage;
        return false;
    }
    // Blinks the actor now as its blink modifier would (MonsterModifiers); false without one or without a free spot.
    virtual bool blinkActor(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Blinks the actor to this spot, facing the party it fights (Doomfall's Blinker and Void Stalker bosses), with the
    // default blink's look; false when it cannot act or does not fit there. The host's map only.
    virtual bool blinkActorTo(size_t actorIndex, float x, float y, float maxHeightChange)
    {
        (void)actorIndex;
        (void)x;
        (void)y;
        (void)maxHeightChange;
        return false;
    }
    // An actor script's self:suspendShield / self:restoreShield: its energy shield down without regeneration for the
    // seconds (negative: until restored), or regenerating again. False without a shield.
    virtual bool suspendActorShield(size_t actorIndex, float seconds)
    {
        (void)actorIndex;
        (void)seconds;
        return false;
    }
    virtual bool restoreActorShield(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Swaps the places of a living actor and another one, or the party without one (MAW's Swapper bosses); the
    // actors keep their homes. False where the world cannot.
    virtual bool swapActorPlaces(size_t actorIndex, std::optional<size_t> otherActorIndex)
    {
        (void)actorIndex;
        (void)otherActorIndex;
        return false;
    }
    // Indoors, marks the living actors within `radius` of the actor as having seen the party (MM's ShowOnMap: awake,
    // and on the Wizard Eye map; MAW's Doom reveal); returns how many it marked. Outdoors: none.
    virtual size_t revealActorsAround(size_t actorIndex, float radius)
    {
        (void)actorIndex;
        (void)radius;
        return 0;
    }
    // Lays an Arcane effect on a living actor (GameplayActorService::applyArcaneEffect: a timer is never shortened);
    // false for a dead actor, on a co-op guest (the host lays it and the actor record brings it) or where the world
    // has no actors. A guest's trial cast changes nothing and is told true.
    virtual bool applyActorArcaneEffect(size_t actorIndex, const GameplayActorArcaneEffect &effect)
    {
        (void)actorIndex;
        (void)effect;
        return false;
    }
    // Pushes a living actor about `distance` units along the unit direction, with the stagger the mode asks
    // (ActorPushStagger: Force staggers it whatever it was doing, as MAW's dragon bites and Force Wave). Walls stop
    // it; a living walker is never pushed over a drop, into water or lava (a swimmer aside) or the void. False for a
    // dead actor or where the world cannot.
    virtual bool pushActor(
        size_t actorIndex, float directionX, float directionY, float distance, ActorPushStagger stagger)
    {
        (void)actorIndex;
        (void)directionX;
        (void)directionY;
        (void)distance;
        (void)stagger;
        return false;
    }
    // The horizontal distance between the acting party's centre and a living actor's within which the actor's melee
    // reaches the party (its radius, the party's and its melee range: MM9's attack reach for an MM9 walker); nothing
    // for a dead actor or where the world cannot tell.
    virtual std::optional<float> actorPartyMeleeReach(size_t actorIndex) const
    {
        (void)actorIndex;
        return std::nullopt;
    }
    // A critical blow's interrupt (the Jarl's knockback): a living actor winding up an attack staggers by force, at
    // most once per cooldownSeconds of game time per actor (the actor keeps the time; 0: no cooldown of its own). A
    // monster that never staggers and an actor that is not attacking are left alone (false).
    virtual bool interruptActorWindUp(size_t actorIndex, float cooldownSeconds)
    {
        (void)actorIndex;
        (void)cooldownSeconds;
        return false;
    }
    // Dashes the party `distance` units along the unit direction over a third of a second, with the world's collision
    // (MAW's Knight Charge); false where the world cannot.
    virtual bool dashParty(float directionX, float directionY, float distance)
    {
        (void)directionX;
        (void)directionY;
        (void)distance;
        return false;
    }
    // Raises the party by `height` in place, to fall back from there (MAW's unstuck key); false where the world cannot.
    virtual bool liftParty(float height)
    {
        (void)height;
        return false;
    }
    // Moves at most `maxCount` lootable corpses in front of the party (MAW's gather key, LootGatherDistances); returns
    // how many moved.
    virtual size_t gatherCorpsesToParty(size_t maxCount)
    {
        (void)maxCount;
        return 0;
    }
    // Moves at most `maxCount` ground items that `gathers` accepts in front of the party; returns how many moved.
    virtual size_t gatherWorldItemsToParty(size_t maxCount, const std::function<bool(const InventoryItem &)> &gathers)
    {
        (void)maxCount;
        (void)gathers;
        return 0;
    }
    // The dead actors whose satchels can still be looted (MAW's gather key on a completed map loots them all).
    virtual std::vector<size_t> lootableCorpseActorIndices() const
    {
        return {};
    }
    // The spotted ground items (WorldItemSpotter) that the gather key on a completed map may take, highest index first:
    // taking one shifts the indices after it. Loot containers, items a quest still locks and items whose pickup runs
    // an event are left for the party's own hand.
    virtual std::vector<size_t> collectableSpottedWorldItemIndices() const
    {
        return {};
    }
    // Whether any ground item is spotted (the map progress tab's "loot all" hint).
    virtual bool hasSpottedWorldItems() const
    {
        return false;
    }
    // Takes a ground item out of the spotted ones (the loot filter left it on the ground: it is no longer the party's).
    virtual void unspotWorldItem(size_t worldItemIndex)
    {
        (void)worldItemIndex;
    }
    // Opens an actor's satchel as the active corpse view, as clicking it does; false when it holds nothing.
    virtual bool openActorCorpseView(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Launches the party as the event Jump does: a heading and horizontal and vertical speeds in the event's units
    // (MAW's Puller bosses).
    virtual bool launchParty(float headingRadians, float horizontalSpeed, float verticalSpeed)
    {
        (void)headingRadians;
        (void)horizontalSpeed;
        (void)verticalSpeed;
        return false;
    }
    // Starts the actor's charge at the party now (its wind-up, then the dash), regardless of its trigger band, sight
    // and cooldown; false without the charge modifier or while it charges already.
    virtual bool chargeActor(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Starts the actor's frenzy now (its roar, then the frenzy), regardless of its triggers and cooldown; false
    // without the frenzy modifier, while it is in a frenzy or while it charges.
    virtual bool frenzyActor(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Starts the actor's detonation charge now (then its blast), regardless of its trigger distance, sight and
    // cooldown; false without the detonate modifier, while it detonates, charges or frenzies.
    virtual bool detonateActor(size_t actorIndex)
    {
        (void)actorIndex;
        return false;
    }
    // Charges on this map so far (scenario checks, console); empty for a world without charges.
    virtual std::optional<GameplayChargeCounts> chargeCounts() const
    {
        return std::nullopt;
    }
    // The world's projectiles (scenario checks, debug); null for a world without them.
    virtual const GameplayProjectileService *projectileServiceView() const
    {
        return nullptr;
    }
    // Debug: the actor launches its attack or spell projectile at a point now, regardless of range, recovery and
    // targeting, for reviewing projectile visuals. Worlds without support return false.
    virtual bool debugFireActorProjectile(
        size_t actorIndex,
        GameplayActorAttackAbility ability,
        const GameplayWorldPoint &target)
    {
        (void)actorIndex;
        (void)ability;
        (void)target;
        return false;
    }
    // How far the party has cleared this map (slain and living hostile monsters); false for a world without monsters.
    virtual bool mapKillProgress(MapKillProgress &progress) const
    {
        (void)progress;
        return false;
    }
    // Raises the slain ordinary monsters (no bosses, named actors or NPCs) where they fell, at full health, as
    // "Resurrected <name>", worth this share of their experience; those whose corpse was searched carry no loot
    // (MAW's Nightmare). Returns how many rose; a world without support raises none.
    virtual size_t reviveSlainMonsters(float experienceShare)
    {
        (void)experienceShare;
        return 0;
    }
    // Feeds the AI decision trace (an AI arena) after every AI step and applies its overrides; null unbinds. The
    // trace outlives the binding (GameApplication owns it).
    virtual void bindActorAiTrace(ActorAiTrace *pTrace)
    {
        (void)pTrace;
    }
    virtual const ActorAiTrace *actorAiTrace() const
    {
        return nullptr;
    }
    // Places a script's monsters (GameplayMonsterSpawnRequest) and returns their actor indices; a world without
    // support places none.
    virtual std::vector<size_t> spawnMonsters(const GameplayMonsterSpawnRequest &request)
    {
        (void)request;
        return {};
    }
    virtual bool summonHostileMonsterById(
        int16_t monsterId,
        uint32_t count,
        float x,
        float y,
        float z,
        uint32_t group)
    {
        (void)monsterId;
        (void)count;
        (void)x;
        (void)y;
        (void)z;
        (void)group;
        return false;
    }
    virtual bool tryStartArmageddon(
        size_t casterMemberIndex,
        uint32_t skillLevel,
        SkillMastery skillMastery,
        std::string &failureText) = 0;
    // Time Stop for the acting party's caster (startTimeStop, game/gameplay/ArcaneWorldEffects.h); a world without
    // monsters refuses it.
    virtual bool tryStartTimeStop(size_t casterMemberIndex, uint32_t skillLevel, std::string &failureText)
    {
        (void)casterMemberIndex;
        (void)skillLevel;
        failureText.clear();
        return false;
    }
    // A spell's area look at a point: the impact effect its recipe binds (engine/effects/projectiles.yml), turned by
    // yawRadians about +Z (a cone's effect points along its +X), and its sound where one belongs there (Spell
    // Reaver's burst; Arcane Cage's look and sound are its bars breaking, played where a cage ends). scale sizes the
    // look (Terrify's ring follows its radius). Presentation only; nothing in worlds without effects.
    // soundSeconds: how long the look's own looping sound holds (Whirlwind's loop; 0 its usual one spin interval). A
    // co-op guest's own class ability look outside its try (Whirlwind's swirl: the guest strikes its spins itself)
    // shows at once and goes to its host, which shows it to everyone else (playGuestWorldLook).
    virtual void spawnSpellAreaVisual(uint32_t spellId, float x, float y, float z, float yawRadians, float scale = 1.0f,
        float soundSeconds = 0.0f)
    {
        (void)spellId;
        (void)x;
        (void)y;
        (void)z;
        (void)yawRadians;
        (void)scale;
        (void)soundSeconds;
    }
    virtual void spawnFingerOfDeathVisual(
        std::array<float, 3> origin, std::array<float, 3> chest, FingerOfDeathOutcome outcome)
    {
        (void)origin;
        (void)chest;
        (void)outcome;
    }
    // The Time Stop on the map as the screen shows it (its dial, tint and sounds): seconds left and its whole length,
    // both 0 when none runs. A co-op guest's replica reads it from its monsters.
    virtual std::pair<float, float> timeStopSeconds() const
    {
        return {0.0f, 0.0f};
    }
    virtual bool canActivateWorldHit(
        const GameplayWorldHit &hit,
        GameplayInteractionMethod interactionMethod) const = 0;
    virtual bool activateWorldHit(const GameplayWorldHit &hit) = 0;
    virtual bool activateWorldHitFromSpell(const GameplayWorldHit &hit, uint32_t spellId)
    {
        (void)spellId;
        return activateWorldHit(hit);
    }
    virtual bool canActivateTelekinesisTarget(const GameplayWorldHit &hit) const = 0;
    virtual bool activateTelekinesisTarget(const GameplayWorldHit &hit) = 0;
    virtual std::optional<GameplayPartyAttackActorFacts> partyAttackActorFacts(
        size_t actorIndex,
        bool visibleForFallback) const = 0;
    virtual std::vector<GameplayPartyAttackActorFacts> collectPartyAttackFallbackActors(
        const GameplayPartyAttackFallbackQuery &query) const = 0;
    virtual std::optional<GameplayWorldPoint> partyAttackActorContactPoint(
        size_t actorIndex,
        const GameplayPartyAttackFallbackQuery &query) const
    {
        (void)actorIndex;
        (void)query;
        return std::nullopt;
    }
    // shieldTier: what the blow is to an energy shield (GameplayActorShields); shieldModifiers: what the weapon's tech
    // skill adds to it. hitReaction false: the monster neither flinches nor is knocked back (a solo run's Sweeping
    // Blows and an arrow's Chaining Arrows leaps).
    // weaponItemId: the striking member's weapon, for an indoor map's MonsterDamage hook (E11; 0: none known).
    virtual bool applyPartyAttackMeleeDamage(
        size_t actorIndex,
        int damage,
        const GameplayWorldPoint &source,
        ShieldAttackTier shieldTier,
        const ShieldHitModifiers &shieldModifiers = {},
        bool critical = false,
        bool hitReaction = true,
        uint32_t weaponItemId = 0,
        const PartyDamageSource &attack = {}) = 0;
    virtual bool applyPartyAttackMeleeBModelDamage(size_t bModelIndex, int damage)
    {
        (void)bModelIndex;
        (void)damage;
        return false;
    }
    virtual bool isPartyAttackMeleeBModelTarget(size_t bModelIndex) const
    {
        (void)bModelIndex;
        return false;
    }
    // A destructible decoration (an indoor entity index) a party blow damages.
    virtual bool applyPartyAttackMeleeEntityDamage(size_t entityIndex, int damage)
    {
        (void)entityIndex;
        (void)damage;
        return false;
    }
    virtual bool isPartyAttackMeleeEntityTarget(size_t entityIndex) const
    {
        (void)entityIndex;
        return false;
    }
    // The ward links to draw this frame (WorldFxSystem::syncWardLinks): the actors' shield links that draw a beam, and
    // a world's own ward sources (an indoor map's destructibles with a ward_link).
    virtual void wardLinks(std::vector<GameplayWardLink> &links) const
    {
        links.clear();

        if (const GameplayActorShields *pShields = actorShields())
        {
            pShields->appendWardLinks(links);
        }
    }
    // What holds the actor's ward up, by name, for its inspect panel ("Warded by ..."); empty when nothing does.
    virtual std::vector<std::string> actorWardSourceNames(size_t actorIndex) const
    {
        std::vector<std::string> names;
        const GameplayActorShields *pShields = actorShields();

        if (pShields == nullptr)
        {
            return names;
        }

        std::vector<size_t> sources;
        pShields->wardSources(actorIndex, sources);

        for (const size_t source : sources)
        {
            GameplayActorInspectState sourceState = {};

            if (actorInspectState(source, 0, sourceState) && !sourceState.displayName.empty())
            {
                names.push_back(sourceState.displayName);
            }
        }

        return names;
    }
    // A right-click on a world hit: the inspect facts of the map object there (a standing destructible with a title).
    virtual bool worldObjectInspectState(const GameplayWorldHit &hit, GameplayWorldObjectInspectState &state) const
    {
        (void)hit;
        (void)state;
        return false;
    }
    virtual void applyPartyAttackMeleeEffects(
        size_t actorIndex,
        const CharacterAttackResult &attack,
        const GameplayWorldPoint &source)
    {
        (void)actorIndex;
        (void)attack;
        (void)source;
    }
    virtual bool spawnPartyAttackProjectile(const GameplayPartyAttackProjectileRequest &request) = 0;
    virtual bool castPartyAttackSpell(const GameplayPartyAttackSpellRequest &request) = 0;
    virtual std::vector<GameplayCombatFeedbackEvent> drainCombatFeedbackEvents()
    {
        return {};
    }
    // A party attack's outcome on its target; `missed` for a blow that reached it and missed (or did no harm), or a
    // missile whose hit roll failed.
    virtual void recordPartyAttackWorldResult(
        std::optional<size_t> actorIndex,
        bool attacked,
        bool actionPerformed,
        bool missed) = 0;
    virtual bool worldInteractionReady() const = 0;
    virtual bool worldInspectModeActive() const = 0;
    virtual GameplayWorldPickRequest buildWorldPickRequest(const GameplayWorldPickRequestInput &input) const = 0;
    virtual std::optional<GameplayHeldItemDropRequest> buildHeldItemDropRequest() const = 0;
    virtual GameplayPartyAttackFrameInput buildPartyAttackFrameInput(
        const GameplayWorldPickRequest &pickRequest) const = 0;
    virtual std::optional<size_t> spellActionHoveredActorIndex() const = 0;
    // The hostile actors a party spell may take without a cursor target: on screen, in line of sight and aware of the
    // party, closest first. Built only when a cast asks.
    virtual std::vector<size_t> spellActionVisibleHostileActorIndices() const = 0;
    virtual std::optional<bx::Vec3> spellActionActorTargetPoint(size_t actorIndex) const = 0;
    virtual std::optional<bx::Vec3> spellActionGroundTargetPoint(float screenX, float screenY) const = 0;
    virtual GameplayPendingSpellWorldTargetFacts pickPendingSpellWorldTarget(
        const GameplayWorldPickRequest &request) = 0;
    virtual GameplayWorldHit pickKeyboardInteractionTarget(const GameplayWorldPickRequest &request) = 0;
    virtual GameplayWorldHit pickHeldItemWorldTarget(const GameplayWorldPickRequest &request) = 0;
    virtual GameplayWorldHit pickMouseInteractionTarget(const GameplayWorldPickRequest &request) = 0;
    virtual GameplayWorldHit pickPartyAttackTarget(const GameplayWorldPickRequest &request)
    {
        return pickMouseInteractionTarget(request);
    }
    virtual bool hasCustomWorldItemActivation(size_t worldItemIndex) const
    {
        (void)worldItemIndex;
        return false;
    }
    virtual bool activateCustomWorldItem(size_t worldItemIndex)
    {
        (void)worldItemIndex;
        return false;
    }
    virtual bool worldItemInspectState(size_t worldItemIndex, GameplayWorldItemInspectState &state) const
    {
        (void)worldItemIndex;
        (void)state;
        return false;
    }
    virtual bool updateWorldItemInspectState(size_t worldItemIndex, const InventoryItem &item)
    {
        (void)worldItemIndex;
        (void)item;
        return false;
    }
    virtual bool takeWorldItemInspectState(size_t worldItemIndex, GameplayWorldItemInspectState &state)
    {
        (void)worldItemIndex;
        (void)state;
        return false;
    }
    virtual GameplayWorldHoverCacheState worldHoverCacheState() const = 0;
    virtual GameplayHoverStatusPayload refreshWorldHover(const GameplayWorldHoverRequest &request) = 0;
    virtual GameplayHoverStatusPayload readCachedWorldHover() = 0;
    virtual void clearWorldHover() = 0;
    virtual bool canUseHeldItemOnWorld(const GameplayWorldHit &hit) const = 0;
    virtual bool useHeldItemOnWorld(const GameplayWorldHit &hit) = 0;
    virtual void applyPendingSpellCastWorldEffects(const PartySpellCastResult &castResult) = 0;
    virtual bool dropHeldItemToWorld(const GameplayHeldItemDropRequest &request) = 0;
    virtual bool tryGetGameplayMinimapState(GameplayMinimapState &state) const = 0;
    virtual void collectGameplayMinimapLines(std::vector<GameplayMinimapLineState> &lines) = 0;
    virtual void collectGameplayMinimapMarkers(std::vector<GameplayMinimapMarkerState> &markers) const = 0;
    virtual GameplayChestViewState *activeChestView() = 0;
    virtual const GameplayChestViewState *activeChestView() const = 0;
    virtual void commitActiveChestView() = 0;
    virtual bool takeActiveChestItem(size_t itemIndex, GameplayChestItemState &item) = 0;
    virtual bool takeActiveChestItemAt(uint8_t gridX, uint8_t gridY, GameplayChestItemState &item) = 0;
    virtual bool tryPlaceActiveChestItemAt(const GameplayChestItemState &item, uint8_t gridX, uint8_t gridY) = 0;
    virtual void closeActiveChestView() = 0;
    virtual GameplayCorpseViewState *activeCorpseView() = 0;
    virtual const GameplayCorpseViewState *activeCorpseView() const = 0;
    virtual void commitActiveCorpseView() = 0;
    virtual bool takeActiveCorpseItem(size_t itemIndex, GameplayChestItemState &item) = 0;
    virtual void closeActiveCorpseView() = 0;
};

// Where a world hit lands on a standing destructible a party blow or missile damages (a face, BModel or prop), or
// none: a party missile with no actor under the crosshair flies there (docs/INDOOR_DESTRUCTIBLES.md "Aiming").
inline std::optional<bx::Vec3> standingDestructibleHitPoint(
    const IGameplayWorldRuntime &worldRuntime,
    const GameplayWorldHit &hit)
{
    if (!hit.hasHit || hit.kind != GameplayWorldHitKind::EventTarget || !hit.eventTarget)
    {
        return std::nullopt;
    }

    const GameplayEventTargetHit &target = *hit.eventTarget;
    const bool standing =
        (target.targetKind == GameplayWorldEventTargetKind::Surface
            && worldRuntime.isPartyAttackMeleeBModelTarget(target.targetIndex))
        || (target.targetKind == GameplayWorldEventTargetKind::Entity
            && worldRuntime.isPartyAttackMeleeEntityTarget(target.targetIndex));
    return standing ? std::optional<bx::Vec3>(target.hitPoint) : std::nullopt;
}
}
