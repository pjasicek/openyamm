#pragma once

#include "engine/Localization.h"
#include "game/gameplay/GameplayRuntimeInterfaces.h"
#include "game/party/Party.h"
#include "game/party/SkillData.h"
#include "game/rules/CombatRules.h"

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
class SpellRules;
class SpellTable;

enum class PartySpellCastTargetKind : uint8_t
{
    None = 0,
    Actor,
    Character,
    CharacterOrWorldTarget,
    ActorOrCharacter,
    GroundPoint,
    InventoryItem,
    TelekinesisTarget,
    UtilityUi,
};

enum class PartySpellCastEffectKind : uint8_t
{
    Unsupported = 0,
    Projectile,
    MultiProjectile,
    PartyBuff,
    CharacterBuff,
    CharacterRestore,
    PartyRestore,
    ActorEffect,
    AreaEffect,
    Jump,
    Telekinesis,
    UtilityUi,
};

enum class PartySpellUtilityActionKind : uint8_t
{
    None = 0,
    TownPortalDestination,
    LloydsBeaconSet,
    LloydsBeaconRecall,
};

enum class PartySpellCastStatus : uint8_t
{
    Succeeded = 0,
    InvalidCaster,
    InvalidSpell,
    NotSkilledEnough,
    NotEnoughSpellPoints,
    NeedActorTarget,
    NeedCharacterTarget,
    NeedCharacterOrWorldTarget,
    NeedActorOrCharacterTarget,
    NeedGroundPoint,
    NeedInventoryItemTarget,
    NeedTelekinesisTarget,
    NeedUtilityUi,
    Unsupported,
    Failed,
};

struct PartySpellCastRequest
{
    size_t casterMemberIndex = 0;
    uint32_t spellId = 0;
    // Set by castSpell alone: the spell the caster cast when spellId is the spell it casts as (castsAsSpellId). Its
    // school gives the skill, its row the rank, cost, recovery, name and look. 0: spellId itself.
    uint32_t ownSpellId = 0;
    bool quickCast = false;
    std::optional<size_t> targetActorIndex;
    std::optional<size_t> targetCharacterIndex;
    // The party targetCharacterIndex names a member of, when it is another player's (a co-op session); null for the
    // caster's own. It serves the spells on one character: heals, cures, revivals and the one-character buffs.
    Party *pTargetParty = nullptr;
    // The session's player whose character targetCharacterIndex names, as the casting game chose it (the crosshair
    // on that player's body, or the one near who needs the spell most); PlayerCommands finds pTargetParty by it.
    std::optional<PlayerId> targetPlayer;
    // The other players' parties in reach of the caster's aid (a co-op session; GameSession::aidReach): a party buff
    // and the party-wide form of a character buff reach them too, each for the normal duration.
    std::vector<Party *> aidParties;
    std::optional<size_t> targetItemMemberIndex;
    std::optional<uint8_t> targetInventoryGridX;
    std::optional<uint8_t> targetInventoryGridY;
    std::optional<EquipmentSlot> targetEquipmentSlot;
    // The host alone rolls Finger of Death.
    bool guestPreview = false;
    bool hasTargetPoint = false;
    float targetX = 0.0f;
    float targetY = 0.0f;
    float targetZ = 0.0f;
    std::optional<GameplayWorldHit> telekinesisTarget;
    std::optional<GameplayWorldHit> targetWorldHit;
    uint32_t skillLevelOverride = 0;
    SkillMastery skillMasteryOverride = SkillMastery::None;
    // Scrolls and wands provide fixed spell power without requiring the caster to know the spell mastery.
    bool bypassRequiredMastery = false;
    // Read from a scroll: the party's rules may hold its buff as a fixed aura (SpellRules::castSourceBuff).
    bool fromScroll = false;
    // A co-op guest's cast that a scroll pays for: the scroll's item id (0: none). The host takes one with the cast
    // (CoopSession), out of that player's hand or bags. Kept through the choice of a target, where fromScroll is not.
    uint32_t scrollItemId = 0;
    // NPC and scripted casts can use a party member as the UI speaker without requiring that member to be ready.
    bool bypassGameplayCasterValidation = false;
    bool turnBasedPendingAction = false;
    bool spendMana = true;
    bool applyRecovery = true;
    bool hasViewTransform = false;
    float viewX = 0.0f;
    float viewY = 0.0f;
    float viewZ = 0.0f;
    float viewYawRadians = 0.0f;
    float viewPitchRadians = 0.0f;
    float viewAspectRatio = 1.0f;
    // The view's vertical field of view in degrees (the caster's video.field_of_view).
    float viewVerticalFovDegrees = 60.0f;
    // A solo run's casting hand on screen (normalized device x right, y up; the view model's): with the view
    // transform, the spell's missiles start there in front of the eye instead of at the party's centre.
    std::optional<std::array<float, 2>> handScreenPoint;
    PartySpellUtilityActionKind utilityAction = PartySpellUtilityActionKind::None;
    std::string utilityActionId;
    uint8_t utilitySlotIndex = 0;
    bool hasUtilityMapMove = false;
    int32_t utilityMapMoveX = 0;
    int32_t utilityMapMoveY = 0;
    int32_t utilityMapMoveZ = 0;
    std::string utilityMapMoveMapName;
    std::optional<int32_t> utilityMapMoveDirectionDegrees;
    bool utilityMapMoveUseMapStartPosition = false;
    bool utilityMapMoveUseFullscreenLoading = false;
    std::string utilityStatusText;
    int utilityPreviewWidth = 0;
    int utilityPreviewHeight = 0;
    std::vector<uint8_t> utilityPreviewPixelsBgra;
};

