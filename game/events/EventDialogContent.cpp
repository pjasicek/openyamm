#include "game/events/EventDialogContent.h"
#include "engine/Localization.h"

#include "game/events/ISceneEventContext.h"
#include "game/gameplay/ActorNameText.h"
#include "game/gameplay/ArenaRuntime.h"
#include "game/gameplay/GenericActorDialog.h"
#include "game/gameplay/HouseInteraction.h"
#include "game/gameplay/NpcFollowerRuntime.h"
#include "game/gameplay/MasteryTeacherDialog.h"
#include "game/gameplay/ReputationRuntime.h"
#include "game/mm9/Mm9MapTransition.h"
#include "game/party/SkillData.h"
#include "game/rules/GameRules.h"
#include "game/rules/MonsterRules.h"
#include "game/rules/SkillRules.h"
#include "game/StringUtils.h"
#include "game/tables/MergedBaseTables.h"

#include <algorithm>
#include <array>
#include <cmath>
#include <unordered_map>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr const char *TransitionVideoDirectory = "Videos/Transitions";
constexpr size_t MaxNpcFollowerCount = 4;
constexpr uint32_t NpcBegTopicId = 1766;
constexpr uint32_t NpcThreatTopicId = 1767;
constexpr uint32_t NpcBribeTopicId = 1768;
constexpr uint32_t Mm6BountyHuntTopicId = 1712;
constexpr uint32_t NewSorpigalTownHallHouseId = 208;
constexpr uint32_t MistTownHallHouseId = 210;
constexpr uint32_t SilverCoveTownHallHouseId = 211;

std::optional<NpcEntry> runtimeNpcEntryIfExists(
    const NpcDialogTable *pNpcDialogTable,
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId);

bool houseExtraExitIsAvailable(const HouseEntry &houseEntry, const Party *pParty)
{
    return houseEntry.extraExit.has_value()
        && (houseEntry.extraExit->requiredQuestBit == 0
            || (pParty != nullptr && pParty->campaign().hasQuestBit(houseEntry.extraExit->requiredQuestBit)));
}

bool shouldUseResidentOnlyHouseLobby(
    const HouseEntry &houseEntry,
    HouseServiceType serviceType,
    const std::vector<uint32_t> &residentNpcIds,
    const NpcDialogTable *pNpcDialogTable,
    const EventRuntimeState &eventRuntimeState)
{
    if (serviceType != HouseServiceType::None
        && !residentNpcIds.empty()
        && houseEntry.extraExit.has_value()
        && houseEntry.proprietorName.empty()
        && houseEntry.proprietorTitle.empty())
    {
        return true;
    }

    if (serviceType != HouseServiceType::TownHall
        || residentNpcIds.empty()
        || houseEntry.proprietorPictureId != 0)
    {
        return false;
    }

    if (houseEntry.id == NewSorpigalTownHallHouseId
        || houseEntry.id == MistTownHallHouseId
        || houseEntry.id == SilverCoveTownHallHouseId)
    {
        return true;
    }

    for (uint32_t residentNpcId : residentNpcIds)
    {
        const std::optional<NpcEntry> resident =
            runtimeNpcEntryIfExists(pNpcDialogTable, eventRuntimeState, residentNpcId);

        if (resident
            && std::find(
                resident->topicIds.begin(),
                resident->topicIds.end(),
                Mm6BountyHuntTopicId) != resident->topicIds.end())
        {
            return true;
        }
    }

    return false;
}

const char *transitionImageName(uint32_t imageId)
{
    static constexpr std::array<const char *, 11> ImageNames = {{
        "",
        "Ticon01",
        "Ticon02",
        "Ticon03",
        "Ticon04",
        "Ticon05",
        "ISTAIRUP",
        "ITRAP",
        "Outside",
        "IDOOR",
        "ISECDOOR"
    }};

    return imageId < ImageNames.size() ? ImageNames[imageId] : "";
}

const char *defaultDungeonTransitionImageName()
{
    // TODO: Replace this with data-accurate Ticon01..Ticon05 selection per dungeon transition.
    return "Ticon01";
}

const char *defaultOutdoorTransitionImageName()
{
    return "Outside";
}

NpcEntry runtimeNpcEntry(
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId)
{
    const NpcEntry *pBaseNpc = npcDialogTable.getNpc(npcId);
    NpcEntry entry = pBaseNpc != nullptr ? *pBaseNpc : NpcEntry{};
    entry.id = npcId;

    const std::unordered_map<uint32_t, std::string>::const_iterator nameIt =
        eventRuntimeState.npcNameOverrides.find(npcId);
    if (nameIt != eventRuntimeState.npcNameOverrides.end())
    {
        entry.name = nameIt->second;
    }

    const std::unordered_map<uint32_t, uint32_t>::const_iterator pictureIt =
        eventRuntimeState.npcPictureOverrides.find(npcId);
    if (pictureIt != eventRuntimeState.npcPictureOverrides.end())
    {
        entry.pictureId = pictureIt->second;
    }

    const std::unordered_map<uint32_t, uint32_t>::const_iterator professionIt =
        eventRuntimeState.npcProfessionOverrides.find(npcId);
    if (professionIt != eventRuntimeState.npcProfessionOverrides.end())
    {
        entry.professionId = professionIt->second;
    }

    entry.female = eventRuntimeState.femaleGeneratedNpcIds.contains(npcId);
    return entry;
}

std::optional<NpcEntry> runtimeNpcEntryIfExists(
    const NpcDialogTable *pNpcDialogTable,
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId)
{
    if (pNpcDialogTable == nullptr)
    {
        return std::nullopt;
    }

    const bool hasBaseNpc = pNpcDialogTable->getNpc(npcId) != nullptr;
    const bool hasRuntimeNpc =
        eventRuntimeState.npcNameOverrides.contains(npcId)
        || eventRuntimeState.npcPictureOverrides.contains(npcId)
        || eventRuntimeState.npcProfessionOverrides.contains(npcId);

    if (!hasBaseNpc && !hasRuntimeNpc)
    {
        return std::nullopt;
    }

    return runtimeNpcEntry(*pNpcDialogTable, eventRuntimeState, npcId);
}

std::string lowerMapFileName(const std::string &fileName)
{
    return toLowerCopy(fileName);
}

bool hasHiredNpcFollower(const EventRuntimeState &eventRuntimeState, uint32_t npcId)
{
    return std::find_if(
        eventRuntimeState.hiredNpcFollowers.begin(),
        eventRuntimeState.hiredNpcFollowers.end(),
        [npcId](const EventRuntimeState::HiredNpcFollower &follower)
        {
            return follower.npcId == npcId;
        }) != eventRuntimeState.hiredNpcFollowers.end();
}

bool npcCanOfferProfessionHire(
    const NpcEntry &npc,
    const MergedNpcProfessionEntry &profession,
    bool allowProfessionBasedHire)
{
    return npc.joins || (allowProfessionBasedHire && profession.joins);
}

void appendNpcBtbAction(
    EventDialogContent &dialog,
    const NpcDialogTable &npcDialogTable,
    uint32_t topicId,
    uint32_t successTextId,
    uint32_t failTextId,
    bool accepts,
    uint32_t cost = 0)
{
    const std::optional<NpcDialogTable::ResolvedTopic> topic = npcDialogTable.getTopicById(topicId);

    EventDialogAction action = {};
    action.kind = EventDialogActionKind::NpcBtb;
    action.id = topicId;
    action.secondaryId = accepts ? successTextId : failTextId;
    action.argument = accepts ? "accepted" : "rejected";
    action.label = topic && !topic->topic.empty()
        ? Engine::localizeRecord(topic->topic, "npc_topic", topic->id, "title")
        : Engine::tr("Talk");
    if (topicId == NpcBribeTopicId && cost != 0)
    {
        action.label = Engine::tr("{topic} {cost} Gold", {{"topic", action.label}, {"cost", cost}});
    }
    dialog.actions.push_back(std::move(action));
}

bool isRuntimeRandomNpc(const EventRuntimeState &eventRuntimeState, uint32_t npcId)
{
    return eventRuntimeState.npcNameOverrides.contains(npcId)
        && eventRuntimeState.npcProfessionOverrides.contains(npcId);
}

bool npcBtbDialogueAccessGrantedToday(
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId,
    float currentGameMinutes)
{
    const std::unordered_map<uint32_t, int32_t>::const_iterator accessIt =
        eventRuntimeState.variables.find(npcBtbDialogueAccessVariableKey(npcId));

    if (accessIt == eventRuntimeState.variables.end())
    {
        return false;
    }

    const uint32_t currentDay = npcBtbDialogueAccessDay(currentGameMinutes);
    return currentDay == 0 || accessIt->second == static_cast<int32_t>(currentDay);
}

bool continentReputationAffectsNpc(
    const MapStatsEntry *pCurrentMap,
    const MergedContinentSettingTable *pContinentSettingTable)
{
    if (pCurrentMap == nullptr || pContinentSettingTable == nullptr)
    {
        return true;
    }

    const MergedContinentSettingEntry *pContinentSetting =
        pContinentSettingTable->findById(pCurrentMap->mergedContinentId);

    return pContinentSetting == nullptr || pContinentSetting->reputationAffectsNpc;
}

const MergedContinentSettingEntry *currentContinentSetting(
    const MapStatsEntry *pCurrentMap,
    const MergedContinentSettingTable *pContinentSettingTable)
{
    if (pCurrentMap == nullptr || pContinentSettingTable == nullptr)
    {
        return nullptr;
    }

    return pContinentSettingTable->findById(pCurrentMap->mergedContinentId);
}

bool continentAllowsProfessionNews(
    const MapStatsEntry *pCurrentMap,
    const MergedContinentSettingTable *pContinentSettingTable)
{
    const MergedContinentSettingEntry *pContinentSetting =
        currentContinentSetting(pCurrentMap, pContinentSettingTable);

    return pContinentSetting == nullptr || pContinentSetting->tellProfessionNews;
}

bool continentAllowsNpcFollowers(
    const MapStatsEntry *pCurrentMap,
    const MergedContinentSettingTable *pContinentSettingTable)
{
    const MergedContinentSettingEntry *pContinentSetting =
        currentContinentSetting(pCurrentMap, pContinentSettingTable);

    return pContinentSetting == nullptr || pContinentSetting->npcFollowers;
}

bool randomNpcNeedsBtbGate(
    const EventRuntimeState &eventRuntimeState,
    const MapStatsEntry *pCurrentMap,
    const IGameplayWorldRuntime *pWorldRuntime,
    const MergedContinentSettingTable *pContinentSettingTable,
    uint32_t npcId,
    bool npcIsHired,
    const MergedNpcBtbEntry *pBtbEntry,
    float currentGameMinutes)
{
    if (npcIsHired
        || pBtbEntry == nullptr
        || !isRuntimeRandomNpc(eventRuntimeState, npcId)
        || !continentReputationAffectsNpc(pCurrentMap, pContinentSettingTable)
        || npcBtbDialogueAccessGrantedToday(eventRuntimeState, npcId, currentGameMinutes)
        || pWorldRuntime == nullptr)
    {
        return false;
    }

    return effectivePartyReputation(pWorldRuntime->currentLocationReputation(), &eventRuntimeState) > 5;
}

