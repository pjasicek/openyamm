#include "game/ui/screens/NewGameScreen.h"

#include "engine/Localization.h"
#include "engine/Utf8Text.h"

#include "game/audio/GameAudioSystem.h"
#include "game/content/ContentManifest.h"
#include "game/debug/GameplayDebugTrace.h"
#include "game/gameplay/GameMechanics.h"
#include "game/party/SkillData.h"
#include "game/party/SpeechIds.h"
#include "game/rules/GameRules.h"
#include "game/rules/maw/MawRules.h"
#include "game/rules/maw/MawRulesFactory.h"
#include "game/ui/CharacterDollLayout.h"
#include "game/ui/GameplayUiSkin.h"
#include "game/ui/screens/PartyCreationSheet.h"

#include <algorithm>
#include <array>
#include <cassert>
#include <cctype>
#include <cmath>
#include <cstdio>
#include <iostream>
#include <optional>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>

namespace OpenYAMM::Game
{
namespace
{
using StatId = NewGameScreen::StatId;
using CreationCandidate = NewGameScreen::CreationCandidate;

constexpr const char *PcNamesTablePath = "engine/data_tables/english/pc_names.txt";
constexpr uint32_t DefaultCreationCharacterDataId = 1;
constexpr const char *DefaultCreationClassName = "Knight";
constexpr uint32_t DebugGodLichCharacterDataId = 27;
constexpr int DebugGodLichStatValue = 100;
constexpr uint32_t DebugGodLichLearningLevel = 20;
constexpr uint32_t CharacterCreationVoicePreviewSpeakerKey = 0x43525650u;
constexpr int32_t UndeadRaceId = 6;
constexpr int StartingBonusPool = 15;
constexpr float NameBackspaceInitialRepeatDelaySeconds = 0.35f;
constexpr float NameBackspaceRepeatIntervalSeconds = 0.065f;
constexpr size_t MaximumOptionalSkillSelections = 2;
constexpr size_t MaximumNameLength = 15;
constexpr std::string_view CreationCompletionErrorText =
    Engine::trNoop("Create Party cannot be completed unless you have assigned all characters 2 extra skills and have "
                   "spent all of your bonus points.");

struct DebugEquipmentItem
{
    uint32_t CharacterEquipment::*pItemId = &CharacterEquipment::mainHand;
    EquippedItemRuntimeState CharacterEquipmentRuntimeState::*pRuntimeState = &CharacterEquipmentRuntimeState::mainHand;
    uint32_t itemId = 0;
};

const CreationCandidate DebugGodLichCandidate = {
    DebugGodLichCharacterDataId,
    45,
    0,
    "God",
    "Lich",
    "Human",
    {},
    true,
    {11, 11, 11, 11, 11, 11, 11},
    {{"", ""}},
};

constexpr std::array<DebugEquipmentItem, 11> DebugGodLichEquipment = {{
    {&CharacterEquipment::mainHand, &CharacterEquipmentRuntimeState::mainHand, 1667},  // MM6 Blaster Rifle
    {&CharacterEquipment::offHand, &CharacterEquipmentRuntimeState::offHand, 534},     // Herondale's Lost Shield
    {&CharacterEquipment::bow, &CharacterEquipmentRuntimeState::bow, 531},             // Tournament Bow
    {&CharacterEquipment::armor, &CharacterEquipmentRuntimeState::armor, 515},         // Supreme Plate
    {&CharacterEquipment::helm, &CharacterEquipmentRuntimeState::helm, 520},           // Drogg's Helm
    {&CharacterEquipment::belt, &CharacterEquipmentRuntimeState::belt, 537},           // Berserker Belt
    {&CharacterEquipment::cloak, &CharacterEquipmentRuntimeState::cloak, 522},         // Archangel Wings
    {&CharacterEquipment::gauntlets, &CharacterEquipmentRuntimeState::gauntlets, 517}, // Fleetfingers
    {&CharacterEquipment::boots, &CharacterEquipmentRuntimeState::boots, 518},         // Herald's Boots
    {&CharacterEquipment::ring1, &CharacterEquipmentRuntimeState::ring1, 519},         // Ring of Planes
    {&CharacterEquipment::ring2, &CharacterEquipmentRuntimeState::ring2, 535},         // Ring of Fusion
}};

constexpr std::array<const char *, 47> OrderedSkillNames = {{
    "Staff",
    "Sword",
    "Dagger",
    "Axe",
    "Spear",
    "Bow",
    "Throwing",
    "Mace",
    "Shield",
    "LeatherArmor",
    "ChainArmor",
    "PlateArmor",
    "FireMagic",
    "AirMagic",
    "WaterMagic",
    "EarthMagic",
    "SpiritMagic",
    "MindMagic",
    "BodyMagic",
    "LightMagic",
    "DarkMagic",
    "ArcaneMagic",
    "Summoning",
    "DarkElfAbility",
    "VampireAbility",
    "DragonAbility",
    "Fury",
    "Runes",
    "Hellfire",
    "Void",
    "Brood",
    "Dominion",
    "IdentifyItem",
    "Merchant",
    "RepairItem",
    "Bodybuilding",
    "Meditation",
    "Perception",
    "Regeneration",
    "DisarmTraps",
    "Dodging",
    "Unarmed",
    "IdentifyMonster",
    "Armsmaster",
    "Stealing",
    "Alchemy",
    "Learning",
}};

// A Vampire, Dark Elf or Dragon by race starts with the race's ability whatever the class: no shop teaches it, so it
// is a fixed starting skill and never takes one of the two choices.
const char *racialAbilityForRace(uint32_t raceId)
{
    switch (raceId)
    {
    case 1:
        return "VampireAbility";
    case 2:
        return "DarkElfAbility";
    case 5:
        return "DragonAbility";
    default:
        return nullptr;
    }
}

std::string trimCopy(const std::string &value)
{
    size_t start = 0;

    while (start < value.size() && std::isspace(static_cast<unsigned char>(value[start])) != 0)
    {
        ++start;
    }

    size_t end = value.size();

    while (end > start && std::isspace(static_cast<unsigned char>(value[end - 1])) != 0)
    {
        --end;
    }

    return value.substr(start, end - start);
}

std::string canonicalNameToken(const std::string &value)
{
    std::string token;

    for (unsigned char character : value)
    {
        if (std::isalnum(character) != 0)
        {
            token.push_back(static_cast<char>(std::tolower(character)));
        }
    }

    return token;
}

std::vector<std::string> splitTabLine(const std::string &line)
{
    std::vector<std::string> cells;
    size_t start = 0;

    while (start <= line.size())
    {
        const size_t end = line.find('\t', start);

        if (end == std::string::npos)
        {
            cells.push_back(line.substr(start));
            break;
        }

        cells.push_back(line.substr(start, end - start));
        start = end + 1;
    }

    return cells;
}

uint32_t classIdNear(uint32_t currentClassId, const std::vector<uint32_t> &availableClassIds, int direction)
{
    if (availableClassIds.empty())
    {
        return currentClassId;
    }

    if (std::find(availableClassIds.begin(), availableClassIds.end(), currentClassId) != availableClassIds.end())
    {
        return currentClassId;
    }

    if (direction < 0)
    {
        for (std::vector<uint32_t>::const_reverse_iterator it = availableClassIds.rbegin();
             it != availableClassIds.rend();
             ++it)
        {
            if (*it < currentClassId)
            {
                return *it;
            }
        }

        return availableClassIds.back();
    }

    for (uint32_t classId : availableClassIds)
    {
        if (classId > currentClassId)
        {
            return classId;
        }
    }

    return availableClassIds.front();
}

const MergedCharacterSelectionContinent *findNewGameContinent(
    const MergedCharacterSelectionTable &selectionTable,
    const std::string &continentKey)
{
    for (const MergedCharacterSelectionContinent &continent : selectionTable.continents())
    {
        if (continent.key == continentKey)
        {
            return &continent;
        }
    }

    return nullptr;
}

void equipDebugGodLichItem(Character &character, const ItemTable *pItemTable, const DebugEquipmentItem &equipmentItem)
{
    if (pItemTable == nullptr)
    {
        return;
    }

    const ItemDefinition *pItemDefinition = pItemTable->get(equipmentItem.itemId);

    if (pItemDefinition == nullptr)
    {
        return;
    }

    character.equipment.*equipmentItem.pItemId = equipmentItem.itemId;
    EquippedItemRuntimeState &runtimeState = character.equipmentRuntime.*equipmentItem.pRuntimeState;
    runtimeState = {};
    runtimeState.identified = true;
    runtimeState.rarity = pItemDefinition->rarity;

    if (pItemDefinition->rarity == ItemRarity::Artifact || pItemDefinition->rarity == ItemRarity::Relic)
    {
        runtimeState.artifactId = static_cast<uint16_t>(std::min<uint32_t>(equipmentItem.itemId, 0xFFFFu));
    }
}

void equipDebugGodLichItems(Character &character, const ItemTable *pItemTable)
{
    character.inventory.clear();
    character.equipment = {};
    character.equipmentRuntime = {};

    for (const DebugEquipmentItem &equipmentItem : DebugGodLichEquipment)
    {
        equipDebugGodLichItem(character, pItemTable, equipmentItem);
    }
}

void applyDebugGodLichCharacter(
    Character &character,
    const ClassMultiplierTable *pClassMultiplierTable,
    const ItemTable *pItemTable,
    const SpellTable *pSpellTable)
{
    character.name = "God";
    character.className = "Lich";
    character.role = displayClassName(character.className);
    character.characterDataId = DebugGodLichCharacterDataId;
    character.level = 100;
    character.experience = 100000000;
    character.skillPoints = 0;
    character.might = DebugGodLichStatValue;
    character.intellect = DebugGodLichStatValue;
    character.personality = DebugGodLichStatValue;
    character.endurance = DebugGodLichStatValue;
    character.accuracy = DebugGodLichStatValue;
    character.speed = DebugGodLichStatValue;
    character.luck = DebugGodLichStatValue;
    character.skills.clear();
    character.knownSpellIds.clear();

    for (const std::string &skillName : allCanonicalSkillNames())
    {
        // The home-world debug Lich keeps the classic skills; `skill set` grants technology, ruleset skills and
        // Implants.
        if (!isTaughtOnlySkill(skillName) && !isRulesetSkill(skillName))
        {
            // Learning stays at 20: it is MAW's Ascension, which at 200 raised every spell's cost to the cap (and, before
            // its cast share, made every cast about 20 times as long) (user, 2026-12-08).
            const uint32_t level = skillName == "Learning" ? DebugGodLichLearningLevel : 200;
            character.skills[skillName] = {skillName, level, SkillMastery::Grandmaster};
        }
    }

    if (pSpellTable != nullptr)
    {
        for (const SpellEntry &spell : pSpellTable->entries())
        {
            if (spell.id > 0)
            {
                character.learnSpell(static_cast<uint32_t>(spell.id));
            }
        }
    }

    GameMechanics::refreshCharacterBaseResources(character, true, pClassMultiplierTable);
    equipDebugGodLichItems(character, pItemTable);
}

int maximumStatValueForRule(const RaceStatRule &rule)
{
    return rule.maximumValue;
}

// A name takes letters and digits of any script (Chinese, Cyrillic, accented Latin), and of the ASCII signs only the
// space, the apostrophe and the hyphen: names go into sentences with {placeholders} and into file names.
bool isNameCharacter(uint32_t point)
{
    if (point < 0x80)
    {
        return std::isalnum(static_cast<int>(point)) != 0 || point == ' ' || point == '\'' || point == '-';
    }

    return Engine::Utf8::isTypeable(point);
}

std::string characterCreationSkillDisplayName(const std::string &skillName)
{
    const std::string canonicalName = canonicalSkillName(skillName);

    if (canonicalName == "LeatherArmor")
    {
        return Engine::tr("Leather");
    }

    if (canonicalName == "ChainArmor")
    {
        return Engine::tr("Chain");
    }

    return Engine::localize(displaySkillName(skillName));
}

}

NewGameScreen::NewGameScreen(const Engine::AssetFileSystem &assetFileSystem, GameAudioSystem *pGameAudioSystem,
                             const GameDataRepository &gameData, bool debugGodLichRoster, bool includeGodLichCandidate,
                             bool allowIncompleteCharacterCreation, ContinueAction continueAction,
                             ActivateRulesetAction activateRulesetAction, BackAction backAction)
    : MenuDesignScreen(assetFileSystem, false, pGameAudioSystem), m_pGameAudioSystem(pGameAudioSystem),
      m_pGameData(&gameData), m_debugGodLichRoster(debugGodLichRoster),
      m_includeGodLichCandidate(includeGodLichCandidate),
      m_allowIncompleteCharacterCreation(allowIncompleteCharacterCreation), m_continueAction(std::move(continueAction)),
      m_activateRulesetAction(std::move(activateRulesetAction)), m_backAction(std::move(backAction)),
      m_nameRng(std::random_device{}())
{
}

NewGameScreen::~NewGameScreen() = default;

AppMode NewGameScreen::mode() const
{
    return AppMode::NewGame;
}

void NewGameScreen::prepareForFirstFrame()
{
    loadDesign("gameplay/continent_selection");
    loadDesign("gameplay/character_creation");
    loadDesign("gameplay/ruleset_rules");
    loadDesign("gameplay/saved_starts");
    preloadLayoutAssets(m_designLayouts);
}

void NewGameScreen::onEnter()
{
    loadDesign("gameplay/continent_selection");
    loadDesign("gameplay/character_creation");
    m_stage = FlowStage::ContinentSelection;
    m_characterCreationInitialized = false;
    m_selectedContinent = {};
    m_rulesPage = RulesPage::Closed;
    m_comingStart.reset();
    closeStartDialog();
    loadRulesets();
    loadSavedStarts();
}

void NewGameScreen::initializeCharacterCreationForSelectedContinent()
{
    if (m_characterCreationInitialized)
    {
        return;
    }

    rebuildCandidates();
    m_partySize = 1;
    m_aloneStyle = AloneStyle::OpenParty;
    m_activePartySlot = 0;
    m_partyStates.clear();

    size_t defaultCandidateIndex = 0;

    for (size_t index = 0; index < candidateCount(); ++index)
    {
        const CreationCandidate &candidate = candidateAt(index);

        if (candidate.characterDataId == DefaultCreationCharacterDataId
            && canonicalClassName(candidate.className) == canonicalClassName(DefaultCreationClassName))
        {
            defaultCandidateIndex = index;
            break;
        }
    }

    resetStateForCandidate(defaultCandidateIndex);
    ensurePartyStates();
    saveActivePartyState();
    m_characterCreationInitialized = true;
    m_sheetPopup = SheetPopup::None;
    m_startSaved = false;
    rebuildReadyParties();
    rememberUnchangedParty();
    m_partyFresh = true;
}

void NewGameScreen::onExit()
{
    endNameEditing(true);
}

void NewGameScreen::handleSdlEvent(const SDL_Event &event)
{
    if (modalOpen())
    {
        return;
    }
    if (event.type == SDL_EVENT_KEY_UP && event.key.key == SDLK_BACKSPACE)
    {
        resetNameBackspaceRepeat();
        return;
    }

    if (m_startDialog != StartDialog::None)
    {
        if (event.type == SDL_EVENT_TEXT_INPUT && event.text.text != nullptr)
        {
            Engine::Utf8::appendPrintable(m_startName, event.text.text, SavedStartNameLength);
        }
        else if (event.type == SDL_EVENT_KEY_DOWN && event.key.key == SDLK_BACKSPACE && !m_startName.empty())
        {
            Engine::Utf8::popBack(m_startName);
        }
        else if (event.type == SDL_EVENT_KEY_DOWN && !event.key.repeat)
        {
            m_escapePressed = m_escapePressed || event.key.key == SDLK_ESCAPE;
            m_returnPressed = m_returnPressed || event.key.key == SDLK_RETURN || event.key.key == SDLK_KP_ENTER;
        }

        return;
    }

    if (event.type == SDL_EVENT_TEXT_INPUT && m_state.nameEditing)
    {
        const char *pText = event.text.text;

        if (pText == nullptr)
        {
            return;
        }

        // Whole characters: the limit and the filter count characters, not the bytes of a Chinese one.
        Engine::Utf8::appendTyped(m_state.nameEditBuffer, pText, MaximumNameLength, isNameCharacter);
        return;
    }

    if (event.type != SDL_EVENT_KEY_DOWN || event.key.repeat)
    {
        return;
    }

    if (m_stage != FlowStage::CharacterCreation)
    {
        if (event.key.key == SDLK_ESCAPE)
        {
            m_escapePressed = true;
        }

        return;
    }

    switch (event.key.key)
    {
        case SDLK_ESCAPE:
            m_escapePressed = true;
            break;

        case SDLK_RETURN:
        case SDLK_KP_ENTER:
            m_returnPressed = true;
            break;

        case SDLK_BACKSPACE:
            if (m_state.nameEditing)
            {
                deleteNameEditCharacter();
                m_nameBackspaceHeld = !m_state.nameEditBuffer.empty();
                m_nameBackspaceRepeatTimer = NameBackspaceInitialRepeatDelaySeconds;
            }
            break;

        case SDLK_1:
        case SDLK_2:
        case SDLK_3:
        case SDLK_4:
        case SDLK_5:
        case SDLK_6:
            if (!m_state.nameEditing && !isGodLichSelected() && m_sheetPopup == SheetPopup::None && !modalOpen())
            {
                const size_t slotIndex = static_cast<size_t>(event.key.key - SDLK_1);

                if (slotIndex < m_partySize)
                {
                    switchActivePartySlot(slotIndex);
                }
            }
            break;

        default:
            break;
    }
}

const CreationCandidate &NewGameScreen::selectedCandidate() const
{
    return candidateForState(m_state);
}

const CreationCandidate &NewGameScreen::candidateForState(const CreationState &state) const
{
    return candidateAt(state.selectedCandidateIndex);
}

bool NewGameScreen::isGodLichState(const CreationState &state) const
{
    return m_debugGodLichRoster
        || (m_includeGodLichCandidate && state.selectedCandidateIndex >= m_candidates.size());
}

bool NewGameScreen::isGodLichSelected() const
{
    return isGodLichState(m_state);
}

std::string NewGameScreen::selectedClassName() const
{
    return classNameForState(m_state);
}

std::string NewGameScreen::classNameForState(const CreationState &state) const
{
    if (m_pGameData != nullptr)
    {
        if (const std::optional<std::string> className =
                m_pGameData->classSkillTable().classNameForId(state.selectedClassId))
        {
            return *className;
        }
    }

    return candidateForState(state).className;
}

void NewGameScreen::ensurePartyStates()
{
    if (m_partySize == 0)
    {
        m_partySize = 1;
    }

    if (m_partySize > Party::MaxMembers)
    {
        m_partySize = Party::MaxMembers;
    }

    while (m_partyStates.size() < m_partySize)
    {
        m_partyStates.push_back(m_state);
    }

    if (m_partyStates.size() > m_partySize)
    {
        m_partyStates.resize(m_partySize);
    }

    if (m_activePartySlot >= m_partySize)
    {
        m_activePartySlot = m_partySize - 1;
    }
}

void NewGameScreen::saveActivePartyState()
{
    ensurePartyStates();
    m_partyStates[m_activePartySlot] = m_state;
}

void NewGameScreen::switchActivePartySlot(size_t slotIndex)
{
    if (slotIndex >= m_partySize)
    {
        return;
    }

    endNameEditing(true);
    saveActivePartyState();
    m_activePartySlot = slotIndex;
    ensurePartyStates();
    m_state = m_partyStates[m_activePartySlot];
}

void NewGameScreen::addPartySlot()
{
    endNameEditing(true);
    saveActivePartyState();

    if (m_partySize >= Party::MaxMembers)
    {
        return;
    }

    // The new adventurer starts from the first portrait nobody in the party has.
    size_t candidateIndex = 0;

    for (size_t index = 0; index < m_candidates.size(); ++index)
    {
        const bool used = std::any_of(m_partyStates.begin(), m_partyStates.end(),
            [this, index](const CreationState &state)
            {
                return candidateForState(state).characterDataId == m_candidates[index].characterDataId;
            });

        if (!used)
        {
            candidateIndex = index;
            break;
        }
    }

    m_partySize += 1;
    ensurePartyStates();
    m_activePartySlot = m_partySize - 1;
    resetStateForCandidate(candidateIndex);
    saveActivePartyState();
}

void NewGameScreen::removePartySlotAt(size_t slotIndex)
{
    endNameEditing(true);
    saveActivePartyState();

    if (m_partySize <= 1 || slotIndex >= m_partySize)
    {
        return;
    }

    m_partyStates.erase(m_partyStates.begin() + std::ptrdiff_t(slotIndex));
    m_partySize -= 1;

    // The same adventurer stays selected; removing the selected one selects the next.
    if (slotIndex < m_activePartySlot)
    {
        m_activePartySlot -= 1;
    }

    ensurePartyStates();
    m_state = m_partyStates[m_activePartySlot];
}

void NewGameScreen::rebuildCandidates()
{
    m_candidates.clear();

    if (m_pGameData == nullptr)
    {
        return;
    }

    const MergedCharacterSelectionTable &selectionTable = m_pGameData->mergedCharacterSelectionTable();

    const MergedCharacterSelectionContinent *pContinent = findNewGameContinent(selectionTable, m_selectedContinent.key);
    if (pContinent == nullptr)
    {
        return;
    }

    std::vector<const CharacterDollEntry *> characterEntries;

    for (const auto &[characterId, entry] : m_pGameData->characterDollTable().characters())
    {
        (void)characterId;
        characterEntries.push_back(&entry);
    }

    std::sort(
        characterEntries.begin(),
        characterEntries.end(),
        [](const CharacterDollEntry *pLeft, const CharacterDollEntry *pRight)
        {
            return pLeft->id < pRight->id;
        });

    for (const CharacterDollEntry *pEntry : characterEntries)
    {
        if (pEntry == nullptr || (!pEntry->availableAtStart && !selectionTable.freeSelection()) || pEntry->raceId < 0)
        {
            continue;
        }

        const uint32_t raceId = static_cast<uint32_t>(pEntry->raceId);

        const std::vector<std::string> *pAllowedClasses = selectionTable.allowedClassesForRaceId(raceId);
        const std::optional<std::string> raceName = selectionTable.raceNameForId(raceId);

        if (pAllowedClasses == nullptr || !raceName.has_value())
        {
            continue;
        }

        std::vector<uint32_t> availableClassIds;

        for (const std::string &className : *pAllowedClasses)
        {
            const std::optional<uint32_t> classId = m_pGameData->classSkillTable().classIdForName(className);

            if (!classId.has_value())
            {
                continue;
            }

            availableClassIds.push_back(
                selectionTable.freeSelection() ? *classId : startingCasterClassId(*classId, *pContinent));
        }

        if (availableClassIds.empty())
        {
            continue;
        }

        std::sort(availableClassIds.begin(), availableClassIds.end());
        availableClassIds.erase(
            std::unique(availableClassIds.begin(), availableClassIds.end()),
            availableClassIds.end());

        CreationCandidate candidate = {};
        candidate.characterDataId = pEntry->id;
        candidate.raceId = raceId;
        candidate.defaultName = "Player";
        candidate.raceName = *raceName;
        candidate.availableClassIds = std::move(availableClassIds);
        const uint32_t defaultClassId = selectionTable.freeSelection()
            ? pEntry->defaultClassId
            : startingCasterClassId(pEntry->defaultClassId, *pContinent);
        candidate.classId = classIdNear(defaultClassId, candidate.availableClassIds, 1);

        if (const std::optional<std::string> className = m_pGameData->classSkillTable().classNameForId(candidate.classId))
        {
            candidate.className = *className;
            m_candidates.push_back(std::move(candidate));
        }
    }

    const auto isDragon = [](const CreationCandidate &candidate)
    {
        return candidate.raceName == "Dragon";
    };
    std::stable_partition(std::find_if(m_candidates.begin(), m_candidates.end(), isDragon), m_candidates.end(), isDragon);
}

size_t NewGameScreen::candidateCount() const
{
    if (m_debugGodLichRoster)
    {
        return 1;
    }

    return m_candidates.size() + (m_includeGodLichCandidate ? 1 : 0);
}

const CreationCandidate &NewGameScreen::candidateAt(size_t candidateIndex) const
{
    if (m_debugGodLichRoster
        || (m_includeGodLichCandidate && candidateIndex >= m_candidates.size()))
    {
        return DebugGodLichCandidate;
    }

    assert(!m_candidates.empty());
    return m_candidates[std::min(candidateIndex, m_candidates.size() - 1)];
}

std::array<int, static_cast<size_t>(StatId::Count)> NewGameScreen::statsForRace(const std::string &raceName) const
{
    return raceStartingStats(m_pGameData, raceName);
}

const CharacterDollEntry *NewGameScreen::selectedCharacterEntry() const
{
    return characterEntryForState(m_state);
}

const CharacterDollEntry *NewGameScreen::characterEntryForState(const CreationState &state) const
{
    return m_pGameData != nullptr
        ? m_pGameData->characterDollTable().getCharacter(candidateForState(state).characterDataId)
        : nullptr;
}

void NewGameScreen::resetStateForCandidate(size_t candidateIndex)
{
    m_state = {};
    m_state.selectedCandidateIndex = std::min(candidateIndex, candidateCount() - 1);
    m_state.selectedClassId = selectedCandidate().classId;
    resetCurrentState(true);
}

void NewGameScreen::resetCurrentState(bool applyCandidateDefaults)
{
    const CreationCandidate &candidate = selectedCandidate();
    const std::array<int, static_cast<size_t>(StatId::Count)> baseStats = statsForRace(candidate.raceName);
    m_state.baseStats = baseStats;
    m_state.currentStats = baseStats;

    if (!m_state.nameTyped)
    {
        m_state.name = generateDefaultNameForState(m_state);
    }

    m_state.nameEditBuffer = m_state.name;
    m_state.defaultSkills.clear();
    m_state.optionalSkills.clear();
    m_state.selectedOptionalSkills.clear();
    m_state.statusMessage.clear();

    if (applyCandidateDefaults && candidate.hasCustomDefaultStats)
    {
        m_state.currentStats = candidate.defaultStats;
    }

    refreshSkillChoices(applyCandidateDefaults);

    const CharacterDollEntry *pEntry = selectedCharacterEntry();
    m_state.selectedVoiceId = pEntry != nullptr ? static_cast<int>(pEntry->defaultVoiceId) : 0;

    endNameEditing(false);
}

void NewGameScreen::refreshSkillChoices(bool applyCandidateDefaults)
{
    const CreationCandidate &candidate = selectedCandidate();
    m_state.defaultSkills.clear();
    m_state.optionalSkills.clear();
    m_state.selectedOptionalSkills.clear();
    m_state.skillPickCount = MaximumOptionalSkillSelections;

    if (m_pGameData != nullptr)
    {
        const char *pRacialAbility = racialAbilityForRace(candidate.raceId);

        for (const char *pSkillName : OrderedSkillNames)
        {
            const StartingSkillAvailability availability =
                m_pGameData->classSkillTable().getEffectiveStartingSkillAvailability(
                    selectedClassName(),
                    candidate.raceId,
                    pSkillName);

            if (availability == StartingSkillAvailability::HasByDefault
                || (pRacialAbility != nullptr && std::string_view(pSkillName) == pRacialAbility))
            {
                m_state.defaultSkills.push_back(pSkillName);
            }
            else if (availability == StartingSkillAvailability::None
                && m_pGameData->classSkillTable().getStartingSkillAvailability(selectedClassName(), pSkillName)
                    == StartingSkillAvailability::HasByDefault)
            {
                // A free skill of the class that the race may not learn is replaced by a pick.
                ++m_state.skillPickCount;
            }
            else if (availability == StartingSkillAvailability::CanLearn)
            {
                m_state.optionalSkills.push_back(pSkillName);
            }
        }

        // A solo run starts with SoloRunStartSkill (makeSoloRunParty) where its rules let the class learn it: a
        // fixed starting skill here, never one of the picks.
        if (soloRunChosen())
        {
            Character character = {};
            character.className = selectedClassName();
            character.raceId = candidate.raceId;
            const SkillMastery classCap = m_pGameData->classSkillTable().getEffectiveCap(
                character.className, character.raceId, SoloRunStartSkill);

            if (creationRules().skills.masteryCap(character, SoloRunStartSkill, classCap) != SkillMastery::None)
            {
                std::erase(m_state.optionalSkills, SoloRunStartSkill);

                if (std::find(m_state.defaultSkills.begin(), m_state.defaultSkills.end(), SoloRunStartSkill)
                    == m_state.defaultSkills.end())
                {
                    m_state.defaultSkills.push_back(SoloRunStartSkill);
                }
            }
        }
    }

    if (applyCandidateDefaults && candidate.hasCustomDefaultStats)
    {
        for (const std::string &skillName : candidate.defaultOptionalSkills)
        {
            if (skillName.empty())
            {
                continue;
            }

            const bool alreadyDefault =
                std::find(m_state.defaultSkills.begin(), m_state.defaultSkills.end(), skillName) != m_state.defaultSkills.end();
            const bool optionalAllowed =
                std::find(m_state.optionalSkills.begin(), m_state.optionalSkills.end(), skillName) != m_state.optionalSkills.end();

            if (!alreadyDefault
                && optionalAllowed
                && std::find(m_state.selectedOptionalSkills.begin(), m_state.selectedOptionalSkills.end(), skillName)
                    == m_state.selectedOptionalSkills.end())
            {
                m_state.selectedOptionalSkills.push_back(skillName);
            }
        }
    }
}

bool NewGameScreen::soloRunChosen() const
{
    return m_aloneStyle == AloneStyle::SoloRun && m_partySize == 1;
}

void NewGameScreen::setAloneStyle(AloneStyle style)
{
    if (m_aloneStyle == style)
    {
        return;
    }

    m_aloneStyle = style;
    // The fixed skill of a solo run comes or goes; the picks that still stand are kept.
    const std::vector<std::string> picks = m_state.selectedOptionalSkills;
    refreshSkillChoices(false);

    for (const std::string &pick : picks)
    {
        if (m_state.selectedOptionalSkills.size() < m_state.skillPickCount
            && std::find(m_state.optionalSkills.begin(), m_state.optionalSkills.end(), pick)
                != m_state.optionalSkills.end())
        {
            m_state.selectedOptionalSkills.push_back(pick);
        }
    }
}

bool NewGameScreen::textInputActive() const
{
    return m_state.nameEditing || m_startDialog != StartDialog::None;
}

void NewGameScreen::beginNameEditing()
{
    if (m_state.nameEditing)
    {
        return;
    }

    resetNameBackspaceRepeat();
    m_state.nameEditing = true;
    m_state.nameEditBuffer = m_state.name;
    startTextInput();
}

void NewGameScreen::startTextInput()
{
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    SDL_Window *pWindow = SDL_GetKeyboardFocus();

    if (pWindow != nullptr)
    {
        SDL_StartTextInput(pWindow);
    }
#endif
}

void NewGameScreen::endNameEditing(bool commitEdit)
{
    resetNameBackspaceRepeat();

    if (!m_state.nameEditing)
    {
        return;
    }

    if (commitEdit)
    {
        const std::string trimmed = trimCopy(m_state.nameEditBuffer);

        if (!trimmed.empty())
        {
            m_state.nameTyped = m_state.nameTyped || trimmed != m_state.name;
            m_state.name = trimmed;
        }
    }

    m_state.nameEditing = false;
#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    SDL_Window *pWindow = SDL_GetKeyboardFocus();

    if (pWindow != nullptr)
    {
        SDL_StopTextInput(pWindow);
    }
#endif
}

void NewGameScreen::deleteNameEditCharacter()
{
    if (m_state.nameEditing && !m_state.nameEditBuffer.empty())
    {
        Engine::Utf8::popBack(m_state.nameEditBuffer);
    }
}

void NewGameScreen::resetNameBackspaceRepeat()
{
    m_nameBackspaceHeld = false;
    m_nameBackspaceRepeatTimer = 0.0f;
}

void NewGameScreen::updateNameBackspaceRepeat(float deltaSeconds)
{
    if (!m_nameBackspaceHeld || !m_state.nameEditing)
    {
        resetNameBackspaceRepeat();
        return;
    }

    if (deltaSeconds <= 0.0f)
    {
        return;
    }

    m_nameBackspaceRepeatTimer -= deltaSeconds;

    while (m_nameBackspaceRepeatTimer <= 0.0f)
    {
        deleteNameEditCharacter();

        if (m_state.nameEditBuffer.empty())
        {
            resetNameBackspaceRepeat();
            return;
        }

        m_nameBackspaceRepeatTimer += NameBackspaceRepeatIntervalSeconds;
    }
}

void NewGameScreen::ensurePcNamesLoaded()
{
    if (m_pcNamesLoaded)
    {
        return;
    }

    m_pcNamesLoaded = true;
    const std::optional<std::string> tableText = assetFileSystem().readTextFile(PcNamesTablePath);

    if (!tableText.has_value())
    {
        return;
    }

    bool headerLine = true;
    size_t lineStart = 0;

    while (lineStart <= tableText->size())
    {
        const size_t lineEnd = tableText->find('\n', lineStart);
        const std::string line = lineEnd == std::string::npos
            ? tableText->substr(lineStart)
            : tableText->substr(lineStart, lineEnd - lineStart);

        if (headerLine)
        {
            headerLine = false;
        }
        else
        {
            const std::vector<std::string> cells = splitTabLine(line);
            const size_t columnCount = std::min(cells.size(), m_pcNameColumns.size());

            for (size_t columnIndex = 0; columnIndex < columnCount; ++columnIndex)
            {
                const std::string name = trimCopy(cells[columnIndex]);

                // In the interface language where the language has the name (issue #31): the party keeps it.
                if (!name.empty() && name != "*end")
                {
                    m_pcNameColumns[columnIndex].push_back(Engine::localizeKnown(name, "player name"));
                }
            }
        }

        if (lineEnd == std::string::npos)
        {
            break;
        }

        lineStart = lineEnd + 1;
    }
}

std::string NewGameScreen::generateDefaultNameForState(const CreationState &state)
{
    const CreationCandidate &candidate = candidateForState(state);

    if (isGodLichState(state))
    {
        return candidate.defaultName;
    }

    ensurePcNamesLoaded();

    const size_t columnIndex = pcNameColumnForState(state);
    const std::vector<std::string> &names = m_pcNameColumns[columnIndex];

    if (names.empty())
    {
        return candidate.defaultName.empty() ? "Player" : candidate.defaultName;
    }

    std::vector<const std::string *> unusedNames;

    for (const std::string &name : names)
    {
        if (!partyNameAlreadyUsed(name))
        {
            unusedNames.push_back(&name);
        }
    }

    if (!unusedNames.empty())
    {
        std::uniform_int_distribution<size_t> distribution(0, unusedNames.size() - 1);
        return *unusedNames[distribution(m_nameRng)];
    }

    std::uniform_int_distribution<size_t> distribution(0, names.size() - 1);
    return names[distribution(m_nameRng)];
}

bool NewGameScreen::partyNameAlreadyUsed(const std::string &name) const
{
    const std::string trimmedName = trimCopy(name);

    if (trimmedName.empty())
    {
        return false;
    }

    for (size_t slotIndex = 0; slotIndex < m_partyStates.size(); ++slotIndex)
    {
        if (slotIndex == m_activePartySlot)
        {
            continue;
        }

        if (trimCopy(m_partyStates[slotIndex].name) == trimmedName)
        {
            return true;
        }
    }

    return false;
}

size_t NewGameScreen::pcNameColumnForState(const CreationState &state) const
{
    const CreationCandidate &candidate = candidateForState(state);
    const CharacterDollEntry *pEntry = characterEntryForState(state);
    const bool female = pEntry != nullptr && pEntry->defaultSex == 1;
    const std::string raceName = canonicalNameToken(candidate.raceName);
    const std::string className = canonicalNameToken(classNameForState(state));

    if (raceName == "dragon" || className == "dragon" || className == "greatwyrm")
    {
        return 7;
    }

    if (raceName == "troll" || raceName == "minotaur" || className == "troll" || className == "wartroll"
        || className == "minotaur" || className == "minotaurlord")
    {
        return 4;
    }

    if (raceName == "darkelf" || className == "darkelf")
    {
        return female ? 3 : 2;
    }

    if (raceName == "vampire" || className == "vampire" || className == "nosferatu" || className == "necromancer"
        || className == "lich")
    {
        return female ? 5 : 6;
    }

    return female ? 1 : 0;
}

int NewGameScreen::currentBonusPool() const
{
    return bonusPoolForState(m_state);
}

int NewGameScreen::bonusPoolForState(const CreationState &state) const
{
    int remainingPoints = StartingBonusPool;
    const CreationCandidate &candidate = candidateForState(state);
    const std::array<RaceStatRule, static_cast<size_t>(StatId::Count)> rules =
        raceRulesForData(m_pGameData, candidate.raceName, state.baseStats);

    for (size_t statIndex = 0; statIndex < static_cast<size_t>(StatId::Count); ++statIndex)
    {
        const int currentValue = state.currentStats[statIndex];
        const int baseValue = state.baseStats[statIndex];
        int penaltyMultiplier = 0;
        int bonusMultiplier = 0;

        if (currentValue >= baseValue)
        {
            penaltyMultiplier = rules[statIndex].droppedStep;
            bonusMultiplier = rules[statIndex].baseStep;
        }
        else
        {
            penaltyMultiplier = rules[statIndex].baseStep;
            bonusMultiplier = rules[statIndex].droppedStep;
        }

        if (bonusMultiplier > 0)
        {
            remainingPoints += penaltyMultiplier * (baseValue - currentValue) / bonusMultiplier;
        }
    }

    return remainingPoints;
}

std::vector<std::string> NewGameScreen::wrapTextToWidth(
    const std::string &fontName,
    const std::string &text,
    float maxWidth,
    float scale)
{
    if (text.empty())
    {
        return {};
    }

    // The shared wrap breaks between the characters of scripts written without spaces too, and never inside a
    // character or a colour code.
    std::vector<std::string> lines = Engine::Utf8::wrap(text, maxWidth,
        [this, &fontName, scale](const std::string &line)
        {
            return measureTextWidth(fontName, line, scale);
        });
    GameplayHudCommon::carryTextColorsAcrossLines(lines);
    return lines;
}

bool NewGameScreen::tryIncreaseStat(StatId statId)
{
    const size_t index = static_cast<size_t>(statId);
    const std::array<RaceStatRule, static_cast<size_t>(StatId::Count)> rules =
        raceRulesForData(m_pGameData, selectedCandidate().raceName, m_state.baseStats);
    const int baseValue = m_state.baseStats[index];
    const int currentValue = m_state.currentStats[index];
    int amount = rules[index].baseStep;
    int cost = rules[index].droppedStep;

    if (currentValue < baseValue)
    {
        amount = rules[index].droppedStep;
        cost = rules[index].baseStep;
    }

    if (currentBonusPool() < cost || currentValue + amount > maximumStatValueForRule(rules[index]))
    {
        return false;
    }

    m_state.currentStats[index] += amount;
    m_state.statusMessage.clear();
    return true;
}

bool NewGameScreen::tryDecreaseStat(StatId statId)
{
    const size_t index = static_cast<size_t>(statId);
    const std::array<RaceStatRule, static_cast<size_t>(StatId::Count)> rules =
        raceRulesForData(m_pGameData, selectedCandidate().raceName, m_state.baseStats);
    const int baseValue = m_state.baseStats[index];
    const int currentValue = m_state.currentStats[index];
    int amount = rules[index].baseStep;

    if (currentValue <= baseValue)
    {
        amount = rules[index].droppedStep;
    }

    if (currentValue - amount < baseValue - CreationMinimumStatOffset)
    {
        return false;
    }

    m_state.currentStats[index] -= amount;
    m_state.statusMessage.clear();
    return true;
}

bool NewGameScreen::tryToggleOptionalSkill(const std::string &skillName)
{
    const std::vector<std::string>::iterator existingIt =
        std::find(m_state.selectedOptionalSkills.begin(), m_state.selectedOptionalSkills.end(), skillName);

    if (existingIt != m_state.selectedOptionalSkills.end())
    {
        m_state.selectedOptionalSkills.erase(existingIt);
        m_state.statusMessage.clear();
        return true;
    }

    if (m_state.selectedOptionalSkills.size() >= m_state.skillPickCount)
    {
        m_state.statusMessage =
            Engine::tr("Only {count} additional skills can be selected.", {{"count", m_state.skillPickCount}});
        return false;
    }

    m_state.selectedOptionalSkills.push_back(skillName);
    m_state.statusMessage.clear();
    return true;
}

std::vector<int> NewGameScreen::availableVoiceIdsForSelectedCandidate() const
{
    std::vector<int> voiceIds;
    const CharacterDollEntry *pSelectedEntry = selectedCharacterEntry();

    if (pSelectedEntry == nullptr || m_pGameData == nullptr)
    {
        return voiceIds;
    }

    // A world's own voices (MM9's personalities, character_voices.txt World row) go with its own portraits: such a
    // face is offered every one of them of its sex (the undead ones for a lich), and only those.
    const MergedCharacterVoiceTable &voiceTable = m_pGameData->characterVoiceTable();
    const bool female = pSelectedEntry->defaultSex != 0;
    const char *pSexRow = pSelectedEntry->raceId == UndeadRaceId ? (female ? "Undead Woman" : "Undead Man")
                                                                   : (female ? "Woman" : "Man");

    for (uint32_t voiceSetId : voiceTable.voiceSetsOfWorld(pSelectedEntry->worldId))
    {
        if (voiceTable.voiceSetProperty(voiceSetId, pSexRow) == "x")
        {
            voiceIds.push_back(static_cast<int>(voiceSetId));
        }
    }

    if (!voiceIds.empty())
    {
        return voiceIds;
    }

    std::unordered_set<int> seenVoiceIds;
    std::vector<int> otherRaceVoiceIds;

    for (size_t candidateIndex = 0; candidateIndex < candidateCount(); ++candidateIndex)
    {
        const CreationCandidate &candidate = candidateAt(candidateIndex);
        const CharacterDollEntry *pEntry = m_pGameData->characterDollTable().getCharacter(candidate.characterDataId);

        // A voice is offered when an offered portrait of the same sex speaks with it, those of the portrait's race
        // first (OY-560: any race's voice, as before 2.0; a world's own voices only to that world's faces, above).
        if (pEntry == nullptr || pEntry->defaultSex != pSelectedEntry->defaultSex)
        {
            continue;
        }

        const int voiceId = static_cast<int>(pEntry->defaultVoiceId);

        if (!voiceTable.voiceSetProperty(pEntry->defaultVoiceId, "World").empty())
        {
            continue;
        }

        if (seenVoiceIds.insert(voiceId).second)
        {
            (pEntry->raceId == pSelectedEntry->raceId ? voiceIds : otherRaceVoiceIds).push_back(voiceId);
        }
    }

    std::sort(voiceIds.begin(), voiceIds.end());
    std::sort(otherRaceVoiceIds.begin(), otherRaceVoiceIds.end());
    voiceIds.insert(voiceIds.end(), otherRaceVoiceIds.begin(), otherRaceVoiceIds.end());
    return voiceIds;
}

Character NewGameScreen::buildVoicePreviewCharacter() const
{
    Character character = {};
    const CreationCandidate &candidate = selectedCandidate();
    const CharacterDollEntry *pEntry = selectedCharacterEntry();

    character.name = candidate.defaultName;
    character.className = selectedClassName();
    character.role = displayClassName(character.className);
    character.characterDataId = candidate.characterDataId;
    character.voiceId = m_state.selectedVoiceId;

    if (pEntry != nullptr)
    {
        character.portraitTextureName = portraitTextureNameForEntry(*pEntry);
        character.portraitPictureId = pEntry->id > 0 ? (pEntry->id - 1) : 0;
        character.sexId = pEntry->defaultSex;
        character.raceId = pEntry->raceId >= 0 ? static_cast<uint32_t>(pEntry->raceId) : 0;
    }

    return character;
}

void NewGameScreen::showCreationCompletionError()
{
    m_state.statusMessage = Engine::tr(CreationCompletionErrorText);
}

const GameRules &NewGameScreen::creationRules()
{
    if (m_ruleset.id != MawRulesetId || m_pGameData == nullptr)
    {
        m_pCreationRules.reset();
        return standardGameRules();
    }

    // The rules of the game this party would start: a solo run's have its option on (Lone Discipline, the solo
    // numbers in the skill texts).
    RulesetSelection selection = m_ruleset;
    selection.options.soloRun = soloRunChosen();

    if (!m_pCreationRules || m_creationRulesSelection != selection)
    {
        m_pCreationRules = createMawRules(*m_pGameData, selection.options);
        m_creationRulesSelection = selection;
    }

    return m_pCreationRules ? m_pCreationRules->gameRules() : standardGameRules();
}

CreationSkillReach NewGameScreen::ruledSkillReach(
    const std::string &className, uint32_t raceId, const std::string &skill)
{
    if (className.empty())
    {
        return {};
    }

    const CreationSkillReach reach = creationSkillReach(m_pGameData->classSkillTable(), className, raceId, skill);
    Character character = {};
    character.className = className;
    character.raceId = raceId;
    return creationRules().skills.masteryReach(character, skill, reach.now, reach.best, m_partySize);
}

CreationPartyCoverage NewGameScreen::ruledPartyCoverage(const std::vector<CreationPartyMember> &members)
{
    return creationPartyCoverage(
        [this](const CreationPartyMember &member, const std::string &skill)
        {
            return ruledSkillReach(member.className, member.raceId, skill);
        },
        members);
}

std::function<SkillMastery(const std::string &className, const std::string &skill)> NewGameScreen::ruledClassReach(
    uint32_t raceId)
{
    return [this, raceId](const std::string &className, const std::string &skill)
    {
        return ruledSkillReach(className, raceId, skill).now;
    };
}

std::vector<std::pair<std::string, uint32_t>> NewGameScreen::creationSkillMatrixLines(const Character &character)
{
    std::vector<std::pair<std::string, uint32_t>> lines;

    if (m_pGameData == nullptr)
    {
        return lines;
    }

    std::array<std::string, 5> skillsByCap;
    bool promoted = false;

    for (const std::string &skill : allCanonicalSkillNames())
    {
        if (skill == "Blaster" || isTaughtOnlySkill(skill))
        {
            continue;
        }

        const auto [start, best] = ruledSkillReach(character.className, character.raceId, skill);

        if (best == SkillMastery::None)
        {
            continue;
        }

        std::string &names = skillsByCap[size_t(best)];
        names += (names.empty() ? "" : ", ") + Engine::localize(displaySkillName(skill)) + (best > start ? "*" : "");
        promoted = promoted || best > start;
    }

    for (const SkillMastery mastery :
         {SkillMastery::Grandmaster, SkillMastery::Master, SkillMastery::Expert, SkillMastery::Normal})
    {
        if (!skillsByCap[size_t(mastery)].empty())
        {
            lines.emplace_back(Engine::tr("{mastery}: {skills}",
                                   {{"mastery", Engine::tr(masteryDisplayName(mastery))},
                                    {"skills", skillsByCap[size_t(mastery)]}}),
                               0xffffffffu);
        }
    }

    if (promoted)
    {
        lines.emplace_back(Engine::tr("* after a promotion"), GameplayUiSkin::Low);
    }

    return lines;
}

std::optional<MenuScreenBase::TexturePixelsBgra> NewGameScreen::buildCreationPreviewDollPixels(
    const CharacterDollEntry &entry,
    const CharacterDollTypeEntry *pDollType)
{
    const std::optional<TexturePixelsBgra> background = texturePixelsBgra(entry.backgroundAsset);

    if (!background.has_value()
        || background->physicalWidth <= 0
        || background->physicalHeight <= 0
        || background->logicalWidth <= 0
        || background->logicalHeight <= 0)
    {
        return std::nullopt;
    }

    TexturePixelsBgra composite = *background;
    const float physicalScaleX =
        static_cast<float>(composite.physicalWidth) / static_cast<float>(std::max(1, composite.logicalWidth));
    const float physicalScaleY =
        static_cast<float>(composite.physicalHeight) / static_cast<float>(std::max(1, composite.logicalHeight));
    const auto compositeLayer =
        [this, &composite, physicalScaleX, physicalScaleY](
            const std::string &assetName,
            int logicalX,
            int logicalY)
        {
            if (assetName.empty() || assetName == "none" || assetName == "null")
            {
                return;
            }

            const std::optional<TexturePixelsBgra> layer = texturePixelsBgra(assetName);

            if (!layer.has_value()
                || layer->physicalWidth <= 0
                || layer->physicalHeight <= 0
                || layer->pixels.empty())
            {
                return;
            }

            const int targetX = static_cast<int>(std::lround(static_cast<float>(logicalX) * physicalScaleX));
            const int targetY = static_cast<int>(std::lround(static_cast<float>(logicalY) * physicalScaleY));

            for (int sourceY = 0; sourceY < layer->physicalHeight; ++sourceY)
            {
                const int destinationY = targetY + sourceY;

                if (destinationY < 0 || destinationY >= composite.physicalHeight)
                {
                    continue;
                }

                for (int sourceX = 0; sourceX < layer->physicalWidth; ++sourceX)
                {
                    const int destinationX = targetX + sourceX;

                    if (destinationX < 0 || destinationX >= composite.physicalWidth)
                    {
                        continue;
                    }

                    const size_t sourceOffset =
                        (static_cast<size_t>(sourceY) * static_cast<size_t>(layer->physicalWidth)
                         + static_cast<size_t>(sourceX)) * 4;
                    const uint8_t sourceAlpha = layer->pixels[sourceOffset + 3];

                    if (sourceAlpha == 0)
                    {
                        continue;
                    }

                    const size_t destinationOffset =
                        (static_cast<size_t>(destinationY) * static_cast<size_t>(composite.physicalWidth)
                         + static_cast<size_t>(destinationX)) * 4;

                    if (sourceAlpha == 255)
                    {
                        composite.pixels[destinationOffset + 0] = layer->pixels[sourceOffset + 0];
                        composite.pixels[destinationOffset + 1] = layer->pixels[sourceOffset + 1];
                        composite.pixels[destinationOffset + 2] = layer->pixels[sourceOffset + 2];
                        composite.pixels[destinationOffset + 3] = 255;
                        continue;
                    }

                    const uint32_t inverseAlpha = 255u - sourceAlpha;

                    for (size_t channel = 0; channel < 3; ++channel)
                    {
                        composite.pixels[destinationOffset + channel] = static_cast<uint8_t>(
                            (static_cast<uint32_t>(layer->pixels[sourceOffset + channel]) * sourceAlpha
                             + static_cast<uint32_t>(composite.pixels[destinationOffset + channel]) * inverseAlpha)
                            / 255u);
                    }

                    composite.pixels[destinationOffset + 3] = static_cast<uint8_t>(
                        std::min<uint32_t>(
                            255u,
                            sourceAlpha
                            + static_cast<uint32_t>(composite.pixels[destinationOffset + 3]) * inverseAlpha / 255u));
                }
            }
        };

    compositeLayer(entry.bodyAsset, entry.bodyOffsetX, entry.bodyOffsetY);

    if (pDollType != nullptr)
    {
        const CharacterDollLayout::HandLayer hand = CharacterDollLayout::restingLeftHand(entry, *pDollType, false);
        compositeLayer(hand.asset, hand.x, hand.y);
        compositeLayer(entry.rightHandOpenAsset, pDollType->rightHandOpenX, pDollType->rightHandOpenY);
    }

    return composite;
}

Character NewGameScreen::buildCharacter() const
{
    return buildCharacterFromState(m_state);
}

Character buildDebugGodLichCharacter(const GameDataRepository &gameData)
{
    Character character = {};
    character.voiceId = 0;
    character.birthYear = 1150;

    if (const CharacterDollEntry *pEntry = gameData.characterDollTable().getCharacter(DebugGodLichCharacterDataId))
    {
        character.portraitTextureName = portraitTextureNameForEntry(*pEntry);
        character.portraitPictureId = pEntry->id > 0 ? (pEntry->id - 1) : 0;
        character.sexId = pEntry->defaultSex;
        character.raceId = pEntry->raceId >= 0 ? static_cast<uint32_t>(pEntry->raceId) : 0;
        character.voiceId = int32_t(pEntry->defaultVoiceId);
    }

    gameData.mergedCharacterSelectionTable().applyRaceBaseResistances(character.raceId, character.baseResistances);
    applyDebugGodLichCharacter(
        character, &gameData.classMultiplierTable(), &gameData.itemTable(), &gameData.spellTable());
    return character;
}

Character NewGameScreen::buildCharacterFromState(const CreationState &state) const
{
    if (isGodLichState(state) && m_pGameData != nullptr)
    {
        return buildDebugGodLichCharacter(*m_pGameData);
    }

    Character character = {};
    const CreationCandidate &candidate = candidateForState(state);
    const CharacterDollEntry *pEntry = characterEntryForState(state);

    character.name = trimCopy(state.name);
    character.className = classNameForState(state);
    character.role = displayClassName(character.className);
    character.characterDataId = candidate.characterDataId;
    character.voiceId = state.selectedVoiceId;
    character.birthYear = 1150;
    character.level = 1;
    character.skillPoints = 0;
    character.might = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Might)]);
    character.intellect = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Intellect)]);
    character.personality = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Personality)]);
    character.endurance = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Endurance)]);
    character.accuracy = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Accuracy)]);
    character.speed = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Speed)]);
    character.luck = static_cast<uint32_t>(state.currentStats[static_cast<size_t>(StatId::Luck)]);

    if (pEntry != nullptr)
    {
        character.portraitTextureName = portraitTextureNameForEntry(*pEntry);
        character.portraitPictureId = pEntry->id > 0 ? (pEntry->id - 1) : 0;
        character.sexId = pEntry->defaultSex;
        character.raceId = pEntry->raceId >= 0 ? static_cast<uint32_t>(pEntry->raceId) : 0;
    }

    if (m_pGameData != nullptr)
    {
        m_pGameData->mergedCharacterSelectionTable().applyRaceBaseResistances(
            character.raceId, character.baseResistances);
    }

    for (const std::string &skillName : state.defaultSkills)
    {
        character.skills[skillName] = {skillName, 1, SkillMastery::Normal};
    }

    for (const std::string &skillName : state.selectedOptionalSkills)
    {
        character.skills[skillName] = {skillName, 1, SkillMastery::Normal};
    }

    GameMechanics::refreshCharacterBaseResources(
        character,
        true,
        m_pGameData != nullptr ? &m_pGameData->classMultiplierTable() : nullptr);

    if (isGodLichState(state))
    {
        applyDebugGodLichCharacter(character, nullptr, nullptr, nullptr);
    }

    return character;
}

