#pragma once

#include "engine/ApplicationConfig.h"
#include "engine/AssetFileSystem.h"
#include "engine/net/LoopbackTransport.h"
#include "game/app/GameApplication.h"
#include "game/app/GamepadMapper.h"
#include "game/app/GamepadNavigation.h"
#include "game/events/EventRuntime.h"
#include "game/gameplay/GameplayWorldInteraction.h"
#include "game/gameplay/QuestHandInMarkers.h"
#include "game/party/Party.h"

#include <array>
#include <cstddef>
#include <filesystem>
#include <optional>
#include <string>
#include <vector>

namespace OpenYAMM::Game
{
class CombatLog;
class CoopSession;
class TurnBasedCombatRuntime;
class MawRules;
enum class Mm9QuestMarkerState : uint8_t;
struct ScenarioPose
{
    std::string mapFileName;
    float x = 0.0f;
    float y = 0.0f;
    float z = 0.0f;
    float yawRadians = 0.0f;
    float pitchRadians = 0.0f;
};

struct ScenarioInteractionResult
{
    bool picked = false;
    bool activated = false;
    std::string mapFileName;
    GameplayWorldHit hit = {};
};

struct ScenarioMovementCommand
{
    ScenarioPose startPose = {};
    float durationSeconds = 0.0f;
    bool forward = true;
    bool backward = false;
    bool strafeLeft = false;
    bool strafeRight = false;
    bool jump = false;
    bool flyUp = false;
    bool flyDown = false;
    // Outdoors: the party starts flying at the start pose's height (a Fly buff must be on), not on the floor under it.
    bool startFlying = false;
    bool shift = false;
    bool ctrl = false;
    bool actorCollision = true;
    bool actorAi = true;
    std::optional<float> endYawRadians;
    std::optional<float> endPitchRadians;
};

// The party's water state on a map with scene water volumes (assert `water`).
struct ScenarioWaterStatus
{
    std::string state;
    bool eyeUnder = false;
    float breath = 1.0f;
    uint32_t drowningTicks = 0;
    float footZ = 0.0f;
};

struct ScenarioMovementResult
{
    ScenarioPose startPose = {};
    ScenarioPose finalPose = {};
};

// walk_to: the party walks to a point as a player would, with the movement keys only. The route comes from the
// monsters' indoor path planner (straight on outdoor maps); the party turns toward each waypoint and holds Forward,
// jumps when stuck and plans again from where it stands.
struct ScenarioWalkRequest
{
    std::vector<ScenarioPose> points;           // the hand-placed waypoints, the last one the target
    float arriveRadius = 64.0f;
    std::optional<float> zTolerance;            // arrival also needs the feet this near the target's height
    float timeoutSeconds = 180.0f;
    float clearHostilesRadius = 0.0f;           // kills the party's enemies this near every half second (0: none)
    std::optional<float> clearHostilesHeight;   // and within this height of the party's feet (unset: the default band)
    std::string expectMap;                      // arriving on this map ends the walk (an exit on the way)
    bool plan = true;
    size_t nodeLimit = 400000;
    bool closeDialogs = false;                  // a dialogue an event opens on the way is closed, else it ends the walk
};

struct ScenarioWalkResult
{
    bool arrived = false;
    bool dialogOpened = false;
    float seconds = 0.0f;
    size_t replans = 0;
    size_t jumps = 0;
    size_t clicks = 0;
    size_t hostilesKilled = 0;
    size_t closedDialogs = 0;
    std::vector<std::string> trail;             // positions and events along the way, the run's evidence
    ScenarioPose finalPose = {};
};

struct ScenarioCombatLootRequest
{
    std::optional<size_t> actorIndex;
    std::string targetName;
    uint32_t expectedItemId = 0;
};

struct ScenarioCombatLootResult
{
    size_t actorIndex = GameplayInvalidWorldIndex;
    bool damageApplied = false;
    bool corpseActivated = false;
    bool worldItemActivated = false;
    bool expectedItemExposed = false;
    bool expectedItemAcquired = false;
};

// A party member's real attacks on an actor (party_attack), the actor healed after each so it stays up.
struct ScenarioPartyAttackRequest
{
    size_t actorIndex = 0;
    size_t memberIndex = 0;
    int count = 1;
    // The player whose party attacks: the local one, or a co-op session's guest (GameSession::addGuestPlayer).
    PlayerId player = LocalPlayer;
    // The attacks are meant to kill: the step ends well with the blow that does, and no damage is measured.
    bool kill = false;
    // Conditions the member has for these attacks; they are lifted again afterwards.
    std::vector<CharacterCondition> conditions;
    // The member's attack spell for these attacks (restored afterwards); when set, the attacks go through the
    // gameplay runtime and spell service, so a castable attack spell is really cast.
    std::optional<std::string> attackSpell;
};

// A spell a party member casts (cast_spell): its school skill set first when `skill` is given, from a scroll at that
// skill when `scroll`, on an actor or a member.
struct ScenarioSpellCastRequest
{
    size_t memberIndex = 0;
    uint32_t spellId = 0;
    uint32_t skill = 0;
    SkillMastery mastery = SkillMastery::None;
    std::optional<size_t> actorIndex;
    std::optional<size_t> targetMemberIndex;
    // A co-op session's players: who casts, and whose character targetMemberIndex is (the caster's when unset).
    PlayerId player = LocalPlayer;
    std::optional<PlayerId> targetPlayer;
    // A ground point (Meteor Shower, Starburst and the other spells cast at the ground).
    std::optional<std::array<float, 3>> targetPoint;
    // Telekinesis: the map's chest it is aimed at.
    std::optional<size_t> telekinesisChest;
    bool scroll = false;
    // Leaves the cast's recovery on the member (an Arcane Missiles volley's, Time Stop's) instead of clearing it.
    bool keepRecovery = false;
    // Keeps the member's spell cooldowns (SpellCooldowns.h) instead of clearing them before the cast.
    bool keepCooldown = false;
    // Casts as the player does (GameplayScreenRuntime::tryCastSpellRequest: the view's aim, the target selection,
    // the cast's sound and status line) instead of straight through the party's commands. Local player only.
    bool ui = false;
    // Cast as a quick spell: a missile spell takes target_point when no monster is given (the crosshair's ground).
    bool quickCast = false;
    // Town Portal's window (or a spell cast as Town Portal): the destination with this label on the window's pages,
    // as a click on its pin. A destination the window does not offer (absent, or its QBit not set) is refused.
    std::optional<std::string> townPortalLabel;
    // Lloyd's Beacon's window (or a spell cast as it): set (true) or recall (false) the beacon in this slot.
    std::optional<bool> beaconSet;
    uint8_t beaconSlot = 0;
};

struct ScenarioPartyAttackResult
{
    int attacks = 0;
    int hits = 0;
    int criticals = 0;
    // Attacks that swung or shot a weapon (an attack spell cast instead does not count).
    int weaponAttacks = 0;
    // Per landed hit: the damage the rules resolved for the blow, and the HP the actor lost.
    double averageDamage = 0;
    double averageAppliedDamage = 0;
    double averageRecoverySeconds = 0;
};

struct ScenarioDialogActionSnapshot
{
    size_t index = 0;
    std::string kind;
    uint32_t id = 0;
    uint32_t secondaryId = 0;
    bool enabled = true;
    bool textOnly = false;
    std::string label;
};

struct ScenarioDialogSnapshot
{
    bool active = false;
    bool houseDialog = false;
    // The Adventurer's Inn's roster or a character viewed from it is open (a character screen, not a dialogue).
    bool adventurersInn = false;
    uint32_t sourceId = 0;
    std::string title;
    std::string houseTitle;
    size_t lineCount = 0;
    uint64_t textHash = 0;
    // The lines joined with newlines.
    std::string text;
    std::vector<ScenarioDialogActionSnapshot> actions;
};

struct ScenarioInputPromptSnapshot
{
    bool active = false;
    uint16_t eventId = 0;
    uint8_t continueStep = 0;
    uint8_t correctStep = 0;
    uint32_t textId = 0;
    std::string text;
    size_t answerCount = 0;
};

struct ScenarioInputPromptAnswerResult
{
    ScenarioInputPromptSnapshot prompt = {};
    bool matched = false;
    size_t matchedIndex = 0;
    uint8_t selectedContinueStep = 0;
};

class ScenarioRuntimeDriver
{
public:
    ScenarioRuntimeDriver(
        const std::filesystem::path &basePath,
        const Engine::ApplicationConfig &config,
        Engine::AssetFileSystem &assetFileSystem);
    ~ScenarioRuntimeDriver();