std::string generatedNpcGreetingText(
    const EventRuntimeState &runtimeState,
    const NpcEntry &npc,
    const NpcDialogTable &npcDialogTable,
    const MergedNpcProfessionEntry &profession,
    const MergedNpcBtbEntry &personality,
    const MapStatsEntry *pCurrentMap,
    const Party *pParty,
    const IGameplayWorldRuntime *pWorldRuntime,
    const MergedContinentSettingTable *pContinentSettingTable,
    float currentGameMinutes,
    bool npcIsHired,
    bool seenGreeting)
{
    const std::optional<std::string> groupNews =
        generatedNpcGroupNewsText(runtimeState, npcDialogTable, npc.id, pCurrentMap);
    if (groupNews && !groupNews->empty())
    {
        return Engine::localize(*groupNews);
    }

    // Use the same access decision as the conversation actions, so a refusal never offers Join.
    const bool refusesConversation = continentAllowsNpcFollowers(pCurrentMap, pContinentSettingTable)
        && randomNpcNeedsBtbGate(
            runtimeState, pCurrentMap, pWorldRuntime, pContinentSettingTable,
            npc.id, npcIsHired, &personality, currentGameMinutes);
    const uint32_t textId = refusesConversation
        ? (seenGreeting ? personality.reputationBelowZeroSecondGoodTextId
                        : personality.reputationBelowZeroFirstGoodTextId)
        : (seenGreeting ? personality.reputationOkSecondTextId : personality.reputationOkFirstTextId);
    const std::optional<std::string> text = npcDialogTable.getText(textId);
    const int reputation = pWorldRuntime != nullptr
        ? effectivePartyReputation(pWorldRuntime->currentLocationReputation(), &runtimeState)
        : 0;
    const int requiredReputation = personality.creed == "Dark"
        ? personality.requiredReputation : -personality.requiredReputation;
    return text ? formatNpcProfessionText(
        *text, npc, profession, pParty, reputation, requiredReputation, currentGameMinutes) : std::string();
}

std::string lowerTransitionTitle(const std::string &title)
{
    std::string normalized = toLowerCopy(title);
    normalized.erase(
        std::remove(normalized.begin(), normalized.end(), '"'),
        normalized.end());

    return normalized;
}

std::string comparableTransitionTitle(const std::string &title)
{
    std::string normalized = lowerTransitionTitle(title);

    constexpr const char *ThePrefix = "the ";
    if (normalized.starts_with(ThePrefix))
    {
        normalized.erase(0, std::char_traits<char>::length(ThePrefix));
    }

    return normalized;
}

std::string transitionVideoNameForTransitionTitle(const std::string &title)
{
    const std::string normalized = lowerTransitionTitle(title);

    static constexpr std::pair<const char *, const char *> TitleVideos[] = {
        {"abandoned temple", "ab_temp"},
        {"pirate outpost", "p_outpst"},
        {"smuggler's cove", "smg_cove"},
        {"dire wolf lair", "dire_lr"},
        {"dire wolf den", "dire_lr"},
        {"merchanthouse of alvar", "mrch_hs"},
        {"merchant house of alvar", "mrch_hs"},
        {"inside the crystal", "in_cryst"},
        {"escaton's crystal", "in_cryst"},
        {"wasp nest", "wasp_nst"},
        {"ogre raiding fort", "ogre_ft"},
        {"ogre fortress", "ogre_ft"},
        {"troll tomb", "trol_tmb"},
        {"ancient troll home", "trol_tmb"},
        {"cyclops larder", "cyc_lr"},
        {"chain of fire", "ch_fire"},
        {"dragon hunter camp", "dh_camp"},
        {"dragon hunter's camp", "dh_camp"},
        {"dragon cave", "drgn_cav"},
        {"ilsingore's cave", "drgn_cav"},
        {"yaardrake's cave", "drgn_cav"},
        {"old loeb's cave", "drgn_cav"},
        {"naga vault", "naga_vlt"},
        {"temple of the sun", "tpl_sun"},
        {"abandoned druid circle", "ab_druid"},
        {"druid circle", "ab_druid"},
        {"minotaur lair", "mino_lr"},
        {"balthazar lair", "mino_lr"},
        {"barbarian fortress", "barb_frt"},
        {"pirate stronghold", "p_strong"},
        {"abandoned pirate keep", "a_p_keep"},
        {"small sub pen", "s_subpen"},
        {"hand-cranked submarine", "s_subpen"},
        {"passage under regna", "rsub"},
        {"necromancers' guild", "nec_gild"},
        {"mad necromancer's lab", "mad_lab"},
        {"castle of air", "cstl_air"},
        {"castle of fire", "cstl_fir"},
        {"war camp", "war_camp"},
        {"eschaton's palace", "esch_pal"},
        {"prison of the lord of air", "pr_elords"},
        {"prison of the lord of earth", "pr_lorde"},
        {"prison of the lord of fire", "pr_lordf"},
        {"prison of the lord of water", "pr_lordw"},
        {"gateway to the plane of air", "gw_air"},
        {"gateway to the plane of earth", "gw_earth"},
        {"gateway to the plane of fire", "gw_fire"},
        {"gateway to the plane of water", "gw_water"}
    };

    for (const std::pair<const char *, const char *> &entry : TitleVideos)
    {
        if (normalized == entry.first)
        {
            return entry.second;
        }
    }

    return {};
}

std::string transitionVideoNameForDungeonHouse(
    const HouseTable *pHouseTable,
    const MapStatsEntry *pCurrentMap,
    const std::string &transitionTitle)
{
    if (pHouseTable == nullptr || pCurrentMap == nullptr || transitionTitle.empty())
    {
        return {};
    }

    const std::string normalizedTitle = comparableTransitionTitle(transitionTitle);

    for (const auto &[houseId, houseEntry] : pHouseTable->entries())
    {
        static_cast<void>(houseId);

        if (houseEntry.type != "Dungeon Ent"
            || houseEntry.mapId != static_cast<uint32_t>(pCurrentMap->id)
            || houseEntry.videoName.empty())
        {
            continue;
        }

        if (comparableTransitionTitle(houseEntry.name) == normalizedTitle
            || comparableTransitionTitle(houseEntry.buildingName) == normalizedTitle)
        {
            return houseEntry.videoName;
        }
    }

    return {};
}

std::string transitionVideoNameForDungeonHouseId(const HouseTable *pHouseTable, uint32_t houseId)
{
    if (pHouseTable == nullptr || houseId == 0)
    {
        return {};
    }

    const HouseEntry *pHouseEntry = pHouseTable->get(houseId);

    if (pHouseEntry == nullptr || pHouseEntry->type != "Dungeon Ent" || pHouseEntry->videoName.empty())
    {
        return {};
    }

    return pHouseEntry->videoName;
}

std::string transitionVideoNameForMap(const std::string &mapFileName)
{
    const std::string normalized = lowerMapFileName(mapFileName);

    static constexpr std::pair<const char *, const char *> MapVideos[] = {
        {"d05.blv", "ab_temp"},
        {"d06.blv", "p_outpst"},
        {"d07.blv", "smg_cove"},
        {"d08.blv", "dire_lr"},
        {"d09.blv", "mrch_hs"},
        {"d10.blv", "in_cryst"},
        {"d11.blv", "wasp_nst"},
        {"d12.blv", "ogre_ft"},
        {"d13.blv", "trol_tmb"},
        {"d14.blv", "cyc_lr"},
        {"d15.blv", "ch_fire"},
        {"d16.blv", "dh_camp"},
        {"d17.blv", "drgn_cav"},
        {"d18.blv", "naga_vlt"},
        {"d19.blv", "nec_gild"},
        {"d20.blv", "mad_lab"},
        {"d22.blv", "tpl_sun"},
        {"d23.blv", "ab_druid"},
        {"d24.blv", "mino_lr"},
        {"d25.blv", "barb_frt"},
        {"d27.blv", "cstl_air"},
        {"d29.blv", "cstl_fir"},
        {"d30.blv", "war_camp"},
        {"d31.blv", "p_strong"},
        {"d32.blv", "a_p_keep"},
        {"d33.blv", "rsub"},
        {"d34.blv", "s_subpen"},
        {"d35.blv", "esch_pal"},
        {"d36.blv", "pr_elords"},
        {"d37.blv", "pr_lordf"},
        {"d38.blv", "pr_lordw"},
        {"d39.blv", "pr_lorde"},
        {"d43.blv", "trol_tmb"},
        {"d47.blv", "drgn_cav"},
        {"d48.blv", "drgn_cav"},
        {"d49.blv", "drgn_cav"},
        {"elema.odm", "gw_air"},
        {"eleme.odm", "gw_earth"},
        {"elemf.odm", "gw_fire"},
        {"elemw.odm", "gw_water"}
    };

    for (const std::pair<const char *, const char *> &entry : MapVideos)
    {
        if (normalized == entry.first)
        {
            return entry.second;
        }
    }

    return {};
}

const MapStatsEntry *findMapEntryByFileName(
    const std::vector<MapStatsEntry> *pMapEntries,
    const std::string &fileName)
{
    if (pMapEntries == nullptr)
    {
        return nullptr;
    }

    const std::string normalizedFileName = toLowerCopy(fileName);

    for (const MapStatsEntry &entry : *pMapEntries)
    {
        if (toLowerCopy(entry.fileName) == normalizedFileName)
        {
            return &entry;
        }
    }

    return nullptr;
}

const std::optional<MapEdgeTransition> *currentMapTransitionForContext(
    const EventRuntimeState::PendingDialogueContext &context,
    const MapStatsEntry *pCurrentMap)
{
    if (context.kind != DialogueContextKind::MapTransition || pCurrentMap == nullptr)
    {
        return nullptr;
    }

    return pCurrentMap->mapTransitionAtSource(context.sourceId);
}

std::vector<std::string> wrapDialogText(const std::string &text, size_t width)
{
    if (text.empty() || width == 0)
    {
        return {};
    }

    std::vector<std::string> lines;
    std::string currentLine;

    for (char character : text)
    {
        if (character == '\r')
        {
            continue;
        }

        if (character == '\n')
        {
            lines.push_back(currentLine);
            currentLine.clear();
            continue;
        }

        currentLine.push_back(character);
    }

    if (!currentLine.empty() || lines.empty())
    {
        lines.push_back(currentLine);
    }

    return lines;
}

bool shouldDisplayHouseType(const std::string &houseType)
{
    return houseType == "Weapon Shop"
        || houseType == "Armor Shop"
        || houseType == "Magic Shop"
        || houseType == "Alchemist"
        || houseType == "Stables"
        || houseType == "Boats"
        || houseType == "Temple"
        || houseType == "Training"
        || houseType == "Town Hall"
        || houseType == "Tavern"
        || houseType == "Bank"
        || houseType == "Spell Shop"
        || houseType.find("Guild") != std::string::npos;
}

std::string buildHouseParticipantTitle(const HouseEntry &houseEntry)
{
    std::string title;

    if (!houseEntry.proprietorName.empty() && houseEntry.proprietorName != "Placeholder")
    {
        title = Engine::localizeRecord(houseEntry.proprietorName, "house", houseEntry.id, "proprietor_name");
    }
    else
    {
        title = Engine::localizeRecord(houseEntry.name, "house", houseEntry.id, "name", "house");
    }

    if (!houseEntry.proprietorTitle.empty() && houseEntry.proprietorTitle != "Placeholder")
    {
        title = Engine::tr("{name}, {title}",
                           {{"name", title},
                            {"title", Engine::localizeRecord(houseEntry.proprietorTitle, "house", houseEntry.id,
                                                             "proprietor_title", "profession")}});
    }

    return title;
}

uint32_t weekDayIndexFromGameMinutes(float currentGameMinutes)
{
    if (currentGameMinutes < 0.0f)
    {
        return 0;
    }

    constexpr float MinutesPerDay = 1440.0f;
    return static_cast<uint32_t>(currentGameMinutes / MinutesPerDay) % 7u;
}

DialogueMenuId currentDialogueMenuId(const EventRuntimeState &eventRuntimeState)
{
    if (eventRuntimeState.dialogueState.menuStack.empty())
    {
        return DialogueMenuId::None;
    }

    return eventRuntimeState.dialogueState.menuStack.back();
}

DialogueMenuId currentHouseServiceMenuId(const EventRuntimeState &eventRuntimeState)
{
    const DialogueMenuId menuId = currentDialogueMenuId(eventRuntimeState);
    return menuId == DialogueMenuId::HouseServiceRoot ? DialogueMenuId::None : menuId;
}