std::vector<Character> NewGameScreen::buildPartyCharacters() const
{
    if (isGodLichSelected())
    {
        return {buildCharacterFromState(m_state)};
    }

    std::vector<Character> characters;
    const size_t count = std::min<size_t>(m_partySize, m_partyStates.size());
    characters.reserve(count);

    for (size_t slotIndex = 0; slotIndex < count; ++slotIndex)
    {
        characters.push_back(buildCharacterFromState(m_partyStates[slotIndex]));
    }

    return characters;
}

void NewGameScreen::confirmCreation()
{
    endNameEditing(true);
    saveActivePartyState();
    const bool godLichParty = isGodLichSelected();

    for (size_t slotIndex = 0; !godLichParty && slotIndex < m_partySize; ++slotIndex)
    {
        if (!m_partyStates[slotIndex].lostClassName.empty() || m_partyStates[slotIndex].lostPortrait)
        {
            switchActivePartySlot(slotIndex);
            return;
        }

        if (trimCopy(m_partyStates[slotIndex].name).empty())
        {
            switchActivePartySlot(slotIndex);
            m_state.statusMessage = Engine::tr("Character name cannot be empty.");
            return;
        }
    }

    if (!godLichParty && !m_allowIncompleteCharacterCreation)
    {
        for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
        {
            const CreationState &state = m_partyStates[slotIndex];

            if (bonusPoolForState(state) > 0)
            {
                switchActivePartySlot(slotIndex);
                showCreationCompletionError();
                return;
            }

            const size_t requiredSkillCount = std::min(state.skillPickCount, state.optionalSkills.size());

            if (state.selectedOptionalSkills.size() < requiredSkillCount)
            {
                switchActivePartySlot(slotIndex);
                showCreationCompletionError();
                return;
            }
        }
    }

    if (m_continueAction)
    {
        const std::vector<Character> characters = buildPartyCharacters();
        GAMEPLAY_DEBUG_TRACE(
            "new_game_party_created continent_id=" + std::to_string(m_selectedContinent.id)
            + " continent_key=\"" + m_selectedContinent.key + "\""
            + " continent_name=\"" + m_selectedContinent.name + "\""
            + " member_count=" + std::to_string(characters.size()));

        for (size_t memberIndex = 0; memberIndex < characters.size(); ++memberIndex)
        {
            const Character &member = characters[memberIndex];
            GAMEPLAY_DEBUG_TRACE(
                "new_game_party_member member_index=" + std::to_string(memberIndex)
                + " name=\"" + member.name + "\""
                + " class=\"" + member.className + "\""
                + " role=\"" + member.role + "\""
                + " race_id=" + std::to_string(member.raceId)
                + " sex_id=" + std::to_string(member.sexId)
                + " portrait_id=" + std::to_string(member.portraitPictureId)
                + " voice_id=" + std::to_string(member.voiceId)
                + " might=" + std::to_string(member.might)
                + " intellect=" + std::to_string(member.intellect)
                + " personality=" + std::to_string(member.personality)
                + " endurance=" + std::to_string(member.endurance)
                + " accuracy=" + std::to_string(member.accuracy)
                + " speed=" + std::to_string(member.speed)
                + " luck=" + std::to_string(member.luck));

            std::vector<std::pair<std::string, CharacterSkill>> skills(member.skills.begin(), member.skills.end());
            std::sort(
                skills.begin(),
                skills.end(),
                [](const std::pair<std::string, CharacterSkill> &left,
                    const std::pair<std::string, CharacterSkill> &right)
                {
                    return left.first < right.first;
                });

            for (const auto &[skillName, skill] : skills)
            {
                GAMEPLAY_DEBUG_TRACE(
                    "new_game_party_skill member_index=" + std::to_string(memberIndex)
                    + " name=\"" + skillName + "\""
                    + " level=" + std::to_string(skill.level)
                    + " mastery=" + std::to_string(static_cast<uint32_t>(skill.mastery)));
            }
        }

        if (!godLichParty)
        {
            keepLastStart();
        }

        m_continueAction(characters, creationOptions());
    }
}