    bool initialize(std::string &failure);
    // Keeps MAW's Beyond Madness death ledger in the scenario's save folder, not the game's.
    void setMadnessLedgerFile(const std::filesystem::path &file);
    void setPlaythroughStatisticsDirectory(const std::filesystem::path &directory);
    bool startNewGame(
        uint32_t continentId,
        const std::string &startMapFileName,
        std::string &failure,
        const PartySeed *pSeed = nullptr,
        const RulesetSelection &ruleset = {},
        bool loneHero = false);
    // The ruleset of the running session.
    const RulesetSelection &ruleset() const;
    // The running MAW game's rules, or nothing (Standard).
    const MawRules *mawRules() const;
    const CombatLog &combatLog() const;
    // Holds a key binding's action for `seconds` with the pointer in the view's middle. With `pointer`, the Classic
    // controls hold it (no mouse look) with the pointer resting at that point of the 640x480 view.
    bool holdGameplayAction(KeyboardAction action, float seconds, std::string &failure,
        const std::optional<std::array<float, 2>> &pointer = std::nullopt);
    // A left click at a point of the 640x480 view under the Classic controls: one frame with the button down, one
    // with it up, through the game's own input path (a fullscreen screen's buttons).
    bool clickPointer(float x, float y, std::string &failure);
    // Holds this gamepad state for `seconds`, through the game's own gamepad mapping (GamepadMapper) with the default
    // bindings: buttons held across steps stay held until a step lets go of them.
    bool holdGamepad(const GamepadState &state, float seconds, std::string &failure);
    bool selectPartyMember(size_t memberIndex, std::string &failure);
    bool loadMap(const std::string &mapFileName, std::string &failure);
    bool processPendingMapMove(std::string &failure);
    bool openMapTransitionPrompt(uint32_t sourceId, std::string &failure);
    bool speakNpc(uint32_t npcId, std::string &failure);
    // Saves under the name the Load screen shows.
    bool saveGameToPath(const std::filesystem::path &path, const std::string &saveName, std::string &failure);
    bool loadGameFromPath(const std::filesystem::path &path, std::string &failure, bool approveUpgrade = false);
    // One press of the quick load key (F10), loading `savePath` as the quicksave: the game's quicksave path is
    // relative, so the press runs with `workDirectory` (a scenario folder) as the working directory. `loaded` says
    // whether the press loaded; `status` is the status bar text afterwards.
    bool pressQuickLoad(
        const std::filesystem::path &savePath,
        const std::filesystem::path &workDirectory,
        bool &loaded,
        std::string &status,
        std::string &failure);
    bool setPose(const ScenarioPose &pose, std::string &failure);
    ScenarioPose currentPose() const;
    // Indoors: whether the sector the view is drawn from (the party's eye sector) is the one its eye stands in now.
    // None outdoors or where the eye is in no sector.
    std::optional<bool> partyEyeSectorCurrent() const;
    bool simulateMovementSegment(
        const ScenarioMovementCommand &command,
        ScenarioMovementResult &result,
        std::string &failure);
    bool walkTo(const ScenarioWalkRequest &request, ScenarioWalkResult &result, std::string &failure);
    // Kills the party's living enemies within `radius` of it across the ground and `height` above or below its feet
    // through the ordinary damage path (deaths, corpses and loot as in combat); `killed` counts them. Unset `height`:
    // indoors DefaultClearHostilesHeight (less than a storey, so monsters on the floors above and below live) unless
    // the radius is a map clear (MapClearHostilesRadius or more: every storey); outdoors the radius (no storeys).
    static constexpr float DefaultClearHostilesHeight = 384.0f;
    static constexpr float MapClearHostilesRadius = 5000.0f;
    bool killHostilesNear(float radius, std::optional<float> height, size_t &killed, std::string &failure);
    // How many of those enemies live (killHostilesNear's reach), harming none.
    bool countHostilesNear(float radius, std::optional<float> height, size_t &count, std::string &failure);
    // A temple's Heal for every member it can treat, each selected in turn as at the temple's counter (house
    // `houseId`, its prices; the active member is kept). `lines` gets one line per member treated or refused.
    bool healAtTemple(uint32_t houseId, size_t &healed, std::vector<std::string> &lines, std::string &failure);
    // Lets the world run until nobody in the party can act (at most waitSeconds; knockOut: every member falls at
    // once), then the game's defeat: the respawn at the world's death destination (its movie skipped); `destination`
    // is the map it woke on.
    // `movie`: the one the game would show first (<folder>/<name>), or empty.
    bool defeatParty(float waitSeconds, bool knockOut, std::string &destination, std::string &movie,
        std::string &failure);
    // Why a player could not save now (a dialogue, a chest, a cinematic or a map move in progress), empty when
    // they could.
    std::string saveBlockedReason();
    // Climbs a ladder of the map (its scene id) as a player does: walks to its foot (down: to its top exit), faces it
    // and holds the movement keys until the ladder's own rules let go of the party at the other end. Down needs a
    // ladder that can be taken from its top. `trail` gets what happened.
    bool climbLadder(const std::string &ladderId, bool down, float timeoutSeconds, std::vector<std::string> &trail,
        std::string &failure);
    // Picks up an item lying in the map as a player does: the nearest of this id within `reach` of the party's eye,
    // the camera turned at it, the use key pressed (the game's pick). `log` says what happened.
    bool pickUpWorldItem(uint32_t itemId, float reach, bool touchButton, std::string &log, std::string &failure);
    // A bank's amount box (house Deposit or Withdraw) is open.
    bool houseBankInputActive();
    // Types the amount into the bank's box and confirms it with Enter, through the bank's own input handling, as a
    // phone's on-screen keyboard sends them.
    bool answerHouseBankInput(const std::string &text, std::string &failure);
    // The item on the cursor (0: none).
    uint32_t heldCursorItemId();
    std::optional<InventoryItem> heldCursorItem();
    // The status line the hover shows for what is under the crosshair (empty: none), with the crosshair's reach.
    std::string centerHoverStatusText();
    // The open chest's Take All: false when no chest is open.
    bool takeAllFromOpenChest(std::string &failure);
    // The Immortal cheat for this run only: settings.ini is not written.
    bool setPartyImmortal(bool immortal, std::string &failure);
    // The Gameplay setting Party pouches for the games started from here on (scenarios start with it off).
    void setPartyPouches(bool enabled);
    // The Gameplay setting Quick item rings (scenarios start with it off).
    void setQuickItemRings(bool enabled);
    // Smart Click on, with the left mouse button bound to the action (Attack: the Modern scheme, Use: the Classic).
    void setSmartClickLeftAction(KeyboardAction action);
    bool waterStatus(ScenarioWaterStatus &status, std::string &failure);
    bool actorInspectState(
        size_t actorIndex,
        GameplayActorInspectState &inspectState,
        GameplayRuntimeActorState &runtimeState,
        bool &hasRuntimeState,
        std::string &failure) const;
    ScenarioInteractionResult pressKeyboardInteract(std::string &failure);
    ScenarioInteractionResult pressKeyboardInteractWithEventTargetActorOcclusion(
        uint32_t expectedTargetKind,
        size_t expectedTargetIndex,
        size_t expectedSecondaryIndex,
        uint16_t expectedTriggeredEventId,
        std::optional<uint16_t> expectedTrigger,
        bool &usedActorlessPick,
        std::string &failure);
    bool executeMapEvent(uint16_t eventId, std::string &failure);
    // A scenario's own Lua (lua_event) run as an event of the current map, after the map's event support.
    // worldCommon: the map's world's events/common scripts load before the source (its helpers, as map events have).
    bool runLuaEvent(const std::string &source, PlayerId player, bool worldCommon, std::string &failure);
    bool selectDialogAction(size_t actionIndex, std::string &failure);
    bool selectDialogActionById(uint32_t actionId, std::string &failure);
    bool answerPendingInputPrompt(
        const std::string &text,
        ScenarioInputPromptAnswerResult &result,
        std::string &failure);
    ScenarioInputPromptSnapshot activeInputPromptSnapshot() const;
    bool closeDialog(std::string &failure);
    ScenarioDialogSnapshot activeDialogSnapshot() const;
    // The quick item ring's member while it is open (the potion radial), else none.
    std::optional<size_t> quickItemRingMember() const;
    // The basebar popup open ("potions", "scrolls" or "none") and its member.
    std::pair<std::string, size_t> quickItemPopup() const;
    std::string activeDialogSummary() const;
    // presentDialogs: a dialogue that a world event queued during the step is presented at once, as the game's frame
    // presents it (off by default: older scenarios open queued dialogues themselves).
    // Two games in one process (a co-op host and a guest): the other game takes a frame with every frame this one
    // advances, and each takes its part of the session between them. Null: this game runs alone.
    void setPeer(ScenarioRuntimeDriver *pPeer);
    CoopSession &coopSession();
    // Joins the host game's co-op session with this game's character, over the transport that joins two games in one
    // process. The host starts hosting if it does not yet. False when either game has no map.
    bool joinCoopHost(ScenarioRuntimeDriver &host, std::string &failure);
    // Makes what this game sends to the other one late and lossy (Engine::NetFaults), now and after a join.
    void setCoopNetworkFaults(const Engine::NetFaults &faults);
    // One frame of this game while the other game's step advances time.
    void advancePeerFrame(float deltaSeconds);
    bool advanceRuntime(float seconds, std::string &failure, bool presentDialogs = false,
        bool followMapMove = false);
    bool advanceGameMinutes(float minutes, std::string &failure);
    // The days of a journey as the game's own travel passes them (applyTravelDaysSideEffects): the party rests on the
    // road, so they are not days without rest.
    bool travelDays(float days, std::string &failure);
    // The turn engine of the running game (turn_based_turns, assert turn_based).
    const TurnBasedCombatRuntime &turnBasedCombat() const;
    // assert quest_marker: the quest hand-in marker (game/gameplay/QuestHandInMarkers.h) the game shows now, read from
    // the session's marker cache that the drawing reads (review S5#10): a house's door marker (houseId) with its
    // hand-in records, or an NPC's (npcId): over its placed actors, and the records of the doors it hands in behind.
    // `onMapDoor`: whether the current map's cached door markers hold the house (the journal map draws only those).
    Mm9QuestMarkerState questMarker(uint32_t npcId, uint32_t houseId, bool &onMapDoor,
        std::vector<QuestMarkerHandIn> &handIns);
    // Plays `turns` turn-based turns from the live input path: the party presses Pass whenever it may (each ready
    // member passes, each movement phase ends) and the monsters take their turns. A turn counts when it reaches its
    // movement phase. False when that takes longer than maxSeconds of frames or turn-based mode ends. gameSpeed plays
    // each frame that many times faster, as fast mode and the turn-based speed settings do in the live game.
    bool playTurnBasedTurns(int turns, float maxSeconds, float gameSpeed, int &completed, std::string &failure);
    bool executeCombatLoot(
        const ScenarioCombatLootRequest &request,
        ScenarioCombatLootResult &result,
        std::string &failure);
    ScenarioInteractionResult activateActor(size_t actorIndex, std::string &failure);
    // A party melee hit on a living actor through the normal damage path (it turns on the party, alerts its kin);
    // shieldTier: what the hit is to an energy shield. byMonster: a physical blow from no one instead
    // (IGameplayWorldRuntime::applyUnattributedPhysicalDamage), as on a Summoner's pet the party never hurts.
    bool damageActor(
        size_t actorIndex, int amount, ShieldAttackTier shieldTier, std::string &failure, bool byMonster = false);
    bool partyAttack(
        const ScenarioPartyAttackRequest &request, ScenarioPartyAttackResult &result, std::string &failure);
    // Applies colon-separated ruleset option ids to the game in progress, as the pause menu's Rules tab does.
    bool setRulesetOptions(const std::string &optionIds, std::string &failure);
    // Hostile monsters of a table row summoned at a point (outdoor maps), as the console's actor spawn does; they
    // are appended after the map's actors. A boss affix (the ruleset's id) makes them bosses with it; a party ally is
    // summoned as a party spell's summon instead.
    // Where a co-op session's guest player stands; none for a player the session has not.
    std::optional<GameplayPlayerBody> guestPlayerBody(PlayerId player);
    bool spawnActor(int16_t monsterId, uint32_t count, float x, float y, float z, uint32_t group, uint8_t bossAffix,
        bool partyAlly, std::string &failure);
    // Sets up an AI arena (game/debug/AiArena.h), loading its map first when another one (or none) is loaded;
    // logPath: the trace log (empty: none).
    bool applyAiArena(const AiArena &arena, const std::filesystem::path &logPath, std::string &failure);
    // The arena's decision trace and its monsters' actor indices in arena order.
    const ActorAiTrace &aiTrace() const;
    const std::vector<size_t> &aiArenaActorIndices() const;
    // Actors on the active map (0 without one).
    size_t mapActorCount() const;
    // The actor fires its attack or spell at the party now, as an AI shot (a true_aim monster's shot homes).
    bool fireActorProjectileAtParty(size_t actorIndex, GameplayActorAttackAbility ability, int damage,
        std::string &failure);
    // The actor blinks now as its blink modifier would.
    bool blinkActor(size_t actorIndex, std::string &failure);
    // The actor starts its charge at the party now (its charge modifier's wind-up, then the dash).
    bool chargeActor(size_t actorIndex, std::string &failure);
    // The actor starts its frenzy now (its frenzy modifier's roar, then the frenzy).
    bool frenzyActor(size_t actorIndex, std::string &failure);
    // The actor starts its detonation's charge now (its detonate modifier's charge, then the blast).
    bool detonateActor(size_t actorIndex, std::string &failure);
    // The map's charges so far (empty without a map that runs them).
    std::optional<GameplayChargeCounts> chargeCounts() const;
    // The active map's projectiles (null without a map).
    const GameplayProjectileService *projectileService() const;
    ScenarioInteractionResult activateWorldItem(
        size_t worldItemIndex,
        std::optional<uint16_t> recordedObjectDescriptionId,
        std::optional<uint16_t> recordedSpriteId,
        std::string &failure);
    bool worldItemContainsItem(
        std::optional<size_t> worldItemIndex,
        uint32_t itemId,
        bool &containsItem,
        std::string &failure) const;
    bool activeChestContainsItem(
        std::optional<uint32_t> chestId,
        uint32_t itemId,
        bool &containsItem,
        std::string &failure) const;
    bool takeActiveChestItemById(
        std::optional<uint32_t> chestId,
        uint32_t itemId,
        GameplayChestItemState &item,
        std::string &failure);
    bool takeInventoryItemToCursor(size_t memberIndex, uint8_t gridX, uint8_t gridY, std::string &failure);
    bool placeHeldItemInInventory(std::string &failure);
    // The cursor item into the first member's packs it fits, the active member first (a player drops it on a portrait).
    bool placeHeldItemInAnyMemberInventory();
    // A carried item of this id onto the empty cursor, as a player lifts it: out of the open bag of the first member
    // that carries one, or out of the party's pouch it lies in. False when nobody carries one, the cursor holds
    // something or the game refuses the lift: `refusal` then has the status line of a pouch it only shows.
    bool liftCarriedItem(uint32_t itemId, std::string &refusal);
    // A click on a letter in a pouch this game only shows: whether it opened to read (then closed again). An item
    // that can be lifted, or is no letter, is false.
    bool readLookOnlyLetter(uint32_t itemId);
    // The open stock screen's slot as the player sees it: the item on it (0 for an empty slot) and the price a click
    // on it charges. False when no stock screen is open.
    bool shopSlot(size_t slot, uint32_t &itemId, int &price, std::string &failure);
    // A MAW game's banked levels by world (Jadame, Antagarich, Enroth, other); false outside MAW.
    bool setRulesetBanks(const std::array<double, 5> &levels, std::string &failure);
    // The MAW rules of the game, or null outside MAW.
    MawRules *mawRules();
    // Runs a debug console line as typed; output gets what the console printed. False when it reported an error.
    bool runConsoleLine(const std::string &line, std::string &output, std::string &failure);
    // A left press and release in the scenario's 640 x 480 gameplay viewport.
    void clickHud(float x, float y);
    // Escape pressed and let go over play: calls off a spell that waits for its target, or closes the open window.
    void pressEscape();
    // Clicks the pet order's button (GameplayPetHud: the compartment or the solo row) and runs the order it gives.
    bool clickPetOrder(size_t order, std::string &failure);
    // The launch directives debug.startup_console_file and debug.exit_pose_path, done as the game does them; output
    // is the console's report, or the exit pose file's text.
    bool runStartupConsoleFile(const std::filesystem::path &path, std::string &output, std::string &failure);
    bool writeExitPose(const std::filesystem::path &path, std::string &output, std::string &failure);
    // Puts the item into the member's pack, or with `equipSlot` onto the member (whatever was there goes to the pack).
    bool grantItem(
        size_t memberIndex,
        const InventoryItem &item,
        uint32_t count,
        std::optional<EquipmentSlot> equipSlot,
        std::string &failure);
    // Uses (drinks, reads) the first pack item of this id on the member through the inventory's use path, as a
    // right-click on the portrait does; `used` tells whether the game took it.
    bool useInventoryItem(size_t memberIndex, uint32_t itemId, bool &used, std::string &failure);
    // Wears the first pack item of this id that any member carries (the wearer's own bag first) on the member in the
    // slot, under the game's wearing rules; a refused item stays where it was. With `paperdoll` as the inventory
    // screen's drop on the slot does: the equip plan picks the slot and what it displaces, and a refusal is no failure
    // (`applied` false, `status` the status line's text).
    bool equipCarriedItem(size_t memberIndex, uint32_t itemId, EquipmentSlot slot, std::string &failure);
    bool equipCarriedItemByPaperdoll(size_t memberIndex, uint32_t itemId, EquipmentSlot slot, bool &applied,
        std::string &status, std::string &failure);
    // Fits the first pack item of this id any member carries into the member's implant socket (Party::fitImplant, as
    // the implants overlay does); a refused implant stays where it was and `result` says why.
    bool fitCarriedImplant(size_t memberIndex, uint32_t itemId, ImplantSocket socket, Party::ImplantFitResult &result,
        std::string &failure);
    // Right-clicks the target member's portrait with the carrier's first pack item of this id under the cursor,
    // through the live input path (on the inventory page when `inventoryOpen`). By default the press lands on the
    // portrait and a scroll's text must close with the release; with `releaseOverPortrait` (Modern controls) the
    // press lands on the screen centre, the release on the portrait, and a scroll's text must stay until a left
    // click, which must not drop the item. `used` tells whether the item was used or its text shown; a broken rule
    // is a failure.
    bool rightClickPortraitWithItem(
        size_t carrierIndex,
        size_t targetIndex,
        uint32_t itemId,
        bool inventoryOpen,
        bool releaseOverPortrait,
        bool &used,
        std::string &failure);
    // Issue #97: under the Classic scheme (the cursor free over play), binds `action` to the left button, stands the
    // party so that the actor is what a click on the member's portrait would pick in the world behind the basebar,
    // and clicks the portrait through the live input path, twice in a row when `doubleClick`. `dialogOpened` and
    // `inventoryOpened` tell what the clicks did; the scheme and bindings are restored afterwards.
    bool leftClickPortraitOverActor(
        size_t memberIndex,
        size_t actorIndex,
        KeyboardAction action,
        bool doubleClick,
        bool &dialogOpened,
        bool &inventoryOpened,
        std::string &failure);
    // Casts the spell through the party's spell system with full mana and no recovery left (the rules' auras, heals
    // and splashes, the world's projectiles); `status` is the cast's outcome.
    // `statusText`: the cast's own status line (a refusal's reason: "Spells do not work here").
    bool castSpell(
        const ScenarioSpellCastRequest &request,
        PartySpellCastStatus &status,
        std::string &statusText,
        std::string &failure);
    // The Knight Charge action at the actor (party_charge): the rules' status line, or nothing without a charge.
    bool partyCharge(std::optional<size_t> actorIndex, std::optional<std::string> &status, std::string &failure);
    // The Workbench's crafting with a material on the member's item (worn in `wornSlot`, else the first pack item of
    // the id); `all` is Apply All and `choice` the option picked (the Pearl's enchantment). `crafted` tells whether the
    // step was applied.
    bool craftItem(
        size_t memberIndex,
        uint32_t targetItemId,
        std::optional<EquipmentSlot> wornSlot,
        uint32_t materialItemId,
        bool all,
        size_t choice,
        bool &crafted,
        std::string &reason,
        std::string &failure);
    // The Workbench's gem merge of this tier, once or as often as the gems allow.
    bool combineGems(uint32_t gemItemId, bool all, bool &combined, std::string &failure);
    bool triggerIndoorPressurePlate(size_t faceIndex, std::string &failure);
    bool triggerIndoorEventTarget(size_t faceIndex, std::string &failure);
    bool activeCorpseContainsItem(
        std::optional<uint32_t> sourceIndex,
        uint32_t itemId,
        bool &containsItem,
        std::string &failure) const;

