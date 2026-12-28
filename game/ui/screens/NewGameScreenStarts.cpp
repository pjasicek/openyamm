// Ready-made parties and saved starts of New Game (level_generation/ui/start_presets_20261227/README.md). Positions are
// the mockups' 1600x900 pixels.
#include "game/ui/screens/NewGameScreen.h"

#include "engine/Localization.h"
#include "engine/UserDataPaths.h"
#include "engine/Utf8Text.h"
#include "game/content/ContentModManifest.h"
#include "game/party/SkillData.h"
#include "game/ui/CalendarText.h"

#include <algorithm>
#include <ctime>
#include <iostream>
#include <iterator>
#include <system_error>
#include <utility>

namespace OpenYAMM::Game
{
namespace
{
constexpr uint32_t Ivory = 0xffbce0efu;
constexpr uint32_t BodyText = 0xffb0cad3u;
constexpr uint32_t MutedText = 0xffa9bbb9u;
constexpr uint32_t CaptionText = 0xff7f9793u;
constexpr uint32_t RaceText = 0xff85c1e3u;
constexpr uint32_t GainText = 0xff9addb9u;
constexpr uint32_t LowerText = 0xff98a9a7u;
constexpr uint32_t WarnText = 0xff5cb4f0u;
constexpr uint32_t PermanentText = 0xff6ab5e3u;
constexpr uint32_t ProblemText = 0xff869aeeu;
constexpr uint32_t Gold = 0xff74b2d1u;
constexpr uint32_t RowFill = 0xcc14150au;
constexpr uint32_t RowFillSelected = 0xd024343au;
constexpr uint32_t RowEdge = 0xff405556u;
constexpr uint32_t RowEdgeHover = 0xff5e8da2u;
constexpr uint32_t PortraitEdge = 0xff48676du;
constexpr uint32_t PortraitFill = 0xff10110au;
constexpr uint32_t Rule = 0x5577a4b5u;
constexpr uint32_t FadedIcon = 0x73ffffffu;
constexpr float SmallestWarning = 11;

std::string joined(const std::vector<std::string> &names)
{
    std::string text;

    for (const std::string &name : names)
    {
        text += (text.empty() ? "" : ", ") + name;
    }

    return text;
}

std::string shownClass(const std::string &className)
{
    std::string name = displayClassName(className);

    // A class of a ruleset whose tables are not loaded now (MAW's DeathKnight in the list) has only its id to show.
    if (name == className)
    {
        for (size_t index = name.size(); index-- > 1;)
        {
            if (name[index] >= 'A' && name[index] <= 'Z' && name[index - 1] >= 'a' && name[index - 1] <= 'z')
            {
                name.insert(index, " ");
            }
        }
    }

    return Engine::localize(name, "class");
}

std::string trimmed(const std::string &text)
{
    const size_t first = text.find_first_not_of(' ');
    return first == std::string::npos ? std::string() : text.substr(first, text.find_last_not_of(' ') - first + 1);
}

std::string startTitle(const SavedStart &start)
{
    return start.isLast() ? Engine::tr("Last start") : start.name;
}

// "Today", "Yesterday" or "27 December 2026".
std::string startDay(int64_t createdAt)
{
    const auto dayOf = [](std::time_t time)
    {
        const std::tm *pLocal = std::localtime(&time);
        return pLocal != nullptr ? *pLocal : std::tm{};
    };
    const std::time_t now = std::time(nullptr);
    const std::tm day = dayOf(std::time_t(createdAt));
    const std::tm today = dayOf(now);
    std::tm noon = today;
    noon.tm_hour = 12;
    noon.tm_mday -= 1;
    const std::tm yesterday = dayOf(std::mktime(&noon));
    const auto same = [&day](const std::tm &other)
    { return day.tm_year == other.tm_year && day.tm_yday == other.tm_yday; };
    return same(today) ? Engine::tr("Today")
        : same(yesterday) ? Engine::tr("Yesterday")
                          : formatCalendarDate(day.tm_mday, day.tm_mon + 1, day.tm_year + 1900);
}
}

void NewGameScreen::configureSavedStarts(std::filesystem::path folder, const std::vector<ContentModManifest> *pMods)
{
    m_startsFolder = std::move(folder);
    m_pStartMods = pMods;
}

const MergedCharacterSelectionContinent *NewGameScreen::findContinent(const std::string &key) const
{
    if (m_pGameData == nullptr)
    {
        return nullptr;
    }

    const std::vector<MergedCharacterSelectionContinent> &continents =
        m_pGameData->mergedCharacterSelectionTable().continents();
    const auto found = std::find_if(continents.begin(), continents.end(),
        [&key](const MergedCharacterSelectionContinent &continent) { return continent.key == key; });
    return found != continents.end() ? &*found : nullptr;
}

std::string NewGameScreen::continentShortName(const std::string &key, const std::string &fallback) const
{
    const MergedCharacterSelectionContinent *pContinent = findContinent(key);

    if (pContinent == nullptr)
    {
        return Engine::localizeKnown(fallback.empty() ? key : fallback);
    }

    const std::string &name = !pContinent->cardShortTitle.empty() ? pContinent->cardShortTitle
        : !pContinent->cardTitle.empty()                          ? pContinent->cardTitle
                                                                  : pContinent->name;
    return Engine::localizeKnown(name);
}

// ---- Parties from data ----------------------------------------------------------------------------------------------

std::vector<NewGameScreen::BuiltHero> NewGameScreen::buildStartHeroes(
    const std::vector<StartMember> &members, bool swapCasters)
{
    // The state functions work on the selected adventurer of the party, so the party on screen steps aside.
    const CreationState shownState = m_state;
    const std::vector<CreationState> shownParty = std::exchange(m_partyStates, {});
    const size_t shownSize = std::exchange(m_partySize, members.size());
    const size_t shownSlot = m_activePartySlot;
    const MergedCharacterSelectionContinent *pContinent = findContinent(m_selectedContinent.key);
    const bool freeSelection = m_pGameData->mergedCharacterSelectionTable().freeSelection();
    std::vector<BuiltHero> heroes;

    for (const StartMember &member : members)
    {
        m_activePartySlot = heroes.size();
        size_t candidateIndex = 0;

        while (candidateIndex < m_candidates.size()
            && m_candidates[candidateIndex].characterDataId != member.characterId)
        {
            ++candidateIndex;
        }

        const bool portraitOffered = candidateIndex < m_candidates.size();
        resetStateForCandidate(portraitOffered ? candidateIndex : 0);
        m_state.lostPortrait = !portraitOffered;
        bool whole = portraitOffered;

        if (!member.name.empty())
        {
            m_state.name = member.name;
            m_state.nameEditBuffer = member.name;
            m_state.nameTyped = true;
        }

        std::optional<uint32_t> classId = m_pGameData->classSkillTable().classIdForName(member.className);

        if (classId && swapCasters && !freeSelection && pContinent != nullptr)
        {
            classId = startingCasterClassId(*classId, *pContinent);
        }

        const std::vector<uint32_t> &offered = selectedCandidate().availableClassIds;
        const bool classOffered = classId && std::find(offered.begin(), offered.end(), *classId) != offered.end();

        if (classOffered && portraitOffered)
        {
            m_state.selectedClassId = *classId;
            refreshSkillChoices(false);
        }
        else
        {
            // Without the portrait the race is open too, so the class waits for the new one.
            m_state.lostClassName = member.className;
            m_state.defaultSkills.clear();
            m_state.optionalSkills.clear();
            m_state.selectedOptionalSkills.clear();
            whole = false;
        }

        if (portraitOffered)
        {
            const std::array<RaceStatRule, CreationStatCount> rules =
                raceRulesForData(m_pGameData, selectedCandidate().raceName, m_state.baseStats);
            bool allowed = true;

            for (size_t index = 0; index < CreationStatCount; ++index)
            {
                const int change = member.statChanges[index];
                const int step = change > 0 ? rules[index].baseStep : rules[index].droppedStep;
                const int value = m_state.baseStats[index] + change;
                allowed = allowed
                    && (change == 0
                        || (step > 0 && change % step == 0 && change >= -CreationMinimumStatOffset
                            && value <= rules[index].maximumValue));
                m_state.currentStats[index] = value;
            }

            if (!allowed || bonusPoolForState(m_state) < 0)
            {
                m_state.currentStats = m_state.baseStats;
                whole = false;
            }

            if (member.voiceId && *member.voiceId != m_state.selectedVoiceId)
            {
                const std::vector<int> voices = availableVoiceIdsForSelectedCandidate();

                if (std::find(voices.begin(), voices.end(), *member.voiceId) != voices.end())
                {
                    m_state.selectedVoiceId = *member.voiceId;
                }
                else
                {
                    whole = false;
                }
            }
        }

        if (m_state.lostClassName.empty())
        {
            const auto others = member.skillsAs.find(selectedClassName());

            for (const std::string &skill : others != member.skillsAs.end() ? others->second : member.skills)
            {
                const bool optional = std::find(m_state.optionalSkills.begin(), m_state.optionalSkills.end(), skill)
                    != m_state.optionalSkills.end();
                const std::vector<std::string> &picked = m_state.selectedOptionalSkills;

                if (optional && picked.size() < m_state.skillPickCount
                    && std::find(picked.begin(), picked.end(), skill) == picked.end())
                {
                    m_state.selectedOptionalSkills.push_back(skill);
                }
                else
                {
                    whole = false;
                }
            }
        }

        heroes.push_back({m_state, whole});
        m_partyStates.push_back(m_state);
    }

    m_partyStates = shownParty;
    m_partySize = shownSize;
    m_activePartySlot = shownSlot;
    m_state = shownState;
    return heroes;
}

void NewGameScreen::setPartyStates(std::vector<BuiltHero> heroes)
{
    endNameEditing(true);

    if (heroes.size() > 1)
    {
        m_aloneStyle = AloneStyle::OpenParty;
    }

    m_partyStates.clear();

    for (BuiltHero &hero : heroes)
    {
        m_partyStates.push_back(std::move(hero.state));
    }

    m_partySize = m_partyStates.size();
    m_activePartySlot = 0;
    m_state = m_partyStates.front();
    m_partyFresh = false;
}

// ---- Ready-made parties ---------------------------------------------------------------------------------------------

void NewGameScreen::rebuildReadyParties()
{
    m_readyParties.clear();
    m_readyHeroes.clear();
    m_readySelection = 0;

    if (m_pGameData == nullptr)
    {
        return;
    }

    if (!m_readyPartyTable)
    {
        std::string error = "the file is missing";
        const std::optional<std::string> text = assetFileSystem().readTextFile(ReadyPartiesPath);
        m_readyPartyTable = text ? parseReadyParties(*text, error) : std::nullopt;

        if (!m_readyPartyTable)
        {
            std::cerr << ReadyPartiesPath << ": " << error << '\n';
            m_readyPartyTable.emplace();
        }
    }

    // Parties with a warning stand last; none is left out for it.
    std::vector<size_t> warnedParties;
    std::vector<std::vector<BuiltHero>> warnedHeroes;

    for (size_t index = 0; index < m_readyPartyTable->parties.size(); ++index)
    {
        const ReadyParty &party = m_readyPartyTable->parties[index];

        if (party.rulesetId != m_ruleset.id)
        {
            continue;
        }

        std::vector<BuiltHero> heroes = buildStartHeroes(party.members, true);

        if (!std::all_of(heroes.begin(), heroes.end(),
                [this](const BuiltHero &hero) { return hero.whole && stateComplete(hero.state); }))
        {
            continue;
        }

        const bool warned = !unpromotedClasses(heroes).empty();
        (warned ? warnedParties : m_readyParties).push_back(index);
        (warned ? warnedHeroes : m_readyHeroes).push_back(std::move(heroes));
    }

    m_readyParties.insert(m_readyParties.end(), warnedParties.begin(), warnedParties.end());
    m_readyHeroes.insert(m_readyHeroes.end(), std::make_move_iterator(warnedHeroes.begin()),
        std::make_move_iterator(warnedHeroes.end()));
}

std::vector<std::string> NewGameScreen::unpromotedClasses(const std::vector<BuiltHero> &heroes) const
{
    std::vector<std::string> classNames;

    // MAW promotes every class on every continent, and nothing is known about a continent the table does not name.
    if (!m_ruleset.isStandard() || !m_readyPartyTable)
    {
        return classNames;
    }

    const std::string &key = m_selectedContinent.key;
    const bool known = std::any_of(m_readyPartyTable->promotedOn.begin(), m_readyPartyTable->promotedOn.end(),
        [&key](const auto &entry)
        { return std::find(entry.second.begin(), entry.second.end(), key) != entry.second.end(); });

    for (const BuiltHero &hero : heroes)
    {
        const std::string className = classNameForState(hero.state);
        const auto places = m_readyPartyTable->promotedOn.find(className);

        if (known && places != m_readyPartyTable->promotedOn.end()
            && std::find(places->second.begin(), places->second.end(), key) == places->second.end()
            && std::find(classNames.begin(), classNames.end(), className) == classNames.end())
        {
            classNames.push_back(className);
        }
    }

    return classNames;
}

std::string NewGameScreen::promotionWarning(const std::vector<std::string> &classNames) const
{
    std::vector<const MergedCharacterSelectionContinent *> cards;

    for (const MergedCharacterSelectionContinent &continent :
        m_pGameData->mergedCharacterSelectionTable().continents())
    {
        if (continent.hasCard && continentOffered(continent.key))
        {
            cards.push_back(&continent);
        }
    }

    std::stable_sort(cards.begin(), cards.end(),
        [](const MergedCharacterSelectionContinent *pLeft, const MergedCharacterSelectionContinent *pRight)
        { return pLeft->cardOrder < pRight->cardOrder; });
    const auto promotes = [this](const std::string &className, const std::string &key)
    {
        const std::vector<std::string> &places = m_readyPartyTable->promotedOn.at(className);
        return std::find(places.begin(), places.end(), key) != places.end();
    };
    std::vector<std::string> places;
    // Whether a class is promoted somewhere the others are not.
    bool elsewhere = false;

    for (const MergedCharacterSelectionContinent *pCard : cards)
    {
        const size_t count = size_t(std::count_if(classNames.begin(), classNames.end(),
            [&](const std::string &className) { return promotes(className, pCard->key); }));

        if (count == classNames.size())
        {
            places.push_back(continentShortName(pCard->key, {}));
        }

        elsewhere = elsewhere || (count > 0 && count < classNames.size());
    }

    std::vector<std::string> shownNames;

    for (const std::string &className : classNames)
    {
        shownNames.push_back(shownClass(className));
    }

    const std::string classes = joined(shownNames);

    if (places.empty())
    {
        return Engine::tr("{classes}: not promoted on {continent}",
            {{"classes", classes}, {"continent", continentShortName(m_selectedContinent.key, {})}});
    }

    std::string where = places.back();

    if (places.size() > 1)
    {
        places.pop_back();
        where = Engine::tr("{places} or {last}", {{"places", joined(places)}, {"last", where}});
    }

    return elsewhere ? Engine::tr("{classes}: promoted on {places}", {{"classes", classes}, {"places", where}})
                     : Engine::tr("{classes}: promoted only on {places}", {{"classes", classes}, {"places", where}});
}

void NewGameScreen::drawReadyParties()
{
    constexpr float X = 200;
    constexpr float Width = 1200;
    constexpr float Left = X + 34;
    constexpr float RowWidth = Width - 68;
    constexpr float NoteWidth = 192;
    constexpr float RowPitch = 80;
    const size_t count = m_readyParties.size();
    const float height = 410 + float(count) * RowPitch;
    const float y = (900 - height) / 2;
    const float u = sheetPx(1);
    size_t columns = 5;

    for (const std::vector<BuiltHero> &heroes : m_readyHeroes)
    {
        columns = std::max(columns, heroes.size());
    }

    const float column = (RowWidth - NoteWidth) / float(columns);
    drawTexture("hud_x2/menus/omenu_modal_veil.png", {0, 0, float(frameWidth()), float(frameHeight())});
    drawTexture("hud_x2/menus/omenu_party_frame.png", sheetRect(X, y, Width, height));
    sheetText(sheetRect(Left, y + 28, 700, 46), Engine::tr("Ready-made parties"), "fondamento", 36, Ivory);

    for (size_t row = 0; row < count; ++row)
    {
        const Rect rect = sheetRect(Left, y + 88 + row * RowPitch, RowWidth, 72);
        const Hotspot input = hotspot("ready-" + std::to_string(row), rect);

        if (input.activated)
        {
            m_readySelection = row;
        }

        const bool selected = m_readySelection == row;
        drawSolidRect(rect, selected ? RowFillSelected : RowFill);
        outline(rect, selected ? Gold : input.hovered ? RowEdgeHover : RowEdge);

        if (selected)
        {
            drawSolidRect({rect.x, rect.y, 4 * u, rect.height}, Gold);
        }

        const std::vector<std::string> warned = unpromotedClasses(m_readyHeroes[row]);

        for (size_t index = 0; index < m_readyHeroes[row].size(); ++index)
        {
            const std::string className = classNameForState(m_readyHeroes[row][index].state);
            const float x = rect.x + (12 + index * column) * u;
            drawTexture(classIconTextureName(className), {x, rect.y + 14 * u, 44 * u, 44 * u});
            sheetText({x + 50 * u, rect.y, (column - 60) * u, rect.height}, shownClass(className), "fondamento", 21,
                std::find(warned.begin(), warned.end(), className) != warned.end() ? WarnText : Ivory);
        }

        const std::string &games = m_readyPartyTable->parties[m_readyParties[row]].games;
        const Rect note{rect.x + (RowWidth - NoteWidth) * u, rect.y + 4 * u, (NoteWidth - 14) * u, 64 * u};

        if (!warned.empty())
        {
            const std::string text = promotionWarning(warned);
            // The whole warning, in a smaller size where a language or a long list of continents needs it.
            float size = 15;

            while (size > SmallestWarning
                && textBlockHeight(text, "menu_lucida", size * 8 / 15 * 1.2f, note.width) > note.height)
            {
                size -= 0.5f;
            }

            const float textHeight = textBlockHeight(text, "menu_lucida", size * 8 / 15 * 1.2f, note.width);
            textInRect({note.x, note.y + std::max(0.0f, (note.height - textHeight) / 2), note.width,
                           std::min(textHeight, note.height)},
                text, "menu_lucida", size * 8 / 15 * 1.2f, WarnText, true);
        }
        else if (!games.empty())
        {
            sheetText({note.x, note.y + 20 * u, note.width, 24 * u},
                Engine::tr("{games} promotions", {{"games", games}}), "menu_lucida", 16, RaceText, 1);
        }
    }

    const std::vector<BuiltHero> &chosen = m_readyHeroes[m_readySelection];
    const float top = y + 96 + float(count) * RowPitch;

    for (size_t index = 0; index < chosen.size(); ++index)
    {
        const CreationState &state = chosen[index].state;
        const float x = Left + 14 + index * column;
        const float width = column - 18;
        sheetText(sheetRect(x, top, width, 27), raceDisplayName(candidateForState(state).raceName), "fondamento", 21,
            RaceText);
        std::vector<std::pair<int, size_t>> raised;
        std::vector<std::string> lowered;

        for (size_t stat = 0; stat < CreationStatCount; ++stat)
        {
            const int change = state.currentStats[stat] - state.baseStats[stat];

            if (change > 0)
            {
                raised.emplace_back(change, stat);
            }
            else if (change < 0)
            {
                lowered.push_back(Engine::tr("{attribute} {change}",
                    {{"attribute", Engine::tr(creationStatNames()[stat])}, {"change", "-" + std::to_string(-change)}}));
            }
        }

        std::stable_sort(raised.begin(), raised.end(),
            [](const auto &left, const auto &right) { return left.first > right.first; });
        float lineY = top + 27;

        for (const auto &[change, stat] : raised)
        {
            const Rect line = sheetRect(x, lineY, width, 21);
            const std::string name = Engine::tr(creationStatNames()[stat]);
            const std::string value = "+" + std::to_string(change);
            const float valueWidth = sheetTextWidth(value, "menu_lucida", 16) + 2 * u;
            const float nameWidth =
                std::min(sheetTextWidth(name, "menu_lucida", 16) + 2 * u, line.width - valueWidth - 6 * u);
            sheetText({line.x, line.y, nameWidth, line.height}, name, "menu_lucida", 16, BodyText);
            sheetText({line.x + nameWidth + 5 * u, line.y, valueWidth, line.height}, value, "menu_lucida", 16,
                GainText);
            lineY += 21;
        }

        for (const std::string &line : lowered)
        {
            sheetText(sheetRect(x, lineY, width, 21), line, "menu_lucida", 16, LowerText);
            lineY += 21;
        }

        float skillY = top + 168;

        for (const std::string &skill : state.selectedOptionalSkills)
        {
            sheetText(sheetRect(x, skillY, width, 21), Engine::localize(displaySkillName(skill)), "menu_lucida", 16,
                BodyText);
            skillY += 21;
        }
    }

    const float notesX = Left + RowWidth - NoteWidth;
    sheetText(sheetRect(notesX, top, NoteWidth - 14, 27), Engine::tr("Points"), "menu_lucida", 16, CaptionText, 1);
    drawSolidRect(sheetRect(Left, top + 160, RowWidth, 1), Rule);
    sheetText(sheetRect(notesX, top + 165, NoteWidth - 14, 27), Engine::tr("Skills"), "menu_lucida", 16, CaptionText,
        1);
    const float buttonsY = y + height - 80;

    if (button("ready-close", sheetRect(Left + RowWidth - 342, buttonsY, 124, 48), Engine::tr("Close"),
            "button_quiet"))
    {
        m_sheetPopup = SheetPopup::None;
    }

    if (button("ready-use", sheetRect(Left + RowWidth - 204, buttonsY, 204, 48), Engine::tr("Use This Party"),
            "button_primary"))
    {
        useReadyParty(m_readySelection);
    }
}

void NewGameScreen::useReadyParty(size_t index)
{
    if (!partyChanged())
    {
        replaceParty(index);
        return;
    }

    confirm(Engine::tr("Replace your party?"),
        Engine::trn("The {count} adventurer you made will be removed.",
            "The {count} adventurers you made will be removed.", uint64_t(m_partySize), {{"count", m_partySize}}),
        {Engine::tr("Cancel"), Engine::tr("Replace")},
        [this, index](int choice)
        {
            if (choice == 1)
            {
                replaceParty(index);
            }
        });
}

void NewGameScreen::replaceParty(size_t readyIndex)
{
    setPartyStates(m_readyHeroes[readyIndex]);
    rememberUnchangedParty();
    m_sheetPopup = SheetPopup::None;
}

void NewGameScreen::rememberUnchangedParty()
{
    saveActivePartyState();
    m_unchangedParty = m_partyStates;
}

bool NewGameScreen::partyChanged() const
{
    if (m_unchangedParty.size() != m_partySize)
    {
        return true;
    }

    for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
    {
        const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];
        const CreationState &before = m_unchangedParty[slotIndex];

        if (state.selectedCandidateIndex != before.selectedCandidateIndex
            || state.selectedClassId != before.selectedClassId || state.selectedVoiceId != before.selectedVoiceId
            || state.name != before.name || state.currentStats != before.currentStats
            || state.selectedOptionalSkills != before.selectedOptionalSkills)
        {
            return true;
        }
    }

