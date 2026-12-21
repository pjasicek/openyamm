#pragma once

#include "engine/AssetFileSystem.h"
#include "game/arcomage/ArcomageTypes.h"
#include "game/gameplay/TrainerDirectory.h"
#include "game/content/ContentModHandIns.h"
#include "game/content/ContentModMapAdditions.h"
#include "game/content/ContentModSelection.h"
#include "game/content/ContentModTables.h"
#include "game/content/NamedMods.h"
#include "game/audio/SoundCatalog.h"
#include "game/content/RulesetDefinition.h"
#include "game/tables/AwardTable.h"
#include "game/tables/ChestTable.h"
#include "game/tables/CharacterInspectTable.h"
#include "game/tables/CharacterDollTable.h"
#include "game/tables/ClassMultiplierTable.h"
#include "game/tables/ClassSkillTable.h"
#include "game/tables/FaceAnimationTable.h"
#include "game/tables/HouseTable.h"
#include "game/tables/IconFrameTable.h"
#include "game/tables/JournalAutonoteTable.h"
#include "game/tables/JournalHistoryTable.h"
#include "game/tables/JournalQuestTable.h"
#include "game/items/ItemEnchantTables.h"
#include "game/tables/ItemTable.h"
#include "game/maps/MapAssetLoader.h"
#include "game/maps/BackFaceCulling.h"
#include "game/maps/MapRegistry.h"
#include "game/mm9/Mm9MapTransition.h"
#include "game/mm9/Mm9TeacherSchedule.h"
#include "game/mm9/Mm9QuestMarkers.h"
#include "game/mm9/Mm9RudeDialogue.h"
#include "game/mm9/Mm9HirelingTable.h"
#include "game/party/SummonerPets.h"
#include "game/tables/HiveMindTable.h"
#include "game/mm9/Mm9SkillTrainer.h"
#include "game/mm9/Mm9TransportRoute.h"
#include "game/outdoor/WeatherModel.h"
#include "game/tables/MapStats.h"
#include "game/tables/MonsterProjectileTable.h"
#include "game/tables/MonsterTable.h"
#include "game/tables/MergedBaseTables.h"
#include "game/tables/WebOfWorldsTable.h"
#include "game/tables/MapEntranceTable.h"
#include "game/tables/NpcDialogTable.h"
#include "game/tables/ObjectTable.h"
#include "game/tables/PortraitFrameTable.h"
#include "game/tables/PortraitFxEventTable.h"
#include "game/tables/PotionMixingTable.h"
#include "game/tables/PotionNoteTable.h"
#include "game/rules/ClassAbilities.h"
#include "game/rules/ClassResources.h"
#include "game/rules/ClassTraits.h"
#include "game/rules/ClassWeapons.h"
#include "game/rules/SoloTalents.h"
#include "game/rules/maw/MawCraftingData.h"
#include "game/rules/maw/MawDimensionMaps.h"
#include "game/rules/maw/MawTexts.h"
#include "game/rules/maw/MawItemData.h"
#include "game/rules/maw/MawPromotions.h"
#include "game/rules/maw/MawMonsterLevels.h"
#include "game/tables/ReadableScrollTable.h"
#include "game/tables/RaceStartingStatsTable.h"
#include "game/tables/RosterTable.h"
#include "game/tables/SpellTable.h"
#include "game/tables/SpellFxTable.h"
#include "game/tables/TransitionTable.h"