// Arcane Missiles' missiles still to leave after the first (ArcaneSpellRules.h): PlayerCommands sends them one every
// intervalSeconds from where the caster's party stands then, at the target or, once it is dead, the nearest monster in
// sight. In a party they are paid for at the cast; a solo hero's channel pays each as it leaves and ends when the hero
// moves or does anything else. Not saved: a save or a map change drops the missiles not yet sent.
struct PartyMissileVolley
{
    struct Shot
    {
        int damage = 0;
        bool critical = false;
    };

    // The first missile's request: the others take its spell, skill, target and look.
    GameplayPartySpellProjectileRequest missile;
    // Where the missiles leave from, from the caster's party's feet.
    float sourceOffsetX = 0.0f;
    float sourceOffsetY = 0.0f;
    float sourceOffsetZ = 0.0f;
    std::vector<Shot> shots;
    float intervalSeconds = 0.0f;
    bool channel = false;
    // A channel's: each missile's spell points, where the hero stood, and the recovery once it ends.
    int manaPerMissile = 0;
    float channelX = 0.0f;
    float channelY = 0.0f;
    float channelRecoverySeconds = 0.0f;
    // Cast at a point, not a monster: with no monster in front the missiles keep flying at it (missile.targetX/Y/Z).
    bool aimedAtPoint = false;
    // The cast's view (hasView): later missiles turn only on monsters in front of it. A solo hero's missiles leave the
    // casting hand (PartySpellCastRequest::handScreenPoint): the hand on screen (the arms hold the cast there while
    // the channel lasts), the eye from the feet, and the view.
    bool hasView = false;
    std::optional<std::array<float, 2>> handScreenPoint;
    float viewOffsetX = 0.0f;
    float viewOffsetY = 0.0f;
    float viewOffsetZ = 0.0f;
    float viewYawRadians = 0.0f;
    float viewPitchRadians = 0.0f;
    float viewAspectRatio = 1.0f;
    float viewVerticalFovDegrees = 60.0f;
};