    return false;
}

// ---- Saved starts ---------------------------------------------------------------------------------------------------

SavedStart NewGameScreen::currentStart() const
{
    SavedStart start;
    start.createdAt = int64_t(std::time(nullptr));
    start.continentKey = m_selectedContinent.key;
    const MergedCharacterSelectionContinent *pContinent = findContinent(m_selectedContinent.key);
    start.continentName = pContinent == nullptr || pContinent->cardTitle.empty() ? m_selectedContinent.name
        : pContinent->cardShortTitle.empty()                                     ? pContinent->cardTitle
                                                                                 : pContinent->cardShortTitle;
    start.rulesetName = chosenRulesetDefinition().name;
    const NewGameOptions options = creationOptions();
    start.ruleset = options.ruleset;
    start.loneHero = options.loneHero;
    // What of the start a mod may own, as the id ranges of mod.yml name it.
    std::vector<std::pair<std::string, uint32_t>> used = {{"continents", m_selectedContinent.id}};

    for (size_t slotIndex = 0; slotIndex < m_partySize; ++slotIndex)
    {
        const CreationState &state = slotIndex == m_activePartySlot ? m_state : m_partyStates[slotIndex];
        StartMember member;
        member.characterId = candidateForState(state).characterDataId;
        member.className = classNameForState(state);
        member.name = state.name;
        member.voiceId = state.selectedVoiceId;
        member.skills = state.selectedOptionalSkills;

        for (size_t index = 0; index < StartStatCount; ++index)
        {
            member.statChanges[index] = state.currentStats[index] - state.baseStats[index];
        }

        used.emplace_back("characters", member.characterId);
        used.emplace_back("classes", state.selectedClassId);

        if (state.selectedVoiceId > 0)
        {
            used.emplace_back("voices", uint32_t(state.selectedVoiceId));
        }

        start.members.push_back(std::move(member));
    }

    if (m_pStartMods != nullptr)
    {
        for (const ContentModManifest &mod : *m_pStartMods)
        {
            const bool owns = std::any_of(mod.idRanges.begin(), mod.idRanges.end(),
                [&used](const ContentModIdRange &range)
                {
                    return std::any_of(used.begin(), used.end(), [&range](const auto &id)
                        { return id.first == range.domain && id.second >= range.begin && id.second <= range.end; });
                });

            if (owns)
            {
                start.mods.push_back({mod.id, mod.name});
            }
        }
    }

    return start;
}