#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <optional>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace OpenYAMM::Game
{
struct KeyedTableContributionRows;
struct SkyLibraryModText;

struct LoadedTableSummary
{
    std::string virtualPath;
    size_t dataRowCount;
    size_t columnCount;
};

class GameDataLoader
{
public:
    // Unbinds its solo talent table (soloTalentTable()) when that is the one bound, so nothing reads it freed.
    ~GameDataLoader();

    void setActiveWorldId(const std::string &worldId);
    // (Re)loads the tables only one world has (MM9's RUDE dialogue, hirelings, trainers, routes, ...) for the active
    // world, as the full load does; a world switch calls it after setActiveWorldId and rebinds GameDataRepository.
    bool loadWorldScopedTables(const Engine::AssetFileSystem &assetFileSystem);
    // The ruleset whose table overrides the next load applies; Standard (no overrides) until set.
    void setActiveRuleset(
        const RulesetDefinition &ruleset, AdventureScenario scenario = AdventureScenario::Original);
    AdventureScenario activeScenario() const;
    std::string activeScenarioRoot() const;
    // Whether a loaded layer keeps a defeated party's gold (layer.yml party_death keep_gold; Mandate of the Hive).
    bool layersKeepGoldOnDefeat() const;
    // Whether an active layer limits each member's spellbook to its class's schools (`spellbook.class_schools_only`).
    bool layersShowClassSchoolsOnly() const;
    // The loaded layers' objective QBits (layer.yml objectives), counted with the world's.
    std::vector<uint32_t> layerObjectiveQBits() const;
    const RulesetDefinition &activeRuleset() const;
    // The named mods that are on, in their order (mountNamedMods): their table rows apply after the ruleset's on
    // every load (docs/NAMED_MODS.md). None until set.
    void setNamedMods(std::vector<NamedModManifest> mods);
    // The content mods that are on (format 2), in their order: each table they contribute to is composed right before
    // its typed reader, after the ruleset's, the layers' and the worlds' rows (docs/plans/CONTENT_MODS.md). A
    // contribution that does not apply fails the load: no table is played with half of a mod. None until set.
    void setContentMods(std::vector<ContentModManifest> mods);
    // What the content mods added to and changed in a table at the last load (its logical name, as map_stats); null
    // for a table none of them touched.
    const ContentModTableProvenance *contentModProvenance(const std::string &table) const;
    // Why the last load refused the content mods, one line per problem; empty when they applied.
    const std::vector<std::string> &contentModProblems() const;
    const std::vector<ContentModManifest> &contentMods() const;
    // What a save made now records of the content mods: the gameplay mods in their order with their versions,
    // API, save schema and fingerprint, and the numbers assigned to their records.
    const ContentModSaveRecord &contentModSaveRecord() const;
    // The content mods' additions to a map they do not own (ContentModMapAdditions.h); empty for most maps.
    const std::vector<ContentModMapAdditionSet> &contentMapAdditions(const std::string &mapFileName) const;
    // The kill_credits rows of the mod that owns a map, each with its event after the additions'; empty for most maps.
    const std::vector<ContentModKillCredit> &contentKillCredits(const std::string &mapFileName) const;
    // The content mods' music tracks (their music rows, ContentModMedia.h): the file each number plays from, for the
    // audio system (musicTrackVirtualPath). Empty without mods.
    const std::unordered_map<int, std::string> &contentModMusicPaths() const;
    // The loading pictures a mod gives one of its own new maps (its loading_pictures rows, in order); empty for the
    // others, which keep their continent's or world's pages.
    std::vector<std::string> contentModLoadingPictures(const std::string &mapFileName) const;
    // What the content mods generate for a map's script: the additions' entrances and kill hooks, then the owner's kill
    // credits. Empty for most maps.
    std::string contentModMapLua(const std::string &mapFileName) const;
    // A map's script as the game's code runs it: its own source (`ownSource`, nullopt when it has none) with the
    // game's overlays, then contentModMapLua. On a map a content mod owns, the own source is not part of it: the
    // mod's map script runs after this text, in the mod's Lua environment (contentModMapScriptChunks), so the
    // generated entrances and kill hooks hold their event numbers first. nullopt when there is neither; with no
    // own source, `resolvedPath` names the script for messages.
    std::optional<std::string> composeMapLuaSource(
        const Engine::AssetFileSystem &assetFileSystem,
        const MapStatsEntry &map,
        const std::optional<std::string> &ownSource,
        std::string &resolvedPath) const;
    // Whether the content mods compose under `ruleset` and `scenario`: every table they contribute to is built by the
    // function that loads it in play, in a loader of its own that is thrown away. The loaded tables, the session and
    // the running game are not touched, so a caller can refuse a ruleset change before it clears anything. True at
    // once without content mods; false with the reasons added to `problems`.
    bool preflightContentMods(
        const Engine::AssetFileSystem &assetFileSystem,
        const RulesetDefinition &ruleset,
        AdventureScenario scenario,
        std::vector<std::string> &problems) const;
    // Puts the mods of `catalog` on as the game's start does, for the game and a scenario's own loader alike: the
    // named and content mods set, the content mods' preflight under the loader's ruleset, then their sky files
    // (readContentModSkyTexts). A selection that fails is put aside whole: refused in the catalog with its first
    // problem (refuseContentModSelection, also in `refusal`), no content mod in the loader and no private mount.
    // `skyTexts` gets the mods' sky files, none when refused. False only when the private mounts cannot be cleared.
    bool activateContentMods(
        Engine::AssetFileSystem &assetFileSystem,
        NamedModCatalog &catalog,
        std::vector<SkyLibraryModText> &skyTexts,
        std::string &refusal);
    // The content mods' sounds: their sounds rows composed over the engine's and the mounted worlds' sounds, each
    // checked (contentModSoundProblem), for the sound catalog (GameAudioSystem::initializeMenuAudio). True with none
    // when no mod has sounds; false with the reasons in contentModProblems.
    bool loadContentModSounds(const Engine::AssetFileSystem &assetFileSystem, std::vector<ContentModSound> &sounds);
    // The paths of the active ruleset's table contributions the last load applied, so a test can find one that no
    // loader reads (audit DAT-1: map_stats.txt was skipped for weeks).
    const std::set<std::string> &appliedRulesetContributions() const;
    // The active ruleset's package directory ("engine/rulesets/<id>/"), whose map and event overlays load after the worlds';
    // empty for Standard.
    std::string activeRulesetRoot() const;
    void setInitialMapFileName(const std::string &fileName);
    // Actor models (settings `actor_models`): the merged models/actors.yml of every mounted world, or only
    // overrideManifestPath when it is set. Map loads then skip the sprites of the monsters they bind.
    void setActorModels(bool enabled, const std::string &overrideManifestPath);
    // Whether map loads read the surface material maps of face textures (video.surface_materials).
    void setSurfaceMaterials(bool enabled) { m_surfaceMaterials = enabled; }
    // Every map's back-face culling instead of its world's ([debug] back_face_culling); none: the world's.
    void setBackFaceCullingOverride(std::optional<BackFaceCulling> mode) { m_backFaceCullingOverride = mode; }
    // Loads the actor model manifest (every mounted world's actors.yml) when actor models are on; a map load does it.
    bool ensureActorModelManifest(const Engine::AssetFileSystem &assetFileSystem,
        const MapLoadProgressPump &progressPump = {});
    // Null while actor models are off or before the first map load.
    const std::shared_ptr<const ActorModelManifest> &actorModelManifest() const;
    bool load(const Engine::AssetFileSystem &assetFileSystem);
    bool loadCommonForGameplay(const Engine::AssetFileSystem &assetFileSystem);
    bool loadForGameplay(const Engine::AssetFileSystem &assetFileSystem);
    bool loadForHeadlessGameplay(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMapById(const Engine::AssetFileSystem &assetFileSystem, int mapId);
    bool loadMapByIdForGameplay(
        const Engine::AssetFileSystem &assetFileSystem, int mapId, uint8_t doomfallDensity = 0);
    bool loadMapByIdForHeadlessGameplay(const Engine::AssetFileSystem &assetFileSystem, int mapId);
    bool loadMapByFileName(const Engine::AssetFileSystem &assetFileSystem, const std::string &fileName);
    bool loadMapByFileNameForGameplay(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &fileName,
        const MapLoadProgressPump &progressPump = {},
        uint8_t doomfallDensity = 0);
    bool loadMapByFileNameForHeadlessGameplay(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &fileName
    );
    // Decoration billboards without baked lighting (MapLoadPurpose::DecorationPlacements).
    bool loadMapByFileNameForDecorationPlacements(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &fileName
    );
    const std::vector<LoadedTableSummary> &getLoadedTables() const;
    const std::optional<MapAssetInfo> &getSelectedMap() const;
    size_t releaseSelectedMapRenderSourcePixels();
    bool selectedMapRenderSourcePixelsReleased() const;
    // What MonsterRules::mapAssetVariant said of the selected map when it was loaded for play.
    uint64_t selectedMapRulesVariant() const;
    size_t lastReleasedMapRenderSourcePixelBytes() const;
    const MapStats &getMapStats() const;
    const MapRegistry &getMapRegistry() const;
    // The manifests the last load read (every load reads them for its map edges); null before a load.
    const std::vector<WorldManifest> *loadedWorldManifests() const;
    const MonsterTable &getMonsterTable() const;
    const MonsterProjectileTable &getMonsterProjectileTable() const;
    const ObjectTable &getObjectTable() const;
    const SpellTable &getSpellTable() const;
    const ItemTable &getItemTable() const;
    // The world whose MM6-MM8 rules a world follows: the game its world.yml sourceGame names, else the world itself.
    std::string ruleWorldId(const std::string &worldId) const;
    // The mounted worlds that play as one of MM6-MM8, with that game, by world id (ruleWorldId).
    const std::unordered_map<std::string, std::string> &ruleWorldIds() const;
    const std::unordered_map<std::string, uint32_t> &getLoadedContentPackageSchemas() const;
    const StandardItemEnchantTable &getStandardItemEnchantTable() const;
    const SpecialItemEnchantTable &getSpecialItemEnchantTable() const;
    const ChestTable &getChestTable() const;
    const HouseTable &getHouseTable() const;
    const AwardTable &getAwardTable() const;
    const JournalQuestTable &getJournalQuestTable() const;
    const JournalHistoryTable &getJournalHistoryTable() const;
    const JournalAutonoteTable &getJournalAutonoteTable() const;
    const ClassMultiplierTable &getClassMultiplierTable() const;
    const ClassSkillTable &getClassSkillTable() const;
    const NpcDialogTable &getNpcDialogTable() const;
    const Mm9MapTransitionTable &getMm9MapTransitionTable() const;
    const Mm9TeacherScheduleTable &getMm9TeacherScheduleTable() const;
    const Mm9RudeDialogueTable &getMm9RudeDialogueTable() const;
    const Mm9SkillTrainerTable &getMm9SkillTrainerTable() const;
    // The MM9 world's hirelings; empty in other worlds.
    const Mm9HirelingTable &getMm9HirelingTable() const;
    // An active layer's pets.yml (the Summoner's pets); null without one.
    const SummonerPetTable *getSummonerPetTable() const;
    // A layer's hive_mind.yml (the Kreegan scenario); null without one.
    const HiveMindTable *getHiveMindTable() const;
    const Mm9TransportRouteTable &getMm9TransportRouteTable() const;
    const Mm9QuestInteractionTable &getMm9QuestInteractionTable() const;
    const RosterTable &getRosterTable() const;
    const CharacterDollTable &getCharacterDollTable() const;
    const CharacterInspectTable &getCharacterInspectTable() const;
    const RaceStartingStatsTable &getRaceStartingStatsTable() const;
    const ReadableScrollTable &getReadableScrollTable() const;
    const PotionMixingTable &getPotionMixingTable() const;
    const PotionNoteTable &getPotionNoteTable() const;
    const ArcomageLibrary &getArcomageLibrary() const;
    const PortraitFrameTable &getPortraitFrameTable() const;
    const IconFrameTable &getIconFrameTable() const;
    const SpellFxTable &getSpellFxTable() const;
    const PortraitFxEventTable &getPortraitFxEventTable() const;
    const FaceAnimationTable &getFaceAnimationTable() const;
    const TransitionTable &getTransitionTable() const;
    const MergedClassExtraTable &getMergedClassExtraTable() const;
    const MergedCharacterSelectionTable &getMergedCharacterSelectionTable() const;
    const MergedRaceSkillTable &getMergedRaceSkillTable() const;
    const MergedTeacherTopicTable &getMergedTeacherTopicTable() const;
    const MergedTeacherAutonoteTable &getMergedTeacherAutonoteTable() const;
    const TrainerDirectory &getTrainerDirectory() const;
    const MergedNpcProfessionTable &getMergedNpcProfessionTable() const;
    const MergedNpcNameTable &getMergedNpcNameTable() const;
    const MergedNpcBtbTable &getMergedNpcBtbTable() const;
    const MergedNewsTopicTable &getMergedNewsAreaTopicTable() const;
    const MergedNewsTopicTable &getMergedNewsContinentTopicTable() const;
    const MergedNewsProfessionTopicTable &getMergedNewsProfessionTopicTable() const;
    const MergedMonsterPortraitTable &getMergedMonsterPortraitTable() const;
    const MergedPotionSettingTable &getMergedPotionSettingTable() const;
    // The MAW ruleset's map level data; null unless MAW is the active ruleset.
    const MawMapLevels *mawMapLevels() const;
    // The MAW ruleset's item data (artifacts, legendary affixes); null unless MAW is the active ruleset.
    const MawItemData *mawItemData() const;
    // What the last MAW load made of each content mod item and new map, by "item:<id>" and "map:<file>"
    // (contentModMawItemText, contentModMawMapText; "MAW: explicit" for the mod's own entries).
    const std::map<std::string, std::string> &contentModMawReport() const;
    const MawPromotionData *mawPromotionData() const;
    const MawCraftingData *mawCraftingData() const;
    const MawDimensionData *mawDimensionData() const;
    const MawTextData *mawTextData() const;
    const MergedReagentSettingTable &getMergedReagentSettingTable() const;
    const MergedAdditionalUiTable &getMergedAdditionalUiTable() const;
    const MergedBolsterFormulaTable &getMergedBolsterFormulaTable() const;
    const MergedBolsterMapTable &getMergedBolsterMapTable() const;
    const MergedBolsterMonsterTable &getMergedBolsterMonsterTable() const;
    const MergedCharacterVoiceTable &getMergedCharacterVoiceTable() const;
    const MergedClassStartingStatTable &getMergedClassStartingStatsSourceTable() const;
    const MergedComplexItemPictureOffsetTable &getMergedComplexItemPictureOffsetTable() const;
    const MergedComplexItemPictureTable &getMergedComplexItemPictureTable() const;
    const MergedContinentSettingTable &getMergedContinentSettingTable() const;
    const MergedContinentSettingEntry *findMergedContinentSettingsForMap(const MapStatsEntry &map) const;
    const MergedHardwareWaterTextureTable &getMergedHardwareWaterTextureTable() const;
    const MergedHouseExitTable &getMergedHouseExitTable() const;
    const MergedHouseRuleTable &getMergedHouseRuleTable() const;
    const MergedHistoryTable &getMergedMm7HistoryTable() const;
    const MergedOutdoorTravelTable &getMergedOutdoorTravelTable() const;
    const MergedOverlayTable &getMergedOverlayTable() const;
    const MergedTownPortalSwitchTable &getMergedTownPortalSwitchTable() const;
    const MergedDimensionDoorTable &getMergedDimensionDoorTable() const;
    const WebOfWorldsTable &getWebOfWorldsTable() const;
    const MapEntranceTable &getMapEntranceTable() const;
    const MergedTransportIndexTable &getMergedTransportIndexTable() const;
    const MergedTransportLocationTable &getMergedTransportLocationTable() const;
    // The map's weather.yml entry when some stage of its until_qbit chain holds an hour (hold_time, Kore W-1), for an
    // indoor map's world runtime; null for every other map.
    std::shared_ptr<const WeatherMapChances> heldClockEntry(
        const Engine::AssetFileSystem &assetFileSystem, const std::string &mapFileName);

private:
    bool loadInternal(const Engine::AssetFileSystem &assetFileSystem, MapLoadPurpose mapLoadPurpose, bool loadInitialMap);
    bool loadTable(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &virtualPath,
        size_t &dataRowCount,
        size_t &columnCount
    );
    static bool isDataRow(const std::vector<std::string> &row);
    bool loadInitialMap(const Engine::AssetFileSystem &assetFileSystem, MapLoadPurpose mapLoadPurpose);
    bool loadSelectedMap(
        const Engine::AssetFileSystem &assetFileSystem,
        int mapId,
        MapLoadPurpose mapLoadPurpose,
        const MapLoadProgressPump &progressPump = {},
        uint8_t doomfallDensity = 0);
    void applyMergedContinentSettingsToSelectedMap(const Engine::AssetFileSystem &assetFileSystem);
    // An indoor map open to the sky with scene `sky: {weather}` (MM9's outdoor regions as BLVs): its weather profile
    // (weather.yml rules and this map's chances), as an outdoor map's; nothing for every other indoor map.
    void applyOpenSkyWeatherToSelectedMap(const Engine::AssetFileSystem &assetFileSystem);
    const WeatherRules &weatherRules(const Engine::AssetFileSystem &assetFileSystem);
    // Every layer's package (rulesetLayers), whose tables each load applies after the ruleset's, in id order.
    bool loadLayers(const Engine::AssetFileSystem &assetFileSystem);
    // class_extra.txt (with the ruleset's and the layers' rows), registered (registerClasses) before any table that
    // names classes.
    bool loadClassRegistry(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMapStats(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMonsterTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMonsterProjectileTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadObjectTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadActorProfiles(const Engine::AssetFileSystem &assetFileSystem);
    bool loadSpellTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadItemTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadItemEnchantTables(const Engine::AssetFileSystem &assetFileSystem);
    bool loadChestTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadHouseTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadAwardTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadWorldAwardTextOverrides(const Engine::AssetFileSystem &assetFileSystem, const WorldManifest &manifest);
    bool loadJournalTables(const Engine::AssetFileSystem &assetFileSystem);
    bool loadClassMultiplierTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadClassSkillTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadNpcDialogTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMm9MapTransitionTable(const Engine::AssetFileSystem &assetFileSystem, const WorldManifest &manifest);
    bool loadMm9TeacherScheduleTable(const Engine::AssetFileSystem &assetFileSystem, const WorldManifest &manifest);
    bool loadMm9RudeDialogueTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadRulesetMm9DialogueRows(const Engine::AssetFileSystem &assetFileSystem);
    bool addRulesetMm9DialogueRows(const Engine::AssetFileSystem &assetFileSystem, Mm9RudeDialogueTable &table) const;
    bool loadMm9SkillTrainerTable(const Engine::AssetFileSystem &assetFileSystem);
    // MM9's lesson table over its dialogue table, from the skill_trainers contribution of worlds/mm9/world.yml
    // (whichever world is active); null, with the reason printed, when it cannot be read.
    std::shared_ptr<Mm9SkillTrainerTable> readMm9SkillTrainerTable(
        const Engine::AssetFileSystem &assetFileSystem,
        const Mm9RudeDialogueTable &dialogue);
    bool loadMm9HirelingTable(const Engine::AssetFileSystem &assetFileSystem, const WorldManifest &manifest);
    bool loadSummonerPetTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadHiveMindTable(const Engine::AssetFileSystem &assetFileSystem);
    // The layers' class bars (class_resources.yml), bound for the rules and the HUD (ClassResources.h).
    bool loadClassResourceTable(const Engine::AssetFileSystem &assetFileSystem);
    // Their class ability pages (class_abilities.yml, ClassAbilities.h), bound the same way.
    bool loadClassAbilityTable(const Engine::AssetFileSystem &assetFileSystem);
    // Their class weapon rules (class_weapons.yml, ClassWeapons.h), bound the same way.
    bool loadClassWeaponTable(const Engine::AssetFileSystem &assetFileSystem);
    // Their classes' traits (layer.yml `traits`, ClassTraits.h): the active ruleset's, every placeholder known.
    bool loadClassTraitTable();
    bool loadMm9TransportRouteTable(const Engine::AssetFileSystem &assetFileSystem, const WorldManifest &manifest);
    bool loadMm9QuestInteractionTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadRosterTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadCharacterDollTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadCharacterInspectTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadRaceStartingStatsTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadReadableScrollTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPotionMixingTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPotionNoteTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadArcomageLibrary(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPortraitFrameTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadIconFrameTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadSpellFxTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPortraitFxEventTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadFaceAnimationTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadTransitionTable(const Engine::AssetFileSystem &assetFileSystem);
    bool loadMergedBaseTables(const Engine::AssetFileSystem &assetFileSystem);
    bool applyMergedRuntimeTables();
    bool loadFirstTextTableRows(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::vector<std::string> &virtualPaths,
        std::vector<std::vector<std::string>> &rows
    );
    bool loadTextTableRows(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &virtualPath,
        std::vector<std::vector<std::string>> &rows
    );
    // A whole data file (not a text table) under the active ruleset: its replacement if it has one.
    std::optional<std::string> readRulesetDataFile(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &virtualPath
    ) const;
    // The world.yml manifests of the mounted worlds, read once per load; null when one cannot be read.
    const std::vector<WorldManifest> *mountedWorldManifests(const Engine::AssetFileSystem &assetFileSystem);
    // Adds the rows the mounted worlds contribute to tableName (world.yml tableContributions, mode append) after rows:
    // each row's id in idColumn lies in its world's range of the contribution's idDomain and is new. A row that leaves
    // worldIdColumn empty gets its world's id there. Nothing contributed leaves rows untouched.
    bool appendWorldTableRows(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &tableName,
        size_t idColumn,
        std::vector<std::vector<std::string>> &rows,
        size_t worldIdColumn = SIZE_MAX);
    // The same for a table keyed by a map file name in keyColumn (outdoor_travels, map_navigation, house_exits): a
    // row's map must have a map_stats row in its world's range of the contribution's idDomain and no row yet.
    bool appendWorldMapKeyedTableRows(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &tableName,
        size_t keyColumn,
        std::vector<std::vector<std::string>> &rows);
    // The shop and guild rows the mounted worlds add to house_rules (tableContributions `house_rules`, mode append):
    // each under an engine section, keyed by an id in the world's range of the contribution's idDomain.
    bool appendWorldHouseRuleRows(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPotionEffects(const Engine::AssetFileSystem &assetFileSystem);
    // The solo run's talents (data_tables/talents.yml), bound for the rules and screens (soloTalentTable()).
    bool loadSoloTalents(const Engine::AssetFileSystem &assetFileSystem);
    bool loadRulesetData(const Engine::AssetFileSystem &assetFileSystem);
    // MAW's map levels and item data as MAW loads them: its data files, then the mounted worlds' and the scenario's
    // balance and item bases. False with the reason logged.
    bool loadMawMapAndItemData(const Engine::AssetFileSystem &assetFileSystem, MawMapLevels &mapLevels,
        MawItemData &itemData);
    // The content mods under MAW (ContentModMaw.h), after the runtime tables: each mod's maw_items and maw_balance
    // files (its own items, maps and monsters only), then the derived entries of its items and new maps that no file
    // gives (m_contentModMawReport). The problems are added to `problems`; false when there are any.
    bool applyContentModMaw(const Engine::AssetFileSystem &assetFileSystem, MawMapLevels &mapLevels,
        MawItemData &itemData, std::vector<std::string> &problems);
    // Preflight: whether the mods compose under MAW whichever ruleset is active, so a mod MAW refuses is known before
    // a switch to it. True at once when the MAW load of this loader has applied them already.
    bool checkContentModMaw(const Engine::AssetFileSystem &assetFileSystem);
    // Every skill teacher from the loaded tables, with trainer_places.txt (and the mounted worlds' own rows), the
    // Ledger of Teachers' teacher_ledger.yml and, when MM9 is mounted, Chedian's actor teachers.
    bool loadTrainerDirectory(const Engine::AssetFileSystem &assetFileSystem);
    // The mounted worlds' map entrances (tableContributions `map_entrances`, mode append), checked against map stats;
    // no contribution, no entrance markers.
    bool loadMapEntranceTable(const Engine::AssetFileSystem &assetFileSystem);
    // Applies the active ruleset's override or replacement of this engine table, if it has one, then the named mods'
    // rows of it.
    bool applyActiveRulesetTable(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::string &virtualPath,
        std::vector<std::vector<std::string>> &rows
    ) const;

    // Composes the content mods' records of the descriptor's table into its effective rows. True at once when no
    // content mod is on or none contributes to the table; false, with the problems logged and kept
    // (contentModProblems), when a record does not apply.
    bool applyContentModTable(const ContentModTableDescriptor &descriptor, std::vector<std::vector<std::string>> &rows);
    // Every table the mods touch whose engine source is sourcePath ("engine/data_tables/npc.txt"), composed into rows
    // right before its reader; map_stats and the route sections have their own calls.
    bool applyContentModTables(const std::string &sourcePath, std::vector<std::vector<std::string>> &rows);
    // The boat_routes and stable_routes attachments, each on its own section of house_rules.txt's rows.
    bool applyContentModRouteSections(std::vector<std::vector<std::string>> &rows);
    // Binds each content mod's new maps to the map_stats rows it added (MapStatsEntry::contentOwner); false with the
    // problems when a row names a map its mod does not ship or a shipped map has no row of its mod. Checks and numbers
    // the mods' additions to maps they do not own (m_contentMapAdditions).
    bool bindContentModMaps(const Engine::AssetFileSystem &assetFileSystem);
    // After the monster table: resolves the monsters of the actors and spawns the mods add to maps (a spawn's family
    // to its tiers); false with the problems when one is unknown or another mod's the mod does not require.
    bool checkContentMapActors();
    // The items chests and item additions place: items of the game, of the mod or of a mod it requires, and an item
    // that lies on the ground one the object table can draw.
    bool checkContentMapItems();
    // With the item table: the content mods' item art. Each mod icon (assets/icons/) is named <mod>_... and no icon
    // of the game or of another mod has its name; each mod item's picture is an icon of the game, of the mod or of a
    // mod it requires; the item_models binding (world_items/items.yml) binds the mod's own icons to models through
    // resolveContentModAssetPath, added to `groundModels`. A mod item drawn by its own icon with no model lies on the
    // ground as the loot satchel. False with the problems.
    bool bindContentModItemArt(const Engine::AssetFileSystem &assetFileSystem, ItemModelBindings &groundModels);
    // After the monster, projectile and item tables: the mods' monsters (monster_stats and monster_descriptors rows
    // paired, in complete A, B and C families inside the mod's idRanges monsters, missiles that exist, each bound to a
    // model by the mod's actor_models file), their drops (a monster and an item the mod may name) and the encounters
    // of the mods' map rows (families with A, B and C); false with the problems.
    bool checkContentModMonsters(const Engine::AssetFileSystem &assetFileSystem);
    // Preflight: builds each mod's model bindings as the game builds them when the monster appears (the model loads).
    bool checkContentModActorModels(const Engine::AssetFileSystem &assetFileSystem);
    // Composes the mods' hand_ins and checks each against its topic, items and QBits (ContentModHandIns.h).
    bool loadContentModHandIns();
    // A bolster_maps row a mod adds is for one of its own new maps, and every new map is on a continent: its row's,
    // else its world's (m_contentMapWorldContinents).
    bool checkContentBolsterMaps(const Engine::AssetFileSystem &assetFileSystem);
    // A house a mod adds whose type takes its service from house_rules.txt names a row of its type's section there.
    // The mods' portraits and adventurers (contentModCharacterProblems): their doll layers and face frames, a roster
    // picture's portrait, a hand-in's recruit.
    bool checkContentModCharacters(const Engine::AssetFileSystem &assetFileSystem);
    bool checkContentModHouses();
    // A house a mod adds shows a picture of its own (contentModPictureProblem), plays an enter sound the game or the mod
    // (or a mod it requires) has by name, and greets with a sound: its sound_base + 1 is one of those sounds.
    bool checkContentModMediaAndLinks(const Engine::AssetFileSystem &assetFileSystem);
    // Each number a mod attaches (an NPC's topic, a boat's destination) names a record of the game (its own rows and
    // the mounted worlds', as the tables hold them), of the mod or of a mod it requires (review R1#5).
    bool checkContentModAttachments(const Engine::AssetFileSystem &assetFileSystem);
    // The typed values a mod writes into a record (a topic's text, a transport location's map; a roster adventurer's
    // picture is checkContentModCharacters'): each, as the composed table holds it, names a record that exists, and
    // its writer (the mod that patched the field, else the record's adder) reaches the record's mod through its own
    // `requires` (review 2 S1#9).
    bool checkContentModReferences();
    // The mods' kill_credits rows (m_contentKillCredits), each for a new map of its own mod, numbered after the
    // additions' events on that map; the problems are added to `problems`. False when the rows do not compose (the
    // composition reports why).
    bool loadContentKillCredits(std::vector<std::string> &problems);
    // The mods' music and loading_pictures rows (ContentModMedia.h), each checked: a track's number, name and file, a
    // picture's map (a new map of its own mod) and icon, and every map's music_track that names a mod's track. Fills
    // m_contentModMusicPaths and m_contentModLoadingPictures; the problems are added to `problems`. False when the rows
    // do not compose.
    bool bindContentModMedia(const Engine::AssetFileSystem &assetFileSystem, std::vector<std::string> &problems);
    // Every mod item (items, as composed into `itemRows`): its package, loot eligibility and the effect profile of its
    // item_effects row. The mods' item_effects rows are composed here, each mod's a contribution of its own.
    bool composeContentModItems(
        const std::vector<ContentModRow> &randomItemRows,
        std::vector<std::vector<std::string>> &itemRows,
        std::vector<KeyedTableContributionRows> &effectContributions);
    // Preflight: no map's own script has an event the game gives the content mods' entrances and kill hooks there.
    bool checkContentMapEvents(const Engine::AssetFileSystem &assetFileSystem);
    // The programs the mods' scripts run in, built as the game builds them: the global program (Global.lua, the mods'
    // topics and hand-ins, every mod's global script) and each map's a mod adds to or scripts (the map's script, its
    // generated events, every mod's script for it). A script that loads alone and not beside the others (two mods
    // registering one event) is a problem: the game would leave it out (review R1#6).
    void checkContentModPrograms(
        const Engine::AssetFileSystem &assetFileSystem,
        const std::optional<std::string> &supportSource,
        std::vector<std::string> &problems) const;
    bool contentModsTouch(const std::string &table) const;
    // Loads the tables the content mods contribute to, and only those (preflightContentMods).
    bool loadContentModTables(const Engine::AssetFileSystem &assetFileSystem);
    bool loadPlacedMonsterNames(const Engine::AssetFileSystem &assetFileSystem);

    // The decoration rows of the map loads (m_mapAssetLoadSharedCache), with the active ruleset's and the named mods'
    // edits: filled before a map's assets load, so the drawn decorations and the gameplay registry read the same rows.
    bool ensureDecorationRows(const Engine::AssetFileSystem &assetFileSystem);
    // The rows ensureDecorationRows built (the engine's, the active world's, the ruleset's edits, the content mods'
    // decorations); empty before.
    const std::vector<std::vector<std::string>> &decorationRows() const;
    // The content mods' decorations rows composed into the decoration rows, each checked
    // (contentModDecorationProblem); false with the problems.
    bool composeContentModDecorations(
        const Engine::AssetFileSystem &assetFileSystem,
        std::vector<std::vector<std::string>> &rows);
    // Preflight: the mods' decoration_models and indoor_decoration_models files, at their fixed paths, bind only
    // decorations their mod adds, and each model loads.
    bool checkContentModDecorationModels(const Engine::AssetFileSystem &assetFileSystem);

    std::vector<LoadedTableSummary> m_loadedTables;
    std::string m_activeWorldId = "mm8";
    RulesetDefinition m_activeRuleset = standardRulesetDefinition();
    AdventureScenario m_activeScenario = AdventureScenario::Original;
    std::vector<LayerDefinition> m_layers;
    std::optional<std::vector<WorldManifest>> m_mountedWorldManifests;
    // The continents of the mods' new maps that have no bolster_maps row of their own: their world's (map id to
    // continent; checkContentBolsterMaps).
    std::unordered_map<uint32_t, uint32_t> m_contentMapWorldContinents;
    // The mounted worlds that play as one of MM6-MM8 (world.yml sourceGame naming that game, not the world itself),
    // by world id: their houses, skies and items follow that game's rules (ruleWorldId).
    std::unordered_map<std::string, std::string> m_ruleWorldIds;
    std::vector<NamedModManifest> m_namedMods;
    std::vector<ContentModManifest> m_contentMods;
    std::map<std::string, ContentModTableProvenance> m_contentModProvenance;
    // The composed roster and character_data rows while the load checks the mods' adventurers; empty otherwise.
    std::vector<std::vector<std::string>> m_contentRosterRows;
    std::vector<std::vector<std::string>> m_contentCharacterRows;
    std::vector<std::string> m_contentModProblems;
    ContentModSaveRecord m_contentModSaveRecord;
    // The content mods' additions to maps they do not own, by map file (lower case), in the mods' order.
    std::map<std::string, std::vector<ContentModMapAdditionSet>> m_contentMapAdditions;
    // The owners' kill credits for their own maps, by map file (lower case).
    std::map<std::string, std::vector<ContentModKillCredit>> m_contentKillCredits;
    // The mods' tracks by number (their files), and their maps' loading pictures by map file (lower case).
    std::unordered_map<int, std::string> m_contentModMusicPaths;
    std::unordered_map<std::string, std::vector<std::string>> m_contentModLoadingPictures;
    std::vector<ContentModHandIn> m_contentHandIns;
    std::vector<ContentModTopicLine> m_contentTopicLines;
    mutable std::set<std::string> m_appliedRulesetContributions;
    bool m_actorModelsEnabled = false;
    bool m_surfaceMaterials = false;
    std::optional<BackFaceCulling> m_backFaceCullingOverride;
    std::string m_actorModelManifestOverride;
    std::shared_ptr<const ActorModelManifest> m_pActorModelManifest;
    // The world and asset content m_pActorModelManifest was read for.
    std::string m_actorModelManifestWorldId;
    uint64_t m_actorModelManifestGeneration = 0;
    std::string m_initialMapFileName;
    std::optional<std::unordered_set<std::string>> m_knownSkyNames;
    std::unordered_map<std::string, std::string> m_resolvedMergedSkyTextureNameByKey;
    std::optional<WeatherRules> m_weatherRules;
    std::unordered_map<std::string, std::unordered_map<std::string, std::string>> m_scriptBitmapDirectoryAssetPathsByPath;
    std::unordered_map<std::string, std::optional<std::string>> m_scriptBitmapPathByKey;
    std::unordered_map<std::string, std::optional<MapAssetBitmapPixelsResult>> m_scriptBitmapPixelsByKey;
    MapRegistry m_mapRegistry;
    MapStats m_mapStats;
    MonsterTable m_monsterTable;
    MonsterProjectileTable m_monsterProjectileTable;
    ObjectTable m_objectTable;
    SpellTable m_spellTable;
    ItemTable m_itemTable;
    void recordActiveRulesetSchema();
    std::unordered_map<std::string, uint32_t> m_loadedContentPackageSchemas = {{"engine", 1}};
    StandardItemEnchantTable m_standardItemEnchantTable;
    SpecialItemEnchantTable m_specialItemEnchantTable;
    ChestTable m_chestTable;
    HouseTable m_houseTable;
    AwardTable m_awardTable;
    JournalQuestTable m_journalQuestTable;
    JournalHistoryTable m_journalHistoryTable;
    JournalAutonoteTable m_journalAutonoteTable;
    ClassMultiplierTable m_classMultiplierTable;
    ClassSkillTable m_classSkillTable;
    NpcDialogTable m_npcDialogTable;
    std::shared_ptr<Mm9MapTransitionTable> m_pMm9MapTransitionTable;
    std::shared_ptr<Mm9TeacherScheduleTable> m_pMm9TeacherScheduleTable;
    std::shared_ptr<Mm9RudeDialogueTable> m_pMm9RudeDialogueTable;
    std::shared_ptr<Mm9SkillTrainerTable> m_pMm9SkillTrainerTable;
    std::shared_ptr<Mm9HirelingTable> m_pMm9HirelingTable;
    std::optional<SummonerPetTable> m_summonerPetTable;
    std::optional<HiveMindTable> m_hiveMindTable;
    ClassResourceTable m_classResourceTable;
    ClassAbilityTable m_classAbilityTable;
    ClassWeaponTable m_classWeaponTable;
    ClassTraitTable m_classTraitTable;
    std::shared_ptr<Mm9TransportRouteTable> m_pMm9TransportRouteTable;
    Mm9QuestInteractionTable m_mm9QuestInteractionTable;
    RosterTable m_rosterTable;
    CharacterDollTable m_characterDollTable;
    CharacterInspectTable m_characterInspectTable;
    RaceStartingStatsTable m_raceStartingStatsTable;
    ReadableScrollTable m_readableScrollTable;
    PotionMixingTable m_potionMixingTable;
    PotionNoteTable m_potionNoteTable;
    ArcomageLibrary m_arcomageLibrary;
    PortraitFrameTable m_portraitFrameTable;
    IconFrameTable m_iconFrameTable;
    SpellFxTable m_spellFxTable;
    PortraitFxEventTable m_portraitFxEventTable;
    FaceAnimationTable m_faceAnimationTable;
    TransitionTable m_transitionTable;
    MergedClassExtraTable m_mergedClassExtraTable;
    MergedCharacterSelectionTable m_mergedCharacterSelectionTable;
    MergedRaceSkillTable m_mergedRaceSkillTable;
    MergedTeacherTopicTable m_mergedTeacherTopicTable;
    MergedTeacherAutonoteTable m_mergedTeacherAutonoteTable;
    TrainerDirectory m_trainerDirectory;
    MergedNpcProfessionTable m_mergedNpcProfessionTable;
    MergedNpcNameTable m_mergedNpcNameTable;
    MergedNpcBtbTable m_mergedNpcBtbTable;
    MergedNewsTopicTable m_mergedNewsAreaTopicTable;
    MergedNewsTopicTable m_mergedNewsContinentTopicTable;
    MergedNewsProfessionTopicTable m_mergedNewsProfessionTopicTable;
    MergedMonsterPortraitTable m_mergedMonsterPortraitTable;
    MergedPotionSettingTable m_mergedPotionSettingTable;
    SoloTalentTable m_soloTalentTable;
    std::optional<MawMapLevels> m_mawMapLevels;
    std::optional<MawItemData> m_mawItemData;
    std::map<std::string, std::string> m_contentModMawReport;
    std::optional<MawPromotionData> m_mawPromotionData;
    std::optional<MawCraftingData> m_mawCraftingData;
    std::optional<MawDimensionData> m_mawDimensionData;
    std::optional<MawTextData> m_mawTextData;
    MergedReagentSettingTable m_mergedReagentSettingTable;
    MergedAdditionalUiTable m_mergedAdditionalUiTable;
    MergedBolsterFormulaTable m_mergedBolsterFormulaTable;
    MergedBolsterMapTable m_mergedBolsterMapTable;
    MergedBolsterMonsterTable m_mergedBolsterMonsterTable;
    MergedCharacterVoiceTable m_mergedCharacterVoiceTable;
    MergedClassStartingStatTable m_mergedClassStartingStatsSourceTable;
    MergedComplexItemPictureOffsetTable m_mergedComplexItemPictureOffsetTable;
    MergedComplexItemPictureTable m_mergedComplexItemPictureTable;
    MergedContinentSettingTable m_mergedContinentSettingTable;
    MergedHardwareWaterTextureTable m_mergedHardwareWaterTextureTable;
    MergedHouseExitTable m_mergedHouseExitTable;
    MergedHouseRuleTable m_mergedHouseRuleTable;
    MergedHistoryTable m_mergedMm7HistoryTable;
    MergedOutdoorTravelTable m_mergedOutdoorTravelTable;
    MergedOverlayTable m_mergedOverlayTable;
    MergedTownPortalSwitchTable m_mergedTownPortalSwitchTable;
    MergedDimensionDoorTable m_mergedDimensionDoorTable;
    WebOfWorldsTable m_webOfWorldsTable;
    MapEntranceTable m_mapEntranceTable;
    MergedTransportIndexTable m_mergedTransportIndexTable;
    MergedTransportLocationTable m_mergedTransportLocationTable;
    MapAssetLoadSharedCache m_mapAssetLoadSharedCache;
    std::optional<MapAssetInfo> m_selectedMap;
    bool m_selectedMapRenderSourcePixelsReleased = false;
    uint64_t m_selectedMapRulesVariant = 0;
    size_t m_lastReleasedMapRenderSourcePixelBytes = 0;
};
}
