#pragma once

#include "game/audio/SoundIds.h"
#include "game/gameplay/GameMechanics.h"
#include "game/gameplay/GameplayCombatController.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/gameplay/GameplayScreenState.h"
#include "game/gameplay/GameplaySpellActionController.h"
#include "game/ui/GameplayUiController.h"

#include <cstdint>
#include <array>
#include <functional>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class ItemTable;
class MonsterProjectileTable;
class MonsterTable;
class Mm9HirelingTable;
class Party;
class GameplayScreenRuntime;
class GameplaySpellService;
class SpecialItemEnchantTable;
class SpellTable;

class GameplayActionController
{
public:
    enum class QuickCastActionResult
    {
        Failed,
        CastStarted,
        AttackFallback
    };

    struct QuickCastActionConfig
    {
        bool canRunAction = false;
        bool quickCastPressed = false;
        bool hasReadyMember = false;
        // Turn-based mode: a held key repeats only after the first-repeat pause, then on the interval, as the
        // original's key repeat, so a tap acts for one member; Fast attack repeat does not shorten that pause.
        bool turnBased = false;
        // The Fast attack repeat setting: the first repeat comes after the short interval, not the key-repeat pause.
        bool fastRepeat = false;
        // A ready member whose last recovery was shorter than the held-key repeat (HeldActionRepeatDebounceSeconds,
        // Party::quickRecoveryReadyMember): while the key repeats in real time it acts as soon as it has recovered,
        // without moving the repeat the other members keep (the user, 2026-11-26).
        std::optional<size_t> quickRecoveryMember;
    };

    struct QuickCastActionDecision
    {
        bool shouldBeginQuickCast = false;
        // The cast is quickRecoveryMember's own: the caller makes it the active member first.
        std::optional<size_t> quickRecoveryMember;
    };

    struct AttackActionConfig
    {
        bool attackPressed = false;
        bool hasReadyMember = false;
        // Turn-based mode: a held key repeats only after the first-repeat pause, then on the interval, as the
        // original's key repeat, so a tap acts for one member; Fast attack repeat does not shorten that pause.
        bool turnBased = false;
        // The Fast attack repeat setting: the first repeat comes after the short interval, not the key-repeat pause.
        bool fastRepeat = false;
        // A ready member whose last recovery was shorter than the held-key repeat (HeldActionRepeatDebounceSeconds,
        // Party::quickRecoveryReadyMember): while the key repeats in real time it acts as soon as it has recovered,
        // without moving the repeat the other members keep (the user, 2026-11-26).
        std::optional<size_t> quickRecoveryMember;
    };

    struct AttackActionDecision
    {
        bool shouldAttemptAttack = false;
        bool pressedThisFrame = false;
        // The attack is quickRecoveryMember's own: the caller makes it the active member first.
        std::optional<size_t> quickRecoveryMember;
    };

    struct WorldPoint
    {
        float x = 0.0f;
        float y = 0.0f;
        float z = 0.0f;
    };

    struct PartyAttackActorFacts
    {
        size_t actorIndex = 0;
        int16_t monsterId = 0;
        std::string displayName;
        WorldPoint position = {};
        uint16_t radius = 0;
        uint16_t height = 0;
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
    };

    static bool isPartyAttackActorTargetable(const GameplayPartyAttackActorFacts &actor)
    {
        return !actor.isDead && actor.currentHp > 0 && !actor.isInvisible;
    }

    static bool isPartyAttackFallbackCandidate(const GameplayPartyAttackActorFacts &actor)
    {
        return isPartyAttackActorTargetable(actor)
            && actor.hostileToParty
            && actor.visibleForFallback
            && actor.lineOfSightToParty;
    }

    // With no actor under the crosshair, a standing destructible there (a face, BModel or prop a party blow or
    // missile damages) takes the attack instead of the nearest hostile, unless that hostile is within blow reach.
    // A standing destructible under the crosshair wins over the fallback hostile when that one is out of blow reach,
    // or when a ward holds it (a blow would do nothing: aiming at a Ward Heart beside its boss hits the Heart).
    static bool crosshairDestructibleOverridesFallback(bool crosshairOnStandingDestructible, float fallbackDistance,
        bool fallbackWarded = false);
    // Whether a party attack made now meets an actor in blow reach, as executePartyAttack picks its target (the usable
    // actor under the crosshair, else the nearest hostile the fallback finds): a solo dragon rakes it, or breathes.
    static bool partyAttackTargetInMeleeReach(IGameplayWorldRuntime &world, const GameplayPartyAttackFrameInput &input,
        std::optional<size_t> directActorIndex);
    // The actor that attack strikes, picked the same way (a solo run's Sweeping Blows sweeps around it).
    static std::optional<size_t> partyAttackActorTarget(IGameplayWorldRuntime &world,
        const GameplayPartyAttackFrameInput &input, std::optional<size_t> directActorIndex);

    struct AttackCastResult
    {
        bool castStarted = false;
        bool followupUiActive = false;
    };