void NewGameScreen::keepLastStart()
{
    if (m_startsFolder.empty())
    {
        return;
    }

    SavedStart start = currentStart();
    std::string error;

    // The adventure begins all the same.
    if (!writeSavedStart(m_startsFolder, start, error))
    {
        std::cerr << "Saved starts: the last start was not kept: " << error << '\n';
    }
}

void NewGameScreen::loadSavedStarts()
{
    // The debug roster makes its own hero and nobody else.
    m_starts = m_startsFolder.empty() || m_debugGodLichRoster ? std::vector<SavedStart>()
                                                              : readSavedStarts(m_startsFolder);
    m_startProblems.clear();

    for (const SavedStart &start : m_starts)
    {
        m_startProblems.push_back(savedStartProblem(start));
    }

    m_startSelection = std::min(m_startSelection, m_starts.empty() ? 0 : m_starts.size() - 1);
}

void NewGameScreen::openSavedStarts()
{
    m_startSelection = 0;
    m_startsScroll = 0;
    m_stage = FlowStage::SavedStarts;
}

bool NewGameScreen::rulesOffered(const RulesetSelection &ruleset) const
{
    const auto definition = std::find_if(m_rulesets.begin(), m_rulesets.end(),
        [&ruleset](const RulesetDefinition &candidate) { return candidate.id == ruleset.id; });
    return definition != m_rulesets.end() && definition->offers(ruleset.options);
}