std::vector<uint32_t> collectSelectableResidentNpcIdsImpl(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState);

std::optional<uint32_t> singleSelectableResidentNpcId(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState
)
{
    const std::vector<uint32_t> residentNpcIdsForHouse =
        collectSelectableResidentNpcIdsImpl(houseEntry, npcDialogTable, eventRuntimeState);

    std::optional<uint32_t> residentNpcId;

    for (uint32_t candidateNpcId : residentNpcIdsForHouse)
    {
        if (residentNpcId)
        {
            return std::nullopt;
        }

        residentNpcId = candidateNpcId;
    }

    return residentNpcId;
}

std::vector<uint32_t> collectSelectableResidentNpcIdsImpl(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState)
{
    std::vector<uint32_t> residentNpcIds;

    auto appendNpcId = [&](uint32_t npcId)
    {
        if (std::find(residentNpcIds.begin(), residentNpcIds.end(), npcId) != residentNpcIds.end())
        {
            return;
        }

        const NpcEntry *pResident = npcDialogTable.getNpc(npcId);

        if (pResident == nullptr || pResident->name.empty())
        {
            return;
        }

        if (eventRuntimeState.unavailableNpcIds.contains(npcId))
        {
            return;
        }

        const auto overrideIt = eventRuntimeState.npcHouseOverrides.find(npcId);

        if (overrideIt != eventRuntimeState.npcHouseOverrides.end() && overrideIt->second != houseEntry.id)
        {
            return;
        }

        residentNpcIds.push_back(npcId);
    };

    for (uint32_t npcId : houseEntry.residentNpcIds)
    {
        appendNpcId(npcId);
    }

    for (uint32_t npcId : npcDialogTable.getNpcIdsForHouse(houseEntry.id, &eventRuntimeState.npcHouseOverrides))
    {
        appendNpcId(npcId);
    }

    return residentNpcIds;
}

void appendHouseResidentActions(
    EventDialogContent &dialog,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState,
    const std::vector<uint32_t> &residentNpcIds)
{
    for (uint32_t residentNpcId : residentNpcIds)
    {
        const std::optional<NpcEntry> resident =
            runtimeNpcEntryIfExists(&npcDialogTable, eventRuntimeState, residentNpcId);

        if (!resident || resident->name.empty())
        {
            continue;
        }

        EventDialogAction action = {};
        action.kind = EventDialogActionKind::HouseResident;
        action.id = residentNpcId;
        action.participantPictureId = resident->pictureId;
        action.participantVisual = EventDialogParticipantVisual::Portrait;
        action.label = Engine::localizeRecord(resident->name, "npc", resident->id, "name");
        dialog.actions.push_back(std::move(action));
    }
}

void appendHouseExtraExitAction(EventDialogContent &dialog, const HouseEntry &houseEntry)
{
    if (!houseEntry.extraExit.has_value())
    {
        return;
    }

    EventDialogAction action = {};
    action.kind = EventDialogActionKind::HouseExtraExit;
    action.id = houseEntry.id;
    action.participantPictureId = houseEntry.extraExit->pictureId;
    action.participantVisual = EventDialogParticipantVisual::Portrait;
    action.label = Engine::localize(!houseEntry.extraExit->destinationName.empty()
        ? houseEntry.extraExit->destinationName
        : houseEntry.extraExit->label);
    dialog.actions.push_back(std::move(action));
}
}

std::vector<uint32_t> collectSelectableResidentNpcIds(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState)
{
    return collectSelectableResidentNpcIdsImpl(houseEntry, npcDialogTable, eventRuntimeState);
}

std::optional<uint32_t> houseProprietorResidentNpcId(
    const HouseEntry &houseEntry,
    const NpcDialogTable &npcDialogTable,
    const EventRuntimeState &eventRuntimeState)
{
    if (houseEntry.proprietorPictureId == 0 || resolveHouseServiceType(houseEntry) == HouseServiceType::None)
    {
        return std::nullopt;
    }

    for (uint32_t npcId : collectSelectableResidentNpcIdsImpl(houseEntry, npcDialogTable, eventRuntimeState))
    {
        const std::optional<NpcEntry> resident = runtimeNpcEntryIfExists(&npcDialogTable, eventRuntimeState, npcId);

        if (resident && resident->pictureId == houseEntry.proprietorPictureId)
        {
            return npcId;
        }
    }

    return std::nullopt;
}

namespace
{
// The line every hireling's description ends with. The table holds it only joined to each profession's own first
// line, so it is named here for the translators to have it on its own.
constexpr std::string_view HirelingCostLine = Engine::trNoop("%01 takes %17 percent of all gold you find.");

// A profession's description in the interface language. A ruleset may replace one line of the table's text (MAW's
// hireling bonuses), and the result is then no text of any table: such a text is looked up line by line.
std::string localizeProfessionText(const std::string &text)
{
    std::string whole = Engine::localizeKnown(text);

    if (whole != text || text.find('\n') == std::string::npos)
    {
        return whole;
    }

    std::string lines;
    size_t begin = 0;

    while (begin <= text.size())
    {
        const size_t end = std::min(text.find('\n', begin), text.size());
        const std::string line = text.substr(begin, end - begin);
        lines += line == HirelingCostLine ? Engine::tr(HirelingCostLine) : Engine::localizeKnown(line);

        if (end < text.size())
        {
            lines += '\n';
        }

        begin = end + 1;
    }

    return lines;
}
}

std::string formatNpcProfessionText(
    std::string text,
    const NpcEntry &npc,
    const MergedNpcProfessionEntry &profession,
    const Party *pParty,
    int effectiveReputation,
    std::optional<int> requiredReputation,
    float currentGameMinutes)
{
    const Character *pActiveMember = pParty != nullptr ? pParty->activeMember() : nullptr;
    if (pActiveMember == nullptr && pParty != nullptr)
    {
        pActiveMember = pParty->member(0);
    }

    // The table's text and the values put in its codes, in the interface language; a caller that joined texts has
    // translated them already.
    text = localizeProfessionText(text);
    const std::string memberName = pActiveMember != nullptr ? pActiveMember->displayName() : Engine::tr("traveler");
    const std::string className = pActiveMember != nullptr
        ? Engine::localize(displayClassName(pActiveMember->className), "class") : Engine::tr("traveler");
    const uint32_t hour = static_cast<uint32_t>(std::max(0.0f, currentGameMinutes) / 60.0f) % 24u;
    const std::string timeOfDay =
        hour <= 8u ? Engine::tr("morning") : (hour <= 16u ? Engine::tr("afternoon") : Engine::tr("evening"));
    // %09 ("lost %09 way") and %10 ("my %10", "%10 %02") follow the active character's sex.
    constexpr uint32_t CharacterSexFemale = 1;
    const bool memberIsFemale = pActiveMember != nullptr && pActiveMember->sexId == CharacterSexFemale;
    const std::string memberPossessive = memberIsFemale
        ? Engine::trc("possessive of the active character", "her")
        : Engine::trc("possessive of the active character", "his");
    const std::string memberAddress = memberIsFemale
        ? Engine::trc("NPC addressing the active character", "Lady")
        : Engine::trc("NPC addressing the active character", "Lord");
    // %03 ("drawing %03 sword") follows the speaker's own sex.
    const std::string npcPossessive = npc.female
        ? Engine::trc("possessive of the NPC who speaks", "her")
        : Engine::trc("possessive of the NPC who speaks", "his");
    const std::array<std::pair<std::string, std::string>, 17> replacements = {{
        {"%01", Engine::localizeRecord(npc.name, "npc", npc.id, "name")},
        {"%02", memberName},
        {"%03", npcPossessive},
        {"%04", std::to_string(profession.weeklyCost)},
        {"%05", timeOfDay},
        {"%06", className},
        {"%07", className},
        {"%08", reputationLabel(effectiveReputation)},
        {"%09", memberPossessive},
        {"%10", memberAddress},
        {"%11", reputationLabel(effectiveReputation)},
        {"%12", reputationLabel(requiredReputation.value_or(effectiveReputation))},
        {"%13", memberName},
        {"%14", Engine::localize(profession.profession, "profession")},
        {"%15", memberName},
        {"%16", memberName},
        {"%17", std::to_string(profession.weeklyCost / 100u)},
    }};

    size_t position = 0;
    while ((position = text.find('%', position)) != std::string::npos)
    {
        const std::string token = text.substr(position, 3);
        const auto replacement = std::find_if(
            replacements.begin(), replacements.end(),
            [&token](const std::pair<std::string, std::string> &entry) { return entry.first == token; });
        if (replacement != replacements.end())
        {
            text.replace(position, token.size(), replacement->second);
            position += replacement->second.size();
        }
        else
        {
            ++position;
        }
    }

    return text;
}

uint32_t npcBtbDialogueAccessVariableKey(uint32_t npcId)
{
    constexpr uint32_t NpcBtbDialogueAccessVariableBase = 0x7B000000u;
    return NpcBtbDialogueAccessVariableBase | (npcId & 0x00FFFFFFu);
}

uint32_t npcBtbDialogueAccessDay(float currentGameMinutes)
{
    if (currentGameMinutes < 0.0f)
    {
        return 0;
    }

    constexpr uint32_t MinutesPerDay = 24u * 60u;
    constexpr uint32_t DaysPerMonth = 28u;
    const uint32_t elapsedDays = static_cast<uint32_t>(currentGameMinutes) / MinutesPerDay;
    return (elapsedDays % DaysPerMonth) + 1u;
}

bool npcProfessionActionTopicHasDailyCooldown(uint32_t topicId)
{
    return topicId >= static_cast<uint32_t>(NpcFollowerActionTopicId::HealParty)
        && topicId <= static_cast<uint32_t>(NpcFollowerActionTopicId::CastHeroism);
}

uint32_t npcProfessionActionCooldownVariableKey(uint32_t npcId)
{
    constexpr uint32_t NpcProfessionActionCooldownVariableBase = 0x7C000000u;
    return NpcProfessionActionCooldownVariableBase | (npcId & 0x00FFFFFFu);
}

uint32_t npcProfessionActionCooldownDay(float currentGameMinutes)
{
    if (currentGameMinutes < 0.0f)
    {
        return 0;
    }

    constexpr uint32_t MinutesPerDay = 24u * 60u;
    constexpr float OeDailyResetMinute = 3.0f * 60.0f;
    const int32_t elapsedResetDays =
        static_cast<int32_t>(std::floor((currentGameMinutes - OeDailyResetMinute) / MinutesPerDay));
    return static_cast<uint32_t>(std::max<int32_t>(0, elapsedResetDays + 1));
}

bool npcProfessionActionUsedToday(
    const EventRuntimeState &eventRuntimeState,
    uint32_t npcId,
    float currentGameMinutes)
{
    const uint32_t currentDay = npcProfessionActionCooldownDay(currentGameMinutes);

    const auto followerIt = std::find_if(
        eventRuntimeState.hiredNpcFollowers.begin(),
        eventRuntimeState.hiredNpcFollowers.end(),
        [npcId](const EventRuntimeState::HiredNpcFollower &follower)
        {
            return follower.npcId == npcId;
        });

    if (followerIt != eventRuntimeState.hiredNpcFollowers.end()
        && followerIt->abilityUsedDay != 0
        && followerIt->abilityUsedDay == currentDay)
    {
        return true;
    }

    const std::unordered_map<uint32_t, int32_t>::const_iterator variableIt =
        eventRuntimeState.variables.find(npcProfessionActionCooldownVariableKey(npcId));
    return variableIt != eventRuntimeState.variables.end()
        && variableIt->second == static_cast<int32_t>(currentDay);
}