// Where a volley's next missile leaves, from the caster's party's position and feet: the casting hand under the view's
// yaw and pitch (the cast's when none is given), else the cast's offset from the feet.
std::array<float, 3> partyMissileVolleySource(const PartyMissileVolley &volley, float partyX, float partyY,
    float footZ, std::optional<std::pair<float, float>> viewYawPitch);

struct PartySpellCastResult
{
    PartySpellCastStatus status = PartySpellCastStatus::Failed;
    PartySpellCastTargetKind targetKind = PartySpellCastTargetKind::None;
    PartySpellCastEffectKind effectKind = PartySpellCastEffectKind::Unsupported;
    uint32_t spellId = 0;
    uint32_t manaCost = 0;
    uint32_t skillLevel = 0;
    SkillMastery skillMastery = SkillMastery::None;
    float recoverySeconds = 0.0f;
    // Failed because the spell does nothing for the chosen target; it cost nothing, and a scroll goes back.
    bool targetRefused = false;
    bool hasSourcePoint = false;
    float sourceX = 0.0f;
    float sourceY = 0.0f;
    float sourceZ = 0.0f;
    std::string statusText;
    std::vector<size_t> affectedCharacterIndices;
    struct ScreenOverlayRequest
    {
        uint32_t colorAbgr = 0x00000000u;
        float durationSeconds = 0.0f;
        float peakAlpha = 0.0f;
    };
    std::optional<ScreenOverlayRequest> screenOverlayRequest;
    // Arcane Missiles: the volley's missiles after the first, for PlayerCommands to send.
    std::optional<PartyMissileVolley> missileVolley;

    bool succeeded() const
    {
        return status == PartySpellCastStatus::Succeeded;
    }
};

struct PartySpellDescriptor
{
    uint32_t spellId = 0;
    PartySpellCastTargetKind targetKind = PartySpellCastTargetKind::None;
    PartySpellCastEffectKind effectKind = PartySpellCastEffectKind::Unsupported;
    // The party buff a PartyBuff spell gives (at Grandmaster; its first, for a spell that gives several).
    std::optional<PartyBuffId> partyBuff;
};

class PartySpellSystem
{
public:
    // The refusal of a spell cast where the map forbids casting: under water (MM7's Shoals, OY-350) the original's
    // text, elsewhere (Xeen's sealed towers) a text of its own.
    static constexpr const char *UnderwaterText = Engine::trNoop("You can't do that while underwater").data();
    static constexpr const char *NoSpellsHereText = Engine::trNoop("Spells do not work here").data();
    static const char *spellcastingRefusalText(const IGameplayWorldRuntime &worldRuntime);