NewGameScreen::StartProblem NewGameScreen::savedStartProblem(const SavedStart &start) const
{
    for (const SavedStartMod &mod : start.mods)
    {
        if (m_pStartMods == nullptr
            || std::none_of(m_pStartMods->begin(), m_pStartMods->end(),
                [&mod](const ContentModManifest &manifest) { return manifest.id == mod.id; }))
        {
            return {Engine::tr("Needs the mod {mod}", {{"mod", mod.name}}),
                Engine::tr("Turn the mod on in Mods, or choose Change to go on without it.")};
        }
    }

    if (!rulesOffered(start.ruleset))
    {
        return {Engine::tr("Its rules are not offered: {ruleset}",
                    {{"ruleset", Engine::localizeKnown(start.rulesetName)}}),
            Engine::tr("Choose Change to play it under other rules.")};
    }

    if (!continentOffered(start.continentKey, start.ruleset))
    {
        return {Engine::tr("{continent} cannot be chosen",
                    {{"continent", continentShortName(start.continentKey, start.continentName)}}),
            Engine::tr("Choose Change for another continent.")};
    }

    // The classes and portraits of another ruleset are known once its tables are loaded, on the party screen.
    if (!start.ruleset.isStandard())
    {
        return {};
    }

    for (const StartMember &member : start.members)
    {
        if (m_pGameData->characterDollTable().getCharacter(member.characterId) == nullptr)
        {
            return {Engine::tr("The portrait of {name} is missing", {{"name", member.name}}),
                Engine::tr("Choose Change to pick another portrait.")};
        }

        if (!m_pGameData->classSkillTable().classIdForName(member.className))
        {
            return {Engine::tr("The class {class} is missing", {{"class", shownClass(member.className)}}),
                Engine::tr("Choose Change to pick another class.")};
        }
    }

    return {};
}