namespace
{
// An event's choice box (AskChoiceWithAnswerSteps): one button per answer of the pending choice, if any.
void appendEventChoiceActions(const EventRuntimeState &eventRuntimeState, std::vector<EventDialogAction> &actions)
{
    if (!eventRuntimeState.pendingInputPrompt
        || eventRuntimeState.pendingInputPrompt->kind != EventRuntimeState::PendingInputPrompt::Kind::Choice)
    {
        return;
    }

    const std::vector<std::string> &answers = eventRuntimeState.pendingInputPrompt->answers;

    for (size_t answerIndex = 0; answerIndex < answers.size(); ++answerIndex)
    {
        EventDialogAction choiceAction = {};
        choiceAction.kind = EventDialogActionKind::EventChoice;
        choiceAction.id = uint32_t(answerIndex);
        // The answer stays English in the prompt (saved, compared); its button shows the translation.
        choiceAction.label =
            Engine::localize(answers[answerIndex], Engine::mapTextContext(eventRuntimeState.mapFileName));
        actions.push_back(std::move(choiceAction));
    }
}
}

EventDialogContent buildEventDialogContent(
    EventRuntimeState &eventRuntimeState,
    size_t previousMessageCount,
    bool allowNpcFallbackContent,
    const std::optional<ScriptedEventProgram> *pGlobalEventProgram,
    const HouseTable *pHouseTable,
    const ClassSkillTable *pClassSkillTable,
    const NpcDialogTable *pNpcDialogTable,
    const TransitionTable *pTransitionTable,
    const MapStatsEntry *pCurrentMap,
    const std::vector<MapStatsEntry> *pMapEntries,
    const Party *pParty,
    const IGameplayWorldRuntime *pWorldRuntime,
    float currentGameMinutes,
    const MergedNpcProfessionTable *pNpcProfessionTable,
    const MergedNewsProfessionTopicTable *pNewsProfessionTopicTable,
    const MergedNpcBtbTable *pNpcBtbTable,
    const MergedTeacherTopicTable *pTeacherTopicTable,
    const MergedContinentSettingTable *pContinentSettingTable
)
{
    EventDialogContent dialog = {};

    if (!eventRuntimeState.pendingDialogueContext
        || eventRuntimeState.pendingDialogueContext->kind == DialogueContextKind::None)
    {
        return dialog;
    }

    EventRuntimeState npcRuntimeState = eventRuntimeState;
    if (pParty != nullptr)
    {
        pParty->applyGlobalNpcStateTo(npcRuntimeState);
    }

    if (eventRuntimeState.pendingDialogueContext->kind == DialogueContextKind::HouseService
        && pHouseTable != nullptr
        && pNpcDialogTable != nullptr)
    {
        const HouseEntry *pHouseEntry = pHouseTable->get(eventRuntimeState.pendingDialogueContext->sourceId);

        if (pHouseEntry != nullptr)
        {
            const std::vector<HouseActionOption> houseActions = buildHouseActionOptions(
                *pHouseEntry,
                pParty,
                pClassSkillTable,
                pWorldRuntime,
                currentGameMinutes,
                currentHouseServiceMenuId(eventRuntimeState)
            );
            const std::optional<uint32_t> residentNpcId = singleSelectableResidentNpcId(
                *pHouseEntry,
                *pNpcDialogTable,
                npcRuntimeState
            );

            // A proprietor who is also a resident (the same portrait) is one person: his menu is his talk with the
            // house's services first. The house opens on it when he is the only resident, and the lobby's proprietor
            // portrait (the HouseServiceRoot menu) leads to it otherwise.
            const std::optional<uint32_t> proprietorNpcId =
                houseProprietorResidentNpcId(*pHouseEntry, *pNpcDialogTable, npcRuntimeState);
            const DialogueMenuId menuId = currentDialogueMenuId(eventRuntimeState);
            const bool openProprietorTalk = proprietorNpcId
                && currentHouseServiceMenuId(eventRuntimeState) == DialogueMenuId::None
                && (menuId == DialogueMenuId::HouseServiceRoot || residentNpcId == proprietorNpcId);

            if ((residentNpcId && houseActions.empty()) || openProprietorTalk)
            {
                EventRuntimeState::PendingDialogueContext context = {};
                context.kind = DialogueContextKind::NpcTalk;
                context.sourceId = openProprietorTalk ? *proprietorNpcId : *residentNpcId;
                context.hostHouseId = pHouseEntry->id;
                eventRuntimeState.pendingDialogueContext = std::move(context);
            }
        }
    }

    const EventRuntimeState::PendingDialogueContext &context = *eventRuntimeState.pendingDialogueContext;
    dialog.isActive = true;
    dialog.isHouseDialog = context.kind == DialogueContextKind::HouseService;
    dialog.sourceId = context.sourceId;
    dialog.sourceActorIndex = context.sourceActorIndex;
    bool allowEmptyNpcTalkDialog = false;

    constexpr size_t MaxLineWidth = 58;
    std::vector<std::string> eventMessageLines;
    const EventRuntimeState::DialogueOfferState *pCurrentOffer =
        eventRuntimeState.dialogueState.currentOffer ? &*eventRuntimeState.dialogueState.currentOffer : nullptr;

    // Map-event contexts replace the message list, so the previous dialog's count no longer applies.
    const size_t firstMessageIndex = context.kind == DialogueContextKind::MapEvent ? 0u : previousMessageCount;
    if (firstMessageIndex < eventRuntimeState.messages.size())
    {
        for (
            size_t messageIndex = firstMessageIndex;
            messageIndex < eventRuntimeState.messages.size();
            ++messageIndex)
        {
            // Messages come from scripts (already in the interface language), from tables (English) and from the
            // rules; a whole table text is translated here, before it is wrapped.
            const std::vector<std::string> wrappedLines = wrapDialogText(
                Engine::localizeKnown(eventRuntimeState.messages[messageIndex],
                                      Engine::mapTextContext(eventRuntimeState.mapFileName)),
                MaxLineWidth);
            eventMessageLines.insert(eventMessageLines.end(), wrappedLines.begin(), wrappedLines.end());
        }
    }

    if (context.kind == DialogueContextKind::MapEvent)
    {
        dialog.participantPictureId = context.participantPictureId;

        if (context.titleOverride.has_value())
        {
            dialog.title = Engine::localizeKnown(*context.titleOverride);
        }

        // An event box's own heading (Kore S-4): the title over the panel, the picture in the portrait's frame.
        dialog.houseTitle = context.headingTitle;

        if (!context.headingPicture.empty())
        {
            dialog.participantVisual = EventDialogParticipantVisual::Picture;
            dialog.participantTextureName = context.headingPicture;
        }

        // An event's choice box: one button per answer. The game's own question (a co-op travel vote) is one too,
        // with its own lines in the place of the script's messages.
        if (context.ownQuestion)
        {
            eventMessageLines.clear();

            if (!context.ownQuestion->travelMapFile.empty())
            {
                dialog.participantVisual = EventDialogParticipantVisual::MapIcon;
                dialog.participantPictureId = 0;
                dialog.participantTextureName =
                    lowerMapFileName(context.ownQuestion->travelMapFile).find(".blv") != std::string::npos
                        ? defaultDungeonTransitionImageName()
                        : defaultOutdoorTransitionImageName();
            }

            for (const std::string &line : context.ownQuestion->lines)
            {
                const std::vector<std::string> wrapped = wrapDialogText(line, MaxLineWidth);
                eventMessageLines.insert(eventMessageLines.end(), wrapped.begin(), wrapped.end());
            }

            for (size_t choice = 0; choice < context.ownQuestion->choices.size(); ++choice)
            {
                EventDialogAction choiceAction = {};
                choiceAction.kind = EventDialogActionKind::EventChoice;
                choiceAction.id = uint32_t(choice);
                choiceAction.label = context.ownQuestion->choices[choice];
                dialog.actions.push_back(std::move(choiceAction));
            }
        }
        else
        {
            appendEventChoiceActions(eventRuntimeState, dialog.actions);
        }
    }
    else if (context.kind == DialogueContextKind::MapTransition)
    {
        dialog.participantVisual = EventDialogParticipantVisual::MapIcon;
        dialog.presentation = EventDialogPresentation::Transition;
        dialog.participantPictureId = 0;
        const std::optional<MapEdgeTransition> *pTransition =
            context.transitionMapMove.has_value() && !context.boundaryTravel
                ? nullptr
                : currentMapTransitionForContext(context, pCurrentMap);
        const std::string transitionMapName =
            context.transitionMapMove.has_value() && context.transitionMapMove->mapName.has_value()
                ? *context.transitionMapMove->mapName
                : ((pTransition != nullptr && pTransition->has_value())
                    ? (*pTransition)->destinationMapFileName
                    : std::string());
        const std::string currentMapName = pCurrentMap != nullptr ? pCurrentMap->fileName : std::string();
        const bool destinationIsDungeon =
            !transitionMapName.empty() && lowerMapFileName(transitionMapName).find(".blv") != std::string::npos;
        const bool currentMapIsDungeon =
            !currentMapName.empty() && lowerMapFileName(currentMapName).find(".blv") != std::string::npos;
        const bool isDungeonTransition = destinationIsDungeon || currentMapIsDungeon;
        dialog.participantTextureName =
            context.transitionImageId != 0
                ? transitionImageName(context.transitionImageId)
                : (isDungeonTransition
                    ? defaultDungeonTransitionImageName()
                    : defaultOutdoorTransitionImageName());
        const MapStatsEntry *pDestinationMap =
            !transitionMapName.empty()
                ? findMapEntryByFileName(pMapEntries, transitionMapName)
                : nullptr;
        const bool leavingCurrentDungeon = currentMapIsDungeon && !destinationIsDungeon;
        const TransitionEntry *pTransitionText =
            pTransitionTable != nullptr && context.transitionTextId != 0
                ? pTransitionTable->get(context.transitionTextId)
                : nullptr;

        // The map whose row named the title: its name translates as a map's (a mod's map:<stem>.name too).
        const MapStatsEntry *pTitleMap = nullptr;

        if (leavingCurrentDungeon && pCurrentMap != nullptr && !pCurrentMap->name.empty())
        {
            dialog.title = pCurrentMap->name;
            pTitleMap = pCurrentMap;
        }
        else if (pDestinationMap != nullptr)
        {
            dialog.title = pDestinationMap->name;
            pTitleMap = pDestinationMap;
        }
        else if (context.titleOverride.has_value())
        {
            dialog.title = *context.titleOverride;
        }
        else if (pTransitionText != nullptr && !pTransitionText->title.empty())
        {
            dialog.title = pTransitionText->title;
        }
        else
        {
            dialog.title = !transitionMapName.empty() ? transitionMapName : "Travel";
        }

        const MapStatsEntry *pDungeonHouseMap = destinationIsDungeon ? pCurrentMap : nullptr;
        if (!leavingCurrentDungeon)
        {
            dialog.videoName = transitionVideoNameForDungeonHouseId(pHouseTable, context.transitionTextId);
            if (dialog.videoName.empty())
            {
                dialog.videoName = pDungeonHouseMap != nullptr
                    ? transitionVideoNameForDungeonHouse(pHouseTable, pDungeonHouseMap, dialog.title)
                    : std::string();
            }
            if (dialog.videoName.empty() && pTransitionText != nullptr && !pTransitionText->title.empty())
            {
                dialog.videoName = transitionVideoNameForTransitionTitle(pTransitionText->title);
            }
            if (dialog.videoName.empty() && !dialog.title.empty())
            {
                dialog.videoName = transitionVideoNameForTransitionTitle(dialog.title);
            }
            if (dialog.videoName.empty())
            {
                dialog.videoName = transitionVideoNameForMap(transitionMapName);
            }
        }
        dialog.videoDirectory = !dialog.videoName.empty() ? TransitionVideoDirectory : std::string();
        // The English title found the video; from here on it is shown, in the interface language.
        dialog.title = dialog.title == "Travel" ? Engine::tr("Travel")
            : pTitleMap != nullptr                ? Engine::localizeMapName(dialog.title, pTitleMap->fileName)
                                                  : Engine::localize(dialog.title);

        // MM9's region exits walk like MM6-MM8's map edges: guides shorten the road and the party leaves the region.
        const bool mm9RegionWalkTransition = context.transitionMapMove.has_value() && !context.boundaryTravel
            && mm9RegionWalk(context.transitionTravelDays, pMapEntries, currentMapName, transitionMapName);
        const int edgeTravelDays = pTransition != nullptr && pTransition->has_value()
            ? (*pTransition)->travelDays
            : 0;
        // Another player's trip that waits for this player's answer: what it will cost everyone.
        const std::optional<TravelCost> proposedCost =
            context.transitionMapMove ? context.transitionMapMove->unpaidCost : std::nullopt;

        if (proposedCost)
        {
            const int days = proposedCost->waitDays + proposedCost->travelDays;

            if (proposedCost->fareGold > 0)
            {
                dialog.lines.push_back(Engine::trn(
                    "Another player wants to travel to {place}: {days} day, and {gold} gold from each player.",
                    "Another player wants to travel to {place}: {days} days, and {gold} gold from each player.",
                    uint64_t(std::max(days, 0)),
                    {{"days", days}, {"gold", proposedCost->fareGold}, {"place", dialog.title}}));
            }
            else
            {
                dialog.lines.push_back(Engine::trn(
                    "Another player wants to travel to {place}: {days} day, and {food} food from each player.",
                    "Another player wants to travel to {place}: {days} days, and {food} food from each player.",
                    uint64_t(std::max(days, 0)),
                    {{"days", days}, {"food", proposedCost->travelFood}, {"place", dialog.title}}));
            }
        }
        else if (edgeTravelDays > 0 || context.transitionTravelDays > 0)
        {
            const int baseDays = edgeTravelDays > 0 ? edgeTravelDays : context.transitionTravelDays;
            const int travelDays = edgeTravelDays > 0 || mm9RegionWalkTransition
                ? hiredNpcWalkingTravelDays(baseDays, eventRuntimeState)
                : baseDays;
            dialog.lines.push_back(Engine::trn("It will take {days} day to travel to {place}.",
                                               "It will take {days} days to travel to {place}.",
                                               uint64_t(std::max(travelDays, 0)),
                                               {{"days", travelDays}, {"place", dialog.title}}));
        }

        // MMerge gives some MM6-MM8 destinations their entrance text by map; the house still picks title and video.
        const TransitionEntry *pDestinationText =
            pTransitionTable != nullptr && !leavingCurrentDungeon && !transitionMapName.empty()
                ? pTransitionTable->getForDestinationMap(transitionMapName)
                : nullptr;
        const TransitionEntry *pDescriptionText = pDestinationText != nullptr ? pDestinationText : pTransitionText;

        if (pDescriptionText != nullptr && !pDescriptionText->description.empty())
        {
            dialog.lines.push_back(Engine::localizeRecord(
                pDescriptionText->description, "transition", pDescriptionText->id, "text"));
        }
        else if (leavingCurrentDungeon)
        {
            dialog.lines.push_back(Engine::tr("Do you wish to leave {place}?", {{"place", dialog.title}}));
        }
        else if (context.transitionMapMove.has_value() && !context.boundaryTravel
            && !(mm9RegionWalkTransition && pCurrentMap != nullptr && !pCurrentMap->name.empty()))
        {
            dialog.lines.push_back(Engine::tr("Do you wish to enter {place}?", {{"place", dialog.title}}));
        }
        else if (pCurrentMap != nullptr && !pCurrentMap->name.empty())
        {
            dialog.lines.push_back(
                Engine::tr("Do you wish to leave {place}?",
                           {{"place", Engine::localizeMapName(pCurrentMap->name, pCurrentMap->fileName)}}));
        }
        else
        {
            dialog.lines.push_back(Engine::tr("Do you wish to leave this area?"));
        }

        EventDialogAction confirmAction = {};
        confirmAction.kind = EventDialogActionKind::MapTransitionConfirm;
        confirmAction.label = Engine::tr("OK");
        dialog.actions.push_back(std::move(confirmAction));

        EventDialogAction cancelAction = {};
        cancelAction.kind = EventDialogActionKind::MapTransitionCancel;
        cancelAction.label = Engine::tr("Close");
        dialog.actions.push_back(std::move(cancelAction));

        // The rules may offer to reset a completed dungeon on the way in (MAW), or say why this one cannot be: a line
        // under the question, no popup and no Reset action. Reset comes last: the reset popup's Cancel takes it out
        // of the list of the game it is pressed in (dismissTransitionResetPopup), and a co-op guest names its choice
        // to the host by position (PlayerCommands).
        const bool enteringByDoor = !leavingCurrentDungeon && !transitionMapName.empty()
            && context.transitionMapMove.has_value() && !context.boundaryTravel;

        if (const std::optional<std::string> resetOffer = enteringByDoor
                ? gameRulesFor(pParty).monsters.mapResetOffer(transitionMapName)
                : std::nullopt)
        {
            dialog.resetPrompt = *resetOffer;
            EventDialogAction resetAction = {};
            resetAction.kind = EventDialogActionKind::MapTransitionReset;
            resetAction.label = Engine::tr("Reset");
            dialog.actions.push_back(std::move(resetAction));
        }
        else if (const std::optional<std::string> resetRefusal = enteringByDoor
                     ? gameRulesFor(pParty).monsters.mapResetRefusal(transitionMapName)
                     : std::nullopt)
        {
            dialog.lines.push_back(*resetRefusal);
        }
    }
    else if (context.kind == DialogueContextKind::HouseService)
    {
        const HouseEntry *pHouseEntry = pHouseTable != nullptr ? pHouseTable->get(dialog.sourceId) : nullptr;
        dialog.houseTitle = pHouseEntry != nullptr
            ? Engine::localizeRecord(pHouseEntry->name, "house", pHouseEntry->id, "name", "house")
            : ("House #" + std::to_string(dialog.sourceId));
        dialog.title = dialog.houseTitle;
        dialog.participantPictureId = pHouseEntry != nullptr ? pHouseEntry->proprietorPictureId : 0;
        if (dialog.participantPictureId == 0 && pHouseEntry != nullptr && pHouseEntry->extraExit.has_value())
        {
            dialog.participantPictureId = pHouseEntry->extraExit->pictureId;
        }
        bool hasResidentActions = false;

        if (pHouseEntry != nullptr)
        {
            dialog.scenePolicy = pHouseEntry->dialogueScenePolicy;
            const HouseServiceType serviceType = resolveHouseServiceType(*pHouseEntry);
            const DialogueMenuId menuId = currentDialogueMenuId(eventRuntimeState);
            const DialogueMenuId houseServiceMenuId = currentHouseServiceMenuId(eventRuntimeState);
            const std::vector<uint32_t> residentNpcIds = pNpcDialogTable != nullptr
                ? collectSelectableResidentNpcIds(*pHouseEntry, *pNpcDialogTable, npcRuntimeState)
                : std::vector<uint32_t>{};
            const bool useResidentOnlyLobby =
                shouldUseResidentOnlyHouseLobby(
                    *pHouseEntry,
                    serviceType,
                    residentNpcIds,
                    pNpcDialogTable,
                    npcRuntimeState);
            const bool useResidentExtraExitLobby =
                serviceType == HouseServiceType::None
                && pHouseEntry->type == "House"
                && !residentNpcIds.empty()
                && menuId == DialogueMenuId::None
                && houseExtraExitIsAvailable(*pHouseEntry, pParty);
            const bool showOccupantSelection =
                serviceType != HouseServiceType::None
                && !residentNpcIds.empty()
                && menuId == DialogueMenuId::None
                && !useResidentOnlyLobby;

            if (useResidentExtraExitLobby)
            {
                if (pNpcDialogTable != nullptr)
                {
                    appendHouseResidentActions(dialog, *pNpcDialogTable, eventRuntimeState, residentNpcIds);
                }

                appendHouseExtraExitAction(dialog, *pHouseEntry);
                return dialog;
            }

            if (useResidentOnlyLobby && menuId == DialogueMenuId::None)
            {
                if (pNpcDialogTable != nullptr)
                {
                    appendHouseResidentActions(dialog, *pNpcDialogTable, eventRuntimeState, residentNpcIds);
                }

                if (houseExtraExitIsAvailable(*pHouseEntry, pParty)
                    && residentNpcIds.size() < pHouseEntry->residentNpcIds.size())
                {
                    appendHouseExtraExitAction(dialog, *pHouseEntry);
                }

                return dialog;
            }

            if (showOccupantSelection)
            {
                EventDialogAction proprietorAction = {};
                proprietorAction.kind = EventDialogActionKind::HouseProprietor;
                proprietorAction.id = pHouseEntry->id;
                proprietorAction.participantPictureId = dialog.participantPictureId;
                proprietorAction.participantVisual = EventDialogParticipantVisual::Portrait;
                proprietorAction.label = buildHouseParticipantTitle(*pHouseEntry);
                dialog.actions.push_back(std::move(proprietorAction));

                if (pNpcDialogTable != nullptr)
                {
                    const std::optional<uint32_t> proprietorNpcId =
                        houseProprietorResidentNpcId(*pHouseEntry, *pNpcDialogTable, npcRuntimeState);
                    std::vector<uint32_t> otherResidentNpcIds = residentNpcIds;
                    std::erase_if(otherResidentNpcIds, [&](uint32_t npcId) { return npcId == proprietorNpcId; });
                    appendHouseResidentActions(dialog, *pNpcDialogTable, eventRuntimeState, otherResidentNpcIds);
                }

                return dialog;
            }

            const std::vector<HouseActionOption> houseActions = buildHouseActionOptions(
                *pHouseEntry,
                pParty,
                pClassSkillTable,
                pWorldRuntime,
                currentGameMinutes,
                houseServiceMenuId
            );

            for (const HouseActionOption &houseAction : houseActions)
            {
                EventDialogAction action = {};
                action.kind = EventDialogActionKind::HouseService;
                action.id = static_cast<uint32_t>(houseAction.id);
                action.label = houseAction.label;
                action.argument = houseAction.argument;
                action.enabled = houseAction.enabled;
                action.disabledReason = houseAction.disabledReason;
                dialog.actions.push_back(std::move(action));
            }

            if (pParty != nullptr && pParty->fineGold() > 0 && pHouseEntry->type == "Throne")
            {
                EventDialogAction action = {};
                action.kind = EventDialogActionKind::HouseService;
                action.id = static_cast<uint32_t>(HouseActionId::ThroneServeSentence);
                action.label = Engine::tr("Serve Sentence");
                dialog.actions.push_back(std::move(action));
            }

            if (serviceType == HouseServiceType::None
                && menuId == DialogueMenuId::None
                && pNpcDialogTable != nullptr)
            {
                appendHouseResidentActions(dialog, *pNpcDialogTable, eventRuntimeState, residentNpcIds);
                hasResidentActions = !residentNpcIds.empty();
            }

            if (!hasResidentActions && serviceType != HouseServiceType::None)
            {
                dialog.title = buildHouseParticipantTitle(*pHouseEntry);
            }
        }
    }
    else
    {
        dialog.title = "NPC #" + std::to_string(dialog.sourceId);

        const uint32_t overriddenGreetingId =
            npcRuntimeState.npcGreetingOverrides.contains(dialog.sourceId)
                ? npcRuntimeState.npcGreetingOverrides.at(dialog.sourceId)
                : 0;
        const NpcGreetingEntry *pGreeting = pNpcDialogTable != nullptr
            ? (overriddenGreetingId != 0
                ? pNpcDialogTable->getGreeting(overriddenGreetingId)
                : pNpcDialogTable->getGreetingForNpc(dialog.sourceId))
            : nullptr;
        const std::optional<NpcEntry> npcEntry =
            runtimeNpcEntryIfExists(pNpcDialogTable, npcRuntimeState, dialog.sourceId);
        const NpcEntry *pNpc = npcEntry ? &*npcEntry : nullptr;
        const MergedNpcProfessionEntry *pProfession =
            pNpc != nullptr && pNpc->professionId != 0 && pNpcProfessionTable != nullptr
                ? pNpcProfessionTable->get(pNpc->professionId)
                : nullptr;
        const bool npcIsHired = pNpc != nullptr && hasHiredNpcFollower(npcRuntimeState, pNpc->id);
        const bool hasPendingRosterJoinInvite =
            pCurrentOffer != nullptr
            && pCurrentOffer->kind == DialogueOfferKind::RosterJoin
            && pCurrentOffer->npcId == dialog.sourceId;
        const bool hasPendingMasteryTeacherOffer =
            pCurrentOffer != nullptr
            && pCurrentOffer->kind == DialogueOfferKind::MasteryTeacher
            && pCurrentOffer->npcId == dialog.sourceId;
        const bool hasPendingGuildMembershipOffer =
            pCurrentOffer != nullptr
            && pCurrentOffer->kind == DialogueOfferKind::GuildMembership
            && pCurrentOffer->npcId == dialog.sourceId;
        const bool hasPendingNpcHireOffer =
            pCurrentOffer != nullptr
            && pCurrentOffer->kind == DialogueOfferKind::NpcHire
            && pCurrentOffer->npcId == dialog.sourceId;
        const bool hasPendingArenaOffer =
            pCurrentOffer != nullptr
            && pCurrentOffer->kind == DialogueOfferKind::Arena
            && pCurrentOffer->npcId == dialog.sourceId;
        const bool hasEventMessageLines = !eventMessageLines.empty();
        allowEmptyNpcTalkDialog =
            context.kind == DialogueContextKind::NpcTalk
            && allowNpcFallbackContent
            && (pNpc != nullptr || pGreeting != nullptr);

        if (context.kind == DialogueContextKind::NpcNews && dialog.sourceId == 0)
        {
            dialog.title = Engine::tr("News");
        }
        else if (pNpc != nullptr && !pNpc->name.empty())
        {
            dialog.title = npcNameAndTitle(*pNpc, pNpcProfessionTable);
        }
        else if (pGreeting != nullptr && !pGreeting->owner.empty())
        {
            dialog.title = Engine::localize(pGreeting->owner);
        }

        if (context.kind == DialogueContextKind::NpcNews && context.participantPictureId != 0)
        {
            dialog.participantPictureId = context.participantPictureId;
        }
        else
        {
            dialog.participantPictureId = pNpc != nullptr ? pNpc->pictureId : 0;

            if (dialog.participantPictureId == 0 && context.participantPictureId != 0)
            {
                dialog.participantPictureId = context.participantPictureId;
            }
        }

        // The house's proprietor talking in his own house (houseProprietorResidentNpcId): his menu starts with the
        // house's services, under the house's name and title for him.
        const HouseEntry *pProprietorHouse = nullptr;

        if (context.kind == DialogueContextKind::NpcTalk
            && context.hostHouseId != 0
            && pHouseTable != nullptr
            && pNpcDialogTable != nullptr)
        {
            const HouseEntry *pHostHouse = pHouseTable->get(context.hostHouseId);

            if (pHostHouse != nullptr
                && houseProprietorResidentNpcId(*pHostHouse, *pNpcDialogTable, npcRuntimeState) == dialog.sourceId)
            {
                pProprietorHouse = pHostHouse;
                dialog.title = buildHouseParticipantTitle(*pHostHouse);
            }
        }

        // The talking actor's name, which a ruleset may have composed ("Unstoppable Dragonslayer", MAW).
        if (context.titleOverride && !context.titleOverride->empty())
        {
            dialog.title = localizedActorName(*context.titleOverride);
        }

        if (context.kind == DialogueContextKind::NpcTalk
            && allowNpcFallbackContent
            && !hasPendingRosterJoinInvite
            && !hasPendingMasteryTeacherOffer
            && !hasPendingGuildMembershipOffer
            && !hasPendingNpcHireOffer
            && !hasPendingArenaOffer
            && !hasEventMessageLines)
        {
            const uint32_t greetingDisplayCount = npcRuntimeState.npcGreetingDisplayCounts[dialog.sourceId];
            if (pGreeting != nullptr)
            {
                const bool first = greetingDisplayCount == 0 || pGreeting->greetingSecondary.empty();
                const std::string &greetingText = first ? pGreeting->greetingPrimary : pGreeting->greetingSecondary;

                if (!greetingText.empty())
                {
                    dialog.lines = wrapDialogText(Engine::localizeRecord(greetingText, "npc_greeting",
                        pGreeting->id, first ? "first" : "again"), MaxLineWidth);
                    eventRuntimeState.npcGreetingDisplayCounts[dialog.sourceId] = greetingDisplayCount + 1;
                }
            }
            else if (pNpc != nullptr && pProfession != nullptr && pNpcBtbTable != nullptr
                && isRuntimeRandomNpc(npcRuntimeState, pNpc->id))
            {
                const MergedNpcBtbEntry *pPersonality = pNpcBtbTable->get(pProfession->personality);
                if (pPersonality != nullptr)
                {
                    auto &cachedGreeting = eventRuntimeState.dialogueState.generatedNpcGreeting;
                    if (!cachedGreeting || cachedGreeting->npcId != pNpc->id)
                    {
                        std::string greeting = generatedNpcGreetingText(
                            npcRuntimeState, *pNpc, *pNpcDialogTable, *pProfession, *pPersonality,
                            pCurrentMap, pParty, pWorldRuntime, pContinentSettingTable,
                            currentGameMinutes, npcIsHired, greetingDisplayCount != 0);
                        if (!greeting.empty())
                        {
                            eventRuntimeState.npcGreetingDisplayCounts[pNpc->id] = greetingDisplayCount + 1;
                        }
                        cachedGreeting = EventRuntimeState::DialogueRuntimeState::GeneratedNpcGreeting{
                            pNpc->id, std::move(greeting)};
                    }
                    dialog.lines = wrapDialogText(cachedGreeting->text, MaxLineWidth);
                }
            }
        }

        if (context.kind == DialogueContextKind::NpcTalk
            && allowNpcFallbackContent
            && pNpcDialogTable != nullptr)
        {
            const std::optional<ScriptedEventProgram> emptyGlobalProgram = std::nullopt;
            const std::optional<ScriptedEventProgram> &globalProgram =
                pGlobalEventProgram != nullptr ? *pGlobalEventProgram : emptyGlobalProgram;
            const std::unordered_map<uint32_t, std::unordered_map<uint32_t, uint32_t>>::const_iterator overrideIt =
                npcRuntimeState.npcTopicOverrides.find(dialog.sourceId);
            const std::unordered_map<uint32_t, uint32_t> *pTopicOverrides =
                overrideIt != npcRuntimeState.npcTopicOverrides.end() ? &overrideIt->second : nullptr;
            const std::vector<NpcDialogTable::ResolvedTopic> topics =
                pNpcDialogTable->getTopicsForNpc(dialog.sourceId, pTopicOverrides);
            const EventRuntime eventRuntime = {};

            if (hasPendingArenaOffer)
            {
                for (uint32_t difficulty = 1; difficulty <= 4; ++difficulty)
                {
                    EventDialogAction action = {};
                    action.kind = EventDialogActionKind::ArenaChallenge;
                    action.id = difficulty;
                    action.label = Engine::tr(arenaDifficultyName(ArenaDifficulty(difficulty)));
                    dialog.actions.push_back(std::move(action));
                }
            }
            else if (hasPendingRosterJoinInvite)
            {
                EventDialogAction acceptAction = {};
                acceptAction.kind = EventDialogActionKind::RosterJoinAccept;
                acceptAction.label = Engine::tr("Yes");
                dialog.actions.push_back(std::move(acceptAction));

                EventDialogAction declineAction = {};
                declineAction.kind = EventDialogActionKind::RosterJoinDecline;
                declineAction.label = Engine::tr("No");
                dialog.actions.push_back(std::move(declineAction));
            }
            else if (hasPendingMasteryTeacherOffer && pClassSkillTable != nullptr && pParty != nullptr)
            {
                const std::optional<MasteryTeacherEvaluation> evaluation = evaluateMasteryTeacherTopic(
                    pCurrentOffer->topicId,
                    *pParty,
                    *pClassSkillTable,
                    *pNpcDialogTable,
                    pTeacherTopicTable
                );

                if (evaluation && !evaluation->displayText.empty())
                {
                    EventDialogAction learnAction = {};
                    learnAction.kind = EventDialogActionKind::MasteryTeacherLearn;
                    learnAction.id = pCurrentOffer->topicId;
                    learnAction.label = evaluation->displayText;
                    dialog.actions.push_back(std::move(learnAction));
                }
            }
            else if (hasPendingGuildMembershipOffer)
            {
                const std::optional<NpcDialogTable::GuildMembershipOffer> offer =
                    pNpcDialogTable->getGuildMembershipOfferForTopic(pCurrentOffer->topicId);

                if (offer)
                {
                    EventDialogAction joinAction = {};
                    joinAction.kind = EventDialogActionKind::GuildMembershipJoin;
                    joinAction.id = offer->topicId;

                    const std::optional<std::string> joinText = pNpcDialogTable->getText(offer->joinTextId);
                    joinAction.label = joinText && !joinText->empty()
                        ? Engine::localize(*joinText)
                        : Engine::tr("Join guild for {cost} gold", {{"cost", offer->cost}});
                    dialog.actions.push_back(std::move(joinAction));
                }
            }
            else if (hasPendingNpcHireOffer)
            {
                EventDialogAction acceptAction = {};
                acceptAction.kind = EventDialogActionKind::NpcHireAccept;
                acceptAction.label = Engine::tr("Yes");
                dialog.actions.push_back(std::move(acceptAction));

                EventDialogAction declineAction = {};
                declineAction.kind = EventDialogActionKind::NpcHireDecline;
                declineAction.label = Engine::tr("No");
                dialog.actions.push_back(std::move(declineAction));
            }
            else
            {
                if (pProprietorHouse != nullptr)
                {
                    for (const HouseActionOption &houseAction : buildHouseActionOptions(
                             *pProprietorHouse, pParty, pClassSkillTable, pWorldRuntime, currentGameMinutes,
                             DialogueMenuId::None))
                    {
                        EventDialogAction action = {};
                        action.kind = EventDialogActionKind::HouseService;
                        action.id = static_cast<uint32_t>(houseAction.id);
                        action.label = houseAction.label;
                        action.argument = houseAction.argument;
                        action.enabled = houseAction.enabled;
                        action.disabledReason = houseAction.disabledReason;
                        dialog.actions.push_back(std::move(action));
                    }
                }

                const bool isGeneratedMercenary =
                    npcRuntimeState.generatedMercenaryRecruitsByNpcId.contains(dialog.sourceId)
                    && !npcRuntimeState.unavailableNpcIds.contains(dialog.sourceId);

                if (isGeneratedMercenary)
                {
                    EventDialogAction joinAction = {};
                    joinAction.kind = EventDialogActionKind::GeneratedMercenaryJoinOffer;
                    joinAction.id = dialog.sourceId;
                    joinAction.label = Engine::tr("Join");
                    dialog.actions.push_back(std::move(joinAction));
                }

                const bool allowProfessionBasedHire =
                    pNpc != nullptr && (context.hostHouseId == 0 || pNpc->topicIds.empty());
                const bool suppressProfessionTopicForHireableNpc =
                    pNpc != nullptr
                    && pProfession != nullptr
                    && npcCanOfferProfessionHire(*pNpc, *pProfession, allowProfessionBasedHire)
                    && !npcIsHired;

                for (const NpcDialogTable::ResolvedTopic &topic : topics)
                {
                    if (topic.topic.empty())
                    {
                        continue;
                    }

                    if (suppressProfessionTopicForHireableNpc
                        && (topic.id == pProfession->actionTopicId
                            || topic.id == pProfession->globalTextId))
                    {
                        continue;
                    }

                    const ISceneEventContext *pSceneEventContext =
                        dynamic_cast<const ISceneEventContext *>(pWorldRuntime);

                    std::string scriptTitle;

                    if (!eventRuntime.canShowTopic(
                            globalProgram,
                            static_cast<uint16_t>(topic.id),
                            npcRuntimeState,
                            pParty,
                            pSceneEventContext,
                            &scriptTitle))
                    {
                        continue;
                    }

                    EventDialogAction action = {};
                    const bool isTeacherTopic = isMasteryTeacherTopic(topic.id, pTeacherTopicTable);

                    action.kind = EventDialogActionKind::NpcTopic;
                    action.secondaryId = topic.id;
                    action.textOnly = !isTeacherTopic && topic.specialKind == NpcTopicEntry::SpecialKind::TextOnly;

                    if (topic.specialKind == NpcTopicEntry::SpecialKind::RosterJoinOffer)
                    {
                        action.kind = EventDialogActionKind::RosterJoinOffer;
                    }
                    else if (isTeacherTopic)
                    {
                        action.kind = EventDialogActionKind::MasteryTeacherOffer;
                    }
                    else if (topic.specialKind == NpcTopicEntry::SpecialKind::GuildMembershipOffer)
                    {
                        action.kind = EventDialogActionKind::GuildMembershipOffer;
                    }

                    action.id = topic.id;
                    action.label = !scriptTitle.empty()
                        ? std::move(scriptTitle)
                        : Engine::localizeRecord(topic.topic, "npc_topic", topic.id, "title");
                    dialog.actions.push_back(std::move(action));
                }

                const bool canUseProfessionFallback =
                    dialog.actions.empty()
                    || npcIsHired
                    || (pNpc != nullptr
                        && pProfession != nullptr
                        && !npcIsHired
                        && npcCanOfferProfessionHire(*pNpc, *pProfession, allowProfessionBasedHire));
                bool suppressProfessionNews = false;

                if (canUseProfessionFallback && pNpc != nullptr && pProfession != nullptr)
                {
                    const bool npcCanJoin =
                        npcCanOfferProfessionHire(*pNpc, *pProfession, allowProfessionBasedHire);
                    // No hiring on a continent without followers, nor in a world without them (MM9).
                    const bool canUseNpcFollowers =
                        continentAllowsNpcFollowers(pCurrentMap, pContinentSettingTable)
                        && (pParty == nullptr || pParty->npcFollowersActive());
                    const MergedNpcBtbEntry *pBtbEntry =
                        pNpcBtbTable != nullptr ? pNpcBtbTable->get(pProfession->personality) : nullptr;
                    const bool showBtbGate =
                        canUseNpcFollowers
                        && randomNpcNeedsBtbGate(
                            npcRuntimeState,
                            pCurrentMap,
                            pWorldRuntime,
                            pContinentSettingTable,
                            pNpc->id,
                            npcIsHired,
                            pBtbEntry,
                            currentGameMinutes);

                    if (showBtbGate)
                    {
                        appendNpcBtbAction(
                            dialog,
                            *pNpcDialogTable,
                            NpcBegTopicId,
                            pBtbEntry->begSuccessTextId,
                            pBtbEntry->begFailTextId,
                            pBtbEntry->acceptBeg);
                        appendNpcBtbAction(
                            dialog,
                            *pNpcDialogTable,
                            NpcThreatTopicId,
                            pBtbEntry->threatSuccessTextId,
                            pBtbEntry->threatFailTextId,
                            pBtbEntry->acceptThreat);
                        appendNpcBtbAction(
                            dialog,
                            *pNpcDialogTable,
                            NpcBribeTopicId,
                            pBtbEntry->bribeSuccessTextId,
                            pBtbEntry->bribeFailTextId,
                            pBtbEntry->acceptBribe,
                            pProfession->weeklyCost != 0 ? pProfession->weeklyCost : 50u);
                        suppressProfessionNews = true;
                    }
                    else if (!npcIsHired && npcCanJoin && canUseNpcFollowers)
                    {
                        EventDialogAction action = {};
                        action.kind = EventDialogActionKind::NpcHireOffer;
                        action.id = pNpc->professionId;
                        const std::optional<FollowerHireRefusal> hireRefusal =
                            gameRulesFor(pParty).classes.followerHireRefusal(context.hostHouseId);
                        action.label = hireRefusal ? Engine::localize(hireRefusal->topic) : Engine::tr("Join");
                        action.enabled = npcRuntimeState.hiredNpcFollowers.size() < MaxNpcFollowerCount;
                        action.disabledReason =
                            action.enabled ? std::string() : Engine::tr("You already have enough followers.");
                        dialog.actions.push_back(std::move(action));

                        if (pProfession->descriptionTextId != 0)
                        {
                            EventDialogAction infoAction = {};
                            infoAction.kind = EventDialogActionKind::NpcProfessionDescription;
                            infoAction.id = pNpc->professionId;
                            infoAction.secondaryId = pProfession->descriptionTextId;
                            infoAction.label = Engine::tr("More Info");
                            dialog.actions.push_back(std::move(infoAction));
                        }
                    }
                    else
                    {
                        if (pProfession->actionTopicId != 0)
                        {
                            const bool actionOnCooldown = npcProfessionActionTopicHasDailyCooldown(
                                pProfession->actionTopicId)
                                && npcProfessionActionUsedToday(npcRuntimeState, pNpc->id, currentGameMinutes);

                            const std::optional<NpcDialogTable::ResolvedTopic> professionTopic =
                                pNpcDialogTable->getTopicById(pProfession->actionTopicId);

                            if (!actionOnCooldown)
                            {
                                EventDialogAction action = {};
                                action.kind = EventDialogActionKind::NpcProfessionAction;
                                action.id = pProfession->actionTopicId;
                                action.label = professionTopic && !professionTopic->topic.empty()
                                    ? Engine::localize(professionTopic->topic)
                                    : (!pProfession->profession.empty()
                                           ? Engine::localize(pProfession->profession, "profession")
                                           : Engine::tr("Profession"));
                                dialog.actions.push_back(std::move(action));
                            }
                        }

                        // Descriptions read as a hiring pitch with a gold share, so like MMerge only offer them to
                        // followers; non-joining NPCs keep just their news topics.
                        if (npcIsHired && pProfession->descriptionTextId != 0)
                        {
                            EventDialogAction action = {};
                            action.kind = EventDialogActionKind::NpcProfessionDescription;
                            action.id = pNpc->professionId;
                            action.secondaryId = pProfession->descriptionTextId;
                            action.label = Engine::tr("More Info");
                            dialog.actions.push_back(std::move(action));
                        }

                        if (npcIsHired)
                        {
                            EventDialogAction action = {};
                            action.kind = EventDialogActionKind::NpcDismiss;
                            action.id = pNpc->professionId;
                            action.label = Engine::tr("Dismiss");
                            dialog.actions.push_back(std::move(action));
                        }
                    }
                }

                if (canUseProfessionFallback
                    && !suppressProfessionNews
                    && !npcIsHired
                    && pNpc != nullptr
                    && pProfession != nullptr
                    && pNewsProfessionTopicTable != nullptr
                    && continentAllowsProfessionNews(pCurrentMap, pContinentSettingTable))
                {
                    const MergedNewsProfessionDayTopic *pProfessionTopic =
                        pNewsProfessionTopicTable->get(
                            pNpc->professionId,
                            weekDayIndexFromGameMinutes(currentGameMinutes));

                    if (pProfessionTopic != nullptr && pProfessionTopic->newsTextId != 0)
                    {
                        const std::optional<std::string> newsTopic =
                            pNpcDialogTable->getNewsTopic(pProfessionTopic->topicTextId);

                        EventDialogAction action = {};
                        action.kind = EventDialogActionKind::NpcProfessionNews;
                        action.id = pNpc->professionId;
                        action.secondaryId = pProfessionTopic->newsTextId;
                        action.label = newsTopic && !newsTopic->empty()
                            ? Engine::localize(*newsTopic)
                            : (!pProfession->profession.empty()
                                   ? Engine::localize(pProfession->profession, "profession")
                                   : Engine::tr("Profession"));
                        dialog.actions.push_back(std::move(action));
                    }
                }
            }
        }

        if (context.kind == DialogueContextKind::NpcNews
            && eventMessageLines.empty()
            && pNpcDialogTable != nullptr
            && context.newsId != 0)
        {
            const std::optional<std::string> newsText = pNpcDialogTable->getNewsDialogText(context.newsId);

            if (newsText && !newsText->empty())
            {
                const std::vector<std::string> wrappedNews =
                    wrapDialogText(Engine::localize(*newsText), MaxLineWidth);
                dialog.lines.insert(dialog.lines.end(), wrappedNews.begin(), wrappedNews.end());
            }
        }
    }

    if (context.kind == DialogueContextKind::NpcTalk
        && pCurrentOffer != nullptr
        && pCurrentOffer->kind == DialogueOfferKind::MasteryTeacher
        && pCurrentOffer->npcId == dialog.sourceId
        && eventMessageLines.empty()
        && pNpcDialogTable != nullptr)
    {
        const std::optional<MasteryTeacherTopicDefinition> teacherTopic =
            resolveMasteryTeacherTopic(pCurrentOffer->topicId, pTeacherTopicTable);

        if (teacherTopic && teacherTopic->textId != 0)
        {
            std::optional<std::string> text = pNpcDialogTable->getText(teacherTopic->textId);

            if (text && !text->empty())
            {
                text = Engine::localize(*text);
            }

            // The rules' requirement and price for the active member replace the speech's numbers (MAW), in the
            // translated text.
            if (text && !text->empty() && pParty != nullptr && pClassSkillTable != nullptr)
            {
                if (const std::optional<MasteryTeacherEvaluation> evaluation = evaluateMasteryTeacherTopic(
                        pCurrentOffer->topicId, *pParty, *pClassSkillTable, *pNpcDialogTable, pTeacherTopicTable))
                {
                    const SkillRules &skillRules = pParty->rules().skills;
                    text = skillRules.teacherSpeech(*text, canonicalSkillName(teacherTopic->skillName),
                        teacherTopic->targetMastery,
                        skillRules.masteryRequiredLevel(teacherTopic->skillName, teacherTopic->targetMastery),
                        evaluation->cost);
                }
            }

            if (text && !text->empty())
            {
                eventMessageLines = wrapDialogText(*text, MaxLineWidth);
            }
        }
    }

    if (context.kind == DialogueContextKind::NpcTalk
        && pCurrentOffer != nullptr
        && pCurrentOffer->kind == DialogueOfferKind::RosterJoin
        && pCurrentOffer->npcId == dialog.sourceId
        && eventMessageLines.empty()
        && pNpcDialogTable != nullptr)
    {
        const std::optional<std::string> inviteText =
            pNpcDialogTable->getText(pCurrentOffer->messageTextId);

        if (inviteText && !inviteText->empty())
        {
            eventMessageLines = wrapDialogText(Engine::localize(*inviteText), MaxLineWidth);
        }
    }

    if (context.kind == DialogueContextKind::NpcTalk
        && pCurrentOffer != nullptr
        && pCurrentOffer->kind == DialogueOfferKind::NpcHire
        && pCurrentOffer->npcId == dialog.sourceId
        && eventMessageLines.empty()
        && pNpcDialogTable != nullptr)
    {
        const std::optional<std::string> hireText =
            pNpcDialogTable->getText(pCurrentOffer->messageTextId);

        if (hireText && !hireText->empty())
        {
            eventMessageLines = wrapDialogText(Engine::localize(*hireText), MaxLineWidth);
        }
    }

    // A topic's choice box (a conversation's or a house's): its answers stand in for the topics until one is chosen.
    if ((context.kind == DialogueContextKind::NpcTalk || context.kind == DialogueContextKind::HouseService)
        && eventRuntimeState.pendingInputPrompt
        && eventRuntimeState.pendingInputPrompt->kind == EventRuntimeState::PendingInputPrompt::Kind::Choice)
    {
        dialog.actions.clear();
        appendEventChoiceActions(eventRuntimeState, dialog.actions);
    }

    if (context.kind == DialogueContextKind::MapTransition)
    {
    }
    else if (context.kind == DialogueContextKind::HouseService)
    {
        dialog.lines.clear();

        if (!eventMessageLines.empty())
        {
            dialog.lines.insert(dialog.lines.end(), eventMessageLines.begin(), eventMessageLines.end());
        }
        else if (!dialog.actions.empty())
        {
            const HouseEntry *pHouseEntry = pHouseTable != nullptr ? pHouseTable->get(dialog.sourceId) : nullptr;

            if (pHouseEntry != nullptr)
            {
                const DialogueMenuId menuId = currentHouseServiceMenuId(eventRuntimeState);
                dialog.lines = buildHouseServiceInfoLines(*pHouseEntry, pParty, pClassSkillTable, menuId);
            }
        }
    }
    else
    {
        if (dialog.isHouseDialog && eventMessageLines.empty() && !dialog.actions.empty())
        {
            dialog.lines.clear();
        }

        dialog.lines.insert(dialog.lines.end(), eventMessageLines.begin(), eventMessageLines.end());
    }

    if (!dialog.isHouseDialog
        && context.kind != DialogueContextKind::MapEvent
        && context.kind != DialogueContextKind::MapTransition
        && context.kind != DialogueContextKind::NpcNews
        && !allowNpcFallbackContent
        && eventMessageLines.empty())
    {
        return {};
    }

    if (dialog.lines.empty() && dialog.actions.empty())
    {
        if (context.kind == DialogueContextKind::MapEvent)
        {
            return {};
        }

        if (!dialog.isHouseDialog && !allowEmptyNpcTalkDialog)
        {
            dialog.lines.push_back(Engine::tr("NPC interaction UI is not implemented yet."));
        }
    }

    return dialog;
}