    bool hasActiveRuntime() const;
    const std::string &currentMapFileName() const;
    float gameMinutes() const;
    void setPartyState(const Party &party);
    void setEventRuntimeState(const EventRuntimeState &eventRuntimeState);
    void setGameMinutes(float gameMinutes);
    Party *party();
    const Party *party() const;
    // A player's party (GameSession::partyOfPlayer): the local one, or a guest's on the host's game.
    Party *partyOfPlayer(PlayerId player);
    EventRuntimeState *eventRuntimeState();
    const EventRuntimeState *eventRuntimeState() const;
    const IGameplayWorldRuntime *worldRuntime() const;
    IGameplayWorldRuntime *worldRuntime();
    // The baked lighting of the outdoor map the party is on, as the world runtime holds it now; null indoors.
    const OutdoorLightingData *outdoorLightingData();
    // The music track the map plays for the party where it stands: its world.yml music area's or the map's own.
    int musicTrack() const;
    // The file that track plays from (GameAudioSystem::musicTrackPath): a content mod's own or Music/<number>.mp3.
    std::string musicFile() const;
    // The track the audio system plays (0 for none or paused) once three seconds of its fades have run, and its file:
    // the music the player hears, not the map's choice (assert music_playing).
    int playingMusicTrack(std::string &file);
    // The loading pictures shown when the current map is entered (GameApplication::loadingPagesForMap, fullscreen).
    std::vector<std::string> loadingPictures();
    // How often the sound id has started playing in this run (GameAudioSystem::playedSoundCount), plus the world's
    // sounds of it still queued for the view, which plays them when it draws (a headless run never does).
    uint32_t playedSoundCount(uint32_t soundId);
    // The status lines shown since the last call (" | " between them), over steps, map moves and walks: the lines the
    // events asked for and not yet shown are shown first, as the game's next frame shows them.
    std::string takeStatusLines();

private:
    // The session's entry for the party's actions on the world: a scenario's attack, activation and item use go
    // through it as the game's do.
    PlayerCommands &playerCommands();
    bool loadSelectedMapRuntime(const std::string &mapFileName, std::string &failure);
    GameplayWorldPickRequest buildCenterPickRequest();
    ScenarioInteractionResult pickCenterInteractionTarget(bool ignoreActors, std::string &failure);
    bool activateInteractionResult(ScenarioInteractionResult &result, std::string &failure);
    void presentGrantedEventItems();
    // An indoor map's doors, floor events and clock for this frame, through IndoorRenderer::advanceWorldSimulation as
    // a drawn frame runs them (no clock in turn-based combat; moved doors carry their pick geometry).
    void advanceIndoorScene(float deltaSeconds);
    // One gameplay frame with this input, as simulateMovementSegment and walkTo run it.
    bool advanceMovementFrame(const GameplayInputFrame &input, float deltaSeconds, bool actorAi, std::string &failure);
    std::vector<ScenarioPose> planWalkRoute(const ScenarioPose &from, const ScenarioPose &to, size_t nodeLimit,
        std::string &status);