std::string NewGameScreen::savedStartLine(const SavedStart &start) const
{
    std::string line = start.isLast() ? startDay(start.createdAt) + " · " : std::string();
    line += continentShortName(start.continentKey, start.continentName) + " · "
        + Engine::localizeKnown(start.rulesetName);

    if (start.ruleset.options.scenario != AdventureScenario::Original)
    {
        line += " · " + Engine::tr(adventureScenarioName(start.ruleset.options.scenario));
    }

    if (start.ruleset.options.soloRun || start.loneHero)
    {
        line += " · " + (start.loneHero ? Engine::tr("Lone hero") : Engine::tr("Solo run"));
    }

    return line;
}

void NewGameScreen::drawSavedStarts()
{
    constexpr float RowPitch = 86;
    loadDesign("gameplay/saved_starts");
    beginDesign("SavedStarts");
#if defined(__ANDROID__) || defined(OPENYAMM_IOS)
    // Phones open no folders.
    hideDesignElement("SavedStartsOpenFolderButton");
#endif
    drawDesign();
    setTextEditing(m_startDialog != StartDialog::None);

    if (m_startDialog == StartDialog::None)
    {
        const bool leave = m_escapePressed && !modalOpen();
        m_escapePressed = false;
        m_returnPressed = false;

        if (leave)
        {
            m_stage = FlowStage::ContinentSelection;
            return;
        }
    }

    const bool input = m_startDialog == StartDialog::None && !modalOpen();
    const float u = sheetPx(1);
    const Rect list = sheetRect(172, 228, 568, 516);
    const float contentHeight = (m_starts.size() * RowPitch - 8) * u;
    const float rowWidth = list.width - (contentHeight > list.height ? 28 * u : 0);
    // scrollViewport counts in canvas units.
    scrollViewport(list, contentHeight / designScale(), m_startsScroll, RowPitch * u / designScale(), input);
    setDesignClip(list);

    for (size_t index = 0; index < m_starts.size(); ++index)
    {
        const SavedStart &start = m_starts[index];
        const Rect row{list.x, list.y + index * RowPitch * u - m_startsScroll * designScale(), rowWidth, 78 * u};

        if (row.y + row.height < list.y || row.y > list.y + list.height)
        {
            continue;
        }

        if (hotspot("start-" + std::to_string(index), row, input).activated)
        {
            m_startSelection = index;
        }

        const bool selected = index == m_startSelection;
        const std::string &problem = m_startProblems[index].text;
        skin(selected ? "save_row_selected" : "save_row", row, true);

        if (input && !selected && pointerInside(row))
        {
            outline(row, RowEdgeHover);
        }

        const float iconsWidth = start.members.size() * 52 * u;
        const Rect name{row.x + 20 * u, row.y + 9 * u, row.width - iconsWidth - 40 * u, 32 * u};
        sheetText(name, startTitle(start), "fondamento", 25, Ivory);
        sheetText({name.x, row.y + 43 * u, name.width, 24 * u}, problem.empty() ? savedStartLine(start) : problem,
            "menu_lucida", 15.5f, problem.empty() ? MutedText : ProblemText);

        for (size_t member = 0; member < start.members.size(); ++member)
        {
            drawTextureColor(classIconTextureName(start.members[member].className),
                {row.x + row.width - 14 * u - iconsWidth + (member * 52 + 8) * u, row.y + 17 * u, 44 * u, 44 * u},
                problem.empty() ? 0xffffffffu : FadedIcon);
        }
    }

    setDesignClip(std::nullopt);

    if (m_startSelection < m_starts.size())
    {
        // Copies: Begin, Change… and a dialog may read the list again.
        const SavedStart chosen = m_starts[m_startSelection];
        const StartProblem problem = m_startProblems[m_startSelection];
        drawSavedStartDetails(chosen, problem, input);

        if (action("SavedStartsChangeButton", input))
        {
            changeSavedStart(chosen);
            return;
        }

        if (action("SavedStartsBeginButton", input && problem.text.empty()))
        {
            beginSavedStart(chosen);
            return;
        }
    }

#if !defined(__ANDROID__) && !defined(OPENYAMM_IOS)
    if (action("SavedStartsOpenFolderButton", input))
    {
        std::error_code error;
        SDL_OpenURL(Engine::folderUrl(std::filesystem::absolute(m_startsFolder, error)).c_str());
    }
#endif

    if (action("SavedStartsBackButton", input))
    {
        m_stage = FlowStage::ContinentSelection;
        return;
    }

    if (m_startDialog != StartDialog::None)
    {
        drawStartDialog();
    }

    drawConfirmation();
}