EventDialogTopicPage eventDialogTopicPage(
    const std::vector<float> &rowHeights,
    float rowGap,
    float nextRowHeight,
    float availableHeight,
    size_t selectedAction)
{
    // The rows from first on that fit the height, at least one.
    const auto rowsFrom =
        [&rowHeights, rowGap](size_t first, float height) -> size_t
        {
            size_t count = 0;
            float used = 0.0f;

            while (first + count < rowHeights.size())
            {
                const float next = used + rowHeights[first + count] + (count > 0 ? rowGap : 0.0f);

                if (count > 0 && next > height)
                {
                    break;
                }

                used = next;
                ++count;
            }

            return count;
        };

    EventDialogTopicPage page = {};
    page.actionCount = rowsFrom(0, availableHeight);

    if (page.actionCount == rowHeights.size())
    {
        return page;
    }

    const float pageHeight = availableHeight - nextRowHeight - rowGap;
    page.hasNextRow = true;
    page.actionCount = rowsFrom(0, pageHeight);

    while (selectedAction >= page.firstAction + page.actionCount
        && page.firstAction + page.actionCount < rowHeights.size())
    {
        page.firstAction += page.actionCount;
        page.actionCount = rowsFrom(page.firstAction, pageHeight);
    }

    const size_t end = page.firstAction + page.actionCount;
    page.nextFirstAction = end < rowHeights.size() ? end : 0;
    return page;
}