NewGameOptions NewGameScreen::creationOptions() const
{
    const bool godLichParty = isGodLichSelected();
    NewGameOptions options = {};
    options.continentId = m_selectedContinent.id;
    options.preserveDebugLoadout = godLichParty;
    options.ruleset = m_ruleset;
    options.ruleset.options.soloRun = soloRunChosen() && !godLichParty;
    options.loneHero = m_aloneStyle == AloneStyle::LoneHero && m_partySize == 1 && !godLichParty;
    return options;
}

void NewGameScreen::cancelCreation()
{
    endNameEditing(true);

    if (m_backAction)
    {
        m_backAction();
    }
}

void NewGameScreen::selectContinent(const std::string &continentKey)
{
    if (m_pGameData == nullptr)
    {
        return;
    }

    std::string rulesetError;

    // The data reloads under the ruleset, so preview rules built on the old tables go.
    m_pCreationRules.reset();

    if (m_activateRulesetAction && !m_activateRulesetAction(m_ruleset, rulesetError))
    {
        std::cerr << "New game: " << rulesetError << '\n';
        // Without a word the click would only seem to stop the music (a Discord report after 3.15).
        confirm(Engine::tr("The {ruleset} ruleset could not be loaded",
                           {{"ruleset", Engine::localize(chosenRulesetDefinition().name)}}),
                Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
        return;
    }

    const MergedCharacterSelectionTable &selectionTable = m_pGameData->mergedCharacterSelectionTable();
    const MergedCharacterSelectionContinent *pContinent = findNewGameContinent(selectionTable, continentKey);

    if (pContinent == nullptr)
    {
        return;
    }

    m_selectedContinent = {
        .id = pContinent->id,
        .key = pContinent->key,
        .name = pContinent->name,
    };
    GAMEPLAY_DEBUG_TRACE(
        "new_game_continent_selected continent_id=" + std::to_string(m_selectedContinent.id)
        + " continent_key=\"" + m_selectedContinent.key + "\""
        + " continent_name=\"" + m_selectedContinent.name + "\"");
    m_stage = FlowStage::CharacterCreation;
    m_characterCreationInitialized = false;
    initializeCharacterCreationForSelectedContinent();
}

namespace
{
// Rules panel geometry in canvas units: the mockup's 1600x900 pixels divided by 1.875
// (level_generation/ui/ruleset_choice_20261023/).
constexpr float RulesPixel = 1 / 1.875f;
constexpr float RulesRowPitch = 50 * RulesPixel;
constexpr float RulesSectionGap = 26 * RulesPixel;
constexpr uint32_t RulesSelectedText = 0xffaedff5u;
constexpr uint32_t RulesWarningText = 0xff8aa9e6u;
constexpr uint32_t RulesDisabledText = 0xff6b777au;
constexpr uint32_t RulesDetailFill = 0x1861abbbu;
constexpr uint32_t RulesDetailEdge = 0xff6396acu;
constexpr uint32_t RulesDivider = 0x2b648680u;
constexpr uint32_t SwitchFill = 0x8c14160bu;
constexpr uint32_t SwitchOutline = 0xff5f818cu;
constexpr std::string_view ContinentHint = Engine::trNoop("Choose a continent to create your party.");

// Headings in capitals, after the lookup: every letter, not only ASCII ones.
std::string upperCopy(const std::string &text)
{
    return Engine::Utf8::upper(text);
}

// "Hell difficulty · Free progression", or the short "Hell · Free · Doom · Randomizer" when more is chosen.
std::string rulesetOptionsSummary(const RulesetOptions &options)
{
    const std::string difficulty = Engine::tr(rulesetDifficultyName(options.difficulty));
    const std::string progression = Engine::tr(rulesetProgressionName(options.progression));
    if (options.challengeMode == RulesetChallengeMode::None && !options.randomizer)
    {
        return Engine::tr("{difficulty} difficulty · {progression} progression",
                          {{"difficulty", difficulty}, {"progression", progression}});
    }
    std::string summary = difficulty + " · " + progression;
    if (options.challengeMode != RulesetChallengeMode::None)
    {
        summary += " · " + Engine::tr(rulesetChallengeModeName(options.challengeMode));
    }
    if (options.randomizer)
    {
        summary += " · " + Engine::tr("Randomizer");
    }
    return summary;
}
} // namespace

std::string NewGameScreen::rulesLine(const RulesetSelection &ruleset, const std::string &fallbackName) const
{
    const auto definition = std::find_if(m_rulesets.begin(), m_rulesets.end(),
        [&ruleset](const RulesetDefinition &candidate) { return candidate.id == ruleset.id; });
    const std::string name = Engine::localizeKnown(definition != m_rulesets.end() ? definition->name : fallbackName);
    return ruleset.isStandard() ? name : name + " · " + rulesetOptionsSummary(ruleset.options);
}

void NewGameScreen::loadRulesets()
{
    std::string error;
    if (!loadAvailableRulesets(assetFileSystem(), m_rulesets, error))
    {
        std::cerr << "New game: " << error << '\n';
        m_rulesets = {standardRulesetDefinition()};
    }
    const bool installed = std::any_of(m_rulesets.begin(), m_rulesets.end(),
                                       [this](const RulesetDefinition &ruleset) { return ruleset.id == m_ruleset.id; });
    if (!installed)
    {
        m_ruleset = {};
    }
}

const RulesetDefinition &NewGameScreen::chosenRulesetDefinition() const
{
    for (const RulesetDefinition &ruleset : m_rulesets)
    {
        if (ruleset.id == m_ruleset.id)
        {
            return ruleset;
        }
    }
    static const RulesetDefinition Standard = standardRulesetDefinition();
    return Standard;
}

std::optional<size_t> NewGameScreen::drawSegmentedSwitch(const std::string &id, const Rect &frame,
                                                         const std::vector<std::string> &labels, size_t selected,
                                                         bool enabled)
{
    drawSolidRect(frame, SwitchFill);
    outline(frame, SwitchOutline);
    const float inset = 3 * RulesPixel * designScale();
    const float gap = 2 * RulesPixel * designScale();
    const float count = float(labels.size());
    const float width = (frame.width - 2 * inset - gap * (count - 1)) / count;
    std::optional<size_t> clicked;
    for (size_t index = 0; index < labels.size(); ++index)
    {
        const Rect tab{frame.x + inset + float(index) * (width + gap), frame.y + inset, width,
                       frame.height - 2 * inset};
        if (button(id + std::to_string(index), tab, "", "tab", enabled, index == selected))
        {
            clicked = index;
        }
        // One line that shrinks to fit, where button text would wrap a long name such as "Standard MMMerge".
        constexpr float LabelSize = 25 * RulesPixel;
        const float labelHeight = LabelSize * designScale();
        const uint32_t color = !enabled              ? RulesDisabledText
                               : index == selected   ? RulesSelectedText
                               : pointerInside(tab) ? 0xffa8d7ecu
                                                     : 0xffb2c1bfu;
        textInRect({tab.x + 6 * RulesPixel * designScale(), tab.y + (tab.height - labelHeight) / 2,
                    tab.width - 12 * RulesPixel * designScale(), labelHeight},
                   labels[index], "fondamento", LabelSize, color, true);
    }
    return clicked;
}

void NewGameScreen::switchRuleset(const RulesetDefinition &next)
{
    const DoomfallOptions doomfall = m_ruleset.options.doomfall;
    const AdventureScenario scenario = m_ruleset.options.scenario;
    m_rulesetOptions[m_ruleset.id] = m_ruleset.options;
    const auto stored = m_rulesetOptions.find(next.id);
    m_ruleset = {next.id, stored != m_rulesetOptions.end() ? stored->second : next.defaultOptions()};
    m_ruleset.options.doomfall = doomfall;
    m_ruleset.options.scenario = scenario;
}

void NewGameScreen::drawRulesetSwitch()
{
    if (m_rulesets.size() < 2)
    {
        label("ContinentSelectionFooterNote", Engine::tr(ContinentHint));
        return;
    }
    label("ContinentSelectionRulesetLabel", upperCopy(Engine::tr("Ruleset")));
    std::vector<std::string> names;
    size_t selected = 0;
    for (size_t index = 0; index < m_rulesets.size(); ++index)
    {
        // ruleset.yml texts are English; the shared catalogue translates them.
        names.push_back(Engine::localize(m_rulesets[index].name));
        selected = m_rulesets[index].id == m_ruleset.id ? index : selected;
    }
    const std::optional<size_t> clicked =
        drawSegmentedSwitch("ruleset", designRect("ContinentSelectionRulesetSwitch"), names, selected, true);
    if (clicked && m_rulesets[*clicked].id != m_ruleset.id)
    {
        switchRuleset(m_rulesets[*clicked]);
    }
    const RulesetDefinition &ruleset = chosenRulesetDefinition();
    const std::string summary =
        Engine::localize(ruleset.panel.summary.empty() ? ruleset.description : ruleset.panel.summary);
    // Standard has no options of its own.
    if (ruleset.isStandard())
    {
        label("ContinentSelectionRulesetSummary", summary);
        label("ContinentSelectionFooterNote", Engine::tr(ContinentHint));
        return;
    }
    label("ContinentSelectionRulesetOptions", rulesetOptionsSummary(m_ruleset.options));
    label("ContinentSelectionFooterNote", summary);
    if (action("ContinentSelectionRulesButton"))
    {
        m_rulesPage = RulesPage::Ruleset;
    }
}

MenuScreenBase::Rect NewGameScreen::rulesRect(const std::string &id, float y) const
{
    Rect rect = designRect(id);
    rect.y += (y - m_rulesScroll) * designScale();
    return rect;
}

float NewGameScreen::drawRulesText(const std::string &id, const std::string &text, float y, uint32_t color)
{
    if (text.empty())
    {
        return 0;
    }
    const UiLayoutManager::LayoutElement *pElement = m_designLayouts.findElement(id);
    const float size = fontHeight(pElement->fontName) * pElement->textScale;
    Rect rect = rulesRect(id, y);
    rect.height = textBlockHeight(text, pElement->fontName, size, rect.width);
    textInRect(rect, text, pElement->fontName, size, color ? color : pElement->textColorAbgr,
               pElement->textAlignX == UiLayoutManager::TextAlignX::Center);
    return rect.height / designScale();
}

float NewGameScreen::drawRulesSetting(const std::string &id, const std::string &name, const std::string &description,
                                      bool select, const std::string &value, bool enabled, bool last, float y,
                                      bool &activated)
{
    const float unit = designScale();
    const float padding = 8 * RulesPixel;
    const float top = y + padding;
    // The name, the description and a select's value come translated; a toggle's value is the English "On" or "Off".
    label("RulesetRulesSettingName", name, enabled ? 0 : RulesDisabledText, top - m_rulesScroll);
    if (select)
    {
        activated = selectBox(id, rulesRect("RulesetRulesSettingSelect", top), value, enabled);
    }
    else
    {
        const Rect rect = rulesRect("RulesetRulesSettingToggle", top);
        activated = button(id, rect, "", value == "On" ? "toggle_on" : "toggle_off", enabled);
        textInRect({rect.x + rect.width * 0.42f, rect.y, rect.width * 0.46f, rect.height},
                   value == "On" ? Engine::tr("On") : Engine::tr("Off"), "menu_lucida", 10,
                   enabled ? 0xffc6dfeau : RulesDisabledText, true);
    }
    float bottom = top + m_designLayouts.findElement("RulesetRulesSettingName")->height + 4 * RulesPixel;
    bottom += drawRulesText("RulesetRulesSettingDescription", description, bottom) + padding;
    if (!last)
    {
        const Rect column = rulesRect("RulesetRulesProgressionSwitch", bottom);
        drawSolidRect({column.x, column.y, column.width, std::max(1.0f, RulesPixel * unit)}, RulesDivider);
    }
    return bottom + RulesPixel;
}

namespace
{
std::string adventureScenarioDescription(AdventureScenario scenario)
{
    switch (scenario)
    {
    case AdventureScenario::Original:
        return Engine::tr("Explore the original campaigns of Enroth, Antagarich and Jadame. Towns and dungeons keep "
                          "the encounters of your chosen ruleset.");
    case AdventureScenario::RiseOfBaa:
        return Engine::tr("The Cult of Baa offers a cure for the plague in exchange for obedience. In MM6, MM7 and "
                          "MM8, its soldiers occupy towns and corrupted creatures roam the countryside.\n\n"
                          "Defeat the garrisons and contain each outbreak. Some of the infected rise again after "
                          "death.");
    case AdventureScenario::Kreegan:
        return Engine::tr("Play Enroth as the Kreegans. A party of Brutes, Stalkers, Tenders and Invokers wakes at "
                          "Ashfall before the Hive and answers to the Queen's hive mind.\n\n"
                          "Break the fortified human cities and take their keys. Enroth only.");
    }
    return {};
}
} // namespace

void NewGameScreen::drawAdventureScenarios()
{
    const float unit = designScale();
    Rect row = rulesRect("RulesetRulesScrollViewport", 8);
    row.width -= 18 * unit; // Leave the scrollbar clear.
    row.height = 32 * unit;
    // Mandate of the Hive (AdventureScenario::Kreegan) is not offered yet: only two of its six cities are built.
    // Test scenarios and --scenario still select it; adding it here offers it again.
    constexpr std::array<AdventureScenario, 2> Scenarios = {AdventureScenario::Original, AdventureScenario::RiseOfBaa};
    std::vector<std::string> names;
    std::vector<std::string> descriptions;
    size_t current = 0;
    for (size_t index = 0; index < Scenarios.size(); ++index)
    {
        names.push_back(Engine::tr(adventureScenarioName(Scenarios[index])));
        descriptions.push_back(adventureScenarioDescription(Scenarios[index]));
        if (Scenarios[index] == m_rulesDraft.scenario)
        {
            current = index;
        }
    }
    const std::optional<size_t> clicked = drawSegmentedSwitch("scenario", row, names, current, true);
    if (clicked)
    {
        m_rulesDraft.scenario = Scenarios[*clicked];
        current = *clicked;
    }

    const float padding = 12 * unit;
    const float cardWidth = row.width / float(Scenarios.size());
    const float width = cardWidth - 2 * padding;
    constexpr float FontSize = 12;
    float height = 0;
    for (const std::string &description : descriptions)
    {
        height = std::max(height, textBlockHeight(description, "menu_lucida", FontSize, width));
    }
    row.y += row.height + 4 * unit;
    for (size_t index = 0; index < descriptions.size(); ++index)
    {
        const bool selected = index == current;
        const Rect card{row.x + float(index) * cardWidth, row.y, cardWidth, height + 2 * padding};
        if (selected)
        {
            drawSolidRect(card, RulesDetailFill);
            drawSolidRect({card.x, card.y, 2 * RulesPixel * unit, card.height}, RulesDetailEdge);
        }
        textInRect({card.x + padding, card.y + padding, width, height}, descriptions[index], "menu_lucida",
                   FontSize, selected ? RulesSelectedText : 0xffb2c1bfu, false);
    }
    row.y += height + 2 * padding;
    drawSolidRect({row.x, row.y, row.width, std::max(1.0f, RulesPixel * unit)}, RulesDivider);
    row.y += padding;
    const std::string note = Engine::tr("Both scenarios keep the main quests, teachers, shops and travel routes. "
                                        "Other worlds are unchanged.");
    row.height = textBlockHeight(note, "menu_arrus", 14, row.width);
    textInRect(row, note, "menu_arrus", 14, RulesSelectedText, true);
    m_rulesContentHeight = (row.y + row.height - designRect("RulesetRulesScrollViewport").y) / unit + m_rulesScroll + 8;
}

void NewGameScreen::drawDoomfall()
{
    DoomfallOptions &options = m_rulesDraft.doomfall;
    const float unit = designScale();
    float y = 8;
    const auto slider = [&](const std::string &id, const std::string &label, uint8_t &value, int count,
                            std::string_view (*name)(uint8_t))
    {
        const Rect row = rulesRect("RulesetRulesDetail", y);
        const Rect track{row.x + 6 * unit, row.y + 21 * unit, row.width - 12 * unit, 28 * unit};
        value = uint8_t(stepSlider(id, track, value, count));
        labelIn("RulesetRulesDetailTitle", {row.x, row.y, row.width / 2, 16 * unit}, label);
        textInRect({row.x + row.width / 2, row.y, row.width / 2, 16 * unit},
                   Engine::trc("doomfall", name(value)), "menu_arrus", 14, RulesSelectedText, true);
    };
    const auto describe = [&](const std::string &text, const std::string &warning = {})
    {
        float height = drawRulesText("RulesetRulesProgressionText", text, y + 4);
        height += drawRulesText("RulesetRulesProgressionText", warning, y + 4 + height, RulesWarningText);
        y += std::max(52.0f, height + 8);
        const Rect row = rulesRect("RulesetRulesDetail", y + 5);
        const Rect end = rulesRect("RulesetRulesProgressionSwitch", y);
        drawSolidRect({row.x, row.y, end.x + end.width - row.x, std::max(1.0f, RulesPixel * unit)}, RulesDivider);
        y += 14;
    };
    const auto percent = [](double factor) { return int(std::round(100 * factor)); };
    slider("doomfall-difficulty", Engine::tr("Monster difficulty"), options.difficulty, 7, doomfallDifficultyName);
    const DoomfallDifficultyFactors factors = options.factors();
    describe(Engine::tr("Health {hp}% · Damage {damage}%\nSpeed {speed}% · Spell skill {spell}%\n"
                        "Kill XP +{xp}% · Loot upgrade chance {loot}%",
                        {{"hp", percent(factors.health)}, {"damage", percent(factors.damage)},
                         {"speed", percent(factors.speed)}, {"spell", percent(factors.spell)},
                         {"xp", factors.killXpBonusPercent}, {"loot", factors.lootUpgradePercent}}));

    slider("doomfall-density", Engine::tr("Monster density"), options.density, 5, doomfallDensityName);
    describe(Engine::tr("Group size where space permits\nEncounters {encounters}% · Placed groups {placed}%",
                        {{"encounters", percent(options.encounterFactor())},
                         {"placed", percent(options.reserveFactor())}}),
             options.density >= 3 ? Engine::tr("High monster density can lower FPS.") : "");

    slider("doomfall-bosses", Engine::tr("Bosses"), options.bosses, 5, doomfallBossesName);
    describe(m_ruleset.isStandard()
                 ? Engine::tr("Give some enemies Doomfall boss powers. Elite bosses have several.")
                 : Engine::tr("Adjust the number of bosses. Off keeps MAW's own boss rules."));

    const Rect row = rulesRect("RulesetRulesDetail", y);
    const Rect toggle{row.x + row.width - 74 * unit, row.y, 68 * unit, 28 * unit};
    labelIn("RulesetRulesDetailTitle", {row.x, row.y, row.width - 80 * unit, toggle.height},
            Engine::tr("Scale XP and gold with density"));
    if (button("doomfall-rewards", toggle, "", options.densityRewards ? "toggle_on" : "toggle_off"))
    {
        options.densityRewards = !options.densityRewards;
    }
    textInRect({toggle.x + toggle.width * 0.42f, toggle.y, toggle.width * 0.46f, toggle.height},
               options.densityRewards ? Engine::tr("On") : Engine::tr("Off"),
               "menu_lucida", 12, RulesSelectedText, true);
    const std::string rewards = Engine::tr("With these settings, kills grant {xp}% XP and {gold}% gold.",
        {{"xp", percent(options.killExperienceFactor())}, {"gold", percent(options.rewardFactor())}});
    m_rulesContentHeight = y + std::max(28.0f, drawRulesText("RulesetRulesProgressionText", rewards, y)) + 8;
}

void NewGameScreen::drawRulesPanel()
{
    const RulesetDefinition &ruleset = chosenRulesetDefinition();
    const RulesetChoices &choices = ruleset.choices;
    const RulesetPanelText &panel = ruleset.panel;
    RulesetOptions &draft = m_rulesDraft;
    loadDesign("gameplay/ruleset_rules");
    beginDesign("RulesetRules");
    drawDesign();
    const bool doomfall = m_rulesPage == RulesPage::Doomfall;
    const bool scenario = m_rulesPage == RulesPage::Scenario;
    label("RulesetRulesTitle", scenario ? Engine::tr("Adventure scenario")
                                   : doomfall ? Engine::tr("Doomfall") : panel.title.empty()
                                   ? Engine::tr("{ruleset} Rules", {{"ruleset", Engine::localize(ruleset.name)}})
                                   : Engine::localize(panel.title));
    label("RulesetRulesStep", Engine::localize(doomfall || scenario ? ruleset.name : panel.subtitle));

    // A quiet link to the ruleset's player's guide, when it has one.
    if (m_rulesPage == RulesPage::Ruleset && !ruleset.guideUrl.empty())
    {
        const Rect guideRect = designRect("RulesetRulesGuideLink");
        const bool hovered = !modalOpen() && pointerInside(guideRect);
        label("RulesetRulesGuideLink", Engine::tr("Player's guide"), hovered ? 0xffc8e6f2u : 0xff91c3d9u);

        if (hovered && leftMouseJustPressed())
        {
            SDL_OpenURL(ruleset.guideUrl.c_str());
        }
    }

    const std::string challengeName = Engine::tr(rulesetChallengeModeName(draft.challengeMode));
    // Doom, Road to Insanity and Beyond Madness set the difficulty; Austerity keeps the chosen one.
    const bool challengeDifficulty = rulesetChallengeModeDifficulty(draft.challengeMode).has_value();
    label("RulesetRulesNote",
          doomfall && !draft.difficultyLocked() && draft.challengeMode == RulesetChallengeMode::None
              ? Engine::tr("Change future encounters in Settings under Gameplay.")
          : doomfall || scenario || choices.difficulties.empty() ? Engine::tr("Chosen once for the whole adventure.")
          : challengeDifficulty
              ? Engine::tr("{challenge} sets the difficulty for the whole adventure; preferences can change.",
                           {{"challenge", challengeName}})
          : draft.difficultyLocked()
              ? Engine::tr("{difficulty} cannot be lowered later; progression and preferences can change.",
                           {{"difficulty", Engine::tr(rulesetDifficultyName(draft.difficulty))}})
              : Engine::tr("Difficulty, progression and preferences can change during play."));
    if (action("RulesetRulesBackButton") || (m_escapePressed && !modalOpen()))
    {
        m_escapePressed = false;
        m_rulesPage = RulesPage::Closed;
        return;
    }
    if (action("RulesetRulesDefaultsButton"))
    {
        if (scenario)
        {
            draft.scenario = AdventureScenario::Original;
        }
        else if (doomfall)
        {
            draft.doomfall = {};
        }
        else
        {
            draft = ruleset.defaultOptions();
            draft.doomfall = m_ruleset.options.doomfall;
            draft.scenario = m_ruleset.options.scenario;
        }
    }
    if (action("RulesetRulesApplyButton", ruleset.offers(draft), scenario ? Engine::tr("Use This Scenario") : ""))
    {
        m_ruleset.options = draft;
        m_rulesetOptions[ruleset.id] = draft;
        m_rulesPage = RulesPage::Closed;
        return;
    }

    const float unit = designScale();
    const Rect viewport = designRect("RulesetRulesScrollViewport");
    scrollViewport(viewport, m_rulesContentHeight, m_rulesScroll);
    setDesignClip(viewport);
    if (scenario)
    {
        drawAdventureScenarios();
        setDesignClip(std::nullopt);
        return;
    }
    if (doomfall)
    {
        drawDoomfall();
        setDesignClip(std::nullopt);
        return;
    }

    // Left column: the difficulty table, the chosen level's rules and the credits. A ruleset without difficulties
    // (Standard) shows its summary there instead.
    const bool difficulties = !choices.difficulties.empty();
    if (difficulties)
    {
        label("RulesetRulesDifficultyLabel", upperCopy(Engine::tr("Difficulty")), 0, -m_rulesScroll);
        label("RulesetRulesDifficultyNote",
              challengeDifficulty ? Engine::tr("Fixed by {challenge}", {{"challenge", challengeName}}) : "", 0,
              -m_rulesScroll);
        label("RulesetRulesColumnLevel", upperCopy(Engine::tr("Level")), 0, -m_rulesScroll);
        std::vector<Rect> columns;
        for (size_t column = 0; column < panel.difficultyColumns.size(); ++column)
        {
            const std::string id = "RulesetRulesColumn" + std::to_string(column);
            if (m_designLayouts.findElement(id) == nullptr)
            {
                break;
            }
            label(id, upperCopy(Engine::localize(panel.difficultyColumns[column])), 0, -m_rulesScroll);
            columns.push_back(designRect(id));
        }
        const UiLayoutManager::LayoutElement *pValue = m_designLayouts.findElement("RulesetRulesRowValue");
        const float valueSize = fontHeight(pValue->fontName) * pValue->textScale;
        for (size_t index = 0; index < choices.difficulties.size(); ++index)
        {
            const RulesetDifficulty difficulty = choices.difficulties[index];
            const float y = float(index) * RulesRowPitch;
            const bool selected = draft.difficulty == difficulty;
            const Rect row = rulesRect("RulesetRulesRow", y);
            if (button("difficulty-" + std::string(rulesetDifficultyId(difficulty)), row, "", "save_row",
                       !challengeDifficulty, selected))
            {
                draft.difficulty = difficulty;
            }
            const uint32_t color = selected ? RulesSelectedText : 0;
            label("RulesetRulesRowName", Engine::tr(rulesetDifficultyName(difficulty)), color, y - m_rulesScroll);
            const auto text = panel.difficulties.find(difficulty);
            for (size_t column = 0; text != panel.difficulties.end() && column < columns.size()
                                    && column < text->second.values.size();
                 ++column)
            {
                textInRect({columns[column].x, row.y, columns[column].width, row.height},
                           Engine::localize(text->second.values[column]),
                           pValue->fontName, valueSize, color ? color : pValue->textColorAbgr, true);
            }
            RulesetOptions probe;
            probe.difficulty = difficulty;
            label("RulesetRulesRowMark",
                  difficulty == choices.defaultDifficulty ? Engine::tr("default")
                  : probe.difficultyLocked()             ? Engine::tr("locks")
                                                         : "",
                  selected ? RulesSelectedText : 0, y - m_rulesScroll);
        }
    }
    const UiLayoutManager::LayoutElement *pRow = m_designLayouts.findElement("RulesetRulesRow");
    const size_t rowCount = std::max<size_t>(1, choices.difficulties.size());
    const float detailY =
        difficulties ? pRow->gapY + float(rowCount - 1) * RulesRowPitch + pRow->height + 6 * RulesPixel : 8 * RulesPixel;
    const auto detail = panel.difficulties.find(draft.difficulty);
    const std::string description = difficulties
        ? Engine::localize(detail != panel.difficulties.end() ? detail->second.description : "")
        : Engine::localize(panel.summary.empty() ? ruleset.description : panel.summary);
    const std::string warning = Engine::localize(detail != panel.difficulties.end() ? detail->second.warning : "");
    const UiLayoutManager::LayoutElement *pDetailText = m_designLayouts.findElement("RulesetRulesDetailText");
    const float detailSize = fontHeight(pDetailText->fontName) * pDetailText->textScale;
    const float detailWidth = pDetailText->width * unit;
    float detailTextHeight = textBlockHeight(description, pDetailText->fontName, detailSize, detailWidth) / unit;
    if (!warning.empty())
    {
        detailTextHeight +=
            4 * RulesPixel + textBlockHeight(warning, pDetailText->fontName, detailSize, detailWidth) / unit;
    }
    const float detailHeight = std::max(m_designLayouts.findElement("RulesetRulesDetail")->height,
                                        pDetailText->gapY + detailTextHeight + 12 * RulesPixel);
    Rect box = rulesRect("RulesetRulesDetail", detailY);
    box.height = detailHeight * unit;
    drawSolidRect(box, RulesDetailFill);
    drawSolidRect({box.x, box.y, 2 * RulesPixel * unit, box.height}, RulesDetailEdge);
    label("RulesetRulesDetailTitle",
          difficulties ? Engine::tr(rulesetDifficultyName(draft.difficulty)) : Engine::localize(ruleset.name), 0,
          detailY - m_rulesScroll);
    const float descriptionHeight = drawRulesText("RulesetRulesDetailText", description, detailY);
    drawRulesText("RulesetRulesDetailText", warning, detailY + descriptionHeight + 4 * RulesPixel, RulesWarningText);
    std::string credits;
    for (const std::string &credit : ruleset.credits)
    {
        credits += (credits.empty() ? "" : "; ") + Engine::localize(credit);
    }
    if (!credits.empty())
    {
        credits = Engine::tr("Credits: {credits}", {{"credits", credits}});
    }
    const float creditsY = detailY + detailHeight + 12 * RulesPixel;
    const float leftBottom = creditsY + drawRulesText("RulesetRulesCredits", credits, creditsY);

    // Right column: progression, the challenge and the preferences, one under another.
    const auto section = [this](const std::string &name, const std::string &note, float y)
    {
        label("RulesetRulesSectionLabel", upperCopy(name), 0, y - m_rulesScroll);
        label("RulesetRulesSectionNote", note, 0, y - m_rulesScroll);
        return y + 26 * RulesPixel;
    };
    float y = 8 * RulesPixel;
    const std::optional<RulesetProgression> forcedProgression = rulesetChallengeModeProgression(draft.challengeMode);
    if (!choices.progressions.empty())
    {
        y = section(Engine::tr("Progression"),
                    forcedProgression ? Engine::tr("Set by {challenge}", {{"challenge", challengeName}}) : "", y);
        std::vector<std::string> names;
        size_t selected = 0;
        for (size_t index = 0; index < choices.progressions.size(); ++index)
        {
            names.emplace_back(Engine::tr(rulesetProgressionName(choices.progressions[index])));
            selected = choices.progressions[index] == draft.progression ? index : selected;
        }
        const std::optional<size_t> clicked = drawSegmentedSwitch(
            "progression", rulesRect("RulesetRulesProgressionSwitch", y), names, selected, !forcedProgression);
        if (clicked)
        {
            draft.progression = choices.progressions[*clicked];
        }
        y += m_designLayouts.findElement("RulesetRulesProgressionSwitch")->height + 8 * RulesPixel;
        const auto text = panel.progressions.find(draft.progression);
        y += drawRulesText("RulesetRulesProgressionText",
                           Engine::localize(text != panel.progressions.end() ? text->second : ""), y);
        y += RulesSectionGap;
    }
    bool activated = false;
    if (!choices.challengeModes.empty())
    {
        const bool modes = choices.challengeModes.size() > 1;
        // With a context: the solo run has a talent of the same English name (a taunt), which reads differently
        // in some languages.
        y = section(Engine::trc("rules section", "Challenge"),
                    modes || choices.randomizer ? Engine::tr("Chosen once · fixed for the adventure")
                                                : Engine::tr("Coming in a later update"),
                    y);
        const auto text = panel.challengeModes.find(draft.challengeMode);
        y = drawRulesSetting("challenge", Engine::tr("Challenge mode"),
                             Engine::localize(text != panel.challengeModes.end() ? text->second : ""), true,
                             challengeName, modes, false, y, activated);
        if (activated)
        {
            std::vector<std::string> names;
            for (const RulesetChallengeMode mode : choices.challengeModes)
            {
                names.emplace_back(Engine::tr(rulesetChallengeModeName(mode)));
            }
            confirm(Engine::tr("Challenge Mode"), Engine::tr("Fixed for the whole adventure."), names,
                    [this, modes = choices.challengeModes, defaults = ruleset.defaultOptions()](int index)
                    {
                        if (index < 0)
                        {
                            return;
                        }
                        const RulesetChallengeMode previous = m_rulesDraft.challengeMode;
                        // A mode that forced the difficulty or progression gives back what the player had chosen
                        // (audit CHM-4).
                        if (!rulesetChallengeModeDifficulty(previous))
                        {
                            m_unforcedDifficulty = m_rulesDraft.difficulty;
                        }
                        if (!rulesetChallengeModeProgression(previous))
                        {
                            m_unforcedProgression = m_rulesDraft.progression;
                        }
                        m_rulesDraft.challengeMode = modes[size_t(index)];
                        m_rulesDraft.progression = rulesetChallengeModeProgression(m_rulesDraft.challengeMode)
                                                       .value_or(m_unforcedProgression.value_or(defaults.progression));
                        m_rulesDraft.difficulty = rulesetChallengeModeDifficulty(m_rulesDraft.challengeMode)
                                                      .value_or(m_unforcedDifficulty.value_or(defaults.difficulty));
                    },
                    true);
        }
        // A ruleset without a randomizer (MAW's is not ported) shows no row for it.
        if (choices.randomizer)
        {
            y = drawRulesSetting("randomizer", Engine::tr("Randomizer"), Engine::localize(panel.randomizer), false,
                                 draft.randomizer ? "On" : "Off", true, true, y, activated);
            if (activated)
            {
                draft.randomizer = !draft.randomizer;
            }
        }
        y += RulesSectionGap;
    }
    if (choices.preferences)
    {
        RulesetPreferences &preferences = draft.preferences;
        y = section(Engine::tr("Preferences"), Engine::tr("Change any time"), y);
        y = drawRulesSetting("homing", Engine::tr("Homing projectiles"),
                             Engine::tr("Your missiles follow their target."), false,
                             preferences.homingProjectiles ? "On" : "Off", true, false, y, activated);
        preferences.homingProjectiles = preferences.homingProjectiles != activated;
        y = drawRulesSetting("friendly-fire", Engine::tr("Friendly fire"),
                             Engine::tr("Your attacks and spells can hurt peaceful townsfolk and guards."), false,
                             preferences.friendlyFire ? "On" : "Off", true, false, y, activated);
        preferences.friendlyFire = preferences.friendlyFire != activated;
        y = drawRulesSetting("trainer-hints", Engine::tr("Trainer hints"),
                             Engine::tr("Skill popups name the nearest teacher of the next mastery."), false,
                             preferences.trainerHints ? "On" : "Off", true, false, y, activated);
        preferences.trainerHints = preferences.trainerHints != activated;
        y = drawRulesSetting("bow", Engine::tr("Bow"),
                             Engine::tr("Off: bows, crossbows and dragon breath do not shoot. A melee-only challenge."),
                             false,
                             preferences.bowDisabled ? "Off" : "On", true, false, y, activated);
        preferences.bowDisabled = preferences.bowDisabled != activated;
        // Disintegration happens only in Road to Insanity and Beyond Madness; it closes the list, as in the pause menu.
        const bool disintegration = draft.challengeMode == RulesetChallengeMode::RoadToInsanity
            || draft.challengeMode == RulesetChallengeMode::BeyondMadness;
        y = drawRulesSetting("loot-filter", Engine::tr("Loot filter"),
                             Engine::tr("Drops you would rather not carry turn into gold. The pause menu's Settings "
                                        "show what each preset filters."),
                             true, Engine::tr(rulesetLootFilterPresetName(preferences.lootFilter.preset)), true,
                             !disintegration, y, activated);
        if (activated)
        {
            // The presets; Custom rules are made in the game's Settings.
            std::vector<std::string> names;
            for (size_t index = 0; index < size_t(RulesetLootFilterPreset::Custom); ++index)
            {
                names.emplace_back(Engine::tr(rulesetLootFilterPresetName(RulesetLootFilterPreset(index))));
            }
            confirm(Engine::tr("Loot Filter"),
                    Engine::tr("Drops you would rather not carry turn into gold (40 % of their value)."), names,
                    [this](int index)
                    {
                        if (index >= 0)
                        {
                            m_rulesDraft.preferences.lootFilter = rulesetLootFilterWithPreset(
                                RulesetLootFilterPreset(index), m_rulesDraft.preferences.lootFilter.leaveOnGround,
                                m_rulesDraft.preferences.lootFilter.keepSkillBonuses);
                        }
                    },
                    true);
        }
        if (disintegration)
        {
            y = drawRulesSetting("disintegrate", Engine::tr("Disintegration"),
                                 Engine::tr("A companion slain far past death leaves the party for the Adventurer's "
                                            "Inn."),
                                 false,
                                 preferences.disintegration ? "On" : "Off", true, true, y, activated);
            preferences.disintegration = preferences.disintegration != activated;
        }
    }
    m_rulesContentHeight = std::max(leftBottom, y) + 16 * RulesPixel;
    setDesignClip(std::nullopt);
    drawConfirmation();
}

std::string NewGameScreen::continentCardCaption(const MergedCharacterSelectionContinent &continent)
{
    if (m_cardCaptionsScenario != m_ruleset.options.scenario)
    {
        m_cardCaptionsScenario = m_ruleset.options.scenario;
        m_scenarioCardCaptions.clear();

        if (m_ruleset.options.scenario != AdventureScenario::Original)
        {
            std::string error;
            const std::optional<LayerDefinition> layer = loadLayerDefinition(
                assetFileSystem(), std::string(adventureScenarioId(m_ruleset.options.scenario)), error);

            if (layer)
            {
                m_scenarioCardCaptions = layer->cardCaptions;
            }
        }
    }

    const auto caption = m_scenarioCardCaptions.find(continent.key);
    return caption != m_scenarioCardCaptions.end() ? caption->second : continent.cardCaption;
}

bool NewGameScreen::continentOffered(const std::string &continentKey) const
{
    return continentOffered(continentKey, m_ruleset);
}

bool NewGameScreen::continentOffered(const std::string &continentKey, const RulesetSelection &ruleset) const
{
    if (m_pGameData == nullptr)
    {
        return false;
    }

    const MergedCharacterSelectionContinent *pContinent =
        findNewGameContinent(m_pGameData->mergedCharacterSelectionTable(), continentKey);
    const MergedContinentSettingEntry *pSetting =
        pContinent != nullptr ? m_pGameData->mergedContinentSettingTable().findById(pContinent->id) : nullptr;

    if (pSetting == nullptr || trimCopy(pSetting->deathMap1).empty())
    {
        return false;
    }

    // A scenario played on one continent (Mandate of the Hive: Enroth) leaves the other cards greyed out.
    const std::string_view scenarioContinent = adventureScenarioContinent(ruleset.options.scenario);
    if (!scenarioContinent.empty() && scenarioContinent != continentKey)
    {
        return false;
    }

    std::string startMap = trimCopy(pSetting->deathMap1);
    std::transform(startMap.begin(), startMap.end(), startMap.begin(),
                   [](unsigned char character) { return char(std::tolower(character)); });
    // A continent of a world this installation lacks (Chedian without MM9), or one the chosen ruleset does not play in
    // (MAW's `worlds`), stays on screen, greyed out.
    const MapStatsEntry *pMap = m_pGameData->mapStats().findByFileName(startMap);
    const auto rulesetIt = std::find_if(m_rulesets.begin(), m_rulesets.end(),
                                        [&ruleset](const RulesetDefinition &candidate)
                                        { return candidate.id == ruleset.id; });
    return pMap != nullptr && isWorldPackageMounted(assetFileSystem(), pMap->worldId)
        && assetFileSystem().exists("worlds/" + pMap->worldId + "/maps/" + startMap)
        && (rulesetIt == m_rulesets.end() || rulesetIt->supportsWorld(pMap->worldId));
}

void NewGameScreen::drawContinentSelection(float deltaSeconds)
{
    static_cast<void>(deltaSeconds);
    if (m_rulesPage != RulesPage::Closed)
    {
        drawRulesPanel();
        return;
    }
    loadDesign("gameplay/continent_selection");
    beginDesign("ContinentSelection");
    const bool offerStarts = !m_starts.empty() && !m_comingStart;

    if (offerStarts)
    {
        hideDesignElement("ContinentSelectionStep");
    }

    drawDesign();

    if (offerStarts && action("ContinentSelectionSavedStartsButton"))
    {
        openSavedStarts();
        return;
    }

    if (m_comingStart && drawComingStart())
    {
        // The cards move back under the pointer: nothing else is read from this click.
        m_comingStart.reset();
        return;
    }

    // Escape closes an open message (drawConfirmation), not the screen.
    if (modalOpen())
    {
        m_escapePressed = false;
    }
    drawRulesetSwitch();
    std::string chosenContinent;
    // A card for each new-game continent with a card (character_selection.yml and the worlds' own), by its order:
    // copies of the layout's card template spread evenly over the card band, shrunk alike when they do not fit.
    std::vector<const MergedCharacterSelectionContinent *> cards;
    if (m_pGameData != nullptr)
    {
        for (const MergedCharacterSelectionContinent &continent :
             m_pGameData->mergedCharacterSelectionTable().continents())
        {
            if (continent.hasCard)
            {
                cards.push_back(&continent);
            }
        }
    }
    std::stable_sort(cards.begin(), cards.end(),
                     [](const MergedCharacterSelectionContinent *pLeft, const MergedCharacterSelectionContinent *pRight)
                     {
                         return pLeft->cardOrder < pRight->cardOrder;
                     });
    Rect band = designRect("ContinentSelectionCards");

    if (m_comingStart)
    {
        // Below the strip that says which party is coming.
        const float bottom = sheetRect(0, 745, 0, 0).y;
        band.y = sheetRect(0, 374, 0, 0).y;
        band.height = bottom - band.y;
    }

    const Rect card = designRect("ContinentSelectionCardButton");
    const float gap = designRect("ContinentSelectionCardGap").width;
    const float count = float(cards.size());
    const float rowWidth = count * card.width + std::max(0.0f, count - 1) * gap;
    const float cardScale = rowWidth > 0 ? std::min({1.0f, band.width / rowWidth, band.height / card.height}) : 1.0f;
    const float rowX = band.x + (band.width - rowWidth * cardScale) / 2;
    const float rowY = band.y + (band.height - card.height * cardScale) / 2;
    for (size_t index = 0; index < cards.size(); ++index)
    {
        const MergedCharacterSelectionContinent &continent = *cards[index];
        const float cardX = rowX + float(index) * (card.width + gap) * cardScale;
        // A template element's rect moved onto this card and scaled with it.
        const auto placed = [&](const std::string &id)
        {
            const Rect rect = designRect(id);
            return Rect{cardX + (rect.x - card.x) * cardScale, rowY + (rect.y - card.y) * cardScale,
                        rect.width * cardScale, rect.height * cardScale};
        };
        const bool available = continentOffered(continent.key);
        const Rect rect = placed("ContinentSelectionCardButton");
        if (button("ContinentSelection-" + continent.key, rect, "", "world_card", available,
                   available && pointerInside(rect)))
        {
            chosenContinent = continent.key;
        }
        // Cards draw their pictures and lettering above their blank selectable skin.
        // A card that cannot be chosen is dimmed: faded picture, grey lettering.
        drawTextureColor(continent.cardPicture, placed("ContinentSelectionCardIllustration"),
                         available ? 0xffffffffu : 0x70a0a0a0u);
        const uint32_t textColor = available ? 0 : RulesDisabledText;
        labelIn("ContinentSelectionCardName", placed("ContinentSelectionCardName"),
                Engine::localize(continent.cardTitle), textColor, cardScale);
        labelIn("ContinentSelectionCardGame", placed("ContinentSelectionCardGame"),
                Engine::localize(continent.cardSubtitle), textColor, cardScale);
        labelIn("ContinentSelectionCardStart", placed("ContinentSelectionCardStart"),
                Engine::localize(continentCardCaption(continent)), textColor, cardScale);
    }
    if (action("ContinentSelectionCancelButton") || m_escapePressed)
    {
        m_escapePressed = false;

        if (m_comingStart)
        {
            // Back to the list, with the rules as they were before the start was taken along.
            m_comingStart.reset();
            m_ruleset = m_rulesetBeforeChange;
            m_rulesetOptions = m_rulesetOptionsBeforeChange;
            m_stage = FlowStage::SavedStarts;
            return;
        }

        cancelCreation();
        return;
    }
    const std::string scenario = Engine::tr(adventureScenarioName(m_ruleset.options.scenario));
    if (action("ContinentSelectionScenarioButton", true, Engine::tr("Scenario · {name}", {{"name", scenario}})))
    {
        m_rulesPage = RulesPage::Scenario;
    }
    if (action("ContinentSelectionDoomfallButton", true,
               m_ruleset.options.doomfall.active() ? Engine::tr("Doomfall · On") : ""))
    {
        m_rulesPage = RulesPage::Doomfall;
    }
    if (m_rulesPage != RulesPage::Closed)
    {
        m_rulesDraft = m_ruleset.options;
        m_rulesScroll = 0;
        m_rulesContentHeight = 0;
    }
    if (!chosenContinent.empty())
    {
        if (m_comingStart)
        {
            const SavedStart start = *m_comingStart;
            openSavedStart(start, chosenContinent);
        }
        else
        {
            selectContinent(chosenContinent);
        }
    }
    drawConfirmation();
}

bool NewGameScreen::stateComplete(const CreationState &state) const
{
    return isGodLichState(state)
        || (!trimCopy(state.name).empty() && state.lostClassName.empty() && !state.lostPortrait
            && (m_allowIncompleteCharacterCreation
                || (bonusPoolForState(state) <= 0
                    && state.selectedOptionalSkills.size() >= requiredSkillCount(state))));
}

size_t NewGameScreen::requiredSkillCount(const CreationState &state) const
{
    return std::min(state.skillPickCount, state.optionalSkills.size());
}

std::array<RaceStatLine, CreationStatCount> NewGameScreen::raceStatLinesForState(const CreationState &state) const
{
    return raceStatLines(m_pGameData, candidateForState(state).raceName, state.baseStats);
}

CreationPartyMember NewGameScreen::creationPartyMember(const CreationState &state) const
{
    CreationPartyMember member;
    // A hero whose class is still to be chosen brings no skills to the party.
    member.className = state.lostClassName.empty() ? classNameForState(state) : std::string();
    member.raceId = candidateForState(state).raceId;
    member.fixedSkills = state.defaultSkills;
    member.optionalSkills = state.optionalSkills;
    member.chosenSkills = state.selectedOptionalSkills;
    return member;
}

std::vector<CreationPartyMember> NewGameScreen::creationPartyMembers() const
{
    std::vector<CreationPartyMember> members;

    for (size_t slotIndex = 0; slotIndex < std::min(m_partySize, m_partyStates.size()); ++slotIndex)
    {
        members.push_back(creationPartyMember(slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex]));
    }

    return members;
}