void NewGameScreen::drawSavedStartDetails(const SavedStart &start, const StartProblem &problem, bool input)
{
    constexpr float Left = 822;
    constexpr float Width = 606;
    constexpr float ValueX = Left + 138;
    const float u = sheetPx(1);
    const MergedCharacterSelectionContinent *pContinent = findContinent(start.continentKey);

    if (pContinent != nullptr && !pContinent->cardPicture.empty())
    {
        drawTexture(pContinent->cardPicture, sheetRect(1318, 222, 110, 110));
    }

    sheetText(sheetRect(Left, 230, 480, 48), startTitle(start), "fondamento", 38, Ivory);

    if (start.isLast())
    {
        const std::string text = Engine::tr("Keep it, with a name…");

        if (button("start-keep", sheetRect(Left, 286, labelButtonWidth(text, 214 * u) / u, 38), text, "button_quiet",
                input))
        {
            openStartDialog(StartDialog::Keep, suggestedStartName(start));
        }
    }
    else
    {
        const std::string rename = Engine::tr("Rename…");
        const std::string remove = Engine::tr("Delete…");
        const float renameWidth = labelButtonWidth(rename, 112 * u) / u;

        if (button("start-rename", sheetRect(Left, 286, renameWidth, 38), rename, "button_quiet", input))
        {
            openStartDialog(StartDialog::Rename, start.name);
        }

        if (button("start-delete",
                sheetRect(Left + renameWidth + 10, 286, labelButtonWidth(remove, 104 * u) / u, 38), remove,
                "button_quiet", input))
        {
            askToDeleteStart(start);
        }
    }

    const RulesetOptions &options = start.ruleset.options;
    constexpr float FactsTop = 350;
    constexpr float FactsBottom = 526;
    struct Fact
    {
        std::string name;
        std::string value;
        // In amber after the value: what cannot be undone about it.
        std::string permanent;
    };
    std::vector<Fact> facts;
    const auto fact = [&facts](const std::string &name, const std::string &value, const std::string &permanent = {})
    { facts.push_back({name, value, permanent}); };
    // Draws the facts in the given size, or only measures them; returns where they end.
    const auto layFacts = [&](float cssSize, bool draw)
    {
        const float Size = cssSize * 8 / 15 * 1.2f;
        float y = FactsTop;

        for (const auto &[name, value, permanent] : facts)
        {
            const Rect rect = sheetRect(ValueX, y, Left + Width - ValueX, 60);
            float height = textBlockHeight(value, "menu_lucida", Size, rect.width);

            if (draw)
            {
                sheetText(sheetRect(Left, y, 132, 24), name, "menu_lucida", cssSize, CaptionText);
                textInRect({rect.x, rect.y, rect.width, height}, value, "menu_lucida", Size, BodyText);
            }

            if (!permanent.empty())
            {
                const float valueWidth = sheetTextWidth(value + "  ", "menu_lucida", cssSize);
                const bool beside = valueWidth + sheetTextWidth(permanent, "menu_lucida", cssSize) <= rect.width;
                const Rect note{rect.x + (beside ? valueWidth : 0), rect.y + (beside ? 0 : height),
                    rect.width - (beside ? valueWidth : 0),
                    textBlockHeight(permanent, "menu_lucida", Size, rect.width)};

                if (draw)
                {
                    textInRect(note, permanent, "menu_lucida", Size, PermanentText);
                }

                height += beside ? 0 : note.height;
            }

            y += height / u + cssSize * 0.4f;
        }

        return y;
    };
    std::string place = continentShortName(start.continentKey, start.continentName);

    // A scenario with a continent of its own starts elsewhere there.
    if (pContinent != nullptr && adventureScenarioContinent(options.scenario).empty())
    {
        const MergedContinentSettingEntry *pSetting =
            m_pGameData->mergedContinentSettingTable().findById(pContinent->id);
        const MapStatsEntry *pMap =
            pSetting != nullptr ? m_pGameData->mapStats().findByFileName(pSetting->deathMap1) : nullptr;

        if (pMap != nullptr)
        {
            place += ", " + Engine::localizeKnown(pMap->name);
        }
    }

    fact(Engine::tr("Begins in"), place);
    fact(Engine::tr("Rules"), rulesLine(start.ruleset, start.rulesetName),
        options.difficultyLocked() ? Engine::tr("The difficulty can never be lowered.") : std::string());
    fact(Engine::tr("Scenario"), Engine::tr(adventureScenarioName(options.scenario)),
        options.scenario != AdventureScenario::Original ? Engine::tr("Stays for the whole adventure.")
                                                        : std::string());
    std::string doomfall = Engine::tr("Off");

    if (options.doomfall.active())
    {
        doomfall = Engine::tr("Difficulty {difficulty} · Density {density} · Bosses {bosses}",
            {{"difficulty", Engine::trc("doomfall", doomfallDifficultyName(options.doomfall.difficulty))},
                {"density", Engine::trc("doomfall", doomfallDensityName(options.doomfall.density))},
                {"bosses", Engine::trc("doomfall", doomfallBossesName(options.doomfall.bosses))}});

        if (options.doomfall.density != 0 && !options.doomfall.densityRewards)
        {
            doomfall += " · " + Engine::tr("XP and gold not scaled");
        }
    }

    fact(Engine::tr("Doomfall"), doomfall);
    const bool alone = options.soloRun || start.loneHero;
    fact(Engine::tr("Party"),
        start.loneHero    ? Engine::tr("Lone hero")
        : options.soloRun ? Engine::tr("Solo run")
                          : Engine::trn("{count} adventurer, open to companions",
                                "{count} adventurers, open to companions", uint64_t(start.members.size()),
                                {{"count", start.members.size()}}),
        alone ? Engine::tr("No companions.") : std::string());

    // Facts of many lines are set smaller, so they stay above the heroes.
    float factSize = 17.5f;

    while (factSize > SmallestWarning && layFacts(factSize, false) > FactsBottom)
    {
        factSize -= 0.5f;
    }

    layFacts(factSize, true);
    const float column = std::min(128.0f, Width / float(start.members.size()));
    constexpr float top = FactsBottom + 6;

    for (size_t index = 0; index < start.members.size(); ++index)
    {
        const StartMember &member = start.members[index];
        const float x = Left + index * column;
        const Rect portrait = sheetRect(x + (column - 72) / 2, top, 72, 96);
        drawSolidRect(portrait, PortraitFill);

        if (const CharacterDollEntry *pEntry =
                m_pGameData->characterDollTable().getCharacter(member.characterId))
        {
            drawTexture(portraitTextureNameForEntry(*pEntry), portrait);
        }

        outline(portrait, PortraitEdge);
        drawTexture(classIconTextureName(member.className), sheetRect(x + (column - 42) / 2, top + 101, 42, 42));
        sheetText(sheetRect(x + 2, top + 143, column - 4, 26), shownClass(member.className), "fondamento",
            start.members.size() > 4 ? 20 : 22, Ivory, 0);
        sheetText(sheetRect(x + 2, top + 169, column - 4, 20), member.name, "menu_lucida", 15, MutedText, 0);
    }

    if (!problem.advice.empty())
    {
        sheetText(sheetRect(Left, 726, Width, 26), problem.advice, "menu_lucida", 17, ProblemText);
    }
}