EventDialogTopicRows layoutEventDialogTopicRows(
    const EventDialogTopicSpace &space,
    const std::vector<std::string> &labels,
    const std::string &nextLabel,
    size_t selectedAction,
    const EventDialogTextWrap &wrap)
{
    constexpr size_t RowsAtTemplateSize = 5;
    constexpr float SmallestFitFactor = 0.7f;
    constexpr float FitFactorStep = 0.05f;
    // A list that needs pages gains nothing from the smallest size.
    constexpr float PagedFactor = 0.85f;
    // Rows that do not keep the template's height: a line of text with room to click it.
    constexpr float CompactRowHeight = 20.0f;
    constexpr float CompactRowPadding = 4.0f;
    constexpr float WrapWidth = 140.0f;
    constexpr float ListRise = 8.0f;

    const auto layoutAt =
        [&space, &wrap](float factor, const std::vector<std::string> &texts, bool compact)
        {
            EventDialogTopicRows laidOut;
            laidOut.scale = space.scale * factor;
            const float fontScale = laidOut.scale * space.textScale;
            laidOut.lineHeight = space.fontHeight > 0
                ? static_cast<float>(space.fontHeight) * fontScale
                : 20.0f * space.unit * factor;
            laidOut.rowGap = 4.0f * space.unit * factor;
            const float textWidthScaled = std::max(
                0.0f,
                std::min(space.rowWidth, WrapWidth * space.scale)
                    - std::abs(space.textPadX * fontScale) * 2.0f
                    - 4.0f * fontScale);
            const float textWidth = std::max(0.0f, textWidthScaled / std::max(0.01f, fontScale));
            const float minimumRowHeight = compact ? CompactRowHeight * space.unit : space.rowHeight;
            const float rowPadding = compact ? CompactRowPadding * space.unit : 0.0f;
            laidOut.totalHeight = laidOut.rowGap * float(std::max<size_t>(texts.size(), 1) - 1);

            for (const std::string &text : texts)
            {
                std::vector<std::string> lines =
                    space.fontHeight > 0 ? wrap(text, textWidth) : std::vector<std::string>{text};

                if (lines.empty())
                {
                    lines.push_back(text);
                }

                const float textHeight = static_cast<float>(lines.size()) * laidOut.lineHeight;
                laidOut.lines.push_back(std::move(lines));
                laidOut.rowHeights.push_back(std::max(minimumRowHeight, textHeight + rowPadding));
                laidOut.textHeights.push_back(textHeight);
                laidOut.totalHeight += laidOut.rowHeights.back();
            }

            return laidOut;
        };

    // How far the last row's text reaches from the first row's place. The text starts at the top of the area a click
    // works in, as the panel draws it.
    const auto textBottom =
        [&space](const EventDialogTopicRows &rows)
        {
            const float lastRow = rows.rowHeights.back();
            const float lastText = rows.textHeights.back();
            const float pressHeight =
                std::min(lastRow, std::max(rows.lineHeight, lastText) + CompactRowPadding * space.unit);
            return rows.totalHeight - ((lastRow + pressHeight) * 0.5f - lastText);
        };
    const auto placed =
        [&space, &textBottom](EventDialogTopicRows rows)
        {
            rows.top = std::max(0.0f, (space.height - rows.totalHeight) * 0.5f) - ListRise * space.unit;

            if (rows.top < 0.0f && !rows.rowHeights.empty())
            {
                rows.top = std::max(rows.top, std::min(0.0f, space.height - textBottom(rows)));
            }

            return rows;
        };

    const bool compactRows = labels.size() > RowsAtTemplateSize;
    EventDialogTopicRows rows = layoutAt(1.0f, labels, compactRows);

    if (labels.empty() || rows.totalHeight <= space.height)
    {
        return placed(std::move(rows));
    }

    if (!compactRows)
    {
        // A list a little too high keeps its size while it can rise until its text ends inside the frame.
        if (textBottom(rows) - ListRise * space.unit <= space.height)
        {
            return placed(std::move(rows));
        }

        rows = layoutAt(1.0f, labels, true);
    }

    for (float factor = 1.0f - FitFactorStep;
         rows.totalHeight > space.height && factor >= SmallestFitFactor - 0.001f;
         factor -= FitFactorStep)
    {
        rows = layoutAt(factor, labels, true);
    }

    // One row has no page to turn to.
    if (rows.totalHeight <= space.height || labels.size() == 1)
    {
        return placed(std::move(rows));
    }

    // Too long even so: the page with the selected action, and the row that leads to the next page.
    const EventDialogTopicRows all = layoutAt(PagedFactor, labels, true);
    const EventDialogTopicRows nextRow = layoutAt(PagedFactor, {nextLabel}, true);
    const EventDialogTopicPage page = eventDialogTopicPage(
        all.rowHeights, all.rowGap, nextRow.rowHeights.front(), space.height, selectedAction);
    rows = nextRow;
    rows.firstAction = page.firstAction;
    rows.nextPageAction = page.hasNextRow ? std::optional<size_t>(page.nextFirstAction) : std::nullopt;

    if (!page.hasNextRow)
    {
        rows.lines.clear();
        rows.rowHeights.clear();
        rows.textHeights.clear();
    }

    const std::ptrdiff_t first = std::ptrdiff_t(page.firstAction);
    const std::ptrdiff_t end = std::ptrdiff_t(page.firstAction + page.actionCount);
    rows.lines.insert(rows.lines.begin(), all.lines.begin() + first, all.lines.begin() + end);
    rows.rowHeights.insert(rows.rowHeights.begin(), all.rowHeights.begin() + first, all.rowHeights.begin() + end);
    rows.textHeights.insert(rows.textHeights.begin(), all.textHeights.begin() + first, all.textHeights.begin() + end);
    rows.totalHeight = rows.rowGap * float(std::max<size_t>(rows.rowHeights.size(), 1) - 1);

    for (const float rowHeight : rows.rowHeights)
    {
        rows.totalHeight += rowHeight;
    }

    return placed(std::move(rows));
}