    static std::optional<PartySpellDescriptor> describeSpell(uint32_t spellId);
    // The party buff the spell gives in the party's world (describeSpell's, but MM9's Fleet Foot for Fly's slot there).
    static std::optional<PartyBuffId> partyBuffOfSpell(const Party &party, uint32_t spellId);
    // Mana an ordinary cast would spend, or nullopt when the caster lacks the skill for the spell.
    // What the spell costs this caster, under the party's rules: a party's Arcane Missiles the whole volley, a solo
    // hero's one missile.
    static std::optional<uint32_t> manaCost(
        const Party &party,
        const Character &caster,
        const SpellTable &spellTable,
        uint32_t spellId);
    // Why the member cannot cast the spell now beyond its SP and a target, as castSpell would refuse it: its cooldown
    // (SpellCooldowns.h), a class ability's running effect or class bar (ClassAbilities::castRefusal), the rules'
    // castRefusal. Nothing when it can. The battle orders and the upkeep list pass over a spell with a reason.
    static std::optional<std::string> readinessRefusal(
        const Party &party,
        size_t casterIndex,
        const SpellEntry &spell);
    // Whether a class ability's cast would be refused at a press now (readinessRefusal; Thunder Bolt with no living
    // hostile monster within its reach, Thunderclap with none in its cone along the view): the arms play no gesture.
    static bool classAbilityRefusedNow(
        const Party &party,
        size_t casterIndex,
        const SpellEntry &spell,
        const IGameplayWorldRuntime *pWorldRuntime);
    // Whether the place and the hour let the spell be cast: the outdoor-only spells indoors (Sunray where the rules
    // allow it), the indoor-only ones outdoors and Sunray outdoors at night fail with recovery (castSpell).
    static bool worldAllowsSpell(const Party &party, const IGameplayWorldRuntime &worldRuntime, uint32_t spellId);
    static std::optional<FingerOfDeathOdds> fingerOfDeathPreview(
        const Party &party, size_t casterMemberIndex, const IGameplayWorldRuntime &world, size_t actorIndex,
        const PartySpellCastRequest &request = {});
    static float ringOfFireRadius(SkillMastery mastery);
    // Why a Town Portal is refused here and now, or nothing when one would open: the map forbids it (world.yml
    // noTeleportMaps, the scene) or the ruleset refuses it with enemies near (MAW's Beyond Madness). The cast and
    // evt.TownPortalRefusal() (Kore's and Hesper's way home, K-22) ask the same, so they cannot drift. The cast's own
    // skill rule (below Grandmaster with enemies near) is the caster's, not the place's, and is not part of it.
    static std::optional<std::string> townPortalRefusal(const Party &party, const IGameplayWorldRuntime &worldRuntime);
    // Whether a quick or attack cast of this spell on a member picks its own target (quickCastCharacterTarget): the
    // heals, cures and revivals. A buff on one member asks for its target.
    static bool hasQuickCastCharacterTarget(uint32_t spellId);
    // The member a quick or attack spell on a member targets: the dead for Raise Dead and Resurrection, the
    // petrified for Stone to Flesh; for a heal the lowest HP share among members at or below a third of their
    // maximum, else the one who gains the most from this cast (ties to the lowest share), else, nobody wounded, a
    // member with the condition it cures (MAW's Greater Heal and Remove Curse); a cure's condition; for the rest the
    // wounded member with the fewest HP. Nothing when nobody fits.
    static std::optional<size_t> quickCastCharacterTarget(
        const Party &party,
        size_t casterIndex,
        uint32_t spellId,
        const SpellTable *pSpellTable);
    // Upkeep (docs/BATTLE_ORDERS.md): the spells a member's upkeep list takes. The party buffs but Invisibility
    // (any other cast ends it), the buffs on members (Bless, Preservation, Regeneration, Hammerhands, Pain Reflection,
    // Glamour, Mistform), the heals, cures and revivals of hasQuickCastCharacterTarget, Power Cure and Awaken.
    static bool isUpkeepSpell(uint32_t spellId);
    // An upkeep spell that is a buff: on the party, on members or several party buffs at once (not a heal, cure,
    // revival, Power Cure or Awaken). An attack order skips one while it is up on everyone it reaches (OY-487).
    static bool isUpkeepBuffSpell(uint32_t spellId);
    struct UpkeepNeed
    {
        // The member a spell on one member goes to; none for a spell on the whole party.
        std::optional<size_t> targetCharacterIndex;
    };
    // Whether an upkeep cast of the spell by this member is due now, and at whom:
    // - a buff: it is gone, or less of it is left than renewBelowMinutes allows (upkeepBuffDue, against what this
    //   member's cast gives); for a spell of several party buffs, any of them; for a buff on members, on any member
    //   who can still be healed, and the one with the least left is the target (the spell's party-wide masteries
    //   ignore it);
    // - a heal, cure or revival: quickCastCharacterTarget finds a member; Power Cure: someone is wounded; Awaken:
    //   someone sleeps.
    // Nothing for a spell the rules cast as an aura (a press would switch it off again) or one that is not an upkeep
    // spell. Mana, the place and the order's other conditions are the caller's.
    static std::optional<UpkeepNeed> upkeepNeed(
        const Party &party,
        size_t casterIndex,
        uint32_t spellId,
        const SpellTable *pSpellTable,
        std::optional<uint16_t> renewBelowMinutes);
    // The monster a quick cast takes when none is under the cursor: the closest visible hostile within
    // SpellActorTargetRange, whether or not it has noticed the party, or, for a spell the
    // rules spread (SpellRules::quickCastSpreadsDebuff, MAW), the visible hostile within 4800 whose debuff of the spell
    // ends soonest (an undead one for Control Undead), the closer on a tie (SPL-18).
    static std::optional<size_t> quickCastActorTarget(
        const IGameplayWorldRuntime &worldRuntime,
        const SpellRules &spellRules,
        uint32_t spellId);
    // The original pick depth of spell and missile targets (MM7/MM8; OpenEnroth's RangedAttackDepth). The player's
    // actor-targeted casts reach no further; scripted casts are not limited.
    static constexpr float SpellActorTargetRange = 5120.0f;
    // The furthest from the party a party's Meteor Shower or Starburst falls (a design limit, shorter than the
    // original's pick depth).
    static constexpr float FallingSpellTargetRange = 3500.0f;
    // Where a party's Meteor Shower or Starburst aimed at the point falls: a point beyond FallingSpellTargetRange
    // comes back along the same line to that range. Other spells keep the point. The cast and its aiming marker both
    // use it.
    static bx::Vec3 resolveFallingSpellTargetPoint(
        const IGameplayWorldRuntime &worldRuntime,
        uint32_t spellId,
        const bx::Vec3 &targetPoint);
    // Whether the actor, alive or dead, is within SpellActorTargetRange of the party's feet.
    static bool isActorWithinSpellTargetRange(const IGameplayWorldRuntime &worldRuntime, size_t actorIndex);
    // A living, visible actor within spell reach of the party; with `requireHostile` (the targets the game picks for
    // a quick or attack spell) only a hostile one.
    static bool isUsableSpellActorTarget(
        const IGameplayWorldRuntime &worldRuntime,
        size_t actorIndex,
        bool requireHostile);
    // What one hit of the caster's damage spell would deal before its target's resistances, as a cast rolls it (the
    // rules' range with the caster's spell-damage share and the map's, IGameplayWorldRuntime::spellDamagePercent), and
    // the hits one cast makes (the missiles of Sparks and the other fans); nothing for a spell that rolls no damage or
    // a caster without the skill.
    struct DamagePreview
    {
        SpellDamagePreview hit;
        uint32_t hits = 1;
    };
    static std::optional<DamagePreview> damagePreview(
        const Party &party,
        const Character &caster,
        const SpellTable &spellTable,
        uint32_t spellId,
        int mapSpellDamagePercent);
    // The HP the caster's heal spell would give one member, as a cast applies it (the ruleset's heal, else Standard's
    // Heal), before any crit; nothing for a spell that does not heal or a caster without the skill.
    static std::optional<int> healAmount(
        const Party &party,
        const Character &caster,
        const SpellTable &spellTable,
        uint32_t spellId);
    // What the spell popup says a heal gives: healAmount's number, Standard's Power Cure and Shared Life included, and
    // who gets it (Shared Life adds it to the hit points it shares out). Nothing below the spell's own mastery.
    enum class HealReach
    {
        OneMember,
        EveryMember,
        SharedPool,
    };
    struct HealPreview
    {
        int amount = 0;
        HealReach reach = HealReach::OneMember;
    };
    static std::optional<HealPreview> healPreview(
        const Party &party,
        const Character &caster,
        const SpellTable &spellTable,
        uint32_t spellId);

    static PartySpellCastResult castSpell(
        Party &party,
        IGameplayWorldRuntime &worldRuntime,
        const SpellTable &spellTable,
        const PartySpellCastRequest &request);
};
}