bool NewGameScreen::openSavedStart(const SavedStart &start, const std::string &continentKey)
{
    selectContinent(continentKey);

    // The ruleset could not be loaded; selectContinent has said so.
    if (m_stage != FlowStage::CharacterCreation)
    {
        return false;
    }

    m_comingStart.reset();
    applySavedStart(start);
    return true;
}

void NewGameScreen::applySavedStart(const SavedStart &start)
{
    m_aloneStyle = start.members.size() > 1                           ? AloneStyle::OpenParty
        : start.loneHero && m_ruleset.id == MawRulesetId              ? AloneStyle::LoneHero
        : start.ruleset.options.soloRun                               ? AloneStyle::SoloRun
                                                                      : AloneStyle::OpenParty;
    std::vector<BuiltHero> heroes = buildStartHeroes(start.members, false);
    std::optional<size_t> unfit;
    // Heroes who look ready but lost something else: a voice, points or a skill.
    std::vector<std::string> unfitNames;

    for (size_t index = 0; index < heroes.size(); ++index)
    {
        const CreationState &state = heroes[index].state;

        if (!heroes[index].whole)
        {
            unfit = unfit.value_or(index);

            if (state.lostClassName.empty() && !state.lostPortrait)
            {
                unfitNames.push_back(state.name);
            }
        }
    }

    setPartyStates(std::move(heroes));
    // The player's own party: a ready-made one asks before it takes its place.
    m_unchangedParty.clear();

    if (unfit)
    {
        switchActivePartySlot(*unfit);

        if (!unfitNames.empty())
        {
            m_state.statusMessage = Engine::tr("Some choices are not offered here. Look over: {names}",
                {{"names", joined(unfitNames)}});
        }

        saveActivePartyState();
    }
}

void NewGameScreen::beginSavedStart(const SavedStart &start)
{
    const RulesetSelection before = m_ruleset;
    m_ruleset = start.ruleset;
    // Party creation decides it, as in every new game.
    m_ruleset.options.soloRun = false;

    if (!openSavedStart(start, start.continentKey))
    {
        m_ruleset = before;
        return;
    }

    m_rulesetOptions[before.id] = before.options;
    const bool fits = m_state.statusMessage.empty() && !isGodLichSelected()
        && std::all_of(m_partyStates.begin(), m_partyStates.end(),
            [this](const CreationState &state) { return stateComplete(state); });

    // A hero who is not ready stays on the party screen, which says what they need.
    if (fits)
    {
        confirmCreation();
    }
}

void NewGameScreen::changeSavedStart(const SavedStart &start)
{
    m_rulesetBeforeChange = m_ruleset;
    m_rulesetOptionsBeforeChange = m_rulesetOptions;

    if (rulesOffered(start.ruleset))
    {
        m_rulesetOptions[m_ruleset.id] = m_ruleset.options;
        m_ruleset = start.ruleset;
        m_ruleset.options.soloRun = false;
    }

    m_comingStart = start;
    m_stage = FlowStage::ContinentSelection;
}

bool NewGameScreen::drawComingStart()
{
    const float u = sheetPx(1);
    const Rect strip = sheetRect(172, 312, 1256, 48);
    drawSolidRect(strip, 0xe61b2928u);
    outline(strip, 0xff5e8da2u);
    const std::string leave = Engine::tr("Without the party");
    const float leaveWidth = labelButtonWidth(leave, 190 * u);
    const Rect leaveRect{strip.x + strip.width - leaveWidth - 10 * u, strip.y + 6 * u, leaveWidth, 36 * u};
    const std::string title = Engine::tr("Starting from “{start}”", {{"start", startTitle(*m_comingStart)}});
    const float titleWidth = std::min(sheetTextWidth(title, "fondamento", 23) + 4 * u, 520 * u);
    float x = strip.x + 16 * u;
    sheetText({x, strip.y, titleWidth, strip.height}, title, "fondamento", 23, Ivory);
    x += titleWidth + 14 * u;

    for (const StartMember &member : m_comingStart->members)
    {
        const Rect icon{x, strip.y + 7 * u, 34 * u, 34 * u};
        drawTexture(classIconTextureName(member.className), icon);
        x += 38 * u;
    }

    x += 10 * u;
    sheetText({x, strip.y, leaveRect.x - x - 12 * u, strip.height},
        Engine::tr("Choose a continent. The party comes along."), "menu_lucida", 17, BodyText);

    return button("coming-leave", leaveRect, leave, "button_quiet");
}

// ---- Naming ---------------------------------------------------------------------------------------------------------