const EventDialogTopicRows &EventDialogTopicLayout::rows(
    const EventDialogTopicSpace &space,
    const std::vector<std::string> &labels,
    const std::string &nextLabel,
    size_t selectedAction,
    const EventDialogTextWrap &wrap)
{
    if (!m_rows || selectedAction != m_selectedAction || space != m_space || labels != m_labels
        || nextLabel != m_nextLabel)
    {
        m_rows = layoutEventDialogTopicRows(space, labels, nextLabel, selectedAction, wrap);
        m_space = space;
        m_labels = labels;
        m_nextLabel = nextLabel;
        m_selectedAction = selectedAction;
    }

    return *m_rows;
}

std::vector<EventDialogPortraitRect> eventDialogResidentPortraits(
    const EventDialogPortraitSpace &space, const std::vector<float> &nameHeights)
{
    const bool twoColumns = nameHeights.size() > EventDialogNamedResidents;
    const float columnWidth = space.width * 0.5f;
    float top = space.top;
    std::vector<EventDialogPortraitRect> portraits;
    portraits.reserve(nameHeights.size());

    for (size_t index = 0; index < nameHeights.size(); ++index)
    {
        EventDialogPortraitRect portrait = {0.0f, 0.0f, space.portraitWidth, space.portraitHeight};

        if (twoColumns)
        {
            portrait.x = std::round(
                space.left + float(index % 2) * columnWidth + (columnWidth - space.portraitWidth) * 0.5f);
            portrait.y = std::round(space.top + float(index / 2) * (space.portraitHeight + space.gap));
        }
        else
        {
            portrait.x = std::round(space.portraitX);
            portrait.y = std::round(top);
            const float height = nameHeights[index] > 0.0f
                ? space.nameOffset + nameHeights[index]
                : space.portraitHeight;
            top = portrait.y + height + space.gap;
        }

        portraits.push_back(portrait);
    }

    return portraits;
}

bool transitionResetPopupOpen(const EventDialogContent &dialog)
{
    return dialog.presentation == EventDialogPresentation::Transition && !dialog.resetPrompt.empty();
}

void dismissTransitionResetPopup(EventDialogContent &dialog)
{
    dialog.resetPrompt.clear();
    std::erase_if(dialog.actions,
        [](const EventDialogAction &action)
        {
            return action.kind == EventDialogActionKind::MapTransitionReset;
        });
}
}