    struct PartyAttackConfig
    {
        GameplayScreenRuntime *pRuntime = nullptr;
        GameplaySpellService *pSpellService = nullptr;
        IGameplayWorldRuntime *pWorldRuntime = nullptr;
        Party *pParty = nullptr;
        const ItemTable *pItemTable = nullptr;
        const SpellTable *pSpellTable = nullptr;
        const MonsterTable *pMonsterTable = nullptr;
        // The worlds' party guns (monster_projectiles.yml party): a listed gun fires its own missile and sound.
        const MonsterProjectileTable *pMonsterProjectileTable = nullptr;
        const SpecialItemEnchantTable *pSpecialItemEnchantTable = nullptr;
        // The MM9 hirelings' rows, for an active hireling's attack or spell (MM9 world only).
        const Mm9HirelingTable *pMm9HirelingTable = nullptr;
        std::optional<size_t> directTargetActorIndex;
        std::optional<WorldPoint> directTargetHitPoint;
        std::optional<size_t> directTargetBModelIndex;
        // A decoration under the cursor (an indoor entity index): a destructible prop a blow damages.
        std::optional<size_t> directTargetEntityIndex;
        float directWorldTargetDistance = 0.0f;
        std::string directTargetName;
        WorldPoint partyPosition = {};
        WorldPoint rangedSource = {};
        WorldPoint rangedRight = {};
        WorldPoint defaultRangedTarget = {};
        WorldPoint rayRangedTarget = {};
        bool hasRayRangedTarget = false;
        GameplayPartyAttackFallbackQuery fallbackQuery = {};
        GameplayWorldHoverRequest worldInspectionRefreshRequest = {};
        uint32_t randomSeed = 0;
        uint32_t arrowProjectileObjectId = 0;
        uint32_t fireArrowProjectileObjectId = 0;
        uint32_t throwingDaggerProjectileObjectId = 0;
        uint32_t throwingAxeProjectileObjectId = 0;
        uint32_t blasterProjectileObjectId = 0;
        bool pressedThisFrame = false;
        GameplaySpellActionController::TargetQueries targetQueries = {};
        // The first-person view model's blade direction across the screen at the blow (right, up): the melee hit
        // effect follows it instead of the attacker's side of the portrait row.
        std::optional<std::array<float, 2>> blowScreenDirection;
        // A view model swing that landed its blow now: its whoosh played when it started, and the recovery counts
        // from the press, so the time it took is taken off.
        bool swingSoundPlayed = false;
        float recoverySpentSeconds = 0.0f;
        // A solo run's talent blow (devdocs/solo_action/TALENT_INTERACTIONS.md): the weapon attack whatever the battle
        // orders say (Charge's 100 % blow too), at this share of its damage. An extra blow (Cleave's other monsters,
        // Sweeping Blows) plays no sound and costs no recovery; a shot prefers the bow even in melee reach.
        bool talentBlow = false;
        float talentShare = 1.0f;
        // The talent's recovery as a share of the attack's (TalentDefinition::recovery).
        float talentRecoveryScale = 1.0f;
        bool talentExtraBlow = false;
        bool talentShot = false;
        // Multishot: the bow shot leaves as this many arrows fanned evenly over the arc (radians, the whole width),
        // each on its own heading, hitting the first monster in its line.
        uint8_t talentFanArrows = 0;
        float talentFanArcRadians = 0.0f;
        // A talent's blow that makes the monster neither flinch nor stagger back (Sweeping Blows' extra blows).
        bool talentNoHitReaction = false;
        // A Whirlwind spin's blow (ClassAbilities.h): a talent blow (talentBlow) struck whatever the recovery, without
        // the swing's sound (the spin's whoosh plays) or recovery, the class's follow-ups or rage from the hit; its hit
        // sound plays where it lands. It is a whole blow to the rules otherwise (its leech, its on-hit effects).
        bool whirlwindSpin = false;
        // Chaining Arrows: every arrow of a bow shot leaps on from the monster it strikes to this many more, each
        // within chainRadius of the one before and struck at chainShare of its damage.
        uint8_t chainCount = 0;
        float chainShare = 0.0f;
        float chainRadius = 0.0f;
        // A solo run with the bow in the arms (swapped in, ViewModelLink::bowSelected, or an archer with no main-hand
        // weapon): Attack shoots even at melee range, where a party member would strike with the bow's melee fallback
        // (or fists). The one rule a solo run changes.
        bool preferBow = false;
    // A solo run with the melee weapon in the arms: Attack never shoots, as a party member out of melee reach would
    // (a weapon order to shoot included); with nothing in reach the blow swings at the air. Talent shots still shoot.
    bool preferMelee = false;
        // A talent order (BattleOrderKind::Talent) whose conditions hold: uses the talent now and says whether it was
        // used (learned, off cooldown, a target or a drawn bow where it needs one). Unset, talent orders are passed
        // over (party runs, turn-based combat, a talent's own blows).
        std::function<bool(const std::string &talentId)> useTalentOrder;
    };