std::string NewGameScreen::suggestedStartName(const SavedStart &start) const
{
    const bool alone = start.ruleset.options.soloRun || start.loneHero;
    const std::string base = alone
        ? Engine::tr("{class} solo", {{"class", shownClass(start.members.front().className)}})
        : Engine::trc("saved start", "{continent} {ruleset}",
              {{"continent", continentShortName(start.continentKey, start.continentName)},
                  {"ruleset", Engine::localizeKnown(start.rulesetName)}});
    std::string name;
    Engine::Utf8::appendPrintable(name, base, SavedStartNameLength - 4);
    const std::string shortened = name;
    const auto taken = [this](const std::string &candidate)
    {
        return std::any_of(m_starts.begin(), m_starts.end(),
            [&candidate](const SavedStart &other) { return other.name == candidate; });
    };

    for (int number = 2; taken(name); ++number)
    {
        name = shortened + " " + std::to_string(number);
    }

    return name;
}

void NewGameScreen::openStartDialog(StartDialog dialog, const std::string &name)
{
    m_startDialog = dialog;
    m_startName = name;
    startTextInput();
    m_escapePressed = false;
    m_returnPressed = false;
}

void NewGameScreen::closeStartDialog()
{
    m_startDialog = StartDialog::None;
    m_escapePressed = false;
    m_returnPressed = false;
}

void NewGameScreen::drawStartDialog()
{
    const std::string name = trimmed(m_startName);
    const bool renaming = m_startDialog == StartDialog::Rename;
    const bool taken = renaming && name != m_starts[m_startSelection].name
        && std::any_of(m_starts.begin(), m_starts.end(),
            [&name](const SavedStart &other) { return other.name == name; });
    std::string title;
    std::string note;
    std::string accept = Engine::tr("Save");

    if (renaming)
    {
        title = Engine::tr("Rename “{start}”", {{"start", m_starts[m_startSelection].name}});
        note = taken && !name.empty() ? Engine::tr("Another start has this name.") : std::string();
        accept = Engine::tr("Rename");
    }
    else if (m_startDialog == StartDialog::Keep)
    {
        title = Engine::tr("Keep this start");
        note = Engine::tr("The last start is replaced each time you begin an adventure. A named one stays until you "
                          "delete it.");
        accept = Engine::tr("Keep");
    }
    else
    {
        title = Engine::tr("Save this start");
        note = Engine::tr("Keeps the continent, the rules and the whole party for another new game.");
    }

    constexpr float X = 450;
    constexpr float Y = 305;
    constexpr float Width = 700;
    constexpr float Height = 290;
    constexpr float NoteSize = 18 * 8.0f / 15 * 1.2f;
    drawTexture("hud_x2/menus/omenu_modal_veil.png", {0, 0, float(frameWidth()), float(frameHeight())});
    drawTexture("hud_x2/menus/omenu_party_frame.png", sheetRect(X, Y, Width, Height));
    sheetText(sheetRect(X + 36, Y + 24, Width - 72, 44), title, "fondamento", 32, Ivory);
    const Rect field = sheetRect(X + 36, Y + 78, Width - 72, 50);
    skin("text_field", field, true);
    sheetText({field.x + sheetPx(14), field.y, field.width - sheetPx(28), field.height}, m_startName + "_",
        "menu_arrus", 23, Ivory);
    textInRect(sheetRect(X + 36, Y + 142, Width - 72, 58), note, "menu_lucida", NoteSize,
        taken ? ProblemText : BodyText);
    const bool confirmed = !name.empty() && !taken;

    if (button("start-dialog-cancel", sheetRect(X + Width - 36 - 164 * 2 - 12, Y + 212, 164, 46),
            Engine::tr("Cancel"), "button_quiet")
        || m_escapePressed)
    {
        closeStartDialog();
        return;
    }

    if (button("start-dialog-accept", sheetRect(X + Width - 36 - 164, Y + 212, 164, 46), accept, "button_primary",
            confirmed)
        || (m_returnPressed && confirmed))
    {
        commitStartDialog(name);
    }

    m_escapePressed = false;
    m_returnPressed = false;
}

void NewGameScreen::commitStartDialog(const std::string &name)
{
    const StartDialog dialog = m_startDialog;
    SavedStart start = dialog == StartDialog::Save ? currentStart() : m_starts[m_startSelection];
    closeStartDialog();
    start.name = name;

    if (dialog == StartDialog::Rename)
    {
        storeStart(std::move(start));
        return;
    }

    start.path.clear();
    start.createdAt = int64_t(std::time(nullptr));
    const auto existing = std::find_if(m_starts.begin(), m_starts.end(),
        [&name](const SavedStart &other) { return other.name == name; });

    if (existing == m_starts.end())
    {
        storeStart(std::move(start));
        return;
    }

    start.path = existing->path;
    confirm(Engine::tr("Replace “{start}”?", {{"start", name}}), Engine::tr("A start with this name is already kept."),
        {Engine::tr("Cancel"), Engine::tr("Replace")},
        [this, start, dialog, name](int choice)
        {
            if (choice == 1)
            {
                storeStart(start);
            }
            else
            {
                openStartDialog(dialog, name);
            }
        });
}

void NewGameScreen::storeStart(SavedStart start)
{
    std::string error;

    if (!writeSavedStart(m_startsFolder, start, error))
    {
        std::cerr << "Saved starts: " << error << '\n';
        confirm(Engine::tr("The start could not be saved"),
            Engine::tr("The game's log file, openyamm.log, says why."), {Engine::tr("OK")}, [](int) {});
        return;
    }

    loadSavedStarts();
    m_startSaved = m_stage == FlowStage::CharacterCreation;
    m_state.statusMessage.clear();

    for (size_t index = 0; index < m_starts.size(); ++index)
    {
        if (m_starts[index].path == start.path)
        {
            m_startSelection = index;
        }
    }
}

void NewGameScreen::askToDeleteStart(const SavedStart &start)
{
    confirm(Engine::tr("Delete “{start}”?", {{"start", start.name}}),
        Engine::tr("Adventures begun from it and their saves are not touched."),
        {Engine::tr("Cancel"), Engine::tr("Delete")},
        [this, path = start.path](int choice)
        {
            if (choice != 1)
            {
                return;
            }

            std::error_code error;
            std::filesystem::remove(path, error);

            if (error)
            {
                std::cerr << "Saved starts: " << path.generic_string() << ": " << error.message() << '\n';
            }

            loadSavedStarts();

            if (m_starts.empty())
            {
                m_stage = FlowStage::ContinentSelection;
            }
        });
}
}
