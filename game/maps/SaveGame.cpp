#include "game/maps/SaveGame.h"
#include "game/SpriteObjectDefs.h"
#include "engine/update/Sha256.h"

#include "game/events/EventRuntime.h"
#include "game/events/EvtEnums.h"
#include "game/gameplay/MercenaryRecruitmentRuntime.h"
#include "game/maps/SaveSections.h"
#include "game/maps/UndefinedMapItems.h"
#include "game/party/PlaythroughStatistics.h"
#include "game/party/SpellIds.h"
#include "game/tables/HouseTable.h"
#include "game/tables/ItemTable.h"

#include <algorithm>
#include <array>
#include <bitset>
#include <cctype>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <iostream>
#include <limits>
#include <set>
#include <span>
#include <type_traits>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint32_t SaveVersion = 245;
// What a save needs to go on with other content mods (docs/plans/MOD_ADD_REMOVE_SAVES.md): the facts of each mod, the
// maps' identities without them and their timers' owners, all behind the mods' record, and what is kept of removed
// mods.
constexpr uint32_t SaveVersionModSetChanges = 245;
// Light, Dark, Physical and Magic (Energy) in every resistance and immunity set of a character; older saves lack them
// and load them as none (GH-243).
constexpr uint32_t SaveVersionHigherResistances = 244;
// The quest bits once set and clear now, with the topic event that cleared each (CampaignState::clearedQuestBits), and
// the party's bookmarks and notes on its quests (Party::questMarks). Older saves have neither: their finished quests
// are told by their traces (CampaignState::questHistoryUntracked).
constexpr uint32_t SaveVersionQuestHistory = 240;
// The players' shared pouch of a co-op world (CampaignState::sharedPouch), at the end of the party's record.
constexpr uint32_t SaveVersionSharedPouch = 241;
// The loot filter's "keep gear that raises a skill" (RulesetLootFilter::keepSkillBonuses), at the end of the ruleset's
// record; off in older saves.
constexpr uint32_t SaveVersionLootFilterSkillBonus = 243;
constexpr uint32_t SaveVersionProjectileAttribution = 239;
constexpr uint32_t SaveVersionModState = 238;
constexpr uint32_t SaveVersionAttackSpell = 19;
constexpr uint32_t SaveVersionIndoorCorpseViews = 21;
constexpr uint32_t SaveVersionIndoorChestViews = 22;
constexpr uint32_t SaveVersionIndoorActorSpellEffects = 23;
constexpr uint32_t SaveVersionIndoorActorAiStates = 24;
constexpr uint32_t SaveVersionWandCharges = 25;
constexpr uint32_t SaveVersionLloydBeaconPreview = 26;
constexpr uint32_t SaveVersionActorCarriedItem = 27;
constexpr uint32_t SaveVersionDungeonTransitionDialogue = 28;
constexpr uint32_t SaveVersionIndoorSaveLoadParity = 29;
constexpr uint32_t SaveVersionCombatEffectState = 30;
constexpr uint32_t SaveVersionGlobalNpcState = 31;
constexpr uint32_t SaveVersionInputPromptAnswers = 32;
constexpr uint32_t SaveVersionDialogueParticipantPicture = 33;
constexpr uint32_t SaveVersionOutdoorJournalRevealMask = 34;
constexpr uint32_t SaveVersionRuntimeMapNotes = 35;
constexpr uint32_t SaveVersionScopedHistory = 36;
constexpr uint32_t SaveVersionMapLuaRuntimeOverlays = 37;
constexpr uint32_t SaveVersionHiredNpcFollowers = 38;
constexpr uint32_t SaveVersionGeneratedNpcOverrides = 39;
constexpr uint32_t SaveVersionDialogueActorSource = 40;
constexpr uint32_t SaveVersionPartyHiredNpcFollowers = 41;
constexpr uint32_t SaveVersionRuntimeMapNoteMapFile = 42;
constexpr uint32_t SaveVersionPartyEverOwnedItems = 43;
constexpr uint32_t SaveVersionNamedLuaVars = 44;
constexpr uint32_t SaveVersionActorExtraItemOverrides = 45;
constexpr uint32_t SaveVersionInputPromptAnswerSteps = 46;
constexpr uint32_t SaveVersionPersistentLuaRuntimeState = 47;
constexpr uint32_t SaveVersionOutdoorModelMechanisms = 48;
constexpr uint32_t SaveVersionOutdoorActorBolsterCache = 49;
constexpr uint32_t SaveVersionGeneratedMercenaryRecruits = 50;
constexpr uint32_t SaveVersionSessionNamedGlobalVars = 51;
constexpr uint32_t SaveVersionGeneratedMercenaryNpcPicture = 52;
constexpr uint32_t SaveVersionPartyContinentReputations = 53;
constexpr uint32_t SaveVersionPartyFineGold = 54;
constexpr uint32_t SaveVersionOutdoorLocationInfo = 55;
constexpr uint32_t SaveVersionFullProjectileState = 56;
constexpr uint32_t SaveVersionCharacterConditionStartTimes = 57;
constexpr uint32_t SaveVersionHiredNpcFollowerAbilityUseDay = 58;
constexpr uint32_t SaveVersionMonsterBolsterRewards = 59;
constexpr uint32_t SaveVersionMonsterBolsterDamageDice = 60;
constexpr uint32_t SaveVersionPendingSoundNames = 61;
constexpr uint32_t SaveVersionOutdoorRuntimeSaveParity = 62;
constexpr uint32_t SaveVersionProjectileVisualMode = 63;
constexpr uint32_t SaveVersionIndoorFireSpikeTraps = 64;
constexpr uint32_t SaveVersionHeldCursorItem = 65;
constexpr uint32_t SaveVersionActorDiagnosticSource = 66;
constexpr uint32_t SaveVersionLegacyEvtTimers = 67;
constexpr uint32_t SaveVersionHiredNpcFollowerIdentity = 68;
constexpr uint32_t SaveVersionOutdoorFaceAttributes = 69;
constexpr uint32_t SaveVersionOutdoorMechanismRotationDirection = 70;
constexpr uint32_t SaveVersionMm9DialogueActors = 71;
constexpr uint32_t SaveVersionRequiredContentPackages = 72;
constexpr uint32_t SaveVersionItemWeeklyEffects = 73;
constexpr uint32_t SaveVersionMm9ActorReactions = 74;
constexpr uint32_t SaveVersionActorProceduralDeathLoot = 75;
constexpr uint32_t SaveVersionMm9ItemSourceState = 76;
constexpr uint32_t SaveVersionMm9SemanticWorldItems = 77;
constexpr uint32_t SaveVersionMm9IndoorSemanticWorldItems = 78;
constexpr uint32_t SaveVersionTimedPrimaryStatBonuses = 79;
constexpr uint32_t SaveVersionSuspendedMm9RudeVendor = 80;
constexpr uint32_t SaveVersionVendorStockGeneration = 80;
constexpr uint32_t SaveVersionOutdoorDestructibles = 81;
constexpr uint32_t SaveVersionMm9Barrels = 82;
constexpr uint32_t SaveVersionTemporaryEventBonuses = 83;
constexpr uint32_t SaveVersionConsumedCorpseMarkers = 83;
constexpr uint32_t SaveVersionIndoorCamera = 84;
// Weather comes from the game-time weather model; the outdoor rain-intensity override is no longer saved.
constexpr uint32_t SaveVersionWeatherModel = 85;
constexpr uint32_t SaveVersionActorBehaviors = 86;
constexpr uint32_t SaveVersionActorBehaviorWardVisuals = 87;
constexpr uint32_t SaveVersionPartyExplosiveMixes = 88;
// Autonotes and history entries moved from each map's event state to the party.
constexpr uint32_t SaveVersionPartyAutonotes = 89;
constexpr uint32_t SaveVersionPartyHistory = 89;
constexpr uint32_t SaveVersionPartyJournalMapNotes = 89;
constexpr uint32_t SaveVersionBoundaryTravelDialogue = 89;
constexpr uint32_t SaveVersionPartyDaysWithoutRest = 90;
constexpr uint32_t SaveVersionActorRevealedLoot = 91;
constexpr uint32_t SaveVersionHardenedItems = 92;
constexpr uint32_t SaveVersionPotionCharacterBuffs = 93;
constexpr uint32_t SaveVersionMapMoveStartPoint = 94;
// Each character keeps a tech point pool for the technology skills (older saves load it as 0).
constexpr uint32_t SaveVersionCharacterTechPoints = 95;
// The ruleset id and options of the game (older saves load as the Standard ruleset).
constexpr uint32_t SaveVersionRuleset = 96;
// Items carry the fields a ruleset uses (ItemRulesetFields), and the game a root seed for its random streams.
constexpr uint32_t SaveVersionItemRulesetFields = 97;
constexpr uint32_t SaveVersionRandomRootSeed = 97;
// Actors carry what a ruleset resolved for them (ActorRulesetFacts), indoor actor HP is 32-bit, and MAW games keep
// their level banks (MawGameState).
constexpr uint32_t SaveVersionActorRulesetFacts = 98;
// MAW games keep their loot bad-luck counters (MawGameState).
constexpr uint32_t SaveVersionMawLootState = 99;
// Characters carry the state a ruleset keeps for them (CharacterRulesetState), and MAW games the auras they hold.
constexpr uint32_t SaveVersionCharacterRulesetState = 100;
constexpr uint32_t SaveVersionMawAuras = 100;
// The ruleset state of characters also keeps MAW's class spell switches and Elementalist progress.
constexpr uint32_t SaveVersionMawClassState = 101;
// Items count their crafts and keep a crafting material's state.
constexpr uint32_t SaveVersionItemCraftState = 102;
constexpr uint32_t SaveVersionMawCraftingPity = 103;
constexpr uint32_t SaveVersionElementalRotation = 104;
constexpr uint32_t SaveVersionRisenActors = 105;
// Items carry a dimension map's fields, and MAW games their dimension runs, the Dimensional Maps quest and the map drop
// counter.
constexpr uint32_t SaveVersionDimensionMaps = 106;
// Bosses keep the draw that places their level inside its band, and actors their Spear stacks.
constexpr uint32_t SaveVersionBossLevelDraw = 107;
// Characters keep MAW's poison timer and Divine Protection cooldown, MAW games the unique items they sold.
constexpr uint32_t SaveVersionMawCharacterTimers = 107;
// Actor ruleset facts mark the map's unique monsters.
constexpr uint32_t SaveVersionUniqueMonsters = 108;
// MAW games keep where their scroll, pedestal and temple auras came from.
constexpr uint32_t SaveVersionMawFixedAuras = 109;
constexpr uint32_t SaveVersionMawMultibag = 110;
// Characters keep the masteries a switch to horizontal progression, and a lone character's utility skills, took.
constexpr uint32_t SaveVersionProgressionMasteries = 111;
// Saves 112 to 179 hold MAW's retired alchemist, the member who took the party's alchemy items when it sorted; it is
// read and dropped (the Workbench reaches every member's bags).
constexpr uint32_t SaveVersionMawAlchemist = 112;
constexpr uint32_t SaveVersionMawAlchemistRetired = 180;
// MAW's challenge modes (docs/maw/PHASE9_SCOPE.md): the food Road to Insanity holds back, Beyond Madness's boss pity,
// the special attacks the Doom modes gave monsters.
constexpr uint32_t SaveVersionMawChallengeModes = 113;
// MAW games keep the maps cleared since their last refill (older saves take every completed map).
constexpr uint32_t SaveVersionMawClearedMaps = 114;
// A character's experience takes 64 bits: MAW levels need more than 4 billion (audit ROB-2-1).
constexpr uint32_t SaveVersionWideExperience = 115;
// Items on the floor indoors keep the whole item beside the MM record (audit ITM-1).
constexpr uint32_t SaveVersionIndoorHeldItems = 116;
// Indoor actors remember whether they came after the map's first fill (audit MON-11).
constexpr uint32_t SaveVersionActorSpawnedAfterFill = 117;
// MAW items keep their drop's ancient tier apart from their rarity (audit ALC-8).
constexpr uint32_t SaveVersionItemAncientTier = 118;
// A Regenerating boss keeps the party's hits on it with the actor (audit FCOR-2-6).
constexpr uint32_t SaveVersionRegeneratingHits = 119;
// Summoned actors keep the party member who summoned them: Summon Wisp's limit is per caster (MM8).
constexpr uint32_t SaveVersionActorSummoner = 120;
// MMMerge's four extra quick spells per character (ExtraQuickSpells.lua).
constexpr uint32_t SaveVersionExtraQuickSpells = 122;
// Each character's crafting and alchemy bags (MAW's crafting bag, zzzMaw_CraftingBag.lua; our alchemy bag).
constexpr uint32_t SaveVersionMawBagTags = 123;
// MAW games keep the maps the party left, the dimension runs cleared and the bounties claimed (the Progress tab).
constexpr uint32_t SaveVersionMawMapVisits = 124;
// Each character's six quick item slots (the potion radial).
constexpr uint32_t SaveVersionQuickItemSlots = 125;
// MAW's loot filter presets: the preset, the kinds without rarity turned into gold, and whether filtered drops stay where
// they fell (a flag on such an item); before, one rarity, migrated to the nearest preset.
constexpr uint32_t SaveVersionLootFilterPresets = 126;
// MAW games keep the barrels and cauldrons that raised a stat, which stay empty through refills.
constexpr uint32_t SaveVersionMawUsedStatDecorations = 127;
// MAW games keep Beyond Madness's death count in the save as well as in the death ledger.
constexpr uint32_t SaveVersionMawMadnessDeaths = 128;
// The decoration states (decorVars) are numbered with MMerge's campfire list; older map states keep a marker until the
// map renumbers them (EventRuntimeState::legacyCampFireDecorVars).
constexpr uint32_t SaveVersionMMergeCampfireDecorVars = 129;
// Each character remembers the spellbook page it last had open, as in MM8.
constexpr uint32_t SaveVersionSpellbookSchool = 130;
// A guild of several schools keeps a spellbook shelf for each (HouseServiceRuntime::spellbookShelfSchools); older saves
// kept one shelf of mixed schools.
constexpr uint32_t SaveVersionGuildSchoolShelves = 131;
// An outdoor monster the party hit beyond the full-AI range stays awake (OutdoorWorldRuntime provokedByParty).
constexpr uint32_t SaveVersionOutdoorProvokedActors = 132;
// ...and may shoot back from the distance of the hit (provokedAttackReach, dropped in version 169).
constexpr uint32_t SaveVersionOutdoorProvokedAttackReach = 133;
// A character's implant sockets (Character::implants, Hesper).
constexpr uint32_t SaveVersionCharacterImplants = 134;
constexpr uint32_t SaveVersionStoppedTimers = 135;
constexpr uint32_t SaveVersionActorKeepsHeight = 135;
constexpr uint32_t SaveVersionBehaviorSpeed = 135;
constexpr uint32_t SaveVersionProjectileHoming = 135;
constexpr uint32_t SaveVersionActorDormant = 135;
constexpr uint32_t SaveVersionActorPatrol = 136;
constexpr uint32_t SaveVersionWorkshopMods = 136;
// A homing missile's lock is a rate in radians a second; before, a cone tested every 1/60 s step.
constexpr uint32_t SaveVersionHomingLockRate = 137;
// A monster remembers that the party made it hostile, so a hit on it still alerts its friendly faction
// (angeredByParty indoors and outdoors).
constexpr uint32_t SaveVersionActorAngeredByParty = 138;
// Blood splats are saved without their triangles, which the map bakes again when it loads; they were most of a save's
// size before.
constexpr uint32_t SaveVersionBloodSplatsWithoutGeometry = 139;
// The Load and Save screens' summary (GameSaveSummary) leads the save behind its size; a save list reads only that.
constexpr uint32_t SaveVersionSummaryFirst = 140;
// History pages are numbered as in the history tables; MMerge events recorded them two pages late before
// (LegacyLuaExport read MM8's History variables with MM7's numbering).
constexpr uint32_t SaveVersionHistoryNumbering = 141;
// Outdoor actors keep MM's Nearby attribute (MapActorState::nearby) for Wizard Eye.
constexpr uint32_t SaveVersionOutdoorNearby = 142;
// The party keeps the stories it finished, with their time and score (completion certificates); older saves migrate
// to untimed records of the stories they already finished.
constexpr uint32_t SaveVersionWorldCompletions = 143;
// Liches no longer carry the Light and Dark immunity they took by mistake (Mind and Body, by race, are derived).
constexpr uint32_t SaveVersionLichImmunities = 144;
// MM6's small barrels are MMerge's stat barrels, not casks; older map states keep a marker until the map refills them
// (EventRuntimeState::legacySmallBarrelDecorVars).
constexpr uint32_t SaveVersionSmallStatBarrels = 144;
// Journal map notes say whether they are the player's own (JournalMapNote::personal).
constexpr uint32_t SaveVersionPersonalMapNotes = 145;
// The party keeps the MM9 talk rows it has chosen (Party::Snapshot::chosenMm9RudeRows), the conversation bar's
// visited marks; older saves start with none.
constexpr uint32_t SaveVersionChosenMm9RudeRows = 146;
// Placed actors keep their MM9 placement's AI settings (MapDeltaActor::mm9Ai); older saves have none (MM9's defaults).
constexpr uint32_t SaveVersionActorMm9AiPlacement = 147;
// An MM9 placement's hiding places (Mm9AiPlacementRecord::hidingPlaces); older saves have none.
constexpr uint32_t SaveVersionActorMm9HidingPlaces = 148;
// An MM9 placement's own script profile (Mm9AiPlacement::profile: its ScriptName's loop over its row's); an older
// save's placements are marked fromScene and take it from the map's scene when the map is next entered
// (refreshSavedLegacyMm9PlacementProfiles).
constexpr uint32_t SaveVersionActorMm9PlacementProfile = 149;
// Outdoor runtime spawns keep their MM9 placement (OutdoorWorldRuntime::MapActorState::mm9Ai); older saves have none
// (MM9's defaults).
constexpr uint32_t SaveVersionOutdoorSpawnMm9AiPlacement = 150;
// A Cryptic boss keeps its hidden affix (ActorRulesetFacts::crypticAffix); older saves have no Cryptic bosses.
constexpr uint32_t SaveVersionCrypticBossAffix = 151;
// The ruleset's Trainer hints preference (RulesetPreferences::trainerHints); older saves have it off.
constexpr uint32_t SaveVersionTrainerHints = 152;
// The continents whose Ledger of Teachers the party bought (Party::Snapshot::teacherLedgers); older saves have none.
constexpr uint32_t SaveVersionTeacherLedgers = 153;
// The ruleset's Bow preference (RulesetPreferences::bowDisabled, MAW's disableBow); older saves have the bow on.
constexpr uint32_t SaveVersionBowDisabled = 154;
// The party keeps the outdoor map it was last on (Party::Snapshot::lastOutdoorMapFileName); older saves have none.
constexpr uint32_t SaveVersionLastOutdoorMap = 155;
// A character's crafting and alchemy bag tags take 32 bits, for a solo character's 25 bags (OY-344); before, 8.
constexpr uint32_t SaveVersionWideBagTags = 156;
// The party keeps its MM9 hirelings (Party::Snapshot::mm9Hirelings); older saves have none.
constexpr uint32_t SaveVersionMm9Hirelings = 157;
// The members' MM9 formation cells (Party::Snapshot::memberFormationCells); older saves take the default formation.
// Hirelings saved before it had primary stats of 0 and get Party::Mm9HirelingPrimaryStat.
constexpr uint32_t SaveVersionMm9Formation = 158;
// The members' timed conditions (Character::conditionExpireGameMinutes, MM9 monster spells), and an MM9 placement's
// path stops (Mm9AiPlacementRecord::pathStops: the markers' facing, wait and clip), and a placed actor's draw scale
// (MapDeltaActor::drawScale, OutdoorWorldRuntime::MapActorState::drawScale); older saves have none of them.
constexpr uint32_t SaveVersionConditionExpiry = 159;
constexpr uint32_t SaveVersionMm9PathStops = 159;
constexpr uint32_t SaveVersionActorDrawScale = 159;
// An outdoor runtime spawn's patrol (OutdoorWorldRuntime::MapActorState::patrolPoints, evt.SummonMonstersById
// patrol); older saves have none.
constexpr uint32_t SaveVersionOutdoorSpawnPatrol = 160;
// A spinning mover's angle, speed and switch (RuntimeMechanismState::spin*, scene `mover.spin`); older saves have none.
constexpr uint32_t SaveVersionMoverSpin = 161;
// Each saved map state records the layout of the map it was saved on (mapLayoutIdentity, game/maps/MapLayoutIdentity.h);
// entering a map whose layout differs resets its state. Older states have none (0): judgeSavedMapState decides.
constexpr uint32_t SaveVersionMapLayoutIdentity = 162;
// The playthrough id, its statistics timeline and each member's statistics identity (PLAYTHROUGH_STATISTICS_PLAN.md).
constexpr uint32_t SaveVersionPlaythroughStatistics = 163;
// A placed actor's posed flag (MapDeltaActor::posed: MM9's posed props, never moved); older saves have none.
constexpr uint32_t SaveVersionActorPosed = 164;
// The scene's placed world items the party took (MapDeltaData::takenWorldItems); older saves have none.
constexpr uint32_t SaveVersionTakenWorldItems = 165;
// The indoor party's swim memory (whether it has been under water, a surface jump in flight); older saves guess it.
constexpr uint32_t SaveVersionPartySwimMemory = 166;
// Each character's battle orders (game/party/BattleOrders.h) replace the single attack spell, which older saves turn
// into one order (setAttackSpell).
constexpr uint32_t SaveVersionBattleOrders = 167;
// The party buff of MM9's Fleet Foot (PartyBuffId::FleetFoot, the last); older saves have one party buff fewer.
constexpr uint32_t SaveVersionFleetFootBuff = 168;
// Outdoor monsters no longer keep the reach of a far hit (provokedAttackReach, versions 133-168): the party hits no
// farther than monsters shoot (GameplayActorService::partyHitReach).
constexpr uint32_t SaveVersionNoProvokedAttackReach = 169;
// An indoor map's Armageddon in progress (IndoorWorldRuntime::Snapshot::armageddon: a BLV open to the sky); older saves
// have none.
constexpr uint32_t SaveVersionIndoorArmageddon = 170;
// A sprite object's key (MapDeltaSpriteObject::objectKey); older saves have none and the indoor runtime assigns them.
constexpr uint32_t SaveVersionSpriteObjectKeys = 171;
// Saves 172 to 177 hold the retired per-game "Loot from other worlds" choice after the ruleset options; it is read and
// dropped (the Gameplay setting GameSettings::mm9LootInOlderWorlds replaced it, docs/LOOT_POOL.md).
constexpr uint32_t SaveVersionOtherWorldsLoot = 172;
constexpr uint32_t SaveVersionOtherWorldsLootRetired = 178;
// An MM9 placement's idle clip (Mm9AiPlacement::idleClip, scene mm9_ai.idle_clip); an older save's placements are
// marked fromScene and take it, with the profile, from the map's scene when the map is next entered.
constexpr uint32_t SaveVersionMm9IdleClip = 173;
// A placed actor's held items (MapDeltaActor::heldItems, OutdoorWorldRuntime::MapActorState::heldItems) and an MM9
// placement's routines (Mm9AiPlacementRecord::routines); an older save's placements are marked fromScene and take
// their routines from the map's scene when the map is next entered.
constexpr uint32_t SaveVersionActorHeldItems = 174;
constexpr uint32_t SaveVersionMm9Routines = 174;
// The save's playthrough id and the real time played up to it are in the summary (GameSaveSummary::playthrough), for
// the save lists; older saves keep the id behind the game state and the time inside the sealed timeline.
constexpr uint32_t SaveVersionSummaryPlaythrough = 175;
// Each battle order's place and renew time, and each character's upkeep list (game/party/BattleOrders.h).
constexpr uint32_t SaveVersionUpkeepOrders = 176;
// The augmented solo run (RulesetOptions::soloRun) and each character's action bar (Character::actionBar); older saves
// are party games with empty bars.
constexpr uint32_t SaveVersionSoloRun = 181;
// The talents a MAW solo run's character learned (Character::talentRanks); older saves have none.
constexpr uint32_t SaveVersionSoloTalents = 182;
// A battle order's HP condition can read the member's own HP (BattleOrder::ownHealth); older orders read the allies'.
constexpr uint32_t SaveVersionOwnHealthOrders = 183;
// An outdoor actor's Aggressor bit (OutdoorWorldRuntime::MapActorState::aggressor), set by a party hit and its faction's
// alert; older saves load it as false.
constexpr uint32_t SaveVersionOutdoorAggressor = 184;
// An indoor actor's first-fill position (MapDeltaActor::fillPosition, fillSectorId), where MAW's Nightmare revival
// raises it; older saves have none and their slain rise where they fell until the map refills.
constexpr uint32_t SaveVersionActorFillPosition = 185;
// A Custom loot filter's rules (RulesetLootFilter::rules, otherwise); older saves have none.
constexpr uint32_t SaveVersionLootFilterRules = 186;
// A solo run character's talent state (Character::talentState: cooldowns, Onslaught's stacks and the timed effects);
// older saves load every cooldown ready and every effect off.
constexpr uint32_t SaveVersionSoloTalentState = 187;
// A MAW solo run's scroll auras end after a game day (MawGameState::fixedAuraEndMinutes); older saves have none, so
// their scroll auras keep ending with the map.
constexpr uint32_t SaveVersionMawScrollAuraEnds = 188;
// A battle order may name a solo talent (BattleOrder::talentId), and Power Shot replaced Pinning Shot: an older save's
// Pinning Shot ranks and cooldown become Power Shot's (migratePinningShot).
constexpr uint32_t SaveVersionTalentOrders = 189;
// Talent ranks are two bytes (Character::talentRanks: Conditioning has no last rank), and Conditioning replaced Weapon
// Training, Marksman and Attunement: an older save's ranks in those are dropped and their points come back
// (migrateRemovedTalents).
constexpr uint32_t SaveVersionWideTalentRanks = 190;
// An upkeep order may be a potion (BattleOrder::potionItemId, bottleRule, stockDrinks, brewPower); older saves have
// spells only.
constexpr uint32_t SaveVersionPotionUpkeep = 191;
// The solo archetypes (docs/solo_action/ARCHETYPES_BUILD.md): one talent path a character (migrateTalentPaths),
// Shield Wall and Resolve gone, the Arms path's rage in the talent state (where Shield Wall's seconds were), Expose
// Weakness on a monster's ruleset facts, a monster missile's firing distance (Vanguard) and the monsters' "cannot shoot or cast"
// and "movement slowed" timers.
constexpr uint32_t SaveVersionSoloArchetypes = 197;
// The number of players a map's monsters are sized for, in each map's state (co-op: more players, more monster
// health); 1 in every older save.
constexpr uint32_t SaveVersionMonsterHealthPlayers = 198;
// The items an event gave that wait for room, the party's (Party::waitingGivenItems); before, they waited in the map's
// event state and a save lost them. Older saves have none.
constexpr uint32_t SaveVersionWaitingGivenItems = 199;
// MAW's fifth level bank, the World of Xeen's (MawGameState::continentLevels[4]); older saves bank four, Xeen's at 0.
constexpr uint32_t SaveVersionMawXeenBank = 200;
// A Regenerating boss counts the damage it took (hundredths of a percent of its health) instead of the hits; an older
// save's hits count 1 % each, which weakens it as much as before.
constexpr uint32_t SaveVersionRegeneratingDamage = 201;
// The party's loot pouch (ItemPouch::Loot, the leather pouch tab), after the items that wait for room; older saves have
// none.
constexpr uint32_t SaveVersionLootPouch = 202;
// The original facing of an outdoor runtime spawn, retained independently of its combat heading.
constexpr uint32_t SaveVersionOutdoorSpawnYaw = 203;
// Hesper's Implants (docs/hesper/IMPLANTS_SPEC.md 2): six implant sockets by ImplantSocket; versions 134-203 saved
// four positional sockets, which are read and dropped (their ids now name other Hesper items). And the party buff
// LavaWalk (after FleetFoot); older saves have one party buff fewer.
constexpr uint32_t SaveVersionImplantSockets = 204;
// Evolving implants (DECISIONS H-83): an item's implant kill count, and sockets that hold whole items (version 204 held
// item ids, which load as items with no kills).
constexpr uint32_t SaveVersionImplantEvolution = 205;
// MAW's daily and per-game limits (MAW 88a9d7b4 sync): each member's next Divine Intervention
// (CharacterRulesetState::divineInterventionReadyGameMinutes) and the gold the ordinary Arena bouts have paid
// (MawGameState::arenaGoldPaid); older saves have neither.
constexpr uint32_t SaveVersionMawDailyLimits = 206;
// MAW 37601b87 sync, wave 2: an item's failed repairs and identifies (ItemRulesetFields::failedRepairs,
// failedIdentifies; Austerity's repair and identify rolls), after its loot filter flag; older saves have none. An older
// save's Endless Potion moves to the alchemy pouch when loaded (SaveVersionMawEndlessPotionInAlchemyPouch).
constexpr uint32_t SaveVersionMawRepairIdentify = 208;
// MAW 37601b87 sync, wave 3: whether Austerity's auto-mastery holds back a character's Spellstrike divisor masteries
// (CharacterRulesetState::holdDivisorMasteries), at the state's end; older saves hold none back.
constexpr uint32_t SaveVersionMawHoldBackMasteries = 208;
// An event box's title and picture (EventRuntimeState::PendingDialogueContext::headingTitle, headingPicture; Kore S-4).
// 209, not 207: release 3.11 shipped version 208 saves without these two fields.
constexpr uint32_t SaveVersionEventBoxHeading = 209;
// Arcane Magic's monster debuffs (GameplayActorArcaneState: Silence, Mark, Spell Reaver, Cage, the Power Draw flag;
// ARCANE_IMPLEMENTATION.md phase 2), after an actor's other spell effects (indoor) or at the end of its record
// (outdoor); older saves have none.
constexpr uint32_t SaveVersionArcaneActorState = 210;
// Arcane phase 2B: a monster's Warding Rune root and Time Stop freeze (GameplayActorArcaneState), a map's Time Stop
// (TimeStopState, after its Armageddon) and a character's daily spell casts (Armageddon's, Time Stop's and their day).
constexpr uint32_t SaveVersionArcaneTimeStop = 211;
// A character's spell cooldowns (game/party/SpellCooldowns.h: Arcane Cage's), after its daily spell casts; older
// saves have none, so their characters start with every spell ready.
constexpr uint32_t SaveVersionSpellCooldowns = 212;
// A map's Time Stop runs in real time only (it ends turn-based combat): its record drops the turn-based flag that
// 211 and 212 wrote.
constexpr uint32_t SaveVersionTimeStopRealTimeOnly = 213;
// An indoor map state records its revealed automap lines by their end points and how many of its actors the map placed,
// which a reset hands to the rebuilt map (docs/SAVED_MAP_STATE_IDENTITY.md).
constexpr uint32_t SaveVersionIndoorResetCarry = 214;
// Saves 215 to 217 end the ruleset selection with the layers the game chose (the Summoner class first); it is read and
// dropped (SaveVersionLayersRetired).
constexpr uint32_t SaveVersionLayers = 215;
// The party keeps the Summoners' pets (Party::Snapshot::summonedPets), and an actor says which pet's body it is
// (petKind, petOwnerPlayer); older saves have neither.
constexpr uint32_t SaveVersionSummonerPets = 216;
// The Summoning spells (summoner phase 3): a pet's role, time left, ward and Empower (SummonedPet), a character's Spirit
// Link and last pet kind, and a monster's Bulwark taunt (GameplayActorArcaneState); older saves have none.
constexpr uint32_t SaveVersionSummoningSpells = 217;
// Every game plays with every layer (the user, 2026-12-11; ADVANCED_CLASSES_IMPLEMENTATION.md phase 0): the ruleset
// selection no longer lists them.
constexpr uint32_t SaveVersionLayersRetired = 218;
// A character keeps its class bar (Character::classResource: the Barbarian's rage, the Jarl's Runic Power;
// ADVANCED_CLASSES_IMPLEMENTATION.md phase 2); older saves have none, an empty bar.
constexpr uint32_t SaveVersionClassResources = 219;
// A character keeps its class abilities' running effects (Character::classAbilities: Cleave's blows, the runes,
// Frenzy) and a battle order its class bar condition (BattleOrder::classBarAtLeastPercent;
// ADVANCED_CLASSES_IMPLEMENTATION.md phase 3); older saves have none.
constexpr uint32_t SaveVersionClassAbilities = 220;
// A character keeps a Whirlwind under way (Character::classAbilities: its spins left, seconds and bar; the Barbarian's
// solo page, ADVANCED_CLASSES_IMPLEMENTATION.md); older saves have none.
constexpr uint32_t SaveVersionWhirlwind = 221;
// Thunder Bolt replaced Fire Rune on the Jarl's Runes page (ADVANCED_CLASSES_IMPLEMENTATION.md, "The Jarl's Runes
// page"): a character keeps no Fire Rune seconds; an older save's orders and cooldowns move to the new rows
// (migrateThunderBoltRunesPage).
constexpr uint32_t SaveVersionThunderBolt = 222;
// Enrage replaced the held-rage bonus (ADVANCED_CLASSES_IMPLEMENTATION.md, "Enrage replaces the held-Rage bonus"): a
// character keeps Enrage's seconds and per cent, and no Whirlwind bar (versions 221 and 222 kept it; read and dropped).
constexpr uint32_t SaveVersionEnrage = 223;
// The MAW one-hero challenge and the highest four-affix rift cleared with 250 kills. Older games have neither.
constexpr uint32_t SaveVersionMawOneHero = 224;
constexpr uint32_t SaveVersionDoomfall = 225;
// Guardian Angel in party buffs, the party's Create Food day in MAW.
constexpr uint32_t SaveVersionRestoredSpells = 226;
constexpr uint32_t SaveVersionLastTemple = 227;
// Older saves play the Original scenario under their existing ruleset.
constexpr uint32_t SaveVersionAdventureScenario = 228;
constexpr uint32_t SaveVersionMapDoomfall = 229;
// Older Standard games wrote the unused MAW preference but always allowed hits on peaceful actors.
constexpr uint32_t SaveVersionStandardFriendlyFire = 230;
// Buffs remember the spell cast when it casts as the buff's spell (PartyBuffState::displaySpellId).
constexpr uint32_t SaveVersionBuffDisplaySpell = 231;
// MM9 Lobbers' pods remember their launcher and the launcher its launch count (ActorMm9WorldFacts podOwnerActorIndex,
// launchedPods; pod_total). Older saves have neither: their pods count for nobody, as when they were made.
constexpr uint32_t SaveVersionLobberPods = 232;
// An Ice Blast ball in flight keeps its shards' damages (ProjectileState::falloutDamages).
constexpr uint32_t SaveVersionIceBlastShards = 233;
// A party holds six members: the character buffs have a row for the sixth.
constexpr uint32_t SaveVersionPartyOfSix = 234;
constexpr size_t PartyOfFiveBuffRows = 5;
// A Doomfall boss counts the uses of a power it has only so many times (ActorRulesetFacts::bossPowerUses).
constexpr uint32_t SaveVersionBossPowerUses = 235;
// The content mods (mod.yml format 2) a save was made with, and the numbers bound to their records.
constexpr uint32_t SaveVersionContentMods = 236;
// The content mods a save was made with are in its summary (GameSaveSummary::contentMods), for the Load screen; the
// numbers bound to their records stay at the end. Saves of version 236 keep both at the end.
constexpr uint32_t SaveVersionSummaryContentMods = 237;
constexpr char SaveMagic[8] = {'O', 'Y', 'S', 'A', 'V', 'E', '1', '\0'};

std::string toLowerCopy(const std::string &value)
{
    std::string normalized = value;

    for (char &character : normalized)
    {
        character = static_cast<char>(std::tolower(static_cast<unsigned char>(character)));
    }

    return normalized;
}

// The file is `slot`.oysav or `slot`_<playthrough id>.oysav.
bool isSaveSlotPath(const std::filesystem::path &path, const std::string &slot)
{
    const std::string stem = toLowerCopy(path.stem().string());
    return stem == slot || stem.rfind(slot + "_", 0) == 0;
}

std::filesystem::path saveSlotPath(const std::string &slot, const std::string &playthroughId)
{
    return std::filesystem::path("saves")
        / (playthroughId.empty() ? slot + ".oysav" : slot + "_" + playthroughId + ".oysav");
}

int savePathDisplayPriority(const std::filesystem::path &path)
{
    // Quicksave first, the save players load most (Discord request, 2026-10-28), then Autosave.
    if (isQuickSavePath(path))
    {
        return 0;
    }

    if (isAutosavePath(path))
    {
        return 1;
    }

    return 2;
}

class BinaryWriter
{
public:
    void writeBytes(const void *pData, size_t size)
    {
        const uint8_t *pBytes = static_cast<const uint8_t *>(pData);
        m_bytes.insert(m_bytes.end(), pBytes, pBytes + size);
    }

    template <typename T>
    void write(const T &value)
    {
        writeValue(*this, value);
    }

    const std::vector<uint8_t> &bytes() const
    {
        return m_bytes;
    }

private:
    std::vector<uint8_t> m_bytes;
};

class BinaryReader
{
public:
    explicit BinaryReader(const std::vector<uint8_t> &bytes)
        : m_bytes(bytes)
    {
    }

    bool readBytes(void *pData, size_t size)
    {
        if (size > remainingBytes())
        {
            m_failed = true;
            return false;
        }

        std::memcpy(pData, m_bytes.data() + m_offset, size);
        m_offset += size;
        return true;
    }

    bool skipBytes(size_t size)
    {
        if (size > remainingBytes())
        {
            m_failed = true;
            return false;
        }

        m_offset += size;
        return true;
    }

    template <typename T>
    bool read(T &value)
    {
        return readValue(*this, value);
    }

    bool failed() const
    {
        return m_failed;
    }

    size_t remainingBytes() const
    {
        if (m_offset >= m_bytes.size())
        {
            return 0;
        }

        return m_bytes.size() - m_offset;
    }

    void setVersion(uint32_t version)
    {
        m_version = version;
    }

    uint32_t version() const
    {
        return m_version;
    }

private:
    const std::vector<uint8_t> &m_bytes;
    size_t m_offset = 0;
    bool m_failed = false;
    uint32_t m_version = SaveVersion;
};

void writeValue(BinaryWriter &writer, const HiredNpcFollower &value);
void writeValue(BinaryWriter &writer, const WorldCompletionRecord &value);
bool readValue(BinaryReader &reader, WorldCompletionRecord &value);
void writeValue(BinaryWriter &writer, const ArmageddonState &value);
bool readValue(BinaryReader &reader, ArmageddonState &value);
void writeValue(BinaryWriter &writer, const TimeStopState &value);
bool readValue(BinaryReader &reader, TimeStopState &value);
void writeValue(BinaryWriter &writer, const MawDimensionRun &value);
bool readValue(BinaryReader &reader, MawDimensionRun &value);
void writeValue(BinaryWriter &writer, const MawMapVisit &value);
bool readValue(BinaryReader &reader, MawMapVisit &value);
bool readValue(BinaryReader &reader, HiredNpcFollower &value);
void writeValue(BinaryWriter &writer, const Mm9PartyHireling &value);
bool readValue(BinaryReader &reader, Mm9PartyHireling &value);
void writeValue(BinaryWriter &writer, const SummonedPet &value);
bool readValue(BinaryReader &reader, SummonedPet &value);
void writeValue(BinaryWriter &writer, const GameplayProjectileService::Snapshot &value);
bool readValue(BinaryReader &reader, GameplayProjectileService::Snapshot &value);
void writeValue(BinaryWriter &writer, const ActorBehaviorRuntime::Snapshot &value);
bool readValue(BinaryReader &reader, ActorBehaviorRuntime::Snapshot &value);

bool canReadSerializedElementCount(const BinaryReader &reader, uint64_t count)
{
    if (count > std::numeric_limits<size_t>::max())
    {
        return false;
    }

    return count <= reader.remainingBytes();
}

// A container's count comes from the file: plain values must all be there (sizeof each), and room is made ahead only
// for as many as the bytes can hold, at most SerializedReserveLimit of any larger kind (each element's own reads check
// the rest). A forged count is then refused before the reader allocates more than the file could fill.
constexpr uint64_t SerializedReserveLimit = 4096;

template <typename T>
bool canReadSerializedElements(const BinaryReader &reader, uint64_t count)
{
    if constexpr (std::is_arithmetic_v<T> || std::is_enum_v<T>)
    {
        return count <= reader.remainingBytes() / sizeof(T);
    }
    else
    {
        return canReadSerializedElementCount(reader, count);
    }
}

template <typename T>
size_t serializedReserveCount(uint64_t count)
{
    if constexpr (std::is_arithmetic_v<T> || std::is_enum_v<T>)
    {
        return static_cast<size_t>(count);
    }
    else
    {
        return static_cast<size_t>(std::min(count, SerializedReserveLimit));
    }
}

template <typename T>
requires(std::is_arithmetic_v<T>)
void writeValue(BinaryWriter &writer, const T &value)
{
    writer.writeBytes(&value, sizeof(value));
}

template <typename T>
requires(std::is_arithmetic_v<T>)
bool readValue(BinaryReader &reader, T &value)
{
    return reader.readBytes(&value, sizeof(value));
}

template <typename T>
requires(std::is_enum_v<T>)
void writeValue(BinaryWriter &writer, const T &value)
{
    const std::underlying_type_t<T> rawValue = static_cast<std::underlying_type_t<T>>(value);
    writeValue(writer, rawValue);
}

template <typename T>
requires(std::is_enum_v<T>)
bool readValue(BinaryReader &reader, T &value)
{
    std::underlying_type_t<T> rawValue = {};

    if (!readValue(reader, rawValue))
    {
        return false;
    }

    value = static_cast<T>(rawValue);
    return true;
}

void writeValue(BinaryWriter &writer, const std::string &value)
{
    const uint64_t size = static_cast<uint64_t>(value.size());
    writeValue(writer, size);

    if (!value.empty())
    {
        writer.writeBytes(value.data(), value.size());
    }
}

bool readValue(BinaryReader &reader, std::string &value)
{
    uint64_t size = 0;

    if (!readValue(reader, size))
    {
        return false;
    }

    if (!canReadSerializedElementCount(reader, size))
    {
        return false;
    }

    value.resize(static_cast<size_t>(size));
    return value.empty() || reader.readBytes(value.data(), value.size());
}

template <size_t N>
void writeValue(BinaryWriter &writer, const std::bitset<N> &value)
{
    writeValue(writer, value.to_string());
}

template <size_t N>
bool readValue(BinaryReader &reader, std::bitset<N> &value)
{
    std::string encoded;

    if (!readValue(reader, encoded) || encoded.size() != N)
    {
        return false;
    }

    value = std::bitset<N>(encoded);
    return true;
}

void writeValue(BinaryWriter &writer, const CampaignState::TempleVisit &value)
{
    writeValue(writer, value.mapFileName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.directionYawUnits);
}

bool readValue(BinaryReader &reader, CampaignState::TempleVisit &value)
{
    return readValue(reader, value.mapFileName) && readValue(reader, value.x) && readValue(reader, value.y)
        && readValue(reader, value.z) && readValue(reader, value.directionYawUnits);
}

template <typename T>
void writeValue(BinaryWriter &writer, const std::optional<T> &value)
{
    writeValue(writer, value.has_value());

    if (value.has_value())
    {
        writeValue(writer, *value);
    }
}

template <typename T>
bool readValue(BinaryReader &reader, std::optional<T> &value)
{
    bool hasValue = false;

    if (!readValue(reader, hasValue))
    {
        return false;
    }

    if (!hasValue)
    {
        value.reset();
        return true;
    }

    T decoded = {};

    if (!readValue(reader, decoded))
    {
        return false;
    }

    value = std::move(decoded);
    return true;
}

template <typename T>
void writeValue(BinaryWriter &writer, const std::vector<T> &value)
{
    const uint64_t size = static_cast<uint64_t>(value.size());
    writeValue(writer, size);

    for (const T &entry : value)
    {
        writeValue(writer, entry);
    }
}

template <typename T>
bool readValue(BinaryReader &reader, std::vector<T> &value)
{
    uint64_t size = 0;

    if (!readValue(reader, size))
    {
        return false;
    }

    if (!canReadSerializedElements<T>(reader, size))
    {
        return false;
    }

    value.clear();
    value.reserve(serializedReserveCount<T>(size));

    for (uint64_t index = 0; index < size; ++index)
    {
        T entry = {};

        if (!readValue(reader, entry))
        {
            return false;
        }

        value.push_back(std::move(entry));
    }

    return true;
}

template <typename T, size_t N>
void writeValue(BinaryWriter &writer, const std::array<T, N> &value)
{
    for (const T &entry : value)
    {
        writeValue(writer, entry);
    }
}

template <typename T, size_t N>
bool readValue(BinaryReader &reader, std::array<T, N> &value)
{
    for (T &entry : value)
    {
        if (!readValue(reader, entry))
        {
            return false;
        }
    }

    return true;
}

template <typename K, typename V>
void writeValue(BinaryWriter &writer, const std::unordered_map<K, V> &value)
{
    const uint64_t size = static_cast<uint64_t>(value.size());
    writeValue(writer, size);

    for (const auto &[key, entry] : value)
    {
        writeValue(writer, key);
        writeValue(writer, entry);
    }
}

template <typename K, typename V>
bool readValue(BinaryReader &reader, std::unordered_map<K, V> &value)
{
    uint64_t size = 0;

    if (!readValue(reader, size))
    {
        return false;
    }

    if (!canReadSerializedElementCount(reader, size))
    {
        return false;
    }

    value.clear();
    value.reserve(serializedReserveCount<std::pair<K, V>>(size));

    for (uint64_t index = 0; index < size; ++index)
    {
        K key = {};
        V entry = {};

        if (!readValue(reader, key) || !readValue(reader, entry))
        {
            return false;
        }

        value.emplace(std::move(key), std::move(entry));
    }

    return true;
}

template <typename T>
void writeValue(BinaryWriter &writer, const std::unordered_set<T> &value)
{
    const uint64_t size = static_cast<uint64_t>(value.size());
    writeValue(writer, size);

    for (const T &entry : value)
    {
        writeValue(writer, entry);
    }
}

template <typename T>
bool readValue(BinaryReader &reader, std::unordered_set<T> &value)
{
    uint64_t size = 0;

    if (!readValue(reader, size))
    {
        return false;
    }

    if (!canReadSerializedElements<T>(reader, size))
    {
        return false;
    }

    value.clear();
    value.reserve(serializedReserveCount<T>(size));

    for (uint64_t index = 0; index < size; ++index)
    {
        T entry = {};

        if (!readValue(reader, entry))
        {
            return false;
        }

        value.insert(std::move(entry));
    }

    return true;
}

void writeValue(BinaryWriter &writer, const QuickItemSlot &value)
{
    writeValue(writer, value.itemId);
    writeValue(writer, uint8_t(value.bottleRule));
}

bool readValue(BinaryReader &reader, QuickItemSlot &value)
{
    uint8_t bottleRule = 0;

    if (!readValue(reader, value.itemId) || !readValue(reader, bottleRule))
    {
        return false;
    }

    value.bottleRule = bottleRule == uint8_t(QuickItemBottleRule::Strongest) ? QuickItemBottleRule::Strongest
                                                                             : QuickItemBottleRule::Weakest;
    return true;
}

void writeValue(BinaryWriter &writer, const ActionBarSlot &value)
{
    writeValue(writer, uint8_t(value.kind));
    writeValue(writer, value.id);
    writeValue(writer, value.item);
}

bool readValue(BinaryReader &reader, ActionBarSlot &value)
{
    uint8_t kind = 0;

    if (!readValue(reader, kind) || !readValue(reader, value.id) || !readValue(reader, value.item))
    {
        return false;
    }

    value.kind = kind <= uint8_t(ActionBarSlotKind::PetCommand) ? ActionBarSlotKind(kind) : ActionBarSlotKind::Empty;

    if (value.kind == ActionBarSlotKind::PetCommand && value.id >= ActionBarPetOrderCount)
    {
        value.kind = ActionBarSlotKind::Empty;
    }

    return true;
}

void writeValue(BinaryWriter &writer, const SoloTalentState &value)
{
    writeValue(writer, value.cooldownSeconds);
    writeValue(writer, value.rage);
    writeValue(writer, value.spellSurgeArmed);
    writeValue(writer, value.surgeDamageSeconds);
    writeValue(writer, value.onslaughtStacks);
    writeValue(writer, value.onslaughtSeconds);
    writeValue(writer, value.cheatDeathSeconds);
    writeValue(writer, value.cheatDeathCooldown);
    writeValue(writer, value.stillSeconds);
    writeValue(writer, value.lastX);
    writeValue(writer, value.lastY);
    writeValue(writer, value.hasLastPosition);
    writeValue(writer, value.steadyAimOn);
}

bool readValue(BinaryReader &reader, SoloTalentState &value)
{
    // Before the archetypes the state held Shield Wall's seconds where rage is now.
    float shieldWallSeconds = 0.0f;
    return readValue(reader, value.cooldownSeconds)
        && readValue(reader, reader.version() < SaveVersionSoloArchetypes ? shieldWallSeconds : value.rage)
        && readValue(reader, value.spellSurgeArmed)
        && readValue(reader, value.surgeDamageSeconds)
        && readValue(reader, value.onslaughtStacks)
        && readValue(reader, value.onslaughtSeconds)
        && readValue(reader, value.cheatDeathSeconds)
        && readValue(reader, value.cheatDeathCooldown)
        && readValue(reader, value.stillSeconds)
        && readValue(reader, value.lastX)
        && readValue(reader, value.lastY)
        && readValue(reader, value.hasLastPosition)
        && readValue(reader, value.steadyAimOn);
}

void writeValue(BinaryWriter &writer, const CharacterSkill &value)
{
    writeValue(writer, value.name);
    writeValue(writer, value.level);
    writeValue(writer, value.mastery);
}

bool readValue(BinaryReader &reader, CharacterSkill &value)
{
    return readValue(reader, value.name)
        && readValue(reader, value.level)
        && readValue(reader, value.mastery);
}

void writeValue(BinaryWriter &writer, const InventoryItem &value);
bool readValue(BinaryReader &reader, InventoryItem &value);

// One byte for a Standard character; the fields follow only when a ruleset set any.
void writeValue(BinaryWriter &writer, const CharacterRulesetState &value)
{
    const bool present = !value.empty();
    writeValue(writer, present);

    if (present)
    {
        writeValue(writer, value.rememberedMasteries);
        writeValue(writer, value.coverDisabled);
        writeValue(writer, value.manaShieldDisabled);
        writeValue(writer, value.classToggles);

        for (const double progress : value.elementalProgress)
        {
            writeValue(writer, progress);
        }

        writeValue(writer, uint32_t(value.potionEffects.size()));

        for (const TimedPotionEffect &effect : value.potionEffects)
        {
            writeValue(writer, effect.kind);
            writeValue(writer, effect.key);
            writeValue(writer, effect.amount);
            writeValue(writer, effect.remainingSeconds);
        }

        writeValue(writer, value.potionSteps);
        writeValue(writer, value.elementalRotationDisabled);
        writeValue(writer, value.poisonSeconds);
        writeValue(writer, value.divineProtectionReadyGameMinutes);
        writeValue(writer, value.legendaryProtectionReadyGameMinutes);
        writeValue(writer, value.currentBag);
        writeValue(writer, uint32_t(value.storedBags.size()));

        for (const auto &[bag, items] : value.storedBags)
        {
            writeValue(writer, bag);
            writeValue(writer, items);
        }

        writeValue(writer, value.progressionStoredMasteries);
        writeValue(writer, value.soloStoredMasteries);
        writeValue(writer, value.divineInterventionReadyGameMinutes);
        writeValue(writer, value.holdDivisorMasteries);
        writeValue(writer, value.oneHeroChallenge);
    }
}

bool readValue(BinaryReader &reader, CharacterRulesetState &value)
{
    bool present = false;
    value = {};
    const auto readClassState = [&reader, &value]()
    {
        return reader.version() < SaveVersionMawClassState
            || (readValue(reader, value.classToggles)
                && std::all_of(value.elementalProgress.begin(), value.elementalProgress.end(),
                    [&reader](double &progress) { return readValue(reader, progress); }));
    };
    const auto readPotionState = [&reader, &value]()
    {
        uint32_t count = 0;

        if (reader.version() < SaveVersionItemCraftState)
        {
            return true;
        }

        if (!readValue(reader, count) || !canReadSerializedElementCount(reader, count))
        {
            return false;
        }

        value.potionEffects.resize(count);

        for (TimedPotionEffect &effect : value.potionEffects)
        {
            if (!readValue(reader, effect.kind) || !readValue(reader, effect.key) || !readValue(reader, effect.amount)
                || !readValue(reader, effect.remainingSeconds))
            {
                return false;
            }
        }

        return readValue(reader, value.potionSteps);
    };
    const auto readRotationState = [&reader, &value]()
    {
        return reader.version() < SaveVersionElementalRotation || readValue(reader, value.elementalRotationDisabled);
    };
    const auto readTimers = [&reader, &value]()
    {
        return reader.version() < SaveVersionMawCharacterTimers
            || (readValue(reader, value.poisonSeconds) && readValue(reader, value.divineProtectionReadyGameMinutes)
                && readValue(reader, value.legendaryProtectionReadyGameMinutes));
    };
    // The bag tags of versions 123 to 191 (a crafting and an alchemy bit per bag): the party's pouches replaced them.
    const auto readBagTags = [&reader]()
    {
        if (reader.version() < SaveVersionMawBagTags || reader.version() >= SaveVersionMawPouches)
        {
            return true;
        }

        if (reader.version() >= SaveVersionWideBagTags)
        {
            uint32_t crafting = 0;
            uint32_t alchemy = 0;
            return readValue(reader, crafting) && readValue(reader, alchemy);
        }

        uint8_t crafting = 0;
        uint8_t alchemy = 0;
        return readValue(reader, crafting) && readValue(reader, alchemy);
    };
    const auto readBags = [&reader, &value]()
    {
        uint32_t count = 0;

        if (reader.version() < SaveVersionMawMultibag)
        {
            return true;
        }

        if (!readValue(reader, value.currentBag) || !readValue(reader, count)
            || !canReadSerializedElementCount(reader, count))
        {
            return false;
        }

        for (uint32_t index = 0; index < count; ++index)
        {
            uint8_t bag = 0;
            std::vector<InventoryItem> items;

            if (!readValue(reader, bag) || !readValue(reader, items))
            {
                return false;
            }

            value.storedBags[bag] = std::move(items);
        }

        return true;
    };
    return readValue(reader, present)
        && (!present
            || (readValue(reader, value.rememberedMasteries)
                && readValue(reader, value.coverDisabled)
                && readValue(reader, value.manaShieldDisabled)
                && readClassState()
                && readPotionState()
                && readRotationState()
                && readTimers()
                && readBags()
                && (reader.version() < SaveVersionProgressionMasteries
                    || (readValue(reader, value.progressionStoredMasteries)
                        && readValue(reader, value.soloStoredMasteries)))
                && readBagTags()
                && (reader.version() < SaveVersionMawDailyLimits
                    || readValue(reader, value.divineInterventionReadyGameMinutes))
                && (reader.version() < SaveVersionMawHoldBackMasteries
                    || readValue(reader, value.holdDivisorMasteries))
                && (reader.version() < SaveVersionMawOneHero || readValue(reader, value.oneHeroChallenge))));
}

// One byte for a Standard item; the fields follow only when a ruleset set any.
void writeValue(BinaryWriter &writer, const ItemRulesetFields &value)
{
    const bool present = !value.empty();
    writeValue(writer, present);

    if (!present)
    {
        return;
    }

    writeValue(writer, value.secondStandardEnchantId);
    writeValue(writer, value.secondStandardEnchantPower);
    writeValue(writer, value.lootRarity);
    writeValue(writer, value.legendaryAffixId);
    writeValue(writer, value.itemPower);
    writeValue(writer, value.dropLevel);
    writeValue(writer, value.qualityPercent);
    writeValue(writer, value.craftSeed);
    writeValue(writer, value.potionCharges);
    writeValue(writer, value.craftCount);
    writeValue(writer, value.craftState);
    writeValue(writer, value.dimensionMapId);
    writeValue(writer, value.dimensionAffixes);
    writeValue(writer, value.dimensionActiveSlots);
    writeValue(writer, value.dimensionPower);
    writeValue(writer, value.ancientTier);
    writeValue(writer, value.lootFiltered);
    writeValue(writer, value.failedRepairs);
    writeValue(writer, value.failedIdentifies);
}

void writeValue(BinaryWriter &writer, const ActorRulesetFacts &value)
{
    const bool present = !value.empty();
    writeValue(writer, present);

    if (!present)
    {
        return;
    }

    writeValue(writer, value.level);
    writeValue(writer, value.familyLevel);
    writeValue(writer, value.tier);
    writeValue(writer, value.bossAffix);
    writeValue(writer, value.bossHealthMultiplier);
    writeValue(writer, value.bossDamageMultiplier);
    writeValue(writer, value.attack1Damage);
    writeValue(writer, value.attack2Damage);
    writeValue(writer, value.experience);
    writeValue(writer, value.maxHp);
    writeValue(writer, value.risen);
    writeValue(writer, value.bossLevelDraw);
    writeValue(writer, value.spearDamageTaken);
    writeValue(writer, value.legendaryDamageTaken);
    writeValue(writer, value.unique);
    writeValue(writer, value.doomSpecialAttack);
    writeValue(writer, value.regeneratingDamage);
    writeValue(writer, value.crypticAffix);
    writeValue(writer, value.exposedPercent);
    writeValue(writer, value.exposedUntilGameMinutes);
    writeValue(writer, value.bossPowerUses);
}

bool readValue(BinaryReader &reader, ActorRulesetFacts &value)
{
    bool present = false;

    if (!readValue(reader, present))
    {
        return false;
    }

    value = {};
    const bool read = !present
        || (readValue(reader, value.level)
            && readValue(reader, value.familyLevel)
            && readValue(reader, value.tier)
            && readValue(reader, value.bossAffix)
            && readValue(reader, value.bossHealthMultiplier)
            && readValue(reader, value.bossDamageMultiplier)
            && readValue(reader, value.attack1Damage)
            && readValue(reader, value.attack2Damage)
            && readValue(reader, value.experience)
            && readValue(reader, value.maxHp)
            && (reader.version() < SaveVersionRisenActors || readValue(reader, value.risen))
            && (reader.version() < SaveVersionBossLevelDraw
                || (readValue(reader, value.bossLevelDraw) && readValue(reader, value.spearDamageTaken)
                    && readValue(reader, value.legendaryDamageTaken)))
            && (reader.version() < SaveVersionUniqueMonsters || readValue(reader, value.unique))
            && (reader.version() < SaveVersionMawChallengeModes || readValue(reader, value.doomSpecialAttack))
            && (reader.version() < SaveVersionRegeneratingHits || readValue(reader, value.regeneratingDamage))
            && (reader.version() < SaveVersionCrypticBossAffix || readValue(reader, value.crypticAffix))
            && (reader.version() < SaveVersionSoloArchetypes
                || (readValue(reader, value.exposedPercent) && readValue(reader, value.exposedUntilGameMinutes)))
            && (reader.version() < SaveVersionBossPowerUses || readValue(reader, value.bossPowerUses)));

    if (read && reader.version() < SaveVersionRegeneratingDamage)
    {
        value.regeneratingDamage = uint16_t(std::min(int(value.regeneratingDamage) * 100, 65535));
    }

    return read;
}

void writeValue(BinaryWriter &writer, const MawDimensionRun &value)
{
    writeValue(writer, value.affixes);
    writeValue(writer, value.power);
    writeValue(writer, value.families);
    writeValue(writer, value.entering);
    writeValue(writer, value.completed);
    writeValue(writer, value.questTier);
    writeValue(writer, value.originMapFileName);
    writeValue(writer, value.originX);
    writeValue(writer, value.originY);
    writeValue(writer, value.originZ);
    writeValue(writer, value.slain);
    writeValue(writer, value.counted);
    writeValue(writer, value.mapsDropped);
}

bool readValue(BinaryReader &reader, MawDimensionRun &value)
{
    return readValue(reader, value.affixes)
        && readValue(reader, value.power)
        && readValue(reader, value.families)
        && readValue(reader, value.entering)
        && readValue(reader, value.completed)
        && readValue(reader, value.questTier)
        && (reader.version() < SaveVersionMapInstances
            || (readValue(reader, value.originMapFileName)
                && readValue(reader, value.originX)
                && readValue(reader, value.originY)
                && readValue(reader, value.originZ)
                && readValue(reader, value.slain)
                && readValue(reader, value.counted)
                && readValue(reader, value.mapsDropped)));
}

// MAW's state as the file holds it: the game's, and inside it the party's own part (the party's ruleset state), which
// lay there before a game could have more than one party.
void writeMawState(BinaryWriter &writer, const MawGameState &value, const PartyRulesetState &party)
{
    writeValue(writer, value.continentLevels);
    writeValue(writer, value.bankedExperience);
    writeValue(writer, value.bankedLevel);
    writeValue(writer, value.mapResetCounts);
    writeValue(writer, value.completedMaps);
    writeValue(writer, value.celestialPity);
    writeValue(writer, value.legendaryPity);
    writeValue(writer, value.primordialPity);
    writeValue(writer, value.artifactPity);
    writeValue(writer, value.artifactDrops);
    writeValue(writer, value.legendaryAffixDrops);
    writeValue(writer, party.auraHolders);
    writeValue(writer, value.craftingPity);
    writeValue(writer, value.dimensionRuns);
    writeValue(writer, value.dimensionQuest.tierLevel);
    writeValue(writer, value.dimensionQuest.mapGiven);
    writeValue(writer, value.dimensionQuest.cleared);
    writeValue(writer, value.dimensionQuest.clearedLevel);
    writeValue(writer, value.dimensionQuest.clearedMapName);
    writeValue(writer, value.dimensionQuest.done);
    writeValue(writer, value.mapDropPity);
    writeValue(writer, value.mapsDropped);
    writeValue(writer, value.soldUniqueItems);
    writeValue(writer, party.fixedAuraMaps);
    writeValue(writer, party.heldFood);
    writeValue(writer, value.broodlordPity);
    writeValue(writer, value.omnipotentPity);
    writeValue(writer, value.clearedSinceRefill);
    writeValue(writer, value.mapVisits);
    writeValue(writer, value.dimensionRunsCleared);
    writeValue(writer, value.bountiesClaimed);
    writeValue(writer, value.usedStatDecorations);
    writeValue(writer, party.madnessDeaths);
    writeValue(writer, party.fixedAuraEndMinutes);
    writeValue(writer, value.pendingRefills);
    writeValue(writer, value.arenaGoldPaid);
    writeValue(writer, value.highestDimensionLevel);
    writeValue(writer, party.createdFoodDay);
}

void writeValue(BinaryWriter &writer, const MawMapVisit &value)
{
    writeValue(writer, value.slain);
    writeValue(writer, value.counted);
    writeValue(writer, value.lastRefillDay);
}

bool readValue(BinaryReader &reader, MawMapVisit &value)
{
    return readValue(reader, value.slain) && readValue(reader, value.counted) && readValue(reader, value.lastRefillDay);
}

// The game's state alone, as two games exchange it (SaveSections): the party's part is left empty.
void writeValue(BinaryWriter &writer, const MawGameState &value)
{
    writeMawState(writer, value, {});
}

bool readMawState(BinaryReader &reader, MawGameState &value, PartyRulesetState &party)
{
    int32_t retiredAlchemist = -1;
    const auto readBanks = [&reader, &value]()
    {
        const size_t banks = reader.version() < SaveVersionMawXeenBank ? 4 : MawGameState::ContinentCount;

        for (size_t bank = 0; bank < banks; ++bank)
        {
            if (!readValue(reader, value.continentLevels[bank]))
            {
                return false;
            }
        }

        return true;
    };
    return readBanks()
        && readValue(reader, value.bankedExperience)
        && readValue(reader, value.bankedLevel)
        && readValue(reader, value.mapResetCounts)
        && readValue(reader, value.completedMaps)
        && (reader.version() < SaveVersionMawLootState
            || (readValue(reader, value.celestialPity)
                && readValue(reader, value.legendaryPity)
                && readValue(reader, value.primordialPity)
                && readValue(reader, value.artifactPity)
                && readValue(reader, value.artifactDrops)
                && readValue(reader, value.legendaryAffixDrops)))
        && (reader.version() < SaveVersionMawAuras || readValue(reader, party.auraHolders))
        && (reader.version() < SaveVersionMawCraftingPity || readValue(reader, value.craftingPity))
        && (reader.version() < SaveVersionDimensionMaps
            || (readValue(reader, value.dimensionRuns)
                && readValue(reader, value.dimensionQuest.tierLevel)
                && readValue(reader, value.dimensionQuest.mapGiven)
                && readValue(reader, value.dimensionQuest.cleared)
                && readValue(reader, value.dimensionQuest.clearedLevel)
                && readValue(reader, value.dimensionQuest.clearedMapName)
                && readValue(reader, value.dimensionQuest.done)
                && readValue(reader, value.mapDropPity)
                && readValue(reader, value.mapsDropped)))
        && (reader.version() < SaveVersionMawCharacterTimers || readValue(reader, value.soldUniqueItems))
        && (reader.version() < SaveVersionMawFixedAuras || readValue(reader, party.fixedAuraMaps))
        && (reader.version() < SaveVersionMawAlchemist || reader.version() >= SaveVersionMawAlchemistRetired
            || readValue(reader, retiredAlchemist))
        && (reader.version() < SaveVersionMawChallengeModes
            || (readValue(reader, party.heldFood)
                && readValue(reader, value.broodlordPity)
                && readValue(reader, value.omnipotentPity)))
        && (reader.version() < SaveVersionMawClearedMaps ? (value.clearedSinceRefill = value.completedMaps, true)
                                                         : readValue(reader, value.clearedSinceRefill))
        && (reader.version() < SaveVersionMawMapVisits
            || (readValue(reader, value.mapVisits)
                && readValue(reader, value.dimensionRunsCleared)
                && readValue(reader, value.bountiesClaimed)))
        && (reader.version() < SaveVersionMawUsedStatDecorations || readValue(reader, value.usedStatDecorations))
        && (reader.version() < SaveVersionMawMadnessDeaths || readValue(reader, party.madnessDeaths))
        && (reader.version() < SaveVersionMawScrollAuraEnds || readValue(reader, party.fixedAuraEndMinutes))
        && (reader.version() < SaveVersionMawPendingRefills || readValue(reader, value.pendingRefills))
        && (reader.version() < SaveVersionMawDailyLimits || readValue(reader, value.arenaGoldPaid))
        && (reader.version() < SaveVersionMawOneHero || readValue(reader, value.highestDimensionLevel))
        && (reader.version() < SaveVersionRestoredSpells || readValue(reader, party.createdFoodDay));
}

bool readValue(BinaryReader &reader, MawGameState &value)
{
    PartyRulesetState party;
    return readMawState(reader, value, party);
}

// A party's ruleset state by itself: what two games exchange with a character (SaveSections::encodeCharacters).
void writeValue(BinaryWriter &writer, const PartyRulesetState &value)
{
    writeValue(writer, value.auraHolders);
    writeValue(writer, value.fixedAuraMaps);
    writeValue(writer, value.fixedAuraEndMinutes);
    writeValue(writer, value.heldFood);
    writeValue(writer, value.madnessDeaths);
    writeValue(writer, value.createdFoodDay);
}

bool readValue(BinaryReader &reader, PartyRulesetState &value)
{
    return readValue(reader, value.auraHolders)
        && readValue(reader, value.fixedAuraMaps)
        && readValue(reader, value.fixedAuraEndMinutes)
        && readValue(reader, value.heldFood)
        && readValue(reader, value.madnessDeaths)
        && (reader.version() < SaveVersionRestoredSpells || readValue(reader, value.createdFoodDay));
}

// Before the tier was saved apart: a drop's rarity tells its tier (crafted changes before then cannot be told).
uint8_t ancientTierOf(const ItemRulesetFields &value)
{
    // MawRarity: Ancient 5, Primordial 6, Celestial 8.
    return value.lootRarity == 5 ? 1 : value.lootRarity == 6 || value.lootRarity == 8 ? 2 : 0;
}

bool readValue(BinaryReader &reader, ItemRulesetFields &value)
{
    bool present = false;

    if (!readValue(reader, present))
    {
        return false;
    }

    value = {};
    return !present
        || (readValue(reader, value.secondStandardEnchantId)
            && readValue(reader, value.secondStandardEnchantPower)
            && readValue(reader, value.lootRarity)
            && readValue(reader, value.legendaryAffixId)
            && readValue(reader, value.itemPower)
            && readValue(reader, value.dropLevel)
            && readValue(reader, value.qualityPercent)
            && readValue(reader, value.craftSeed)
            && readValue(reader, value.potionCharges)
            && (reader.version() < SaveVersionItemCraftState
                || (readValue(reader, value.craftCount) && readValue(reader, value.craftState)))
            && (reader.version() < SaveVersionDimensionMaps
                || (readValue(reader, value.dimensionMapId)
                    && readValue(reader, value.dimensionAffixes)
                    && readValue(reader, value.dimensionActiveSlots)
                    && readValue(reader, value.dimensionPower)))
            && (reader.version() >= SaveVersionItemAncientTier ? readValue(reader, value.ancientTier)
                                                               : (value.ancientTier = ancientTierOf(value), true))
            && (reader.version() < SaveVersionLootFilterPresets || readValue(reader, value.lootFiltered))
            && (reader.version() < SaveVersionMawRepairIdentify
                || (readValue(reader, value.failedRepairs) && readValue(reader, value.failedIdentifies))));
}

void writeValue(BinaryWriter &writer, const InventoryItem &value)
{
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.quantity);
    writeValue(writer, value.width);
    writeValue(writer, value.height);
    writeValue(writer, value.gridX);
    writeValue(writer, value.gridY);
    writeValue(writer, value.identified);
    writeValue(writer, value.broken);
    writeValue(writer, value.stolen);
    writeValue(writer, value.standardEnchantId);
    writeValue(writer, value.standardEnchantPower);
    writeValue(writer, value.specialEnchantId);
    writeValue(writer, value.artifactId);
    writeValue(writer, value.rarity);
    writeValue(writer, value.currentCharges);
    writeValue(writer, value.maxCharges);
    writeValue(writer, value.temporaryBonusRemainingSeconds);
    writeValue(writer, value.hardened);
    writeValue(writer, value.rulesetFields);
    writeValue(writer, value.workshopModId);
    writeValue(writer, value.implantKills);
}

bool readValue(BinaryReader &reader, InventoryItem &value)
{
    return readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.quantity)
        && readValue(reader, value.width)
        && readValue(reader, value.height)
        && readValue(reader, value.gridX)
        && readValue(reader, value.gridY)
        && readValue(reader, value.identified)
        && readValue(reader, value.broken)
        && readValue(reader, value.stolen)
        && readValue(reader, value.standardEnchantId)
        && readValue(reader, value.standardEnchantPower)
        && readValue(reader, value.specialEnchantId)
        && readValue(reader, value.artifactId)
        && readValue(reader, value.rarity)
        && (reader.version() < SaveVersionWandCharges || readValue(reader, value.currentCharges))
        && (reader.version() < SaveVersionWandCharges || readValue(reader, value.maxCharges))
        && readValue(reader, value.temporaryBonusRemainingSeconds)
        && (reader.version() < SaveVersionHardenedItems || readValue(reader, value.hardened))
        && (reader.version() < SaveVersionItemRulesetFields || readValue(reader, value.rulesetFields))
        && (reader.version() < SaveVersionWorkshopMods || readValue(reader, value.workshopModId))
        && (reader.version() < SaveVersionImplantEvolution || readValue(reader, value.implantKills));
}

void writeValue(BinaryWriter &writer, const LloydBeacon &value)
{
    writeValue(writer, value.mapName);
    writeValue(writer, value.locationName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.directionDegrees);
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.previewWidth);
    writeValue(writer, value.previewHeight);
    writeValue(writer, value.previewPixelsBgra);
}

bool readValue(BinaryReader &reader, LloydBeacon &value)
{
    return readValue(reader, value.mapName)
        && readValue(reader, value.locationName)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.directionDegrees)
        && readValue(reader, value.remainingSeconds)
        && (reader.version() < SaveVersionLloydBeaconPreview || readValue(reader, value.previewWidth))
        && (reader.version() < SaveVersionLloydBeaconPreview || readValue(reader, value.previewHeight))
        && (reader.version() < SaveVersionLloydBeaconPreview || readValue(reader, value.previewPixelsBgra));
}

void writeValue(BinaryWriter &writer, const CharacterResistanceSet &value)
{
    writeValue(writer, value.fire);
    writeValue(writer, value.air);
    writeValue(writer, value.water);
    writeValue(writer, value.earth);
    writeValue(writer, value.mind);
    writeValue(writer, value.body);
    writeValue(writer, value.spirit);
    writeValue(writer, value.light);
    writeValue(writer, value.dark);
    writeValue(writer, value.physical);
    writeValue(writer, value.magic);
}

bool readValue(BinaryReader &reader, CharacterResistanceSet &value)
{
    return readValue(reader, value.fire)
        && readValue(reader, value.air)
        && readValue(reader, value.water)
        && readValue(reader, value.earth)
        && readValue(reader, value.mind)
        && readValue(reader, value.body)
        && readValue(reader, value.spirit)
        && (reader.version() < SaveVersionHigherResistances
            || (readValue(reader, value.light) && readValue(reader, value.dark)
                && readValue(reader, value.physical) && readValue(reader, value.magic)));
}

void writeValue(BinaryWriter &writer, const CharacterResistanceImmunitySet &value)
{
    writeValue(writer, value.fire);
    writeValue(writer, value.air);
    writeValue(writer, value.water);
    writeValue(writer, value.earth);
    writeValue(writer, value.mind);
    writeValue(writer, value.body);
    writeValue(writer, value.spirit);
    writeValue(writer, value.light);
    writeValue(writer, value.dark);
    writeValue(writer, value.physical);
    writeValue(writer, value.magic);
}

bool readValue(BinaryReader &reader, CharacterResistanceImmunitySet &value)
{
    return readValue(reader, value.fire)
        && readValue(reader, value.air)
        && readValue(reader, value.water)
        && readValue(reader, value.earth)
        && readValue(reader, value.mind)
        && readValue(reader, value.body)
        && readValue(reader, value.spirit)
        && (reader.version() < SaveVersionHigherResistances
            || (readValue(reader, value.light) && readValue(reader, value.dark)
                && readValue(reader, value.physical) && readValue(reader, value.magic)));
}

void writeValue(BinaryWriter &writer, const CharacterStatBonuses &value)
{
    writeValue(writer, value.might);
    writeValue(writer, value.intellect);
    writeValue(writer, value.personality);
    writeValue(writer, value.endurance);
    writeValue(writer, value.speed);
    writeValue(writer, value.accuracy);
    writeValue(writer, value.luck);
    writeValue(writer, value.maxHealth);
    writeValue(writer, value.maxSpellPoints);
    writeValue(writer, value.armorClass);
    writeValue(writer, value.meleeAttack);
    writeValue(writer, value.rangedAttack);
    writeValue(writer, value.meleeDamage);
    writeValue(writer, value.rangedDamage);
    writeValue(writer, value.resistances);
}

bool readValue(BinaryReader &reader, CharacterStatBonuses &value)
{
    return readValue(reader, value.might)
        && readValue(reader, value.intellect)
        && readValue(reader, value.personality)
        && readValue(reader, value.endurance)
        && readValue(reader, value.speed)
        && readValue(reader, value.accuracy)
        && readValue(reader, value.luck)
        && readValue(reader, value.maxHealth)
        && readValue(reader, value.maxSpellPoints)
        && readValue(reader, value.armorClass)
        && readValue(reader, value.meleeAttack)
        && readValue(reader, value.rangedAttack)
        && readValue(reader, value.meleeDamage)
        && readValue(reader, value.rangedDamage)
        && readValue(reader, value.resistances);
}

void writeValue(BinaryWriter &writer, const CharacterEquipment &value)
{
    writeValue(writer, value.offHand);
    writeValue(writer, value.mainHand);
    writeValue(writer, value.bow);
    writeValue(writer, value.armor);
    writeValue(writer, value.helm);
    writeValue(writer, value.belt);
    writeValue(writer, value.cloak);
    writeValue(writer, value.gauntlets);
    writeValue(writer, value.boots);
    writeValue(writer, value.amulet);
    writeValue(writer, value.ring1);
    writeValue(writer, value.ring2);
    writeValue(writer, value.ring3);
    writeValue(writer, value.ring4);
    writeValue(writer, value.ring5);
    writeValue(writer, value.ring6);
}

bool readValue(BinaryReader &reader, CharacterEquipment &value)
{
    return readValue(reader, value.offHand)
        && readValue(reader, value.mainHand)
        && readValue(reader, value.bow)
        && readValue(reader, value.armor)
        && readValue(reader, value.helm)
        && readValue(reader, value.belt)
        && readValue(reader, value.cloak)
        && readValue(reader, value.gauntlets)
        && readValue(reader, value.boots)
        && readValue(reader, value.amulet)
        && readValue(reader, value.ring1)
        && readValue(reader, value.ring2)
        && readValue(reader, value.ring3)
        && readValue(reader, value.ring4)
        && readValue(reader, value.ring5)
        && readValue(reader, value.ring6);
}

void writeValue(BinaryWriter &writer, const EquippedItemRuntimeState &value)
{
    writeValue(writer, value.identified);
    writeValue(writer, value.broken);
    writeValue(writer, value.stolen);
    writeValue(writer, value.standardEnchantId);
    writeValue(writer, value.standardEnchantPower);
    writeValue(writer, value.specialEnchantId);
    writeValue(writer, value.artifactId);
    writeValue(writer, value.rarity);
    writeValue(writer, value.currentCharges);
    writeValue(writer, value.maxCharges);
    writeValue(writer, value.temporaryBonusRemainingSeconds);
    writeValue(writer, value.hardened);
    writeValue(writer, value.rulesetFields);
    writeValue(writer, value.workshopModId);
}

bool readValue(BinaryReader &reader, EquippedItemRuntimeState &value)
{
    return readValue(reader, value.identified)
        && readValue(reader, value.broken)
        && readValue(reader, value.stolen)
        && readValue(reader, value.standardEnchantId)
        && readValue(reader, value.standardEnchantPower)
        && readValue(reader, value.specialEnchantId)
        && readValue(reader, value.artifactId)
        && readValue(reader, value.rarity)
        && (reader.version() < SaveVersionWandCharges || readValue(reader, value.currentCharges))
        && (reader.version() < SaveVersionWandCharges || readValue(reader, value.maxCharges))
        && readValue(reader, value.temporaryBonusRemainingSeconds)
        && (reader.version() < SaveVersionHardenedItems || readValue(reader, value.hardened))
        && (reader.version() < SaveVersionItemRulesetFields || readValue(reader, value.rulesetFields))
        && (reader.version() < SaveVersionWorkshopMods || readValue(reader, value.workshopModId));
}

void writeValue(BinaryWriter &writer, const CharacterEquipmentRuntimeState &value)
{
    writeValue(writer, value.offHand);
    writeValue(writer, value.mainHand);
    writeValue(writer, value.bow);
    writeValue(writer, value.armor);
    writeValue(writer, value.helm);
    writeValue(writer, value.belt);
    writeValue(writer, value.cloak);
    writeValue(writer, value.gauntlets);
    writeValue(writer, value.boots);
    writeValue(writer, value.amulet);
    writeValue(writer, value.ring1);
    writeValue(writer, value.ring2);
    writeValue(writer, value.ring3);
    writeValue(writer, value.ring4);
    writeValue(writer, value.ring5);
    writeValue(writer, value.ring6);
}

bool readValue(BinaryReader &reader, CharacterEquipmentRuntimeState &value)
{
    return readValue(reader, value.offHand)
        && readValue(reader, value.mainHand)
        && readValue(reader, value.bow)
        && readValue(reader, value.armor)
        && readValue(reader, value.helm)
        && readValue(reader, value.belt)
        && readValue(reader, value.cloak)
        && readValue(reader, value.gauntlets)
        && readValue(reader, value.boots)
        && readValue(reader, value.amulet)
        && readValue(reader, value.ring1)
        && readValue(reader, value.ring2)
        && readValue(reader, value.ring3)
        && readValue(reader, value.ring4)
        && readValue(reader, value.ring5)
        && readValue(reader, value.ring6);
}

void writeValue(BinaryWriter &writer, const SpellCooldown &value)
{
    writeValue(writer, value.spellId);
    writeValue(writer, value.remainingSeconds);
}

bool readValue(BinaryReader &reader, SpellCooldown &value)
{
    return readValue(reader, value.spellId)
        && readValue(reader, value.remainingSeconds);
}

void writeValue(BinaryWriter &writer, const TimedPrimaryStatBonus &value)
{
    writeValue(writer, value.power);
    writeValue(writer, value.remainingSeconds);
}

bool readValue(BinaryReader &reader, TimedPrimaryStatBonus &value)
{
    return readValue(reader, value.power)
        && readValue(reader, value.remainingSeconds);
}

void writeValue(BinaryWriter &writer, const BattleOrderDistance &value)
{
    writeValue(writer, value.minimum);
    writeValue(writer, value.maximum);
}

bool readValue(BinaryReader &reader, BattleOrderDistance &value)
{
    return readValue(reader, value.minimum)
        && readValue(reader, value.maximum);
}

void writeValue(BinaryWriter &writer, const BattleOrder &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.spellName);
    writeValue(writer, value.enabled);
    writeValue(writer, value.distance);
    writeValue(writer, value.allyHealthBelowPercent);
    writeValue(writer, value.keepSpellPointsPercent);
    writeValue(writer, value.place);
    writeValue(writer, value.renewBelowMinutes);
    writeValue(writer, value.ownHealth);
    writeValue(writer, value.talentId);
    writeValue(writer, value.potionItemId);
    writeValue(writer, uint8_t(value.bottleRule));
    writeValue(writer, value.stockDrinks);
    writeValue(writer, value.brewPower);
    writeValue(writer, value.classBarAtLeastPercent);
}

bool readPotionUpkeep(BinaryReader &reader, BattleOrder &value)
{
    uint8_t bottleRule = 0;

    if (!readValue(reader, value.potionItemId) || !readValue(reader, bottleRule)
        || !readValue(reader, value.stockDrinks) || !readValue(reader, value.brewPower))
    {
        return false;
    }

    value.bottleRule = bottleRule == uint8_t(QuickItemBottleRule::Weakest) ? QuickItemBottleRule::Weakest
                                                                           : QuickItemBottleRule::Strongest;
    return true;
}

bool readValue(BinaryReader &reader, BattleOrder &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.spellName)
        && readValue(reader, value.enabled)
        && readValue(reader, value.distance)
        && readValue(reader, value.allyHealthBelowPercent)
        && readValue(reader, value.keepSpellPointsPercent)
        && (reader.version() < SaveVersionUpkeepOrders || readValue(reader, value.place))
        && (reader.version() < SaveVersionUpkeepOrders || readValue(reader, value.renewBelowMinutes))
        && (reader.version() < SaveVersionOwnHealthOrders || readValue(reader, value.ownHealth))
        && (reader.version() < SaveVersionTalentOrders || readValue(reader, value.talentId))
        && (reader.version() < SaveVersionPotionUpkeep || readPotionUpkeep(reader, value))
        && (reader.version() < SaveVersionClassAbilities || readValue(reader, value.classBarAtLeastPercent));
}

void writeValue(BinaryWriter &writer, const Character &value)
{
    writeValue(writer, value.name);
    writeValue(writer, value.role);
    writeValue(writer, value.className);
    writeValue(writer, value.portraitTextureName);
    writeValue(writer, value.portraitPictureId);
    writeValue(writer, value.portraitState);
    writeValue(writer, value.portraitElapsedTicks);
    writeValue(writer, value.portraitDurationTicks);
    writeValue(writer, value.portraitSequenceCounter);
    writeValue(writer, value.portraitImageIndex);
    writeValue(writer, value.rosterId);
    writeValue(writer, value.characterDataId);
    writeValue(writer, value.voiceId);
    writeValue(writer, value.birthYear);
    writeValue(writer, value.sexId);
    writeValue(writer, value.raceId);
    writeValue(writer, value.experience);
    writeValue(writer, value.level);
    writeValue(writer, value.skillPoints);
    writeValue(writer, value.might);
    writeValue(writer, value.intellect);
    writeValue(writer, value.personality);
    writeValue(writer, value.endurance);
    writeValue(writer, value.speed);
    writeValue(writer, value.accuracy);
    writeValue(writer, value.luck);
    writeValue(writer, value.maxHealth);
    writeValue(writer, value.health);
    writeValue(writer, value.maxSpellPoints);
    writeValue(writer, value.spellPoints);
    writeValue(writer, value.quickSpellName);
    writeValue(writer, value.knownSpellIds);
    writeValue(writer, value.baseResistances);
    writeValue(writer, value.permanentBonuses);
    writeValue(writer, value.temporaryEventBonuses);
    writeValue(writer, value.magicalBonuses);
    writeValue(writer, value.permanentImmunities);
    writeValue(writer, value.magicalImmunities);
    writeValue(writer, value.permanentConditionImmunities);
    writeValue(writer, value.magicalConditionImmunities);
    writeValue(writer, value.equipment);
    writeValue(writer, value.equipmentRuntime);
    writeValue(writer, value.conditions);
    writeValue(writer, value.conditionStartGameMinutes);
    writeValue(writer, value.skills);
    writeValue(writer, value.awards);
    writeValue(writer, value.eventVariables);
    writeValue(writer, value.recoverySecondsRemaining);
    writeValue(writer, value.armorClassModifier);
    writeValue(writer, value.levelModifier);
    writeValue(writer, value.ageModifier);
    writeValue(writer, value.playerBits);
    writeValue(writer, value.npcs2);
    writeValue(writer, value.healthRegenAccumulator);
    writeValue(writer, value.spellRegenAccumulator);
    writeValue(writer, value.lloydsBeacons);
    writeValue(writer, value.inventory);
    writeValue(writer, value.timedPrimaryStatBonuses);
    writeValue(writer, value.techPoints);
    writeValue(writer, value.rulesetState);
    writeValue(writer, value.extraQuickSpellNames);
    writeValue(writer, value.quickItemSlots);
    writeValue(writer, value.actionBar);
    writeValue(writer, value.spellbookSchool);
    writeValue(writer, value.implants);
    writeValue(writer, value.conditionExpireGameMinutes);
    writeValue(writer, value.statsMemberId);
    writeValue(writer, value.battleOrders);
    writeValue(writer, value.battleOrderFallback);
    writeValue(writer, value.upkeepOrders);
    writeValue(writer, value.talentRanks);
    writeValue(writer, value.talentState);
    writeValue(writer, value.armageddonCastsToday);
    writeValue(writer, value.timeStopCastsToday);
    writeValue(writer, value.dailySpellDay);
    writeValue(writer, value.spellCooldowns);
    writeValue(writer, value.spiritLinkSeconds);
    writeValue(writer, value.spiritLinkPercent);
    writeValue(writer, value.lastSummonedPetKind);
    writeValue(writer, value.greaterSummoningSpent);
    writeValue(writer, value.classResource);
    writeValue(writer, value.classAbilities.cleaveBlows);
    writeValue(writer, value.classAbilities.thunderRuneSeconds);
    writeValue(writer, value.classAbilities.frenzySeconds);
    writeValue(writer, value.classAbilities.frenzyTotalSeconds);
    writeValue(writer, value.classAbilities.frenzyBar);
    writeValue(writer, value.classAbilities.frenzyKillSeconds);
    writeValue(writer, value.classAbilities.whirlwindSpinsLeft);
    writeValue(writer, value.classAbilities.whirlwindSeconds);
    writeValue(writer, value.classAbilities.enrageSeconds);
    writeValue(writer, value.classAbilities.enragePercent);
}

// Saves before SaveVersionWideExperience hold a character's experience in 32 bits.
bool readCharacterExperience(BinaryReader &reader, uint64_t &experience)
{
    if (reader.version() >= SaveVersionWideExperience)
    {
        return readValue(reader, experience);
    }

    uint32_t narrowExperience = 0;

    if (!readValue(reader, narrowExperience))
    {
        return false;
    }

    experience = narrowExperience;
    return true;
}

}

void migrateThunderBoltRunesPage(Character &value)
{
    // The rows before: 158 Fire Rune, 159 Thunderclap, 160 Thunder Rune; now 158 Thunder Rune, 159 Thunder Bolt, 160
    // Thunderclap. Orders name their spell, so only Fire Rune's go; cooldowns name its id.
    constexpr uint32_t OldFireRune = 158;
    constexpr uint32_t OldThunderclap = 159;
    constexpr uint32_t OldThunderRune = 160;
    const auto fireRuneOrder = [](const BattleOrder &order)
    {
        return order.kind == BattleOrderKind::Spell && order.spellName == "Fire Rune";
    };
    std::erase_if(value.battleOrders, fireRuneOrder);
    std::erase_if(value.upkeepOrders, fireRuneOrder);
    std::erase_if(value.spellCooldowns, [](const SpellCooldown &cooldown) { return cooldown.spellId == OldFireRune; });

    for (SpellCooldown &cooldown : value.spellCooldowns)
    {
        if (cooldown.spellId == OldThunderRune)
        {
            cooldown.spellId = spellIdValue(SpellId::RunesThunderRune);
        }
        else if (cooldown.spellId == OldThunderclap)
        {
            cooldown.spellId = spellIdValue(SpellId::RunesThunderclap);
        }
    }
}

namespace
{

// Power Shot replaced Pinning Shot in the archery tree (2026-11-16): the ranks spent on it, and its running cooldown,
// carry over.
void migratePinningShot(Character &value)
{
    if (const auto rank = value.talentRanks.find("pinning_shot"); rank != value.talentRanks.end())
    {
        value.talentRanks["power_shot"] = rank->second;
        value.talentRanks.erase(rank);
    }

    if (const auto cooldown = value.talentState.cooldownSeconds.find("pinning_shot");
        cooldown != value.talentState.cooldownSeconds.end())
    {
        value.talentState.cooldownSeconds["power_shot"] = cooldown->second;
        value.talentState.cooldownSeconds.erase(cooldown);
    }
}

// Conditioning replaced Weapon Training, Marksman and Attunement (2026-11-16): their ranks go, so their points are free
// to spend again. The action bar keeps talents by their place in the table, and the three left the shipped table at
// places 0, 6 and 12 (of 19): a talent key after them moves up by one for each of them before it. They were passives,
// which the bar never holds, so a key on one of them is emptied.
void migrateRemovedTalents(Character &value)
{
    for (const char *pId : {"weapon_training", "marksman", "attunement"})
    {
        value.talentRanks.erase(pId);
    }

    constexpr std::array<uint32_t, 3> RemovedPlaces = {0, 6, 12};

    for (ActionBarSlot &slot : value.actionBar)
    {
        if (slot.kind != ActionBarSlotKind::Talent)
        {
            continue;
        }

        if (std::find(RemovedPlaces.begin(), RemovedPlaces.end(), slot.id) != RemovedPlaces.end())
        {
            slot = {};
            continue;
        }

        slot.id -= uint32_t(std::count_if(RemovedPlaces.begin(), RemovedPlaces.end(),
            [&slot](uint32_t place) { return place < slot.id; }));
    }
}

// The solo archetypes (2026-11-18): one path a character. Shield Wall and Resolve are gone (their points return), and a
// character with ranks in two or three of Arms, Archery and Arcana keeps the path with the most ranks (the first of
// them on a tie); the other paths' ranks return as points. Onslaught moved to the Any tree and keeps its ranks. The
// action bar keeps talents by their place in the table: a key on a talent the character no longer has is emptied
// (Shield Wall's place is Challenge's now, Resolve's Arcane Ward's; the other places kept their talents).
void migrateTalentPaths(Character &value)
{
    struct OldTalent
    {
        const char *pId;
        // 0 Arms, 1 Archery, 2 Arcana; -1 the Any tree, -2 removed.
        int path;
    };
    // The table as it shipped up to save 196, by place.
    constexpr std::array<OldTalent, 19> OldTable = {{{"cleave", 0}, {"sweeping_blows", 0}, {"onslaught", -1},
        {"charge", 0}, {"shield_wall", -2}, {"multishot", 1}, {"piercing_arrows", 1}, {"power_shot", 1},
        {"steady_aim", 1}, {"quickfoot", 1}, {"blink", 2}, {"spell_surge", 2}, {"resolve", -2}, {"overload", 2},
        {"binding_circle", 2}, {"bloodthirst", -1}, {"conditioning", -1}, {"spell_suppression", -1},
        {"manathirst", -1}}};
    std::array<int, 3> pathRanks = {};

    for (const OldTalent &talent : OldTable)
    {
        const auto rank = value.talentRanks.find(talent.pId);

        if (talent.path >= 0 && rank != value.talentRanks.end())
        {
            pathRanks[size_t(talent.path)] += rank->second;
        }
    }

    const int kept = int(std::max_element(pathRanks.begin(), pathRanks.end()) - pathRanks.begin());

    for (const OldTalent &talent : OldTable)
    {
        if (talent.path == -2 || (talent.path >= 0 && talent.path != kept))
        {
            value.talentRanks.erase(talent.pId);
            value.talentState.cooldownSeconds.erase(talent.pId);
        }
    }

    for (ActionBarSlot &slot : value.actionBar)
    {
        if (slot.kind == ActionBarSlotKind::Talent
            && (slot.id >= OldTable.size() || !value.talentRanks.contains(OldTable[slot.id].pId)))
        {
            slot = {};
        }
    }
}

// Talent ranks before SaveVersionWideTalentRanks: one byte each.
bool readNarrowTalentRanks(BinaryReader &reader, std::unordered_map<std::string, uint16_t> &ranks)
{
    std::unordered_map<std::string, uint8_t> narrow;

    if (!readValue(reader, narrow))
    {
        return false;
    }

    ranks.clear();

    for (const auto &[id, rank] : narrow)
    {
        ranks[id] = rank;
    }

    return true;
}

// Six items since SaveVersionImplantEvolution, six item ids since SaveVersionImplantSockets (loaded as items with no
// kills); the four positional sockets of versions 134-203 are dropped (Hesper's October stage: their ids now name other
// items), so such a save loads with empty sockets.
bool readCharacterImplants(BinaryReader &reader, std::array<InventoryItem, ImplantSocketCount> &implants)
{
    implants = {};

    if (reader.version() >= SaveVersionImplantEvolution)
    {
        return readValue(reader, implants);
    }

    if (reader.version() >= SaveVersionImplantSockets)
    {
        std::array<uint32_t, ImplantSocketCount> itemIds = {};

        if (!readValue(reader, itemIds))
        {
            return false;
        }

        for (size_t socket = 0; socket < ImplantSocketCount; ++socket)
        {
            implants[socket].objectDescriptionId = itemIds[socket];
        }

        return true;
    }

    std::array<uint32_t, 4> positional = {};

    if (!readValue(reader, positional))
    {
        return false;
    }

    if (std::any_of(positional.begin(), positional.end(), [](uint32_t itemId) { return itemId != 0; }))
    {
        std::cerr << "Save: dropped implants of the four-socket layout (version " << reader.version() << ")\n";
    }

    return true;
}

bool readValue(BinaryReader &reader, Character &value)
{
    // Before battle orders the attack spell sat after the quick spell.
    std::string legacyAttackSpellName;
    // Versions 220 and 221 kept Fire Rune's seconds (SaveVersionThunderBolt), 221 and 222 Whirlwind's bar
    // (SaveVersionEnrage).
    float legacyFireRuneSeconds = 0.0f;
    float legacyWhirlwindBar = 0.0f;
    const bool read = readValue(reader, value.name)
        && readValue(reader, value.role)
        && readValue(reader, value.className)
        && readValue(reader, value.portraitTextureName)
        && readValue(reader, value.portraitPictureId)
        && readValue(reader, value.portraitState)
        && readValue(reader, value.portraitElapsedTicks)
        && readValue(reader, value.portraitDurationTicks)
        && readValue(reader, value.portraitSequenceCounter)
        && readValue(reader, value.portraitImageIndex)
        && readValue(reader, value.rosterId)
        && readValue(reader, value.characterDataId)
        && readValue(reader, value.voiceId)
        && readValue(reader, value.birthYear)
        && readValue(reader, value.sexId)
        && readValue(reader, value.raceId)
        && readCharacterExperience(reader, value.experience)
        && readValue(reader, value.level)
        && readValue(reader, value.skillPoints)
        && readValue(reader, value.might)
        && readValue(reader, value.intellect)
        && readValue(reader, value.personality)
        && readValue(reader, value.endurance)
        && readValue(reader, value.speed)
        && readValue(reader, value.accuracy)
        && readValue(reader, value.luck)
        && readValue(reader, value.maxHealth)
        && readValue(reader, value.health)
        && readValue(reader, value.maxSpellPoints)
        && readValue(reader, value.spellPoints)
        && readValue(reader, value.quickSpellName)
        && (reader.version() < SaveVersionAttackSpell || reader.version() >= SaveVersionBattleOrders
            || readValue(reader, legacyAttackSpellName))
        && readValue(reader, value.knownSpellIds)
        && readValue(reader, value.baseResistances)
        && readValue(reader, value.permanentBonuses)
        && (reader.version() < SaveVersionTemporaryEventBonuses
            || readValue(reader, value.temporaryEventBonuses))
        && readValue(reader, value.magicalBonuses)
        && readValue(reader, value.permanentImmunities)
        && readValue(reader, value.magicalImmunities)
        && readValue(reader, value.permanentConditionImmunities)
        && readValue(reader, value.magicalConditionImmunities)
        && readValue(reader, value.equipment)
        && readValue(reader, value.equipmentRuntime)
        && readValue(reader, value.conditions)
        && (reader.version() < SaveVersionCharacterConditionStartTimes
            || readValue(reader, value.conditionStartGameMinutes))
        && readValue(reader, value.skills)
        && readValue(reader, value.awards)
        && readValue(reader, value.eventVariables)
        && readValue(reader, value.recoverySecondsRemaining)
        && readValue(reader, value.armorClassModifier)
        && readValue(reader, value.levelModifier)
        && readValue(reader, value.ageModifier)
        && readValue(reader, value.playerBits)
        && readValue(reader, value.npcs2)
        && readValue(reader, value.healthRegenAccumulator)
        && readValue(reader, value.spellRegenAccumulator)
        && readValue(reader, value.lloydsBeacons)
        && readValue(reader, value.inventory)
        && (reader.version() < SaveVersionTimedPrimaryStatBonuses
            || readValue(reader, value.timedPrimaryStatBonuses))
        && (reader.version() < SaveVersionCharacterTechPoints || readValue(reader, value.techPoints))
        && (reader.version() < SaveVersionCharacterRulesetState || readValue(reader, value.rulesetState))
        && (reader.version() < SaveVersionExtraQuickSpells || readValue(reader, value.extraQuickSpellNames))
        && (reader.version() < SaveVersionQuickItemSlots || readValue(reader, value.quickItemSlots))
        && (reader.version() < SaveVersionSoloRun || readValue(reader, value.actionBar))
        && (reader.version() < SaveVersionSpellbookSchool || readValue(reader, value.spellbookSchool))
        && (reader.version() < SaveVersionCharacterImplants || readCharacterImplants(reader, value.implants))
        && (reader.version() < SaveVersionConditionExpiry || readValue(reader, value.conditionExpireGameMinutes))
        && (reader.version() < SaveVersionPlaythroughStatistics || readValue(reader, value.statsMemberId))
        && (reader.version() < SaveVersionBattleOrders || readValue(reader, value.battleOrders))
        && (reader.version() < SaveVersionBattleOrders || readValue(reader, value.battleOrderFallback))
        && (reader.version() < SaveVersionUpkeepOrders || readValue(reader, value.upkeepOrders))
        && (reader.version() < SaveVersionSoloTalents
            || (reader.version() < SaveVersionWideTalentRanks ? readNarrowTalentRanks(reader, value.talentRanks)
                                                               : readValue(reader, value.talentRanks)))
        && (reader.version() < SaveVersionSoloTalentState || readValue(reader, value.talentState))
        && (reader.version() < SaveVersionArcaneTimeStop
            || (readValue(reader, value.armageddonCastsToday) && readValue(reader, value.timeStopCastsToday)
                && readValue(reader, value.dailySpellDay)))
        && (reader.version() < SaveVersionSpellCooldowns || readValue(reader, value.spellCooldowns))
        && (reader.version() < SaveVersionSummoningSpells
            || (readValue(reader, value.spiritLinkSeconds) && readValue(reader, value.spiritLinkPercent)
                && readValue(reader, value.lastSummonedPetKind) && readValue(reader, value.greaterSummoningSpent)))
        && (reader.version() < SaveVersionClassResources || readValue(reader, value.classResource))
        && (reader.version() < SaveVersionClassAbilities
            || (readValue(reader, value.classAbilities.cleaveBlows)
                && (reader.version() >= SaveVersionThunderBolt || readValue(reader, legacyFireRuneSeconds))
                && readValue(reader, value.classAbilities.thunderRuneSeconds)
                && readValue(reader, value.classAbilities.frenzySeconds)
                && readValue(reader, value.classAbilities.frenzyTotalSeconds)
                && readValue(reader, value.classAbilities.frenzyBar)
                && readValue(reader, value.classAbilities.frenzyKillSeconds)))
        && (reader.version() < SaveVersionWhirlwind
            || (readValue(reader, value.classAbilities.whirlwindSpinsLeft)
                && readValue(reader, value.classAbilities.whirlwindSeconds)
                && (reader.version() >= SaveVersionEnrage || readValue(reader, legacyWhirlwindBar))))
        && (reader.version() < SaveVersionEnrage
            || (readValue(reader, value.classAbilities.enrageSeconds)
                && readValue(reader, value.classAbilities.enragePercent)));

    // Older mercenaries had no birth year. Use the new-party year so reloading never rerolls their age.
    if (read && value.birthYear == 0 && generatedMercenaryNpcIdForRosterId(value.rosterId) != 0)
    {
        value.birthYear = 1150;
    }

    if (read && reader.version() < SaveVersionBattleOrders)
    {
        setAttackSpell(legacyAttackSpellName, value.battleOrders, value.battleOrderFallback);
    }

    if (read && reader.version() < SaveVersionTalentOrders)
    {
        migratePinningShot(value);
    }

    if (read && reader.version() < SaveVersionWideTalentRanks)
    {
        migrateRemovedTalents(value);
    }

    if (read && reader.version() < SaveVersionSoloArchetypes)
    {
        migrateTalentPaths(value);
    }

    if (read && reader.version() >= SaveVersionClassAbilities && reader.version() < SaveVersionThunderBolt)
    {
        migrateThunderBoltRunesPage(value);
    }

    return read;
}

void writeValue(BinaryWriter &writer, const PartyBuffState &value)
{
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.spellId);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.power);
    writeValue(writer, value.casterMemberIndex);
    writeValue(writer, value.displaySpellId);
}

bool readValue(BinaryReader &reader, PartyBuffState &value)
{
    return readValue(reader, value.remainingSeconds)
        && readValue(reader, value.spellId)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.power)
        && readValue(reader, value.casterMemberIndex)
        && (reader.version() < SaveVersionBuffDisplaySpell || readValue(reader, value.displaySpellId));
}

void writeValue(BinaryWriter &writer, const CharacterBuffState &value)
{
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.periodicAccumulatorSeconds);
    writeValue(writer, value.spellId);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.power);
    writeValue(writer, value.casterMemberIndex);
    writeValue(writer, value.displaySpellId);
}

bool readValue(BinaryReader &reader, CharacterBuffState &value)
{
    return readValue(reader, value.remainingSeconds)
        && readValue(reader, value.periodicAccumulatorSeconds)
        && readValue(reader, value.spellId)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.power)
        && readValue(reader, value.casterMemberIndex)
        && (reader.version() < SaveVersionBuffDisplaySpell || readValue(reader, value.displaySpellId));
}

void writeValue(BinaryWriter &writer, const CampaignState::HouseStockState &value)
{
    writeValue(writer, value.houseId);
    writeValue(writer, value.nextRefreshGameMinutes);
    writeValue(writer, value.refreshSequence);
    writeValue(writer, value.standardStock);
    writeValue(writer, value.specialStock);
    writeValue(writer, value.spellbookStock);
    writeValue(writer, value.generationVersion);
}

bool readValue(BinaryReader &reader, CampaignState::HouseStockState &value)
{
    const bool read = readValue(reader, value.houseId)
        && readValue(reader, value.nextRefreshGameMinutes)
        && readValue(reader, value.refreshSequence)
        && readValue(reader, value.standardStock)
        && readValue(reader, value.specialStock)
        && readValue(reader, value.spellbookStock)
        && (reader.version() < SaveVersionVendorStockGeneration
            || readValue(reader, value.generationVersion));

    // A guild's single mixed shelf has no school shelves to keep: the guild restocks on the next visit.
    const bool guildStock = std::any_of(value.spellbookStock.begin(), value.spellbookStock.end(),
        [](const InventoryItem &item)
        {
            return item.objectDescriptionId != 0;
        });

    if (read && reader.version() < SaveVersionGuildSchoolShelves && guildStock)
    {
        value.standardStock.clear();
        value.specialStock.clear();
        value.spellbookStock.clear();
    }

    return read;
}

void writeValue(BinaryWriter &writer, const AdventurersInnMember &value)
{
    writeValue(writer, value.character);
    writeValue(writer, value.portraitPictureId);
}

bool readValue(BinaryReader &reader, AdventurersInnMember &value)
{
    return readValue(reader, value.character)
        && readValue(reader, value.portraitPictureId);
}

void writeValue(BinaryWriter &writer, const JournalMapNote &value)
{
    writeValue(writer, value.id);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.mapFileName);
    writeValue(writer, value.text);
    writeValue(writer, value.listedWithTrainerNotes);
    writeValue(writer, value.personal);
}

bool readValue(BinaryReader &reader, JournalMapNote &value)
{
    return readValue(reader, value.id)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.mapFileName)
        && readValue(reader, value.text)
        && readValue(reader, value.listedWithTrainerNotes)
        && (reader.version() < SaveVersionPersonalMapNotes || readValue(reader, value.personal));
}

void writeValue(BinaryWriter &writer, const Party::QuestMark &value)
{
    writeValue(writer, value.bookmarked);
    writeValue(writer, value.note);
}

bool readValue(BinaryReader &reader, Party::QuestMark &value)
{
    return readValue(reader, value.bookmarked) && readValue(reader, value.note);
}

void writeValue(BinaryWriter &writer, const WorldCompletionRecord &value)
{
    writeValue(writer, value.certificateId);
    writeValue(writer, value.gameMinutes);
    writeValue(writer, value.score);
    writeValue(writer, value.completedAtUnixSeconds);
    writeValue(writer, value.timed);
}

bool readValue(BinaryReader &reader, WorldCompletionRecord &value)
{
    return readValue(reader, value.certificateId)
        && readValue(reader, value.gameMinutes)
        && readValue(reader, value.score)
        && readValue(reader, value.completedAtUnixSeconds)
        && readValue(reader, value.timed);
}

// The party's pouches, in ItemPouch order: the crafting and alchemy pouches since version 192, the quest pouch since
// 193.
bool readPouches(BinaryReader &reader, Party::Snapshot &value)
{
    if (reader.version() < SaveVersionMawPouches)
    {
        return true;
    }

    for (ItemPouch pouch : {ItemPouch::Crafting, ItemPouch::Alchemy})
    {
        if (!readValue(reader, value.pouches[size_t(pouch)]))
        {
            return false;
        }
    }

    // The quest pouch is the campaign's.
    return reader.version() < SaveVersionMawQuestPouch || readValue(reader, value.campaign.questPouch);
}

bool readWorldCompletions(BinaryReader &reader, Party::Snapshot &value)
{
    if (reader.version() < SaveVersionWorldCompletions)
    {
        value.campaign.worldCompletionsUntracked = true;
        return true;
    }

    return readValue(reader, value.campaign.worldCompletions)
        && readValue(reader, value.campaign.worldCompletionsUntracked);
}

// Older saves store only the character buffs that existed before the potion buffs.
bool readPartyBuffs(BinaryReader &reader, std::array<PartyBuffState, PartyBuffCount> &partyBuffs)
{
    const size_t storedCount = reader.version() < SaveVersionFleetFootBuff ? size_t(PartyBuffId::FleetFoot)
        : reader.version() < SaveVersionImplantSockets                       ? size_t(PartyBuffId::LavaWalk)
        : reader.version() < SaveVersionRestoredSpells                      ? size_t(PartyBuffId::GuardianAngel)
                                                                              : PartyBuffCount;

    for (size_t buffIndex = 0; buffIndex < storedCount; ++buffIndex)
    {
        if (!readValue(reader, partyBuffs[buffIndex]))
        {
            return false;
        }
    }

    return true;
}

bool readCharacterBuffs(
    BinaryReader &reader,
    std::array<std::array<CharacterBuffState, CharacterBuffCount>, Party::MaxMembers> &characterBuffs)
{
    const size_t storedCount =
        reader.version() < SaveVersionPotionCharacterBuffs ? LegacyCharacterBuffCount : CharacterBuffCount;

    const size_t storedMembers =
        reader.version() < SaveVersionPartyOfSix ? PartyOfFiveBuffRows : characterBuffs.size();

    for (size_t memberIndex = 0; memberIndex < storedMembers; ++memberIndex)
    {
        for (size_t buffIndex = 0; buffIndex < storedCount; ++buffIndex)
        {
            if (!readValue(reader, characterBuffs[memberIndex][buffIndex]))
            {
                return false;
            }
        }
    }

    return true;
}

void writeValue(BinaryWriter &writer, const Mm9PartyHireling &value)
{
    writeValue(writer, value.rudeId);
    writeValue(writer, value.kind);
    writeValue(writer, value.character);
    writeValue(writer, value.buffs);
    writeValue(writer, value.hireDay);
    writeValue(writer, value.nextWageGameMinutes);
    writeValue(writer, value.serviceReadyGameMinutes);
    writeValue(writer, value.formationCell);
}

bool readValue(BinaryReader &reader, Mm9PartyHireling &value)
{
    return readValue(reader, value.rudeId)
        && readValue(reader, value.kind)
        && readValue(reader, value.character)
        && readValue(reader, value.buffs)
        && readValue(reader, value.hireDay)
        && readValue(reader, value.nextWageGameMinutes)
        && readValue(reader, value.serviceReadyGameMinutes)
        && readValue(reader, value.formationCell);
}

void writeValue(BinaryWriter &writer, const SummonedPet &value)
{
    writeValue(writer, value.ownerMemberIndex);
    writeValue(writer, value.ownerPlayer);
    writeValue(writer, value.kind);
    writeValue(writer, value.monsterId);
    writeValue(writer, value.currentHp);
    writeValue(writer, value.maxHp);
    writeValue(writer, value.damage);
    writeValue(writer, value.armorClass);
    writeValue(writer, value.level);
    writeValue(writer, value.reservedPercent);
    writeValue(writer, value.role);
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.wardHp);
    writeValue(writer, value.wardSeconds);
    writeValue(writer, value.empowerSeconds);
    writeValue(writer, value.empowerPercent);
}

bool readValue(BinaryReader &reader, SummonedPet &value)
{
    return readValue(reader, value.ownerMemberIndex)
        && readValue(reader, value.ownerPlayer)
        && readValue(reader, value.kind)
        && readValue(reader, value.monsterId)
        && readValue(reader, value.currentHp)
        && readValue(reader, value.maxHp)
        && readValue(reader, value.damage)
        && readValue(reader, value.armorClass)
        && readValue(reader, value.level)
        && readValue(reader, value.reservedPercent)
        && (reader.version() < SaveVersionSummoningSpells
            || (readValue(reader, value.role) && readValue(reader, value.remainingSeconds)
                && readValue(reader, value.wardHp) && readValue(reader, value.wardSeconds)
                && readValue(reader, value.empowerSeconds) && readValue(reader, value.empowerPercent)));
}

// Hirelings saved before SaveVersionMm9Formation had primary stats of 0, which the shared formulas read as penalties.
bool migrateMm9HirelingStats(const BinaryReader &reader, Party::Snapshot &value)
{
    if (reader.version() >= SaveVersionMm9Formation)
    {
        return true;
    }

    for (Mm9PartyHireling &hireling : value.mm9Hirelings)
    {
        Character &character = hireling.character;
        character.might = Party::Mm9HirelingPrimaryStat;
        character.intellect = Party::Mm9HirelingPrimaryStat;
        character.personality = Party::Mm9HirelingPrimaryStat;
        character.endurance = Party::Mm9HirelingPrimaryStat;
        character.speed = Party::Mm9HirelingPrimaryStat;
        character.accuracy = Party::Mm9HirelingPrimaryStat;
        character.luck = Party::Mm9HirelingPrimaryStat;
    }

    return true;
}

void writeValue(BinaryWriter &writer, const Party::Snapshot &value)
{
    writeValue(writer, value.members);
    writeValue(writer, value.adventurersInnMembers);
    writeValue(writer, value.activeMemberIndex);
    writeValue(writer, value.partyBuffs);
    writeValue(writer, value.characterBuffs);
    writeValue(writer, value.gold);
    writeValue(writer, value.bankGold);
    writeValue(writer, value.food);
    writeValue(writer, value.fineGold);
    writeValue(writer, value.waterDamageTicks);
    writeValue(writer, value.burningDamageTicks);
    writeValue(writer, value.splashCount);
    writeValue(writer, value.landingSoundCount);
    writeValue(writer, value.hardLandingSoundCount);
    writeValue(writer, value.monsterTargetSelectionCounter);
    writeValue(writer, value.campaign.houseStockSeed);
    writeValue(writer, value.itemEffectElapsedGameSeconds);
    writeValue(writer, value.itemWeeklyEffectSequence);
    writeValue(writer, value.lastFallDamageDistance);
    writeValue(writer, value.campaign.foundArtifactItems);
    writeValue(writer, value.campaign.arcomageWonHouseIds);
    writeValue(writer, value.arcomageWinCount);
    writeValue(writer, value.arcomageLossCount);
    writeValue(writer, value.campaign.houseStockStates);
    writeValue(writer, value.everOwnedItemIds);
    writeValue(writer, value.campaign.continentReputations);
    writeValue(writer, value.campaign.questBits);
    writeValue(writer, value.campaign.autonotes);
    writeValue(writer, value.campaign.historyEventTimesByContinent);
    writeValue(writer, value.campaign.journalMapNotes);
    writeValue(writer, value.campaign.eventVariables);
    writeValue(writer, value.campaign.npcTopicOverrides);
    writeValue(writer, value.campaign.npcGroupNews);
    writeValue(writer, value.campaign.npcGreetingOverrides);
    writeValue(writer, value.campaign.npcGreetingDisplayCounts);
    writeValue(writer, value.campaign.npcHouseOverrides);
    writeValue(writer, value.campaign.npcItemOverrides);
    writeValue(writer, value.campaign.unavailableNpcIds);
    writeValue(writer, value.hiredNpcFollowers);
    writeValue(writer, value.explosiveMixes);
    writeValue(writer, value.daysWithoutRest);
    writeValue(writer, value.awakeDayIndex);
    writeValue(writer, value.campaign.worldCompletions);
    writeValue(writer, value.campaign.worldCompletionsUntracked);
    writeValue(writer, value.chosenMm9RudeRows);
    writeValue(writer, value.teacherLedgers);
    writeValue(writer, value.mm9Hirelings);
    writeValue(writer, value.memberFormationCells);
    writeValue(writer, value.lastOutdoorMapFileName);
    writeValue(writer, value.campaign.lastTemple);

    writeValue(writer, value.pouches[size_t(ItemPouch::Crafting)]);
    writeValue(writer, value.pouches[size_t(ItemPouch::Alchemy)]);
    writeValue(writer, value.campaign.questPouch);
    writeValue(writer, value.waitingGivenItems);
    writeValue(writer, value.pouches[size_t(ItemPouch::Loot)]);
    writeValue(writer, value.summonedPets);
    writeValue(writer, value.petMode);
    writeValue(writer, value.campaign.clearedQuestBits);
    writeValue(writer, value.campaign.questHistoryUntracked);
    writeValue(writer, value.questMarks);
    writeValue(writer, value.campaign.sharedPouch);
}

bool readQuestHistory(BinaryReader &reader, Party::Snapshot &value)
{
    if (reader.version() < SaveVersionQuestHistory)
    {
        value.campaign.questHistoryUntracked = true;
        return true;
    }

    return readValue(reader, value.campaign.clearedQuestBits)
        && readValue(reader, value.campaign.questHistoryUntracked)
        && readValue(reader, value.questMarks);
}

bool readValue(BinaryReader &reader, Party::Snapshot &value)
{
    // The party's per-member state (characterBuffs) has room for MaxMembers: a save with more is refused.
    return readValue(reader, value.members)
        && value.members.size() <= Party::MaxMembers
        && readValue(reader, value.adventurersInnMembers)
        && readValue(reader, value.activeMemberIndex)
        && readPartyBuffs(reader, value.partyBuffs)
        && readCharacterBuffs(reader, value.characterBuffs)
        && readValue(reader, value.gold)
        && readValue(reader, value.bankGold)
        && readValue(reader, value.food)
        && (reader.version() < SaveVersionPartyFineGold || readValue(reader, value.fineGold))
        && readValue(reader, value.waterDamageTicks)
        && readValue(reader, value.burningDamageTicks)
        && readValue(reader, value.splashCount)
        && readValue(reader, value.landingSoundCount)
        && readValue(reader, value.hardLandingSoundCount)
        && readValue(reader, value.monsterTargetSelectionCounter)
        && readValue(reader, value.campaign.houseStockSeed)
        && (reader.version() < SaveVersionItemWeeklyEffects
            || readValue(reader, value.itemEffectElapsedGameSeconds))
        && (reader.version() < SaveVersionItemWeeklyEffects
            || readValue(reader, value.itemWeeklyEffectSequence))
        && readValue(reader, value.lastFallDamageDistance)
        && readValue(reader, value.campaign.foundArtifactItems)
        && readValue(reader, value.campaign.arcomageWonHouseIds)
        && readValue(reader, value.arcomageWinCount)
        && readValue(reader, value.arcomageLossCount)
        && readValue(reader, value.campaign.houseStockStates)
        && (reader.version() < SaveVersionPartyEverOwnedItems || readValue(reader, value.everOwnedItemIds))
        && (reader.version() < SaveVersionPartyContinentReputations
            || readValue(reader, value.campaign.continentReputations))
        && readValue(reader, value.campaign.questBits)
        && (reader.version() < SaveVersionPartyAutonotes || readValue(reader, value.campaign.autonotes))
        && (reader.version() < SaveVersionPartyHistory
            || readValue(reader, value.campaign.historyEventTimesByContinent))
        && (reader.version() < SaveVersionPartyJournalMapNotes || readValue(reader, value.campaign.journalMapNotes))
        && readValue(reader, value.campaign.eventVariables)
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcTopicOverrides))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcGroupNews))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcGreetingOverrides))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcGreetingDisplayCounts))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcHouseOverrides))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.npcItemOverrides))
        && (reader.version() < SaveVersionGlobalNpcState || readValue(reader, value.campaign.unavailableNpcIds))
        && (reader.version() < SaveVersionPartyHiredNpcFollowers || readValue(reader, value.hiredNpcFollowers))
        && (reader.version() < SaveVersionPartyExplosiveMixes || readValue(reader, value.explosiveMixes))
        && (reader.version() < SaveVersionPartyDaysWithoutRest || readValue(reader, value.daysWithoutRest))
        && (reader.version() < SaveVersionPartyDaysWithoutRest || readValue(reader, value.awakeDayIndex))
        && readWorldCompletions(reader, value)
        && (reader.version() < SaveVersionChosenMm9RudeRows || readValue(reader, value.chosenMm9RudeRows))
        && (reader.version() < SaveVersionTeacherLedgers || readValue(reader, value.teacherLedgers))
        && (reader.version() < SaveVersionMm9Hirelings || readValue(reader, value.mm9Hirelings))
        && (reader.version() < SaveVersionMm9Formation || readValue(reader, value.memberFormationCells))
        && (reader.version() < SaveVersionLastOutdoorMap || readValue(reader, value.lastOutdoorMapFileName))
        && (reader.version() < SaveVersionLastTemple || readValue(reader, value.campaign.lastTemple))
        && readPouches(reader, value)
        && (reader.version() < SaveVersionWaitingGivenItems || readValue(reader, value.waitingGivenItems))
        && (reader.version() < SaveVersionLootPouch || readValue(reader, value.pouches[size_t(ItemPouch::Loot)]))
        && (reader.version() < SaveVersionSummonerPets
            || (readValue(reader, value.summonedPets) && readValue(reader, value.petMode)))
        && readQuestHistory(reader, value)
        && (reader.version() < SaveVersionSharedPouch || readValue(reader, value.campaign.sharedPouch))
        && migrateMm9HirelingStats(reader, value);
}

void writeValue(BinaryWriter &writer, const OutdoorMoveState &value)
{
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.footZ);
    writeValue(writer, value.verticalVelocity);
    writeValue(writer, value.supportKind);
    writeValue(writer, value.supportBModelIndex);
    writeValue(writer, value.supportFaceIndex);
    writeValue(writer, value.supportIsFluid);
    writeValue(writer, value.supportOnWater);
    writeValue(writer, value.supportOnBurning);
    writeValue(writer, value.airborne);
    writeValue(writer, value.landedThisFrame);
    writeValue(writer, value.fallStartZ);
    writeValue(writer, value.fallDistance);
}

bool readValue(BinaryReader &reader, OutdoorMoveState &value)
{
    return readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.footZ)
        && readValue(reader, value.verticalVelocity)
        && readValue(reader, value.supportKind)
        && readValue(reader, value.supportBModelIndex)
        && readValue(reader, value.supportFaceIndex)
        && readValue(reader, value.supportIsFluid)
        && readValue(reader, value.supportOnWater)
        && readValue(reader, value.supportOnBurning)
        && readValue(reader, value.airborne)
        && readValue(reader, value.landedThisFrame)
        && readValue(reader, value.fallStartZ)
        && readValue(reader, value.fallDistance);
}

void writeValue(BinaryWriter &writer, const IndoorMoveState &value)
{
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.footZ);
    writeValue(writer, value.eyeHeight);
    writeValue(writer, value.verticalVelocity);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.eyeSectorId);
    writeValue(writer, value.supportFaceIndex);
    writeValue(writer, value.grounded);
}

bool readValue(BinaryReader &reader, IndoorMoveState &value)
{
    return readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.footZ)
        && readValue(reader, value.eyeHeight)
        && readValue(reader, value.verticalVelocity)
        && readValue(reader, value.sectorId)
        && readValue(reader, value.eyeSectorId)
        && readValue(reader, value.supportFaceIndex)
        && readValue(reader, value.grounded);
}

void writeValue(BinaryWriter &writer, const OutdoorPartyMovementState &value)
{
    writeValue(writer, value.running);
    writeValue(writer, value.flying);
    writeValue(writer, value.featherFall);
    writeValue(writer, value.waterWalk);
}

bool readValue(BinaryReader &reader, OutdoorPartyMovementState &value)
{
    value.activelyFlying = false;

    return readValue(reader, value.running)
        && readValue(reader, value.flying)
        && readValue(reader, value.featherFall)
        && readValue(reader, value.waterWalk);
}

void writeValue(BinaryWriter &writer, const IndoorPartyRuntime::Snapshot &value)
{
    writeValue(writer, value.movementState);
    writeValue(writer, value.movementAccumulatorSeconds);
    writeValue(writer, value.pendingJumpRequested);
    const IndoorSwimMemory swimMemory = value.swimMemory.value_or(IndoorSwimMemory{});
    writeValue(writer, swimMemory.wasSubmerged);
    writeValue(writer, swimMemory.surfaceJump);
}

bool readValue(BinaryReader &reader, IndoorPartyRuntime::Snapshot &value)
{
    if (!readValue(reader, value.movementState)
        || !readValue(reader, value.movementAccumulatorSeconds)
        || !readValue(reader, value.pendingJumpRequested))
    {
        return false;
    }

    if (reader.version() < SaveVersionPartySwimMemory)
    {
        return true;
    }

    IndoorSwimMemory swimMemory = {};

    if (!readValue(reader, swimMemory.wasSubmerged) || !readValue(reader, swimMemory.surfaceJump))
    {
        return false;
    }

    value.swimMemory = swimMemory;
    return true;
}

void writeValue(BinaryWriter &writer, const GameplayActorArcaneState &value)
{
    writeValue(writer, value.silenceRemainingSeconds);
    writeValue(writer, value.markRemainingSeconds);
    writeValue(writer, value.markDamagePercent);
    writeValue(writer, value.markJumps);
    writeValue(writer, value.reaverRemainingSeconds);
    writeValue(writer, value.cageRemainingSeconds);
    writeValue(writer, value.powerDrawn);
    writeValue(writer, value.rootRemainingSeconds);
    writeValue(writer, value.timeStopRemainingSeconds);
    writeValue(writer, value.tauntRemainingSeconds);
    writeValue(writer, value.tauntActorId);
}

bool readValue(BinaryReader &reader, GameplayActorArcaneState &value)
{
    return readValue(reader, value.silenceRemainingSeconds)
        && readValue(reader, value.markRemainingSeconds)
        && readValue(reader, value.markDamagePercent)
        && readValue(reader, value.markJumps)
        && readValue(reader, value.reaverRemainingSeconds)
        && readValue(reader, value.cageRemainingSeconds)
        && readValue(reader, value.powerDrawn)
        && (reader.version() < SaveVersionArcaneTimeStop
            || (readValue(reader, value.rootRemainingSeconds) && readValue(reader, value.timeStopRemainingSeconds)))
        && (reader.version() < SaveVersionSummoningSpells
            || (readValue(reader, value.tauntRemainingSeconds) && readValue(reader, value.tauntActorId)));
}

void writeValue(BinaryWriter &writer, const GameplayActorSpellEffectState &value)
{
    writeValue(writer, value.slowRemainingSeconds);
    writeValue(writer, value.slowMoveMultiplier);
    writeValue(writer, value.slowRecoveryMultiplier);
    writeValue(writer, value.stunRemainingSeconds);
    writeValue(writer, value.paralyzeRemainingSeconds);
    writeValue(writer, value.fearRemainingSeconds);
    writeValue(writer, value.blindRemainingSeconds);
    writeValue(writer, value.controlRemainingSeconds);
    writeValue(writer, value.controlMode);
    writeValue(writer, value.shrinkRemainingSeconds);
    writeValue(writer, value.shrinkDamageMultiplier);
    writeValue(writer, value.shrinkArmorClassMultiplier);
    writeValue(writer, value.armorClassHalvedRemainingSeconds);
    writeValue(writer, value.darkGraspRemainingSeconds);
    writeValue(writer, value.silenceRemainingSeconds);
    writeValue(writer, value.moveSlowRemainingSeconds);
    writeValue(writer, value.moveSlowMultiplier);
    writeValue(writer, value.demoralizeRemainingSeconds);
    writeValue(writer, value.hostileToParty);
    writeValue(writer, value.hasDetectedParty);
    writeValue(writer, value.dayOfProtectionRemainingSeconds);
    writeValue(writer, value.dayOfProtectionPower);
    writeValue(writer, value.hourOfPowerRemainingSeconds);
    writeValue(writer, value.hourOfPowerPower);
    writeValue(writer, value.painReflectionRemainingSeconds);
    writeValue(writer, value.hammerhandsRemainingSeconds);
    writeValue(writer, value.hammerhandsPower);
    writeValue(writer, value.hasteRemainingSeconds);
    writeValue(writer, value.shieldRemainingSeconds);
    writeValue(writer, value.stoneskinRemainingSeconds);
    writeValue(writer, value.stoneskinPower);
    writeValue(writer, value.blessRemainingSeconds);
    writeValue(writer, value.blessPower);
    writeValue(writer, value.fateRemainingSeconds);
    writeValue(writer, value.fatePower);
    writeValue(writer, value.heroismRemainingSeconds);
    writeValue(writer, value.heroismPower);
    writeValue(writer, value.arcane);
}

bool readValue(BinaryReader &reader, GameplayActorSpellEffectState &value)
{
    return readValue(reader, value.slowRemainingSeconds)
        && readValue(reader, value.slowMoveMultiplier)
        && readValue(reader, value.slowRecoveryMultiplier)
        && readValue(reader, value.stunRemainingSeconds)
        && readValue(reader, value.paralyzeRemainingSeconds)
        && readValue(reader, value.fearRemainingSeconds)
        && readValue(reader, value.blindRemainingSeconds)
        && readValue(reader, value.controlRemainingSeconds)
        && readValue(reader, value.controlMode)
        && readValue(reader, value.shrinkRemainingSeconds)
        && readValue(reader, value.shrinkDamageMultiplier)
        && readValue(reader, value.shrinkArmorClassMultiplier)
        && (reader.version() < SaveVersionCombatEffectState
            || readValue(reader, value.armorClassHalvedRemainingSeconds))
        && readValue(reader, value.darkGraspRemainingSeconds)
        && (reader.version() < SaveVersionSoloArchetypes
            || (readValue(reader, value.silenceRemainingSeconds)
                && readValue(reader, value.moveSlowRemainingSeconds)
                && readValue(reader, value.moveSlowMultiplier)
                && readValue(reader, value.demoralizeRemainingSeconds)))
        && readValue(reader, value.hostileToParty)
        && readValue(reader, value.hasDetectedParty)
        && (reader.version() < SaveVersionOutdoorRuntimeSaveParity
            || (readValue(reader, value.dayOfProtectionRemainingSeconds)
                && readValue(reader, value.dayOfProtectionPower)
                && readValue(reader, value.hourOfPowerRemainingSeconds)
                && readValue(reader, value.hourOfPowerPower)
                && readValue(reader, value.painReflectionRemainingSeconds)
                && readValue(reader, value.hammerhandsRemainingSeconds)
                && readValue(reader, value.hammerhandsPower)
                && readValue(reader, value.hasteRemainingSeconds)
                && readValue(reader, value.shieldRemainingSeconds)
                && readValue(reader, value.stoneskinRemainingSeconds)
                && readValue(reader, value.stoneskinPower)
                && readValue(reader, value.blessRemainingSeconds)
                && readValue(reader, value.blessPower)
                && readValue(reader, value.fateRemainingSeconds)
                && readValue(reader, value.fatePower)
                && readValue(reader, value.heroismRemainingSeconds)
                && readValue(reader, value.heroismPower)))
        && (reader.version() < SaveVersionArcaneActorState || readValue(reader, value.arcane));
}

// Older saves carry each splat's triangles: a count, then x, y, z, u and v floats per vertex.
bool skipBloodSplatGeometry(BinaryReader &reader)
{
    uint64_t count = 0;
    return readValue(reader, count)
        && count <= reader.remainingBytes() / (5 * sizeof(float))
        && reader.skipBytes(size_t(count) * 5 * sizeof(float));
}

void writeValue(BinaryWriter &writer, const IndoorWorldRuntime::BloodSplatState &value)
{
    writeValue(writer, value.sourceActorId);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.radius);
}

bool readValue(BinaryReader &reader, IndoorWorldRuntime::BloodSplatState &value)
{
    return readValue(reader, value.sourceActorId)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.radius)
        && (reader.version() >= SaveVersionBloodSplatsWithoutGeometry || skipBloodSplatGeometry(reader));
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::BloodSplatState &value)
{
    writeValue(writer, value.sourceActorId);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.radius);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::BloodSplatState &value)
{
    return readValue(reader, value.sourceActorId)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.radius)
        && (reader.version() >= SaveVersionBloodSplatsWithoutGeometry || skipBloodSplatGeometry(reader));
}

void writeValue(BinaryWriter &writer, const IndoorWorldRuntime::MapActorAiState &value)
{
    writeValue(writer, value.actorId);
    writeValue(writer, value.monsterId);
    writeValue(writer, value.displayName);
    writeValue(writer, value.hostileToParty);
    writeValue(writer, value.hasDetectedParty);
    writeValue(writer, value.bloodSplatSpawned);
    writeValue(writer, value.motionState);
    writeValue(writer, value.animationState);
    writeValue(writer, value.queuedAttackAbility);
    writeValue(writer, value.spellEffects);
    writeValue(writer, value.preciseX);
    writeValue(writer, value.preciseY);
    writeValue(writer, value.preciseZ);
    writeValue(writer, value.homePreciseX);
    writeValue(writer, value.homePreciseY);
    writeValue(writer, value.homePreciseZ);
    writeValue(writer, value.moveDirectionX);
    writeValue(writer, value.moveDirectionY);
    writeValue(writer, value.velocityX);
    writeValue(writer, value.velocityY);
    writeValue(writer, value.velocityZ);
    writeValue(writer, value.yawRadians);
    writeValue(writer, value.animationTimeTicks);
    writeValue(writer, value.recoverySeconds);
    writeValue(writer, value.attackAnimationSeconds);
    writeValue(writer, value.attackCooldownSeconds);
    writeValue(writer, value.idleDecisionSeconds);
    writeValue(writer, value.actionSeconds);
    writeValue(writer, value.idleDecisionCount);
    writeValue(writer, value.pursueDecisionCount);
    writeValue(writer, value.attackDecisionCount);
    writeValue(writer, value.attackImpactTriggered);
    writeValue(writer, value.spriteFrameIndex);
    writeValue(writer, value.actionSpriteFrameIndices);
    writeValue(writer, value.collisionRadius);
    writeValue(writer, value.collisionHeight);
    writeValue(writer, value.movementSpeed);
    writeValue(writer, value.bolsterRewardMultiplier);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.eyeSectorId);
    writeValue(writer, value.supportFaceIndex);
    writeValue(writer, value.grounded);
    writeValue(writer, value.meleeAttackAnimationSeconds);
    writeValue(writer, value.rangedAttackAnimationSeconds);
    writeValue(writer, value.dyingAnimationSeconds);
    writeValue(writer, value.crowdSideLockRemainingSeconds);
    writeValue(writer, value.crowdNoProgressSeconds);
    writeValue(writer, value.crowdLastEdgeDistance);
    writeValue(writer, value.crowdRetreatRemainingSeconds);
    writeValue(writer, value.crowdStandRemainingSeconds);
    writeValue(writer, value.crowdProbeEdgeDistance);
    writeValue(writer, value.crowdProbeElapsedSeconds);
    writeValue(writer, value.crowdEscapeAttempts);
    writeValue(writer, value.crowdSideSign);
    writeValue(writer, value.suppressLowHealthFlee);
    writeValue(writer, value.angeredByParty);
    writeValue(writer, value.mm9World.podOwnerActorIndex);
    writeValue(writer, value.mm9World.launchedPods);
}

bool readValue(BinaryReader &reader, IndoorWorldRuntime::MapActorAiState &value)
{
    return readValue(reader, value.actorId)
        && readValue(reader, value.monsterId)
        && readValue(reader, value.displayName)
        && readValue(reader, value.hostileToParty)
        && readValue(reader, value.hasDetectedParty)
        && readValue(reader, value.bloodSplatSpawned)
        && readValue(reader, value.motionState)
        && readValue(reader, value.animationState)
        && readValue(reader, value.queuedAttackAbility)
        && readValue(reader, value.spellEffects)
        && readValue(reader, value.preciseX)
        && readValue(reader, value.preciseY)
        && readValue(reader, value.preciseZ)
        && readValue(reader, value.homePreciseX)
        && readValue(reader, value.homePreciseY)
        && readValue(reader, value.homePreciseZ)
        && readValue(reader, value.moveDirectionX)
        && readValue(reader, value.moveDirectionY)
        && readValue(reader, value.velocityX)
        && readValue(reader, value.velocityY)
        && readValue(reader, value.velocityZ)
        && readValue(reader, value.yawRadians)
        && readValue(reader, value.animationTimeTicks)
        && readValue(reader, value.recoverySeconds)
        && readValue(reader, value.attackAnimationSeconds)
        && readValue(reader, value.attackCooldownSeconds)
        && readValue(reader, value.idleDecisionSeconds)
        && readValue(reader, value.actionSeconds)
        && readValue(reader, value.idleDecisionCount)
        && readValue(reader, value.pursueDecisionCount)
        && readValue(reader, value.attackDecisionCount)
        && readValue(reader, value.attackImpactTriggered)
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.spriteFrameIndex))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.actionSpriteFrameIndices))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.collisionRadius))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.collisionHeight))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.movementSpeed))
        && (reader.version() < SaveVersionMonsterBolsterRewards || readValue(reader, value.bolsterRewardMultiplier))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.sectorId))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.eyeSectorId))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.supportFaceIndex))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.grounded))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.meleeAttackAnimationSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.rangedAttackAnimationSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.dyingAnimationSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity
            || readValue(reader, value.crowdSideLockRemainingSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdNoProgressSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdLastEdgeDistance))
        && (reader.version() < SaveVersionIndoorSaveLoadParity
            || readValue(reader, value.crowdRetreatRemainingSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdStandRemainingSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdProbeEdgeDistance))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdProbeElapsedSeconds))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdEscapeAttempts))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.crowdSideSign))
        && (reader.version() < SaveVersionOutdoorRuntimeSaveParity || readValue(reader, value.suppressLowHealthFlee))
        && (reader.version() < SaveVersionActorAngeredByParty || readValue(reader, value.angeredByParty))
        && (reader.version() < SaveVersionLobberPods
            || (readValue(reader, value.mm9World.podOwnerActorIndex)
                && readValue(reader, value.mm9World.launchedPods)));
}

void writeValue(BinaryWriter &writer, const ActorBehaviorSpell &value)
{
    writeValue(writer, value.spellId);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.useChance);
}

bool readValue(BinaryReader &reader, ActorBehaviorSpell &value)
{
    return readValue(reader, value.spellId)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.useChance);
}

void writeValue(BinaryWriter &writer, const ActorBehaviorTimer &value)
{
    writeValue(writer, value.name);
    writeValue(writer, value.remainingSeconds);
}

bool readValue(BinaryReader &reader, ActorBehaviorTimer &value)
{
    return readValue(reader, value.name) && readValue(reader, value.remainingSeconds);
}

void writeValue(BinaryWriter &writer, const ActorBehaviorWardVisual &value)
{
    writeValue(writer, value.dome);
    writeValue(writer, value.color);
    writeValue(writer, value.intensity);
    writeValue(writer, value.rimPower);
    writeValue(writer, value.noise);
}

bool readValue(BinaryReader &reader, ActorBehaviorWardVisual &value)
{
    return readValue(reader, value.dome)
        && readValue(reader, value.color)
        && readValue(reader, value.intensity)
        && readValue(reader, value.rimPower)
        && readValue(reader, value.noise);
}

void writeValue(BinaryWriter &writer, const ActorBehaviorWard &value)
{
    writeValue(writer, value.id);
    writeValue(writer, value.radius);
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.effectId);
    writeValue(writer, value.effectScale);
    writeValue(writer, value.effectIntervalSeconds);
    writeValue(writer, value.effectCooldownSeconds);
    writeValue(writer, value.ageSeconds);
    writeValue(writer, value.visual);
}

bool readValue(BinaryReader &reader, ActorBehaviorWard &value)
{
    return readValue(reader, value.id)
        && readValue(reader, value.radius)
        && readValue(reader, value.remainingSeconds)
        && readValue(reader, value.effectId)
        && readValue(reader, value.effectScale)
        && readValue(reader, value.effectIntervalSeconds)
        && readValue(reader, value.effectCooldownSeconds)
        && (reader.version() < SaveVersionActorBehaviorWardVisuals
            || (readValue(reader, value.ageSeconds) && readValue(reader, value.visual)));
}

void writeValue(BinaryWriter &writer, const ActorBehaviorPerform &value)
{
    writeValue(writer, value.clip);
    writeValue(writer, value.fallbackAnimation);
    writeValue(writer, value.durationSeconds);
    writeValue(writer, value.elapsedSeconds);
    writeValue(writer, value.started);
}

bool readValue(BinaryReader &reader, ActorBehaviorPerform &value)
{
    return readValue(reader, value.clip)
        && readValue(reader, value.fallbackAnimation)
        && readValue(reader, value.durationSeconds)
        && readValue(reader, value.elapsedSeconds)
        && readValue(reader, value.started);
}

void writeValue(BinaryWriter &writer, const ActorBehaviorInstanceState &value)
{
    writeValue(writer, static_cast<uint64_t>(value.actorIndex));
    writeValue(writer, value.actorId);
    writeValue(writer, value.behaviorId);
    writeValue(writer, value.started);
    writeValue(writer, value.deathHandled);
    writeValue(writer, value.lastHp);
    writeValue(writer, value.ageSeconds);
    writeValue(writer, value.thinkCooldownSeconds);
    writeValue(writer, value.randomState);
    writeValue(writer, value.scriptState);
    writeValue(writer, value.firedHealthThresholds);
    writeValue(writer, value.timers);
    writeValue(writer, value.wards);
    writeValue(writer, value.perform);
    writeValue(writer, value.spellOverride);
    writeValue(writer, value.nextCast);
    writeValue(writer, value.aiTypeOverride);
    writeValue(writer, value.suppressFlee);
    writeValue(writer, value.speedMultiplier);
    writeValue(writer, value.invulnerable);
    writeValue(writer, value.leashRadius);
    writeValue(writer, value.rangedBand.has_value());
    writeValue(writer, value.rangedBand.value_or(std::array<float, 2>{})[0]);
    writeValue(writer, value.rangedBand.value_or(std::array<float, 2>{})[1]);
    writeValue(writer, value.moveTarget.has_value());
    writeValue(writer, value.moveTarget.value_or(GameplayWorldPoint{}).x);
    writeValue(writer, value.moveTarget.value_or(GameplayWorldPoint{}).y);
    writeValue(writer, value.moveTarget.value_or(GameplayWorldPoint{}).z);
    writeValue(writer, value.armoredFront.has_value());
    writeValue(writer, value.armoredFront.value_or(std::array<float, 2>{})[0]);
    writeValue(writer, value.armoredFront.value_or(std::array<float, 2>{})[1]);
}

// Per-actor tactics and the armoured front a script set (save version 135).
bool readBehaviorTactics(BinaryReader &reader, ActorBehaviorInstanceState &value)
{
    bool hasBand = false;
    bool hasTarget = false;
    bool hasFront = false;
    std::array<float, 2> band = {};
    GameplayWorldPoint target = {};
    std::array<float, 2> front = {};
    if (!readValue(reader, value.leashRadius)
        || !readValue(reader, hasBand) || !readValue(reader, band[0]) || !readValue(reader, band[1])
        || !readValue(reader, hasTarget) || !readValue(reader, target.x) || !readValue(reader, target.y)
        || !readValue(reader, target.z)
        || !readValue(reader, hasFront) || !readValue(reader, front[0]) || !readValue(reader, front[1]))
    {
        return false;
    }
    value.rangedBand = hasBand ? std::optional<std::array<float, 2>>(band) : std::nullopt;
    value.moveTarget = hasTarget ? std::optional<GameplayWorldPoint>(target) : std::nullopt;
    value.armoredFront = hasFront ? std::optional<std::array<float, 2>>(front) : std::nullopt;
    return true;
}

bool readValue(BinaryReader &reader, ActorBehaviorInstanceState &value)
{
    uint64_t actorIndex = 0;
    const bool loaded = readValue(reader, actorIndex)
        && readValue(reader, value.actorId)
        && readValue(reader, value.behaviorId)
        && readValue(reader, value.started)
        && readValue(reader, value.deathHandled)
        && readValue(reader, value.lastHp)
        && readValue(reader, value.ageSeconds)
        && readValue(reader, value.thinkCooldownSeconds)
        && readValue(reader, value.randomState)
        && readValue(reader, value.scriptState)
        && readValue(reader, value.firedHealthThresholds)
        && readValue(reader, value.timers)
        && readValue(reader, value.wards)
        && readValue(reader, value.perform)
        && readValue(reader, value.spellOverride)
        && readValue(reader, value.nextCast)
        && readValue(reader, value.aiTypeOverride)
        && readValue(reader, value.suppressFlee)
        && (reader.version() < SaveVersionBehaviorSpeed
            || (readValue(reader, value.speedMultiplier) && readValue(reader, value.invulnerable)
                && readBehaviorTactics(reader, value)));
    value.actorIndex = static_cast<size_t>(actorIndex);
    return loaded;
}

void writeValue(BinaryWriter &writer, const ActorBehaviorRuntime::Snapshot &value)
{
    writeValue(writer, value.instances);
    writeValue(writer, value.scannedActorCount);
}

bool readValue(BinaryReader &reader, ActorBehaviorRuntime::Snapshot &value)
{
    return readValue(reader, value.instances) && readValue(reader, value.scannedActorCount);
}

void writeValue(BinaryWriter &writer, const IndoorWorldRuntime::Snapshot &value)
{
    writeValue(writer, value.gameMinutes);
    writeValue(writer, value.currentLocationReputation);
    writeValue(writer, value.sessionChestSeed);
    writeValue(writer, value.materializedChestViews);
    writeValue(writer, value.activeChestView);
    writeValue(writer, value.mapActorCorpseViews);
    writeValue(writer, value.activeCorpseView);
    writeValue(writer, value.mapActorAiStates);
    writeValue(writer, value.bloodSplats);
    writeValue(writer, value.fireSpikeTraps);
    writeValue(writer, value.actorUpdateAccumulatorSeconds);
    writeValue(writer, value.projectileState);
    writeValue(writer, value.searchedLootPropSourceIds);
    writeValue(writer, value.actorBehaviors);
    writeValue(writer, value.mapActorRevealedLoot);
    writeValue(writer, value.armageddon);
    writeValue(writer, value.monsterHealthPlayerCount);
    writeValue(writer, value.timeStop);
}

bool readValue(BinaryReader &reader, IndoorWorldRuntime::Snapshot &value)
{
    return readValue(reader, value.gameMinutes)
        && readValue(reader, value.currentLocationReputation)
        && (reader.version() < SaveVersionIndoorChestViews || readValue(reader, value.sessionChestSeed))
        && (reader.version() < SaveVersionIndoorChestViews || readValue(reader, value.materializedChestViews))
        && (reader.version() < SaveVersionIndoorChestViews || readValue(reader, value.activeChestView))
        && (reader.version() < SaveVersionIndoorCorpseViews || readValue(reader, value.mapActorCorpseViews))
        && (reader.version() < SaveVersionIndoorCorpseViews || readValue(reader, value.activeCorpseView))
        && (reader.version() < SaveVersionIndoorActorSpellEffects
            || reader.version() >= SaveVersionIndoorActorAiStates
            || readValue(reader, value.mapActorSpellEffectStates))
        && (reader.version() < SaveVersionIndoorActorAiStates || readValue(reader, value.mapActorAiStates))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.bloodSplats))
        && (reader.version() < SaveVersionIndoorFireSpikeTraps || readValue(reader, value.fireSpikeTraps))
        && (reader.version() < SaveVersionIndoorSaveLoadParity
            || readValue(reader, value.actorUpdateAccumulatorSeconds))
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.projectileState))
        && (reader.version() < SaveVersionMm9ItemSourceState
            || readValue(reader, value.searchedLootPropSourceIds))
        && (reader.version() < SaveVersionActorBehaviors || readValue(reader, value.actorBehaviors))
        && (reader.version() < SaveVersionActorRevealedLoot || readValue(reader, value.mapActorRevealedLoot))
        && (reader.version() < SaveVersionIndoorArmageddon || readValue(reader, value.armageddon))
        && (reader.version() < SaveVersionMonsterHealthPlayers
            || readValue(reader, value.monsterHealthPlayerCount))
        && (reader.version() < SaveVersionArcaneTimeStop || readValue(reader, value.timeStop));
}

void writeValue(BinaryWriter &writer, const OutdoorPartyRuntime::Snapshot &value)
{
    writeValue(writer, value.movementState);
    writeValue(writer, value.partyMovementState);
}

bool readValue(BinaryReader &reader, OutdoorPartyRuntime::Snapshot &value)
{
    return readValue(reader, value.movementState)
        && readValue(reader, value.partyMovementState);
}

void writeValue(BinaryWriter &writer, const RuntimeMechanismState &value)
{
    writeValue(writer, value.state);
    writeValue(writer, value.timeSinceTriggeredMs);
    writeValue(writer, value.currentDistance);
    writeValue(writer, value.isMoving);
    writeValue(writer, value.rotationDirection);
    writeValue(writer, value.spinDegrees);
    writeValue(writer, value.spinRate);
    writeValue(writer, value.spinOn);
    writeValue(writer, value.spinDirection);
    writeValue(writer, value.spinSet);
}

bool readValue(BinaryReader &reader, RuntimeMechanismState &value)
{
    return readValue(reader, value.state)
        && readValue(reader, value.timeSinceTriggeredMs)
        && readValue(reader, value.currentDistance)
        && readValue(reader, value.isMoving)
        && (reader.version() < SaveVersionOutdoorMechanismRotationDirection
            || readValue(reader, value.rotationDirection))
        && (reader.version() < SaveVersionMoverSpin
            || (readValue(reader, value.spinDegrees)
                && readValue(reader, value.spinRate)
                && readValue(reader, value.spinOn)
                && readValue(reader, value.spinDirection)
                && readValue(reader, value.spinSet)));
}

void writeValue(BinaryWriter &writer, const RuntimeDestructibleState &value)
{
    writeValue(writer, value.hp);
    writeValue(writer, value.damageEnabled);
    writeValue(writer, value.destroyed);
}

bool readValue(BinaryReader &reader, RuntimeDestructibleState &value)
{
    return readValue(reader, value.hp)
        && readValue(reader, value.damageEnabled)
        && readValue(reader, value.destroyed);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::OutdoorModelMechanismDefinition &value)
{
    writeValue(writer, value.mechanismId);
    writeValue(writer, value.modelName);
    writeValue(writer, value.bmodelIndex);
    writeValue(writer, value.dx);
    writeValue(writer, value.dy);
    writeValue(writer, value.dz);
    writeValue(writer, value.moveTimeMs);
    writeValue(writer, value.closed);
    writeValue(writer, value.moveParty);
}

bool readValue(BinaryReader &reader, EventRuntimeState::OutdoorModelMechanismDefinition &value)
{
    return readValue(reader, value.mechanismId)
        && readValue(reader, value.modelName)
        && readValue(reader, value.bmodelIndex)
        && readValue(reader, value.dx)
        && readValue(reader, value.dy)
        && readValue(reader, value.dz)
        && readValue(reader, value.moveTimeMs)
        && readValue(reader, value.closed)
        && readValue(reader, value.moveParty);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingMapMove &value)
{
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.mapName);
    writeValue(writer, value.directionDegrees);
    writeValue(writer, value.useMapStartPosition);
    writeValue(writer, value.startPointName);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingMapMove &value)
{
    return readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.mapName)
        && readValue(reader, value.directionDegrees)
        && readValue(reader, value.useMapStartPosition)
        && (reader.version() < SaveVersionMapMoveStartPoint || readValue(reader, value.startPointName));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingDialogueContext &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.sourceId);
    writeValue(writer, value.sourceActorIndex);
    writeValue(writer, value.hostHouseId);
    writeValue(writer, value.newsId);
    writeValue(writer, value.participantPictureId);
    writeValue(writer, value.titleOverride);
    writeValue(writer, value.transitionMapMove);
    writeValue(writer, value.transitionTextId);
    writeValue(writer, value.transitionImageId);
    writeValue(writer, value.boundaryTravel);
    writeValue(writer, value.headingTitle);
    writeValue(writer, value.headingPicture);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingDialogueContext &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.sourceId)
        && (reader.version() < SaveVersionDialogueActorSource || readValue(reader, value.sourceActorIndex))
        && readValue(reader, value.hostHouseId)
        && readValue(reader, value.newsId)
        && (reader.version() < SaveVersionDialogueParticipantPicture
            || readValue(reader, value.participantPictureId))
        && readValue(reader, value.titleOverride)
        && (reader.version() < SaveVersionDungeonTransitionDialogue || readValue(reader, value.transitionMapMove))
        && (reader.version() < SaveVersionDungeonTransitionDialogue || readValue(reader, value.transitionTextId))
        && (reader.version() < SaveVersionDungeonTransitionDialogue || readValue(reader, value.transitionImageId))
        && (reader.version() < SaveVersionBoundaryTravelDialogue || readValue(reader, value.boundaryTravel))
        && (reader.version() < SaveVersionEventBoxHeading || readValue(reader, value.headingTitle))
        && (reader.version() < SaveVersionEventBoxHeading || readValue(reader, value.headingPicture));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingMovie &value)
{
    writeValue(writer, value.movieName);
    writeValue(writer, value.restoreAfterPlayback);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingMovie &value)
{
    return readValue(reader, value.movieName)
        && readValue(reader, value.restoreAfterPlayback);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingInputPrompt &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.eventId);
    writeValue(writer, value.continueStep);
    writeValue(writer, value.correctStep);
    writeValue(writer, value.textId);
    writeValue(writer, value.answerTextIds);
    writeValue(writer, value.answers);
    writeValue(writer, value.answerContinueSteps);
    writeValue(writer, value.text);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingInputPrompt &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.eventId)
        && readValue(reader, value.continueStep)
        && (reader.version() < SaveVersionInputPromptAnswers || readValue(reader, value.correctStep))
        && readValue(reader, value.textId)
        && (reader.version() < SaveVersionInputPromptAnswers || readValue(reader, value.answerTextIds))
        && (reader.version() < SaveVersionInputPromptAnswers || readValue(reader, value.answers))
        && (reader.version() < SaveVersionInputPromptAnswerSteps || readValue(reader, value.answerContinueSteps))
        && readValue(reader, value.text);
}

void writePendingInputPromptForSave(BinaryWriter &writer, const EventRuntimeState &value)
{
    (void)value;
    const std::optional<EventRuntimeState::PendingInputPrompt> emptyPrompt = std::nullopt;
    writeValue(writer, emptyPrompt);
}

bool readPendingInputPromptForSave(BinaryReader &reader, EventRuntimeState &value)
{
    std::optional<EventRuntimeState::PendingInputPrompt> discardedPrompt;

    if (!readValue(reader, discardedPrompt))
    {
        return false;
    }

    value.pendingInputPrompt.reset();
    return true;
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingSound &value)
{
    writeValue(writer, value.soundId);
    writeValue(writer, value.soundName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.positional);
    writeValue(writer, value.hasExplicitZ);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingSound &value)
{
    return readValue(reader, value.soundId)
        && (reader.version() < SaveVersionPendingSoundNames || readValue(reader, value.soundName))
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.z))
        && readValue(reader, value.positional)
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readValue(reader, value.hasExplicitZ));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::SpriteOverride &value)
{
    writeValue(writer, value.hidden);
    writeValue(writer, value.textureName);
}

bool readValue(BinaryReader &reader, EventRuntimeState::SpriteOverride &value)
{
    return readValue(reader, value.hidden)
        && readValue(reader, value.textureName);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PendingArcomageGame &value)
{
    writeValue(writer, value.houseId);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PendingArcomageGame &value)
{
    return readValue(reader, value.houseId);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::DialogueOfferState &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.npcId);
    writeValue(writer, value.topicId);
    writeValue(writer, value.messageTextId);
    writeValue(writer, value.rosterId);
    writeValue(writer, value.partyFullTextId);
    writeValue(writer, value.sourceActorIndex);
}

bool readValue(BinaryReader &reader, EventRuntimeState::DialogueOfferState &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.npcId)
        && readValue(reader, value.topicId)
        && readValue(reader, value.messageTextId)
        && readValue(reader, value.rosterId)
        && readValue(reader, value.partyFullTextId)
        && (reader.version() < SaveVersionDialogueActorSource || readValue(reader, value.sourceActorIndex));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::SuspendedMm9RudeDialogue &value)
{
    writeValue(writer, value.rudeId);
    writeValue(writer, value.nodeId);
    writeValue(writer, value.sourceActorIndex);
    writeValue(writer, value.response);
    writeValue(writer, value.selectionIndex);
    writeValue(writer, value.exitCallbackExecuted);
}

bool readValue(BinaryReader &reader, EventRuntimeState::SuspendedMm9RudeDialogue &value)
{
    return readValue(reader, value.rudeId)
        && readValue(reader, value.nodeId)
        && readValue(reader, value.sourceActorIndex)
        && readValue(reader, value.response)
        && readValue(reader, value.selectionIndex)
        && readValue(reader, value.exitCallbackExecuted);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::DialogueRuntimeState &value)
{
    writeValue(writer, value.hostHouseId);
    writeValue(writer, value.menuStack);
    writeValue(writer, value.currentOffer);
    writeValue(writer, value.suspendedMm9RudeDialogue);
}

bool readValue(BinaryReader &reader, EventRuntimeState::DialogueRuntimeState &value)
{
    return readValue(reader, value.hostHouseId)
        && readValue(reader, value.menuStack)
        && readValue(reader, value.currentOffer)
        && (reader.version() < SaveVersionSuspendedMm9RudeVendor
            || readValue(reader, value.suspendedMm9RudeDialogue));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::GeneratedMercenaryRecruit &value)
{
    writeValue(writer, value.npcId);
    writeValue(writer, value.rosterId);
    writeValue(writer, value.houseId);
    writeValue(writer, value.portraitPictureId);
    writeValue(writer, value.npcPictureId);
    writeValue(writer, value.character);
}

bool readValue(BinaryReader &reader, EventRuntimeState::GeneratedMercenaryRecruit &value)
{
    const bool loaded = readValue(reader, value.npcId)
        && readValue(reader, value.rosterId)
        && readValue(reader, value.houseId)
        && readValue(reader, value.portraitPictureId)
        && (reader.version() < SaveVersionGeneratedMercenaryNpcPicture
            || readValue(reader, value.npcPictureId))
        && readValue(reader, value.character);

    if (loaded && reader.version() < SaveVersionGeneratedMercenaryNpcPicture)
    {
        value.npcPictureId = value.portraitPictureId;
    }

    return loaded;
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::ActiveDecorationContext &value)
{
    writeValue(writer, value.decorVarIndex);
    writeValue(writer, value.baseEventId);
    writeValue(writer, value.currentEventId);
    writeValue(writer, value.eventCount);
    writeValue(writer, value.hideWhenCleared);
}

bool readValue(BinaryReader &reader, EventRuntimeState::ActiveDecorationContext &value)
{
    return readValue(reader, value.decorVarIndex)
        && readValue(reader, value.baseEventId)
        && readValue(reader, value.currentEventId)
        && readValue(reader, value.eventCount)
        && readValue(reader, value.hideWhenCleared);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::PortraitFxRequest &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.memberIndices);
}

bool readValue(BinaryReader &reader, EventRuntimeState::PortraitFxRequest &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.memberIndices);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::SpellFxRequest &value)
{
    writeValue(writer, value.spellId);
    writeValue(writer, value.memberIndices);
}

bool readValue(BinaryReader &reader, EventRuntimeState::SpellFxRequest &value)
{
    return readValue(reader, value.spellId)
        && readValue(reader, value.memberIndices);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::RuntimeMapNote &value)
{
    writeValue(writer, value.id);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.mapFileName);
    writeValue(writer, value.text);
    writeValue(writer, value.active);
}

bool readValue(BinaryReader &reader, EventRuntimeState::RuntimeMapNote &value)
{
    if (!readValue(reader, value.id)
        || !readValue(reader, value.x)
        || !readValue(reader, value.y))
    {
        return false;
    }

    if (reader.version() >= SaveVersionRuntimeMapNoteMapFile)
    {
        if (!readValue(reader, value.mapFileName))
        {
            return false;
        }
    }
    else
    {
        value.mapFileName.clear();
    }

    return readValue(reader, value.text)
        && readValue(reader, value.active);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::ChestItemRequest &value)
{
    writeValue(writer, value.itemId);
    writeValue(writer, value.gridX);
    writeValue(writer, value.gridY);
}

bool readValue(BinaryReader &reader, EventRuntimeState::ChestItemRequest &value)
{
    return readValue(reader, value.itemId)
        && readValue(reader, value.gridX)
        && readValue(reader, value.gridY);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::HiredNpcFollower &value)
{
    writeValue(writer, value.npcId);
    writeValue(writer, value.professionId);
    writeValue(writer, value.weeklyCost);
    writeValue(writer, value.abilityUsedDay);
    writeValue(writer, value.name);
    writeValue(writer, value.pictureId);
}

bool readValue(BinaryReader &reader, EventRuntimeState::HiredNpcFollower &value)
{
    return readValue(reader, value.npcId)
        && readValue(reader, value.professionId)
        && readValue(reader, value.weeklyCost)
        && (reader.version() < SaveVersionHiredNpcFollowerAbilityUseDay || readValue(reader, value.abilityUsedDay))
        && (reader.version() < SaveVersionHiredNpcFollowerIdentity || readValue(reader, value.name))
        && (reader.version() < SaveVersionHiredNpcFollowerIdentity || readValue(reader, value.pictureId));
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::SavedLocation &value)
{
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.continentId);
    writeValue(writer, value.mapName);
}

bool readValue(BinaryReader &reader, EventRuntimeState::SavedLocation &value)
{
    return readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.continentId)
        && readValue(reader, value.mapName);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState::TransportRouteOverride &value)
{
    writeValue(writer, value.houseId);
    writeValue(writer, value.routeIndex);
    writeValue(writer, value.destinationName);
    writeValue(writer, value.mapFileName);
    writeValue(writer, value.daysAvailable);
    writeValue(writer, value.travelDays);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.directionDegrees);
    writeValue(writer, value.requiredQBit);
    writeValue(writer, value.useMapStartPosition);
}

bool readValue(BinaryReader &reader, EventRuntimeState::TransportRouteOverride &value)
{
    return readValue(reader, value.houseId)
        && readValue(reader, value.routeIndex)
        && readValue(reader, value.destinationName)
        && readValue(reader, value.mapFileName)
        && readValue(reader, value.daysAvailable)
        && readValue(reader, value.travelDays)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.directionDegrees)
        && readValue(reader, value.requiredQBit)
        && readValue(reader, value.useMapStartPosition);
}

void writeValue(BinaryWriter &writer, const EventRuntimeState &value)
{
    writeValue(writer, value.variables);
    writeValue(writer, value.namedMapVars);
    writeValue(writer, value.namedGlobalVars);
    writeValue(writer, value.runtimeMapNotes);
    writeValue(writer, value.savedLocations);
    writeValue(writer, value.transportRouteOverrides);
    writeValue(writer, value.activeHistoryContinentId);
    writeValue(writer, value.historyEventTimes);
    writeValue(writer, value.historyEventTimesByContinent);
    writeValue(writer, value.mapVars);
    writeValue(writer, value.currentLocationReputation);
    writeValue(writer, value.facetSetMasks);
    writeValue(writer, value.facetClearMasks);
    writeValue(writer, value.mechanisms);
    writeValue(writer, value.destructibles);
    writeValue(writer, value.outdoorModelMechanisms);
    writeValue(writer, value.textureOverrides);
    writeValue(writer, value.outdoorModelFacetTextureOverrides);
    writeValue(writer, value.spriteOverrides);
    writeValue(writer, value.indoorLightsEnabled);
    writeValue(writer, value.snowEnabled);
    writeValue(writer, value.rainEnabled);
    writeValue(writer, value.actorSetMasks);
    writeValue(writer, value.actorClearMasks);
    writeValue(writer, value.actorGroupSetMasks);
    writeValue(writer, value.actorGroupClearMasks);
    writeValue(writer, value.actorIdGroupOverrides);
    writeValue(writer, value.actorGroupOverrides);
    writeValue(writer, value.actorGroupAllyOverrides);
    writeValue(writer, value.chestSetMasks);
    writeValue(writer, value.chestClearMasks);
    writeValue(writer, value.npcTopicOverrides);
    writeValue(writer, value.npcGroupNews);
    writeValue(writer, value.npcGreetingOverrides);
    writeValue(writer, value.npcGreetingDisplayCounts);
    writeValue(writer, value.npcHouseOverrides);
    writeValue(writer, value.npcNameOverrides);
    writeValue(writer, value.npcPictureOverrides);
    writeValue(writer, value.npcProfessionOverrides);
    writeValue(writer, value.generatedNpcIdsByActorKey);
    writeValue(writer, value.generatedMercenaryRecruitsByNpcId);
    writeValue(writer, value.npcItemOverrides);
    writeValue(writer, value.actorItemOverrides);
    writeValue(writer, value.actorExtraItemOverrides);
    writeValue(writer, value.monsterRelationOverrides);
    writeValue(writer, value.chestItemRequests);
    writeValue(writer, value.unavailableNpcIds);
    writeValue(writer, value.hiredNpcFollowers);
    writeValue(writer, value.dialogueState);
    writeValue(writer, value.decorVars);
    writeValue(writer, value.activeDecorationContext);
    writeValue(writer, value.messages);
    writeValue(writer, value.statusMessages);
    writeValue(writer, value.openedChestIds);
    writeValue(writer, value.grantedItems);
    writeValue(writer, value.grantedItemIds);
    writeValue(writer, value.removedItemIds);
    writeValue(writer, value.grantedAwardIds);
    writeValue(writer, value.removedAwardIds);
    writeValue(writer, value.portraitFxRequests);
    writeValue(writer, value.spellFxRequests);
    writeValue(writer, value.pendingDialogueContext);
    writeValue(writer, value.pendingMapMove);
    writeValue(writer, value.pendingMovie);
    writePendingInputPromptForSave(writer, value);
    writeValue(writer, value.pendingArcomageGame);
    writeValue(writer, value.pendingSounds);
    writeValue(writer, value.lastAffectedMechanismIds);
    writeValue(writer, value.lastActivationResult);
    writeValue(writer, value.localOnLoadEventsExecuted);
    writeValue(writer, value.globalOnLoadEventsExecuted);
    writeValue(writer, value.processedMapRespawnCount);
    writeValue(writer, value.legacyCampFireDecorVars);
    writeValue(writer, value.legacySmallBarrelDecorVars);
}

bool readValue(BinaryReader &reader, EventRuntimeState &value)
{
    const bool ok = readValue(reader, value.variables)
        && (reader.version() < SaveVersionNamedLuaVars || readValue(reader, value.namedMapVars))
        && (reader.version() < SaveVersionNamedLuaVars || readValue(reader, value.namedGlobalVars))
        && (reader.version() < SaveVersionRuntimeMapNotes || readValue(reader, value.runtimeMapNotes))
        && (reader.version() < SaveVersionPersistentLuaRuntimeState || readValue(reader, value.savedLocations))
        && (reader.version() < SaveVersionPersistentLuaRuntimeState || readValue(reader, value.transportRouteOverrides))
        && (reader.version() < SaveVersionScopedHistory || readValue(reader, value.activeHistoryContinentId))
        && readValue(reader, value.historyEventTimes)
        && (reader.version() < SaveVersionScopedHistory || readValue(reader, value.historyEventTimesByContinent))
        && readValue(reader, value.mapVars)
        && (reader.version() < SaveVersionPartyContinentReputations
            || readValue(reader, value.currentLocationReputation))
        && readValue(reader, value.facetSetMasks)
        && readValue(reader, value.facetClearMasks)
        && readValue(reader, value.mechanisms)
        && (reader.version() < SaveVersionOutdoorDestructibles
            || readValue(reader, value.destructibles))
        && (reader.version() < SaveVersionOutdoorModelMechanisms
            || readValue(reader, value.outdoorModelMechanisms))
        && readValue(reader, value.textureOverrides)
        && (reader.version() < SaveVersionMapLuaRuntimeOverlays
            || readValue(reader, value.outdoorModelFacetTextureOverrides))
        && readValue(reader, value.spriteOverrides)
        && readValue(reader, value.indoorLightsEnabled)
        && readValue(reader, value.snowEnabled)
        && readValue(reader, value.rainEnabled)
        && readValue(reader, value.actorSetMasks)
        && readValue(reader, value.actorClearMasks)
        && readValue(reader, value.actorGroupSetMasks)
        && readValue(reader, value.actorGroupClearMasks)
        && readValue(reader, value.actorIdGroupOverrides)
        && readValue(reader, value.actorGroupOverrides)
        && readValue(reader, value.actorGroupAllyOverrides)
        && readValue(reader, value.chestSetMasks)
        && readValue(reader, value.chestClearMasks)
        && readValue(reader, value.npcTopicOverrides)
        && readValue(reader, value.npcGroupNews)
        && readValue(reader, value.npcGreetingOverrides)
        && readValue(reader, value.npcGreetingDisplayCounts)
        && readValue(reader, value.npcHouseOverrides)
        && (reader.version() < SaveVersionGeneratedNpcOverrides || readValue(reader, value.npcNameOverrides))
        && (reader.version() < SaveVersionGeneratedNpcOverrides || readValue(reader, value.npcPictureOverrides))
        && (reader.version() < SaveVersionGeneratedNpcOverrides || readValue(reader, value.npcProfessionOverrides))
        && (reader.version() < SaveVersionGeneratedNpcOverrides || readValue(reader, value.generatedNpcIdsByActorKey))
        && (reader.version() < SaveVersionGeneratedMercenaryRecruits
            || readValue(reader, value.generatedMercenaryRecruitsByNpcId))
        && readValue(reader, value.npcItemOverrides)
        && readValue(reader, value.actorItemOverrides)
        && (reader.version() < SaveVersionActorExtraItemOverrides
            || readValue(reader, value.actorExtraItemOverrides))
        && (reader.version() < SaveVersionMapLuaRuntimeOverlays || readValue(reader, value.monsterRelationOverrides))
        && (reader.version() < SaveVersionMapLuaRuntimeOverlays || readValue(reader, value.chestItemRequests))
        && readValue(reader, value.unavailableNpcIds)
        && (reader.version() < SaveVersionHiredNpcFollowers || readValue(reader, value.hiredNpcFollowers))
        && readValue(reader, value.dialogueState)
        && readValue(reader, value.decorVars)
        && readValue(reader, value.activeDecorationContext)
        && readValue(reader, value.messages)
        && readValue(reader, value.statusMessages)
        && readValue(reader, value.openedChestIds)
        && readValue(reader, value.grantedItems)
        && readValue(reader, value.grantedItemIds)
        && readValue(reader, value.removedItemIds)
        && readValue(reader, value.grantedAwardIds)
        && readValue(reader, value.removedAwardIds)
        && readValue(reader, value.portraitFxRequests)
        && readValue(reader, value.spellFxRequests)
        && readValue(reader, value.pendingDialogueContext)
        && readValue(reader, value.pendingMapMove)
        && readValue(reader, value.pendingMovie)
        && readPendingInputPromptForSave(reader, value)
        && readValue(reader, value.pendingArcomageGame)
        && readValue(reader, value.pendingSounds)
        && readValue(reader, value.lastAffectedMechanismIds)
        && readValue(reader, value.lastActivationResult)
        && readValue(reader, value.localOnLoadEventsExecuted)
        && readValue(reader, value.globalOnLoadEventsExecuted)
        && (reader.version() < SaveVersionActorExtraItemOverrides
            || readValue(reader, value.processedMapRespawnCount))
        && (reader.version() < SaveVersionMMergeCampfireDecorVars
            || readValue(reader, value.legacyCampFireDecorVars))
        && (reader.version() < SaveVersionSmallStatBarrels
            || readValue(reader, value.legacySmallBarrelDecorVars));

    if (!ok)
    {
        return false;
    }

    // Saves up to v3.29 kept requests that had been carried out, which put the item into the chest again.
    value.chestItemRequests.clear();

    value.activeHistoryContinentId = normalizedHistoryContinentId(value.activeHistoryContinentId);

    if (value.historyEventTimesByContinent.empty() && !value.historyEventTimes.empty())
    {
        value.historyEventTimesByContinent[1u] = value.historyEventTimes;
    }

    return true;
}

void writeValue(BinaryWriter &writer, const MapDeltaChest &value)
{
    writeValue(writer, value.chestTypeId);
    writeValue(writer, value.flags);
    writeValue(writer, value.rawItems);
    writeValue(writer, value.inventoryMatrix);
}

bool readValue(BinaryReader &reader, MapDeltaChest &value)
{
    return readValue(reader, value.chestTypeId)
        && readValue(reader, value.flags)
        && readValue(reader, value.rawItems)
        && readValue(reader, value.inventoryMatrix);
}

void writeValue(BinaryWriter &writer, const MapDeltaLocationInfo &value)
{
    writeValue(writer, value.respawnCount);
    writeValue(writer, value.lastRespawnDay);
    writeValue(writer, value.reputation);
    writeValue(writer, value.alertStatus);
    writeValue(writer, value.totalFacesCount);
    writeValue(writer, value.decorationCount);
    writeValue(writer, value.bmodelCount);
}

bool readValue(BinaryReader &reader, MapDeltaLocationInfo &value)
{
    return readValue(reader, value.respawnCount)
        && readValue(reader, value.lastRespawnDay)
        && readValue(reader, value.reputation)
        && readValue(reader, value.alertStatus)
        && readValue(reader, value.totalFacesCount)
        && readValue(reader, value.decorationCount)
        && readValue(reader, value.bmodelCount);
}

void writeValue(BinaryWriter &writer, const MapDeltaPersistentVariables &value)
{
    writeValue(writer, value.mapVars);
    writeValue(writer, value.decorVars);
}

bool readValue(BinaryReader &reader, MapDeltaPersistentVariables &value)
{
    return readValue(reader, value.mapVars)
        && readValue(reader, value.decorVars);
}

void writeValue(BinaryWriter &writer, const MapDeltaLocationTime &value)
{
    writeValue(writer, value.lastVisitTime);
    writeValue(writer, value.skyTextureName);
    writeValue(writer, value.weatherFlags);
    writeValue(writer, value.fogWeakDistance);
    writeValue(writer, value.fogStrongDistance);
    writeValue(writer, value.reserved);
}

bool readValue(BinaryReader &reader, MapDeltaLocationTime &value)
{
    return readValue(reader, value.lastVisitTime)
        && readValue(reader, value.skyTextureName)
        && readValue(reader, value.weatherFlags)
        && readValue(reader, value.fogWeakDistance)
        && readValue(reader, value.fogStrongDistance)
        && readValue(reader, value.reserved);
}

void writeValue(BinaryWriter &writer, const Mm9AiPlacementProfile &value)
{
    writeValue(writer, value.archetype);
    writeValue(writer, value.ranged);
    writeValue(writer, value.rangedWeapon);
    writeValue(writer, value.guardRefuge);
    writeValue(writer, value.throttle);
    writeValue(writer, value.alwaysEvade);
    writeValue(writer, value.evadeMinSeconds);
    writeValue(writer, value.evadeMaxSeconds);
    writeValue(writer, value.meleeWindowSeconds);
    writeValue(writer, value.spawnIn);
    writeValue(writer, value.deathSpawnMonsterId);
    writeValue(writer, value.passive);
    writeValue(writer, value.fromScene);
    writeValue(writer, value.footwork.has_value());

    if (value.footwork)
    {
        writeValue(writer, value.footwork->enabled);
        writeValue(writer, value.footwork->strafeAttackChance);
        writeValue(writer, value.footwork->evadeChance);
        writeValue(writer, value.footwork->tauntSeconds);
    }
}

bool readValue(BinaryReader &reader, Mm9AiPlacementProfile &value)
{
    bool hasFootwork = false;

    if (!readValue(reader, value.archetype)
        || !readValue(reader, value.ranged)
        || !readValue(reader, value.rangedWeapon)
        || !readValue(reader, value.guardRefuge)
        || !readValue(reader, value.throttle)
        || !readValue(reader, value.alwaysEvade)
        || !readValue(reader, value.evadeMinSeconds)
        || !readValue(reader, value.evadeMaxSeconds)
        || !readValue(reader, value.meleeWindowSeconds)
        || !readValue(reader, value.spawnIn)
        || !readValue(reader, value.deathSpawnMonsterId)
        || !readValue(reader, value.passive)
        || !readValue(reader, value.fromScene)
        || !readValue(reader, hasFootwork))
    {
        return false;
    }

    if (!hasFootwork)
    {
        value.footwork.reset();
        return true;
    }

    Mm9AiFootwork footwork = {};

    if (!readValue(reader, footwork.enabled)
        || !readValue(reader, footwork.strafeAttackChance)
        || !readValue(reader, footwork.evadeChance)
        || !readValue(reader, footwork.tauntSeconds))
    {
        return false;
    }

    value.footwork = footwork;
    return true;
}

void writeValue(BinaryWriter &writer, const Mm9AiPathStop &value)
{
    writeValue(writer, value.point);
    writeValue(writer, value.faces);
    writeValue(writer, value.faceYawRadians);
    writeValue(writer, value.ownWait);
    writeValue(writer, value.waitMinSeconds);
    writeValue(writer, value.waitMaxSeconds);
    writeValue(writer, value.clip);
    writeValue(writer, value.loop);
}

bool readValue(BinaryReader &reader, Mm9AiPathStop &value)
{
    return readValue(reader, value.point)
        && readValue(reader, value.faces)
        && readValue(reader, value.faceYawRadians)
        && readValue(reader, value.ownWait)
        && readValue(reader, value.waitMinSeconds)
        && readValue(reader, value.waitMaxSeconds)
        && readValue(reader, value.clip)
        && readValue(reader, value.loop);
}

void writeValue(BinaryWriter &writer, const Mm9AiRoutineClip &value)
{
    writeValue(writer, value.clip);
    writeValue(writer, value.seconds);
}

bool readValue(BinaryReader &reader, Mm9AiRoutineClip &value)
{
    return readValue(reader, value.clip) && readValue(reader, value.seconds);
}

void writeValue(BinaryWriter &writer, const Mm9AiRoutineStep &value)
{
    writeValue(writer, value.kind);
    writeValue(writer, value.point);
    writeValue(writer, value.faceYawRadians);
    writeValue(writer, value.clips);
    writeValue(writer, value.waitMinSeconds);
    writeValue(writer, value.waitMaxSeconds);
    writeValue(writer, value.chance);
    writeValue(writer, value.skip);
}

bool readValue(BinaryReader &reader, Mm9AiRoutineStep &value)
{
    return readValue(reader, value.kind)
        && readValue(reader, value.point)
        && readValue(reader, value.faceYawRadians)
        && readValue(reader, value.clips)
        && readValue(reader, value.waitMinSeconds)
        && readValue(reader, value.waitMaxSeconds)
        && readValue(reader, value.chance)
        && readValue(reader, value.skip);
}

void writeValue(BinaryWriter &writer, const Mm9AiRoutine &value)
{
    writeValue(writer, value.name);
    writeValue(writer, value.steps);
}

bool readValue(BinaryReader &reader, Mm9AiRoutine &value)
{
    return readValue(reader, value.name) && readValue(reader, value.steps);
}

void writeValue(BinaryWriter &writer, const MapDeltaHeldItem &value)
{
    writeValue(writer, value.model);
    writeValue(writer, value.node);
}

bool readValue(BinaryReader &reader, MapDeltaHeldItem &value)
{
    return readValue(reader, value.model) && readValue(reader, value.node);
}

void writeValue(BinaryWriter &writer, const Mm9AiPlacementRecord &value)
{
    const Mm9AiPlacement &settings = value.settings;
    writeValue(writer, settings.sight);
    writeValue(writer, settings.hearing);
    writeValue(writer, settings.runawayChance);
    writeValue(writer, settings.rangedType);
    writeValue(writer, settings.canBeResurrected);
    writeValue(writer, settings.wander);
    writeValue(writer, settings.wanderLeash);
    writeValue(writer, settings.wanderWaitMinSeconds);
    writeValue(writer, settings.wanderWaitMaxSeconds);
    writeValue(writer, settings.wanderTimeMinSeconds);
    writeValue(writer, settings.wanderTimeMaxSeconds);
    writeValue(writer, settings.pathRandom);
    writeValue(writer, settings.dormantUntil);
    writeValue(writer, settings.dormantPose);
    writeValue(writer, settings.hostility);
    writeValue(writer, settings.faction);
    writeValue(writer, settings.summoner);
    writeValue(writer, settings.startsDead);
    writeValue(writer, settings.boss);
    writeValue(writer, value.pathPoints);
    writeValue(writer, value.summonPoints);
    writeValue(writer, value.summonClass);
    writeValue(writer, value.script);
    writeValue(writer, value.scriptParams);
    writeValue(writer, value.hidingPlaces);
    writeValue(writer, settings.profile);
    writeValue(writer, value.pathStops);
    writeValue(writer, settings.idleClip);
    writeValue(writer, value.routines);
}

bool readValue(BinaryReader &reader, Mm9AiPlacementRecord &value)
{
    Mm9AiPlacement &settings = value.settings;
    return readValue(reader, settings.sight)
        && readValue(reader, settings.hearing)
        && readValue(reader, settings.runawayChance)
        && readValue(reader, settings.rangedType)
        && readValue(reader, settings.canBeResurrected)
        && readValue(reader, settings.wander)
        && readValue(reader, settings.wanderLeash)
        && readValue(reader, settings.wanderWaitMinSeconds)
        && readValue(reader, settings.wanderWaitMaxSeconds)
        && readValue(reader, settings.wanderTimeMinSeconds)
        && readValue(reader, settings.wanderTimeMaxSeconds)
        && readValue(reader, settings.pathRandom)
        && readValue(reader, settings.dormantUntil)
        && readValue(reader, settings.dormantPose)
        && readValue(reader, settings.hostility)
        && readValue(reader, settings.faction)
        && readValue(reader, settings.summoner)
        && readValue(reader, settings.startsDead)
        && readValue(reader, settings.boss)
        && readValue(reader, value.pathPoints)
        && readValue(reader, value.summonPoints)
        && readValue(reader, value.summonClass)
        && readValue(reader, value.script)
        && readValue(reader, value.scriptParams)
        && (reader.version() < SaveVersionActorMm9HidingPlaces || readValue(reader, value.hidingPlaces))
        && (reader.version() < SaveVersionActorMm9PlacementProfile ? (settings.profile.fromScene = true)
            : readValue(reader, settings.profile))
        && (reader.version() < SaveVersionMm9PathStops || readValue(reader, value.pathStops))
        && (reader.version() >= SaveVersionMm9IdleClip ? readValue(reader, settings.idleClip)
                                                       : (settings.profile.fromScene = true))
        && (reader.version() >= SaveVersionMm9Routines ? readValue(reader, value.routines)
                                                       : (settings.profile.fromScene = true));
}

void writeValue(BinaryWriter &writer, const MapDeltaActor &value)
{
    writeValue(writer, value.name);
    writeValue(writer, value.npcId);
    writeValue(writer, value.attributes);
    writeValue(writer, value.hp);
    writeValue(writer, value.hostilityType);
    writeValue(writer, value.monsterInfoId);
    writeValue(writer, value.monsterId);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.moveSpeed);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.spriteIds);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.currentActionAnimation);
    writeValue(writer, value.carriedItemId);
    writeValue(writer, value.group);
    writeValue(writer, value.ally);
    writeValue(writer, value.uniqueNameIndex);
    writeValue(writer, value.bolsterRewardMultiplier);
    const uint64_t diagnosticSourceActorIndex =
        value.diagnosticSourceActorIndex != static_cast<size_t>(-1)
            ? static_cast<uint64_t>(value.diagnosticSourceActorIndex)
            : std::numeric_limits<uint64_t>::max();
    writeValue(writer, diagnosticSourceActorIndex);
    writeValue(writer, value.mm9RudeId);
    writeValue(writer, value.mm9SourceObjectIndex);
    writeValue(writer, value.initialYawUnits);
    writeValue(writer, value.immobile);
    writeValue(writer, value.mm9CanReceiveDamage);
    writeValue(writer, value.mm9Civilian);
    writeValue(writer, value.mm9Guard);
    writeValue(writer, value.proceduralDeathLoot);
    writeValue(writer, value.rulesetFacts);
    writeValue(writer, value.spawnedAfterFill);
    writeValue(writer, value.summonerMemberIndex);
    writeValue(writer, value.keepsHeight);
    writeValue(writer, value.leashRadius);
    writeValue(writer, value.dormant);
    writeValue(writer, value.patrolPoints);
    writeValue(writer, value.mm9Ai);
    writeValue(writer, value.drawScale);
    writeValue(writer, value.posed);
    writeValue(writer, value.heldItems);
    writeValue(writer, value.fillPosition);
    writeValue(writer, value.fillSectorId);
    writeValue(writer, value.petKind);
    writeValue(writer, value.petOwnerPlayer);
}

bool readHitPoints(BinaryReader &reader, int32_t &value)
{
    if (reader.version() >= SaveVersionActorRulesetFacts)
    {
        return readValue(reader, value);
    }

    int16_t narrowHitPoints = 0;

    if (!readValue(reader, narrowHitPoints))
    {
        return false;
    }

    value = narrowHitPoints;
    return true;
}

bool readValue(BinaryReader &reader, MapDeltaActor &value)
{
    if (!(readValue(reader, value.name)
        && readValue(reader, value.npcId)
        && readValue(reader, value.attributes)
        && readHitPoints(reader, value.hp)
        && readValue(reader, value.hostilityType)
        && readValue(reader, value.monsterInfoId)
        && readValue(reader, value.monsterId)
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.moveSpeed)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.spriteIds)
        && readValue(reader, value.sectorId)
        && readValue(reader, value.currentActionAnimation)
        && (reader.version() < SaveVersionActorCarriedItem || readValue(reader, value.carriedItemId))
        && readValue(reader, value.group)
        && readValue(reader, value.ally)
        && readValue(reader, value.uniqueNameIndex)
        && (reader.version() < SaveVersionMonsterBolsterRewards || readValue(reader, value.bolsterRewardMultiplier))))
    {
        return false;
    }

    if (reader.version() >= SaveVersionActorDiagnosticSource)
    {
        uint64_t diagnosticSourceActorIndex = std::numeric_limits<uint64_t>::max();

        if (!readValue(reader, diagnosticSourceActorIndex))
        {
            return false;
        }

        value.diagnosticSourceActorIndex = static_cast<size_t>(-1);

        if (diagnosticSourceActorIndex != std::numeric_limits<uint64_t>::max()
            && diagnosticSourceActorIndex <= static_cast<uint64_t>(std::numeric_limits<size_t>::max()))
        {
            value.diagnosticSourceActorIndex = static_cast<size_t>(diagnosticSourceActorIndex);
        }
    }

    if (reader.version() >= SaveVersionMm9DialogueActors
        && (!readValue(reader, value.mm9RudeId)
            || !readValue(reader, value.mm9SourceObjectIndex)
            || !readValue(reader, value.initialYawUnits)
            || !readValue(reader, value.immobile)))
    {
        return false;
    }

    if (reader.version() >= SaveVersionMm9ActorReactions
        && (!readValue(reader, value.mm9CanReceiveDamage)
            || !readValue(reader, value.mm9Civilian)
            || !readValue(reader, value.mm9Guard)))
    {
        return false;
    }

    if (reader.version() >= SaveVersionActorProceduralDeathLoot
        && !readValue(reader, value.proceduralDeathLoot))
    {
        return false;
    }

    return (reader.version() < SaveVersionActorRulesetFacts || readValue(reader, value.rulesetFacts))
        && (reader.version() < SaveVersionActorSpawnedAfterFill || readValue(reader, value.spawnedAfterFill))
        && (reader.version() < SaveVersionActorSummoner || readValue(reader, value.summonerMemberIndex))
        && (reader.version() < SaveVersionActorKeepsHeight
            || (readValue(reader, value.keepsHeight) && readValue(reader, value.leashRadius)
                && readValue(reader, value.dormant)))
        && (reader.version() < SaveVersionActorPatrol || readValue(reader, value.patrolPoints))
        && (reader.version() < SaveVersionActorMm9AiPlacement || readValue(reader, value.mm9Ai))
        && (reader.version() < SaveVersionActorDrawScale || readValue(reader, value.drawScale))
        && (reader.version() < SaveVersionActorPosed || readValue(reader, value.posed))
        && (reader.version() < SaveVersionActorHeldItems || readValue(reader, value.heldItems))
        && (reader.version() < SaveVersionActorFillPosition
            || (readValue(reader, value.fillPosition) && readValue(reader, value.fillSectorId)))
        && (reader.version() < SaveVersionSummonerPets
            || (readValue(reader, value.petKind) && readValue(reader, value.petOwnerPlayer)));
}

void writeValue(BinaryWriter &writer, const MapDeltaSpriteObject &value)
{
    writeValue(writer, value.spriteId);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.velocityX);
    writeValue(writer, value.velocityY);
    writeValue(writer, value.velocityZ);
    writeValue(writer, value.yawAngle);
    writeValue(writer, value.soundId);
    writeValue(writer, value.attributes);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.timeSinceCreated);
    writeValue(writer, value.temporaryLifetime);
    writeValue(writer, value.glowRadiusMultiplier);
    writeValue(writer, value.spellId);
    writeValue(writer, value.spellLevel);
    writeValue(writer, value.spellSkill);
    writeValue(writer, value.field54);
    writeValue(writer, value.spellCasterPid);
    writeValue(writer, value.spellTargetPid);
    writeValue(writer, value.lodDistance);
    writeValue(writer, value.spellCasterAbility);
    writeValue(writer, value.initialX);
    writeValue(writer, value.initialY);
    writeValue(writer, value.initialZ);
    writeValue(writer, value.rawContainingItem);
    writeValue(writer, value.semanticSourceId);
    writeValue(writer, value.semanticLootContainerId);
    writeValue(writer, value.semanticPlacedPickup);
    writeValue(writer, value.semanticLootContainer);
    writeValue(writer, value.semanticPolicyHidden);
    writeValue(writer, value.heldItem);
    writeValue(writer, value.objectKey);
}

bool readValue(BinaryReader &reader, MapDeltaSpriteObject &value)
{
    return readValue(reader, value.spriteId)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.velocityX)
        && readValue(reader, value.velocityY)
        && readValue(reader, value.velocityZ)
        && readValue(reader, value.yawAngle)
        && readValue(reader, value.soundId)
        && readValue(reader, value.attributes)
        && readValue(reader, value.sectorId)
        && readValue(reader, value.timeSinceCreated)
        && readValue(reader, value.temporaryLifetime)
        && readValue(reader, value.glowRadiusMultiplier)
        && readValue(reader, value.spellId)
        && readValue(reader, value.spellLevel)
        && readValue(reader, value.spellSkill)
        && readValue(reader, value.field54)
        && readValue(reader, value.spellCasterPid)
        && readValue(reader, value.spellTargetPid)
        && readValue(reader, value.lodDistance)
        && readValue(reader, value.spellCasterAbility)
        && readValue(reader, value.initialX)
        && readValue(reader, value.initialY)
        && readValue(reader, value.initialZ)
        && readValue(reader, value.rawContainingItem)
        && (reader.version() < SaveVersionMm9IndoorSemanticWorldItems
            || (readValue(reader, value.semanticSourceId)
                && readValue(reader, value.semanticLootContainerId)
                && readValue(reader, value.semanticPlacedPickup)
                && readValue(reader, value.semanticLootContainer)
                && readValue(reader, value.semanticPolicyHidden)))
        && (reader.version() < SaveVersionIndoorHeldItems || readValue(reader, value.heldItem))
        && (reader.version() < SaveVersionSpriteObjectKeys || readValue(reader, value.objectKey));
}

void writeValue(BinaryWriter &writer, const MapDeltaDoor &value)
{
    writeValue(writer, value.slotIndex);
    writeValue(writer, value.attributes);
    writeValue(writer, value.doorId);
    writeValue(writer, value.timeSinceTriggered);
    writeValue(writer, value.directionX);
    writeValue(writer, value.directionY);
    writeValue(writer, value.directionZ);
    writeValue(writer, value.moveLength);
    writeValue(writer, value.openSpeed);
    writeValue(writer, value.closeSpeed);
    writeValue(writer, value.numVertices);
    writeValue(writer, value.numFaces);
    writeValue(writer, value.numSectors);
    writeValue(writer, value.numOffsets);
    writeValue(writer, value.state);
    writeValue(writer, value.vertexIds);
    writeValue(writer, value.faceIds);
    writeValue(writer, value.sectorIds);
    writeValue(writer, value.deltaUs);
    writeValue(writer, value.deltaVs);
    writeValue(writer, value.xOffsets);
    writeValue(writer, value.yOffsets);
    writeValue(writer, value.zOffsets);
}

bool readValue(BinaryReader &reader, MapDeltaDoor &value)
{
    return readValue(reader, value.slotIndex)
        && readValue(reader, value.attributes)
        && readValue(reader, value.doorId)
        && readValue(reader, value.timeSinceTriggered)
        && readValue(reader, value.directionX)
        && readValue(reader, value.directionY)
        && readValue(reader, value.directionZ)
        && readValue(reader, value.moveLength)
        && readValue(reader, value.openSpeed)
        && readValue(reader, value.closeSpeed)
        && readValue(reader, value.numVertices)
        && readValue(reader, value.numFaces)
        && readValue(reader, value.numSectors)
        && readValue(reader, value.numOffsets)
        && readValue(reader, value.state)
        && readValue(reader, value.vertexIds)
        && readValue(reader, value.faceIds)
        && readValue(reader, value.sectorIds)
        && readValue(reader, value.deltaUs)
        && readValue(reader, value.deltaVs)
        && readValue(reader, value.xOffsets)
        && readValue(reader, value.yOffsets)
        && readValue(reader, value.zOffsets);
}

void writeValue(BinaryWriter &writer, const MapDeltaMm9BarrelState &value)
{
    writeValue(writer, value.sourceObjectIndex);
    writeValue(writer, value.type);
    writeValue(writer, value.used);
}

bool readValue(BinaryReader &reader, MapDeltaMm9BarrelState &value)
{
    uint8_t rawType = 0;
    if (!readValue(reader, value.sourceObjectIndex)
        || !readValue(reader, rawType)
        || !readValue(reader, value.used)
        || rawType < static_cast<uint8_t>(Mm9BarrelType::RedMight)
        || rawType > static_cast<uint8_t>(Mm9BarrelType::Water))
    {
        return false;
    }
    value.type = static_cast<Mm9BarrelType>(rawType);
    return true;
}

void writeValue(BinaryWriter &writer, const MapDeltaData &value)
{
    writeValue(writer, value.locationInfo);
    writeValue(writer, value.fullyRevealedCells);
    writeValue(writer, value.partiallyRevealedCells);
    writeValue(writer, value.visibleOutlines);
    writeValue(writer, value.faceAttributes);
    writeValue(writer, value.decorationFlags);
    writeValue(writer, value.actors);
    writeValue(writer, value.spriteObjects);
    writeValue(writer, value.chests);
    writeValue(writer, value.doorSlotCount);
    writeValue(writer, value.doors);
    writeValue(writer, value.doorsData);
    writeValue(writer, value.eventVariables);
    writeValue(writer, value.locationTime);
    writeValue(writer, value.mm9Barrels);
    writeValue(writer, value.takenWorldItems);
}

bool readValue(BinaryReader &reader, MapDeltaData &value)
{
    return readValue(reader, value.locationInfo)
        && readValue(reader, value.fullyRevealedCells)
        && readValue(reader, value.partiallyRevealedCells)
        && readValue(reader, value.visibleOutlines)
        && readValue(reader, value.faceAttributes)
        && readValue(reader, value.decorationFlags)
        && readValue(reader, value.actors)
        && readValue(reader, value.spriteObjects)
        && readValue(reader, value.chests)
        && readValue(reader, value.doorSlotCount)
        && readValue(reader, value.doors)
        && readValue(reader, value.doorsData)
        && readValue(reader, value.eventVariables)
        && readValue(reader, value.locationTime)
        && (reader.version() < SaveVersionMm9Barrels || readValue(reader, value.mm9Barrels))
        && (reader.version() < SaveVersionTakenWorldItems || readValue(reader, value.takenWorldItems));
}

void writeValue(BinaryWriter &writer, const ScriptedEventTimerDefinition &value)
{
    writeValue(writer, value.scope);
    writeValue(writer, value.origin);
    writeValue(writer, value.triggerKind);
    writeValue(writer, value.scheduleKind);
    writeValue(writer, value.eventId);
    writeValue(writer, value.sourceEventId);
    writeValue(writer, value.triggerStep);
    writeValue(writer, value.registrationIndex);
    writeValue(writer, value.repeating);
    writeValue(writer, value.intervalHalfMinutes);
    writeValue(writer, value.startHour);
    writeValue(writer, value.startMinute);
    writeValue(writer, value.startSecond);
    writeValue(writer, value.intervalGameMinutes);
    writeValue(writer, value.initialDelayGameMinutes);
}

bool readValue(BinaryReader &reader, ScriptedEventTimerDefinition &value)
{
    return readValue(reader, value.scope)
        && readValue(reader, value.origin)
        && readValue(reader, value.triggerKind)
        && readValue(reader, value.scheduleKind)
        && readValue(reader, value.eventId)
        && readValue(reader, value.sourceEventId)
        && readValue(reader, value.triggerStep)
        && readValue(reader, value.registrationIndex)
        && readValue(reader, value.repeating)
        && readValue(reader, value.intervalHalfMinutes)
        && readValue(reader, value.startHour)
        && readValue(reader, value.startMinute)
        && readValue(reader, value.startSecond)
        && readValue(reader, value.intervalGameMinutes)
        && readValue(reader, value.initialDelayGameMinutes);
}

void writeValue(BinaryWriter &writer, const ScriptedEventTimerState &value)
{
    writeValue(writer, value.definition);
    writeValue(writer, value.nextAlarmGameMinutes);
    writeValue(writer, value.eligibleGameMinutes);
    writeValue(writer, value.hasFired);
    writeValue(writer, value.initialCalendarFirePending);
    writeValue(writer, value.migratedFromLegacySave);
    writeValue(writer, value.migratedRemainingGameMinutes);
    writeValue(writer, value.stopped);
}

bool readValue(BinaryReader &reader, ScriptedEventTimerState &value)
{
    return readValue(reader, value.definition)
        && readValue(reader, value.nextAlarmGameMinutes)
        && readValue(reader, value.eligibleGameMinutes)
        && readValue(reader, value.hasFired)
        && readValue(reader, value.initialCalendarFirePending)
        && readValue(reader, value.migratedFromLegacySave)
        && readValue(reader, value.migratedRemainingGameMinutes)
        && (reader.version() < SaveVersionStoppedTimers || readValue(reader, value.stopped));
}

struct LegacyOutdoorTimerState
{
    uint16_t eventId = 0;
    bool repeating = false;
    float intervalGameMinutes = 0.0f;
    float remainingGameMinutes = 0.0f;
    std::optional<int> targetHour;
    bool hasFired = false;
};

bool readValue(BinaryReader &reader, LegacyOutdoorTimerState &value)
{
    return readValue(reader, value.eventId)
        && readValue(reader, value.repeating)
        && readValue(reader, value.intervalGameMinutes)
        && readValue(reader, value.remainingGameMinutes)
        && readValue(reader, value.targetHour)
        && readValue(reader, value.hasFired);
}

struct LegacyIndoorTimerState
{
    uint16_t eventId = 0;
    bool repeating = false;
    int targetHour = 0;
    float intervalGameMinutes = 0.0f;
    float remainingGameMinutes = 0.0f;
    bool hasFired = false;
};

bool readValue(BinaryReader &reader, LegacyIndoorTimerState &value)
{
    return readValue(reader, value.eventId)
        && readValue(reader, value.repeating)
        && readValue(reader, value.targetHour)
        && readValue(reader, value.intervalGameMinutes)
        && readValue(reader, value.remainingGameMinutes)
        && readValue(reader, value.hasFired);
}

ScriptedEventTimerState migrateLegacyTimerState(
    uint16_t eventId,
    bool repeating,
    float intervalGameMinutes,
    float remainingGameMinutes,
    bool hasFired,
    uint32_t registrationIndex)
{
    ScriptedEventTimerState state = {};
    state.definition.scope = ScriptedEventScope::Map;
    state.definition.origin = ScriptedEventTimerOrigin::Native;
    state.definition.scheduleKind = ScriptedEventTimerScheduleKind::Relative;
    state.definition.eventId = eventId;
    state.definition.sourceEventId = eventId;
    state.definition.registrationIndex = registrationIndex;
    state.definition.repeating = repeating;
    state.definition.intervalGameMinutes = intervalGameMinutes;
    state.hasFired = hasFired;
    state.migratedFromLegacySave = true;
    state.migratedRemainingGameMinutes = remainingGameMinutes;
    return state;
}

bool readOutdoorTimerStates(BinaryReader &reader, std::vector<ScriptedEventTimerState> &values)
{
    if (reader.version() >= SaveVersionLegacyEvtTimers)
    {
        return readValue(reader, values);
    }

    std::vector<LegacyOutdoorTimerState> legacyValues;
    if (!readValue(reader, legacyValues))
    {
        return false;
    }

    values.clear();
    values.reserve(legacyValues.size());

    for (size_t index = 0; index < legacyValues.size(); ++index)
    {
        const LegacyOutdoorTimerState &legacyValue = legacyValues[index];
        values.push_back(migrateLegacyTimerState(
            legacyValue.eventId,
            legacyValue.repeating,
            legacyValue.intervalGameMinutes,
            legacyValue.remainingGameMinutes,
            legacyValue.hasFired,
            static_cast<uint32_t>(index + 1)));
    }

    return true;
}

bool readIndoorTimerStates(BinaryReader &reader, std::vector<ScriptedEventTimerState> &values)
{
    if (reader.version() >= SaveVersionLegacyEvtTimers)
    {
        return readValue(reader, values);
    }

    std::vector<LegacyIndoorTimerState> legacyValues;
    if (!readValue(reader, legacyValues))
    {
        return false;
    }

    values.clear();
    values.reserve(legacyValues.size());

    for (size_t index = 0; index < legacyValues.size(); ++index)
    {
        const LegacyIndoorTimerState &legacyValue = legacyValues[index];
        values.push_back(migrateLegacyTimerState(
            legacyValue.eventId,
            legacyValue.repeating,
            legacyValue.intervalGameMinutes,
            legacyValue.remainingGameMinutes,
            legacyValue.hasFired,
            static_cast<uint32_t>(index + 1)));
    }

    return true;
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::MapActorState &value)
{
    writeValue(writer, value.actorId);
    writeValue(writer, value.monsterId);
    writeValue(writer, value.displayName);
    writeValue(writer, value.uniqueNameId);
    writeValue(writer, value.spawnedAtRuntime);
    writeValue(writer, value.fromSpawnPoint);
    writeValue(writer, value.spawnPointIndex);
    writeValue(writer, value.group);
    writeValue(writer, value.ally);
    writeValue(writer, value.hostilityType);
    writeValue(writer, value.specialItemId);
    writeValue(writer, value.currentHp);
    writeValue(writer, value.maxHp);
    writeValue(writer, value.bolsterRewardMultiplier);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.preciseX);
    writeValue(writer, value.preciseY);
    writeValue(writer, value.preciseZ);
    writeValue(writer, value.homeX);
    writeValue(writer, value.homeY);
    writeValue(writer, value.homeZ);
    writeValue(writer, value.homePreciseX);
    writeValue(writer, value.homePreciseY);
    writeValue(writer, value.homePreciseZ);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.moveSpeed);
    writeValue(writer, value.armorClass);
    writeValue(writer, value.immobile);
    writeValue(writer, value.attack1DamageDiceRolls);
    writeValue(writer, value.attack1DamageDiceSides);
    writeValue(writer, value.attack1DamageBonus);
    writeValue(writer, value.attack2DamageDiceRolls);
    writeValue(writer, value.attack2DamageDiceSides);
    writeValue(writer, value.attack2DamageBonus);
    writeValue(writer, value.spell1SkillLevel);
    writeValue(writer, value.spell1SkillMastery);
    writeValue(writer, value.spell2SkillLevel);
    writeValue(writer, value.spell2SkillMastery);
    writeValue(writer, value.spriteFrameIndex);
    writeValue(writer, value.actionSpriteFrameIndices);
    writeValue(writer, value.useStaticSpriteFrame);
    writeValue(writer, value.hostileToParty);
    writeValue(writer, value.isDead);
    writeValue(writer, value.isInvisible);
    writeValue(writer, value.hasDetectedParty);
    writeValue(writer, value.aiState);
    writeValue(writer, value.animation);
    writeValue(writer, value.animationTimeTicks);
    writeValue(writer, value.recoverySeconds);
    writeValue(writer, value.attackAnimationSeconds);
    writeValue(writer, value.attackCooldownSeconds);
    writeValue(writer, value.idleDecisionSeconds);
    writeValue(writer, value.actionSeconds);
    writeValue(writer, value.moveDirectionX);
    writeValue(writer, value.moveDirectionY);
    writeValue(writer, value.velocityX);
    writeValue(writer, value.velocityY);
    writeValue(writer, value.velocityZ);
    writeValue(writer, value.yawRadians);
    writeValue(writer, value.slowRemainingSeconds);
    writeValue(writer, value.slowMoveMultiplier);
    writeValue(writer, value.slowRecoveryMultiplier);
    writeValue(writer, value.stunRemainingSeconds);
    writeValue(writer, value.paralyzeRemainingSeconds);
    writeValue(writer, value.fearRemainingSeconds);
    writeValue(writer, value.blindRemainingSeconds);
    writeValue(writer, value.controlRemainingSeconds);
    writeValue(writer, value.controlMode);
    writeValue(writer, value.shrinkRemainingSeconds);
    writeValue(writer, value.shrinkDamageMultiplier);
    writeValue(writer, value.shrinkArmorClassMultiplier);
    writeValue(writer, value.armorClassHalvedRemainingSeconds);
    writeValue(writer, value.darkGraspRemainingSeconds);
    writeValue(writer, value.silenceRemainingSeconds);
    writeValue(writer, value.moveSlowRemainingSeconds);
    writeValue(writer, value.moveSlowMultiplier);
    writeValue(writer, value.demoralizeRemainingSeconds);
    writeValue(writer, value.idleDecisionCount);
    writeValue(writer, value.pursueDecisionCount);
    writeValue(writer, value.attackDecisionCount);
    writeValue(writer, value.attackImpactTriggered);
    writeValue(writer, value.queuedAttackAbility);
    writeValue(writer, value.movementState);
    writeValue(writer, value.movementStateInitialized);
    writeValue(writer, value.npcId);
    writeValue(writer, value.aiType);
    writeValue(writer, value.canFly);
    writeValue(writer, value.attack1DamageType);
    writeValue(writer, value.attack2DamageType);
    writeValue(writer, value.spell1Id);
    writeValue(writer, value.spell1DamageType);
    writeValue(writer, value.spell1CastSupported);
    writeValue(writer, value.spell2Id);
    writeValue(writer, value.spell2DamageType);
    writeValue(writer, value.spell2CastSupported);
    writeValue(writer, value.wanderRadius);
    writeValue(writer, value.generatedAttack2);
    writeValue(writer, value.generatedAttack2IsRanged);
    writeValue(writer, value.copyAttack1DamageToAttack2);
    writeValue(writer, value.generatedAttack2MissileType);
    writeValue(writer, value.generatedAttack2Chance);
    writeValue(writer, value.generatedSpell1UseChance);
    writeValue(writer, value.generatedSpell2UseChance);
    writeValue(writer, value.alertStatusBit);
    writeValue(writer, value.bloodSplatSpawned);
    writeValue(writer, value.dayOfProtectionRemainingSeconds);
    writeValue(writer, value.dayOfProtectionPower);
    writeValue(writer, value.hourOfPowerRemainingSeconds);
    writeValue(writer, value.hourOfPowerPower);
    writeValue(writer, value.painReflectionRemainingSeconds);
    writeValue(writer, value.hammerhandsRemainingSeconds);
    writeValue(writer, value.hammerhandsPower);
    writeValue(writer, value.hasteRemainingSeconds);
    writeValue(writer, value.shieldRemainingSeconds);
    writeValue(writer, value.stoneskinRemainingSeconds);
    writeValue(writer, value.stoneskinPower);
    writeValue(writer, value.blessRemainingSeconds);
    writeValue(writer, value.blessPower);
    writeValue(writer, value.fateRemainingSeconds);
    writeValue(writer, value.fatePower);
    writeValue(writer, value.heroismRemainingSeconds);
    writeValue(writer, value.heroismPower);
    writeValue(writer, value.crowdSideLockRemainingSeconds);
    writeValue(writer, value.crowdNoProgressSeconds);
    writeValue(writer, value.crowdLastEdgeDistance);
    writeValue(writer, value.crowdRetreatRemainingSeconds);
    writeValue(writer, value.crowdStandRemainingSeconds);
    writeValue(writer, value.crowdProbeX);
    writeValue(writer, value.crowdProbeY);
    writeValue(writer, value.crowdProbeEdgeDistance);
    writeValue(writer, value.crowdProbeElapsedSeconds);
    writeValue(writer, value.crowdEscapeAttempts);
    writeValue(writer, value.crowdSideSign);
    writeValue(writer, value.suppressLowHealthFlee);
    writeValue(writer, value.mm9RudeId);
    writeValue(writer, value.usesMm9ActorRules);
    writeValue(writer, value.canReceiveDamage);
    writeValue(writer, value.mm9Civilian);
    writeValue(writer, value.mm9Guard);
    writeValue(writer, value.mm9FleeingFromParty);
    writeValue(writer, value.mm9FleeRemainingSeconds);
    writeValue(writer, value.mm9HelpCooldownSeconds);
    writeValue(writer, value.mm9PlayerHitCount);
    writeValue(writer, value.proceduralDeathLoot);
    writeValue(writer, value.rulesetFacts);
    writeValue(writer, value.summonerMemberIndex);
    writeValue(writer, value.provokedByParty);
    writeValue(writer, value.dormant);
    writeValue(writer, value.angeredByParty);
    writeValue(writer, value.nearby);
    writeValue(writer, value.mm9Ai);
    writeValue(writer, value.drawScale);
    writeValue(writer, value.patrolPoints);
    writeValue(writer, value.heldItems);
    writeValue(writer, value.aggressor);
    if (value.spawnedAtRuntime)
    {
        writeValue(writer, value.spawnYawRadians);
    }
    writeValue(writer, value.arcane);
    writeValue(writer, value.petKind);
    writeValue(writer, value.petOwnerPlayer);
    writeValue(writer, value.mm9World.podOwnerActorIndex);
    writeValue(writer, value.mm9World.launchedPods);
}

// Versions 133-168 saved the reach of a far hit after provokedByParty; it is read and dropped.
bool skipProvokedAttackReach(BinaryReader &reader)
{
    float provokedAttackReach = 0.0f;
    return reader.version() < SaveVersionOutdoorProvokedAttackReach
        || reader.version() >= SaveVersionNoProvokedAttackReach
        || readValue(reader, provokedAttackReach);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::MapActorState &value)
{
    const bool readActor = readValue(reader, value.actorId)
        && readValue(reader, value.monsterId)
        && readValue(reader, value.displayName)
        && readValue(reader, value.uniqueNameId)
        && readValue(reader, value.spawnedAtRuntime)
        && readValue(reader, value.fromSpawnPoint)
        && readValue(reader, value.spawnPointIndex)
        && readValue(reader, value.group)
        && readValue(reader, value.ally)
        && readValue(reader, value.hostilityType)
        && readValue(reader, value.specialItemId)
        && readValue(reader, value.currentHp)
        && readValue(reader, value.maxHp)
        && (reader.version() < SaveVersionMonsterBolsterRewards || readValue(reader, value.bolsterRewardMultiplier))
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.preciseX)
        && readValue(reader, value.preciseY)
        && readValue(reader, value.preciseZ)
        && readValue(reader, value.homeX)
        && readValue(reader, value.homeY)
        && readValue(reader, value.homeZ)
        && readValue(reader, value.homePreciseX)
        && readValue(reader, value.homePreciseY)
        && readValue(reader, value.homePreciseZ)
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.moveSpeed)
        && (reader.version() < SaveVersionOutdoorActorBolsterCache
            || (readValue(reader, value.armorClass)
                && readValue(reader, value.immobile)
                && (reader.version() < SaveVersionMonsterBolsterDamageDice
                    || (readValue(reader, value.attack1DamageDiceRolls)
                        && readValue(reader, value.attack1DamageDiceSides)))
                && readValue(reader, value.attack1DamageBonus)
                && (reader.version() < SaveVersionMonsterBolsterDamageDice
                    || (readValue(reader, value.attack2DamageDiceRolls)
                        && readValue(reader, value.attack2DamageDiceSides)))
                && readValue(reader, value.attack2DamageBonus)
                && readValue(reader, value.spell1SkillLevel)
                && readValue(reader, value.spell1SkillMastery)
                && readValue(reader, value.spell2SkillLevel)
                && readValue(reader, value.spell2SkillMastery)))
        && readValue(reader, value.spriteFrameIndex)
        && readValue(reader, value.actionSpriteFrameIndices)
        && readValue(reader, value.useStaticSpriteFrame)
        && readValue(reader, value.hostileToParty)
        && readValue(reader, value.isDead)
        && readValue(reader, value.isInvisible)
        && readValue(reader, value.hasDetectedParty)
        && readValue(reader, value.aiState)
        && readValue(reader, value.animation)
        && readValue(reader, value.animationTimeTicks)
        && readValue(reader, value.recoverySeconds)
        && readValue(reader, value.attackAnimationSeconds)
        && readValue(reader, value.attackCooldownSeconds)
        && readValue(reader, value.idleDecisionSeconds)
        && readValue(reader, value.actionSeconds)
        && readValue(reader, value.moveDirectionX)
        && readValue(reader, value.moveDirectionY)
        && readValue(reader, value.velocityX)
        && readValue(reader, value.velocityY)
        && readValue(reader, value.velocityZ)
        && readValue(reader, value.yawRadians)
        && readValue(reader, value.slowRemainingSeconds)
        && readValue(reader, value.slowMoveMultiplier)
        && readValue(reader, value.slowRecoveryMultiplier)
        && readValue(reader, value.stunRemainingSeconds)
        && readValue(reader, value.paralyzeRemainingSeconds)
        && readValue(reader, value.fearRemainingSeconds)
        && readValue(reader, value.blindRemainingSeconds)
        && readValue(reader, value.controlRemainingSeconds)
        && readValue(reader, value.controlMode)
        && readValue(reader, value.shrinkRemainingSeconds)
        && readValue(reader, value.shrinkDamageMultiplier)
        && readValue(reader, value.shrinkArmorClassMultiplier)
        && (reader.version() < SaveVersionCombatEffectState
            || readValue(reader, value.armorClassHalvedRemainingSeconds))
        && readValue(reader, value.darkGraspRemainingSeconds)
        && (reader.version() < SaveVersionSoloArchetypes
            || (readValue(reader, value.silenceRemainingSeconds)
                && readValue(reader, value.moveSlowRemainingSeconds)
                && readValue(reader, value.moveSlowMultiplier)
                && readValue(reader, value.demoralizeRemainingSeconds)))
        && readValue(reader, value.idleDecisionCount)
        && readValue(reader, value.pursueDecisionCount)
        && readValue(reader, value.attackDecisionCount)
        && readValue(reader, value.attackImpactTriggered)
        && readValue(reader, value.queuedAttackAbility)
        && readValue(reader, value.movementState)
        && readValue(reader, value.movementStateInitialized)
        && (reader.version() < SaveVersionOutdoorRuntimeSaveParity
            || (readValue(reader, value.npcId)
                && readValue(reader, value.aiType)
                && readValue(reader, value.canFly)
                && readValue(reader, value.attack1DamageType)
                && readValue(reader, value.attack2DamageType)
                && readValue(reader, value.spell1Id)
                && readValue(reader, value.spell1DamageType)
                && readValue(reader, value.spell1CastSupported)
                && readValue(reader, value.spell2Id)
                && readValue(reader, value.spell2DamageType)
                && readValue(reader, value.spell2CastSupported)
                && readValue(reader, value.wanderRadius)
                && readValue(reader, value.generatedAttack2)
                && readValue(reader, value.generatedAttack2IsRanged)
                && readValue(reader, value.copyAttack1DamageToAttack2)
                && readValue(reader, value.generatedAttack2MissileType)
                && readValue(reader, value.generatedAttack2Chance)
                && readValue(reader, value.generatedSpell1UseChance)
                && readValue(reader, value.generatedSpell2UseChance)
                && readValue(reader, value.alertStatusBit)
                && readValue(reader, value.bloodSplatSpawned)
                && readValue(reader, value.dayOfProtectionRemainingSeconds)
                && readValue(reader, value.dayOfProtectionPower)
                && readValue(reader, value.hourOfPowerRemainingSeconds)
                && readValue(reader, value.hourOfPowerPower)
                && readValue(reader, value.painReflectionRemainingSeconds)
                && readValue(reader, value.hammerhandsRemainingSeconds)
                && readValue(reader, value.hammerhandsPower)
                && readValue(reader, value.hasteRemainingSeconds)
                && readValue(reader, value.shieldRemainingSeconds)
                && readValue(reader, value.stoneskinRemainingSeconds)
                && readValue(reader, value.stoneskinPower)
                && readValue(reader, value.blessRemainingSeconds)
                && readValue(reader, value.blessPower)
                && readValue(reader, value.fateRemainingSeconds)
                && readValue(reader, value.fatePower)
                && readValue(reader, value.heroismRemainingSeconds)
                && readValue(reader, value.heroismPower)
                && readValue(reader, value.crowdSideLockRemainingSeconds)
                && readValue(reader, value.crowdNoProgressSeconds)
                && readValue(reader, value.crowdLastEdgeDistance)
                && readValue(reader, value.crowdRetreatRemainingSeconds)
                && readValue(reader, value.crowdStandRemainingSeconds)
                && readValue(reader, value.crowdProbeX)
                && readValue(reader, value.crowdProbeY)
                && readValue(reader, value.crowdProbeEdgeDistance)
                && readValue(reader, value.crowdProbeElapsedSeconds)
                && readValue(reader, value.crowdEscapeAttempts)
                && readValue(reader, value.crowdSideSign)
                && readValue(reader, value.suppressLowHealthFlee)))
        && (reader.version() < SaveVersionMm9DialogueActors || readValue(reader, value.mm9RudeId))
        && (reader.version() < SaveVersionMm9ActorReactions
            || (readValue(reader, value.usesMm9ActorRules)
                && readValue(reader, value.canReceiveDamage)
                && readValue(reader, value.mm9Civilian)
                && readValue(reader, value.mm9Guard)
                && readValue(reader, value.mm9FleeingFromParty)
                && readValue(reader, value.mm9FleeRemainingSeconds)
                && readValue(reader, value.mm9HelpCooldownSeconds)
                && readValue(reader, value.mm9PlayerHitCount)))
        && (reader.version() < SaveVersionActorProceduralDeathLoot
            || readValue(reader, value.proceduralDeathLoot))
        && (reader.version() < SaveVersionActorRulesetFacts || readValue(reader, value.rulesetFacts))
        && (reader.version() < SaveVersionActorSummoner || readValue(reader, value.summonerMemberIndex))
        && (reader.version() < SaveVersionOutdoorProvokedActors || readValue(reader, value.provokedByParty))
        && skipProvokedAttackReach(reader)
        && (reader.version() < SaveVersionActorDormant || readValue(reader, value.dormant))
        && (reader.version() < SaveVersionActorAngeredByParty || readValue(reader, value.angeredByParty))
        && (reader.version() < SaveVersionOutdoorNearby || readValue(reader, value.nearby))
        && (reader.version() < SaveVersionOutdoorSpawnMm9AiPlacement || readValue(reader, value.mm9Ai))
        && (reader.version() < SaveVersionActorDrawScale || readValue(reader, value.drawScale))
        && (reader.version() < SaveVersionOutdoorSpawnPatrol || readValue(reader, value.patrolPoints))
        && (reader.version() < SaveVersionActorHeldItems || readValue(reader, value.heldItems))
        && (reader.version() < SaveVersionOutdoorAggressor || readValue(reader, value.aggressor));
    if (!readActor)
    {
        return false;
    }

    if (value.spawnedAtRuntime)
    {
        // Older saves stored only the live yaw. Keep the facing the player saw when the game was saved.
        value.spawnYawRadians = value.yawRadians;

        if (reader.version() >= SaveVersionOutdoorSpawnYaw && !readValue(reader, value.spawnYawRadians))
        {
            return false;
        }
    }

    return (reader.version() < SaveVersionArcaneActorState || readValue(reader, value.arcane))
        && (reader.version() < SaveVersionSummonerPets
            || (readValue(reader, value.petKind) && readValue(reader, value.petOwnerPlayer)))
        && (reader.version() < SaveVersionLobberPods
            || (readValue(reader, value.mm9World.podOwnerActorIndex)
                && readValue(reader, value.mm9World.launchedPods)));
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::ChestItemState &value)
{
    writeValue(writer, value.item);
    writeValue(writer, value.itemId);
    writeValue(writer, value.quantity);
    writeValue(writer, value.goldAmount);
    writeValue(writer, value.goldRollCount);
    writeValue(writer, value.isGold);
    writeValue(writer, value.width);
    writeValue(writer, value.height);
    writeValue(writer, value.gridX);
    writeValue(writer, value.gridY);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::ChestItemState &value)
{
    return readValue(reader, value.item)
        && readValue(reader, value.itemId)
        && readValue(reader, value.quantity)
        && readValue(reader, value.goldAmount)
        && readValue(reader, value.goldRollCount)
        && readValue(reader, value.isGold)
        && readValue(reader, value.width)
        && readValue(reader, value.height)
        && readValue(reader, value.gridX)
        && readValue(reader, value.gridY);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::ChestViewState &value)
{
    writeValue(writer, value.chestId);
    writeValue(writer, value.chestTypeId);
    writeValue(writer, value.flags);
    writeValue(writer, value.gridWidth);
    writeValue(writer, value.gridHeight);
    writeValue(writer, value.items);
    writeValue(writer, value.hiddenItems);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::ChestViewState &value)
{
    return readValue(reader, value.chestId)
        && readValue(reader, value.chestTypeId)
        && readValue(reader, value.flags)
        && readValue(reader, value.gridWidth)
        && readValue(reader, value.gridHeight)
        && readValue(reader, value.items)
        && readValue(reader, value.hiddenItems);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::CorpseViewState &value)
{
    writeValue(writer, value.fromSummonedMonster);
    writeValue(writer, value.sourceIndex);
    writeValue(writer, value.title);
    writeValue(writer, value.items);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::CorpseViewState &value)
{
    return readValue(reader, value.fromSummonedMonster)
        && readValue(reader, value.sourceIndex)
        && readValue(reader, value.title)
        && readValue(reader, value.items);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::WorldItemState &value)
{
    writeValue(writer, value.worldItemId);
    writeValue(writer, value.item);
    writeValue(writer, value.goldAmount);
    writeValue(writer, value.isGold);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.objectSpriteId);
    writeValue(writer, value.objectSpriteFrameIndex);
    writeValue(writer, value.objectFlags);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.soundId);
    writeValue(writer, value.attributes);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.objectName);
    writeValue(writer, value.objectSpriteName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.velocityX);
    writeValue(writer, value.velocityY);
    writeValue(writer, value.velocityZ);
    writeValue(writer, value.initialX);
    writeValue(writer, value.initialY);
    writeValue(writer, value.initialZ);
    writeValue(writer, value.timeSinceCreatedTicks);
    writeValue(writer, value.lifetimeTicks);
    writeValue(writer, value.spawnedByPlayer);
    writeValue(writer, value.isExpired);
    writeValue(writer, value.semanticSourceId);
    writeValue(writer, value.semanticPlacedPickup);
    writeValue(writer, value.semanticLootContainerId);
    writeValue(writer, value.semanticLootContainer);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::WorldItemState &value)
{
    return readValue(reader, value.worldItemId)
        && readValue(reader, value.item)
        && readValue(reader, value.goldAmount)
        && readValue(reader, value.isGold)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.objectSpriteId)
        && readValue(reader, value.objectSpriteFrameIndex)
        && readValue(reader, value.objectFlags)
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.soundId)
        && readValue(reader, value.attributes)
        && readValue(reader, value.sectorId)
        && readValue(reader, value.objectName)
        && readValue(reader, value.objectSpriteName)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.velocityX)
        && readValue(reader, value.velocityY)
        && readValue(reader, value.velocityZ)
        && readValue(reader, value.initialX)
        && readValue(reader, value.initialY)
        && readValue(reader, value.initialZ)
        && readValue(reader, value.timeSinceCreatedTicks)
        && readValue(reader, value.lifetimeTicks)
        && readValue(reader, value.spawnedByPlayer)
        && readValue(reader, value.isExpired)
        && (reader.version() < SaveVersionMm9SemanticWorldItems
            || (readValue(reader, value.semanticSourceId)
                && readValue(reader, value.semanticPlacedPickup)
                && readValue(reader, value.semanticLootContainerId)
                && readValue(reader, value.semanticLootContainer)));
}

void writeValue(BinaryWriter &writer, const ArmageddonState &value)
{
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.casterMemberIndex);
    writeValue(writer, value.shakeStepsRemaining);
    writeValue(writer, value.shakeSequence);
    writeValue(writer, value.cameraShakeYawRadians);
    writeValue(writer, value.cameraShakePitchRadians);
}

void writeValue(BinaryWriter &writer, const TimeStopState &value)
{
    writeValue(writer, value.remainingSeconds);
    writeValue(writer, value.totalSeconds);
    writeValue(writer, value.casterMemberIndex);
}

bool readValue(BinaryReader &reader, TimeStopState &value)
{
    // Saves 211 and 212 wrote whether the stop counted turns; a stop is real time only since 213 (it ends
    // turn-based combat).
    bool turnBasedBefore213 = false;
    return readValue(reader, value.remainingSeconds)
        && readValue(reader, value.totalSeconds)
        && readValue(reader, value.casterMemberIndex)
        && (reader.version() >= SaveVersionTimeStopRealTimeOnly || readValue(reader, turnBasedBefore213));
}

bool readValue(BinaryReader &reader, ArmageddonState &value)
{
    return readValue(reader, value.remainingSeconds)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.casterMemberIndex)
        && readValue(reader, value.shakeStepsRemaining)
        && readValue(reader, value.shakeSequence)
        && readValue(reader, value.cameraShakeYawRadians)
        && readValue(reader, value.cameraShakePitchRadians);
}

void writeValue(BinaryWriter &writer, const GameplayProjectileService::ProjectileState &value)
{
    writeValue(writer, value.projectileId);
    writeValue(writer, value.sourceKind);
    writeValue(writer, value.sourceId);
    writeValue(writer, value.sourcePartyMemberIndex);
    writeValue(writer, value.sourceWeaponId);
    writeValue(writer, value.castSpellId);
    writeValue(writer, value.sourceMonsterId);
    writeValue(writer, value.fromSummonedMonster);
    writeValue(writer, value.ability);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.objectSpriteId);
    writeValue(writer, value.objectSpriteFrameIndex);
    writeValue(writer, value.impactObjectDescriptionId);
    writeValue(writer, value.objectFlags);
    writeValue(writer, value.visualMode);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.spellId);
    writeValue(writer, value.effectSoundId);
    writeValue(writer, value.impactSoundIdOverride);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.objectName);
    writeValue(writer, value.objectSpriteName);
    writeValue(writer, value.sourceX);
    writeValue(writer, value.sourceY);
    writeValue(writer, value.sourceZ);
    writeValue(writer, value.firedDistance);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.velocityX);
    writeValue(writer, value.velocityY);
    writeValue(writer, value.velocityZ);
    writeValue(writer, value.damage);
    writeValue(writer, value.attackBonus);
    writeValue(writer, value.damageType);
    writeValue(writer, value.useActorHitChance);
    writeValue(writer, value.timeSinceCreatedTicks);
    writeValue(writer, value.lifetimeTickAccumulator);
    writeValue(writer, value.lifetimeTicks);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.isSettled);
    writeValue(writer, value.isExpired);
    writeValue(writer, value.shieldTier);
    writeValue(writer, value.explosionRadius);
    writeValue(writer, value.eventMissile);
    writeValue(writer, value.targetX);
    writeValue(writer, value.targetY);
    writeValue(writer, value.targetZ);
    writeValue(writer, value.homing.has_value());
    if (value.homing)
    {
        const GameplayProjectileService::ProjectileHoming &homing = *value.homing;
        writeValue(writer, homing.targetKind);
        writeValue(writer, static_cast<uint64_t>(homing.targetActorIndex));
        writeValue(writer, homing.targetActorId);
        writeValue(writer, homing.turnRadiansPerSecond);
        writeValue(writer, homing.maxSeconds);
        writeValue(writer, homing.expireAfter);
        writeValue(writer, homing.speed);
        writeValue(writer, homing.elapsedSeconds);
        writeValue(writer, homing.lost);
        writeValue(writer, homing.lockRadiansPerSecond);
    }
    writeValue(writer, value.falloutDamages);
}

// A homing missile keeps its target across a save (save version 135), with its shield tier, its explosion radius
// and an event missile's burst point.
bool readProjectileHoming(BinaryReader &reader, GameplayProjectileService::ProjectileState &value)
{
    bool hasHoming = false;
    if (!readValue(reader, value.shieldTier)
        || !readValue(reader, value.explosionRadius)
        || !readValue(reader, value.eventMissile)
        || !readValue(reader, value.targetX)
        || !readValue(reader, value.targetY)
        || !readValue(reader, value.targetZ)
        || !readValue(reader, hasHoming))
    {
        return false;
    }
    if (!hasHoming)
    {
        return true;
    }
    GameplayProjectileService::ProjectileHoming homing = {};
    uint64_t targetActorIndex = 0;
    if (!readValue(reader, homing.targetKind)
        || !readValue(reader, targetActorIndex)
        || !readValue(reader, homing.targetActorId)
        || !readValue(reader, homing.turnRadiansPerSecond)
        || !readValue(reader, homing.maxSeconds)
        || !readValue(reader, homing.expireAfter)
        || !readValue(reader, homing.speed)
        || !readValue(reader, homing.elapsedSeconds)
        || !readValue(reader, homing.lost)
        || !readValue(reader, homing.lockRadiansPerSecond))
    {
        return false;
    }
    homing.targetActorIndex = static_cast<size_t>(targetActorIndex);

    // An older save holds the lock cone of one 1/60 s projectile step: the same lock as a rate.
    if (reader.version() < SaveVersionHomingLockRate)
    {
        homing.lockRadiansPerSecond *= 60.0f;
    }

    value.homing = homing;
    return true;
}

bool readValue(BinaryReader &reader, GameplayProjectileService::ProjectileState &value)
{
    return readValue(reader, value.projectileId)
        && readValue(reader, value.sourceKind)
        && readValue(reader, value.sourceId)
        && readValue(reader, value.sourcePartyMemberIndex)
        && (reader.version() < SaveVersionProjectileAttribution
            || (readValue(reader, value.sourceWeaponId) && readValue(reader, value.castSpellId)))
        && readValue(reader, value.sourceMonsterId)
        && readValue(reader, value.fromSummonedMonster)
        && readValue(reader, value.ability)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.objectSpriteId)
        && readValue(reader, value.objectSpriteFrameIndex)
        && readValue(reader, value.impactObjectDescriptionId)
        && readValue(reader, value.objectFlags)
        && (reader.version() < SaveVersionProjectileVisualMode || readValue(reader, value.visualMode))
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.spellId)
        && readValue(reader, value.effectSoundId)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.impactSoundIdOverride))
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.objectName)
        && readValue(reader, value.objectSpriteName)
        && readValue(reader, value.sourceX)
        && readValue(reader, value.sourceY)
        && readValue(reader, value.sourceZ)
        && (reader.version() < SaveVersionSoloArchetypes || readValue(reader, value.firedDistance))
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.velocityX)
        && readValue(reader, value.velocityY)
        && readValue(reader, value.velocityZ)
        && readValue(reader, value.damage)
        && readValue(reader, value.attackBonus)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.damageType))
        && readValue(reader, value.useActorHitChance)
        && readValue(reader, value.timeSinceCreatedTicks)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.lifetimeTickAccumulator))
        && readValue(reader, value.lifetimeTicks)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sectorId))
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.isSettled))
        && readValue(reader, value.isExpired)
        && (reader.version() < SaveVersionProjectileHoming || readProjectileHoming(reader, value))
        && (reader.version() < SaveVersionIceBlastShards || readValue(reader, value.falloutDamages));
}

void writeValue(BinaryWriter &writer, const GameplayProjectileService::ProjectileImpactState &value)
{
    writeValue(writer, value.effectId);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.objectSpriteId);
    writeValue(writer, value.objectSpriteFrameIndex);
    writeValue(writer, value.sourceObjectFlags);
    writeValue(writer, value.sourceSpellId);
    writeValue(writer, value.objectName);
    writeValue(writer, value.objectSpriteName);
    writeValue(writer, value.sourceObjectName);
    writeValue(writer, value.sourceObjectSpriteName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.timeSinceCreatedTicks);
    writeValue(writer, value.lifetimeTickAccumulator);
    writeValue(writer, value.lifetimeTicks);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.freezeAnimation);
    writeValue(writer, value.isExpired);
}

bool readValue(BinaryReader &reader, GameplayProjectileService::ProjectileImpactState &value)
{
    return readValue(reader, value.effectId)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.objectSpriteId)
        && readValue(reader, value.objectSpriteFrameIndex)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sourceObjectFlags))
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sourceSpellId))
        && readValue(reader, value.objectName)
        && readValue(reader, value.objectSpriteName)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sourceObjectName))
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sourceObjectSpriteName))
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.timeSinceCreatedTicks)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.lifetimeTickAccumulator))
        && readValue(reader, value.lifetimeTicks)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.sectorId))
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.freezeAnimation))
        && readValue(reader, value.isExpired);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::FireSpikeTrapState &value)
{
    writeValue(writer, value.trapId);
    writeValue(writer, value.sourceKind);
    writeValue(writer, value.sourceId);
    writeValue(writer, value.sourcePartyMemberIndex);
    writeValue(writer, value.sourceMonsterId);
    writeValue(writer, value.fromSummonedMonster);
    writeValue(writer, value.ability);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.objectSpriteId);
    writeValue(writer, value.objectSpriteFrameIndex);
    writeValue(writer, value.impactObjectDescriptionId);
    writeValue(writer, value.objectFlags);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.spellId);
    writeValue(writer, value.effectSoundId);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.objectName);
    writeValue(writer, value.objectSpriteName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.timeSinceCreatedTicks);
    writeValue(writer, value.isExpired);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::FireSpikeTrapState &value)
{
    return readValue(reader, value.trapId)
        && readValue(reader, value.sourceKind)
        && readValue(reader, value.sourceId)
        && readValue(reader, value.sourcePartyMemberIndex)
        && readValue(reader, value.sourceMonsterId)
        && readValue(reader, value.fromSummonedMonster)
        && readValue(reader, value.ability)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.objectSpriteId)
        && readValue(reader, value.objectSpriteFrameIndex)
        && readValue(reader, value.impactObjectDescriptionId)
        && readValue(reader, value.objectFlags)
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.spellId)
        && readValue(reader, value.effectSoundId)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.objectName)
        && readValue(reader, value.objectSpriteName)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.timeSinceCreatedTicks)
        && readValue(reader, value.isExpired);
}

void writeValue(BinaryWriter &writer, const IndoorWorldRuntime::FireSpikeTrapState &value)
{
    writeValue(writer, value.trapId);
    writeValue(writer, value.sourceKind);
    writeValue(writer, value.sourceId);
    writeValue(writer, value.sourcePartyMemberIndex);
    writeValue(writer, value.sourceMonsterId);
    writeValue(writer, value.fromSummonedMonster);
    writeValue(writer, value.ability);
    writeValue(writer, value.objectDescriptionId);
    writeValue(writer, value.objectSpriteId);
    writeValue(writer, value.objectSpriteFrameIndex);
    writeValue(writer, value.impactObjectDescriptionId);
    writeValue(writer, value.objectFlags);
    writeValue(writer, value.radius);
    writeValue(writer, value.height);
    writeValue(writer, value.spellId);
    writeValue(writer, value.effectSoundId);
    writeValue(writer, value.skillLevel);
    writeValue(writer, value.skillMastery);
    writeValue(writer, value.objectName);
    writeValue(writer, value.objectSpriteName);
    writeValue(writer, value.x);
    writeValue(writer, value.y);
    writeValue(writer, value.z);
    writeValue(writer, value.sectorId);
    writeValue(writer, value.timeSinceCreatedTicks);
    writeValue(writer, value.isExpired);
}

bool readValue(BinaryReader &reader, IndoorWorldRuntime::FireSpikeTrapState &value)
{
    return readValue(reader, value.trapId)
        && readValue(reader, value.sourceKind)
        && readValue(reader, value.sourceId)
        && readValue(reader, value.sourcePartyMemberIndex)
        && readValue(reader, value.sourceMonsterId)
        && readValue(reader, value.fromSummonedMonster)
        && readValue(reader, value.ability)
        && readValue(reader, value.objectDescriptionId)
        && readValue(reader, value.objectSpriteId)
        && readValue(reader, value.objectSpriteFrameIndex)
        && readValue(reader, value.impactObjectDescriptionId)
        && readValue(reader, value.objectFlags)
        && readValue(reader, value.radius)
        && readValue(reader, value.height)
        && readValue(reader, value.spellId)
        && readValue(reader, value.effectSoundId)
        && readValue(reader, value.skillLevel)
        && readValue(reader, value.skillMastery)
        && readValue(reader, value.objectName)
        && readValue(reader, value.objectSpriteName)
        && readValue(reader, value.x)
        && readValue(reader, value.y)
        && readValue(reader, value.z)
        && readValue(reader, value.sectorId)
        && readValue(reader, value.timeSinceCreatedTicks)
        && readValue(reader, value.isExpired);
}

void writeValue(BinaryWriter &writer, const GameplayProjectileService::Snapshot &value)
{
    writeValue(writer, value.nextProjectileId);
    writeValue(writer, value.nextProjectileImpactId);
    writeValue(writer, value.nextFireSpikeTrapId);
    writeValue(writer, value.projectiles);
    writeValue(writer, value.projectileImpacts);
}

bool readValue(BinaryReader &reader, GameplayProjectileService::Snapshot &value)
{
    return readValue(reader, value.nextProjectileId)
        && readValue(reader, value.nextProjectileImpactId)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.nextFireSpikeTrapId))
        && readValue(reader, value.projectiles)
        && readValue(reader, value.projectileImpacts);
}

// Saves before SaveVersionWeatherModel stored a debug rain-intensity override (flag and preset byte); the weather
// model replaces it, so older saves read and drop it.
bool skipRetiredRainIntensityOverride(BinaryReader &reader)
{
    bool hasOverride = false;
    uint8_t preset = 0;
    return readValue(reader, hasOverride) && readValue(reader, preset);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::AtmosphereState &value)
{
    writeValue(writer, value.sourceSkyTextureName);
    writeValue(writer, value.skyTextureName);
    writeValue(writer, value.weatherFlags);
    writeValue(writer, value.fogWeakDistance);
    writeValue(writer, value.fogStrongDistance);
    writeValue(writer, value.redFog);
    writeValue(writer, value.isNight);
    writeValue(writer, value.fogDensity);
    writeValue(writer, value.ambientBrightness);
    writeValue(writer, value.visibilityDistance);
    writeValue(writer, value.darknessOverlayAlpha);
    writeValue(writer, value.darknessOverlayColorAbgr);
    writeValue(writer, value.sunDirectionX);
    writeValue(writer, value.sunDirectionY);
    writeValue(writer, value.sunDirectionZ);
    writeValue(writer, value.clearColorAbgr);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::AtmosphereState &value)
{
    return readValue(reader, value.sourceSkyTextureName)
        && readValue(reader, value.skyTextureName)
        && readValue(reader, value.weatherFlags)
        && readValue(reader, value.fogWeakDistance)
        && readValue(reader, value.fogStrongDistance)
        && readValue(reader, value.redFog)
        && readValue(reader, value.isNight)
        && readValue(reader, value.fogDensity)
        && readValue(reader, value.ambientBrightness)
        && readValue(reader, value.visibilityDistance)
        && readValue(reader, value.darknessOverlayAlpha)
        && readValue(reader, value.darknessOverlayColorAbgr)
        && readValue(reader, value.sunDirectionX)
        && readValue(reader, value.sunDirectionY)
        && readValue(reader, value.sunDirectionZ)
        && readValue(reader, value.clearColorAbgr);
}

void writeValue(BinaryWriter &writer, const DoomfallOptions &value)
{
    writeValue(writer, value.difficulty);
    writeValue(writer, value.density);
    writeValue(writer, value.bosses);
    writeValue(writer, value.densityRewards);
}

bool readValue(BinaryReader &reader, DoomfallOptions &value)
{
    RulesetOptions options;
    if (!readValue(reader, value.difficulty) || !readValue(reader, value.density)
        || !readValue(reader, value.bosses) || !readValue(reader, value.densityRewards))
    {
        return false;
    }
    options.doomfall = value;
    return rulesetOptionsValid(options);
}

void writeValue(BinaryWriter &writer, const OutdoorWorldRuntime::Snapshot &value)
{
    writeValue(writer, value.gameMinutes);
    writeValue(writer, value.locationInfo);
    writeValue(writer, value.locationTime);
    writeValue(writer, value.hasLocationTime);
    writeValue(writer, value.atmosphere);
    writeValue(writer, value.timers);
    writeValue(writer, value.mapActors);
    writeValue(writer, value.chests);
    writeValue(writer, value.openedChestFlags);
    writeValue(writer, value.materializedChestViews);
    writeValue(writer, value.activeChestView);
    writeValue(writer, value.eventRuntimeState);
    writeValue(writer, value.actorUpdateAccumulatorSeconds);
    writeValue(writer, value.sessionChestSeed);
    writeValue(writer, value.nextActorId);
    writeValue(writer, value.mapActorCorpseViews);
    writeValue(writer, value.activeCorpseView);
    writeValue(writer, value.worldItems);
    writeValue(writer, value.nextWorldItemId);
    writeValue(writer, value.nextProjectileId);
    writeValue(writer, value.nextProjectileImpactId);
    writeValue(writer, value.nextFireSpikeTrapId);
    writeValue(writer, value.projectiles);
    writeValue(writer, value.projectileImpacts);
    writeValue(writer, value.fireSpikeTraps);
    writeValue(writer, value.fullyRevealedCells);
    writeValue(writer, value.partiallyRevealedCells);
    writeValue(writer, value.gameplayOverlayRemainingSeconds);
    writeValue(writer, value.gameplayOverlayDurationSeconds);
    writeValue(writer, value.gameplayOverlayPeakAlpha);
    writeValue(writer, value.gameplayOverlayColorAbgr);
    writeValue(writer, value.armageddon);
    writeValue(writer, value.bloodSplats);
    writeValue(writer, value.faceAttributes);
    writeValue(writer, value.searchedLootPropSourceIds);
    writeValue(writer, value.actorBehaviors);
    writeValue(writer, value.mapActorRevealedLoot);
    writeValue(writer, value.mapLayoutIdentity);
    writeValue(writer, value.doomfall);
    writeValue(writer, value.monsterHealthPlayerCount);
    writeValue(writer, value.timeStop);
}

bool readValue(BinaryReader &reader, OutdoorWorldRuntime::Snapshot &value)
{
    const bool loaded = readValue(reader, value.gameMinutes)
        && (reader.version() < SaveVersionOutdoorLocationInfo || readValue(reader, value.locationInfo))
        && (reader.version() < SaveVersionLegacyEvtTimers || readValue(reader, value.locationTime))
        && (reader.version() < SaveVersionLegacyEvtTimers || readValue(reader, value.hasLocationTime))
        && readValue(reader, value.atmosphere)
        && readOutdoorTimerStates(reader, value.timers)
        && readValue(reader, value.mapActors)
        && readValue(reader, value.chests)
        && readValue(reader, value.openedChestFlags)
        && readValue(reader, value.materializedChestViews)
        && readValue(reader, value.activeChestView)
        && readValue(reader, value.eventRuntimeState)
        && readValue(reader, value.actorUpdateAccumulatorSeconds)
        && readValue(reader, value.sessionChestSeed)
        && readValue(reader, value.nextActorId)
        && readValue(reader, value.mapActorCorpseViews)
        && readValue(reader, value.activeCorpseView)
        && readValue(reader, value.worldItems)
        && readValue(reader, value.nextWorldItemId)
        && readValue(reader, value.nextProjectileId)
        && readValue(reader, value.nextProjectileImpactId)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.nextFireSpikeTrapId))
        && readValue(reader, value.projectiles)
        && readValue(reader, value.projectileImpacts)
        && (reader.version() < SaveVersionFullProjectileState || readValue(reader, value.fireSpikeTraps))
        && (reader.version() < SaveVersionOutdoorJournalRevealMask
            || readValue(reader, value.fullyRevealedCells))
        && (reader.version() < SaveVersionOutdoorJournalRevealMask
            || readValue(reader, value.partiallyRevealedCells))
        && (reader.version() < SaveVersionOutdoorRuntimeSaveParity
            || (readValue(reader, value.gameplayOverlayRemainingSeconds)
                && readValue(reader, value.gameplayOverlayDurationSeconds)
                && readValue(reader, value.gameplayOverlayPeakAlpha)
                && readValue(reader, value.gameplayOverlayColorAbgr)
                && readValue(reader, value.armageddon)
                && (reader.version() >= SaveVersionWeatherModel || skipRetiredRainIntensityOverride(reader))
                && readValue(reader, value.bloodSplats)))
        && (reader.version() < SaveVersionOutdoorFaceAttributes
            || readValue(reader, value.faceAttributes))
        && (reader.version() < SaveVersionMm9ItemSourceState
            || readValue(reader, value.searchedLootPropSourceIds))
        && (reader.version() < SaveVersionActorBehaviors || readValue(reader, value.actorBehaviors))
        && (reader.version() < SaveVersionActorRevealedLoot || readValue(reader, value.mapActorRevealedLoot))
        && (reader.version() < SaveVersionMapLayoutIdentity || readValue(reader, value.mapLayoutIdentity))
        && (reader.version() < SaveVersionMapDoomfall || readValue(reader, value.doomfall))
        && (reader.version() < SaveVersionMonsterHealthPlayers
            || readValue(reader, value.monsterHealthPlayerCount))
        && (reader.version() < SaveVersionArcaneTimeStop || readValue(reader, value.timeStop));

    if (loaded && reader.version() >= SaveVersionOutdoorRuntimeSaveParity)
    {
        value.hasOutdoorRuntimeSaveParityFields = true;
    }

    return loaded;
}

void writeValue(BinaryWriter &writer, const IndoorSceneRuntime::Snapshot &value)
{
    writeValue(writer, value.mapDeltaData);
    writeValue(writer, value.eventRuntimeState);
    writeValue(writer, value.worldRuntime);
    writeValue(writer, value.partyRuntime);
    writeValue(writer, value.timers);
    writeValue(writer, value.lastProcessedPartyMoveStateForFaceTriggers);
    writeValue(writer, value.mechanismAccumulatorMilliseconds);
    writeValue(writer, value.mapLayoutIdentity);
    writeValue(writer, value.doomfall);
    writeValue(writer, value.revealedOutlineKeys);
    writeValue(writer, value.placedActorCount);
}

bool readValue(BinaryReader &reader, IndoorSceneRuntime::Snapshot &value)
{
    return readValue(reader, value.mapDeltaData)
        && readValue(reader, value.eventRuntimeState)
        && (reader.version() < 20 || readValue(reader, value.worldRuntime))
        && (reader.version() < 20 || readValue(reader, value.partyRuntime))
        && (reader.version() < SaveVersionIndoorSaveLoadParity || readIndoorTimerStates(reader, value.timers))
        && (reader.version() < SaveVersionIndoorSaveLoadParity
            || readValue(reader, value.lastProcessedPartyMoveStateForFaceTriggers))
        && readValue(reader, value.mechanismAccumulatorMilliseconds)
        && (reader.version() < SaveVersionMapLayoutIdentity || readValue(reader, value.mapLayoutIdentity))
        && (reader.version() < SaveVersionMapDoomfall || readValue(reader, value.doomfall))
        && (reader.version() < SaveVersionIndoorResetCarry
            || (readValue(reader, value.revealedOutlineKeys) && readValue(reader, value.placedActorCount)));
}

void writeValue(BinaryWriter &writer, const RulesetLootFilterRule &value)
{
    writeValue(writer, value.types);
    writeValue(writer, value.rarityAtMost);
    writeValue(writer, value.levelsBelow);
    writeValue(writer, value.action);
}

bool readValue(BinaryReader &reader, RulesetLootFilterRule &value)
{
    return readValue(reader, value.types) && readValue(reader, value.rarityAtMost)
        && readValue(reader, value.levelsBelow) && readValue(reader, value.action);
}

void writeValue(BinaryWriter &writer, const RulesetSelection &value)
{
    writeValue(writer, value.id);
    writeValue(writer, value.options.difficulty);
    writeValue(writer, value.options.progression);
    writeValue(writer, value.options.challengeMode);
    writeValue(writer, value.options.randomizer);
    writeValue(writer, value.options.preferences.homingProjectiles);
    writeValue(writer, value.options.preferences.friendlyFire);
    writeValue(writer, value.options.preferences.lootFilter.preset);
    writeValue(writer, value.options.preferences.lootFilter.goldKinds);
    writeValue(writer, value.options.preferences.lootFilter.leaveOnGround);
    writeValue(writer, value.options.preferences.disintegration);
    writeValue(writer, value.options.preferences.trainerHints);
    writeValue(writer, value.options.preferences.bowDisabled);
    writeValue(writer, value.options.soloRun);
    writeValue(writer, value.options.preferences.lootFilter.rules);
    writeValue(writer, value.options.preferences.lootFilter.otherwise);
    writeValue(writer, value.options.doomfall);
    writeValue(writer, value.options.scenario);
    writeValue(writer, value.options.preferences.lootFilter.keepSkillBonuses);
}

// The retired per-game loot choice of saves 172 to 177 (SaveVersionOtherWorldsLootRetired).
bool skipRetiredOtherWorldsLoot(BinaryReader &reader)
{
    if (reader.version() < SaveVersionOtherWorldsLoot || reader.version() >= SaveVersionOtherWorldsLootRetired)
    {
        return true;
    }

    bool retired = true;
    return readValue(reader, retired);
}

// The retired layer list of saves 215 to 217 (SaveVersionLayersRetired).
bool skipRetiredLayers(BinaryReader &reader)
{
    if (reader.version() < SaveVersionLayers || reader.version() >= SaveVersionLayersRetired)
    {
        return true;
    }

    std::vector<std::string> layers;
    return readValue(reader, layers);
}

bool readLootFilter(BinaryReader &reader, RulesetLootFilter &filter)
{
    if (reader.version() >= SaveVersionLootFilterPresets)
    {
        return readValue(reader, filter.preset) && readValue(reader, filter.goldKinds)
            && readValue(reader, filter.leaveOnGround);
    }

    uint8_t legacyRarity = 0;

    if (!readValue(reader, legacyRarity))
    {
        return false;
    }

    filter = rulesetLootFilterFromLegacyRarity(legacyRarity);
    return true;
}

bool readValue(BinaryReader &reader, RulesetSelection &value)
{
    const bool valid = readValue(reader, value.id)
        && readValue(reader, value.options.difficulty)
        && readValue(reader, value.options.progression)
        && readValue(reader, value.options.challengeMode)
        && readValue(reader, value.options.randomizer)
        && readValue(reader, value.options.preferences.homingProjectiles)
        && readValue(reader, value.options.preferences.friendlyFire)
        && readLootFilter(reader, value.options.preferences.lootFilter)
        && (reader.version() < SaveVersionMawChallengeModes
            || readValue(reader, value.options.preferences.disintegration))
        && (reader.version() < SaveVersionTrainerHints
            || readValue(reader, value.options.preferences.trainerHints))
        && (reader.version() < SaveVersionBowDisabled
            || readValue(reader, value.options.preferences.bowDisabled))
        && skipRetiredOtherWorldsLoot(reader)
        && (reader.version() < SaveVersionSoloRun || readValue(reader, value.options.soloRun))
        && (reader.version() < SaveVersionLootFilterRules
            || (readValue(reader, value.options.preferences.lootFilter.rules)
                && readValue(reader, value.options.preferences.lootFilter.otherwise)))
        && skipRetiredLayers(reader)
        && (reader.version() < SaveVersionDoomfall || readValue(reader, value.options.doomfall))
        && (reader.version() < SaveVersionAdventureScenario || readValue(reader, value.options.scenario))
        && (reader.version() < SaveVersionLootFilterSkillBonus
            || readValue(reader, value.options.preferences.lootFilter.keepSkillBonuses))
        && !value.id.empty()
        && rulesetOptionsValid(value.options);

    if (valid && reader.version() < SaveVersionStandardFriendlyFire && value.isStandard())
    {
        value.options.preferences.friendlyFire = true;
    }
    return valid;
}

// The content mods of a save, in their order (ContentModSaveRecord::mods): at most SavedContentModLimit.
void writeSavedContentMods(BinaryWriter &writer, const std::vector<SavedContentMod> &mods)
{
    writeValue(writer, static_cast<uint32_t>(mods.size()));

    for (const SavedContentMod &mod : mods)
    {
        writeValue(writer, mod.id);
        writeValue(writer, mod.version);
        writeValue(writer, mod.apiMajor);
        writeValue(writer, mod.apiMinor);
        writeValue(writer, mod.saveSchema);
        writeValue(writer, mod.fingerprint);
    }
}

bool readSavedContentMods(BinaryReader &reader, std::vector<SavedContentMod> &mods)
{
    uint32_t modCount = 0;

    if (!readValue(reader, modCount) || modCount > SavedContentModLimit)
    {
        return false;
    }

    mods.resize(modCount);

    for (SavedContentMod &mod : mods)
    {
        if (!readValue(reader, mod.id) || !readValue(reader, mod.version) || !readValue(reader, mod.apiMajor)
            || !readValue(reader, mod.apiMinor) || !readValue(reader, mod.saveSchema)
            || !readValue(reader, mod.fingerprint))
        {
            return false;
        }
    }

    return true;
}

bool readSummaryFields(BinaryReader &reader, GameSaveSummary &value)
{
    if (!readValue(reader, value.mapFileName)
        || !readValue(reader, value.savedGameMinutes)
        || !readValue(reader, value.ruleset)
        || !readValue(reader, value.saveName)
        || !readValue(reader, value.previewBmp))
    {
        return false;
    }

    if (reader.version() < SaveVersionSummaryPlaythrough)
    {
        return true;
    }

    value.playthrough.emplace();

    if (!readValue(reader, value.playthrough->id) || !readValue(reader, value.playthrough->playedSeconds))
    {
        return false;
    }

    return (reader.version() < SaveVersionSummaryContentMods || readSavedContentMods(reader, value.contentMods))
        && (reader.version() < SaveVersionLoneHero || readValue(reader, value.loneHero));
}

void writeBindings(BinaryWriter &writer, const std::vector<ContentIdAssignment> &entries)
{
    writeValue(writer, uint32_t(entries.size()));
    for (const ContentIdAssignment &entry : entries)
    {
        writeValue(writer, entry.domain);
        writeValue(writer, entry.key);
        writeValue(writer, entry.id);
    }
}

bool readBindings(BinaryReader &reader, std::vector<ContentIdAssignment> &entries)
{
    uint32_t count = 0;
    if (!readValue(reader, count) || count > SavedContentIdAssignmentLimit
        || count > reader.remainingBytes() / (3 * sizeof(uint32_t)))
    {
        return false;
    }
    entries.resize(count);
    for (ContentIdAssignment &entry : entries)
    {
        if (!readValue(reader, entry.domain) || !readValue(reader, entry.key) || !readValue(reader, entry.id))
        {
            return false;
        }
    }
    return true;
}

// The mod-only tail follows the snapshots in sorted key order, including each instance independently.
// The keys and counts are already in the save. Co-op's standalone snapshot sections stay unchanged.
template<typename States, typename Visit>
bool visitMapsOf(States &states, Visit &visit)
{
    std::vector<std::string> keys;
    for (const auto &[key, state] : states)
    {
        keys.push_back(key);
    }
    std::ranges::sort(keys);
    for (const std::string &key : keys)
    {
        if (!visit(states.at(key)))
        {
            return false;
        }
    }
    return true;
}

template<typename Save, typename Visit>
bool visitSavedMapStates(Save &save, Visit visit)
{
    return visitMapsOf(save.outdoorWorldStates, visit) && visitMapsOf(save.indoorSceneStates, visit);
}

template<typename Save, typename Visit>
bool visitModMapStates(Save &save, Visit visit)
{
    return visit(save.outdoorWorld) && visitMapsOf(save.outdoorWorldStates, visit)
        && visit(save.indoorScene) && visitMapsOf(save.indoorSceneStates, visit);
}

void writeFacts(BinaryWriter &writer, const SavedContentModFacts &facts)
{
    writeValue(writer, facts.mod);
    writeValue(writer, facts.name);
    writeValue(writer, facts.allowRemove);
    writeValue(writer, uint32_t(facts.ranges.size()));
    for (const ContentModIdRange &range : facts.ranges)
    {
        writeValue(writer, range.domain);
        writeValue(writer, range.begin);
        writeValue(writer, range.end);
    }
    writeValue(writer, uint32_t(facts.maps.size()));
    for (const SavedContentModFacts::Map &map : facts.maps)
    {
        writeValue(writer, map.file);
        writeValue(writer, map.canonicalId);
        writeValue(writer, map.worldId);
    }
    writeValue(writer, uint32_t(facts.mapStateRevisions.size()));
    for (const auto &[file, revision] : facts.mapStateRevisions)
    {
        writeValue(writer, file);
        writeValue(writer, revision);
    }
    writeValue(writer, uint32_t(facts.itemNames.size()));
    for (const auto &[itemId, name] : facts.itemNames)
    {
        writeValue(writer, itemId);
        writeValue(writer, name);
    }
}

// The number of entries that follow: every one takes four bytes or more, so a damaged count is refused before
// anything is allocated for it.
bool readEntryCount(BinaryReader &reader, uint32_t &count)
{
    return readValue(reader, count) && count <= reader.remainingBytes() / sizeof(uint32_t);
}

template<typename Entry, typename Read>
bool readEntries(BinaryReader &reader, std::vector<Entry> &entries, Read read)
{
    uint32_t count = 0;
    if (!readEntryCount(reader, count))
    {
        return false;
    }
    entries.clear();
    for (uint32_t index = 0; index < count; ++index)
    {
        if (!read(entries.emplace_back()))
        {
            return false;
        }
    }
    return true;
}

bool readFacts(BinaryReader &reader, SavedContentModFacts &facts)
{
    if (!readValue(reader, facts.mod) || !readValue(reader, facts.name) || !readValue(reader, facts.allowRemove)
        || !readEntries(reader, facts.ranges, [&reader](ContentModIdRange &range)
            {
                return readValue(reader, range.domain) && readValue(reader, range.begin)
                    && readValue(reader, range.end);
            })
        || !readEntries(reader, facts.maps, [&reader](SavedContentModFacts::Map &map)
            {
                return readValue(reader, map.file) && readValue(reader, map.canonicalId)
                    && readValue(reader, map.worldId);
            }))
    {
        return false;
    }
    uint32_t count = 0;
    if (!readEntryCount(reader, count))
    {
        return false;
    }
    for (uint32_t index = 0; index < count; ++index)
    {
        std::string file;
        if (!readValue(reader, file) || !readValue(reader, facts.mapStateRevisions[file]))
        {
            return false;
        }
    }
    if (!readEntryCount(reader, count))
    {
        return false;
    }
    for (uint32_t index = 0; index < count; ++index)
    {
        uint32_t itemId = 0;
        if (!readValue(reader, itemId) || !readValue(reader, facts.itemNames[itemId]))
        {
            return false;
        }
    }
    return true;
}

// A state's own part of the mods' tail. A timer is listed only when a mod owns it.
template<typename State>
void writeModSetState(BinaryWriter &writer, const State &state)
{
    writeValue(writer, state.modBaseIdentity);
    writeValue(writer, state.modBaseEntities);
    writeValue(writer, state.modBindings);
    writeValue(writer, state.modFirstChest);
    writeValue(writer, state.modSetChanged);
    writeValue(writer, uint32_t(std::ranges::count_if(state.timers,
        [](const ScriptedEventTimerState &timer) { return !timer.definition.owner.empty(); })));
    for (size_t index = 0; index < state.timers.size(); ++index)
    {
        if (!state.timers[index].definition.owner.empty())
        {
            writeValue(writer, uint32_t(index));
            writeValue(writer, state.timers[index].definition.owner);
            writeValue(writer, state.timers[index].ownerOrdinal);
        }
    }
}

template<typename State>
bool readModSetState(BinaryReader &reader, State &state)
{
    uint32_t count = 0;
    if (!readValue(reader, state.modBaseIdentity) || !readValue(reader, state.modBaseEntities)
        || !readValue(reader, state.modBindings) || !readValue(reader, state.modFirstChest)
        || !readValue(reader, state.modSetChanged)
        || !readValue(reader, count) || count > state.timers.size())
    {
        return false;
    }
    for (uint32_t entry = 0; entry < count; ++entry)
    {
        uint32_t index = 0;
        if (!readValue(reader, index) || index >= state.timers.size()
            || !readValue(reader, state.timers[index].definition.owner)
            || !readValue(reader, state.timers[index].ownerOrdinal))
        {
            return false;
        }
    }
    return true;
}

void writeDormantMods(BinaryWriter &writer, const std::vector<DormantContentMod> &mods)
{
    writeValue(writer, uint32_t(mods.size()));
    for (const DormantContentMod &kept : mods)
    {
        writeSavedContentMods(writer, {kept.mod});
        writeFacts(writer, kept.facts);
        writeValue(writer, uint32_t(kept.items.size()));
        for (const DormantContentMod::Item &item : kept.items)
        {
            writeValue(writer, item.item);
            writeValue(writer, item.ownerId);
            writeValue(writer, item.ownerName);
            writeValue(writer, item.itemName);
        }
        writeValue(writer, uint32_t(kept.looks.size()));
        for (const DormantContentMod::Look &look : kept.looks)
        {
            writeValue(writer, look.voice);
            writeValue(writer, look.memberId);
            writeValue(writer, look.memberName);
            writeValue(writer, look.characterDataId);
            writeValue(writer, look.portraitPictureId);
            writeValue(writer, look.portraitTextureName);
            writeValue(writer, look.innPictureId);
            writeValue(writer, look.voiceId);
            writeValue(writer, look.substituteCharacterDataId);
            writeValue(writer, look.substituteVoiceId);
        }
        writeValue(writer, uint32_t(kept.npcOverrides.size()));
        for (const DormantContentMod::NpcOverride &change : kept.npcOverrides)
        {
            writeValue(writer, change.kind);
            writeValue(writer, change.npcId);
            writeValue(writer, change.slot);
            writeValue(writer, change.value);
        }
        writeValue(writer, uint32_t(kept.timers.size()));
        for (const DormantContentMod::MapTimers &timers : kept.timers)
        {
            writeValue(writer, timers.mapKey);
            writeValue(writer, uint32_t(timers.timers.size()));
            for (const ScriptedEventTimerState &timer : timers.timers)
            {
                writeValue(writer, timer);
                writeValue(writer, timer.definition.owner);
                writeValue(writer, timer.ownerOrdinal);
            }
        }
        writeValue(writer, kept.mapStatesVersion);
        writeValue(writer, kept.mapStates);
        writeValue(writer, uint32_t(kept.mapRevisions.size()));
        for (const DormantContentMod::MapRevision &revision : kept.mapRevisions)
        {
            writeValue(writer, revision.file);
            writeValue(writer, revision.mod);
            writeValue(writer, revision.revision);
        }
    }
}

bool readDormantMods(BinaryReader &reader, std::vector<DormantContentMod> &mods)
{
    return readEntries(reader, mods, [&reader](DormantContentMod &kept)
        {
            std::vector<SavedContentMod> mod;
            if (!readSavedContentMods(reader, mod) || mod.size() != 1 || !readFacts(reader, kept.facts))
            {
                return false;
            }
            kept.mod = std::move(mod.front());
            return readEntries(reader, kept.items, [&reader](DormantContentMod::Item &item)
                    {
                        return readValue(reader, item.item) && readValue(reader, item.ownerId)
                            && readValue(reader, item.ownerName) && readValue(reader, item.itemName);
                    })
                && readEntries(reader, kept.looks, [&reader](DormantContentMod::Look &look)
                    {
                        return readValue(reader, look.voice) && readValue(reader, look.memberId) && readValue(reader, look.memberName)
                            && readValue(reader, look.characterDataId) && readValue(reader, look.portraitPictureId)
                            && readValue(reader, look.portraitTextureName) && readValue(reader, look.innPictureId)
                            && readValue(reader, look.voiceId)
                            && readValue(reader, look.substituteCharacterDataId)
                            && readValue(reader, look.substituteVoiceId);
                    })
                && readEntries(reader, kept.npcOverrides, [&reader](DormantContentMod::NpcOverride &change)
                    {
                        return readValue(reader, change.kind) && readValue(reader, change.npcId)
                            && readValue(reader, change.slot) && readValue(reader, change.value);
                    })
                && readEntries(reader, kept.timers, [&reader](DormantContentMod::MapTimers &timers)
                    {
                        return readValue(reader, timers.mapKey)
                            && readEntries(reader, timers.timers, [&reader](ScriptedEventTimerState &timer)
                                {
                                    return readValue(reader, timer) && readValue(reader, timer.definition.owner)
                                        && readValue(reader, timer.ownerOrdinal);
                                });
                    })
                && readValue(reader, kept.mapStatesVersion) && readValue(reader, kept.mapStates)
                && readEntries(reader, kept.mapRevisions, [&reader](DormantContentMod::MapRevision &revision)
                    {
                        return readValue(reader, revision.file) && readValue(reader, revision.mod)
                            && readValue(reader, revision.revision);
                    });
        });
}

bool readContentModRecord(BinaryReader &reader, GameSaveData &save)
{
    ContentModSaveRecord &record = save.contentMods;
    if ((reader.version() < SaveVersionSummaryContentMods && !readSavedContentMods(reader, record.mods))
        || !readBindings(reader, record.assignments))
    {
        return false;
    }
    if (reader.version() >= SaveVersionModState && !record.mods.empty())
    {
        if (!readBindings(reader, record.owners) || !visitModMapStates(save, [&](auto &state)
            {
                return readValue(reader, state.modRevision) && readValue(reader, state.modPlacements);
            }))
        {
            return false;
        }

        if (reader.version() >= SaveVersionModSetChanges
            && (!readEntries(reader, record.facts,
                    [&reader](SavedContentModFacts &facts) { return readFacts(reader, facts); })
                || !visitModMapStates(save, [&](auto &state) { return readModSetState(reader, state); })))
        {
            return false;
        }
    }

    if (reader.version() >= SaveVersionModSetChanges && !readDormantMods(reader, save.dormantMods))
    {
        return false;
    }

    const std::string problem = contentModSaveRecordProblem(record);

    if (!problem.empty())
    {
        std::cerr << "Save: " << problem << '\n';
        return false;
    }

    return true;
}

// Party::loneHero, told from the saved party.
bool savedLoneHero(const GameSaveData &data)
{
    return !data.ruleset.isStandard() && !data.ruleset.options.soloRun && data.party.members.size() == 1
        && data.party.members.front().rulesetState.oneHeroChallenge;
}

void writeValue(BinaryWriter &writer, const GameSaveData &value)
{
    BinaryWriter summary;
    writeValue(summary, value.mapFileName);
    writeValue(summary, value.savedGameMinutes);
    writeValue(summary, value.ruleset);
    writeValue(summary, value.saveName);
    writeValue(summary, value.previewBmp);
    writeValue(summary, value.playthroughId);
    writeValue(summary, value.playthroughPlayedSeconds);
    writeSavedContentMods(summary, value.contentMods.mods);
    writeValue(summary, savedLoneHero(value));
    const uint32_t summaryByteCount = uint32_t(summary.bytes().size());
    writeValue(writer, summaryByteCount);
    writer.writeBytes(summary.bytes().data(), summary.bytes().size());

    writeValue(writer, value.currentSceneKind);
    writeValue(writer, value.party);
    writeValue(writer, value.namedGlobalVars);
    writeValue(writer, value.hasOutdoorRuntimeState);
    writeValue(writer, value.outdoorParty);
    writeValue(writer, value.outdoorWorld);
    writeValue(writer, value.outdoorWorldStates);
    writeValue(writer, value.hasIndoorSceneState);
    writeValue(writer, value.indoorScene);
    writeValue(writer, value.indoorSceneStates);
    writeValue(writer, value.cameraYawRadians);
    writeValue(writer, value.cameraPitchRadians);
    writeValue(writer, value.heldInventoryItemActive);
    writeValue(writer, value.heldInventoryItem);
    writeValue(writer, value.heldInventoryItemGrabCellOffsetX);
    writeValue(writer, value.heldInventoryItemGrabCellOffsetY);
    writeValue(writer, value.heldInventoryItemGrabOffsetX);
    writeValue(writer, value.heldInventoryItemGrabOffsetY);
    writeValue(writer, value.requiredContentPackages);
    writeValue(writer, value.randomRootSeed);
    writeValue(writer, value.mawState.has_value());

    if (value.mawState)
    {
        writeMawState(writer, *value.mawState, value.party.rulesetState);
    }

    writeValue(writer, value.playthroughTimeline);
    writeValue(writer, value.mapInstanceId);
    writeBindings(writer, value.contentMods.assignments);
    if (!value.contentMods.mods.empty())
    {
        writeBindings(writer, value.contentMods.owners);
        visitModMapStates(value, [&](const auto &state)
            {
                writeValue(writer, state.modRevision);
                writeValue(writer, state.modPlacements);
                return true;
            });
        writeValue(writer, uint32_t(value.contentMods.facts.size()));
        for (const SavedContentModFacts &facts : value.contentMods.facts)
        {
            writeFacts(writer, facts);
        }
        visitModMapStates(value, [&](const auto &state)
            {
                writeModSetState(writer, state);
                return true;
            });
    }
    writeDormantMods(writer, value.dormantMods);
}

// A MAW game's state; the party's part of it goes to the party.
bool readSavedMawState(BinaryReader &reader, GameSaveData &value)
{
    bool hasState = false;

    if (!readValue(reader, hasState))
    {
        return false;
    }

    value.mawState.reset();

    if (!hasState)
    {
        return true;
    }

    value.mawState.emplace();
    return readMawState(reader, *value.mawState, value.party.rulesetState);
}

bool readValue(BinaryReader &reader, GameSaveData &value)
{
    const bool summaryFirst = reader.version() >= SaveVersionSummaryFirst;
    if (summaryFirst)
    {
        uint32_t summaryByteCount = 0;
        GameSaveSummary summary;
        if (!readValue(reader, summaryByteCount))
        {
            return false;
        }
        const size_t remainingBeforeSummary = reader.remainingBytes();
        if (!readSummaryFields(reader, summary)
            || remainingBeforeSummary - reader.remainingBytes() != summaryByteCount)
        {
            return false;
        }
        value.mapFileName = std::move(summary.mapFileName);
        value.savedGameMinutes = summary.savedGameMinutes;
        value.ruleset = std::move(summary.ruleset);
        value.saveName = std::move(summary.saveName);
        value.previewBmp = std::move(summary.previewBmp);

        if (summary.playthrough)
        {
            value.playthroughId = std::move(summary.playthrough->id);
            value.playthroughPlayedSeconds = summary.playthrough->playedSeconds;
        }

        value.contentMods.mods = std::move(summary.contentMods);
    }

    const bool read = readValue(reader, value.currentSceneKind)
        && (summaryFirst || readValue(reader, value.mapFileName))
        && readValue(reader, value.party)
        && (reader.version() < SaveVersionSessionNamedGlobalVars || readValue(reader, value.namedGlobalVars))
        && readValue(reader, value.hasOutdoorRuntimeState)
        && readValue(reader, value.outdoorParty)
        && readValue(reader, value.outdoorWorld)
        && readValue(reader, value.outdoorWorldStates)
        && readValue(reader, value.hasIndoorSceneState)
        && readValue(reader, value.indoorScene)
        && readValue(reader, value.indoorSceneStates)
        && (summaryFirst || readValue(reader, value.savedGameMinutes))
        && readValue(reader, value.cameraYawRadians)
        && readValue(reader, value.cameraPitchRadians)
        && (reader.version() < SaveVersionHeldCursorItem || readValue(reader, value.heldInventoryItemActive))
        && (reader.version() < SaveVersionHeldCursorItem || readValue(reader, value.heldInventoryItem))
        && (reader.version() < SaveVersionHeldCursorItem
            || readValue(reader, value.heldInventoryItemGrabCellOffsetX))
        && (reader.version() < SaveVersionHeldCursorItem
            || readValue(reader, value.heldInventoryItemGrabCellOffsetY))
        && (reader.version() < SaveVersionHeldCursorItem || readValue(reader, value.heldInventoryItemGrabOffsetX))
        && (reader.version() < SaveVersionHeldCursorItem || readValue(reader, value.heldInventoryItemGrabOffsetY))
        && (reader.version() < SaveVersionRequiredContentPackages
            || readValue(reader, value.requiredContentPackages))
        && (summaryFirst || reader.version() < SaveVersionRuleset || readValue(reader, value.ruleset))
        && (reader.version() < SaveVersionRandomRootSeed || readValue(reader, value.randomRootSeed))
        && (reader.version() < SaveVersionActorRulesetFacts || readSavedMawState(reader, value))
        && (reader.version() < SaveVersionPlaythroughStatistics || reader.version() >= SaveVersionSummaryPlaythrough
            || readValue(reader, value.playthroughId))
        && (reader.version() < SaveVersionPlaythroughStatistics || readValue(reader, value.playthroughTimeline))
        && (summaryFirst || readValue(reader, value.saveName))
        && (summaryFirst || readValue(reader, value.previewBmp))
        && (reader.version() < SaveVersionMapInstances || readValue(reader, value.mapInstanceId))
        && (reader.version() < SaveVersionContentMods || readContentModRecord(reader, value));
    if (read && reader.version() < SaveVersionMapDoomfall)
    {
        // Before in-game changes, every map used the settings in the save summary.
        value.outdoorWorld.doomfall = value.indoorScene.doomfall = value.ruleset.options.doomfall;
        for (auto &[key, state] : value.outdoorWorldStates)
        {
            state.doomfall = value.ruleset.options.doomfall;
        }
        for (auto &[key, state] : value.indoorSceneStates)
        {
            state.doomfall = value.ruleset.options.doomfall;
        }
    }
    value.cameraAnglesValid = reader.version() >= SaveVersionIndoorCamera || value.currentSceneKind == SceneKind::Outdoor;
    return read;
}
}

namespace
{
void migrateLegacyIndoorCorpseMarkers(IndoorSceneRuntime::Snapshot &snapshot)
{
    if (!snapshot.mapDeltaData)
    {
        return;
    }

    const std::vector<MapDeltaActor> &actors = snapshot.mapDeltaData->actors;
    std::vector<std::optional<GameplayCorpseViewState>> &corpseViews =
        snapshot.worldRuntime.mapActorCorpseViews;
    corpseViews.resize(std::max(corpseViews.size(), actors.size()));
    const uint32_t invisibleMask = static_cast<uint32_t>(EvtActorAttribute::Invisible);

    for (size_t actorIndex = 0; actorIndex < actors.size(); ++actorIndex)
    {
        const MapDeltaActor &actor = actors[actorIndex];

        if (actor.hp <= 0 && (actor.attributes & invisibleMask) != 0 && !corpseViews[actorIndex].has_value())
        {
            GameplayCorpseViewState consumedCorpse = {};
            consumedCorpse.sourceIndex = static_cast<uint32_t>(actorIndex);
            corpseViews[actorIndex] = std::move(consumedCorpse);
        }
    }
}

void migrateLegacyOutdoorCorpseMarkers(OutdoorWorldRuntime::Snapshot &snapshot)
{
    std::vector<std::optional<GameplayCorpseViewState>> &corpseViews = snapshot.mapActorCorpseViews;
    corpseViews.resize(std::max(corpseViews.size(), snapshot.mapActors.size()));

    for (size_t actorIndex = 0; actorIndex < snapshot.mapActors.size(); ++actorIndex)
    {
        const OutdoorWorldRuntime::MapActorState &actor = snapshot.mapActors[actorIndex];
        const bool terminalCorpse = actor.isDead
            || actor.currentHp <= 0
            || actor.aiState == OutdoorWorldRuntime::ActorAiState::Dying
            || actor.aiState == OutdoorWorldRuntime::ActorAiState::Dead;

        if (terminalCorpse && actor.isInvisible && !corpseViews[actorIndex].has_value())
        {
            GameplayCorpseViewState consumedCorpse = {};
            consumedCorpse.sourceIndex = static_cast<uint32_t>(actorIndex);
            corpseViews[actorIndex] = std::move(consumedCorpse);
        }
    }
}

std::vector<uint32_t> persistentSaveItemIds(const GameSaveData &data, bool legacyCoverage = false)
{
    std::vector<uint32_t> itemIds;
    const auto appendInventoryItem = [&itemIds](const InventoryItem &item)
    {
        if (item.objectDescriptionId != 0)
        {
            itemIds.push_back(item.objectDescriptionId);
        }
    };
    const auto appendChestView = [&appendInventoryItem](const GameplayChestViewState &view)
    {
        for (const GameplayChestItemState &item : view.items)
        {
            appendInventoryItem(item.item);
        }
        for (const GameplayChestItemState &item : view.hiddenItems)
        {
            appendInventoryItem(item.item);
        }
    };
    const auto appendCorpseView = [&appendInventoryItem](const GameplayCorpseViewState &view)
    {
        for (const GameplayChestItemState &item : view.items)
        {
            appendInventoryItem(item.item);
        }
    };
    const auto appendCharacterItems = [&itemIds, &appendInventoryItem](const Character &member)
    {
        for (const InventoryItem &item : member.inventory)
        {
            if (item.objectDescriptionId != 0)
            {
                itemIds.push_back(item.objectDescriptionId);
            }
        }

        for (const auto &[bag, items] : member.rulesetState.storedBags)
        {
            for (const InventoryItem &item : items)
            {
                appendInventoryItem(item);
            }
        }

        const CharacterEquipment &equipment = member.equipment;
        for (uint32_t itemId : {
                 equipment.offHand,
                 equipment.mainHand,
                 equipment.bow,
                 equipment.armor,
                 equipment.helm,
                 equipment.belt,
                 equipment.cloak,
                 equipment.gauntlets,
                 equipment.boots,
                 equipment.amulet,
                 equipment.ring1,
                 equipment.ring2,
                 equipment.ring3,
                 equipment.ring4,
                 equipment.ring5,
                 equipment.ring6})
        {
            if (itemId != 0)
            {
                itemIds.push_back(itemId);
            }
        }
    };

    for (const Character &member : data.party.members)
    {
        appendCharacterItems(member);
    }

    for (const std::vector<InventoryItem> &items : data.party.pouches)
    {
        for (const InventoryItem &item : items)
        {
            appendInventoryItem(item);
        }
    }

    for (const InventoryItem &item : data.party.campaign.questPouch)
    {
        appendInventoryItem(item);
    }

    for (const InventoryItem &item : data.party.campaign.sharedPouch)
    {
        appendInventoryItem(item);
    }

    for (const AdventurersInnMember &member : data.party.adventurersInnMembers)
    {
        appendCharacterItems(member.character);
    }

    for (const CampaignState::HouseStockState &state : data.party.campaign.houseStockStates)
    {
        for (const InventoryItem &item : state.standardStock)
        {
            appendInventoryItem(item);
        }
        for (const InventoryItem &item : state.specialStock)
        {
            appendInventoryItem(item);
        }
        for (const InventoryItem &item : state.spellbookStock)
        {
            appendInventoryItem(item);
        }
    }

    if (data.heldInventoryItemActive && data.heldInventoryItem.objectDescriptionId != 0)
    {
        itemIds.push_back(data.heldInventoryItem.objectDescriptionId);
    }

    const auto appendActorLoot = [&](const auto &world, const std::optional<EventRuntimeState> &events)
    {
        for (const auto &view : world.mapActorRevealedLoot)
        {
            if (view)
            {
                appendCorpseView(*view);
            }
        }
        if (events)
        {
            for (const auto &[actor, items] : events->actorExtraItemOverrides)
            {
                for (uint32_t item : items)
                {
                    if (item)
                    {
                        itemIds.push_back(item);
                    }
                }
            }
        }
    };
    const auto appendOutdoorWorld = [&](const OutdoorWorldRuntime::Snapshot &snapshot)
    {
        if (!legacyCoverage)
        {
            appendActorLoot(snapshot, snapshot.eventRuntimeState);
            for (const auto &actor : snapshot.mapActors)
            {
                if (actor.specialItemId)
                {
                    itemIds.push_back(actor.specialItemId);
                }
            }
        }
        for (const std::optional<GameplayChestViewState> &view : snapshot.materializedChestViews)
        {
            if (view)
            {
                appendChestView(*view);
            }
        }
        if (snapshot.activeChestView)
        {
            appendChestView(*snapshot.activeChestView);
        }
        for (const std::optional<GameplayCorpseViewState> &view : snapshot.mapActorCorpseViews)
        {
            if (view)
            {
                appendCorpseView(*view);
            }
        }
        if (snapshot.activeCorpseView)
        {
            appendCorpseView(*snapshot.activeCorpseView);
        }
        for (const OutdoorWorldRuntime::WorldItemState &item : snapshot.worldItems)
        {
            appendInventoryItem(item.item);
        }
    };
    const auto appendIndoorWorld = [&](const IndoorWorldRuntime::Snapshot &snapshot)
    {
        for (const std::optional<GameplayChestViewState> &view : snapshot.materializedChestViews)
        {
            if (view)
            {
                appendChestView(*view);
            }
        }
        if (snapshot.activeChestView)
        {
            appendChestView(*snapshot.activeChestView);
        }
        for (const std::optional<GameplayCorpseViewState> &view : snapshot.mapActorCorpseViews)
        {
            if (view)
            {
                appendCorpseView(*view);
            }
        }
        if (snapshot.activeCorpseView)
        {
            appendCorpseView(*snapshot.activeCorpseView);
        }
    };

    if (!legacyCoverage)
    {
        for (const auto &[npc, item] : data.party.campaign.npcItemOverrides)
        {
            if (item)
            {
                itemIds.push_back(item);
            }
        }
        for (const InventoryItem &item : data.party.waitingGivenItems)
        {
            appendInventoryItem(item);
        }
        const auto appendDrops = [&](const IndoorSceneRuntime::Snapshot &scene)
        {
            appendActorLoot(scene.worldRuntime, scene.eventRuntimeState);
            if (scene.mapDeltaData)
            {
                for (const MapDeltaActor &actor : scene.mapDeltaData->actors)
                {
                    if (actor.carriedItemId)
                    {
                        itemIds.push_back(actor.carriedItemId);
                    }
                }
                for (const MapDeltaSpriteObject &object : scene.mapDeltaData->spriteObjects)
                {
                    if (object.semanticLootContainer || (object.attributes & (SpriteAttrRemoved | SpriteAttrMissile)))
                    {
                        continue;
                    }
                    if (object.heldItem)
                    {
                        appendInventoryItem(*object.heldItem);
                    }
                    else if (const uint32_t id = spriteObjectContainedItemId(object.rawContainingItem))
                    {
                        itemIds.push_back(id);
                    }
                }
            }
        };
        if (data.hasIndoorSceneState)
        {
            appendDrops(data.indoorScene);
        }
        for (const auto &[key, scene] : data.indoorSceneStates)
        {
            appendDrops(scene);
        }
    }

    if (data.hasOutdoorRuntimeState)
    {
        appendOutdoorWorld(data.outdoorWorld);
    }
    for (const auto &[mapName, snapshot] : data.outdoorWorldStates)
    {
        (void)mapName;
        appendOutdoorWorld(snapshot);
    }
    if (data.hasIndoorSceneState)
    {
        appendIndoorWorld(data.indoorScene.worldRuntime);
    }
    for (const auto &[mapName, snapshot] : data.indoorSceneStates)
    {
        (void)mapName;
        appendIndoorWorld(snapshot.worldRuntime);
    }

    std::sort(itemIds.begin(), itemIds.end());
    itemIds.erase(std::unique(itemIds.begin(), itemIds.end()), itemIds.end());
    return itemIds;
}
}

void migrateLegacyNpcRosters(GameSaveData &data)
{
    const float gameMinutes = data.savedGameMinutes > 0.0f ? data.savedGameMinutes
        : (data.currentSceneKind == SceneKind::Outdoor ? data.outdoorWorld.gameMinutes
                                                     : data.indoorScene.worldRuntime.gameMinutes);
    const int32_t currentMinute = std::max(0, int32_t(std::floor(gameMinutes)));
    const auto migrate = [currentMinute](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }
        // Legacy map hashes are seed zero; keep the whole saved roster until its next monthly refill.
        if (state->namedMapVars.try_emplace("MMerge.RandomNPC.Seed", 0).second)
        {
            state->namedMapVars["MMerge.RandomNPC.RefillMinutes"] = currentMinute;
        }
        if (!state->generatedMercenaryRecruitsByNpcId.empty())
        {
            state->namedMapVars.try_emplace("MMerge.Mercenaries.RefillMonth", currentMinute / (28 * 24 * 60));
        }
    };
    migrate(data.outdoorWorld.eventRuntimeState);
    migrate(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
}

void markLegacyCampFireDecorVars(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionMMergeCampfireDecorVars)
    {
        return;
    }

    // Renumbering needs the map's decorations, so each map does it when next entered.
    const auto mark = [](std::optional<EventRuntimeState> &state)
    {
        if (state)
        {
            state->legacyCampFireDecorVars = true;
        }
    };
    mark(data.outdoorWorld.eventRuntimeState);
    mark(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        mark(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        mark(snapshot.eventRuntimeState);
    }
}

void markLegacySmallBarrelDecorVars(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionSmallStatBarrels)
    {
        return;
    }

    const auto mark = [](std::optional<EventRuntimeState> &state)
    {
        if (state)
        {
            state->legacySmallBarrelDecorVars = true;
        }
    };
    mark(data.outdoorWorld.eventRuntimeState);
    mark(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        mark(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        mark(snapshot.eventRuntimeState);
    }
}

// Lich promotion and Lich or vampire mercenaries wrote MM8's Mind and Body resistance slots into our Light and Dark;
// nothing else sets either to an immunity.
void migrateLegacyLichImmunities(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionLichImmunities)
    {
        return;
    }

    constexpr int MistakenImmunity = 65000;
    const auto migrate = [](Character &character)
    {
        character.permanentImmunities.light = false;
        character.permanentImmunities.dark = false;

        if (character.baseResistances.light >= MistakenImmunity)
        {
            character.baseResistances.light = 0;
        }

        if (character.baseResistances.dark >= MistakenImmunity)
        {
            character.baseResistances.dark = 0;
        }
    };
    const auto migrateRecruits = [&migrate](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        for (auto &[npcId, recruit] : state->generatedMercenaryRecruitsByNpcId)
        {
            migrate(recruit.character);
        }
    };

    for (Character &member : data.party.members)
    {
        migrate(member);
    }

    for (AdventurersInnMember &innMember : data.party.adventurersInnMembers)
    {
        migrate(innMember.character);
    }

    migrateRecruits(data.outdoorWorld.eventRuntimeState);
    migrateRecruits(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        migrateRecruits(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        migrateRecruits(snapshot.eventRuntimeState);
    }
}

void migrateLegacyMapAutonotes(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionPartyAutonotes)
    {
        return;
    }

    constexpr uint32_t AutoNotesVariableTag = 0x00DFu;
    constexpr uint32_t AutoNoteVariableTag = 0x00E1u;
    std::unordered_set<uint32_t> &autonotes = data.party.campaign.autonotes;
    const auto migrate = [&autonotes](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        for (auto iterator = state->variables.begin(); iterator != state->variables.end();)
        {
            const uint32_t tag = iterator->first & 0xFFFFu;
            const uint32_t autonoteId = iterator->first >> 16;

            if (autonoteId == 0 || (tag != AutoNoteVariableTag && tag != AutoNotesVariableTag))
            {
                ++iterator;
                continue;
            }

            if (iterator->second != 0)
            {
                autonotes.insert(autonoteId);
            }

            iterator = state->variables.erase(iterator);
        }
    };
    migrate(data.outdoorWorld.eventRuntimeState);
    migrate(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
}

void migrateLegacyMapHistory(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionPartyHistory)
    {
        return;
    }

    std::unordered_map<uint32_t, std::unordered_map<uint32_t, int32_t>> &partyHistory =
        data.party.campaign.historyEventTimesByContinent;
    const auto migrate = [&partyHistory](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        // Keep the earliest time an entry was recorded on any map.
        for (const auto &[continentId, historyTimes] : state->historyEventTimesByContinent)
        {
            for (const auto &[historyId, gameMinutes] : historyTimes)
            {
                const auto [iterator, inserted] = partyHistory[continentId].try_emplace(historyId, gameMinutes);

                if (!inserted)
                {
                    iterator->second = std::min(iterator->second, gameMinutes);
                }
            }
        }

        state->historyEventTimesByContinent.clear();
        state->historyEventTimes.clear();
    };
    migrate(data.outdoorWorld.eventRuntimeState);
    migrate(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
}

// Older events recorded every history page two pages late. Pages 1 and 2 are the forward pages, which no event recorded
// late, so only pages from 3 move.
void migrateLegacyHistoryNumbering(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionHistoryNumbering)
    {
        return;
    }

    constexpr uint32_t HistoryPageShift = 2;
    const auto renumber = [](std::unordered_map<uint32_t, int32_t> &historyTimes)
    {
        std::unordered_map<uint32_t, int32_t> renumbered;

        for (const auto &[historyId, gameMinutes] : historyTimes)
        {
            const uint32_t correctedId = historyId > HistoryPageShift ? historyId - HistoryPageShift : historyId;
            const auto [iterator, inserted] = renumbered.try_emplace(correctedId, gameMinutes);

            if (!inserted)
            {
                iterator->second = std::min(iterator->second, gameMinutes);
            }
        }

        historyTimes = std::move(renumbered);
    };
    const auto renumberState = [&renumber](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        renumber(state->historyEventTimes);

        for (auto &[continentId, historyTimes] : state->historyEventTimesByContinent)
        {
            renumber(historyTimes);
        }
    };

    for (auto &[continentId, historyTimes] : data.party.campaign.historyEventTimesByContinent)
    {
        renumber(historyTimes);
    }

    renumberState(data.outdoorWorld.eventRuntimeState);
    renumberState(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        renumberState(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        renumberState(snapshot.eventRuntimeState);
    }
}

void migrateLegacyMapJournalNotes(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionPartyJournalMapNotes)
    {
        return;
    }

    std::vector<JournalMapNote> &partyNotes = data.party.campaign.journalMapNotes;
    // Looked up by id and map rather than by a scan of the notes, so a save with many notes cannot stall the load.
    std::set<std::pair<uint32_t, std::string>> knownNotes;

    for (const JournalMapNote &note : partyNotes)
    {
        knownNotes.emplace(note.id, note.mapFileName);
    }

    const auto migrate = [&partyNotes, &knownNotes](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        for (const auto &[noteId, legacyNote] : state->runtimeMapNotes)
        {
            const std::string mapFileName = toLowerCopy(legacyNote.mapFileName);

            // Notes without a map were never drawn, and the active map's state repeats the stored one.
            if (!legacyNote.active || mapFileName.empty() || !knownNotes.emplace(legacyNote.id, mapFileName).second)
            {
                continue;
            }

            // Old saves did not record which teacher pins had an autonote; revisiting the teacher corrects it.
            partyNotes.push_back(JournalMapNote{
                legacyNote.id, legacyNote.x, legacyNote.y, mapFileName, legacyNote.text, true});
        }

        state->runtimeMapNotes.clear();
    };
    migrate(data.outdoorWorld.eventRuntimeState);
    migrate(data.indoorScene.eventRuntimeState);
    for (auto &[mapFileName, snapshot] : data.outdoorWorldStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        migrate(snapshot.eventRuntimeState);
    }
}

void migrateLegacyMm6FaceTextureKeys(
    GameSaveData &data,
    const std::function<bool(const std::string &mapFileName)> &isMm6IndoorMap)
{
    if (data.sourceSaveVersion >= SaveVersionWideExperience)
    {
        return;
    }

    // MM6's scripts make no cog swaps (every reference is negative), so any key without the face bit is a face.
    const auto migrate = [](std::optional<EventRuntimeState> &state)
    {
        if (!state)
        {
            return;
        }

        std::unordered_map<uint32_t, std::string> overrides;

        for (auto &[key, textureName] : state->textureOverrides)
        {
            overrides[EventRuntime::indoorFaceReferenceKey(key)] = std::move(textureName);
        }

        state->textureOverrides = std::move(overrides);
    };

    if (data.currentSceneKind == SceneKind::Indoor && isMm6IndoorMap(data.mapFileName))
    {
        migrate(data.indoorScene.eventRuntimeState);
    }

    for (auto &[mapFileName, snapshot] : data.indoorSceneStates)
    {
        if (isMm6IndoorMap(mapFileName))
        {
            migrate(snapshot.eventRuntimeState);
        }
    }
}

void migrateLegacyConsumedCorpseMarkers(GameSaveData &data, uint32_t sourceSaveVersion)
{
    if (sourceSaveVersion >= SaveVersionConsumedCorpseMarkers)
    {
        return;
    }

    if (data.hasOutdoorRuntimeState)
    {
        migrateLegacyOutdoorCorpseMarkers(data.outdoorWorld);
    }

    for (auto &[mapName, snapshot] : data.outdoorWorldStates)
    {
        (void)mapName;
        migrateLegacyOutdoorCorpseMarkers(snapshot);
    }

    if (data.hasIndoorSceneState)
    {
        migrateLegacyIndoorCorpseMarkers(data.indoorScene);
    }

    for (auto &[mapName, snapshot] : data.indoorSceneStates)
    {
        (void)mapName;
        migrateLegacyIndoorCorpseMarkers(snapshot);
    }
}

std::unordered_map<std::string, uint32_t> collectRequiredContentPackages(
    const GameSaveData &data,
    const ItemTable &itemTable,
    const HouseTable &houseTable,
    const std::unordered_map<std::string, uint32_t> &loadedPackageSchemas)
{
    std::unordered_map<std::string, uint32_t> result;

    for (uint32_t itemId : persistentSaveItemIds(data))
    {
        const ItemDefinition *pDefinition = itemTable.get(itemId);

        if (pDefinition == nullptr || pDefinition->packageId.empty() || pDefinition->packageId == "engine")
        {
            continue;
        }

        const auto foundSchema = loadedPackageSchemas.find(pDefinition->packageId);
        result[pDefinition->packageId] = foundSchema != loadedPackageSchemas.end() ? foundSchema->second : 0;
    }

    for (const CampaignState::HouseStockState &state : data.party.campaign.houseStockStates)
    {
        const HouseEntry *pHouseEntry = houseTable.get(state.houseId);
        if (state.generationVersion == 0
            || pHouseEntry == nullptr
            || pHouseEntry->packageId.empty()
            || pHouseEntry->packageId == "engine")
        {
            continue;
        }
        const auto foundSchema = loadedPackageSchemas.find(pHouseEntry->packageId);
        result[pHouseEntry->packageId] = foundSchema != loadedPackageSchemas.end() ? foundSchema->second : 0;
    }

    // A ruleset game needs its ruleset package at the same content schema.
    if (!data.ruleset.isStandard())
    {
        const std::string packageId = RulesetContentPackagePrefix + data.ruleset.id;
        const auto foundSchema = loadedPackageSchemas.find(packageId);
        result[packageId] = foundSchema != loadedPackageSchemas.end() ? foundSchema->second : 0;
    }

    return result;
}

bool validateRequiredContentPackageSchemas(
    const GameSaveData &data,
    const std::unordered_map<std::string, uint32_t> &loadedPackageSchemas,
    std::string &error)
{
    error.clear();

    for (const auto &[packageId, requiredSchema] : data.requiredContentPackages)
    {
        const auto foundPackage = loadedPackageSchemas.find(packageId);

        if (foundPackage == loadedPackageSchemas.end())
        {
            error = "save requires missing content package '" + packageId + "'";
            return false;
        }

        if (requiredSchema == 0 || foundPackage->second != requiredSchema)
        {
            error = "save requires content package '" + packageId + "' schema "
                + std::to_string(requiredSchema) + ", loaded schema is " + std::to_string(foundPackage->second);
            return false;
        }
    }

    return true;
}

std::vector<std::string> dropUndefinedWorldItems(GameSaveData &data, const ItemTable &itemTable)
{
    std::vector<std::string> lines;
    const ItemDefinedCheck isDefined = [&itemTable](uint32_t itemId) { return itemTable.get(itemId) != nullptr; };
    const auto undefined = [&isDefined](uint32_t itemId) { return itemId != 0 && !isDefined(itemId); };
    const auto report = [&lines](const std::string &place, const std::string &holder, uint32_t itemId)
    {
        lines.push_back(place + ": " + holder + " item " + std::to_string(itemId)
            + ", which no items table defines; it was removed");
    };
    const auto dropFromCorpse = [&](std::optional<GameplayCorpseViewState> &view, const std::string &map)
    {
        if (!view)
        {
            return;
        }

        std::erase_if(view->items, [&](const GameplayChestItemState &item)
            {
                const uint32_t itemId = item.item.objectDescriptionId;

                if (!undefined(itemId))
                {
                    return false;
                }

                report(map, "a monster's loot has", itemId);
                return true;
            });
    };
    // What both kinds of map keep of their monsters' loot.
    const auto dropFromWorld = [&](auto &world, std::optional<EventRuntimeState> &events, const std::string &map)
    {
        for (std::optional<GameplayCorpseViewState> &view : world.mapActorRevealedLoot)
        {
            dropFromCorpse(view, map);
        }

        for (std::optional<GameplayCorpseViewState> &view : world.mapActorCorpseViews)
        {
            dropFromCorpse(view, map);
        }

        dropFromCorpse(world.activeCorpseView, map);

        if (!events)
        {
            return;
        }

        // Given to its monster again when the map goes on, so it goes with what the monster carries.
        std::erase_if(events->actorItemOverrides,
            [&undefined](const auto &entry) { return undefined(entry.second); });

        for (auto &[actor, items] : events->actorExtraItemOverrides)
        {
            const std::string holder = "monster " + std::to_string(actor) + " was given";
            std::erase_if(items, [&](uint32_t itemId)
                {
                    if (!undefined(itemId))
                    {
                        return false;
                    }

                    report(map, holder, itemId);
                    return true;
                });
        }
    };
    const auto dropFromOutdoor = [&](OutdoorWorldRuntime::Snapshot &world, const std::string &map)
    {
        dropFromWorld(world, world.eventRuntimeState, map);

        for (OutdoorWorldRuntime::MapActorState &actor : world.mapActors)
        {
            if (undefined(actor.specialItemId))
            {
                report(map, "monster " + std::to_string(actor.actorId) + " (" + actor.displayName + ") carries",
                    actor.specialItemId);
                actor.specialItemId = 0;
            }
        }

        std::erase_if(world.worldItems, [&](const OutdoorWorldRuntime::WorldItemState &item)
            {
                if ((item.attributes & SpriteAttrDroppedByPlayer) != 0 || !undefined(item.item.objectDescriptionId))
                {
                    return false;
                }

                report(map, "a ground item is", item.item.objectDescriptionId);
                return true;
            });
    };
    const auto dropFromIndoor = [&](IndoorSceneRuntime::Snapshot &scene, const std::string &map)
    {
        dropFromWorld(scene.worldRuntime, scene.eventRuntimeState, map);

        if (scene.mapDeltaData)
        {
            for (const UndefinedMapItem &item : dropUndefinedMapItems(
                     scene.mapDeltaData->actors, scene.mapDeltaData->spriteObjects, isDefined))
            {
                report(map, item.holder, item.itemId);
            }
        }
    };

    if (data.hasOutdoorRuntimeState)
    {
        dropFromOutdoor(data.outdoorWorld, data.mapFileName);
    }

    for (auto &[map, world] : data.outdoorWorldStates)
    {
        dropFromOutdoor(world, map);
    }

    if (data.hasIndoorSceneState)
    {
        dropFromIndoor(data.indoorScene, data.mapFileName);
    }

    for (auto &[map, scene] : data.indoorSceneStates)
    {
        dropFromIndoor(scene, map);
    }

    for (auto &[npc, itemId] : data.party.campaign.npcItemOverrides)
    {
        if (undefined(itemId))
        {
            report("NPC " + std::to_string(npc), "was given", itemId);
            itemId = 0;
        }
    }

    return lines;
}

bool validateRequiredContentPackages(
    const GameSaveData &data,
    const ItemTable &itemTable,
    const HouseTable &houseTable,
    const std::unordered_map<std::string, uint32_t> &loadedPackageSchemas,
    std::string &error)
{
    if (!validateRequiredContentPackageSchemas(data, loadedPackageSchemas, error))
    {
        return false;
    }

    const bool legacy = data.sourceSaveVersion && data.sourceSaveVersion < SaveVersionModState;
    const std::vector<uint32_t> previouslyRecorded = legacy ? persistentSaveItemIds(data, true)
                                                           : std::vector<uint32_t>();
    for (uint32_t itemId : persistentSaveItemIds(data))
    {
        const ItemDefinition *pDefinition = itemTable.get(itemId);

        if (pDefinition == nullptr)
        {
            error = "save references missing item definition " + std::to_string(itemId);
            return false;
        }

        if (pDefinition->packageId != "engine"
            && (!legacy || std::ranges::binary_search(previouslyRecorded, itemId))
            && !data.requiredContentPackages.contains(pDefinition->packageId))
        {
            error = "save item " + std::to_string(itemId) + " is missing required package metadata for '"
                + pDefinition->packageId + "'";
            return false;
        }
    }

    for (const CampaignState::HouseStockState &state : data.party.campaign.houseStockStates)
    {
        if (state.generationVersion == 0)
        {
            continue;
        }
        const HouseEntry *pHouseEntry = houseTable.get(state.houseId);
        if (pHouseEntry == nullptr || pHouseEntry->vendorStockProfile == VendorStockProfile::None)
        {
            error = "save references missing vendor definition " + std::to_string(state.houseId);
            return false;
        }
        if (pHouseEntry->packageId != "engine"
            && !data.requiredContentPackages.contains(pHouseEntry->packageId))
        {
            error = "save vendor " + std::to_string(state.houseId)
                + " is missing required package metadata for '" + pHouseEntry->packageId + "'";
            return false;
        }
    }

    return true;
}

namespace
{
std::vector<uint8_t> encodeGameSaveData(const GameSaveData &data)
{
    BinaryWriter writer;
    writer.writeBytes(SaveMagic, sizeof(SaveMagic));
    writer.write(SaveVersion);
    writer.write(data);
    return writer.bytes();
}

std::optional<GameSaveData> decodeGameSaveData(const std::vector<uint8_t> &bytes, std::string &error)
{
    BinaryReader reader(bytes);
    char magic[sizeof(SaveMagic)] = {};
    uint32_t version = 0;

    if (!reader.readBytes(magic, sizeof(magic))
        || std::memcmp(magic, SaveMagic, sizeof(SaveMagic)) != 0
        || !reader.read(version))
    {
        error = "invalid save header";
        return std::nullopt;
    }

    if (version > SaveVersion)
    {
        error = SaveFromNewerVersionError;
        return std::nullopt;
    }

    reader.setVersion(version);

    GameSaveData data = {};
    bool decoded = false;

    try
    {
        decoded = reader.read(data);
    }
    catch (const std::exception &exception)
    {
        error = std::string("save data is corrupted: ") + exception.what();
        return std::nullopt;
    }

    // Something left over: a count was damaged, and what it hid would be gone with the next save.
    if (!decoded || reader.failed() || (version >= SaveVersionModSetChanges && reader.remainingBytes() != 0))
    {
        error = "save data is corrupted";
        return std::nullopt;
    }

    migrateLegacyConsumedCorpseMarkers(data, version);
    migrateLegacyNpcRosters(data);
    migrateLegacyMapAutonotes(data, version);
    migrateLegacyMapHistory(data, version);
    migrateLegacyHistoryNumbering(data, version);
    migrateLegacyMapJournalNotes(data, version);
    markLegacyCampFireDecorVars(data, version);
    markLegacySmallBarrelDecorVars(data, version);
    migrateLegacyLichImmunities(data, version);
    data.sourceSaveVersion = version;

    return data;
}

// A party with its ruleset state, which a save keeps elsewhere (inside the ruleset's state).
struct PartyWithRulesetState
{
    Party::Snapshot party;
};

void writeValue(BinaryWriter &writer, const PartyWithRulesetState &value)
{
    writeValue(writer, value.party);
    writeValue(writer, value.party.rulesetState);
}

bool readValue(BinaryReader &reader, PartyWithRulesetState &value)
{
    return readValue(reader, value.party) && readValue(reader, value.party.rulesetState);
}

template <typename T>
std::vector<uint8_t> encodeSection(const T &value)
{
    BinaryWriter writer;
    writer.write(value);
    return writer.bytes();
}

template <typename T>
bool decodeSection(std::span<const uint8_t> bytes, T &value)
{
    const std::vector<uint8_t> copy(bytes.begin(), bytes.end());
    BinaryReader reader(copy);

    try
    {
        return reader.read(value) && !reader.failed() && reader.remainingBytes() == 0;
    }
    catch (const std::exception &)
    {
        return false;
    }
}
}

namespace SaveSections
{
uint32_t saveVersion()
{
    return SaveVersion;
}

std::vector<uint8_t> encodeGame(const GameSaveData &data)
{
    return encodeGameSaveData(data);
}

std::optional<GameSaveData> decodeGame(std::span<const uint8_t> bytes, std::string &error)
{
    return decodeGameSaveData(std::vector<uint8_t>(bytes.begin(), bytes.end()), error);
}

std::vector<uint8_t> encodeMapStates(const GameSaveData &states)
{
    BinaryWriter writer;
    writeValue(writer, states.outdoorWorldStates);
    writeValue(writer, states.indoorSceneStates);
    visitSavedMapStates(states, [&writer](const auto &state)
        {
            writeValue(writer, state.modRevision);
            writeValue(writer, state.modPlacements);
            writeModSetState(writer, state);
            return true;
        });
    return writer.bytes();
}

bool decodeMapStates(const std::vector<uint8_t> &bytes, uint32_t version, GameSaveData &states)
{
    if (version < SaveVersionModSetChanges || version > SaveVersion)
    {
        return false;
    }

    BinaryReader reader(bytes);
    reader.setVersion(version);

    try
    {
        return readValue(reader, states.outdoorWorldStates) && readValue(reader, states.indoorSceneStates)
            && visitSavedMapStates(states, [&reader](auto &state)
                {
                    return readValue(reader, state.modRevision) && readValue(reader, state.modPlacements)
                        && readModSetState(reader, state);
                })
            && !reader.failed() && reader.remainingBytes() == 0;
    }
    catch (const std::exception &)
    {
        return false;
    }
}

std::vector<uint8_t> encodeCharacters(const Party::Snapshot &party)
{
    PartyWithRulesetState characters = {party};
    characters.party.campaign = {};
    return encodeSection(characters);
}

bool decodeCharacters(std::span<const uint8_t> bytes, Party::Snapshot &party)
{
    PartyWithRulesetState characters;

    if (!decodeSection(bytes, characters))
    {
        return false;
    }

    party = std::move(characters.party);
    return true;
}

std::vector<uint8_t> encodeCampaign(const CampaignState::Snapshot &campaign)
{
    // The party's writer holds the campaign's fields; a party of nobody carries it.
    Party::Snapshot carrier = {};
    carrier.campaign = campaign;
    return encodeSection(carrier);
}

bool decodeCampaign(std::span<const uint8_t> bytes, CampaignState::Snapshot &campaign)
{
    Party::Snapshot carrier = {};

    if (!decodeSection(bytes, carrier))
    {
        return false;
    }

    campaign = std::move(carrier.campaign);
    return true;
}

std::vector<uint8_t> encode(const InventoryItem &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, InventoryItem &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const EventRuntimeState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, EventRuntimeState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const std::unordered_map<uint32_t, RuntimeMechanismState> &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, std::unordered_map<uint32_t, RuntimeMechanismState> &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const MawGameState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, MawGameState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const OutdoorWorldRuntime::MapActorState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, OutdoorWorldRuntime::MapActorState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const std::pair<MapDeltaActor, IndoorWorldRuntime::MapActorAiState> &value)
{
    BinaryWriter writer;
    writer.write(value.first);
    writer.write(value.second);
    return writer.bytes();
}

bool decode(std::span<const uint8_t> bytes, std::pair<MapDeltaActor, IndoorWorldRuntime::MapActorAiState> &value)
{
    const std::vector<uint8_t> copy(bytes.begin(), bytes.end());
    BinaryReader reader(copy);

    try
    {
        return reader.read(value.first) && reader.read(value.second) && !reader.failed()
            && reader.remainingBytes() == 0;
    }
    catch (const std::exception &)
    {
        return false;
    }
}

std::vector<uint8_t> encode(const std::vector<OutdoorWorldRuntime::WorldItemState> &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, std::vector<OutdoorWorldRuntime::WorldItemState> &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const std::vector<MapDeltaSpriteObject> &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, std::vector<MapDeltaSpriteObject> &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const std::vector<MapDeltaDoor> &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, std::vector<MapDeltaDoor> &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const GameplayProjectileService::ProjectileState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, GameplayProjectileService::ProjectileState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const GameplayProjectileService::ProjectileImpactState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, GameplayProjectileService::ProjectileImpactState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const GameplayChestViewState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, GameplayChestViewState &value)
{
    return decodeSection(bytes, value);
}

std::vector<uint8_t> encode(const GameplayCorpseViewState &value)
{
    return encodeSection(value);
}

bool decode(std::span<const uint8_t> bytes, GameplayCorpseViewState &value)
{
    return decodeSection(bytes, value);
}
}

std::string saveDataWriteProblem(const GameSaveData &data, uint64_t encodedByteCount)
{
    if (std::string problem = contentModSaveRecordProblem(data.contentMods); !problem.empty())
    {
        return "the save would not load again: " + problem;
    }

    if (encodedByteCount > SaveFileSizeLimit)
    {
        return "the save would not load again: it is larger than "
            + std::to_string(SaveFileSizeLimit / (1024 * 1024)) + " MiB";
    }

    return {};
}

bool isRecoverySave(const std::filesystem::path &path)
{
    std::string name = path.filename().string();
    std::ranges::transform(name, name.begin(), [](unsigned char c) { return char(std::tolower(c)); });
    return name.starts_with("preupgrade_") && name.ends_with(".oysav");
}

std::optional<std::filesystem::path> mostRecentSave(const std::filesystem::path &folder,
    std::string &mapFileName, bool &hasLoadableSave)
{
    mapFileName.clear();
    hasLoadableSave = false;
    std::error_code error;
    std::vector<std::filesystem::directory_entry> entries;
    for (const auto &entry : std::filesystem::directory_iterator(folder, error))
    {
        if (entry.is_regular_file(error) && toLowerCopy(entry.path().extension().string()) == ".oysav")
        {
            entries.push_back(entry);
        }
    }
    std::sort(entries.begin(), entries.end(), [](const auto &left, const auto &right)
        {
            std::error_code firstError, secondError;
            return left.last_write_time(firstError) > right.last_write_time(secondError);
        });
    for (const auto &entry : entries)
    {
        const bool recovery = isRecoverySave(entry.path());
        if (recovery && hasLoadableSave)
        {
            continue;
        }
        std::string message;
        if (const auto summary = loadGameSaveSummaryFromPath(entry.path(), message))
        {
            hasLoadableSave = true;
            if (!recovery)
            {
                mapFileName = summary->mapFileName;
                return entry.path();
            }
        }
    }
    return std::nullopt;
}

bool protectSave(const std::filesystem::path &path, const std::string &approvedDigest, std::string &error,
    const std::filesystem::path &folder)
{
    const std::optional<std::string> digest = Engine::sha256File(path);
    if (!digest || (!approvedDigest.empty() && *digest != approvedDigest))
    {
        error = "the save changed or could not be read";
        return false;
    }

    const std::filesystem::path copy = (folder.empty() ? path.parent_path() : folder)
        / ("preupgrade_" + *digest + ".oysav");
    if (Engine::sha256File(copy) == digest)
    {
        return true;
    }

    std::error_code ec;
    std::filesystem::path temp = copy;
    temp += ".writing-" + std::to_string(std::chrono::steady_clock::now().time_since_epoch().count());
    if (!std::filesystem::copy_file(path, temp, ec))
    {
        if (ec != std::errc::file_exists)
        {
            std::filesystem::remove(temp, ec);
        }
        error = "could not create the recovery save";
        return false;
    }
    if (Engine::sha256File(temp) == digest && !std::filesystem::exists(copy, ec) && !ec)
    {
        std::filesystem::rename(temp, copy, ec);
        if (!ec)
        {
            return true;
        }
    }
    std::filesystem::remove(temp, ec);
    error = "could not keep a verified recovery save";
    return false;
}

bool protectRotatingSave(const std::filesystem::path &path, const std::vector<SavedContentMod> &target,
    std::string &error)
{
    std::error_code ec;
    if (!std::filesystem::exists(path, ec) && !ec)
    {
        return true;
    }
    // Preserve unrecognized bytes too. A bad header must not permanently disable this rotating slot.
    std::string readError;
    const auto old = loadSaveContentModsFromPath(path, readError);
    return (old && old->contentMods == target) || protectSave(path, {}, error);
}

bool saveGameDataToPath(const std::filesystem::path &path, const GameSaveData &data, std::string &error)
{
    if (isRecoverySave(path))
    {
        error = "recovery saves cannot be overwritten";
        return false;
    }
    if ((isAutosavePath(path) || isQuickSavePath(path))
        && !protectRotatingSave(path, data.contentMods.mods, error))
    {
        return false;
    }
    const std::vector<uint8_t> bytes = encodeGameSaveData(data);

    // The reader's limits first: a save it would refuse is not written, and the file it would replace stays.
    if (std::string problem = saveDataWriteProblem(data, bytes.size()); !problem.empty())
    {
        error = std::move(problem);
        return false;
    }

    std::error_code fileError;
    std::filesystem::create_directories(path.parent_path(), fileError);
    std::filesystem::path written = path;
    written += ".writing";

    {
        std::ofstream output(written, std::ios::binary | std::ios::trunc);

        if (!output)
        {
            error = "could not open save file for writing";
            return false;
        }

        output.write(reinterpret_cast<const char *>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
        output.flush();

        if (!output.good())
        {
            output.close();
            std::filesystem::remove(written, fileError);
            error = "could not write save file";
            return false;
        }
    }

    std::filesystem::rename(written, path, fileError);

    if (fileError)
    {
        std::filesystem::remove(written, fileError);
        error = "could not replace the save file";
        return false;
    }

    return true;
}

std::optional<GameSaveData> loadGameDataFromPath(const std::filesystem::path &path, std::string &error,
    const std::string &approvedDigest)
{
    std::ifstream input(path, std::ios::binary);

    if (!input)
    {
        error = "save file not found";
        return std::nullopt;
    }

    input.seekg(0, std::ios::end);
    const std::streamoff size = input.tellg();
    input.seekg(0, std::ios::beg);

    if (size <= 0)
    {
        error = "save file is empty";
        return std::nullopt;
    }

    if (uint64_t(size) > SaveFileSizeLimit)
    {
        error = "save file is larger than " + std::to_string(SaveFileSizeLimit / (1024 * 1024)) + " MiB";
        return std::nullopt;
    }

    std::vector<uint8_t> bytes(static_cast<size_t>(size));
    input.read(reinterpret_cast<char *>(bytes.data()), size);

    if (!input.good() && !input.eof())
    {
        error = "could not read save file";
        return std::nullopt;
    }

    if (!approvedDigest.empty() && Engine::sha256Hex(bytes.data(), bytes.size()) != approvedDigest)
    {
        error = "the save changed after confirmation";
        return std::nullopt;
    }
    return decodeGameSaveData(bytes, error);
}

namespace
{
SavePlaythroughInfo savePlaythroughInfo(const GameSaveData &data)
{
    SavePlaythroughInfo info;
    info.id = PlaythroughStatistics::playthroughIdOfSave(data.playthroughId, data.randomRootSeed);
    info.playedSeconds = data.sourceSaveVersion >= SaveVersionSummaryPlaythrough
        ? data.playthroughPlayedSeconds
        : PlaythroughStatistics::timelinePlayedSeconds(info.id, data.playthroughTimeline);
    return info;
}
}

std::optional<SavePlaythroughInfo> loadSavePlaythroughInfoFromPath(
    const std::filesystem::path &path,
    std::string &error)
{
    const std::optional<GameSaveData> data = loadGameDataFromPath(path, error);
    return data ? std::optional<SavePlaythroughInfo>(savePlaythroughInfo(*data)) : std::nullopt;
}

namespace
{
// "quicksave", "quicksave2", "quicksave3".
std::string quickSaveSlotName(int slot)
{
    return slot <= 1 ? "quicksave" : "quicksave" + std::to_string(slot);
}
}

std::filesystem::path quickSavePath(const std::string &playthroughId, int slot)
{
    return saveSlotPath(quickSaveSlotName(slot), playthroughId);
}

std::filesystem::path autosavePath(const std::string &playthroughId)
{
    return saveSlotPath("autosave", playthroughId);
}

bool isQuickSavePath(const std::filesystem::path &path)
{
    return quickSaveSlot(path) != 0;
}

int quickSaveSlot(const std::filesystem::path &path)
{
    // "quicksave", then the slot number from 2 up, then nothing or "_<playthrough id>".
    const std::string stem = toLowerCopy(path.stem().string());
    const std::string first = quickSaveSlotName(1);

    if (stem.rfind(first, 0) != 0)
    {
        return 0;
    }

    const size_t numberEnd = std::min(stem.find_first_not_of("0123456789", first.size()), stem.size());

    if (numberEnd != stem.size() && stem[numberEnd] != '_')
    {
        return 0;
    }

    if (numberEnd == first.size())
    {
        return 1;
    }

    const std::string number = stem.substr(first.size(), numberEnd - first.size());

    // Written without leading zeros, and the first slot without a number.
    if (number.size() > 2 || number[0] == '0')
    {
        return 0;
    }

    const int slot = std::stoi(number);
    return slot >= 2 && slot <= MaxQuickSaveSlotCount ? slot : 0;
}

bool saveQuickSaveToPath(
    const std::filesystem::path &path,
    const GameSaveData &data,
    int slotCount,
    std::string &error)
{
    slotCount = std::clamp(slotCount, 1, MaxQuickSaveSlotCount);

    if (quickSaveSlot(path) != 1)
    {
        return saveGameDataToPath(path, data, error);
    }

    // Written beside the slots first, so that nothing moves for a save that fails.
    std::filesystem::path written = path;
    written += ".tmp";
    std::error_code fileError;

    if (!saveGameDataToPath(written, data, error))
    {
        std::filesystem::remove(written, fileError);
        return false;
    }

    // The slots' file names differ only in the number behind "quicksave".
    const std::string tail = path.filename().string().substr(quickSaveSlotName(1).size());
    const auto slotPath = [&path, &tail](int slot)
    {
        return path.parent_path() / (quickSaveSlotName(slot) + tail);
    };
    int last = 1;

    while (last < slotCount && std::filesystem::exists(slotPath(last), fileError))
    {
        ++last;
    }

    for (int slot = last; slot <= MaxQuickSaveSlotCount; ++slot)
    {
        if ((slot == last || slot > slotCount) && !protectRotatingSave(slotPath(slot), data.contentMods.mods, error))
        {
            std::filesystem::remove(written, fileError);
            return false;
        }
    }

    for (int slot = last; slot > 1; --slot)
    {
        std::filesystem::rename(slotPath(slot - 1), slotPath(slot), fileError);
        if (fileError)
        {
            error = "could not rotate quicksaves";
            std::filesystem::remove(written, fileError);
            return false;
        }
    }

    for (int slot = slotCount + 1; slot <= MaxQuickSaveSlotCount; ++slot)
    {
        std::filesystem::remove(slotPath(slot), fileError);
    }

    std::filesystem::rename(written, path, fileError);

    if (fileError)
    {
        error = "could not write save file";
        std::filesystem::remove(written, fileError);
        return false;
    }

    return true;
}

bool isAutosavePath(const std::filesystem::path &path)
{
    return isSaveSlotPath(path, "autosave");
}

void migrateSharedSaveSlots(const std::filesystem::path &savesDirectory)
{
    for (const char *pSlot : {"quicksave", "autosave"})
    {
        const std::filesystem::path shared = savesDirectory / (std::string(pSlot) + ".oysav");
        std::error_code error;

        if (!std::filesystem::is_regular_file(shared, error))
        {
            continue;
        }

        std::string loadError;
        const std::optional<GameSaveSummary> summary = loadGameSaveSummaryFromPath(shared, loadError);
        std::optional<SavePlaythroughInfo> playthrough = summary ? summary->playthrough : std::nullopt;

        if (summary && !playthrough)
        {
            playthrough = loadSavePlaythroughInfoFromPath(shared, loadError);
        }

        if (!playthrough || playthrough->id.empty())
        {
            continue;
        }

        const std::filesystem::path own = savesDirectory / saveSlotPath(pSlot, playthrough->id).filename();

        if (!std::filesystem::exists(own, error))
        {
            std::filesystem::rename(shared, own, error);
        }
    }
}

std::optional<GameSaveSummary> loadGameSaveSummaryFromPath(
    const std::filesystem::path &path,
    std::string &error,
    std::optional<GameSaveData> *pWholeSave)
{
    std::ifstream input(path, std::ios::binary);

    if (!input)
    {
        error = "save file not found";
        return std::nullopt;
    }

    std::vector<uint8_t> header(sizeof(SaveMagic) + 2 * sizeof(uint32_t));
    input.read(reinterpret_cast<char *>(header.data()), static_cast<std::streamsize>(header.size()));
    header.resize(static_cast<size_t>(input.gcount()));
    BinaryReader headerReader(header);
    char magic[sizeof(SaveMagic)] = {};
    uint32_t version = 0;

    if (!headerReader.readBytes(magic, sizeof(magic))
        || std::memcmp(magic, SaveMagic, sizeof(SaveMagic)) != 0
        || !headerReader.read(version))
    {
        error = "invalid save header";
        return std::nullopt;
    }

    if (version > SaveVersion)
    {
        error = SaveFromNewerVersionError;
        return std::nullopt;
    }

    // Older saves keep the summary behind the game state, and saves of version 236 their content mods.
    if (version < SaveVersionSummaryFirst || version == SaveVersionContentMods)
    {
        input.close();
        std::optional<GameSaveData> data = loadGameDataFromPath(path, error);

        if (!data)
        {
            return std::nullopt;
        }

        GameSaveSummary summary;
        summary.mapFileName = data->mapFileName;
        summary.savedGameMinutes = data->savedGameMinutes;
        summary.ruleset = data->ruleset;
        summary.saveName = data->saveName;
        summary.previewBmp = data->previewBmp;
        summary.playthrough = savePlaythroughInfo(*data);
        summary.contentMods = data->contentMods.mods;
        summary.loneHero = savedLoneHero(*data);

        if (pWholeSave != nullptr)
        {
            *pWholeSave = std::move(data);
        }

        return summary;
    }

    uint32_t summaryByteCount = 0;
    std::error_code sizeError;
    const uintmax_t fileSize = std::filesystem::file_size(path, sizeError);

    if (!headerReader.read(summaryByteCount) || sizeError || fileSize > SaveFileSizeLimit
        || summaryByteCount > fileSize - header.size())
    {
        error = "save data is corrupted";
        return std::nullopt;
    }

    std::vector<uint8_t> summaryBytes(summaryByteCount);
    input.read(reinterpret_cast<char *>(summaryBytes.data()), static_cast<std::streamsize>(summaryBytes.size()));
    BinaryReader reader(summaryBytes);
    reader.setVersion(version);
    GameSaveSummary summary;
    bool decoded = false;

    try
    {
        decoded = static_cast<size_t>(input.gcount()) == summaryBytes.size() && readSummaryFields(reader, summary);
    }
    catch (const std::exception &)
    {
        decoded = false;
    }

    if (!decoded || reader.failed() || reader.remainingBytes() != 0)
    {
        error = "save data is corrupted";
        return std::nullopt;
    }

    return summary;
}

std::optional<SaveContentModsSummary> loadSaveContentModsFromPath(
    const std::filesystem::path &path,
    std::string &error)
{
    std::ifstream input(path, std::ios::binary);
    char magic[sizeof(SaveMagic)] = {};
    uint32_t version = 0;

    if (!input)
    {
        error = "save file not found";
        return std::nullopt;
    }

    if (!input.read(magic, sizeof(magic)) || std::memcmp(magic, SaveMagic, sizeof(SaveMagic)) != 0
        || !input.read(reinterpret_cast<char *>(&version), sizeof(version)))
    {
        error = "invalid save header";
        return std::nullopt;
    }

    if (version > SaveVersion)
    {
        error = SaveFromNewerVersionError;
        return std::nullopt;
    }

    // Saves from before content mods name none: nothing past the header is read.
    if (version < SaveVersionContentMods)
    {
        return SaveContentModsSummary{};
    }

    // A current save's summary without its preview picture (about 500 KB): the fields before it, a seek over it, the
    // fields after it.
    constexpr size_t HeadLimit = 4096;
    uint32_t summaryByteCount = 0;
    std::error_code sizeError;
    const uintmax_t fileSize = std::filesystem::file_size(path, sizeError);
    const uintmax_t headerSize = sizeof(SaveMagic) + 2 * sizeof(uint32_t);

    if (version != SaveVersionContentMods && input.read(reinterpret_cast<char *>(&summaryByteCount),
            sizeof(summaryByteCount)) && !sizeError && fileSize <= SaveFileSizeLimit
        && summaryByteCount <= fileSize - headerSize)
    {
        std::vector<uint8_t> head(std::min<size_t>(summaryByteCount, HeadLimit));
        input.read(reinterpret_cast<char *>(head.data()), std::streamsize(head.size()));
        BinaryReader reader(head);
        reader.setVersion(version);
        GameSaveSummary summary;
        uint64_t previewSize = 0;
        bool headRead = false;

        try
        {
            headRead = size_t(input.gcount()) == head.size() && readValue(reader, summary.mapFileName)
                && readValue(reader, summary.savedGameMinutes) && readValue(reader, summary.ruleset)
                && readValue(reader, summary.saveName) && readValue(reader, previewSize) && !reader.failed();
        }
        catch (const std::exception &)
        {
            headRead = false;
        }

        if (headRead)
        {
            const uint64_t tailStart = uint64_t(head.size() - reader.remainingBytes()) + previewSize;

            if (previewSize > summaryByteCount || tailStart > summaryByteCount)
            {
                error = "save data is corrupted";
                return std::nullopt;
            }

            std::vector<uint8_t> tail(size_t(summaryByteCount - tailStart));
            input.seekg(std::streamoff(headerSize + tailStart));
            input.read(reinterpret_cast<char *>(tail.data()), std::streamsize(tail.size()));
            BinaryReader tailReader(tail);
            tailReader.setVersion(version);
            SavePlaythroughInfo playthrough;
            SaveContentModsSummary contentMods;
            contentMods.saveName = std::move(summary.saveName);
            bool decoded = false;

            try
            {
                decoded = size_t(input.gcount()) == tail.size() && readValue(tailReader, playthrough.id)
                    && readValue(tailReader, playthrough.playedSeconds)
                    && readSavedContentMods(tailReader, contentMods.contentMods)
                    && (version < SaveVersionLoneHero || readValue(tailReader, summary.loneHero));
            }
            catch (const std::exception &)
            {
                decoded = false;
            }

            if (!decoded || tailReader.failed() || tailReader.remainingBytes() != 0)
            {
                error = "save data is corrupted";
                return std::nullopt;
            }

            return contentMods;
        }
    }

    // Version 236, or fields before the picture longer than the head: the summary as the Load screen reads it.
    input.close();
    std::optional<GameSaveSummary> summary = loadGameSaveSummaryFromPath(path, error);

    if (!summary)
    {
        return std::nullopt;
    }

    return SaveContentModsSummary{std::move(summary->saveName), std::move(summary->contentMods)};
}

int compareSaveNamesNaturally(const std::string &left, const std::string &right)
{
    size_t leftIndex = 0;
    size_t rightIndex = 0;

    while (leftIndex < left.size() && rightIndex < right.size())
    {
        const unsigned char leftChar = static_cast<unsigned char>(left[leftIndex]);
        const unsigned char rightChar = static_cast<unsigned char>(right[rightIndex]);

        if (std::isdigit(leftChar) && std::isdigit(rightChar))
        {
            // Digit runs compare as numbers, so "Sewer 2" sorts before "Sewer 10".
            size_t leftStart = leftIndex;
            size_t rightStart = rightIndex;

            while (leftStart < left.size() && left[leftStart] == '0')
            {
                ++leftStart;
            }

            while (rightStart < right.size() && right[rightStart] == '0')
            {
                ++rightStart;
            }

            size_t leftEnd = leftStart;
            size_t rightEnd = rightStart;

            while (leftEnd < left.size() && std::isdigit(static_cast<unsigned char>(left[leftEnd])))
            {
                ++leftEnd;
            }

            while (rightEnd < right.size() && std::isdigit(static_cast<unsigned char>(right[rightEnd])))
            {
                ++rightEnd;
            }

            if (leftEnd - leftStart != rightEnd - rightStart)
            {
                return leftEnd - leftStart < rightEnd - rightStart ? -1 : 1;
            }

            const int digitOrder = left.compare(leftStart, leftEnd - leftStart, right, rightStart, rightEnd - rightStart);

            if (digitOrder != 0)
            {
                return digitOrder < 0 ? -1 : 1;
            }

            leftIndex = leftEnd;
            rightIndex = rightEnd;
            continue;
        }

        const int lowerLeft = std::tolower(leftChar);
        const int lowerRight = std::tolower(rightChar);

        if (lowerLeft != lowerRight)
        {
            return lowerLeft < lowerRight ? -1 : 1;
        }

        ++leftIndex;
        ++rightIndex;
    }

    if (leftIndex < left.size() || rightIndex < right.size())
    {
        return leftIndex < left.size() ? 1 : -1;
    }

    return 0;
}

bool compareSavesForDisplay(
    const std::filesystem::path &leftPath,
    const std::string &leftName,
    const std::filesystem::path &rightPath,
    const std::string &rightName)
{
    const int leftPriority = savePathDisplayPriority(leftPath);
    const int rightPriority = savePathDisplayPriority(rightPath);

    if (leftPriority != rightPriority)
    {
        return leftPriority < rightPriority;
    }

    const int nameOrder = compareSaveNamesNaturally(leftName, rightName);

    if (nameOrder != 0)
    {
        return nameOrder < 0;
    }

    return compareSaveNamesNaturally(leftPath.filename().string(), rightPath.filename().string()) < 0;
}
}