    // The gamepad step's pad: what it holds and resolved carries over from step to step.
    GamepadMapper m_gamepadMapper;
    GamepadNavigationTargets m_gamepadTargets;
    std::array<bool, KeyboardActionCount> m_gamepadActionHeld = {};
    bool m_gamepadLeftClickHeld = false;
    bool m_gamepadRightClickHeld = false;

    std::filesystem::path m_basePath;
    Engine::ApplicationConfig m_config;
    Engine::AssetFileSystem *m_pAssetFileSystem = nullptr;
    // Every status bar line the game showed (GameplayUiController::setStatusBarEventLog), and how many
    // takeStatusLines() has returned. Declared before the application, which writes into it, so it outlives it.
    std::vector<std::string> m_statusLines;
    size_t m_statusLinesTaken = 0;
    GameApplication m_application;
    ScenarioRuntimeDriver *m_pPeer = nullptr;
    // The host's end of the in-process transport its co-op session owns, for the guests that join later.
    Engine::LoopbackTransport *m_pCoopHostTransport = nullptr;
    // This game's end while it is the guest of the other one. The session owns it: it is only named here while the
    // session is joining or joined.
    Engine::LoopbackTransport *m_pCoopGuestTransport = nullptr;
    Engine::NetFaults m_coopNetworkFaults;
    // This game's end of the in-process line while its session uses one, else null.
    Engine::LoopbackTransport *coopLoopbackEnd();
    bool m_initialized = false;
};
}