void NewGameScreen::chooseCandidateForActiveSlot(size_t candidateIndex)
{
    endNameEditing(true);
    const uint32_t previousClassId = m_state.selectedClassId;
    const std::string lostClassName = m_state.lostClassName;
    const std::string typedName = m_state.nameTyped ? m_state.name : std::string();
    resetStateForCandidate(candidateIndex);

    if (!typedName.empty())
    {
        m_state.name = typedName;
        m_state.nameEditBuffer = typedName;
        m_state.nameTyped = true;
    }

    // The new portrait keeps the class when its race offers it, like stepping through portraits did.
    if (!isGodLichSelected())
    {
        m_state.selectedClassId = classIdNear(previousClassId, selectedCandidate().availableClassIds, 1);

        // A class still waited for comes back with a portrait whose race offers it, and is waited for otherwise.
        if (!lostClassName.empty())
        {
            const std::optional<uint32_t> lostClassId = m_pGameData->classSkillTable().classIdForName(lostClassName);
            const std::vector<uint32_t> &offered = selectedCandidate().availableClassIds;

            if (lostClassId && std::find(offered.begin(), offered.end(), *lostClassId) != offered.end())
            {
                m_state.selectedClassId = *lostClassId;
            }
            else
            {
                m_state.lostClassName = lostClassName;
            }
        }

        refreshSkillChoices(false);
    }

    saveActivePartyState();
}