    struct PartyAttackExecutionResult
    {
        bool attempted = false;
        bool actionPerformed = false;
        bool attacked = false;
        bool killed = false;
        std::optional<size_t> targetActorIndex;
        size_t actingMemberIndex = 0;
        CharacterAttackResult attack = {};
        // The acting member held (BattleOrderFallback::Hold): nothing was done. In real time every other ready
        // combatant was tried too; in turn-based mode the caller passes the member's turn.
        bool held = false;
        // A talent order acted (useTalentOrder): the talent did its own blows, recovery and cooldown.
        bool talentUsed = false;
    };

    // A held Attack or Quick Cast key repeats like an OS key repeat: first after a pause long enough that an ordinary
    // tap (about 0.2 s) acts once, then at the short interval (OY-189).
    static constexpr float HeldActionFirstRepeatDelaySeconds = 0.5f;
    static constexpr float HeldActionRepeatDebounceSeconds = 0.14f;

    static void updateCooldowns(GameplayScreenState &screenState, float deltaSeconds);
    static QuickCastActionDecision updateQuickCastAction(
        GameplayScreenState::QuickSpellState &quickSpellState,
        const QuickCastActionConfig &config);
    static void applyQuickCastActionResult(
        GameplayScreenState::QuickSpellState &quickSpellState,
        QuickCastActionResult result);
    static AttackActionDecision updateAttackAction(
        GameplayScreenState::AttackActionState &attackActionState,
        GameplayScreenState::QuickSpellState &quickSpellState,
        const AttackActionConfig &config);
    // An Attack press: the active combatant's attack (a member's battle orders, game/party/BattleOrders.h); in real time
    // a member who holds hands the press to the next ready combatant.
    static PartyAttackExecutionResult executePartyAttack(const PartyAttackConfig &config);
    // The spell the active member's battle orders cast on an Attack made now, as executePartyAttack walks them (whether
    // it finds a target is left to the cast); none when a blow, shot or talent order comes first, or the fallback.
    // config.useTalentOrder is only asked whether the talent is ready. A solo view model shows the cast from the press.
    static std::optional<std::string> attackOrderSpell(
        const PartyAttackConfig &config, std::optional<size_t> &targetActorIndex);
    // The swing sound of the member's melee weapon at a point (a view model swing plays it as the swing starts).
    static void playMeleeSwingSound(GameplayScreenRuntime &runtime, const Character &attacker, const ItemTable *pItemTable,
                                    float x, float y, float z);
    struct PartyUpkeepConfig
    {
        GameplayScreenRuntime *pRuntime = nullptr;
        GameplaySpellService *pSpellService = nullptr;
        IGameplayWorldRuntime *pWorldRuntime = nullptr;
        Party *pParty = nullptr;
        const SpellTable *pSpellTable = nullptr;
        // A fresh press, not a repeat of a held key: says why nothing was cast.
        bool pressedThisFrame = false;
    };

    struct PartyUpkeepResult
    {
        // A member began an upkeep cast.
        bool attempted = false;
        bool castStarted = false;
        size_t actingMemberIndex = 0;
    };

    struct UpkeepActionDecision
    {
        bool shouldAttemptUpkeep = false;
        bool pressedThisFrame = false;
    };

    // The Upkeep key this frame: a press acts once, and a held key repeats as Attack does (not in turn-based mode).
    static UpkeepActionDecision updateUpkeepAction(
        GameplayScreenState::UpkeepActionState &upkeepActionState,
        bool upkeepPressed,
        bool turnBased);
    // An Upkeep press (devdocs/BATTLE_ORDERS.md "Upkeep"): a ready member casts the first spell of their upkeep list
    // that is due (PartySpellSystem::upkeepNeed), whose conditions hold and that they can pay for. In real time the
    // active member is tried first, then the other ready members, one cast per press; in turn-based mode only the
    // member whose turn it is, and the cast is that turn.
    static PartyUpkeepResult executePartyUpkeep(const PartyUpkeepConfig &config);
    // The Unstuck action (MAW's L key): lifts the party when its rules allow it now, else does nothing and says why.
    // True when the party was lifted.
    static bool tryUnstuckParty(Party &party, IGameplayWorldRuntime &worldRuntime, std::string &statusText);
    // The Knight Charge action at the actor under the cursor: what the party's rules say of it (empty for nothing to
    // show); nothing in rules or parties without a charge.
    static std::optional<std::string> tryPartyCharge(
        Party &party,
        IGameplayWorldRuntime &worldRuntime,
        std::optional<size_t> targetActorIndex);
    struct GatherLootResult
    {
        std::optional<std::string> statusText;
        // Set (active) when the map was complete and its satchels were looted outright.
        GameplayUiController::LootSummaryOverlayState summary;
    };

    // The gather key (MAW's K): brings the corpses and ground items the party's rules name in front of the party and
    // says how many came; on a completed map it first loots every satchel into the bags. Nothing in rules without it.
    static GatherLootResult gatherLoot(Party &party, IGameplayWorldRuntime &worldRuntime);

private:
    static PartyAttackExecutionResult executeActiveCombatantAttack(const PartyAttackConfig &config);
};
} // namespace OpenYAMM::Game