bool NewGameScreen::toggleOptionalSkillForSlot(size_t slotIndex, const std::string &skillName)
{
    if (slotIndex == m_activePartySlot)
    {
        return tryToggleOptionalSkill(skillName);
    }

    if (slotIndex >= m_partyStates.size())
    {
        return false;
    }

    // Another adventurer's choice (the party board) follows the same two-choice rule.
    std::swap(m_state, m_partyStates[slotIndex]);
    const bool toggled = tryToggleOptionalSkill(skillName);
    const std::string message = m_state.statusMessage;
    std::swap(m_state, m_partyStates[slotIndex]);
    m_state.statusMessage = message;
    return toggled;
}

void NewGameScreen::playCreationVoiceLine(int voiceId, SpeechId speech)
{
    if (m_pGameAudioSystem == nullptr)
    {
        return;
    }

    Character character = buildVoicePreviewCharacter();
    character.voiceId = voiceId;
    m_pGameAudioSystem->playSpeech(character, speech, 0, CharacterCreationVoicePreviewSpeakerKey);
}

void NewGameScreen::drawScreen(float deltaSeconds)
{
    if (m_stage == FlowStage::ContinentSelection)
    {
        drawContinentSelection(deltaSeconds);
        return;
    }

    if (m_stage == FlowStage::SavedStarts)
    {
        drawSavedStarts();
        return;
    }

    drawCharacterCreation(deltaSeconds);
}

} // namespace OpenYAMM::Game
